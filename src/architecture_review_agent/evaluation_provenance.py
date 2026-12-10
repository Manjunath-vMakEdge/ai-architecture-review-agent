"""Reproducible, allowlisted evaluation provenance."""

import subprocess
from collections.abc import Sequence
from datetime import datetime
from hashlib import sha256
from pathlib import Path

from architecture_review_agent.application.ingest import digest
from architecture_review_agent.config import Settings
from architecture_review_agent.domain.security_review import SecurityReviewResult


def _git(*args: str) -> str | None:
    try:
        return subprocess.check_output(
            ["git", *args],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=5,
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def source_provenance() -> dict[str, object]:
    root = _git("rev-parse", "--show-toplevel")
    status = _git("status", "--porcelain", "--untracked-files=normal") if root else None
    lockfile = Path(root) / "uv.lock" if root else None
    return {
        "git_commit": _git("rev-parse", "HEAD") if root else None,
        "working_tree_dirty": bool(status) if status is not None else None,
        "lockfile_sha256": sha256(lockfile.read_bytes()).hexdigest()
        if lockfile is not None and lockfile.is_file()
        else None,
    }


def run_provenance(
    source: dict[str, object],
    settings: Settings,
    dataset: bytes,
    results: Sequence[SecurityReviewResult],
    started_at: datetime,
) -> dict[str, object]:
    # Use an allowlist. Never fingerprint the settings object or dotenv contents.
    configs = {
        digest(
            {
                "provider": settings.model_provider,
                "configured_model": settings.model_name,
                "timeout_seconds": settings.request_timeout_seconds,
                "ingestion": settings.ingestion.model_dump(mode="json"),
                "review_budget": result.budget.model_dump(mode="json"),
                "ranking": result.ranking.model_dump(mode="json"),
                "retrieval_mode": result.retrieval_mode,
                "skill": result.skill.model_dump(mode="json"),
                "cost_rates": [settings.input_usd_per_million, settings.output_usd_per_million],
            }
        )
        for result in results
    }
    return {
        **source,
        "evaluation_started_at": started_at.isoformat(),
        "dataset_sha256": sha256(dataset).hexdigest(),
        "corpus_fingerprints": sorted({result.corpus_fingerprint for result in results}),
        "skills": [
            dict(items)
            for items in sorted(
                {tuple(sorted(result.skill.model_dump().items())) for result in results}
            )
        ],
        "configured_model": settings.model_name,
        "returned_models": sorted({result.metadata.model for result in results if result.metadata}),
        "runtime_configuration_sha256": next(iter(configs)) if len(configs) == 1 else None,
    }
