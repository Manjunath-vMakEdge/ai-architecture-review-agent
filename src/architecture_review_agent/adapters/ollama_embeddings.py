"""Explicit loopback Ollama embedding provider. Model installation is operator-owned."""

from collections.abc import Sequence
from urllib.parse import urlsplit

import httpx
from pydantic import BaseModel, ValidationError

from architecture_review_agent.domain.standards import EmbeddingIdentity
from architecture_review_agent.ports.retrieval import Vector


class EmbeddingResponse(BaseModel):
    embeddings: tuple[Vector, ...]


class OllamaEmbeddings:
    def __init__(
        self,
        endpoint: str,
        model: str,
        dimensions: int,
        revision: str,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        url = urlsplit(endpoint)
        if (
            url.scheme != "http"
            or url.hostname not in {"127.0.0.1", "::1"}
            or url.username is not None
            or url.password is not None
            or url.path not in {"", "/"}
            or url.query
            or url.fragment
        ):
            raise ValueError("Ollama endpoint must be an HTTP loopback origin.")
        self._endpoint = endpoint.rstrip("/") + "/api/embed"
        self._model = model
        self._transport = transport
        if not revision.strip():
            raise ValueError("Supply the installed model revision or digest.")
        self._identity = EmbeddingIdentity(
            provider="ollama-loopback", model=f"{model}@{revision}", dimensions=dimensions
        )

    @property
    def identity(self) -> EmbeddingIdentity:
        return self._identity

    def embed(self, texts: Sequence[str]) -> tuple[Vector, ...]:
        vectors: list[Vector] = []
        try:
            with httpx.Client(
                timeout=15, trust_env=False, follow_redirects=False, transport=self._transport
            ) as client:
                for offset in range(0, len(texts), 16):
                    response = client.post(
                        self._endpoint,
                        json={
                            "model": self._model,
                            "input": list(texts[offset : offset + 16]),
                            "truncate": False,
                        },
                    )
                    response.raise_for_status()
                    vectors.extend(
                        EmbeddingResponse.model_validate_json(response.content).embeddings
                    )
        except (httpx.HTTPError, ValidationError):
            raise ValueError("Local embedding provider failed.") from None
        return tuple(vectors)
