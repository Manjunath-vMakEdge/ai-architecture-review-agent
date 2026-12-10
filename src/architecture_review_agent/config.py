"""Environment-backed application configuration."""

from enum import StrEnum

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from architecture_review_agent.domain.documents import IngestionLimits
from architecture_review_agent.domain.security_review import ReviewBudget


class ModelProvider(StrEnum):
    """Supported provider choices, including planned integrations."""

    MOCK = "mock"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    BEDROCK = "bedrock"


class Settings(BaseSettings):
    """Process configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="AARA_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        env_nested_delimiter="__",
    )

    app_name: str = "AI Architecture Review Agent"
    environment: str = "local"
    log_level: str = "INFO"
    model_provider: ModelProvider = ModelProvider.MOCK
    model_name: str | None = None
    request_timeout_seconds: int = Field(default=60, ge=1, le=300)
    ingestion: IngestionLimits = Field(default_factory=IngestionLimits)
    review_budget: ReviewBudget = Field(default_factory=ReviewBudget)
    allow_external_review: bool = False
    openai_endpoint: str | None = None
    openai_api_key: SecretStr | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    input_usd_per_million: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    output_usd_per_million: float | None = Field(default=None, ge=0, allow_inf_nan=False)
