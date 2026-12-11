"""Validate citation integrity and consistency without verifying semantic truth."""

import json
from collections.abc import Mapping

from pydantic import ValidationError

from architecture_review_agent.application.ingest import digest
from architecture_review_agent.domain.models import Severity
from architecture_review_agent.domain.security_review import (
    Applicability,
    ArchitectureCitation,
    AssessmentInconsistency,
    CandidateFinding,
    Classification,
    DecisionReason,
    DispositionDiagnostic,
    DispositionReason,
    ExceptionStatus,
    PolicyField,
    ReviewEvidence,
    Satisfaction,
    SeverityConsistency,
    ValidatedFinding,
    ValidationCode,
    ValidationOutcome,
    ValidationStage,
)
from architecture_review_agent.domain.standards import PolicyChunk, RequirementType

MAX_RESPONSE_BYTES = 120_000


def _reference_error(
    candidate: CandidateFinding,
    evidence: ReviewEvidence,
    policy: PolicyChunk,
) -> tuple[ValidationCode, str, str] | None:
    blocks = {item.block_id: item for item in evidence.blocks}
    assessment = candidate.assessment
    for role, refs in (
        ("architecture_evidence", candidate.architecture_evidence),
        ("assessment.applicability_evidence", assessment.applicability_evidence),
        ("assessment.contradicting_evidence", assessment.contradicting_evidence),
        ("assessment.exception_evidence", assessment.exception_evidence),
    ):
        for index, ref in enumerate(refs):
            path = f"{role}[{index}]"
            if ref.snapshot_id != evidence.snapshot_id:
                return ValidationCode.ARCHITECTURE_SNAPSHOT_MISMATCH, path + ".snapshot_id", "A"
            if ref.block_id not in blocks:
                return ValidationCode.ARCHITECTURE_BLOCK_MISMATCH, path + ".block_id", "A"
            if not ref.excerpt.strip() or ref.excerpt not in blocks[ref.block_id].text:
                return ValidationCode.ARCHITECTURE_EXCERPT_MISMATCH, path + ".excerpt", "A"
    for index, policy_ref in enumerate(candidate.policy_evidence):
        path = f"policy_evidence[{index}]"
        if policy_ref.snapshot_id != policy.source.snapshot_id:
            return ValidationCode.POLICY_SNAPSHOT_MISMATCH, path + ".snapshot_id", "P"
        if policy_ref.block_id != policy.source.block_id:
            return ValidationCode.POLICY_BLOCK_MISMATCH, path + ".block_id", "P"
        if not policy_ref.excerpt.strip() or policy_ref.excerpt not in getattr(
            policy.standard, policy_ref.field.value
        ):
            return ValidationCode.POLICY_EXCERPT_MISMATCH, path + ".excerpt", "P"
    clauses = tuple(
        clause
        for clause in evidence.requirements
        if (clause.standard_id, clause.standard_version)
        == (policy.standard.standard_id, policy.standard.version)
    )
    if clauses or candidate.requirement_id is not None:
        clause = next(
            (item for item in clauses if item.requirement_id == candidate.requirement_id), None
        )
        if clause is None or not any(
            ref.field == PolicyField.REQUIREMENT and clause.text in ref.excerpt
            for ref in candidate.policy_evidence
        ):
            return ValidationCode.REQUIREMENT_MISMATCH, "requirement_handle", "R"
    return None


