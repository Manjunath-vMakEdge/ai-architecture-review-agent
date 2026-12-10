"""FastAPI entry point."""

from fastapi import FastAPI, Header, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse

from architecture_review_agent import __version__
from architecture_review_agent.application.review import ReviewService
from architecture_review_agent.composition import (
    build_ingestion_service,
    build_review_service,
    build_security_model,
    build_security_service,
)
from architecture_review_agent.config import ModelProvider, Settings
from architecture_review_agent.domain.documents import (
    DocumentSnapshot,
    IngestionCode,
    IngestionError,
)
from architecture_review_agent.domain.models import ReviewRequest, ReviewResult
from architecture_review_agent.domain.security_review import PreparedReview, SecurityReviewResult
from architecture_review_agent.http_upload import read_upload


def create_app(
    settings: Settings | None = None,
    review_service: ReviewService | None = None,
) -> FastAPI:
    """Create an API with overridable dependencies for tests and deployments."""
    active_settings = settings or Settings()
    active_service = review_service or build_review_service(active_settings)
    ingestion = build_ingestion_service(active_settings)
    security = build_security_service(active_settings)
    application = FastAPI(
        title=active_settings.app_name,
        version=__version__,
        description="Document preview and source-validated security review.",
    )

    @application.get("/healthz", tags=["operations"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @application.get("/readyz", tags=["operations"])
    def readiness() -> dict[str, str]:
        return {"status": "ready", "provider": active_settings.model_provider.value}

    @application.post("/v1/reviews", response_model=ReviewResult, tags=["reviews"])
    def create_review(request: ReviewRequest) -> ReviewResult:
        return active_service.run(request)

    multipart = {
        "requestBody": {
            "required": True,
            "content": {
                "multipart/form-data": {
                    "schema": {
                        "type": "object",
                        "required": ["file"],
                        "properties": {
                            "file": {"type": "string", "format": "binary"},
                        },
                    },
                }
            },
        }
    }

    @application.post(
        "/v1/documents/preview",
        response_model=DocumentSnapshot,
        tags=["documents"],
        openapi_extra=multipart,
    )
    async def preview(request: Request) -> DocumentSnapshot | JSONResponse:
        try:
            filename, data = await read_upload(request, ingestion.limits)
            return await run_in_threadpool(ingestion.ingest, filename, data)
        except IngestionError as exc:
            return ingestion_error(exc)

    @application.post(
        "/v1/security-reviews/preview",
        response_model=PreparedReview,
        tags=["security review"],
        openapi_extra=multipart,
    )
    async def security_preview(request: Request) -> PreparedReview | JSONResponse:
        try:
            filename, data = await read_upload(request, ingestion.limits)
            snapshot = await run_in_threadpool(ingestion.ingest, filename, data)
            return await run_in_threadpool(security.prepare, snapshot)
        except IngestionError as exc:
            return ingestion_error(exc)

    @application.post(
        "/v1/security-reviews",
        response_model=SecurityReviewResult,
        tags=["security review"],
        openapi_extra=multipart,
    )
    async def security_review(
        request: Request,
        provider: ModelProvider = ModelProvider.MOCK,
        x_allow_external_review: bool = Header(default=False),
    ) -> SecurityReviewResult | JSONResponse:
        try:
            model = build_security_model(active_settings, provider, x_allow_external_review)
        except ValueError:
            return JSONResponse(
                status_code=403,
                content={
                    "error": {
                        "code": "provider_not_enabled_or_consented",
                        "message": "Enable the provider and consent to external processing.",
                    }
                },
            )
        try:
            filename, data = await read_upload(request, ingestion.limits)
            snapshot = await run_in_threadpool(ingestion.ingest, filename, data)
            return await run_in_threadpool(security.run, snapshot, model)
        except IngestionError as exc:
            return ingestion_error(exc)

    return application


def ingestion_error(exc: IngestionError) -> JSONResponse:
    status = {
        IngestionCode.INVALID_MULTIPART: 400,
        IngestionCode.UNSAFE_FILENAME: 400,
        IngestionCode.UPLOAD_TOO_LARGE: 413,
        IngestionCode.TYPE_MISMATCH: 415,
        IngestionCode.UNSUPPORTED_FORMAT: 415,
        IngestionCode.PARSER_FAILURE: 503,
        IngestionCode.PARSER_TIMEOUT: 504,
    }.get(exc.issue.code, 422)
    return JSONResponse(status_code=status, content={"error": exc.issue.model_dump(mode="json")})


app = create_app()
