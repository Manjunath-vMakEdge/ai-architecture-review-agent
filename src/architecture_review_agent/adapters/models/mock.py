"""Deterministic no-network model for local development and tests."""

from architecture_review_agent.domain.models import ReviewMetadata
from architecture_review_agent.domain.security_review import (
    ModelExecution,
    ModelReviewRequest,
    ModelStatus,
)


class MockReviewModel:
    """Proves application wiring without making assessment claims."""

    def review(self, request: ModelReviewRequest) -> ModelExecution:
        return ModelExecution(
            status=ModelStatus.MOCK,
            metadata=ReviewMetadata(
                provider="mock",
                model="deterministic-foundation-v1",
                latency_ms=0,
            ),
        )
