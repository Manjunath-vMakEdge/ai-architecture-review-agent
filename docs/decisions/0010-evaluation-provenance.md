# ADR 0010 — Evaluation provenance

Status: Accepted for Milestone 3.2B.

At evaluation start capture Git HEAD, working-tree dirty status and dependency lockfile SHA-256. Record the original dataset digest, UTC start time, returned model identities, corpus fingerprints, skill and schema versions, and a SHA-256 of allowlisted runtime controls. The controls include ingestion limits, review budgets, ranking, retrieval mode, instructions digest, provider, configured model, timeout and cost rates. A run with inconsistent per-case settings has an unavailable configuration fingerprint. The case list identifies the subset executed. Git or lockfile metadata can be unavailable outside a checkout.

Hashing all resolved settings would include credentials or unrelated local settings. Record only the curated inputs. Keep the original run and scorer available for replay. A commit plus a dirty flag does not reproduce dirty content. Use a clean checkout and an explicit model snapshot for an attributable comparison.

The local source baseline `abf34e29bdfbb719c363de19d696455b5901841ba4587702912e23610cf7aeaa` is tagged `milestone-3.2a-source-baseline`. It snapshots reviewed source after the historical live run. The original export predates this commit and cannot be attributed to it as exact historical provenance. Its preserved digest is recorded in the adjudication.
