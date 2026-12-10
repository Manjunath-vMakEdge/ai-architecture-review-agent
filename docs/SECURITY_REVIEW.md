# Security review workflow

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
3. Require an explicit architecture reference and mandatory requirement citation for a potential violation. Reject a violation based on a nonmandatory control. Allow an information request without an architecture quotation. Deduplicate on snapshot, standard version, classification and architecture block set.
4. Mark every retained finding `human_review_required`. A valid excerpt can be irrelevant, contradictory, or subject to an applicable exception. The application does not infer semantic entailment or validate exception approvals. Severity is the model's proposal. A rejected finding is represented by its validation code without displaying the rejected prose.

The controlled end-to-end fixture cites a plaintext restricted database and backup block against `SYN-DP-001`. It retains a high-severity **potential violation** recommending encryption and identifying the key owner. The source references resolve and applicability still requires human review.

## Evaluation

The separate [17-scenario dataset](../tests/fixtures/security-eval-v1.json) includes explicit conflicts, compliant controls, information gaps, approved exceptions, conflicting evidence, invalid excerpts, irrelevant policy, hostile instructions and coverage limits. The long case exceeds the block budget. The partial case simulates empty extraction. Existing ingestion tests separately exercise image-only PDFs.

```bash
uv run aara-security-eval tests/fixtures/security-eval-v1.json --send-synthetic-to-openai
```

The runner reports dataset SHA-256, per-case execution status, skill and corpus versions, model identity, selected-policy recall, one-to-one policy/classification precision and recall, critical recall where labeled, negative-scenario false-positive rate, classification accuracy on policy matches, candidate reference and excerpt pass rate, schema validity, rejections, latency, token use and estimated cost. A missing denominator yields null. Scenario labels are intentionally small and authored alongside the project, so independent reviewers should assess semantic support, proposed severity and remediation quality. The invalid-citation case records rejection if emitted. A compliant model may emit no candidate, so this is a diagnostic and not a mandatory rejection for model quality.

No real-model quality run was executed in this environment. Automated fixtures verify the API contract, context separation, lifecycle, and exact-reference validation. Fixture outcomes do not measure AI quality or prompt-injection resistance.
