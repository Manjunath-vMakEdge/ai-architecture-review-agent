"""Single-request OpenAI Responses adapter with strict output and bounded transport."""

from time import monotonic
from urllib.parse import urlsplit
from uuid import uuid4

import httpx
from pydantic import BaseModel, ValidationError

from architecture_review_agent.application.reference_handles import ReferenceRegistry, WireBatch
from architecture_review_agent.domain.models import ReviewMetadata
from architecture_review_agent.domain.security_review import (
    ModelExecution,
    ModelReviewRequest,
    ModelStatus,
    ValidationCode,
)


class Usage(BaseModel):
    input_tokens: int
    output_tokens: int


class OutputPart(BaseModel):
    type: str
    text: str | None = None


class OutputItem(BaseModel):
    type: str
    content: tuple[OutputPart, ...] = ()


class ProviderResponse(BaseModel):
    status: str
    model: str
    output: tuple[OutputItem, ...] = ()
    usage: Usage | None = None
    incomplete_details: dict[str, str] | None = None


class OpenAIReviewModel:
    def __init__(
        self,
        *,
        endpoint: str,
        key: str,
        model: str,
        timeout: float,
        input_rate: float | None = None,
        output_rate: float | None = None,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        url = urlsplit(endpoint)
        if (url.scheme, url.netloc, url.path, url.query, url.fragment) != (
            "https",
            "api.openai.com",
            "/v1/responses",
            "",
            "",
        ):
            raise ValueError("Configure the approved HTTPS OpenAI Responses endpoint.")
        self._endpoint = endpoint
        self._key = key
        self._model = model
        self._timeout = timeout
        self._input_rate = input_rate
        self._output_rate = output_rate
        self._transport = transport

    def review(self, request: ModelReviewRequest) -> ModelExecution:
        start = monotonic()
        response = None
        request_id = None
        candidate_json = None
        status = ModelStatus.UNAVAILABLE
        reference_errors: dict[int, ValidationCode] = {}
        registry = ReferenceRegistry.build(request.evidence, uuid4().hex)
        data = {
            "model": self._model,
            "store": False,
            "input": [
                {"role": "developer", "content": request.instructions},
                {"role": "user", "content": registry.packet(request.evidence)},
            ],
            "tools": [],
            "max_output_tokens": request.max_output_tokens,
            "text": {
                "format": {
                    "type": "json_schema",
                    "name": "security_candidates_v3",
                    "strict": True,
                    "schema": WireBatch.model_json_schema(),
                }
            },
        }
        try:
            with (
                httpx.Client(
                    timeout=self._timeout,
                    transport=self._transport,
                    trust_env=False,
                    follow_redirects=False,
                ) as client,
                client.stream(
                    "POST",
                    self._endpoint,
                    json=data,
                    headers={"Authorization": f"Bearer {self._key}"},
                ) as reply,
            ):
                reply.raise_for_status()
                request_id = reply.headers.get("x-request-id")
                content = bytearray()
                for chunk in reply.iter_bytes(chunk_size=8192):
                    if monotonic() - start > self._timeout:
                        raise httpx.TimeoutException("Deadline exceeded")
                    if len(content) + len(chunk) > 256_000:
                        status = ModelStatus.OUTPUT_LIMIT
                        break
                    content.extend(chunk)
                else:
                    response = ProviderResponse.model_validate_json(content)
                    parts = [
                        part
                        for item in response.output
                        if item.type == "message"
                        for part in item.content
                    ]
                    if any(part.type == "refusal" for part in parts):
                        status = ModelStatus.REFUSED
                    elif response.status == "incomplete":
                        status = (
                            ModelStatus.OUTPUT_LIMIT
                            if (response.incomplete_details or {}).get("reason")
                            == "max_output_tokens"
                            else ModelStatus.REFUSED
                        )
                    elif response.status == "completed":
                        texts = [
                            part.text for part in parts if part.type == "output_text" and part.text
                        ]
                        if len(texts) == 1:
                            status = ModelStatus.SUCCESS
                            candidate_json, reference_errors = registry.normalize_response(texts[0])
                        else:
                            status = ModelStatus.INVALID_OUTPUT
        except httpx.TimeoutException:
            status = ModelStatus.TIMEOUT
        except httpx.HTTPError:
            status = ModelStatus.UNAVAILABLE
        except ValidationError:
            status = ModelStatus.INVALID_OUTPUT
        usage = response.usage if response else None
        input_tokens = usage.input_tokens if usage and usage.input_tokens >= 0 else None
        output_tokens = usage.output_tokens if usage and usage.output_tokens >= 0 else None
        cost = None
        if None not in (input_tokens, output_tokens, self._input_rate, self._output_rate):
            assert input_tokens is not None and output_tokens is not None
            assert self._input_rate is not None and self._output_rate is not None
            cost = (input_tokens * self._input_rate + output_tokens * self._output_rate) / 1_000_000
        return ModelExecution(
            status=status,
            candidate_json=candidate_json,
            reference_errors=tuple(reference_errors.items()),
            metadata=ReviewMetadata(
                provider="openai",
                model=response.model if response else self._model,
                latency_ms=int((monotonic() - start) * 1000),
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                estimated_cost_usd=cost,
                provider_request_id=request_id,
            ),
        )
