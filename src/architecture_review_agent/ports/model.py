"""Model execution port."""

from typing import Protocol

from architecture_review_agent.domain.security_review import ModelExecution, ModelReviewRequest


class ReviewModel(Protocol):
    """Provider-neutral contract for a structured review model."""

    def review(self, request: ModelReviewRequest) -> ModelExecution:
        """Return candidate output and adapter-owned execution metadata."""
        ...
