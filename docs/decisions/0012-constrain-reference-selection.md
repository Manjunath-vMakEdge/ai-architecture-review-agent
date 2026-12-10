# ADR 0012 — Constrain wire references to current registry

Accepted for Milestone 3.2C.2. Schema v3 assigned architecture, policy and requirement fields
the same `^[APR]…` pattern. All four architecture evidence roles used the architecture citation
definition, and the resolver correctly demanded A for those fields, P for policy evidence
and R for requirement selection. The mismatch was at the provider boundary: all three fields
permitted every kind, and their constraints expressed no membership restriction. Requirement
satisfaction is an assessment enum; its supporting references are the architecture evidence.

Wire v4 emits exact, request-scoped string enums in the shared architecture citation definition,
policy citation definition, and the nonnull requirement alternative. With no requirement overlay,
the requirement field accepts only null. With no architecture or policy collection, the schema
permits only an empty findings array. Production review eligibility already avoids those calls.
The strict object definitions remain closed and every field remains required.

The provider constraints narrow generation. The local decoder and resolver independently check
format, kind, scope and membership, then canonical validation checks IDs, excerpts, policy
fields, clause association and mixed-policy evidence. No handles are repaired. Diagnostic
outcomes separate schema parsing, handle resolution, canonical citation and disposition, using
safe field paths and kind codes. Unknown membership is null when the parser could not read a
typed handle or when no wire handle was involved in canonical validation.

Shared definitions avoid repeating enum members across evidence roles. Scope nonces make schemas
vary between requests, which may reduce schema-cache reuse or add parsing/compilation latency.
Monitor input tokens and latency before considering any cache-oriented design. Stable
cross-request handles would undermine scope isolation. No model, policy, retrieval, evidence
requirements or consistency rules changed. [OpenAI Structured Outputs limits](https://developers.openai.com/api/docs/guides/structured-outputs?api-mode=responses)
