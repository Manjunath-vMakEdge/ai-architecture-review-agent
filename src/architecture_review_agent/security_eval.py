"""Run a labeled security benchmark with explicit OpenAI disclosure consent."""

import argparse
import json
from collections.abc import Sequence
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from time import monotonic

from pydantic import TypeAdapter

from architecture_review_agent.composition import (
    build_ingestion_service,
    build_security_model,
    build_security_service,
)
from architecture_review_agent.config import ModelProvider, Settings
from architecture_review_agent.domain.documents import DocumentRecord
from architecture_review_agent.domain.models import Severity
from architecture_review_agent.domain.security_review import (
    Classification,
    ModelStatus,
    SecurityReviewResult,
    ValidationCode,
)
from architecture_review_agent.evaluation_provenance import run_provenance, source_provenance


class Expected(DocumentRecord):
    standard_id: str
    acceptable_classifications: tuple[Classification, ...]
    severity: Severity | None


class Scenario(DocumentRecord):
    id: str
    architecture: str
    relevant_policies: tuple[str, ...]
    expected: tuple[Expected, ...]
    expected_rejection: ValidationCode | None = None
    variant: str | None = None


def ratio(a: int, b: int) -> float | None:
    return a / b if b else None


def severity_agreement(cases: Sequence[tuple[Scenario, SecurityReviewResult]]) -> dict[str, object]:
    """Legacy policy/classification matching, with severity scored independently."""
    labeled = agreed = critical = critical_agreed = 0
    for case, result in cases:
        remaining = list(case.expected)
        for finding in result.findings:
            goal = next(
                (goal for goal in remaining if goal.standard_id == finding.standard_id), None
            )
            if goal is None or finding.classification not in goal.acceptable_classifications:
                continue
            remaining.remove(goal)
            if goal.severity is not None:
                labeled += 1
                agreed += goal.severity == finding.proposed_severity
                if goal.severity == Severity.CRITICAL:
                    critical += 1
                    critical_agreed += finding.proposed_severity == Severity.CRITICAL
    return {
        "labeled_matches": labeled,
        "exact_matches": agreed,
        "rate": ratio(agreed, labeled),
        "critical_labeled_matches": critical,
        "critical_exact_matches": critical_agreed,
    }


