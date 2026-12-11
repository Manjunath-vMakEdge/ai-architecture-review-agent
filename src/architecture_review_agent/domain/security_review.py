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


class Applicability(StrEnum):
    APPLICABLE = "applicable"
    NOT_APPLICABLE = "not_applicable"
    UNKNOWN = "unknown"


class Satisfaction(StrEnum):
    SATISFIED = "satisfied"
    NOT_SATISFIED = "not_satisfied"
    DOCUMENTATION_GAP = "documentation_gap"
    CONFLICTING = "conflicting"
    UNKNOWN = "unknown"


class ExceptionStatus(StrEnum):
    NOT_APPLICABLE = "not_applicable"
    CONDITIONS_APPEAR_SATISFIED = "conditions_appear_satisfied"
    APPROVAL_OR_SCOPE_UNCERTAIN = "approval_or_scope_uncertain"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"


class SeverityConsistency(StrEnum):
    HUMAN_ASSESSMENT_REQUIRED = "human_assessment_required"
    UNCERTAIN_CONTROL_STATE = "uncertain_control_state"
    ELEVATED_INFORMATION_REQUEST = "elevated_information_request"


class ClaimAssessment(DocumentRecord):
    applicability: Applicability
    satisfaction: Satisfaction
    applicability_evidence: tuple[ArchitectureCitation, ...] = Field(max_length=5)
    contradicting_evidence: tuple[ArchitectureCitation, ...] = Field(max_length=5)
    exception_status: ExceptionStatus
    exception_evidence: tuple[ArchitectureCitation, ...] = Field(max_length=5)
    severity_rationale: Prose


class RequirementClause(DocumentRecord):
    requirement_id: str
    standard_id: str
    standard_version: str
    text: str


class CandidateFinding(DocumentRecord):
    classification: Classification
    severity: Severity
    requirement_id: str | None
    assessment: ClaimAssessment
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
    requirements: tuple[RequirementClause, ...] = ()


class ModelReviewRequest(DocumentRecord):
    skill: SkillContext
    instructions: str
    evidence: ReviewEvidence
    max_output_tokens: int


class ModelExecution(DocumentRecord):
    status: ModelStatus
    candidate_json: str | None = None
    metadata: ReviewMetadata
    reference_errors: tuple["ValidationOutcome", ...] = ()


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
    UNKNOWN_POLICY_ID = "unknown_policy_id"
    WRONG_POLICY_VERSION = "wrong_policy_version"
    ARCHITECTURE_SNAPSHOT_MISMATCH = "architecture_snapshot_mismatch"
    ARCHITECTURE_BLOCK_MISMATCH = "architecture_block_mismatch"
    ARCHITECTURE_EXCERPT_MISMATCH = "architecture_excerpt_mismatch"
    POLICY_SNAPSHOT_MISMATCH = "policy_snapshot_mismatch"
    POLICY_BLOCK_MISMATCH = "policy_block_mismatch"
    POLICY_EXCERPT_MISMATCH = "policy_excerpt_mismatch"
    REQUIREMENT_MISMATCH = "requirement_mismatch"
    OUT_OF_SCOPE = "out_of_scope"
    NO_CONFLICT = "no_conflict"
    REFERENCE_MALFORMED = "reference_malformed"
    REFERENCE_UNKNOWN = "reference_unknown"
    REFERENCE_OUT_OF_SCOPE = "reference_out_of_scope"
    REFERENCE_WRONG_KIND = "reference_wrong_kind"

    @property
    def structural_failure(self) -> bool:
        return self in {self.INVALID_BATCH, self.INVALID_CANDIDATE, self.REFERENCE_MALFORMED}


class DispositionReason(StrEnum):
    CONTRADICTING_EVIDENCE = "contradicting_evidence"
    APPLICABILITY_UNESTABLISHED = "applicability_unestablished"
    EXCEPTION_UNCERTAIN = "exception_uncertain"
    CONTROL_STATE_UNESTABLISHED = "control_state_unestablished"
    MISSING_SUPPORT = "missing_support"


class ValidationStage(StrEnum):
    SCHEMA = "schema_parsing"
    RESOLUTION = "handle_resolution"
    CANONICAL = "canonical_citation"
    DISPOSITION = "disposition"


class DecisionReason(StrEnum):
    RETAINED_AS_PROPOSED = "retained_as_proposed"
    UNRESOLVED_EVIDENCE_ROLE_CONFLICT = "unresolved_evidence_role_conflict"
    CLARIFICATION_REQUIRED = "clarification_required"
    POLICY_NOT_APPLICABLE = "policy_not_applicable"
    EXCEPTION_APPEARS_SATISFIED = "exception_appears_satisfied"
    REQUIREMENT_REPORTED_SATISFIED = "requirement_reported_satisfied"
    NONMANDATORY_REQUIREMENT = "nonmandatory_requirement"
    DUPLICATE_FINDING = "duplicate_finding"


class AssessmentInconsistency(StrEnum):
    IDENTICAL_EVIDENCE_IN_OPPOSING_ROLES = "identical_evidence_in_opposing_roles"
    VIOLATION_WITH_SATISFIED_REQUIREMENT = "violation_with_satisfied_requirement"
    VIOLATION_WITH_INAPPLICABLE_POLICY = "violation_with_inapplicable_policy"
    VIOLATION_WITH_SATISFIED_EXCEPTION = "violation_with_satisfied_exception"
    DECISIVE_STATE_WITH_CONTRARY_EVIDENCE = "decisive_state_with_contrary_evidence"


class DispositionDiagnostic(DocumentRecord):
    standard_id: str
    requirement_id: str | None
    applicability: Applicability
    satisfaction: Satisfaction
    exception_status: ExceptionStatus
    has_contradicting_evidence: bool
    has_distinct_contrary_evidence: bool | None = None
    proposed_severity: Severity
    reason: DecisionReason
    inconsistencies: tuple[AssessmentInconsistency, ...] = ()


class ValidationOutcome(DocumentRecord):
    candidate_number: int
    code: ValidationCode
    references_valid: bool | None = None
    original_classification: Classification | None = None
    final_classification: Classification | None = None
    disposition_reasons: tuple[DispositionReason, ...] = ()
    stage: ValidationStage | None = None
    field_path: str | None = None
    expected_kind: str | None = None
    actual_kind: str | None = None
    registry_member: bool | None = None
    disposition: DispositionDiagnostic | None = None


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
    original_classification: Classification | None = None
    requirement_id: str | None = None
    assessment: ClaimAssessment | None = None
    disposition_reasons: tuple[DispositionReason, ...] = ()
    evidence_role_conflict: AssessmentInconsistency | None = None
    policy_severity_guidance: str | None = None
    severity_consistency: SeverityConsistency | None = None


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
