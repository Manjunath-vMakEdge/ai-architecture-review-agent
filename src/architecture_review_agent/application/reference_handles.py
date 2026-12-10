"""Wire-only references scoped to a single model request."""

import json
from collections.abc import Collection
from dataclasses import dataclass
from types import MappingProxyType
from typing import Annotated, Any

from pydantic import Field, StringConstraints, ValidationError

from architecture_review_agent.application.ingest import digest
from architecture_review_agent.domain.documents import ContentBlock, DocumentRecord
from architecture_review_agent.domain.models import Severity
from architecture_review_agent.domain.security_review import (
    Applicability,
    ArchitectureCitation,
    CandidateFinding,
    ClaimAssessment,
    Classification,
    ExceptionStatus,
    Excerpt,
    PolicyCitation,
    PolicyField,
    Prose,
    RequirementClause,
    ReviewEvidence,
    Satisfaction,
    ValidationCode,
    ValidationOutcome,
    ValidationStage,
)
from architecture_review_agent.domain.standards import PolicyChunk

Handle = Annotated[str, StringConstraints(pattern=r"^[APR][0-9]{1,3}-[a-f0-9]{12}$")]


class WireArchitectureCitation(DocumentRecord):
    handle: Handle
    excerpt: Excerpt


class WirePolicyCitation(WireArchitectureCitation):
    field: PolicyField


class WireAssessment(DocumentRecord):
    applicability: Applicability
    satisfaction: Satisfaction
    applicability_evidence: tuple[WireArchitectureCitation, ...] = Field(max_length=5)
    contradicting_evidence: tuple[WireArchitectureCitation, ...] = Field(max_length=5)
    exception_status: ExceptionStatus
    exception_evidence: tuple[WireArchitectureCitation, ...] = Field(max_length=5)
    severity_rationale: Prose


class WireCandidate(DocumentRecord):
    classification: Classification
    severity: Severity
    requirement_handle: Handle | None
    assessment: WireAssessment
    architecture_evidence: tuple[WireArchitectureCitation, ...] = Field(max_length=5)
    policy_evidence: tuple[WirePolicyCitation, ...] = Field(min_length=1, max_length=5)
    explanation: Prose
    recommendation: Prose


class WireBatch(DocumentRecord):
    findings: tuple[WireCandidate, ...] = Field(max_length=20)


class ReferenceError(ValueError):
    def __init__(
        self, code: ValidationCode, path: str, expected: str, actual: str, member: bool
    ) -> None:
        super().__init__(code.value)
        self.code = code
        self.path = path
        self.expected = expected
        self.actual = actual
        self.member = member


