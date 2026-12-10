"""Typed review contracts shared across entry points and adapters."""

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class FindingKind(StrEnum):
    """Evidence status of a finding."""

    VERIFIED_VIOLATION = "verified_violation"
    MISSING_INFORMATION = "missing_information"
    ADVISORY = "advisory"


class Severity(StrEnum):
    """Business impact assigned after evidence validation."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class SourceReference(BaseModel):
    """Stable pointer to evidence in a source artifact."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    source_id: str = Field(min_length=1)
    locator: str = Field(min_length=1, description="Page, heading, paragraph, or line range")
    excerpt: str = Field(min_length=1, max_length=2_000)


class Finding(BaseModel):
    """A review finding before human disposition."""

    model_config = ConfigDict(extra="forbid")

    finding_id: str = Field(min_length=1)
    skill: str = Field(min_length=1)
    kind: FindingKind
    severity: Severity
    standard_id: str | None = None
    architecture_evidence: list[SourceReference] = Field(default_factory=list)
    policy_evidence: list[SourceReference] = Field(default_factory=list)
    explanation: str = Field(min_length=1)
    recommendation: str = Field(min_length=1)


class ReviewRequest(BaseModel):
    """Normalized input used by the foundation review endpoint."""

    model_config = ConfigDict(extra="forbid")

    document_id: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=100_000)


class ReviewMetadata(BaseModel):
    """Execution metadata safe to expose to a caller."""

    model_config = ConfigDict(extra="forbid")

    provider: str
    model: str
    latency_ms: int = Field(ge=0)
    input_tokens: int | None = Field(default=None, ge=0)
    output_tokens: int | None = Field(default=None, ge=0)
    estimated_cost_usd: float | None = Field(default=None, ge=0)
    provider_request_id: str | None = None


class ReviewResult(BaseModel):
    """Validated result returned by review orchestration."""

    model_config = ConfigDict(extra="forbid")

    review_id: str = Field(min_length=1)
    status: str
    summary: str
    findings: list[Finding] = Field(default_factory=list)
    metadata: ReviewMetadata
