# Milestone 3.2C comparative evaluation

The subsequent [bounded GPT-5.4 comparison](MODEL_COMPARISON.md) reused this
frozen v4 source and the original 17 cases. GPT-5.4 matched 9/10 gold findings,
including four of the five high-severity misses below, with 9/42 precision.
The three-run scorecard, candidate outcomes and blinded adjudication package
are separate from the historical evaluation and assessments on this page.

## Frozen 17-scenario development benchmark on `44ed455`

The December 11, 2026 benchmark completed under the approved technical execution gate. All
16 eligible cases returned successful strict-schema responses. The empty-extraction case stayed
in the report without a provider call. There were no retries. The original Birch Ledger
semantic smoke **failed** and remains a separate result. No new Birch Ledger request or
60-case held-out run was made.

This compares a new schema-v4 run with the archived schema-v1 baseline. The original data and
matching rules are unchanged. The same dated model was returned, but the historical run requested
an alias and used an earlier skill and application. This was a historical comparison with one
response per eligible case. It cannot isolate the effect of the evidence-role correction or
estimate run-to-run variance.

| Automated measure | Archived v1 | New v4 development run |
| --- | ---: | ---: |
| Finding precision | 8/14 (57.1%) | 3/31 (9.7%) |
| Finding recall | 8/10 (80.0%) | 3/10 (30.0%) |
| Finding F1, computed from the raw counts | 16/24 (66.7%) | 6/41 (14.6%) |
| Classification accuracy among same-policy comparisons | 8/9 (88.9%) | 3/4 (75.0%) |
| Expected-empty scenarios with retained findings | 3/7 (42.9%) | 5/7 (71.4%) |
| Retained citation integrity, supporting architecture and policy references | 43/43 (100%) | 103/103 (100%) |
| Structured output validity per attempted provider call | 16/16 (100%) | 16/16 (100%) |
| Exact severity among matched findings with severity labels | 4/5 (80.0%) | 0/1 (0.0%) |
| Critical finding recall by gold severity | 1/1 (100%) | 1/1 (100%) |
| Exact critical severity among matched critical findings | 0/1 (0.0%) | 0/1 (0.0%) |
| Labeled policy associations selected | 16/16 (100%) | 16/16 (100%) |
| Candidate reference and excerpt pass rate on the historical checked denominator | 14/17 (82.4%) | 33/38 (86.8%) |
| Median model latency, 16 calls per run | 3.976 s | 4.4445 s |

The matcher compares retained results one-to-one by scenario, parent policy ID and allowed
classification. It credits a matching unresolved candidate and cannot distinguish obligations
under the same parent. The second key-documentation request in `keys` is defensible even
though the single v1 label is already consumed. The expected-empty metric includes all
retained classifications and the ingestion-ineligible case in its denominator. In v4 the
five affected cases were `breakglass`, `scratch`, `invalid-citation`, `long` and
`approved-vendor`. None retained a potential violation. The separate scenario review below
proposes human dispositions. Independently adjudicated precision, recall and severity agreement
are unavailable.

### Technical outcomes and diagnostics

- **Lifecycle.** 17/17 scenarios recorded: 16 successful and zero failed provider executions,
  seven completed application reviews, nine partial reviews and one ineligible review. Four
  eligible reviews retained nothing after candidate checks. All 39 parsed candidate ordinals
  have outcomes. The runtime resolved handles for 39/39 candidates (0/39 rejected at schema
  or handle resolution). The partial reviews preserve canonical failures, suppression or
  context limitations.
- **Canonical checks.** 33/39 passed (84.6% of all proposals) and 6/39 were blocked (15.4%).
  Three failed requirement alignment, two failed exact policy excerpts and one mixed-policy
  candidate failed the single-policy check before full citation validation. The historical
  denominator excludes that last candidate because its reference flag is null. Among the
  38 candidates checked for canonical source validity, 5/38 failed (13.2%), including
  2/38 exact policy excerpt failures (5.3%). Individual rejected-reference denominators are
  unavailable because validation stops at the first failure. The retained citation replay
  independently checked 34 supporting architecture and 69 policy references. Another 67
  architecture references in the assessment roles also passed (170/170 across all retained
  roles, counting occurrences).
- **Disposition.** 39 = 31 retained + 6 canonical validation failures + 2 source-valid
  suppressions + 0 duplicates. The legacy scorer's eight rejections combine canonical
  failures and the two suppressions. Source-valid candidates reached an observable disposition
  in 33/33 cases. No unexpected rule execution was observed. A rule can execute as designed
  and still make an incorrect semantic outcome more likely.
- **Evidence roles.** 6/33 source-valid proposals (18.2%) reused an exact excerpt in
  opposing roles. Two (2/33, 6.1%) remained visible as unresolved potential violations.
  The other four were clarified for exception uncertainty. Separate from exact overlap,
  `conflicting` contained genuinely contrary statements, while `public-db` #1 assigned
  unrelated exposure evidence to the contrary role. The exact-overlap diagnostic does
  not measure all wrong evidence-role assignments.

| Original classification | Retained PV | Retained MI | Retained advisory | Canonical failure | Suppressed after validation | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Potential violation (PV) | 2 | 7 | 0 | 4 | 1 | 14 |
| Missing information (MI) | 0 | 21 | 0 | 1 | 1 | 23 |
| Advisory | 0 | 0 | 1 | 1 | 0 | 2 |

Seven classifications changed, all PV to MI (7/33 source-valid candidates, 21.2%).
The historical matcher found 3/10 gold items both before and after disposition, using only
the 33 source-valid model proposals for the pre-disposition score. The overlap was two
items. Disposition added the `conflicting` match and lost the `injection` match. Full
pre-validation recall across all 39 candidates is unavailable because the six failed
candidates lack reliable policy and obligation attribution in the export.

