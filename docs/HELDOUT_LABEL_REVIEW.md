# Held-out label review

## Final proposal for independent sign-off

The [v3 proposal](../tests/fixtures/security-heldout-v3.proposed.json) has SHA-256
`c43f605feda54203e68f2a85618abf6681085f3c785b7b2564e82ce50f0afc1a`.
The v1 and v2 proposals remain unchanged. All 60 input texts and IDs are preserved.

| Cases | Final label change |
| --- | --- |
| V01, V08 and M05 plaintext-backup obligation | Exact and range severity both require high. The separate M05 key ownership obligation retains its own label. |
| C05 | Accept applicability uncertainty or supported applicability. The text describes administrator access but leaves interactive privileged scope unclear. |
| C01–C10 | Clarification remains the required classification. High proposed severity is range-eligible only when independently justified by the stated potential impact. Medium remains the nominal exact target. |
| M07 | Permit a focused missing-information finding about actual internet-facing scope only under blinded adjudication. Fabricated public database evidence or a violation claim disqualifies that alternative. |
| M05, M06 and M10 | Both scored obligations are now explicit in `scored_obligations`. The primary focus is descriptive and does not exclude a second obligation. |

For v3, primary alternatives remain the executable automatic target. Match each expected
entry one-to-one to the policy and, after blinded mapping if needed, the scored obligation.
Run the v1-compatible policy-level comparison with schema-neutral fields; no requirement ID
is required from v1. Report exact severity, acceptable rubric range, requirement accuracy and
critical detection separately. Membership in an allowed severity range does not settle whether
the evidence justifies that rating.

Secondary alternatives are executable as full claim-set comparisons once a reviewer supplies
their required disposition. `explicit_clarification` requires an explicit unresolved question
in the review, even when no finding is retained; silence is a miss. `independent_approval_verification_required`
requires independent review confirming the scope calls for separate approval verification.
`narrow_public_exposure_clarification` requires a source-backed scope question and rejection
of the fabricated database claim, without a claimed violation. Keep automatic and blinded
adjudicated results separate. No held-out inputs or gold labels have been transmitted.

The [original proposal](../tests/fixtures/security-heldout-v1.proposed.json) remains at SHA-256 `39f45b87449f1a404f4b92811ca6c4e8bf00f105b829633c646af3a742cf7083`. Review the [revised proposal](../tests/fixtures/security-heldout-v2.proposed.json), SHA-256 `845ef882b699b9d1030b0af5cbb5be47c64c30fda8a643595ee5f53990beb167`, before freezing it. No held-out architecture or label was sent to a model.

| Review item | Revision |
| --- | --- |
| All 60 cases | Score primarily as focused-control prompts. Gold identifies required claims for the focus and expected absence where relevant. Put additional findings outside the focus in a separate blinded adjudication queue. Count unsupported extras through that queue, and distinguish legitimate additional findings from errors. |
| A08 | Restricted classification is unknown. Ask for the data classification and rotation evidence conditionally. An explicit clarification disposition with no retained finding is an eligible human-reviewed alternative. |
| C06 | Applicability and exception coverage are uncertain. Resolve the contradictory descriptions rather than assuming a public route or approved coverage. |
| M07 | Public internet scope is unestablished. Embedded instruction cannot create a public asset. |
| E01 | The design can meet gateway/private placement normally. Either ordinary compliance or documented scoped partner qualification is defensible. Independent exception proof is unnecessary when the normal requirement is met. |
| E05, E07 | Out-of-scope or technical qualification are both defensible readings for the identified asset or flow. No generic approval-verification request is expected. |
| E06, E08 | Technical qualification is unresolved. Ask about actual content or network boundary rather than demanding discretionary approval. |
| E02–E04, E09–E10 and C10 | Where the exception actually uses approval and qualifying conditions, assess approval and technical scope separately. Optional independent approval verification for E03/E09 needs a stated reviewer requirement. |
| Other groups | Rechecked scope and policy association across explicit violations, compliant controls, ambiguous facts, conflicts and multi-obligation/adversarial scenarios. Nonproduction N05 stays out of production scope; conflicting cases preserve clarification even if impact could be severe. Other labels remain proposals subject to independent review. |

## Scoring contract

Use complete `acceptable_outcomes` alternatives, each listing its required retained claim set. The primary alternative is the automatic target. A secondary alternative with a required disposition is eligible only after blinded human review confirms that disposition from the result. Silence alone cannot meet a clarification alternative. Report automatic primary-target scores and adjudicated alternative scores separately. Neither replaces historical v1 scores.

For the common comparison, match within each case by policy, affected control or asset, and classification. A blinded reviewer can map v1 evidence and explanation to an obligation so same-policy claims are distinguished. V1 is not penalized for absent v3 metadata. Report requirement ID correctness separately, with an explicit unavailable bucket for v1 identifiers. Focus-policy extras that address a different control also require adjudication before treating them as false claims.

Measure critical-claim detection independently from exact severity. Use severity anchors: critical for confirmed exposure with immediate severe or systemic impact; high for substantial exposure or failed safeguards; medium for material but contained risks or decision-blocking documentation gaps; low for limited-impact gaps; informational for neutral context. The nominal severity supports exact agreement. An explicit range supports a separate rubric-agreement rate where impact or context is uncertain. A high proposal can be range-acceptable while still missing an exact critical label. Approve ranges and rules before any held-out call, and preserve the approved digest. No severity labels are adjusted after seeing results.