@dataclass(frozen=True)
class ReferenceRegistry:
    snapshot_id: str
    scope: str
    architecture: MappingProxyType[str, ContentBlock]
    policies: MappingProxyType[str, PolicyChunk]
    requirements: MappingProxyType[str, RequirementClause]

    @classmethod
    def build(cls, evidence: ReviewEvidence, execution_scope: str) -> "ReferenceRegistry":
        scope = digest([execution_scope, evidence.model_dump(mode="json")])[:12]
        return cls(
            evidence.snapshot_id,
            scope,
            MappingProxyType(
                {f"A{i}-{scope}": block for i, block in enumerate(evidence.blocks, 1)}
            ),
            MappingProxyType(
                {f"P{i}-{scope}": policy for i, policy in enumerate(evidence.policies, 1)}
            ),
            MappingProxyType(
                {f"R{i}-{scope}": clause for i, clause in enumerate(evidence.requirements, 1)}
            ),
        )

    def packet(self, evidence: ReviewEvidence) -> str:
        requirements: dict[tuple[str, str], list[dict[str, str]]] = {}
        for handle, clause in self.requirements.items():
            key = (clause.standard_id, clause.standard_version)
            requirements.setdefault(key, []).append({"handle": handle, "text": clause.text})
        return json.dumps(
            {
                "architecture": [
                    {
                        "handle": handle,
                        "text": block.text,
                        "kind": block.kind,
                        "locator": block.locator.model_dump(mode="json", exclude_none=True),
                    }
                    for handle, block in self.architecture.items()
                ],
                "policies": [
                    {
                        "handle": handle,
                        "standard": item.standard.model_dump(mode="json"),
                        "requirements": requirements.get(
                            (item.standard.standard_id, item.standard.version), []
                        ),
                    }
                    for handle, item in self.policies.items()
                ],
                "warnings": [warning.model_dump(mode="json") for warning in evidence.warnings],
            },
            ensure_ascii=False,
            separators=(",", ":"),
        )

    def schema(self) -> dict[str, Any]:
        """Bind strict Structured Outputs choices to this request's evidence."""
        schema = WireBatch.model_json_schema()
        defs = schema["$defs"]
        if not self.architecture or not self.policies:
            # No findings can have both required architecture context and a policy source.
            return {
                "type": "object",
                "additionalProperties": False,
                "required": ["findings"],
                "properties": {
                    "findings": {"type": "array", "maxItems": 0, "items": {"type": "null"}}
                },
            }

        def allowed(handles: Collection[str], description: str) -> dict[str, Any]:
            return {"type": "string", "enum": list(handles), "description": description}

        defs["WireArchitectureCitation"]["properties"]["handle"] = allowed(
            self.architecture, "Select an architecture block handle for this evidence excerpt."
        )
        defs["WirePolicyCitation"]["properties"]["handle"] = allowed(
            self.policies, "Select a policy source handle for the named policy field."
        )
        requirement: dict[str, Any] = {"type": "null"}
        if self.requirements:
            requirement = {
                "anyOf": [
                    allowed(self.requirements, "Select a requirement handle from the same policy."),
                    requirement,
                ]
            }
        defs["WireCandidate"]["properties"]["requirement_handle"] = requirement
        return schema

    def _check(self, handle: str, kind: str, handles: Collection[str], path: str) -> None:
        member = any(
            handle in items for items in (self.architecture, self.policies, self.requirements)
        )
        actual = handle[0]
        if not handle.endswith("-" + self.scope):
            raise ReferenceError(ValidationCode.REFERENCE_OUT_OF_SCOPE, path, kind, actual, member)
        if not handle.startswith(kind):
            raise ReferenceError(ValidationCode.REFERENCE_WRONG_KIND, path, kind, actual, member)
        if handle not in handles:
            raise ReferenceError(ValidationCode.REFERENCE_UNKNOWN, path, kind, actual, member)

    def resolve(self, raw: WireCandidate) -> CandidateFinding:
        def arch(
            refs: tuple[WireArchitectureCitation, ...], path: str
        ) -> tuple[ArchitectureCitation, ...]:
            citations = []
            for index, ref in enumerate(refs):
                self._check(ref.handle, "A", self.architecture, f"{path}[{index}].handle")
                block = self.architecture[ref.handle]
                citations.append(
                    ArchitectureCitation(
                        snapshot_id=self.snapshot_id,
                        block_id=block.block_id,
                        excerpt=ref.excerpt,
                    )
                )
            return tuple(citations)

        policy_refs = []
        for index, ref in enumerate(raw.policy_evidence):
            self._check(ref.handle, "P", self.policies, f"policy_evidence[{index}].handle")
            p = self.policies[ref.handle]
            policy_refs.append(
                PolicyCitation(
                    standard_id=p.standard.standard_id,
                    version=p.standard.version,
                    snapshot_id=p.source.snapshot_id,
                    block_id=p.source.block_id,
                    field=ref.field,
                    excerpt=ref.excerpt,
                )
            )
        requirement_id = None
        if raw.requirement_handle is not None:
            self._check(raw.requirement_handle, "R", self.requirements, "requirement_handle")
            requirement_id = self.requirements[raw.requirement_handle].requirement_id
        a = raw.assessment
        return CandidateFinding(
            classification=raw.classification,
            severity=raw.severity,
            requirement_id=requirement_id,
            architecture_evidence=arch(raw.architecture_evidence, "architecture_evidence"),
            policy_evidence=tuple(policy_refs),
            assessment=ClaimAssessment(
                applicability=a.applicability,
                satisfaction=a.satisfaction,
                applicability_evidence=arch(
                    a.applicability_evidence, "assessment.applicability_evidence"
                ),
                contradicting_evidence=arch(
                    a.contradicting_evidence, "assessment.contradicting_evidence"
                ),
                exception_status=a.exception_status,
                exception_evidence=arch(a.exception_evidence, "assessment.exception_evidence"),
                severity_rationale=a.severity_rationale,
            ),
            explanation=raw.explanation,
            recommendation=raw.recommendation,
        )

    def normalize_response(self, payload: str) -> tuple[str, dict[int, ValidationOutcome]]:
        """Preserve ordinals. Only trusted adapter diagnostics may preempt canonical validation."""
        if len(payload.encode()) > 120_000:
            return payload, {}
        try:
            batch = json.loads(payload)
        except (ValueError, RecursionError):
            return payload, {}
        if (
            not isinstance(batch, dict)
            or set(batch) != {"findings"}
            or not isinstance(batch["findings"], list)
            or len(batch["findings"]) > 20
        ):
            return payload, {}
        errors = {}
        candidates: list[dict[str, object] | None] = []
        for number, raw in enumerate(batch["findings"], 1):
            try:
                candidate = WireCandidate.model_validate(raw)
                candidates.append(self.resolve(candidate).model_dump(mode="json"))
            except ValidationError as exc:
                error = exc.errors(include_input=False)[0]
                loc = error["loc"]
                # Never include arbitrary keys, e.g. extra fields written by the model.
                safe = {
                    "architecture_evidence",
                    "policy_evidence",
                    "assessment",
                    "handle",
                    "requirement_handle",
                    "applicability_evidence",
                    "contradicting_evidence",
                    "exception_evidence",
                    "field",
                    "excerpt",
                    "classification",
                    "severity",
                }
                field = ".".join(str(part) for part in loc if isinstance(part, int) or part in safe)
                reference = any(part in {"handle", "requirement_handle"} for part in loc)
                expected = (
                    (
                        "R"
                        if "requirement_handle" in loc
                        else "P"
                        if "policy_evidence" in loc
                        else "A"
                    )
                    if reference
                    else None
                )
                errors[number] = ValidationOutcome(
                    candidate_number=number,
                    stage=ValidationStage.SCHEMA,
                    code=ValidationCode.REFERENCE_MALFORMED
                    if reference
                    else ValidationCode.INVALID_CANDIDATE,
                    field_path=field or None,
                    expected_kind=expected,
                )
                candidates.append(None)
            except ReferenceError as exc:
                errors[number] = ValidationOutcome(
                    candidate_number=number,
                    code=exc.code,
                    stage=ValidationStage.RESOLUTION,
                    field_path=exc.path,
                    expected_kind=exc.expected,
                    actual_kind=exc.actual,
                    registry_member=exc.member,
                )
                candidates.append(None)
        return json.dumps({"findings": candidates}), errors