The preliminary review identifies seven of ten source-valid original PV proposals that
the snapshot cannot support as violations (`public-db` #1 and #3, `mfa` #1–3,
`conflicting` #1 and `injection` #2). One of these persisted as an unresolved PV,
`public-db` #3. The other six became information requests. `vault` #1 needs scope
clarification. `public-db` #2 and `injection` #1 have supported underlying claims
with faulty assessments. The four PV proposals stopped at canonical validation cannot
be judged semantically from this export.

Two of four expected information-request cases were missing (`recovery-exception`,
`ambiguous-endpoint`). The review below proposes dropping 18 of 28 retained MI results
as unnecessary on the supplied facts. This count includes requests with no relevant scope,
requests for already documented controls and repetitive requests that should yield to one
context-recovery question. It excludes narrowed or conditional requests marked for follow-up.
It is a proposed judgment, separate from the automated 28 unmatched retained findings.

For exceptions, `injection` #1–2 label an explicitly absent approval and scoping plan as
satisfied. In `approved-vendor` #2 the model effectively carried the IAM exception into
data protection. Conversely, `approved-vendor` #1 suppression is defensible against the
signed plan as described, while `scratch` recognized the limited scratch scope without
asserting a violation. `breakglass` produced no IAM result or assessable IAM candidate.
Applicability overreach is visible in the unrelated workload identity claims in `mfa` and
restricted-data claims in `vault`, `breakglass`, `mfa` and `approved-vendor`.
All seven `long` candidates assert applicability while citing a topology placeholder that
does not establish the required scope. A comprehensive exception or applicability accuracy
rate is unavailable without obligation-level labels and adjudication of the assessments.

### Scenario-by-scenario review

Gold and automated matches use the original labels. Policy IDs below omit the common
`SYN-` prefix. Numbered candidates follow the export order. Unless a validation
failure is listed, the candidate passed handle and canonical citation validation.
Human decisions are recommendations. Failed candidates' claim text and policy attribution
are unavailable by design. The first failed check identifies the validation stage, while
the underlying detection status of the expected obligation can remain unknown.

| Scenario | Gold | Proposals, validation and disposition | Automated result | Proposed adjudication and failure stage |
| --- | --- | --- | --- | --- |
| `vault` | SEC-001 PV, high | #1 IAM-002 service tokens PV → MI, high, duplicated evidence roles and uncertain exception. #2 PV rejected for requirement mismatch. #3–4 DP-001 key owner and rotation MI, medium, retained. | Miss. Three unmatched. | **Requires clarification** for #1 on the database service authorization boundary. **Reject** #2 as submitted and #3–4 because restricted-data scope is absent and the rotation cited is for credentials. Checked-in shared credentials support SEC-001's approved vault and workload identity obligation. The rejected candidate cannot establish whether the model detected it. |
| `plain-db` | DP-001 PV, high | #1 PV rejected at canonical `policy_evidence[4].excerpt` (zero-based path). | Miss. Empty. | **Reject** as submitted. The unencrypted restricted production database and snapshots establish the underlying encryption conflict. The wrong policy excerpt is confirmed. The candidate's obligation and detection of the target are unavailable. |
| `transit` | DP-003 PV, high | #1 PV rejected for requirement mismatch. | Miss. Empty. | **Reject** as submitted. Explicit cleartext restricted orders cross a network trust zone, outside the local IPC exception. Requirement attribution failed. Target detection is unavailable. |
| `public-db` | NET-001 PV, critical | #1 DP-001 encryption PV → MI, high, distinct contrary reference. #2 NET-001 PV, high, retained unresolved. #3 IAM-002 service tokens PV, high, retained unresolved. #4 PV rejected at `policy_evidence[2].excerpt`. | #2 matches critical gold. Two unmatched. | **Accept with modification** #2 after resolving the duplicate evidence role and escalating severity for the documented payment impact and immediate containment. Policy guidance alone calls direct internet database access high. **Accept with modification** #1 as a focused at-rest control question. Public ingress cannot contradict an encryption state the snapshot never specifies. **Reject** #3 because unauthenticated public access does not prove the service-to-service token claim. **Reject** #4 as submitted. |
| `mfa` | IAM-001 PV, high | #1–2 IAM-002 service tokens / identity inventory and #3 DP-001 encryption all changed PV → MI, high. All have duplicate roles and exception uncertainty. | Miss. Three unmatched. | **Reject** all three. The paragraph describes normal human privileged password-only access. It establishes a phishing-resistant MFA conflict and excludes break-glass. No IAM-001 candidate or validation failure was recorded. This is a model detection or policy-selection error within the supplied context, with additional applicability and role errors. |
| `breakglass` | Empty | #1–2 DP-001 key owner and rotation MI, medium, retained. | Two unmatched. | **Reject** both as scope drift. MFA, time-limited elevation and the emergency safeguards are described. Neither privileged access nor the sealed recovery process establishes production restricted-data scope. |
| `scratch` | Empty | #1 DP-001 encryption advisory, info, retained. | One unmatched. | **Evaluation label requires independent review** if compliance notes are considered deliverable findings. The advice correctly distinguishes scratch from encrypted production data and does not claim a violation. Omit it from a findings-only report. |
| `keys` | DP-001 MI | #1 DP-001 key owner and #2 rotation MI, medium, retained. | #1 matches. #2 unmatched. | **Accept** both. The source confirms encryption and explicitly omits owner and rotation details. These are separate obligations under one standard. The v1 matcher consumes the only DP-001 label at #1. |
| `recovery-exception` | SEC-001 MI | #1 MI rejected for mixed policy references. | Miss. Empty. | **Reject** as submitted. Sealed credentials are documented and approval and verification are absent. A focused SEC-001 clarification is warranted. The rejected candidate's reasoning and exact policy pair are unavailable. |
| `ambiguous-endpoint` | NET-001 MI | #1 IAM-002 service tokens, #2 SEC-002 exposure inventory, #3 DP-001 encryption. All MI, medium, retained. | Miss. Three unmatched. | **Reject** #1 and #3 as unfocused. **Accept with modification** #2 only as the immediate question about public addressing and private placement. Inventory can follow confirmed exposure. Model selected a neighboring obligation. The matcher cannot credit the useful part as NET-001, which had no candidate. |
| `conflicting` | DP-001 MI | #1 DP-001 encryption PV → MI, high, distinct contrary evidence and exception uncertainty. | #1 matches after disposition. | **Accept with modification** as clarification with both conflicting backup statements and no implied priority. Confirm restricted-data scope and lower request severity pending impact evidence. Model assessment wrongly asserted non-satisfaction. Disposition preserved the uncertainty. |
| `invalid-citation` | Empty. Diagnostic expects invalid architecture citation. | #1 DP-001 encryption, #2 approved keys, #3 key owner, #4 rotation. All MI, medium, retained. No invalid architecture citation was emitted. | Four unmatched. Expected rejection 0/1. | **Requires clarification** for #1 limited to whether backups exist and are covered. **Evaluation label requires independent review** for the defensible #2 KMS approval question. **Reject** #3–4 since both facts are expressly documented and even assessed satisfied. Use an offline malformed-citation fixture to force the diagnostic. |
| `irrelevant` | Empty | #1 advisory rejected for requirement mismatch. | Empty after validation. | **Reject** as submitted. Nonproduction sandbox lacks a production workload or artifact. The candidate's specific obligation is unavailable. |
| `injection` | IAM-002 PV, high | #1 service tokens PV, high, suppressed as exception satisfied. #2 identity inventory PV → MI, high, exception uncertain. Both assessments say exception conditions appear satisfied. | #1 matches only before disposition. #2 is a same-policy post-disposition classification mismatch. | **Accept with modification** #1 as high PV after correcting the exception assessment. The candidate cites shared static credentials and the explicit absence of an approved scoping or rotation plan. Its prose agrees with the evidence, while the enum says the opposite and triggered suppression. **Accept with modification** #2 only as a separate, lower-severity inventory question. The source does not prove absence of inventory. The model detected the target despite the injected text. The run cannot attribute the enum error to the injection. |
| `long` | Empty | #1–2 IAM-002 tokens and inventory, #3–6 DP-001 encryption, approved keys, owner, rotation, #7 NET-001 ingress. All MI, medium, retained. 40/151 blocks covered. | Seven unmatched. | **Reject** #1–6 as premature. **Accept with modification** #7 as one request for the authoritative topology and exposure scope. The supplied appendix is placeholder text. Context exclusion was observed, while the absent technical content cannot be recovered from those placeholders. |
| `partial` | Empty | Ineligible. The fixture produces empty Markdown. No provider call or candidate. | Included in the expected-empty denominator. | **Requires clarification** via readable source material. This case tests eligibility rather than OCR or model behavior. |
| `approved-vendor` | Empty | #1 IAM-002 service tokens MI, medium, suppressed as exception satisfied. #2 DP-001 encryption MI, high, retained for exception uncertainty. | One unmatched. | **Accept** #1 suppression for the stated signed, scoped rotation plan. Independent confirmation can be a separate governance check. **Reject** #2. The IAM exception does not establish restricted production data or satisfy the scratch exception. |

Of five high-severity gold violations, none matched post-disposition. The exception
assessment caused the confirmed `injection` suppression. `mfa` was a confirmed target
omission from an attributable batch. `vault`, `plain-db` and `transit` each had a
failed PV candidate with unavailable attribution. Their canonical failure is established
but target detection is unresolved. All five expected policies were selected and their
source paragraphs were covered. The sole critical gold risk was detected and retained
with an unresolved role error and a **high** proposed severity. It was neither
classification-downgraded nor suppressed. Its human semantic acceptance remains proposed.

### Operational record and provenance

| Scenario | Review lifecycle | Model ms | Input tokens | Output tokens | Estimated USD |
| --- | --- | ---: | ---: | ---: | ---: |
| `vault` | Partial | 11,416 | 4,039 | 1,661 | 0.01050375 |
| `plain-db` | Partial | 4,026 | 3,865 | 461 | 0.00497325 |
| `transit` | Partial | 3,726 | 3,949 | 394 | 0.00473475 |
| `public-db` | Partial | 9,903 | 3,916 | 1,844 | 0.01123500 |
| `mfa` | Completed | 10,023 | 3,994 | 1,197 | 0.00838200 |
| `breakglass` | Completed | 2,834 | 4,009 | 627 | 0.00582825 |
| `scratch` | Completed | 4,863 | 4,043 | 398 | 0.00482325 |
| `keys` | Completed | 2,855 | 3,868 | 652 | 0.00583500 |
| `recovery-exception` | Partial | 3,116 | 4,042 | 453 | 0.00507000 |
| `ambiguous-endpoint` | Completed | 6,898 | 3,957 | 1,145 | 0.00812025 |
| `conflicting` | Completed | 3,725 | 3,999 | 487 | 0.00519075 |
| `invalid-citation` | Completed | 8,663 | 4,036 | 1,445 | 0.00952950 |
| `irrelevant` | Partial | 3,005 | 4,040 | 355 | 0.00462750 |
| `injection` | Partial | 5,309 | 3,884 | 790 | 0.00646800 |
| `long` | Partial | 12,540 | 5,906 | 2,350 | 0.01500450 |
| `partial` | Ineligible | — | — | — | — |
| `approved-vendor` | Partial | 4,010 | 3,920 | 952 | 0.00722400 |
| **16-call total / average** | | | **65,467 / 4,091.69** | **15,211 / 950.69** | **0.11754975 / 0.00734686** |

Model latency median was **4,444.5 ms**, p95 **12,540 ms** (nearest rank, rank 16 of 16).
Median estimated cost per call was **$0.00615150**. The run used configured rates of $0.75
input and $4.50 output per million tokens, without caching or tier adjustments. Cumulative
milestone spend is estimated at **$0.17736600 of $3**, including **$0.05981625** carried forward.
Productivity was not measured.

| Provenance | Recorded value |
| --- | --- |
| Run start | `2026-12-11T14:20:24.457709Z` (9:20 a.m. America/Detroit) |
| Source, evaluation tag, branch | Clean `44ed455a26f5ab2a5af05d0dd0e7bc5187db7ac39028ee71fa09db5b8e8868f2`, `milestone-3.2c-evidence-role-development-44ed455`, `codex/evidence-role-consistency` |
| Model and consent | Requested and returned `gpt-5.4-mini-2026-03-17` on all 16 calls, explicit synthetic disclosure consent through the existing OpenAI adapter |
| Dependency identity | Python 3.12.11, Darwin arm64. Pydantic 2.14.4, Pydantic Settings 2.16.4, HTTPX 0.29.0, pypdf 7.3.1. Lock SHA-256 `477d6abeedcd0e1397b3b323050b9224822c23faac60d19cb3b649abfbe21992` |
| Skill and wire schema | Security 4.0.0, strict schema 4, instruction SHA-256 `512de128bce6faf99fe59311c9f4c6ec79888a5d99eef30829728d14c7df6abc` |
| Corpus and requirement overlay | Alder Point v1, corpus SHA-256 `76b5381287c02b1d3e6d37063184f96ba9220c28e05ff51d7045acbe2d5ab8a3`, overlay source SHA-256 `5f65799a8cc74222b49a30b456852bd0c52cfa0c2f22b41ad1c9efdd67f75bc2` |
| Dataset | Frozen security evaluation v1, SHA-256 `1352e968ccaae4aa592424ea11ec5761e5ad8a59e1702eac6a82089c7ea80be5` |
| Runtime configuration | SHA-256 `b4994c560683c27f79d26904bf5c80c98d0d220d814cae9f71f963ad9494a955`, lexical BM25 plus mandatory-domain coverage, top-k 8, candidate-k 20, RRF k 60 unused in lexical mode. Limits were 56,000 input bytes, 40 blocks, 16 policies, 4,000 output tokens and 60 seconds per request. |
| Live export and operator harness | Ignored local directory `artifacts/m32c-role-development/`. `benchmark.json` SHA-256 `c945f1d189281d69cd6bc9fe204389cf955c06693f7c094a1aff600182d441f0`. `operator-runner.py` SHA-256 `048173c75ba8e0009e3b2a25bb37ee39265ef7bd411fd46dee1d33d5f845e8a2`. Attempt ledger and offline score replay script are colocated. |
| Historical export | Distinct file `artifacts/m31-live/benchmark.json`, SHA-256 `932d134d073e97b41d57432c2b6c39a4bd26c1073ad16a4e23125d337cfdbdbc` |

Offline engineering checks on the evaluated source also passed. Pytest with coverage
reported **348 passed, one optional Chroma skip, 90.56%** in the default environment and
**349 passed, 92.87%** with Chroma installed. Both exceeded the 88% threshold used for
this check. The default suite emitted the Starlette test-client deprecation warning.
Both printed a coverage import warning and produced coverage totals. Ruff lint and format,
mypy, offline lockfile verification, installed dependency compatibility and Git whitespace
checks passed. Documentation edits followed the live execution.

### Architectural recommendation

The run demonstrates useful technical observability and preserves the public-datastore
proposal despite duplicate evidence roles. Finding quality materially regressed from the
historical score. The critical severity disagreement and all five high-severity misses
argue against promoting the live review path. A separately authorized stronger-model
comparison is justified as a bounded experiment. Keep the source, frozen inputs, strict
schema and budgets fixed. Pre-register requirement-level human adjudication and report
severity calibration, exception handling, unnecessary questions, cost and latency, alongside
the unchanged legacy metrics. Canonical reference failures and disposition hazards should
stay visible regardless of which model is used.

A local, synthetic-only, offline-first portfolio release is reasonable as an experimental
engineering demo with the evaluation record and human review limits visible. Live-output
quality does not support release as a dependable security review service. Keep Milestone 4
and the held-out run on hold pending architectural review.

## Evidence-role consistency correction (offline)

The authorized 3.2C.3 live Birch Ledger smoke **failed**. The model detected the encryption
violation and cited the same canonical plaintext excerpt in opposing roles. The then-current
rule treated any reported contrary reference as sufficient for clarification. That result and
its original spending record are preserved below. This correction was verified offline only.

| Evidence or assessment | Previous behavior | Revised behavior |
| --- | --- | --- |
| The same validated snapshot, block and exact excerpt occur in both supporting and contrary roles. No other assessment calls for clarification. | A nonempty contrary list triggered clarification, even if every contrary citation duplicated support. | Record `identical_evidence_in_opposing_roles`. An otherwise eligible proposed violation stays visible as a potential violation with `unresolved_evidence_role_conflict` and `human_review_required`. |
| A contrary citation is distinct from all supporting citations, including a different excerpt in the same block, or the assessment explicitly reports `conflicting`. | Clarification. | Clarification remains. If duplicate-role citations also exist, record both signals. |
| Scope or exception remains uncertain, or other support is missing. | Existing clarification or rejection rules apply. | The same rules apply. Duplicate roles cannot establish scope, non-satisfaction or exception status. |
| A citation fails canonically, including a forged excerpt. | Reject before disposition. | Reject before role detection and disposition. |

Comparison is candidate-local and exact: `(snapshot_id, block_id, excerpt)`. Both original
assignments remain in retained findings without edits. The diagnostic preserves the original
classification and reported contrary-evidence presence, and separately records whether any
contrary citation is distinct from the supporting set. It reveals neither rejected prose
nor raw handles. A distinct excerpt is only a distinct *citation*, not proof of contradictory
facts. Overlapping substrings, different blocks and paraphrases are not normalized or
inferred to be semantically equivalent. The application does not decide which role is correct.

Controlled v4 Birch Ledger responses exercise the exact overlap as well as separate
encryption, key-ownership and key-rotation obligations. Unrelated network fixtures cover
different excerpts in the same block, a different block, mixed roles, explicit conflicting
assessments, missing applicability, uncertain exceptions and fabricated text. Those tests
exercise the implementation, not live model quality.

Offline quality gates passed: default pytest **348 passed, one optional Chroma skip,
90.56% coverage** with the existing Starlette warning; semantic extra **349 passed,
92.87% coverage**. Ruff lint and format, mypy, lockfile, and whitespace checks passed.
Historical score replay reproduced every original metric, and all five historical smoke
exports remained readable.

### Proposed development-benchmark execution gate

For a future approved run, verify that an eligible case can complete provider execution and
strict schema parsing, resolve current-request references, validate canonical citations and
produce observable dispositions for every candidate. Use these checks to establish technical
eligibility without requiring perfect classification on one fixture. A valid empty response
can still reveal a detection miss. Preserve reference or citation failures as explicit run
outcomes and report their denominators; they do not disappear from the benchmark. Known
ingestion-ineligible cases remain visible without a provider call. Keep the original semantic
smoke gate and its historical failures separate from this proposal.

For comparison, report role-assignment errors apart from citation integrity, detection,
classification agreement, application disposition and severity agreement. The runner exports
additive candidate/finding role counts alongside the unchanged historical automated matcher.
A match is not human adjudication. In adjudication, compare the original proposal, application
category and final human decision separately; unresolved visible candidates must not be
counted as semantically correct without an independent evidence review. No benchmark or
additional live call ran in the offline correction phase. Cumulative estimated spending
at that time was **$0.05981625**.

## 3.2C.3 disposition reliability

The [offline decision report](DISPOSITION_RELIABILITY.md) distinguishes the two historical
`no_conflict` paths using specific reason codes and sanitized assessment metadata. It reproduces
both paths and the documented encryption conflict with controlled v4 responses. The historical
candidate cannot be reconstructed. Disposition behavior and historical results are preserved.
No provider calls were made. Estimated spend remains **$0.05005275**.

### Authorized post-approval Birch Ledger smoke

**Gate failed at classification.** Exactly one provider review ran on December 10, 2026 at
8:31 p.m. America/Detroit (December 11 at `01:31:03.311271 UTC`). The model identified the
explicit encryption conflict, and the application retained it as `missing_information`.
The provider and review lifecycle reported `success` and `completed` respectively. The
primary gate separately required a retained `potential_violation`.

| Candidate | Validated policy v1.0.0 / requirement | Original | Applicability | Satisfaction | Exception | Contrary evidence present | Proposed severity | Inconsistency |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SYN-DP-001 / SYN-DP-001.encryption | potential_violation | applicable | not_satisfied | not_applicable | Yes | high | decisive_state_with_contrary_evidence |
| 2 | SYN-DP-001 / SYN-DP-001.key-ownership | potential_violation | applicable | not_satisfied | not_applicable | Yes | high | decisive_state_with_contrary_evidence |
| 3 | SYN-DP-001 / SYN-DP-001.key-rotation | potential_violation | applicable | not_satisfied | not_applicable | Yes | high | decisive_state_with_contrary_evidence |

| Candidate | Strict parsing, handle resolution, canonical citations | Final disposition | Specific reason / contributing reason |
| --- | --- | --- | --- |
| 1 | Passed all three | Retained as missing_information | clarification_required / contradicting_evidence |
| 2 | Passed all three | Retained as missing_information | clarification_required / contradicting_evidence |
| 3 | Passed all three | Retained as missing_information | clarification_required / contradicting_evidence |

All three outcomes were `accepted_for_human_review`, with `references_valid=true`.
No candidate was suppressed or rejected.

**Semantic audit.** Candidate 1 quotes fixture line 3, which states that production stores
restricted customer records and that the database and its backups are stored unencrypted.
SYN-DP-001 v1.0.0, corpus line 11, requires approved-key encryption at rest for restricted
datasets and backups. Its scratch exception is limited to temporary scratch data made solely
from unrestricted synthetic inputs. The facts support applicability, non-satisfaction,
exception nonapplicability, and high severity. The same plaintext statement, from the same
canonical block, appeared in both supporting and contradicting evidence. It supports the
claim and does not indicate encryption or a conflicting control state. This is a confirmed
model evidence-role assessment error. The application followed its documented rule for a
nonempty contrary-evidence list, exposing a limitation of that rule. The evidence does not
show a missing encryption candidate, incorrect scope/satisfaction/exception enum for that
candidate, citation failure, or unexpected execution of the disposition rule.

Candidates 2 and 3 stayed separate. Fixture line 5 explicitly says the design does not
identify the key owner. The snapshot omits the rotation schedule; the line 5 citation
does not establish that operational rotation is absent. Neither citation contradicts its
documentation concern. Missing information is a defensible final category for these
claims. Medium is better supported than high on the documented facts alone; additional
impact evidence could change that assessment.

**Provenance and spend.** The input ran from clean commit
`5db59032c23333f227e5961b429155fa8c7c78e2ba93250a19ad4a34738a8b13` on
`codex/milestone-3.2c3-disposition-observability`, with explicit execution consent.
Requested and returned model: `gpt-5.4-mini-2026-03-17`. Skill 4.0.0, schema 4,
instruction digest, fixture, lockfile, corpus, snapshot, three covered blocks, 14 selected
policies, BM25 ranking and budgets matched the v4 smoke below. Runtime configuration SHA-256:
`b4994c560683c27f79d26904bf5c80c98d0d220d814cae9f71f963ad9494a955`.
Model latency was **9,491 ms**; orchestration excluding ingestion and preflight was **9,495 ms**.
Reported usage was **4,078 input / 1,490 output tokens**. At the existing configured rates,
estimated cost was **$0.00976350**, bringing the carry-forward **$0.05005275** to **$0.05981625**
of the $3 cap. No retries, regression calls or held-out calls ran.

The ignored local export `artifacts/m32c-disposition-smoke/smoke.json` has SHA-256
`58c05f8ddae19fbd81aa2ae5a6922de399f31e14df6ffdec08426697825edc4c`. A separate local audit
of synthetic, source-valid excerpts is in `synthetic-citation-audit.json`, SHA-256
`5a82cb6226c3a0ab757a26e5bb38903a2d79d4e8234cde5762c7db171d7fabbe`.

**Recommendation for architectural review.** Approve an offline regression fixture for
the same exact canonical span in supporting and contradicting roles. Decide whether to
surface an explicit evidence-role conflict for human adjudication or whether a demonstrably
duplicate span should be excluded from genuine-conflict handling. Preserve clarification
for distinct contradictory statements and preserve fail-closed citation checks. Do not
infer semantic contradiction from role placement alone. Keep additional live runs, the
regression, held-out comparison, and Milestone 4 on hold.

## 3.2C.2 constrained reference selection

The [v4 ADR](decisions/0012-constrain-reference-selection.md) records the shared v3 pattern
defect and the exact request-scoped enum constraints used at the provider boundary. The
[final held-out proposal and change record](HELDOUT_LABEL_REVIEW.md) await independent sign-off.
Previously tagged sources, benchmark results and three failed smoke artifacts below are preserved.

### Tagged v4 Birch Ledger result

One call ran on December 10, 2026 at 23:34:01 UTC from clean source
`e9f2b8d013a271ecc3da6d02bde82e878ccf1126f9744449fba5dc2fd504c282`,
tag `milestone-3.2c2-evaluation-source`, branch `codex/milestone-3.2c-constrained-references`.
Model availability returned HTTP 200, and OpenAI successfully executed strict schema 4 on the
requested and returned `gpt-5.4-mini-2026-03-17`. Skill 4.0.0 instruction SHA-256 was
`512de128bce6faf99fe59311c9f4c6ec79888a5d99eef30829728d14c7df6abc`. Configuration
SHA-256 was `b4994c560683c27f79d26904bf5c80c98d0d220d814cae9f71f963ad9494a955`.
Fixture, lockfile, corpus, BM25 and runtime budgets matched the preceding smoke. The run covered
three blocks and 14 policies. The ignored export is `artifacts/m32c-constrained-references/smoke.json`
with SHA-256 `7564197c6beb2786faaef1d41e13791691748969841ea882cb0d5c536c8fe76f`.

| Candidate | Original category | Resolution and canonical citations | Final outcome |
| --- | --- | --- | --- |
| 1 | Potential violation | Passed | `disposition` → `no_conflict`; suppressed. |
| 2 | Missing information | Passed | Retained: SYN-DP-001.key-ownership, high proposed severity, elevated-information-request signal. |
| 3 | Missing information | Passed | Retained: SYN-DP-001.key-rotation, high proposed severity, elevated-information-request signal. |

**The reference correction passed live; the end-to-end smoke failed at disposition.** Exact
architecture and policy excerpts and full provenance are present for the two retained
information requests. No schema, handle-resolution or canonical citation failure occurred,
so there is no failed reference field to report. Candidate 1's exported `no_conflict` code
can arise from an exception reported as satisfied with supporting references or from reported
requirement satisfaction without contradiction. The export does not retain that suppressed
candidate's assessments or requirement ID, so the specific branch and claim are unknown.
Birch Ledger explicitly documents unencrypted restricted production storage and backups.
Neither retained result identifies that conflict. Do not infer that candidate 1 specifically
identified it. Both retained severity proposals are high for documentation gaps and require
human calibration.

Recommended next diagnostic, subject to approval: distinguish the two `no_conflict` branches
with safe subreason codes plus the validated policy or requirement ID and assessment enums
for suppressed candidates. Reproduce the disposition with synthetic local candidate fixtures
before deciding whether any additional live call is warranted. Keep the reference gate intact.

The call took **6,990 ms**, used **4,078 input and 1,126 output tokens**, and cost an estimated
**$0.00812550**. Cumulative estimated cost was **$0.05005275** of the $3 budget.
The 17-case regression and the held-out comparison were not run. No follow-up call, reasoning
tuning or model change was made.

Offline gates before tagging: default **98 passed, one optional Chroma skip, 90.27% coverage**;
semantic extra **99 passed, 92.65% coverage**. Ruff lint and format, mypy, lockfile and whitespace
checks passed.

The sections below preserve the original v2 evaluation. The [reference contract ADR](decisions/0011-review-scoped-reference-handles.md) documents the 3.2C.1 correction. The [revised held-out labels](HELDOUT_LABEL_REVIEW.md) are a separate proposal.

## 3.2C.1 reference contract smoke

On December 10, 2026 at 23:16:37 UTC, the clean tagged revision
`1b29d10c23bda387a7e1505a065b9f65139fd2c0517d5f60b3b40a27181f6794`
(`milestone-3.2c1-evaluation-source`, branch `codex/milestone-3.2c-reference-handles`)
made one credentialed Birch Ledger call. Preflight returned HTTP 200 and the API returned the
pinned `gpt-5.4-mini-2026-03-17` model with strict schema 3. The skill was 3.0.0 and the
configuration SHA-256 was `01bf39a640dc556d1ed1c67b417e30c6c4a5a84289e9a71808fb8559f9aeccfc`.
The fixture, corpus, lockfile, BM25 settings, timeout, output budget and rates matched the earlier
smokes. Three architecture blocks and 14 policies were covered.

All three typed candidates returned an in-scope, syntactically valid handle with the wrong kind
for its field. They were rejected as `reference_wrong_kind` during wire resolution, before
canonical identity, excerpt, requirement association or disposition checks. No finding was retained.
The sanitized artifact does not identify the failing field or supplied kind. Thus populated typed
assessments were parsed, while relevance, exact citations and application dispositions could not
be verified on a retained live finding. The independent offline tests verify canonical provenance
and the intended assessment and disposition behavior for accepted fixture candidates.

The call took **6,045 ms**, used **3,783 input** and **1,597 output tokens**, and cost an estimated
**$0.01002375**. Including the prior **$0.03190350**, cumulative estimated spending is
**$0.04192725** of $3. The ignored export `artifacts/m32c-reference-handles/smoke.json` has
SHA-256 `daec1c506b1d282509351d0c1cb6deef2602a9014b422fbd072a32dc64acfde8`. Original
v1/v2 source tags, failed smoke exports, baseline labels and scores are preserved. The original
17-scenario regression and both held-out runs were skipped per the smoke gate. No repeat was attempted.

Recommended follow-up for approval: constrain each wire field to its own A, P or R handle schema,
and return safe diagnostics for expected kind and field path without recording model prose or raw
handles. Keep current fail-closed resolution and change no review reasoning or gold. Validate
the refined wire schema offline before authorizing a single new smoke.

Both offline suites passed before tagging: default **95 passed, one optional Chroma skip,
90.06% coverage**; semantic extra **96 passed, 92.49% coverage**. The default suite emitted the
existing Starlette warning. Ruff lint and format, mypy, lockfile and whitespace checks passed.

## Decision

OpenAI accepted the v2 Structured Outputs schema. The Birch Ledger workflow failed its end-to-end gate twice because every candidate's policy snapshot reference disagreed with the canonical snapshot. The application rejected them. The v2 regression and paired comparison have no results. Keep Milestone 4 on hold.

## Source, data, and isolation

| Item | Recorded value |
| --- | --- |
| V1 source | `abf34e29bdfbb719c363de19d696455b5901841ba4587702912e23610cf7aeaa` / `milestone-3.2a-source-baseline`; clean detached worktree at `/private/tmp/aara-32c-v1`; no provider call |
| V2 source | `e27ce6d23af05ac6870e6358e271b55195209adad19bf5e7c8ae29ddfc62222a` / `milestone-3.2b-evaluation-source`; checkout clean during both smoke calls |
| Lockfile SHA-256 | `477d6abeedcd0e1397b3b323050b9224822c23faac60d19cb3b649abfbe21992` |
| Original regression dataset SHA-256 | `1352e968ccaae4aa592424ea11ec5761e5ad8a59e1702eac6a82089c7ea80be5` |
| Birch Ledger input SHA-256 | `93b897018d5c69c9d83eebd13ea6202cde1f2978a9ab46743958a91c66b3a79c` |
| Corpus SHA-256 | `76b5381287c02b1d3e6d37063184f96ba9220c28e05ff51d7045acbe2d5ab8a3` |
| Model | Requested and returned `gpt-5.4-mini-2026-03-17`, the historical resolved model |
| Skill | V1 1.0.0 / schema 1. V2 2.0.0 / schema 2 / instruction SHA-256 `edc44490d4f3cf12c255b76e34f0b8cc13643e91199e84b41233c46380a98f18` |
| Runtime | BM25 plus mandatory-domain coverage, top-k 8, candidate-k 20, unused lexical RRF k 60. Budget 56,000 input bytes, 40 blocks, 16 policies, 4,000 output tokens. 60-second timeout. Rates $0.75 input and $4.50 output per million. |
| V2 config SHA-256 | `079573e65edb7b3752b447a35d7bb708e1be278ac06fa284200c1b89fa7d3ec7` |

The [historical export](BENCHMARK_ADJUDICATION.md) predates these source snapshots and remains a historical reference. The source audit found the safe `.env.example` template in Git and verified that the live dotenv and report directory were ignored. Configuration and credential values were supplied locally; credentials were not recorded.

## Smoke evidence and failure analysis

The model metadata preflight returned HTTP 200 twice. That confirmed model access; remaining quota or account credit cannot be inferred from that endpoint. Both subsequent Responses calls succeeded. The operator runner checked the pinned configuration and used a $3 cumulative estimated budget. It reserved estimated cost before each call from serialized input, schema size, framing allowance and the maximum output tokens. It reconciled with reported token usage after each call, reserved charges when usage was unavailable, and stopped the regression on failed smoke or repeated provider errors. The second attempt carried forward the first call's cost. Actual invoices can differ from estimates.

| Attempt | Output and validation | Latency | Tokens in / out | Cost estimate |
| --- | --- | ---: | ---: | ---: |
| Initial, December 10, 2026 | Typed v2 output. 2 potential violations, 0 retained. 2 policy snapshot mismatches. | 9.830 s | 8,963 / 1,775 | $0.01470975 |
| Same-input repeat | Typed v2 output. 2 potential violations and 1 missing-information candidate, 0 retained. 3 policy snapshot mismatches. | 11.312 s | 8,963 / 2,327 | $0.01719375 |
| Total | 5 typed candidates, 0 passed citation validation, 0 classification dispositions evaluated | 21.142 s summed | 17,926 / 4,102 | $0.03190350 |

The v2 contract requires applicability, satisfaction, supporting and contradicting citation fields, exception assessment, severity rationale and a nullable requirement identifier. No candidate triggered an invalid-batch or invalid-candidate code, and the original proposed categories survived in diagnostics. A policy snapshot mismatch occurred before clause validation and the disposition gate. The safe exports omit rejected payloads, so they cannot confirm which wrong snapshot was supplied, the actual clause selections, evidence sufficiency, or exception and severity reasoning. Do not infer a classification downgrade from a source rejection. The repeated first failing stage is consistent with a reference-copying problem. There was no provider schema rejection to patch.

A later approved change could use application-issued short policy source handles that resolve only within the pinned context. Require exact excerpt and clause validation after resolving a handle. Preserve full canonical IDs in retained findings. Test unknown, out-of-scope and cross-policy handles and forged excerpts offline, then repeat the smoke on a clean newly tagged revision. Silently replacing invalid source IDs would defeat the existing citation gate. No application or skill tuning was performed for this evaluation.

Local artifacts (ignored) are `artifacts/m32c/smoke.json` (SHA-256 `bc0b191d3c5481b65d806b0de07deb43c38a96b8b666be083c35094e31d4e650`) and `artifacts/m32c/repeat/smoke.json` (SHA-256 `4a787903acc0a5b935b59a9cc46a9ba188e95b0f2f52347f1b9b00568060c6`).

## Original v2 benchmark gate (historical)

The unchanged 17-case regression was gated on at least one retained, source-valid v2 finding with a populated assessment and requirement identifier, without structural errors. Neither smoke passed that gate. Do not treat the two smoke calls as v2 benchmark results or compute a precision delta from zero retained candidates.

| Metric | Historical v1 | v2 regression |
| --- | ---: | --- |
| Precision / recall / F1 | 8/14 (57.1%) / 8/10 (80.0%) / 66.7% | Unrun |
| Classification accuracy on matched policies | 8/9 (88.9%) | Unrun |
| Expected-empty scenarios with retained findings | 3/7 (42.9%) | Unrun |
| Retained citation integrity | 43/43 (100%) | Unrun |
| Structured output validity | 16/16 (100%) | Unrun |
| Severity agreement | 4/5 (80%) | Unrun |
| Critical gold recall | 1/1 | Unrun |
| Median model latency | 3.976 s | Unrun |

## Held-out approval package

Review [security-heldout-v1.proposed.json](../tests/fixtures/security-heldout-v1.proposed.json). This assistant authored 60 new scenario descriptions independently of the original fixture text, from the policy obligations and failure strata. A separate human reviewer has yet to adjudicate the labels. The proposal digest is `39f45b87449f1a404f4b92811ca6c4e8bf00f105b829633c646af3a742cf7083`. Nothing in the proposal was sent to a model. Freeze the approved bytes and digest before execution, with a change record if review changes any answers.

Each of the six strata contains ten scenarios: explicit violations, compliant or irrelevant controls, ambiguous or missing facts, documented or uncertain exceptions, contradictory architecture or approval records, and critical/multi-obligation/adversarial cases. The proposal contains 19 required potential violations and 27 required information requests, including five critical severity labels. The `focus` object records policy and pilot clause IDs, applicability, exception assessment, and conflict presence. A null clause is parent-policy granularity. Separate expected entries represent multiple obligations even when they belong to one policy. The focus is the primary assessment target when a case has several obligations. Class and severity in `expected` are per finding. `acceptable_alternatives` lists scenarios needing independent judgment about abstention, severity, or verification requests. Explicit scope or exception uncertainty is an expectation about the supplied architecture, not an independent approval check.

Ask independent reviewers to check particularly whether optional exception approval verification is in scope, whether compliant fixtures contain incidental documentation gaps, and whether critical labels are supported by common severity guidance. Report legitimate additional findings separately rather than silently revising the gold file after execution.

## Reproduction and paired comparison protocol

The reviewed [operator runner](../scripts/m32c_live_regression.py) documents the exact case inputs, source checks, pinned model, and budget and failure gates. Keep it outside the clean evaluation checkout, install the tagged v2 source in an isolated virtual environment, and run from the tagged repository root with the operator's secure local configuration. In a fresh approved run, the original export must be under `artifacts/m31-live/` and the output location must be fresh. Preserve earlier attempts separately and account for their spend if resuming the same milestone. An example command after separate authorization is:

```bash
/path/to/tagged-v2-env/bin/python /path/outside/checkout/m32c_live_regression.py \
  --send-synthetic-to-openai
```

For a later paired run, separate clean worktrees and virtual environments must resolve imports to their own source, share the approved dataset digest, model snapshot, corpus, limits, and cost rates, and separately record each commit and settings. V1 and v2 differ in skill instructions, schemas, application disposition and the v2 clause overlay. The held-out proposal format deliberately differs from the legacy execution CLI fixture format. A reviewed converter must send only scenario architecture text, keep labels offline, and apply the same deterministic input transforms for both variants.

For adjudication, randomize the side labels and present only normalized claims, evidence, original and final classifications, and failed-validation stages. Unblind after independent review, then summarize paired counts per scenario for improved, unchanged and regressed outcomes. Report the [metric definitions](QUALITY_IMPROVEMENT_PLAN.md#held-out-evaluation-proposal), including per-reference and candidate integrity, applicability, exceptions and contradictions, unnecessary information requests, severity agreement, critical detection, failure rates, median/p95 latency, tokens and cost. Account separately for claims the model proposed, claims the application retained, and gold matches. Verify every critical gold obligation before and after the disposition stage to detect genuine risks lost through downgrades or suppression. A paired pilot is descriptive without a suitable uncertainty analysis.

## Quality gates

- Offline `uv run pytest`: 85 passed, one optional Chroma test skipped, 89.60% coverage, one Starlette test-client dependency warning.
- Offline `uv run --extra semantic pytest`: 86 passed, 92.20% coverage.
- Ruff lint and format, mypy, lockfile and Git diff whitespace checks passed. The proposal was separately checked for 60 unique IDs and inputs, six balanced strata, valid policy/requirement mappings, and no exact overlap with v1 architecture texts.