def _disposition(
    c: CandidateFinding,
    policy: PolicyChunk,
    *,
    has_distinct_contrary_evidence: bool,
) -> tuple[ValidationCode, DecisionReason, tuple[DispositionReason, ...]]:
    a = c.assessment
    fields = {ref.field for ref in c.policy_evidence}
    scope_supported = bool(a.applicability_evidence) and any(
        ref.field == PolicyField.APPLICABILITY and ref.excerpt == policy.standard.applicability
        for ref in c.policy_evidence
    )
    conflict = has_distinct_contrary_evidence or a.satisfaction == Satisfaction.CONFLICTING
    if a.applicability == Applicability.NOT_APPLICABLE and scope_supported and not conflict:
        return ValidationCode.OUT_OF_SCOPE, DecisionReason.POLICY_NOT_APPLICABLE, ()
    exception_supported = bool(a.exception_evidence) and any(
        ref.field == PolicyField.EXCEPTIONS and ref.excerpt == policy.standard.exceptions
        for ref in c.policy_evidence
    )
    if (
        a.exception_status == ExceptionStatus.CONDITIONS_APPEAR_SATISFIED
        and exception_supported
        and not conflict
    ):
        return ValidationCode.NO_CONFLICT, DecisionReason.EXCEPTION_APPEARS_SATISFIED, ()
    if c.classification == Classification.POTENTIAL_VIOLATION:
        if policy.standard.requirement_type != RequirementType.MANDATORY:
            return (
                ValidationCode.NONMANDATORY_VIOLATION,
                DecisionReason.NONMANDATORY_REQUIREMENT,
                (),
            )
        if a.satisfaction == Satisfaction.SATISFIED and not conflict:
            return ValidationCode.NO_CONFLICT, DecisionReason.REQUIREMENT_REPORTED_SATISFIED, ()
    reasons = []
    if conflict:
        reasons.append(DispositionReason.CONTRADICTING_EVIDENCE)
    if c.classification == Classification.POTENTIAL_VIOLATION:
        if a.applicability != Applicability.APPLICABLE or not scope_supported:
            reasons.append(DispositionReason.APPLICABILITY_UNESTABLISHED)
        if a.satisfaction != Satisfaction.NOT_SATISFIED:
            reasons.append(DispositionReason.CONTROL_STATE_UNESTABLISHED)
        if not c.architecture_evidence or PolicyField.REQUIREMENT not in fields:
            reasons.append(DispositionReason.MISSING_SUPPORT)
    if a.exception_status != ExceptionStatus.NOT_APPLICABLE or (
        c.classification == Classification.POTENTIAL_VIOLATION and not exception_supported
    ):
        reasons.append(DispositionReason.EXCEPTION_UNCERTAIN)
    decision = (
        DecisionReason.CLARIFICATION_REQUIRED if reasons else DecisionReason.RETAINED_AS_PROPOSED
    )
    return ValidationCode.ACCEPTED, decision, tuple(reasons)


def _evidence_identity(reference: ArchitectureCitation) -> tuple[str, str, str]:
    return reference.snapshot_id, reference.block_id, reference.excerpt


def _inconsistencies(candidate: CandidateFinding) -> tuple[AssessmentInconsistency, ...]:
    assessment = candidate.assessment
    flags = []
    if candidate.classification == Classification.POTENTIAL_VIOLATION:
        if assessment.satisfaction == Satisfaction.SATISFIED:
            flags.append(AssessmentInconsistency.VIOLATION_WITH_SATISFIED_REQUIREMENT)
        if assessment.applicability == Applicability.NOT_APPLICABLE:
            flags.append(AssessmentInconsistency.VIOLATION_WITH_INAPPLICABLE_POLICY)
        if assessment.exception_status == ExceptionStatus.CONDITIONS_APPEAR_SATISFIED:
            flags.append(AssessmentInconsistency.VIOLATION_WITH_SATISFIED_EXCEPTION)
    if assessment.contradicting_evidence and assessment.satisfaction in {
        Satisfaction.SATISFIED,
        Satisfaction.NOT_SATISFIED,
    }:
        flags.append(AssessmentInconsistency.DECISIVE_STATE_WITH_CONTRARY_EVIDENCE)
    return tuple(flags)


