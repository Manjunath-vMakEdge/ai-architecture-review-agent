# Alder Point security review skill

The application loads `skill.json` and `instructions.txt` as reviewed, versioned assets. The model-facing schema is generated from `CandidateBatch` in the domain package, and the application validates the response independently. Bump the skill version when prompts, scope, or candidate semantics change.

The scope includes encryption in transit and at rest, key ownership, secrets, public exposure, private connectivity, authentication and authorization, data classification, and documented exceptions.

- An explicit statement that a restricted database is unencrypted may support a potential violation of SYN-DP-001. Cite the architecture statement and the requirement, then explain applicability and check exceptions.
- A design that omits key ownership warrants an information request if the policy is relevant. A missing statement cannot establish that no key owner exists.
- A synthetic-only scratch store may meet an exception when the evidence establishes every condition. A claimed approval without supporting documentation calls for a follow-up question.

These examples are for development. The labeled evaluation scenarios live separately in `tests/fixtures/security-eval-v1.json`. This application skill is a Python-owned review contract and prompt asset. It neither installs an external agent skill nor grants tool or execution permissions.