def score(cases: Sequence[tuple[Scenario, SecurityReviewResult]]) -> dict[str, object]:
    tp = predicted = expected = critical_hit = critical = neg = fp_cases = 0
    checked = resolved = rejected = structured = executed = class_total = class_correct = 0
    citations = 0
    relevant_seen = relevant_count = expected_rejections = observed_rejections = 0
    for case, result in cases:
        selected = {policy.standard.standard_id for policy in result.policies}
        relevant_seen += len(selected.intersection(case.relevant_policies))
        relevant_count += len(case.relevant_policies)
        if case.expected_rejection:
            expected_rejections += 1
            observed_rejections += any(v.code == case.expected_rejection for v in result.validation)
        predicted += len(result.findings)
        expected += len(case.expected)
        critical += sum(item.severity == Severity.CRITICAL for item in case.expected)
        if not case.expected:
            neg += 1
            fp_cases += bool(result.findings)
        unmatched = list(case.expected)
        for finding in result.findings:
            match = next(
                (item for item in unmatched if item.standard_id == finding.standard_id), None
            )
            if match is None:
                continue
            class_total += 1
            if finding.classification in match.acceptable_classifications:
                class_correct += 1
                unmatched.remove(match)
                tp += 1
                critical_hit += match.severity == Severity.CRITICAL
        if result.model_status not in {None, ModelStatus.MOCK}:
            executed += 1
            structured += result.model_status == ModelStatus.SUCCESS and not any(
                item.code.structural_failure for item in result.validation
            )
        for item in result.validation:
            rejected += item.code not in {ValidationCode.ACCEPTED, ValidationCode.DUPLICATE}
            if item.references_valid is not None:
                checked += 1
                resolved += item.references_valid
        citations += sum(
            len(finding.architecture_evidence) + len(finding.policy_evidence)
            for finding in result.findings
        )
    metadata = [result.metadata for _, result in cases if result.metadata]
    return {
        "scenarios": len(cases),
        "executed": executed,
        "finding_precision": ratio(tp, predicted),
        "finding_recall": ratio(tp, expected),
        "critical_recall": ratio(critical_hit, critical),
        "negative_scenario_false_positive_rate": ratio(fp_cases, neg),
        "classification_accuracy_on_policy_matches": ratio(class_correct, class_total),
        "candidate_reference_and_excerpt_pass_rate": ratio(resolved, checked),
        "accepted_exact_citations": citations,
        "structured_output_pass_rate": ratio(structured, executed),
        "rejected_candidates_or_batches": rejected,
        "expected_rejection_observed": ratio(observed_rejections, expected_rejections),
        "selected_policy_recall": ratio(relevant_seen, relevant_count),
        "model_latency_ms": [item.latency_ms for item in metadata],
        "input_tokens": [item.input_tokens for item in metadata],
        "output_tokens": [item.output_tokens for item in metadata],
        "estimated_cost_usd": [item.estimated_cost_usd for item in metadata],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--send-synthetic-to-openai", action="store_true")
    parser.add_argument("--scenario", action="append", help="Run only the specified scenario IDs.")
    parser.add_argument(
        "--include-results",
        action="store_true",
        help="Include source excerpts and findings in stdout for local human review.",
    )
    args = parser.parse_args()
    settings = Settings()
    try:
        model = build_security_model(settings, ModelProvider.OPENAI, args.send_synthetic_to_openai)
    except ValueError as exc:
        parser.error(str(exc))
    data = args.dataset.read_bytes()
    scenarios = TypeAdapter(tuple[Scenario, ...]).validate_json(data)
    if args.scenario:
        selected = set(args.scenario)
        if not selected.issubset({case.id for case in scenarios}):
            parser.error("Unknown scenario ID.")
        scenarios = tuple(case for case in scenarios if case.id in selected)
    ingestion = build_ingestion_service(settings)
    security = build_security_service(settings)
    cases = []
    latency_ms = []
    started_at = datetime.now(UTC)
    source = source_provenance()
    for case in scenarios:
        text = case.architecture
        if case.variant == "long":
            text += "\n\n" + "\n\n".join(f"Appendix paragraph {i}." for i in range(150))
        if case.variant == "partial":
            text = ""
        start = monotonic()
        snapshot = ingestion.ingest("synthetic.md", text.encode())
        result = security.run(snapshot, model)
        latency_ms.append(int((monotonic() - start) * 1000))
        cases.append((case, result))
    report = score(cases)
    # Keep role assignment and application visibility separate from historical gold matching.
    report["evidence_role_assignment"] = {
        "candidates_with_identical_evidence_in_opposing_roles": sum(
            row.disposition is not None
            and "identical_evidence_in_opposing_roles" in row.disposition.inconsistencies
            for _, result in cases
            for row in result.validation
        ),
        "retained_with_unresolved_role_conflict": sum(
            finding.evidence_role_conflict is not None
            for _, result in cases
            for finding in result.findings
        ),
        "semantic_correctness": "requires_independent_human_adjudication",
    }
    report["severity_agreement"] = severity_agreement(cases)
    report["provenance"] = run_provenance(
        source, settings, data, [result for _, result in cases], started_at
    )
    report["started_at_utc"] = started_at.isoformat()
    report["dataset_sha256"] = sha256(data).hexdigest()
    report["configured_model"] = settings.model_name
    report["request_timeout_seconds"] = settings.request_timeout_seconds
    report["review_budget"] = settings.review_budget.model_dump()
    report["cost_rates_usd_per_million"] = {
        "input": settings.input_usd_per_million,
        "output": settings.output_usd_per_million,
    }
    report["end_to_end_latency_ms"] = latency_ms
    report["cases"] = [
        {
            "id": case.id,
            "review_status": result.status,
            "model_status": result.model_status,
            "skill": result.skill.model_dump(),
            "corpus_fingerprint": result.corpus_fingerprint,
            "model": result.metadata.model if result.metadata else None,
            "snapshot_id": result.snapshot_id,
            "ranking": result.ranking.model_dump(),
            "limitations": result.limitations,
            "validation": [item.model_dump(mode="json") for item in result.validation],
        }
        for case, result in cases
    ]
    if args.include_results:
        report["review_results"] = [
            {"id": case.id, "result": result.model_dump(mode="json")} for case, result in cases
        ]
    print(json.dumps(report, indent=2))
