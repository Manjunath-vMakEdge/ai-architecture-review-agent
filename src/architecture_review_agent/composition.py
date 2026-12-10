"""Application dependency composition."""

from importlib.resources import files

from architecture_review_agent.adapters.bm25 import BM25
from architecture_review_agent.adapters.models.mock import MockReviewModel
from architecture_review_agent.adapters.models.openai import OpenAIReviewModel
from architecture_review_agent.adapters.standards_repository import JsonlStandardsRepository
from architecture_review_agent.adapters.subprocess_parser import SubprocessParser
from architecture_review_agent.application.ingest import IngestionService
from architecture_review_agent.application.retrieve import RetrievalService, policy_chunks
from architecture_review_agent.application.review import ReviewService
from architecture_review_agent.application.security import SecurityReviewService, SkillDefinition
from architecture_review_agent.config import ModelProvider, Settings
from architecture_review_agent.domain.standards import ChunkingConfig, RankingConfig
from architecture_review_agent.ports.model import ReviewModel


def build_ingestion_service(settings: Settings) -> IngestionService:
    return IngestionService(SubprocessParser(), settings.ingestion)


def build_review_service(settings: Settings) -> ReviewService:
    """Build configured dependencies, rejecting unimplemented external calls."""
    if settings.model_provider is not ModelProvider.MOCK and not external_review_configured(
        settings
    ):
        raise ValueError(
            f"Provider '{settings.model_provider.value}' is planned but not implemented; "
            "use AARA_MODEL_PROVIDER=mock."
        )
    return ReviewService(MockReviewModel())


def external_review_configured(settings: Settings) -> bool:
    return (
        settings.model_provider == ModelProvider.OPENAI
        and settings.allow_external_review
        and bool(settings.model_name and settings.model_name.strip())
        and bool(settings.openai_endpoint)
        and bool(settings.openai_api_key and settings.openai_api_key.get_secret_value().strip())
    )


def build_security_model(settings: Settings, provider: ModelProvider, consent: bool) -> ReviewModel:
    if provider == ModelProvider.MOCK:
        return MockReviewModel()
    if provider != ModelProvider.OPENAI or not consent or not external_review_configured(settings):
        raise ValueError(
            "External review requires an enabled provider and explicit disclosure consent."
        )
    assert settings.openai_endpoint and settings.openai_api_key and settings.model_name
    return OpenAIReviewModel(
        endpoint=settings.openai_endpoint,
        key=settings.openai_api_key.get_secret_value(),
        model=settings.model_name,
        timeout=settings.request_timeout_seconds,
        input_rate=settings.input_usd_per_million,
        output_rate=settings.output_usd_per_million,
    )


def build_security_service(settings: Settings) -> SecurityReviewService:
    corpus = JsonlStandardsRepository().load()
    chunks = policy_chunks(corpus, ChunkingConfig())
    assets = files("architecture_review_agent").joinpath("skills", "security")
    return SecurityReviewService(
        RetrievalService(corpus, chunks, BM25(chunks)),
        chunks,
        SkillDefinition.model_validate_json(assets.joinpath("skill.json").read_bytes()),
        assets.joinpath("instructions.txt").read_text(encoding="utf-8"),
        settings.review_budget,
        RankingConfig(top_k=8),
    )
