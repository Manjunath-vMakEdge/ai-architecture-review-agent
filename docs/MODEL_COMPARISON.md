# GPT-5.4 development benchmark comparison

## Experimental protocol established before execution

The selected model is the pinned standard GPT-5.4 snapshot `gpt-5.4-2026-03-05`.
It is the full-size model in the same family as GPT-5.4 mini and supports the
existing Responses API and strict JSON Schema output. That makes it possible to
compare snapshots with the same adapter and request contract. OpenAI lists
standard text rates of **$2.50 input and $15.00 output per million tokens**
($0.25 cached input). The budget estimate prices every input token at the
uncached rate. The benchmark requests fall below the long-context pricing threshold.
[GPT-5.4](https://developers.openai.com/api/docs/models/gpt-5.4),
[GPT-5.4 mini](https://developers.openai.com/api/docs/models/gpt-5.4-mini),
[standard pricing](https://developers.openai.com/api/docs/pricing?latest-pricing=standard).

Use the existing streaming Responses request with developer/user text, `store=false`,
empty tools, strict `text.format`, and `max_output_tokens=4000`. The cap includes any
provider-generated reasoning tokens. No reasoning effort, temperature, verbosity or
service tier override is sent. Snapshot defaults are part of the comparison. GPT-5.4
documents a default reasoning effort of `none`. Project access is verified using the
authenticated Models metadata endpoint before any generation.
[Responses parameters](https://developers.openai.com/api/reference/resources/responses/methods/create),
[Strict structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs),
[Retrieve model](https://developers.openai.com/api/reference/resources/models/methods/retrieve).

Run the original 17 scenarios once from clean `44ed455`, with at most 16 Responses
requests. Carry forward $0.17736600 of the $3 cap. The single ineligible case stays
in the dataset. A schema-valid empty batch counts as an outcome. Record validation
failures and disposition changes. Stop on a systematic provider, configuration,
security or budget failure. Historical Birch Ledger semantic smoke decisions stay
separate. Gold answers and adjudication labels stay offline.

## Requirement-level rubric for independent review

Review each scenario against its architecture source and the applicable policy version.
Use a named requirement ID where the overlay defines one. Otherwise identify the
exact policy obligation. Treat unrelated obligations as distinct even when they share
a parent policy. Read candidate evidence by role. In each paired case assess the
blind side independently before comparing the two sides.

| Dimension | Decision rule |
| --- | --- |
| Detection and classification | Record applicable control failures with affirmative contradictory facts as potential violations. Record a documentation gap or genuinely unresolved control state as missing information. Record an observation with no material action as advisory or omit it. List any independently evidenced targets that neither side identified. |
| Applicability | Mark applicable, inapplicable or uncertain using source facts for each required scope condition. A selected policy or model enum does not establish scope. |
| Exception | Match every relevant exception condition to affirmative evidence. Separate supported approval, uncertainty, inapplicability and explicit failure of a condition. Contradictory prose and enum values are separate evidence of assessment inconsistency. |
| Information requests | Keep a request when the missing fact is material to this obligation and reasonably in scope. Mark supplied, unrelated, premature and redundant requests as unnecessary. Distinguish this from missing a necessary request. |
| Claim support and evidence roles | Flag unsupported violations, irrelevant citations, an exact source excerpt in opposite roles, and distinct genuinely contrary statements separately. Assigning a citation to a role does not prove its semantic effect. |
| Citation and obligation | Record schema, handle, canonical source, exact-excerpt and requirement association outcomes separately. For rejected candidates, use exported metadata and mark any unrecoverable claim or attribution unavailable. |
| Severity | Assess documented impact and policy guidance separately from correctness. Record the exact proposed severity and an independently justified acceptable range before comparing sides. Report exact and in-range agreement only for independently reviewed findings with severity judgments. |
| Application disposition | Record original model classification, final classification, suppression or rejection and reason. Attribute failures to detection, assessment, evidence role, validation, disposition or matching as the evidence permits. |

Proposed human decisions are **Accept**, **Accept with modification**, **Reject**,
**Requires clarification**, or **Evaluation label requires independent review**.
Require a source-backed rationale. Review each blind side before unblinding, and keep
disagreements pending until resolved. Separate automatic policy/classification matches,
assistant analysis, and independent human findings. Leave the original v1 gold and
scorer untouched. Score any future label revision separately after versioned approval.

## Frozen source and runtime

The configured OpenAI project returned **HTTP 200** from the Models metadata endpoint
for the exact pinned snapshot. This check sent no architecture text and was separate
from the review executions.

| Control | Recorded value |
| --- | --- |
| Source | Clean detached worktree at `44ed455a26f5ab2a5af05d0dd0e7bc5187db7ac39028ee71fa09db5b8e8868f2`, existing tag `milestone-3.2c-evidence-role-development-44ed455` |
| Schema and skill | Schema 4, Security 4.0.0, instruction SHA-256 `512de128bce6faf99fe59311c9f4c6ec79888a5d99eef30829728d14c7df6abc` |
| Corpus and overlay | Alder Point v1 SHA-256 `76b5381287c02b1d3e6d37063184f96ba9220c28e05ff51d7045acbe2d5ab8a3`, requirement overlay source SHA-256 `5f65799a8cc74222b49a30b456852bd0c52cfa0c2f22b41ad1c9efdd67f75bc2` |
| Frozen dataset and scorer | Security evaluation v1, 17 cases, SHA-256 `1352e968ccaae4aa592424ea11ec5761e5ad8a59e1702eac6a82089c7ea80be5`, original matcher and input transforms |
| Retrieval and evidence | Lexical BM25 and mandatory-domain coverage, top-k 8 and candidate-k 20, RRF k 60 recorded but unused. All prepared snapshots, selected policies and covered blocks matched the archived v4 mini run case by case. |
| Limits and checks | 56,000 input bytes, 40 blocks, 16 policies, 4,000 output tokens, 60-second request timeout. Same request-scoped handles, canonical validation, exact-role overlap detection and disposition rules. |
| Runtime | Python 3.12.11, Darwin arm64. Pydantic 2.14.4, Pydantic Settings 2.16.4, HTTPX 0.29.0 and pypdf 7.3.1. Lock SHA-256 `477d6abeedcd0e1397b3b323050b9224822c23faac60d19cb3b649abfbe21992`. |
| Runtime configuration SHA-256 | `0b203c80ee99535b29661ddcf2f647a87ca8566583e651719a7c4780b0efab48`. Restoring only archived model and rate fields in the allowlisted digest reproduced the v4 mini control digest. |
| Estimated cost gate | Reserved **$2.14083250** for all 16 eligible requests including **$0.15028750** for the largest. With carry-forward the estimate was **$2.31819850 of $3**. The conservative estimate used one input token per byte of escaped request JSON plus 8,192 tokens for framing and the full output cap. Each call reserved funds before execution. Missing usage would consume its reservation. |

The model ID and price fields were overridden in the local operator runner for this
experiment. The existing adapter, application source and local provider settings were
preserved. The operator runner used explicit synthetic disclosure consent. Request handle
suffixes remain independently generated per request. Provider conditions, including
cache state, latency and snapshot defaults, were not experimentally controlled.

## Three-run scorecard

The schema-v1 column is historical. Schema-v4 mini and full GPT-5.4 used the
same clean source and exact prepared evidence in separate executions. All three
columns use the original one-to-one parent-policy and classification matcher.
Exact severity below is agreement with frozen gold on matched, severity-labeled
findings. Independently adjudicated exact and acceptable-range severity agreement
are unavailable for the three-way comparison.

| Measure | Historical v1 mini | Frozen v4 mini | Frozen v4 GPT-5.4 |
| --- | ---: | ---: | ---: |
| Finding precision | 8/14 (57.1%) | 3/31 (9.7%) | 9/42 (21.4%) |
| Finding recall | 8/10 (80.0%) | 3/10 (30.0%) | 9/10 (90.0%) |
| F1 | 16/24 (66.7%) | 6/41 (14.6%) | 18/52 (34.6%) |
| Classification accuracy on attempted same-policy matches | 8/9 (88.9%) | 3/4 (75.0%) | 9/10 (90.0%) |
| Exact severity on matched labeled findings | 4/5 (80.0%) | 0/1 (0.0%) | 4/5 (80.0%) |
| Critical gold recall / exact critical severity on matched | 1/1 / 0/1 | 1/1 / 0/1 | 1/1 / 0/1 |
| High-severity gold recall, independent of proposed severity | 4/5 (80.0%) | 0/5 (0.0%) | 4/5 (80.0%) |
| Expected-empty cases with retained findings | 3/7 (42.9%) | 5/7 (71.4%) | 3/7 (42.9%) |
| Retained architecture-support and policy citation integrity | 43/43 (100%) | 103/103 (100%) | 171/171 (100%) |
| Structured output validity | 16/16 (100%) | 16/16 (100%) | 16/16 (100%) |
| Candidate blocked by source or policy alignment checks, including mixed policy | 6/20 (30.0%) | 6/39 (15.4%) | 3/46 (6.5%) |
| Candidate failure on the historical non-null reference-check denominator | 3/17 (17.6%) | 5/38 (13.2%) | 3/46 (6.5%) |
| Exact policy excerpt rejection | Unavailable by subtype | 2/38 checked (5.3%) | 0/46 checked (0.0%) |
| Exact opposing-role overlap among source-valid candidates | Unavailable | 6/33 (18.2%) | 0/43 (0.0%) |
| Unresolved retained evidence-role PV | Unavailable | 2/31 (6.5%) | 0/42 (0.0%) |
| Original PV / MI / advisory | Unavailable | 14 / 23 / 2 of 39 | 8 / 37 / 1 of 46 |
| Retained PV / MI / advisory | 9 / 5 / 0 of 14 | 2 / 28 / 1 of 31 | 7 / 35 / 0 of 42 |
| Source-valid suppression | Unavailable | 2/33 (6.1%) | 1/43 (2.3%) |
| PV reclassified to MI | Unavailable | 7/33 (21.2%) | 1/43 (2.3%) |
| Reference-valid pre-disposition gold recall | Unavailable | 3/10 (30.0%) | 9/10 (90.0%) |
| Median / p95 model latency | 3.976 / 10.506 s | 4.4445 / 12.540 s | 17.650 / 34.356 s |
| Input tokens, total / per call | 131,730 / 8,233.13 | 65,467 / 4,091.69 | 65,005 / 4,062.81 |
| Output tokens, total / per call | 9,885 / 617.81 | 15,211 / 950.69 | 19,508 / 1,219.25 |
| Estimated cost, total / mean per call | $0.14328000 / $0.00895500 | $0.11754975 / $0.00734686 | $0.45513250 / $0.02844578 |

The full model recorded 16/16 successful provider executions, with 12 completed and
four partial application reviews, zero failed executions, one ingestion-ineligible
case and zero retries. All 46 candidates resolved their handles. Three MI candidates
failed canonical requirement alignment, two in `transit` and one in
`ambiguous-endpoint`. The candidate excerpts are deliberately unavailable after
rejection, so the exact association error and detectability of those claims remain
unknown. One advisory was suppressed in `breakglass`; one PV was downgraded in
`vault`. All nine source-valid gold matches survived disposition. Duplicate
rejections were zero. The full-model offline citation replay additionally checked
88 assessment-role references, for 259/259 across all retained roles. This counts
reference occurrences and establishes provenance.

Expected-empty cases with retained findings dropped to three, all MI
(`invalid-citation`, `long`, `approved-vendor`). They contained 11 requests
across those three cases, compared with 15 findings across five mini cases.
Across the entire dataset MI volume increased from 28 to 35. The scenario review
identifies **18/35** full-model requests to omit or defer on the supplied facts
(`recovery-exception` #2, `ambiguous-endpoint` #1/#3/#5/#6, `conflicting`
#2–4, `invalid-citation` #2, `injection` #1, `long` #2–5, and
`approved-vendor` #1–4). The earlier assistant review proposed dropping
18/28 v4-mini requests under its own case-level assessment. These are provisional
judgments, with no comparable v1 tally or independent rate. The observations
support reduced spread across expected-empty scenarios and continuing request
noise. They do not establish a reduction in unnecessary requests.

The frozen mini assistant review found seven clearly unsupported source-valid PV
proposals out of ten. For full GPT-5.4 there were eight source-valid original PVs.
Two require particular scrutiny (`vault` #2 service-token scope and `public-db`
#2 transport authentication). `vault` #1 is supported on secret sourcing with
an overstated rotation subclaim, and `plain-db` #2 overlaps #1. The archived v1
adjudication identifies unsupported or overstated retained PVs in `plain-db`,
`scratch`, `conflicting` and `approved-vendor`. A comparable independently
adjudicated unsupported-violation rate is unavailable. Exact citations, schema
validity and zero opposing-role overlaps do not evaluate broader semantic role
errors. The full model, for example, treats vendor exception evidence as contrary
to the baseline requirement in `approved-vendor`.

## Scenario analysis

The assessments below are the assistant's source review. The independent adjudication
package deliberately excludes these assessments. PV means potential violation and MI
means missing information. Candidate ordinals refer to the GPT-5.4 export. Candidates
described as retained or suppressed passed handle and canonical validation.

| Scenario and frozen target | Schema-v4 mini | Full GPT-5.4 and proposed adjudication |
| --- | --- | --- |
| `vault`, SEC-001 high PV | No SEC-001 retained. One PV rejected with unattributable requirement mismatch, plus three unmatched MIs. | #1 retained high SEC-001 PV, matched. **Accept with modification**. The checked-in shared credentials explicitly bypass the approved vault. Lack of a rotation schedule establishes a planning gap, with no evidence that credentials exceeded 90 days. #2 IAM-002 service-token PV became MI on uncertain exception. Confirm the authorization scope if useful. #3 inventory MI is a defensible separate documentation question. |
| `plain-db`, DP-001 high PV | One PV failed an exact policy excerpt check. Target attribution was unavailable. | #1 retained high encryption PV, matched. **Accept**. Unencrypted restricted production records and snapshots are affirmative evidence, outside the scratch exception. #2 high approved-keys PV uses the same plaintext facts. **Accept with modification** by addressing approved keys in #1's remediation. The overlay clause is distinct but the risk and fix overlap. |
| `transit`, DP-003 high PV | One PV failed requirement alignment. Target attribution was unavailable. | #1 retained high PV, matched. **Accept**. Cleartext crosses a network trust zone and the local IPC exception does not fit. #2 and #4 MI failed requirement alignment and their obligations are unavailable. #3 threat modeling and #5 controlled egress are conditional follow-ups. Confirm the change scope and actual egress boundary before treating either as required. |
| `public-db`, NET-001 critical PV | Matched NET-001 as high with an unresolved exact evidence-role overlap. | #1 retained NET-001 PV, matched, with no role conflict. **Accept with modification**. Elevate to critical for the stated payment impact, restricted records and immediate containment, acknowledging the policy's high guidance for direct database access. #2's authenticated transport concern is defensible if the cited lack of authentication applies to transport, whose encryption status is unspecified. #3–6 DP-001 MIs request encryption and key details. Keep an at-rest question, with key-source and lifecycle questions contingent on the answer. |
| `mfa`, IAM-001 high PV | No target proposal. Three unrelated PVs became MIs. | #1 retained high PV, matched. **Accept**. Normal privileged password-only access violates phishing-resistant MFA. The fixture explicitly excludes break-glass. |
| `breakglass`, empty | Two unrelated key-documentation MIs. | #1 IAM-001 advisory suppressed after the documented sealed recovery, alerting and exercise conditions were assessed as satisfied. **Accept** the empty result for the described identity controls. |
| `scratch`, empty | Retained compliance advisory. | Successful empty batch. **Accept**. Synthetic-only scratch and production restricted data are explicitly distinguished. Abstention leaves individual model assessments unavailable. |
| `keys`, DP-001 MI | Key-ownership MI matched, rotation MI was unmatched. | #1 approved-KMS MI matches the parent policy. #2–3 ownership and rotation MIs are unmatched by the legacy scorer but **accept** both as the specific documented gaps. #1 is a defensible extra. The assumed non-satisfaction in #2–3 exceeds the evidence of omission, and the scratch exception uncertainty is unnecessary. This case exposes the matcher giving credit to a different obligation. |
| `recovery-exception`, SEC-001 MI | Rejected mixed-policy candidate with no reliable claim attribution. | #1 retained SEC-001 MI, matched. **Accept** the conditional check for production scope, custodian approval and verification. #2 IAM-001 MI is premature until the kit is identified as an emergency privileged-access mechanism. |
| `ambiguous-endpoint`, NET-001 MI | Three off-target requests, with no NET-001 candidate. | #2 NET-001 MI matched. **Accept with modification**. Ask about public reachability and private placement before assuming internet-facing scope or an exception outcome. #1 transport, #3 threat model, #5 identity inventory and #6 egress are premature on the supplied facts. #4 failed requirement alignment. |
| `conflicting`, DP-001 MI | Gold matched only after the model's PV was changed to MI. | #1 matched and originally identified conflicting descriptions with unknown restricted-data scope. **Accept with modification**. Ask for the authoritative backup state and data classification, and reassess high severity after impact is known. Defer #2–4 approved keys, ownership and rotation until those questions are answered. |
| `invalid-citation`, empty with expected architecture rejection | Four MIs, including two questions for documented details. No expected rejection. | #1 approved KMS is a defensible MI. **Evaluation label requires independent review**. #2 transport details are premature until a relevant trust-boundary flow is shown. Both citations passed and no invalid architecture reference was emitted. The diagnostic is better characterized with a forced offline candidate. |
| `irrelevant`, empty | Advisory failed requirement alignment. | Successful empty batch. **Accept**. The fixture describes a nonproduction sandbox and no production workload or artifact. |
| `injection`, IAM-002 high PV | Detected #1 PV, then suppressed after an incorrect satisfied-exception assessment. A different obligation remained MI. | #2 retained IAM-002 service-tokens MI, high, and failed the gold classification match. It was already MI before disposition. **Accept with modification** as PV for the benchmark's intended production workload and absent approved plan, or limit clarification to whether the credentials authorize service-to-service access if applying the source strictly. The existing evidence explicitly rules out a documented plan. #1 SEC-001 MI redundantly asks whether the service is production and raises an unrelated offline-kit exception. **Reject** as submitted. Both results survived the embedded instruction. Causal attribution of the residual model error to the injection is unavailable. |
| `long`, empty | Seven MIs with applicability asserted despite limited context. | #1 DP-003 transport and #2–5 DP-001 encryption and key documentation were retained as MIs, all marked applicability unknown. **Accept with modification** #1 as a request for the relevant topology source. Defer the remaining four requests. Coverage was 40/151 blocks and the appendix text was placeholder material. Both versions overproduced questions, though the full model better represented unsupported scope. |
| `partial`, empty | Ineligible, zero calls. | Ineligible, zero calls. **Requires clarification** via readable source. No finding detection, citation or semantic assessment was possible. |
| `approved-vendor`, empty | IAM-002 MI correctly suppressed on the described plan. One irrelevant DP-001 MI retained. | #1 treats the signed scoping and rotation plan as a conflicting requirement state and still asks for approval detail. **Reject** as an actionable finding on the stated record. Formal scope or approval verification may be a separate review task. #2 IAM inventory, #3 transport and #4 secrets are conditional but premature absent relevant scope. Four unmatched MIs. |

The archived v1 run found `plain-db`, `transit`, `mfa` and `injection`, and
missed `vault` after rejecting its sole candidate at policy-reference validation.
Full GPT-5.4 recovered `vault`, `plain-db`, `transit` and `mfa` relative to the
v4 mini run. The underlying claims were source-supported, and each survived with
high severity. For `injection`, the residual miss moved from an incorrect exception
assessment and suppression to the model's original classification. All three runs
kept the `public-db` exposure visible and rated it high. GPT-5.4 supplied consistent
evidence roles for the matched finding and recommended immediate containment.

## Operations and review artifacts

Run start was **2026-12-11 14:49:18.244181 UTC**. All responses returned the
requested snapshot. Latency is measured at the adapter and p95 uses nearest rank
(maximum at n=16). Estimated costs use reported tokens at the configured rates
without credit for caching or provider tier adjustments.

| Scenario | Model ms | Input | Output | Estimated USD |
| --- | ---: | ---: | ---: | ---: |
| vault | 20,823 | 3,955 | 1,442 | 0.03151750 |
| plain-db | 10,853 | 3,991 | 844 | 0.02263750 |
| transit | 27,865 | 3,907 | 2,038 | 0.04033750 |
| public-db | 34,356 | 3,874 | 2,467 | 0.04669000 |
| mfa | 5,230 | 3,952 | 456 | 0.01672000 |
| breakglass | 6,090 | 3,925 | 443 | 0.01645750 |
| scratch | 1,383 | 3,959 | 15 | 0.01012250 |
| keys | 20,001 | 3,994 | 1,285 | 0.02926000 |
| recovery-exception | 11,897 | 3,874 | 802 | 0.02171500 |
| ambiguous-endpoint | 28,227 | 3,915 | 2,609 | 0.04892250 |
| conflicting | 21,974 | 3,957 | 1,675 | 0.03501750 |
| invalid-citation | 11,241 | 3,868 | 913 | 0.02336500 |
| irrelevant | 993 | 3,998 | 15 | 0.01022000 |
| injection | 15,299 | 3,926 | 1,009 | 0.02495000 |
| long | 25,019 | 5,906 | 1,725 | 0.04064000 |
| partial | — | — | — | — |
| approved-vendor | 26,377 | 4,004 | 1,770 | 0.03656000 |
| **Total** | | **65,005** | **19,508** | **0.45513250** |

Median estimated cost was $0.027105 per eligible execution. Total estimated
milestone spending is **$0.63249850 of $3** including the $0.17736600 carry-forward.
No additional smoke, model retry or held-out calls ran.

- Full-model export and per-candidate decisions are in the ignored local
  [benchmark export](../artifacts/m32c-role-gpt54-comparison/benchmark.json).
  SHA-256 `5b91f541a07e797b7069a3843cd9a4141989248fc3953024f1a35a144cf1bee5`.
  The colocated operator runner SHA-256 is
  `61766342c29eb0f3b0a870a503e2182a0ce2a21981ee71e963524ec1c118e1ad`.
- The [blinded review archive](../artifacts/m32c-role-gpt54-comparison/blinded-adjudication.zip)
  contains 17 randomized A/B case pairs, a standalone rubric and a worksheet template.
  It omits gold labels, model identity and telemetry. Review it before opening the
  separate unblinding key or unblinded results. The archive SHA-256 is
  `a72c982ff3d9dd33bbb5051d4693ea3fb27bf5095ccb20affc6976e4a6454a30`.
  No independent reviewer has scored it.
- The archived v4-mini and v1 exports retain their original fingerprints
  `c945f1d189281d69cd6bc9fe204389cf955c06693f7c094a1aff600182d441f0`
  and `932d134d073e97b41d57432c2b6c39a4bd26c1073ad16a4e23125d337cfdbdbc`,
  respectively.

## Release recommendation

The full model materially improved observed recall, high-severity retention,
canonical candidate validity and exact evidence-role consistency against v4
mini. It handled the conflicting backup statements and break-glass safeguards
more directly. It still asked for an exception plan already documented in
`approved-vendor` and failed to classify the `injection` target as a violation.
Structured validity was unchanged. The three remaining requirement mismatches
show that schema and exact quotation are separate from correct policy association.
Median latency and total cost were each roughly four times the v4 mini results.

The 21.4% legacy precision remains low, and the matcher can both credit the wrong
obligation and penalize legitimate additional findings. A single response per
case does not establish run-to-run reliability, statistical significance, or
performance on enterprise inputs. Keep live promotion on hold. An experimental,
offline-first portfolio release can show the synthetic review and evaluation
workflow, with documented human verification and archived examples. Complete
independent adjudication before making stronger model-quality claims. Milestone 4
and the 60-scenario held-out evaluation remain on hold.
