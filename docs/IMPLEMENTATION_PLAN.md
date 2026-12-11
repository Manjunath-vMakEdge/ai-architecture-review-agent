# Implementation plan

## Delivery approach

Each milestone is a reviewable vertical increment with synthetic fixtures and an explicit quality gate. Later work must not convert targets into claimed results. Architecture changes that cross durable boundaries require an ADR and corresponding threat-model update.

## Milestone 0 — project foundation (this change)

**Outcome:** a documented, runnable, no-key skeleton that establishes contracts and engineering guardrails without implementing substantive review behavior.

Acceptance criteria:

- Python 3.12 `uv` project installs from a committed lockfile.
- FastAPI exposes live/readiness endpoints and a mock review endpoint.
- Streamlit runs the same typed mock use case locally.
- Mock output explicitly says no analysis occurred and returns no fabricated findings.
- External providers fail closed until implemented.
- Product, architecture, threat model, plan, and initial ADRs are present.
- CI runs lint, strict type checking, and tests without secrets.
- Test coverage meets the configured foundation threshold.

## Milestone 1 — safe document ingestion

Delivered for review. The [ingestion design](INGESTION.md) records the supported extraction subset and operating limits. Local subprocess controls ship in this milestone. Tenant-facing sandboxing and ingress hardening remain release work.

**Outcome:** PDF, DOCX, and Markdown become normalized, source-addressable synthetic documents.

Acceptance criteria:

- Enforce extension, detected media type, file size, page/expansion, and password/macro rules before parsing.
- Parser adapters emit a shared typed block schema with stable IDs and page/heading/paragraph/line locators.
- Extraction is deterministic for pinned parser versions and preserves tables/structure to documented limits.
- Malformed, encrypted, active-content, oversized, and unsupported fixtures fail safely with user-actionable errors.
- No parser executes links, macros, templates, embedded objects, or document instructions.
- Golden tests cover all formats, locator stability, and known parser limitations.
- UI/API preview normalized content and warnings before review.

## Milestone 2 — synthetic standards corpus and retrieval

Delivered for review. See the [retrieval guide and measured baseline](RETRIEVAL.md).
Retrieval results pin the corpus fingerprint and, for semantic modes, the index build manifest.
Milestone 3 can carry those values into review manifests. Semantic and hybrid quality measurement
requires a real configured embedding model.

**Outcome:** applicable, versioned policy evidence is retrieved reproducibly.

Acceptance criteria:

- Create synthetic standards with stable IDs, versions, mandate levels, applicability tags, and effective dates.
- Build a reproducible ChromaDB index from source-controlled corpus files; index data itself is not committed.
- Retrieval combines mandatory metadata filters with ranked semantic results and returns scores/provenance.
- Add lexical or hybrid baseline and evaluate both on labeled synthetic queries.
- Report recall@k/MRR from the committed gold set without fabricating outcomes.
- Corpus/index version is pinned in each review manifest.
- Retrieval content remains marked as untrusted evidence.

## Milestone 3 — one end-to-end skill and validated findings

Implemented for architecture review with a versioned security skill, BM25 and mandatory-domain
coverage, optional OpenAI Responses REST integration, and deterministic source checks. The first
provider uses direct REST behind the model port as recorded in ADR 0008. Real-model evaluation
requires operator configuration. See [security review](SECURITY_REVIEW.md).

**Outcome:** the security skill produces reviewable candidate findings through a deterministic pipeline.

Acceptance criteria:

- Define a versioned skill contract: scope, inputs, standards filters, prompt template, schema, and limits.
- Add an offline mock and one explicitly configured OpenAI Responses REST adapter. Replay is provided separately as a curated historical demonstration.
- Keep system instructions and untrusted evidence in separate, delimited message sections.
- Bound timeouts, retries, concurrency, input size, output size, and optional per-review spend.
- Strictly validate schemas and reject unknown fields.
- Resolve citations, verify excerpts, and enforce evidence requirements by finding kind.
- Surface partial/failed status; never silently substitute success.
- Unit/contract/integration tests make no paid calls by default.

