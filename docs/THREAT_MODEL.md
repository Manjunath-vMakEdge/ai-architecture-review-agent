# Threat model

Schema v3 rejects malformed, unknown, wrong-kind and foreign-scope handles at the provider boundary. The handle namespace narrows reference resolution. Untrusted content can still induce valid-but-misleading citations, so exact excerpt validation and human review remain required. [Reference contract ADR](decisions/0011-review-scoped-reference-handles.md)

## Scope and method

This threat model covers the proposed local application through human feedback. External model providers and future AWS deployment are trust boundaries; service-specific cloud threats will be added before deployment. STRIDE is used as a prompt, supplemented by AI-specific abuse and privacy risks.

The repository is restricted to synthetic data, but controls should be designed so a later non-synthetic pilot requires explicit policy changes rather than accidental exposure.

## Assets

- Uploaded architecture documents and extracted content.
- Synthetic standards source, index, and version metadata.
- System instructions, skill definitions, schemas, and validation rules.
- Findings, citations, human feedback, and audit history.
- Provider credentials, model configuration, and budget controls.
- Evaluation datasets/results and operational telemetry.
- Application availability and reviewer trust.

## Actors and assumptions

- Authorized reviewer: may make mistakes or upload hostile content unknowingly.
- Standards administrator: controls corpus content and therefore a high-impact input.
- External model provider: trusted for contracted processing, not trusted to enforce application policy.
- Attacker: may craft documents, metadata, filenames, model output, or requests; may seek data exfiltration, cost exhaustion, false findings, or denial of service.
- Dependency/parser compromise and CI contributor compromise are in scope.

## Data-flow trust boundaries

1. User/browser to FastAPI/Streamlit.
2. Application to file parsers.
3. Source corpus to retrieval index.
4. Application to external model provider.
5. Model response back into validation, storage, and UI.
6. Application to logs/traces and future persistence.
7. Source control/CI to built artifact and deployment.

## Threat register

| ID | Threat | Impact | Primary mitigations | Verification / residual risk |
| --- | --- | --- | --- | --- |
| T01 | Prompt injection in architecture or policy text attempts to override instructions or request tools/secrets | False findings, exfiltration | Treat content as data; separate message roles; explicit non-authority delimiters; no model tools initially; bounded output; injection fixtures | Test direct/indirect injections. Models can still follow hostile text, so validate and require human review. |
| T02 | Malicious PDF/DOCX exploits parser, zip bomb, macro, external link, or embedded object | Code execution, DoS, network access | Detect type; limits; reject encryption/macros; disable external resolution; sandbox/isolate parsing where feasible; patched minimal libraries | Fuzz/malformed fixtures, dependency scanning. Parser zero-days remain. |
| T03 | Path traversal or unsafe filename handling | File overwrite/read | Generate storage IDs; never trust filename as a path; fixed storage root; normalize/allowlist formats | Unit tests with traversal/Unicode names. |
| T04 | Oversized content, recursive archives, or request flood | Resource/cost exhaustion | Request/file/page/token limits; timeouts; concurrency/rate limits; quotas; backpressure; cancellation | Load/abuse tests. Distributed DoS needs deployment controls. |
| T05 | Poisoned or unauthorized standards corpus/index | Systematic false findings | Synthetic source under review; signed/versioned manifests/checksums; administrator authorization; rebuildable index; corpus audit | Test checksum/version mismatch. Authorized bad policy remains governance risk. |
| T06 | Retrieval returns stale, inapplicable, or cross-version standard | Incorrect policy evidence | Pin corpus version; metadata filters; effective dates; record scores; citation resolver checks exact snapshot | Retrieval gold-set evaluation; semantic ranking can still miss applicable policy. |
| T07 | Model fabricates source IDs, excerpts, standards, severity, or claims | Misleading violation | Strict schema; ID allowlist; locator/excerpt resolution; policy-mandate rule; support check; downgrade/reject; human disposition | Adversarial/replay tests. Semantic support validation is probabilistic if model-assisted. |
| T08 | Sensitive content leaks to provider, logs, traces, errors, or UI | Privacy/confidentiality breach | Synthetic-only gate; provider opt-in; data minimization; redacted safe telemetry; no raw prompt logging; retention controls; secure errors | Log scanning tests and provider review. Provider-side retention remains contractual risk. |
| T09 | Credentials exposed in source, images, logs, exceptions, or client UI | Provider/account compromise | Environment/secret manager; server-side only; `.gitignore`; CI secret scanning; redact headers/errors; rotate/revoke process | Secret scanning and negative tests. Developer endpoints remain a risk. |
| T10 | User selects expensive model or causes unbounded retries/context | Financial loss, latency | Explicit allowlist; budgets; token/output caps; retry cap with jitter; timeout; usage/cost recording; circuit breaker | Fault tests and budget alarms. Provider pricing metadata may lag. |
| T11 | Cross-review/cross-user data access (future multi-user use) | Confidentiality/integrity breach | Opaque IDs; repository-level authorization; tenant scoping; access tests; no client-supplied storage paths | Not solved by current local skeleton; production blocker. |
| T12 | Feedback or model text produces stored/reflected XSS/Markdown injection | Session compromise/phishing | Escape output; safe rendering; disallow unsafe HTML; validate links; CSP/headers in deployment | UI security tests. Streamlit framework behavior must be reviewed. |
| T13 | Human over-trusts polished AI output or automation bias hides uncertainty | Bad governance decision | Decision-support labeling; evidence side-by-side; validation state/partial failures visible; no auto-approval; reviewer reasons and training | Usability study. Human bias cannot be eliminated technically. |
| T14 | Malicious/tampered dependencies or CI workflow | Supply-chain compromise | Lockfile; least-privilege CI; pinned action versions/SHAs as hardening step; dependency/image/SBOM scanning; protected reviews | Current actions use tags, a residual risk to address before release. |
| T15 | Audit records are modified or original model output overwritten | Repudiation, evaluation corruption | Immutable review manifests/raw output; append-only feedback; actor/time/request IDs; integrity checks; restricted admin actions | Persistence milestone tests; not implemented yet. |
| T16 | Model/provider outage, throttling, malformed responses, or partial skill failure is presented as a completed review | False assurance | Typed error mapping; bounded retry; per-skill state; explicit partial/failed review status; readiness/circuit breaking | Chaos/replay tests. Manual fallback still needed. |
| T17 | Evaluation contamination, cherry-picking, or fabricated results | Misleading portfolio/product claims | Version datasets/config; separate development/test sets; reproducible commands; retain raw aggregate artifacts; report sample size/date/limitations | Process review. Independence of evaluation remains a governance concern. |
| T18 | SSRF through document links, model-suggested URLs, webhooks, or provider endpoint configuration | Internal network/credential exposure | No URL fetching; fixed/allowlisted provider endpoints; block redirects/private ranges if fetching is later added; least-privilege egress | Network tests when URL features are proposed. |

