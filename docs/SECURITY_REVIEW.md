# Security review workflow

Source-valid candidates carry [sanitized disposition diagnostics](DISPOSITION_RELIABILITY.md)
even when the application suppresses a finding. Reason codes distinguish out-of-scope policy,
reported satisfaction, apparently satisfied exception, clarification and duplication.
Assessment inconsistency flags preserve internal conflicts for review. These report fields
are additive to the result. The v4 provider contract is unchanged.

Schema v3 uses application-issued architecture, policy and requirement handles at the OpenAI boundary. Canonical source IDs remain in the result. The validator resolves only handles from the selected context of that call and independently checks exact excerpts, fields, policy and clause association, and scope. [Reference contract ADR](decisions/0011-review-scoped-reference-handles.md)

The first application skill reviews synthetic architecture against Alder Point security, identity, networking and data-protection standards. Its versioned [skill package](../src/architecture_review_agent/skills/security/SKILL.md) includes developer instructions and scope. The Pydantic candidate contract supplies the provider schema. Python assembles context, owns the result and decides which candidates can be displayed.

## Run locally

Start the existing FastAPI or Streamlit entry point. The workbench has separate preview and review actions. Preview displays extraction warnings, selected standards and their locators. Results display application status, proposed severity and classification, resolved evidence, and model metadata. JSON exports preserve the full result. Markdown presents a readable report with user and model prose rendered as literal code blocks.

```bash
curl -sS -F 'file=@tests/fixtures/security-review-example.md' \
  http://127.0.0.1:8000/v1/security-reviews/preview

curl -sS -F 'file=@tests/fixtures/security-review-example.md' \
  http://127.0.0.1:8000/v1/security-reviews
```

The second request defaults to `mock_preview`, with no findings or token usage. The legacy `/v1/reviews` route remains the foundation check. API review endpoints ingest uploaded bytes on the server and do not accept client-provided snapshots or policy records. The preview and execution requests can be linked by their deterministic snapshot ID. Streamlit retains the preview and result in its current session.

## Configure OpenAI

Set `AARA_MODEL_PROVIDER=openai`, `AARA_ALLOW_EXTERNAL_REVIEW=true`, `AARA_MODEL_NAME` to a Structured Outputs-capable Responses model, and `AARA_OPENAI_ENDPOINT=https://api.openai.com/v1/responses`. Supply `OPENAI_API_KEY` through an environment secret. For a real API request, add `?provider=openai` and the header `X-Allow-External-Review: true`. Streamlit displays the configured model and requires a disclosure checkbox. Selected architecture excerpts, extraction warnings and policy context are sent to OpenAI. Upload synthetic content only. The application provides no automatic confidentiality detector.

