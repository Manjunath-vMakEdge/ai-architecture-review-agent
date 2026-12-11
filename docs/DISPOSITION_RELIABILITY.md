# Milestone 3.2C.3 disposition reliability

## Historical root cause and limits

Read the frozen [v4 source](../src/architecture_review_agent/application/validate_findings.py) at
`e9f2b8d` for the original decision. It emitted `no_conflict` in exactly two cases, evaluated in
this order:

1. The candidate reported that exception conditions appeared satisfied, attached at least one
   source-valid architecture exception citation, quoted the complete policy exception field, and
   reported no conflict. This branch applied to either original classification and came after
   the supported out-of-scope check.
2. The candidate proposed a potential violation, the requirement was mandatory, the candidate
   reported satisfaction as `satisfied`, and no conflict was reported. No additional check of
   semantic relevance occurred at this branch. A supported out-of-scope or exception disposition
   could preempt it.

Here, conflict means at least one cited contrary architecture excerpt **or** a reported
satisfaction of `conflicting`. Absence of conflict merely permits other conditions to decide
the result. It never suppresses a violation by itself. A supported `not_applicable` assessment
uses `out_of_scope`, not `no_conflict`. Requirement IDs gate canonical validation and distinguish
findings during deduplication. They do not alter the suppression predicates.

The demonstrated defect was observability: a potential violation paired with `satisfied` could
be suppressed with a generic reason that concealed the model's internal disagreement. The same
generic reason was used for an apparently satisfied exception. Source-valid excerpts can support
the opposite of the model's assertion. The app checks their presence and fidelity and cannot
infer their meaning. No demonstrated defect justified a change to the disposition rules.

The historical v4 export omitted candidate 1's requirement ID, assessment enums and evidence.
It cannot tell which branch ran or whether that candidate was about the encryption obligation.
Both potential paths were reproduced with controlled fixtures. Neither fixture reconstructs the
historical model output.

## Complete decision matrix

This is a prioritized decision table. The first matching row applies, and unspecified dimensions
in a row can take any value. It covers all enum and citation-presence combinations without
listing repeated rows. Structural, reference and canonical citation validation must first pass.
`PV` denotes potential violation. `MI` denotes missing information.

| Priority | Condition | Outcome and diagnostic reason |
| --- | --- | --- |
| 1 | No conflict, applicability `not_applicable`, and at least one applicability architecture reference plus a full applicability field quote | Suppress with `out_of_scope` and `policy_not_applicable`. |
| 2 | No conflict, exception `conditions_appear_satisfied`, at least one exception architecture reference and a full exception field quote | Suppress with `no_conflict` and `exception_appears_satisfied`. |
| 3 | PV against a nonmandatory requirement, including where conflict exists | Reject with `nonmandatory_violation` and `nonmandatory_requirement`. |
| 4 | PV against a mandatory requirement with `satisfied` and no conflict | Suppress with `no_conflict` and `requirement_reported_satisfied`. |
| 5 | Remaining candidates: conflict; or PV with unresolved scope, any state other than `not_satisfied`, or missing support; or exception anything other than `not_applicable`; or PV lacking evidence for exception nonapplicability | Retain as MI with `clarification_required` and every applicable contributing reason. A candidate already labeled MI keeps that classification. |
| 6 | Remaining candidates | Retain as proposed. A mandatory PV with applicable scope and its citations, `not_satisfied`, supporting architecture and requirement citations, supported exception nonapplicability and no conflict reaches this row. |
| 7 | Post-classification duplicate of a previously retained finding | Suppress duplicate with `duplicate_finding`. Preserve existing resolved category for the duplicate diagnostic. |

Row 5 treats scope as established for a PV only when applicable **and** supported by architecture
evidence and the complete policy applicability field. A PV needs architecture evidence and a
requirement citation in addition to its exact reference checks. Unknown, undocumented and
conflicting requirement states are distinct from reported non-satisfaction. An unsupported
exception satisfaction claim cannot qualify for row 2. An MI may still be retained when scope
or satisfaction is unknown, without implying an operational failure. Advisory classification
follows the same non-PV branches as MI.

