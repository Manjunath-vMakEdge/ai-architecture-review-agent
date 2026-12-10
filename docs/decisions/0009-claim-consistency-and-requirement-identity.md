# ADR 0009 — Claim consistency and requirement identity

Status: Accepted for Milestone 3.2B.

Schema v2 separates the recommended classification from the structured model assessment. The application checks exact references and the consistency of reported scope, control state, exceptions and contrary evidence. It preserves the original recommendation category, reason codes, and final category. An accepted citation or assessment is still subject to human review. A supported exception assessment can suppress a contradiction-free claim. Its suppression code does not establish independent approval.

Pilot requirement IDs in an application-owned, policy-version-pinned overlay for SYN-DP-001 and SYN-IAM-002. IDs point to exact substrings of the policy requirement and preserve the parent ID, policy version, source, applicability and full exceptions. Stay with whole-policy chunks and the existing retrieval strategy. A corpus-wide clause migration would require policy owner review and introduce version and matching churn. An overlay keeps the original corpus fingerprint and v1 policy mapping but requires explicit checks when policy text changes. Use the clause ID when available and fall back to parent policy identity elsewhere.

Preserve proposed severity, rationale and canonical policy guidance as separate fields. Output a consistency signal for uncertainty and elevated information requests. There is no automatic severity override. This avoids tuning severity to individual benchmark cases. Human final severity and durable disposition are later concerns.

The v2 provider response contract is intentionally incompatible with unversioned v1 candidate payloads. The additive review-result fields have defaults so saved v1 exports remain readable. Policy IDs still drive the frozen scorer. Clause-aware human matching belongs to the held-out evaluation.

Alternatives include prompt-only guidance, broad corpus migration and a secondary verification model. Prompt-only guidance cannot enforce consistent output. A broader migration would alter the comparison surface, and a second model would add another disclosure path, uncertain benefit, latency and cost.
