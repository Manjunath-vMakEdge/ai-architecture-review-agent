"""Core foundation behavior tests."""

import pytest
from pydantic import ValidationError

from architecture_review_agent.adapters.models.mock import MockReviewModel
from architecture_review_agent.application.review import ReviewService
from architecture_review_agent.composition import build_review_service
from architecture_review_agent.config import ModelProvider, Settings
from architecture_review_agent.domain.models import ReviewRequest, SourceReference


def test_mock_service_returns_valid_empty_result() -> None:
    service = ReviewService(MockReviewModel())
    request = ReviewRequest(document_id="synthetic-001", content="Synthetic only.")

    result = service.run(request)

    assert result.status == "foundation_check"
    assert result.findings == []
    assert result.metadata.input_tokens is None
    assert result.metadata.estimated_cost_usd is None


def test_source_reference_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        SourceReference(
            source_id="doc-1",
            locator="page 1",
            excerpt="synthetic",
            invented_field="not allowed",  # type: ignore[call-arg]
        )


def test_external_provider_fails_closed_until_implemented() -> None:
    settings = Settings(model_provider=ModelProvider.OPENAI, model_name="configured-at-runtime")

    with pytest.raises(ValueError, match="planned but not implemented"):
        build_review_service(settings)
