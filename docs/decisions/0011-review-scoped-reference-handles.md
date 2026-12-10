# ADR 0011: Application-issued evidence handles

Accepted for Milestone 3.2C.1.

Two v2 Birch Ledger calls returned five typed candidates. All failed policy snapshot validation. Requiring the model to reproduce canonical hashes introduced a failure point without improving the integrity of exact excerpts.

The OpenAI adapter creates an immutable registry after context selection. Architecture, policy and requirement handles use distinct A, P and R prefixes and ordered indices. A scope suffix derives from the bounded evidence and an execution nonce. Assignments are deterministic for the same ordered packet and nonce. Each actual request generates a fresh nonce, even for identical documents. A handle identifies an entry in that request's registry. It is neither a secret nor proof that the evidence supports a claim.

The v3 wire schema replaces source IDs with handles. The registry resolves a candidate against only the bounded context sent in that call, then constructs canonical references. Unknown, malformed, wrong-kind and foreign-scope handles fail closed. The application still validates canonical snapshot and block identities, policy version and field, requirement association, exact excerpts and mixed policies. Supporting, applicability, contrary and exception evidence use the same architecture map. The gate applies the existing classification and severity rules.

The registry lives for one execution and is discarded with the provider response. Canonical result IDs, source locators, and validation outcomes remain compatible. The v3 wire schema and skill are versioned separately from v2. Historical artifacts remain readable. A valid handle can still select the wrong allowed source or support an erroneous interpretation. Retain human semantic review. Prefer short scoped handles over allowing the model to supply arbitrary canonical IDs or silently correcting nonmatching references.