def validate_candidates(
    payload: str | None,
    evidence: ReviewEvidence,
    reference_errors: Mapping[int, ValidationOutcome] | None = None,
) -> tuple[tuple[ValidatedFinding, ...], tuple[ValidationOutcome, ...]]:
    try:
        if payload is None or len(payload.encode()) > MAX_RESPONSE_BYTES:
            raise ValueError
        batch = json.loads(payload)
        if (
            not isinstance(batch, dict)
            or set(batch) != {"findings"}
            or not isinstance(batch["findings"], list)
            or len(batch["findings"]) > 20
        ):
            raise ValueError
    except (ValueError, RecursionError):
        return (), (
            ValidationOutcome(
                candidate_number=0,
                code=ValidationCode.INVALID_BATCH,
                stage=ValidationStage.SCHEMA,
                field_path="findings",
            ),
        )

    blocks = {item.block_id: item for item in evidence.blocks}
    policies = {
        (item.standard.standard_id, item.standard.version): item for item in evidence.policies
    }
    policy_ids = {key[0] for key in policies}
    findings: list[ValidatedFinding] = []
    outcomes: list[ValidationOutcome] = []
    seen: set[str] = set()
    for number, raw in enumerate(batch["findings"], 1):
        if reference_errors and number in reference_errors:
            outcomes.append(reference_errors[number])
            continue
        try:
            candidate = CandidateFinding.model_validate(raw)
        except ValidationError:
            outcomes.append(
                ValidationOutcome(
                    candidate_number=number,
                    code=ValidationCode.INVALID_CANDIDATE,
                    stage=ValidationStage.SCHEMA,
                )
            )
            continue
        keys = {(ref.standard_id, ref.version) for ref in candidate.policy_evidence}
        if len(keys) != 1:
            outcomes.append(
                ValidationOutcome(
                    candidate_number=number,
                    code=ValidationCode.MIXED_POLICIES,
                    stage=ValidationStage.CANONICAL,
                    field_path="policy_evidence",
                    expected_kind="P",
                    original_classification=candidate.classification,
                )
            )
            continue
        key = next(iter(keys))
        policy = policies.get(key)
        error: tuple[ValidationCode, str, str] | None
        if policy is None:
            error = (
                (ValidationCode.WRONG_POLICY_VERSION, "policy_evidence[0].version", "P")
                if key[0] in policy_ids
                else (ValidationCode.UNKNOWN_POLICY_ID, "policy_evidence[0].standard_id", "P")
            )
        else:
            error = _reference_error(candidate, evidence, policy)
        if error is not None:
            error_code, field_path, kind = error
            outcomes.append(
                ValidationOutcome(
                    candidate_number=number,
                    code=error_code,
                    stage=ValidationStage.CANONICAL,
                    field_path=field_path,
                    expected_kind=kind,
                    references_valid=False,
                    original_classification=candidate.classification,
                )
            )
            continue
        assert policy is not None
        # Roles are model assignments. Compare only exact, already validated citations.
        supporting = {_evidence_identity(ref) for ref in candidate.architecture_evidence}
        contrary = {_evidence_identity(ref) for ref in candidate.assessment.contradicting_evidence}
        has_distinct_contrary = bool(contrary - supporting)
        role_conflict = (
            AssessmentInconsistency.IDENTICAL_EVIDENCE_IN_OPPOSING_ROLES
            if supporting & contrary
            else None
        )
        code, decision, reasons = _disposition(
            candidate, policy, has_distinct_contrary_evidence=has_distinct_contrary
        )
        classification = Classification.MISSING_INFORMATION if reasons else candidate.classification
        if (
            role_conflict
            and decision == DecisionReason.RETAINED_AS_PROPOSED
            and (classification == Classification.POTENTIAL_VIOLATION)
        ):
            decision = DecisionReason.UNRESOLVED_EVIDENCE_ROLE_CONFLICT
        finding_id = digest(
            [
                evidence.snapshot_id,
                key,
                candidate.requirement_id,
                classification,
                sorted({ref.block_id for ref in candidate.architecture_evidence}),
            ]
        )
        if code == ValidationCode.ACCEPTED and finding_id in seen:
            code = ValidationCode.DUPLICATE
            decision = DecisionReason.DUPLICATE_FINDING
        if code == ValidationCode.ACCEPTED:
            seen.add(finding_id)
            severity = SeverityConsistency.HUMAN_ASSESSMENT_REQUIRED
            if classification == Classification.MISSING_INFORMATION:
                severity = (
                    SeverityConsistency.ELEVATED_INFORMATION_REQUEST
                    if candidate.severity in {Severity.HIGH, Severity.CRITICAL}
                    else SeverityConsistency.UNCERTAIN_CONTROL_STATE
                )
            findings.append(
                ValidatedFinding(
                    finding_id=finding_id,
                    classification=classification,
                    proposed_severity=candidate.severity,
                    standard_id=key[0],
                    standard_version=key[1],
                    architecture_evidence=candidate.architecture_evidence,
                    architecture_locators=tuple(
                        blocks[ref.block_id].locator for ref in candidate.architecture_evidence
                    ),
                    policy_evidence=candidate.policy_evidence,
                    policy_locator=policy.source.locator,
                    explanation=candidate.explanation,
                    recommendation=(
                        "Clarify the control state, applicability, or exception evidence "
                        "before treating this claim as a potential violation."
                        if reasons and classification != candidate.classification
                        else candidate.recommendation
                    ),
                    original_classification=candidate.classification,
                    requirement_id=candidate.requirement_id,
                    assessment=candidate.assessment,
                    disposition_reasons=reasons,
                    evidence_role_conflict=role_conflict,
                    policy_severity_guidance=policy.standard.severity_guidance,
                    severity_consistency=severity,
                )
            )
        flags = _inconsistencies(candidate)
        if role_conflict:
            flags += (role_conflict,)
        outcomes.append(
            ValidationOutcome(
                candidate_number=number,
                code=code,
                stage=ValidationStage.DISPOSITION,
                references_valid=True,
                original_classification=candidate.classification,
                final_classification=classification
                if code in {ValidationCode.ACCEPTED, ValidationCode.DUPLICATE}
                else None,
                disposition_reasons=reasons,
                disposition=DispositionDiagnostic(
                    standard_id=policy.standard.standard_id,
                    requirement_id=candidate.requirement_id,
                    applicability=candidate.assessment.applicability,
                    satisfaction=candidate.assessment.satisfaction,
                    exception_status=candidate.assessment.exception_status,
                    has_contradicting_evidence=bool(candidate.assessment.contradicting_evidence),
                    has_distinct_contrary_evidence=has_distinct_contrary,
                    proposed_severity=candidate.severity,
                    reason=decision,
                    inconsistencies=flags,
                ),
            )
        )
    return tuple(findings), tuple(outcomes)