## Milestone 3.1 — real-model evaluation and product validation

Use the [demo and configuration guide](PRODUCT_DEMO.md) to run one credentialed security review,
the five manual scenarios and the 17-case benchmark. Review source fidelity, applicability,
exceptions and remediation quality separately. Record usage, latency, cost assumptions and any
paired productivity results in the [evaluation record](EVALUATION_RESULTS.md). The credentialed
gate completed for the approved live baseline. The baseline remains frozen for comparison.

## Milestone 3.2 — adjudication and targeted quality improvements

- **3.2A, architectural review:** Preserve the 17-case [baseline adjudication](BENCHMARK_ADJUDICATION.md),
  reconcile automated scores, and review proposed dispositions, source provenance and the
  [quality improvement plan](QUALITY_IMPROVEMENT_PLAN.md). Authorize any label or implementation
  change separately.
- **3.2B, offline implementation:** Implement schema v2, deterministic claim consistency,
  a scoped obligation pilot, severity separation, sanitized diagnostics, evaluation provenance and
  offline test isolation. Preserve historical v1 labels, retrieval configuration and export.
- **3.2C, after architectural approval:** Pin source, model and runtime; agree on thresholds and
  evaluate against frozen v1 and an independently adjudicated held-out dataset. Milestone 4
  remains on hold pending comparative results.

The [3.2C first delivery](COMPARATIVE_EVALUATION.md) records two live v2 smoke attempts and the
60-case held-out proposal. The citation gate blocked the original regression. Review the proposed
reference-handling follow-up and independently approve the held-out labels before continuing.

**3.2C.1** replaces wire hashes with [review-scoped handles](decisions/0011-review-scoped-reference-handles.md).
Recheck the live Birch Ledger gate before the unchanged v1 regression. Stop before any paired
held-out run and obtain independent approval of the [revised labels](HELDOUT_LABEL_REVIEW.md).
The tagged 3.2C.1 smoke stopped at wrong-kind handle resolution and blocked the regression at that checkpoint.

**3.2C.2** binds wire field enums to the current registry and adds sanitized stage/path diagnostics.
Repeat the Birch Ledger gate once. Run the frozen regression only on a passing smoke.
Stop for independent held-out sign-off before scheduling the paired run.

**3.2C.3** documents the [disposition matrix and offline Birch Ledger replay](DISPOSITION_RELIABILITY.md)
and adds sanitized decision observability. The approved controlled Birch Ledger smoke ran
and failed its semantic gate when duplicate evidence roles triggered clarification.

