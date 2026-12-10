# ADR 0004: Source-addressable evidence and strict finding classes

- Status: Accepted
- Date: 2026-12-10

## Context

Architecture review output is useful only when a reviewer can verify it. Model-generated quotations and citations can be fabricated. Absence of information is often incorrectly described as non-compliance.

## Decision

Preserve stable source IDs and locators from ingestion through findings. Validate IDs, locators, and excerpt fidelity against pinned snapshots. Findings use three mutually exclusive classes: `verified_violation`, `missing_information`, and `advisory`. A verified violation requires proposal evidence plus applicable mandatory-policy evidence; unresolved or insufficient evidence cannot remain verified.

## Consequences

- Findings are auditable and safer to review.
- Parser locator stability and snapshot/version management become core requirements.
- Validation may reject plausible findings and increase missing-information results.
- Semantic support cannot be proven by schema checks alone and needs evaluation/human review.

## Alternatives considered

- Free-form reports: rejected because claims cannot be reliably validated or measured.
- Citation strings produced by the model: rejected because existence and fidelity are not guaranteed.
- Binary pass/fail: rejected because it conflates evidence absence, advice, and actual violations.
