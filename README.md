# AI Architecture Review Agent

An independent, production-oriented AI engineering portfolio project for reviewing enterprise architecture documents against organizational standards. The target system combines deterministic orchestration, retrieval-augmented generation (RAG), specialized review skills, evidence-backed structured findings, human feedback, evaluation, and observable multi-model execution.

This repository now includes Milestone 3, an end-to-end security review skill. The local workbench accepts synthetic PDF, DOCX and Markdown, previews selected policies, and exports source-checked candidates. The standards CLI searches 33 fictional policies.

## What runs today

- A FastAPI service with health, readiness, document preview, and mock review endpoints.
- A Streamlit workbench with synthetic upload, extraction warnings, and source locators.
- A deterministic mock model adapter; no API key or network call is required.
- Typed review contracts and dependency-injected application composition.
- Automated tests and a GitHub Actions quality gate.

The mock adapter returns an empty result and explicitly identifies itself as a foundation check. It does not pretend to perform an architecture assessment.

## Prerequisites

- Python 3.12
- [uv](https://docs.astral.sh/uv/)

## Quick start

```bash
uv sync --dev
uv run uvicorn architecture_review_agent.api:app --reload
```

Open <http://127.0.0.1:8000/docs>. In another terminal, the optional UI can be started with:

```bash
uv run streamlit run src/architecture_review_agent/ui.py
```

Upload one of the synthetic files under `tests/fixtures/` or post it using the [document preview API](docs/INGESTION.md#local-preview).

Search the bundled corpus offline with `uv run aara-standards search "queue lag oldest message"`. See the [retrieval guide](docs/RETRIEVAL.md) for filters, optional semantic and hybrid modes, index rebuilds, and evaluation.

Run a mock security preview without credentials or configure OpenAI and consent to send synthetic evidence. See the [security review guide](docs/SECURITY_REVIEW.md) for the workflow, evidence rules and benchmark runner.

For Milestone 3.1, see the [five-minute product demo](docs/PRODUCT_DEMO.md), [evaluation record](docs/EVALUATION_RESULTS.md), and [known limitations](docs/KNOWN_LIMITATIONS.md).

No `.env` file is needed for the default mock mode. To see the available settings:

```bash
cp .env.example .env
```

OpenAI is available for security reviews with explicit server configuration and per-review consent. The default mock path needs no credentials.

## Verify locally

```bash
uv run pytest
uv run ruff check .
uv run mypy src
```

Build and run the API container with:

```bash
docker build -t architecture-review-agent .
docker run --rm -p 8000:8000 architecture-review-agent
```

## Repository map

```text
.
├── docs/
│   ├── decisions/               # Architecture decision records (ADRs)
│   ├── ARCHITECTURE.md
│   ├── IMPLEMENTATION_PLAN.md
│   ├── PRODUCT_SPEC.md
│   └── THREAT_MODEL.md
├── src/architecture_review_agent/
│   ├── adapters/models/          # Model adapter implementations
│   ├── application/              # Use cases and deterministic orchestration
│   ├── domain/                   # Provider-neutral types
│   ├── ports/                    # Interfaces to infrastructure
│   ├── api.py                    # FastAPI entry point
│   ├── composition.py            # Dependency wiring
│   ├── config.py                 # Environment-backed settings
│   └── ui.py                     # Streamlit entry point
└── tests/
```

## Design documentation

- [Product specification](docs/PRODUCT_SPEC.md)
- [Architecture and component boundaries](docs/ARCHITECTURE.md)
- [Incremental implementation plan](docs/IMPLEMENTATION_PLAN.md)
- [Threat model](docs/THREAT_MODEL.md)
- [Architecture decisions](docs/decisions/README.md)

## Current boundaries

The repository uses synthetic data only. Uploaded content and retrieved standards will be treated as untrusted input. The planned system will keep instructions separate from evidence, validate citations, preserve source locations, and require human review before findings are treated as authoritative.

See [AGENTS.md](AGENTS.md) for durable engineering rules. This project is licensed under the [MIT License](LICENSE).
