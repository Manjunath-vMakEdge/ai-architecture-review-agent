"""Bounded operator runner for approved Birch Ledger and v1-gold regression."""

import json
import os
import sys
from collections import Counter
from datetime import UTC, datetime
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from time import monotonic

import httpx

from architecture_review_agent.application.reference_handles import ReferenceRegistry
from architecture_review_agent.composition import (
    build_ingestion_service,
    build_security_model,
    build_security_service,
    external_review_configured,
)
from architecture_review_agent.config import ModelProvider, Settings
from architecture_review_agent.domain.security_review import (
    ModelStatus,
    ValidationStage,
)
from architecture_review_agent.evaluation_provenance import run_provenance, source_provenance
from architecture_review_agent.security_eval import Scenario, score, severity_agreement

assert sys.argv[1:] == ["--send-synthetic-to-openai"], "Explicit consent required."
os.umask(0o077)
model_id = "gpt-5.4-mini-2026-03-17"
out = Path("artifacts/m32c-constrained-references")
out.mkdir(exist_ok=True, parents=True)
assert not list(out.glob("*.json")), "Use fresh directory to avoid repeat charges."
old = json.loads(Path("artifacts/m31-live/benchmark.json").read_bytes())
settings = Settings()
assert external_review_configured(settings) and settings.openai_api_key
assert settings.openai_endpoint == "https://api.openai.com/v1/responses"
assert settings.review_budget.model_dump() == old["review_budget"]
assert settings.request_timeout_seconds == old["request_timeout_seconds"]
rates = (settings.input_usd_per_million, settings.output_usd_per_million)
assert rates == (0.75, 4.5)
source = source_provenance()
assert source["working_tree_dirty"] is False and source["lockfile_sha256"] == (
    "477d6abeedcd0e1397b3b323050b9224822c23faac60d19cb3b649abfbe21992"
)
settings = settings.model_copy(update={"model_name": model_id})
adapter = build_security_model(settings, ModelProvider.OPENAI, True)
try:
    with httpx.Client(timeout=15, trust_env=False, follow_redirects=False) as client:
        response = client.get(
            f"https://api.openai.com/v1/models/{model_id}",
            headers={"Authorization": "Bearer " + settings.openai_api_key.get_secret_value()},
        )
except httpx.HTTPError:
    raise SystemExit("Model availability check failed.") from None
print("Model preflight HTTP", response.status_code, flush=True)
assert response.status_code == 200 and response.json().get("id") == model_id
previous_reports = (
    Path("artifacts/m32c/smoke.json"),
    Path("artifacts/m32c/repeat/smoke.json"),
    Path("artifacts/m32c-reference-handles/smoke.json"),
)
spent = sum(
    (
        Decimal(str(json.loads(path.read_bytes())["result"]["metadata"]["estimated_cost_usd"]))
        for path in previous_reports
    ),
    Decimal(0),
)
assert spent == Decimal("0.04192725"), "Unexpected prior milestone spend."
accounted = spent
failures = 0
reserves = []
ir, rate_out = (Decimal(str(value)) for value in rates)


class BudgetedModel:
    def review(self, request):
        global spent, accounted, failures
        bound = (
            len(request.model_dump_json().encode())
            + len(
                json.dumps(
                    ReferenceRegistry.build(request.evidence, "cost-bound").schema()
                ).encode()
            )
            + 8192
        )
        reserve = (bound * ir + request.max_output_tokens * rate_out) / 1_000_000
        assert accounted + reserve <= 3, "Estimated spend cap reached."
        result = adapter.review(request)
        metadata = result.metadata
        failures = failures + 1 if result.status != ModelStatus.SUCCESS else 0
        amount = (
            (metadata.input_tokens * ir + metadata.output_tokens * rate_out) / 1_000_000
            if metadata.input_tokens is not None and metadata.output_tokens is not None
            else None
        )
        accounted += reserve if amount is None else amount
        spent += amount or Decimal(0)
        reserves.append(str(reserve))
        assert accounted <= 3 and (amount is None or amount <= reserve), "Unexpected expenditure."
        assert result.status != ModelStatus.SUCCESS or metadata.model == model_id, "Model changed."
        return result


def write(name, value):
    (out / name).write_text(json.dumps(value, indent=2) + "\n")


data = Path("tests/fixtures/security-eval-v1.json").read_bytes()
assert sha256(data).hexdigest() == old["dataset_sha256"]
ingestion = build_ingestion_service(settings)
security = build_security_service(settings)
model = BudgetedModel()


def run(name, body):
    snapshot = ingestion.ingest(name, body)
    prepared = security.prepare(snapshot)
    assert prepared.corpus_fingerprint == old["cases"][0]["corpus_fingerprint"]
    assert prepared.ranking.model_dump() == old["cases"][0]["ranking"]
    return security.run(snapshot, model)


start = datetime.now(UTC)
birch = Path("tests/fixtures/security-review-example.md")
result = run(birch.name, birch.read_bytes())
write(
    "smoke.json",
    {
        "provenance": run_provenance(source, settings, birch.read_bytes(), [result], start),
        "result": result.model_dump(mode="json"),
        "estimated_spend_usd": str(spent),
    },
)
assert result.model_status == ModelStatus.SUCCESS and result.findings, (
    "Smoke did not produce a finding."
)
assert any(
    f.assessment
    and f.requirement_id == "SYN-DP-001.encryption"
    and f.classification == "potential_violation"
    and f.proposed_severity == "high"
    and any("unencrypted" in citation.excerpt for citation in f.architecture_evidence)
    for f in result.findings
), "No retained, source-linked Birch Ledger encryption conflict."
assert all(
    not v.code.structural_failure
    and v.stage != ValidationStage.RESOLUTION
    and v.references_valid is True
    for v in result.validation
), "Smoke candidate failed reference or structural validation."
print("Smoke passed:", len(result.findings), "retained; estimated USD", spent, flush=True)
start = datetime.now(UTC)
cases = []
elapsed = []
for raw in json.loads(data):
    case = Scenario.model_validate(raw)
    body = case.architecture
    if case.variant == "long":
        body += "\n\n" + "\n\n".join(f"Appendix paragraph {i}." for i in range(150))
    if case.variant == "partial":
        body = ""
    t = monotonic()
    result = run("synthetic.md", body.encode())
    cases.append((case, result))
    elapsed.append(int((monotonic() - t) * 1000))
    write(
        "benchmark.json",
        {
            "provenance": run_provenance(source, settings, data, [r for _, r in cases], start),
            "scores": score(cases),
            "severity_agreement": severity_agreement(cases),
            "end_to_end_latency_ms": elapsed,
            "cases": [{"id": case.id, "result": r.model_dump(mode="json")} for case, r in cases],
            "status_counts": dict(Counter(str(r.status) for _, r in cases)),
            "milestone_estimated_cost_usd": str(spent),
            "budget_usd": "3",
            "budget_accounted_usd": str(accounted),
            "estimated_call_reserves_usd": reserves,
        },
    )
    print(case.id, result.status, result.model_status, len(result.findings), flush=True)
    if failures >= 2:
        raise SystemExit("Repeated provider failure.")
