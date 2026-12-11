"""Verify the public replay remains tied to its synthetic sources."""

import json
from hashlib import sha256
from pathlib import Path

from architecture_review_agent.composition import build_ingestion_service, build_security_service
from architecture_review_agent.config import Settings
from architecture_review_agent.domain.security_review import ArchitectureCitation, PolicyCitation

ROOT = Path(__file__).resolve().parents[1]


def test_birch_ledger_replay_resolves_to_synthetic_sources() -> None:
    archive = json.loads((ROOT / "demo/birch-ledger-historical.json").read_bytes())
    assert archive["mode"] == "historical_replay"
    assert archive["generated_during_demo"] is False
    fixture = ROOT / archive["input_fixture"]
    content = fixture.read_bytes()
    assert sha256(content).hexdigest() == archive["input_sha256"]
    settings = Settings(_env_file=None)
    snapshot = build_ingestion_service(settings).ingest(fixture.name, content)
    prepared = build_security_service(settings).prepare(snapshot)
    assert snapshot.snapshot_id == archive["snapshot_id"]
    blocks = {block.block_id: block for block in snapshot.blocks}
    policies = {policy.standard.standard_id: policy for policy in prepared.evidence.policies}
    repeat, smoke = archive["runs"]
    violation, gap = repeat["selected_findings"]
    (failed,) = smoke["selected_findings"]
    assert violation["classification"] == "potential_violation"
    assert gap["classification"] == "missing_information"
    assert failed["original_classification"] == "potential_violation"
    assert failed["classification"] == "missing_information"
    assert any(ref in failed["architecture_evidence"] for ref in failed["contradicting_evidence"])

    for run in archive["runs"]:
        assert prepared.corpus_fingerprint == run["corpus_fingerprint"]
        for finding in run["selected_findings"]:
            for entry in finding["architecture_evidence"] + finding["contradicting_evidence"]:
                reference = ArchitectureCitation.model_validate(entry)
                assert reference.snapshot_id == snapshot.snapshot_id
                assert reference.excerpt in blocks[reference.block_id].text
            for entry in finding["policy_evidence"]:
                citation = PolicyCitation.model_validate(entry)
                policy = policies[citation.standard_id]
                assert citation.version == policy.standard.version
                assert citation.snapshot_id == policy.source.snapshot_id
                assert citation.block_id == policy.source.block_id
                assert citation.excerpt in getattr(policy.standard, citation.field)


def test_benchmark_replay_identifies_frozen_dataset_and_score_counts() -> None:
    archive = json.loads((ROOT / "demo/benchmark-historical.json").read_bytes())
    assert archive["mode"] == "historical_replay"
    assert archive["generated_during_demo"] is False
    dataset = (ROOT / archive["dataset"]).read_bytes()
    assert sha256(dataset).hexdigest() == archive["dataset_sha256"]
    assert len(json.loads(dataset)) == 17
    assert [
        (run["eligible"], run["matched"], run["retained"], run["expected"], run["high_matched"])
        for run in archive["runs"]
    ] == [(16, 8, 14, 10, 4), (16, 3, 31, 10, 0), (16, 9, 42, 10, 4)]