## Security invariants

- A document cannot change application instructions, select tools, or select a model/provider.
- A model cannot write directly to authoritative stores, approve a design, or create a verified violation without resolvable evidence.
- A verified violation references both the proposal and a mandatory policy from pinned snapshots.
- No external call occurs in default/mock mode or in normal CI tests.
- Raw content is absent from default telemetry.
- Credentials and model identifiers are runtime configuration, never source constants.
- Partial failure is represented as partial failure, not an empty successful review.

## Privacy and responsible AI controls

- Synthetic data is the only authorized data for this portfolio phase.
- Before real data, complete a data classification, provider assessment, retention/deletion design, access model, and privacy impact review.
- Measure quality across document styles and skill categories; avoid presenting aggregate accuracy as universal.
- Expose limitations and uncertainty, preserve human accountability, and allow findings to be corrected or rejected.
- Feedback is evaluation input only after governance review; it does not automatically change prompts, policies, or models.

## Security verification plan

- Unit and property tests for schema, ID, locator, excerpt, classification, size, and path invariants.
- Malformed parser corpus and dependency vulnerability scans.
- Prompt-injection suite covering document, standards, metadata, filename, and feedback channels.
- Contract tests for provider timeout, throttling, malformed output, usage, and redaction.
- Retrieval poisoning/staleness and citation fabrication tests.
- Log/trace inspection proving content and credentials are absent.
- Threat-model review at milestones 1, 3, 5, 7, and before AWS deployment.

## Milestone 1 controls and gaps

The ingestion boundary caps the multipart body and selected file, validates the format envelope independently of client MIME, and rejects paths as upload names. The DOCX reader rejects traversal, duplicates, symlinks, macros, encryption, document protection and unsafe XML in inspected parts. It reads selected parts without extracting archives or following relationships. PDF actions and Markdown markup are inert in the preview. The parser subprocess suppresses diagnostics and the API maps ingestion failures to structured messages. Preview output intentionally includes extracted text for the requesting reviewer.

The [ingestion design](INGESTION.md) describes subprocess limits, temporary multipart spooling and parser blind spots. Same-user subprocess execution leaves parser compromise and aggregate request pressure as residual risks. Authentication, ingress rate and time limits, OS isolation and restricted egress are required before tenant-facing use. The no-key mock remains the default review path.

## Milestone 2 controls and gaps

Schema validation, exact corpus checksums, snapshot locators, index manifest checks, and canonical evidence resolution bound retrieval provenance. A local actor able to modify both Chroma and its metadata can still affect ranking. Restrict write access to the index directory and rebuild from reviewed source after tampering. Applicability filters are advisory evidence selection. Embedding queries may be delivered to an explicitly configured loopback server. Operators own server egress, retention, and model integrity. Deeply nested Markdown can omit source text at the parser limit and now produces a warning carried into snapshot-based results. PDF visual ordering and unsupported DOCX structures remain known extraction limits.

## Milestone 3 controls and gaps

The security review sends versioned application instructions in a developer message and serializes untrusted sources into a separate evidence message. The model receives no tools. Strict output, independent validation, bounded inputs and outputs, and evidence resolution reduce the impact of injection. Injection can still influence which candidates a model proposes or omits. External processing requires operator opt-in and user consent, with secrets loaded through environment configuration. The adapter disables HTTP environment proxies and redirects, requests no provider response storage, and returns error categories without response bodies. Default execution logs emit no document excerpts, prompts or provider credentials. Operator HTTP wire tracing and provider retention remain deployment concerns.

Review endpoints use the local trust boundary and have no user authentication, shared usage quota or durable audit store. Keep the demo private. Exact citations do not establish that a claim is true or that an exception is invalid. Streamlit and the Markdown exporter render model-provided prose as literal text. [Security review controls and limits](SECURITY_REVIEW.md)

Milestone 3.2B checks scope, evidence roles, uncertainty, and exception consistency. A model may still omit contrary evidence or label an exact excerpt incorrectly. A suppressed claim does not certify compliance or grant an exception. Unrecognized requirement IDs and source references fail closed. Diagnostics record stage and candidate disposition without logging rejected prose or supplied IDs. A raw rejected-candidate artifact was considered and deferred because default-off diagnostics already support safe failure triage. Ordinary pytest ignores developer dotenv and provider settings and denies Python TCP connections and DNS; it does not sandbox native code or arbitrary subprocesses. Runtime external provider opt-in and per-review disclosure consent remain required.