**3.2C evidence-role follow-up** distinguishes identical canonical citations assigned to
opposing roles from distinct contrary citations. The [approved development run](COMPARATIVE_EVALUATION.md#frozen-17-scenario-development-benchmark-on-44ed455)
on `44ed455` completed all 17 frozen scenarios under the revised technical gate. Sixteen
eligible cases completed provider execution and strict parsing, with canonical failures
and candidate dispositions kept in the scorecard. The historical semantic smoke stayed
failed. The development result regressed on precision and recall.

Architectural review approved one fixed-configuration stronger-model run after the mini
regression. The [completed comparison](MODEL_COMPARISON.md) preserves the unchanged
historical matcher and prepares an independent requirement-level review packet. Final
review accepted those results and closed model tuning for v0.1.0. The 60-scenario
held-out run and Milestone 4 remain on hold.

## Milestone 4 — full deterministic skill suite

**Outcome:** identity, networking, reliability, operational-readiness, and cost skills join security.

Acceptance criteria:

- Each skill is independently enabled, versioned, tested, and mapped to applicable synthetic standards.
- Orchestrator orders and invokes skills deterministically with bounded concurrency.
- Aggregation deduplicates candidates while preserving skill/model/evidence provenance.
- Failure of one skill is visible and does not corrupt successful outputs.
- Severity follows a documented rubric; skills cannot invent standard IDs.
- Prompt-injection and cross-skill contamination fixtures are included.

## Milestone 5 — human review and persistence

**Outcome:** reviewers can inspect evidence and disposition findings with an audit trail.

Acceptance criteria:

- Persist immutable document/review manifests, raw candidate output, validation state, and append-only feedback using a repository port.
- Show architecture and policy evidence adjacent to each finding.
- Support accept, edit, reject, defer, and request-information actions with optional/required reasons as specified.
- Human edits do not overwrite original output.
- Enforce optimistic concurrency/idempotency for feedback writes.
- Add retention/delete behavior for local synthetic data and test it.
- Complete accessibility and misuse review of the workflow.

## Milestone 6 — multi-model configuration and evaluation

**Outcome:** OpenAI, Anthropic, and Bedrock configurations can be compared responsibly.

Acceptance criteria:

- Model IDs, credentials, regions/endpoints, and limits are entirely external configuration.
- Add provider contract tests for structured output, error mapping, timeout, usage, and finish reasons; credentialed tests are opt-in.
- Version a synthetic gold dataset with annotation guidance and reviewer agreement procedure.
- Measure finding metrics by kind/skill, retrieval metrics, citation metrics, latency, usage/cost, and schema failure rate.
- Publish dated, reproducible reports with sample sizes and environment; never imply unmeasured superiority.
- Record feedback-based reviewer productivity separately from model accuracy.
- Document model/provider data-handling assumptions and approvals.

## Milestone 7 — operational hardening and local release

**Outcome:** a containerized release has useful security and operational controls.

Acceptance criteria:

- Structured safe logs and OpenTelemetry traces cover the stage model without raw content by default.
- Readiness checks validate required dependencies; graceful shutdown and request correlation work.
- Add authentication/authorization hooks, rate/size limits, secure headers, and abuse cases appropriate to deployment.
- Container runs non-root, has pinned/reproducible dependencies, passes image/dependency scanning policy, and has a health check.
- Document backup/restore, deletion, incident response, provider outage behavior, and runbooks.
- Run load/failure tests and report observed results and bottlenecks.

## Milestone 8 — AWS reference deployment with CDK

**Outcome:** an optional least-privilege AWS deployment demonstrates infrastructure engineering.

Acceptance criteria:

- Create an ADR selecting services from measured workload, data, and availability needs.
- CDK uses separate environments, encryption, private networking where justified, Secrets Manager, restricted IAM, logs/metrics/alarms, budgets, and deletion/retention policy.
- Deployment supports Bedrock and configured external providers without embedding secrets.
- Threat model and data-flow diagram reflect deployed trust boundaries.
- Smoke, rollback, recovery, and cost-control procedures are tested and documented.
- Synthetic data remains the only bundled/demo data.

## Deferred decisions / review gates

Before milestone 3: approve finding schema, evidence policy, first external provider, and prompt-injection test strategy.

Before milestone 5: approve persistence technology, reviewer workflow, feedback taxonomy, and retention behavior.

Before milestone 8: approve workload assumptions, AWS service choices, authentication model, data classification, SLOs, and budget.

## Experimental v0.1.0 release and production boundary

The completed scope includes extraction and immutable source references,
fictional standards, local retrieval, one security skill, the offline mock,
an opt-in direct OpenAI Responses adapter, and the three archived evaluations.
The [offline replay](../demo/README.md) is read-only. It does not rerun the
recorded model or persist reviews.

The model-quality cycle is closed for v0.1.0. Independent adjudication of the
archived comparison is pending. Live production review, Milestone 4, the held-out
run, broader providers, durable feedback and AWS deployment are deferred.
Public multi-user operation requires authentication, authorization, quotas, tenant
isolation and an operational audit design. See the [release checklist](RELEASE_CHECKLIST.md).
