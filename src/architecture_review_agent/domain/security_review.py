"""Trust boundaries for candidate generation and application-owned review results."""

from enum import StrEnum
from typing import Annotated

from pydantic import Field, StringConstraints

from architecture_review_agent.domain.documents import (
    ContentBlock,
    DocumentRecord,
    ExtractionWarning,
    Sha256,
    SourceLocator,
)
from architecture_review_agent.domain.models import ReviewMetadata, Severity
from architecture_review_agent.domain.standards import PolicyChunk, RankingConfig, RetrievalMode

Excerpt = Annotated[str, StringConstraints(min_length=1, max_length=1200)]
Prose = Annotated[str, StringConstraints(min_length=1, max_length=1200, strip_whitespace=True)]


class Classification(StrEnum):
    POTENTIAL_VIOLATION = "potential_violation"
    MISSING_INFORMATION = "missing_information"
    ADVISORY = "advisory"


class ReviewStatus(StrEnum):
    MOCK = "mock_preview"
    COMPLETED = "completed"
    PARTIAL = "partial"
    INELIGIBLE = "ineligible"
    FAILED = "failed"


class ModelStatus(StrEnum):
    MOCK = "mock"
    SUCCESS = "success"
    REFUSED = "refused"
    INVALID_OUTPUT = "invalid_output"
    OUTPUT_LIMIT = "output_limit"
    UNAVAILABLE = "unavailable"
    TIMEOUT = "timeout"


class PolicyField(StrEnum):
    REQUIREMENT = "requirement"
    APPLICABILITY = "applicability"
    EXCEPTIONS = "exceptions"


class ArchitectureCitation(DocumentRecord):
    snapshot_id: Sha256
    block_id: Sha256
    excerpt: Excerpt


class PolicyCitation(DocumentRecord):
    standard_id: str
    version: str
    snapshot_id: Sha256
    block_id: Sha256
    field: PolicyField
    excerpt: Excerpt


class CandidateFinding(DocumentRecord):
    classification: Classification
    severity: Severity
    architecture_evidence: tuple[ArchitectureCitation, ...] = Field(max_length=5)
    policy_evidence: tuple[PolicyCitation, ...] = Field(min_length=1, max_length=5)
    explanation: Prose
    recommendation: Prose


class CandidateBatch(DocumentRecord):
    findings: tuple[CandidateFinding, ...] = Field(max_length=20)


class SkillContext(DocumentRecord):
    skill_id: str
    version: str
    instructions_sha256: Sha256
    schema_version: str


class ReviewBudget(DocumentRecord):
    max_input_bytes: int = Field(default=56_000, ge=500, le=100_000)
    max_blocks: int = Field(default=40, ge=1, le=120)
    max_policies: int = Field(default=16, ge=1, le=40)
    max_output_tokens: int = Field(default=4000, ge=256, le=8000)


class ReviewEvidence(DocumentRecord):
    snapshot_id: Sha256
    blocks: tuple[ContentBlock, ...]
    policies: tuple[PolicyChunk, ...]
    warnings: tuple[ExtractionWarning, ...]


class ModelReviewRequest(DocumentRecord):
    skill: SkillContext
    instructions: str
    evidence: ReviewEvidence
    max_output_tokens: int


class ModelExecution(DocumentRecord):
    status: ModelStatus
    candidate_json: str | None = None
    metadata: ReviewMetadata


class ValidationCode(StrEnum):
    ACCEPTED = "accepted_for_human_review"
    INVALID_BATCH = "invalid_batch"
    INVALID_CANDIDATE = "invalid_candidate"
    INVALID_ARCHITECTURE = "invalid_architecture_reference"
    INVALID_POLICY = "invalid_policy_reference"
    MIXED_POLICIES = "mixed_policy_references"
    MISSING_VIOLATION_EVIDENCE = "missing_violation_evidence"
    NONMANDATORY_VIOLATION = "nonmandatory_violation"
    DUPLICATE = "duplicate"


class ValidationOutcome(DocumentRecord):
    candidate_number: int
    code: ValidationCode
    references_valid: bool | None = None


class SemanticSupport(StrEnum):
    HUMAN_REVIEW_REQUIRED = "human_review_required"


class ValidatedFinding(DocumentRecord):
    finding_id: Sha256
    classification: Classification
    proposed_severity: Severity
    standard_id: str
    standard_version: str
    architecture_evidence: tuple[ArchitectureCitation, ...]
    architecture_locators: tuple[SourceLocator, ...]
    policy_evidence: tuple[PolicyCitation, ...]
    policy_locator: SourceLocator
    semantic_support: SemanticSupport = SemanticSupport.HUMAN_REVIEW_REQUIRED
    explanation: str
    recommendation: str


class PreparedReview(DocumentRecord):
    skill: SkillContext
    corpus_fingerprint: Sha256
    evidence: ReviewEvidence
    limitations: tuple[str, ...]
    retrieval_mode: RetrievalMode = RetrievalMode.LEXICAL
    ranking: RankingConfig
    budget: ReviewBudget
    mandatory_policy_ids: tuple[str, ...]


class SecurityReviewResult(DocumentRecord):
    review_id: str
    status: ReviewStatus
    snapshot_id: Sha256
    skill: SkillContext
    corpus_fingerprint: Sha256
    retrieval_mode: RetrievalMode
    ranking: RankingConfig
    budget: ReviewBudget
    model_status: ModelStatus | None
    metadata: ReviewMetadata | None
    policies: tuple[PolicyChunk, ...]
    covered_block_ids: tuple[Sha256, ...]
    findings: tuple[ValidatedFinding, ...] = ()
    validation: tuple[ValidationOutcome, ...] = ()
    limitations: tuple[str, ...]
