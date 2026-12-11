# AI Architecture Review Agent

**v0.1.0 · Experimental, synthetic-only portfolio project**

Architecture review requires tracing each concern from a design statement to an applicable standard. This offline-first workbench demonstrates that workflow and shows where structured model output and exact citations still leave decisions for a human reviewer.

## What you can run

- Extract normalized, source-addressable blocks from PDF, DOCX or Markdown. Preview selected policies from 33 fictional enterprise standards.
- Search the versioned corpus locally with BM25. The standards CLI also supports optional ChromaDB and a configured local embedding service for semantic and hybrid retrieval.
- Run the deterministic mock preview, or inspect curated historical model outputs in the offline replay. **Mock performs no AI analysis. Replay displays archived results.**
- Inspect a security skill that constrains model references to the current review, validates exact excerpts, and records proposed classifications separately from application dispositions.

Python 3.12, FastAPI, Streamlit, Pydantic and HTTPX form the local modular monolith. The optional credentialed path uses OpenAI Responses REST behind a provider-neutral port. uv pins dependencies, Pytest covers offline behavior, and GitHub Actions runs quality gates. [Architecture](docs/ARCHITECTURE.md)

## Quick start

Install Python 3.12 and [uv](https://docs.astral.sh/uv/). Dependency installation may need package-registry access. The demo itself needs no API key or provider access. These commands explicitly select mock mode even if a local dotenv configures live review.

```bash
uv sync --locked --dev
AARA_MODEL_PROVIDER=mock AARA_ALLOW_EXTERNAL_REVIEW=false uv run --no-sync streamlit run src/architecture_review_agent/ui.py --server.address 127.0.0.1
```

Open [Streamlit](http://127.0.0.1:8501), upload [Birch Ledger](tests/fixtures/security-review-example.md), and select **Extract and preview**. Inspect the source blocks and selected standards, then run **Mock · no analysis**. Compare the empty preview with the [historical replay](demo/README.md), which includes a detected encryption violation, a missing key owner and a separate failed live smoke.

```bash
AARA_MODEL_PROVIDER=mock AARA_ALLOW_EXTERNAL_REVIEW=false uv run --no-sync uvicorn architecture_review_agent.api:app --host 127.0.0.1 --port 8000
uv run --no-sync aara-standards search "restricted backups encryption"
```

[Local API](http://127.0.0.1:8000/docs) · [Five-minute interview demo](docs/PRODUCT_DEMO.md) · [Offline checks and publication instructions](docs/RELEASE_CHECKLIST.md)

## Historical evaluation

All 17 frozen scenarios appear in each scorecard. Sixteen were eligible for a model call. Precision and recall use the legacy parent-policy and classification matcher. V1 is an archived application baseline. The two v4 runs held the application, evidence and dataset fixed and changed the OpenAI model snapshot and pricing. Each run sampled one response per eligible scenario.

| Automated measure | Historical v1 mini | Frozen v4 mini | Frozen v4 GPT-5.4 |
| --- | ---: | ---: | ---: |
| Precision | 8/14 (57.1%) | 3/31 (9.7%) | 9/42 (21.4%) |
| Recall | 8/10 (80.0%) | 3/10 (30.0%) | 9/10 (90.0%) |
| F1 | 66.7% | 14.6% | 34.6% |
| High-severity gold recall | 4/5 | 0/5 | 4/5 |
| Critical gold recall | 1/1 | 1/1 | 1/1 |
| Exact severity agreement on matched labeled findings | 4/5 | 0/1 | 4/5 |
| Structured output validity | 16/16 | 16/16 | 16/16 |
| Median model latency | 3.976 s | 4.445 s | 17.650 s |
| Estimated benchmark cost | $0.14328000 | $0.11754975 | $0.45513250 |

The full v4 model recovered four missed high-severity findings. One high-severity miss and the critical severity disagreement remained. Exact citations establish provenance. Semantic support, scope, exceptions and severity still need human judgment. Independent adjudication is pending and productivity was not measured. [Complete comparison](docs/MODEL_COMPARISON.md)

## Security boundaries and next steps

Use synthetic inputs and bind to loopback. Uploads, retrieved text and model output are treated as untrusted. The app separates instructions from evidence and offers the model no tools. It has no production-grade authentication, authorization, quotas or tenant isolation. Image-only PDF requires OCR outside the app, and context limits can omit source text. [Threat model](docs/THREAT_MODEL.md) · [Known limitations](docs/KNOWN_LIMITATIONS.md)

Credentialed evaluation is optional. It requires an explicitly configured OpenAI provider, a key supplied through the local secret environment, a compatible model, and explicit synthetic-disclosure consent for each review or run. Keep production live review on hold. [Operator configuration](docs/SECURITY_REVIEW.md#configure-openai)

The next evaluation work is independent obligation-level adjudication. The 60-case held-out run, broader skill suite, durable feedback, multi-user controls and AWS deployment are deferred. [Roadmap](docs/IMPLEMENTATION_PLAN.md) · [MIT license](LICENSE) · [Third-party attribution](docs/THIRD_PARTY.md)