The adapter uses the [Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create) directly over the existing HTTPX dependency. The OpenAI SDK would add typed provider helpers and convenient schema parsing. LiteLLM would add cross-provider normalization but would still require provider-specific handling for refusal, token limits and response shape. Direct REST keeps this single-provider milestone small while requiring local contract tests and future API maintenance. The adapter requests [strict structured output](https://developers.openai.com/api/docs/guides/structured-outputs), passes no tools and disables response storage with `store: false`. Provider processing and retention terms still apply.

Each run makes at most one provider request. There are zero automatic retries to avoid duplicated disclosure and charges. HTTP connect, read, write and pool timeouts use `AARA_REQUEST_TIMEOUT_SECONDS`. The response reader also checks elapsed time while consuming chunks. These are synchronous transport limits and do not guarantee an exact end-to-end deadline. Responses are capped at 256 KB and candidate JSON at 120 KB. Refusals, transport failures, malformed content and output limits have typed outcomes. Token and latency metrics come from execution. Cost stays null unless both operator-supplied per-million-token rates and usage exist. Estimates omit pricing tiers and cached token discounts.

## Context and lifecycle

BM25 proposes ranked policy candidates. All 14 mandatory policies across the four scoped domains are considered independently, in stable corpus order, before the ranked supplement. This avoids losing mandatory requirements solely because terminology differs. Consideration does not establish applicability. The service adds only complete blocks and policies, with 56,000 serialized input bytes, 40 blocks, 16 policies and 4,000 output tokens by default. The byte limit covers escaped trusted instructions and the evidence packet, excluding the fixed protocol envelope and schema. Tune the budget to the configured model's context window. The service reports excluded evidence, missing mandatory candidates, and extraction warnings.

Lifecycle values distinguish mock preview, ineligible, failed, partial and completed. Completed describes execution and validation. It cannot certify compliance. Corpus fingerprint, snapshot identity, skill version and instruction digest, BM25 ranking configuration, budget, model identity and execution status make each result traceable. Model output can vary between runs.

## Evidence validation

1. Validate the candidate envelope and each typed candidate. Reject unknown fields, invalid enums, excessive output and invented application-owned fields.
2. Resolve architecture citations against the supplied snapshot and context block inventory. Resolve policy citations against canonical policy IDs, versions, policy snapshot and block IDs, and the chosen requirement, applicability or exceptions field. Excerpts must be nonblank, contiguous and exact.
3. For schema v2, require an applicable mandatory requirement, a reported unsatisfied control, supporting architecture evidence, complete applicability and exception field citations, and architecture evidence for scope and exception nonapplicability. Route unknown scope, missing support, control-state uncertainty and contradictions to missing information with reason codes. Unsupported claims of an exception's applicability also route to clarification. An exception whose conditions appear satisfied with both policy and architecture evidence suppresses a contradiction-free claim, and an evidenced out-of-scope claim is discarded. These checks enforce consistency of reported assessments.
4. Mark every retained finding `human_review_required`. Model-proposed severity and its rationale remain separate from policy guidance and the app's severity uncertainty signal. Deduplicate on snapshot, standard version, pilot requirement ID, final classification and architecture block set. Rejected claims receive sanitized stage codes without their raw candidate text.

The client can inspect the model's original classification and the application disposition. Unverified model explanation remains available as such; a downgraded candidate receives an application clarification recommendation. The v2 contract requires typed assessments and nullable requirement identifiers. SYN-DP-001 and SYN-IAM-002 use version-pinned clause IDs, while nonpilot policies continue at parent-policy granularity. A valid excerpt can still be irrelevant or misleading. Human reviewers decide whether evidence supports the claim or establishes exception approval.

The controlled end-to-end fixture cites a plaintext restricted database and backup block against `SYN-DP-001`. It retains a high-severity **potential violation** recommending encryption and identifying the key owner. The source references resolve and applicability still requires human review.

## Evaluation

The separate [17-scenario dataset](../tests/fixtures/security-eval-v1.json) includes explicit conflicts, compliant controls, information gaps, approved exceptions, conflicting evidence, invalid excerpts, irrelevant policy, hostile instructions and coverage limits. The long case exceeds the block budget. The partial case simulates empty extraction. Existing ingestion tests separately exercise image-only PDFs.

```bash
uv run aara-security-eval tests/fixtures/security-eval-v1.json --send-synthetic-to-openai
```

The runner reports dataset SHA-256, per-case execution status, skill and corpus versions, model identity, selected-policy recall, one-to-one policy/classification precision and recall, critical recall where labeled, negative-scenario false-positive rate, classification accuracy on policy matches, candidate reference and excerpt pass rate, schema validity, rejections, latency, token use and estimated cost. A missing denominator yields null. Scenario labels are intentionally small and authored alongside the project, so independent reviewers should assess semantic support, proposed severity and remediation quality. The invalid-citation case records rejection if emitted. A compliant model may emit no candidate, so this is a diagnostic and not a mandatory rejection for model quality.

The frozen live v1 baseline is preserved in the [benchmark adjudication](BENCHMARK_ADJUDICATION.md). 3.2B uses deterministic fixtures only; live schema v2 verification requires separate approval. The scorer retains v1 policy matching and emits separate exact severity agreement on labeled matches. The provenance record pins dataset, Git HEAD and working-tree state, lockfile, skill, corpus, model and allowlisted runtime configuration. The [held-out proposal](QUALITY_IMPROVEMENT_PLAN.md#held-out-evaluation-proposal) specifies an independently authored comparison set.