Tests exercise all 240 combinations of three scope values, five satisfaction values (including
`documentation_gap`), four exception values, two proposed classifications and presence/absence
of contrary references with source-valid roles. Existing tests also cover missing support,
missing exception evidence, nonmandatory policy, and deduplication.

## Diagnostic contract

Each source-valid candidate has an indexed `ValidationOutcome` containing the original
classification, final classification if any, validation code, stage and contributing reason
codes. The new `disposition` record adds the validated standard and requirement IDs, model scope,
satisfaction and exception enums, a contrary-evidence presence flag, proposed severity,
one precise decision reason, and zero or more inconsistency codes. Suppression and rejection
still export the record. Invalid citations do not populate it. Historical artifacts read with
the field absent.

The flags are `violation_with_satisfied_requirement`, `violation_with_inapplicable_policy`,
`violation_with_satisfied_exception`, and `decisive_state_with_contrary_evidence`. They describe
internal tension in the reported claim, independent of the decision reason. For example,
labeling a requirement unsatisfied while reporting a satisfied exception may be coherent, but
the unconditional PV is inconsistent with the reported exception and is flagged. A decisive
satisfaction state alongside unresolved contrary evidence triggers clarification. The record
has no rejected prose, source excerpts, raw handles, credentials or authorization headers.
Retained findings continue to carry canonical evidence as before.

## Controlled Birch Ledger replay

The offline transport supplies schema v4 handles selected from the actual serialized request.
Use the Birch Ledger fixture plus a synthetic contradictory sentence for case F. Cases A–E
do not cite that addition. This tests how the application handles reported evidence, not
whether a live model notices every fact.

| Case | Controlled assessment | Observed application result |
| --- | --- | --- |
| A | Applicable encryption obligation, explicitly unencrypted stores, exception inapplicable | Retained high potential violation, `SYN-DP-001.encryption`. |
| B | Key owner undocumented | Retained medium missing information, `SYN-DP-001.key-ownership`. |
| C | No key rotation schedule documented | Retained medium missing information, `SYN-DP-001.key-rotation`. |
| D | Proposed violation with satisfaction reported as `satisfied` | Suppressed, `requirement_reported_satisfied`, flagged as inconsistent. |
| E | Violating candidate incorrectly reports a satisfied exception and cites the exact “No exception is recorded” text | Suppressed, `exception_appears_satisfied`, flagged as inconsistent. Quotation fidelity does not verify that the excerpt establishes exception conditions. |
| F | Violating candidate cites a conflicting backup record | Retained as clarification, with conflicting-evidence reason and original classification intact. |

All six candidates passed canonical citation checks. A, B, and C remained distinct within
one policy. E demonstrates an explicit semantic limitation of the existing architecture,
not an invitation to special-case a fixture or loosen exact citation validation.

## Single subsequent smoke recommendation

After architectural approval, run Birch Ledger once from this clean committed revision on
the existing pinned model with the same inputs and budget. Carry forward **$0.05005275**
of cumulative estimated spend. Record all candidate dispositions and flags. Require at least
one source-valid potential violation for the at-rest encryption obligation. If it is absent,
separate a missing candidate from a reported satisfaction, exception, or scope suppression.
Inspect the returned metadata before proposing a change. Stop before regression or held-out
execution unless separately authorized.

## Verification

- Offline `uv run pytest`: 339 passed, one optional Chroma skip, 90.57% coverage,
  one Starlette dependency warning.
- Offline `uv run --extra semantic pytest`: 340 passed, 92.91% coverage.
- Ruff lint and format, mypy, lockfile and Git whitespace checks passed.
- Offline replay reproduced all 17 historical score fields. All four smoke exports parsed
  and retained their original digests, as did the held-out proposals. No provider calls ran.
