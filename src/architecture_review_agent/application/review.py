"""Review orchestration use case."""

from uuid import uuid4

from architecture_review_agent.domain.models import ReviewMetadata, ReviewRequest, ReviewResult
from architecture_review_agent.ports.model import ReviewModel


class ReviewService:
    """Coordinates a review independently of transport and provider details."""

    def __init__(self, model: ReviewModel) -> None:
        # Kept for callers constructing the legacy foundation endpoint.
        del model

    def run(self, request: ReviewRequest) -> ReviewResult:
        """Preserve the legacy endpoint's non-evaluative behavior."""
        return ReviewResult(
            review_id=f"mock-{uuid4()}",
            status="foundation_check",
            summary=f"Accepted synthetic document '{request.document_id}'. "
            "No architecture analysis was performed by the mock adapter.",
            metadata=ReviewMetadata(
                provider="mock", model="deterministic-foundation-v1", latency_ms=0
            ),
        )
