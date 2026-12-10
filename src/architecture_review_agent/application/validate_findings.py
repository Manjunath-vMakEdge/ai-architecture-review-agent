"""Structural and exact-source validation. Semantic support remains a human decision."""

import json

from pydantic import ValidationError

from architecture_review_agent.application.ingest import digest
from architecture_review_agent.domain.security_review import (
    CandidateFinding,
    Classification,
    PolicyField,
    ReviewEvidence,
    ValidatedFinding,
    ValidationCode,
    ValidationOutcome,
)
from architecture_review_agent.domain.standards import RequirementType

MAX_RESPONSE_BYTES = 120_000


def validate_candidates(
    payload: str | None,
    evidence: ReviewEvidence,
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
        return (), (ValidationOutcome(candidate_number=0, code=ValidationCode.INVALID_BATCH),)

    blocks = {item.block_id: item for item in evidence.blocks}
    policies = {
        (item.standard.standard_id, item.standard.version): item for item in evidence.policies
    }
    findings: list[ValidatedFinding] = []
    outcomes: list[ValidationOutcome] = []
    seen: set[str] = set()
    for number, raw in enumerate(batch["findings"], 1):
        references: bool | None = None
        try:
            candidate = CandidateFinding.model_validate(raw)
        except ValidationError:
            code = ValidationCode.INVALID_CANDIDATE
        else:
            keys = {(ref.standard_id, ref.version) for ref in candidate.policy_evidence}
            if len(keys) != 1:
                code = ValidationCode.MIXED_POLICIES
            elif any(
                ref.snapshot_id != evidence.snapshot_id
                or ref.block_id not in blocks
                or not ref.excerpt.strip()
                or ref.excerpt not in blocks[ref.block_id].text
                for ref in candidate.architecture_evidence
            ):
                code, references = ValidationCode.INVALID_ARCHITECTURE, False
            else:
                key = next(iter(keys))
                policy = policies.get(key)
                if policy is None or any(
                    ref.snapshot_id != policy.source.snapshot_id
                    or ref.block_id != policy.source.block_id
                    or not ref.excerpt.strip()
                    or ref.excerpt not in getattr(policy.standard, ref.field.value)
                    for ref in candidate.policy_evidence
                ):
                    code, references = ValidationCode.INVALID_POLICY, False
                else:
                    references = True
                    finding_id = digest(
                        [
                            evidence.snapshot_id,
                            key,
                            candidate.classification,
                            sorted({ref.block_id for ref in candidate.architecture_evidence}),
                        ]
                    )
                    violation = candidate.classification == Classification.POTENTIAL_VIOLATION
                    if violation and policy.standard.requirement_type != RequirementType.MANDATORY:
                        code = ValidationCode.NONMANDATORY_VIOLATION
                    elif violation and (
                        not candidate.architecture_evidence
                        or not any(
                            ref.field == PolicyField.REQUIREMENT
                            for ref in candidate.policy_evidence
                        )
                    ):
                        code = ValidationCode.MISSING_VIOLATION_EVIDENCE
                    elif finding_id in seen:
                        code = ValidationCode.DUPLICATE
                    else:
                        code = ValidationCode.ACCEPTED
                        seen.add(finding_id)
                        findings.append(
                            ValidatedFinding(
                                finding_id=finding_id,
                                classification=candidate.classification,
                                proposed_severity=candidate.severity,
                                standard_id=key[0],
                                standard_version=key[1],
                                architecture_evidence=candidate.architecture_evidence,
                                architecture_locators=tuple(
                                    blocks[ref.block_id].locator
                                    for ref in candidate.architecture_evidence
                                ),
                                policy_evidence=candidate.policy_evidence,
                                policy_locator=policy.source.locator,
                                explanation=candidate.explanation,
                                recommendation=candidate.recommendation,
                            )
                        )
        outcomes.append(
            ValidationOutcome(candidate_number=number, code=code, references_valid=references)
        )
    return tuple(findings), tuple(outcomes)
