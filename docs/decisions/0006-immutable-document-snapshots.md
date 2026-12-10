# ADR 0006 — Immutable document snapshots and block identity

- Status: Accepted for Milestone 1
- Date: 2026-12-10

The ingestion service returns a frozen snapshot containing raw byte SHA-256, detected type, parser and normalization versions, ordered blocks, and warnings. The snapshot ID hashes a canonical JSON representation of identity and extraction. Each block ID hashes the snapshot ID and one-based block order. A separate checksum covers normalized block text.

Renaming identical bytes leaves the identity intact. Changing the original bytes or parser metadata creates a new snapshot and new block IDs. A limits change preserves IDs when the same extraction succeeds. Normalization uses NFC, LF line endings, control-character removal and trimming. Bump the normalization revision when extraction semantics change.

Filename-based and random identifiers were simpler to generate but would link duplicate inputs inconsistently. Content-only block IDs would collapse repeated text at different locators. Snapshot-scoped IDs support exact citation resolution and require downstream consumers to refer to the pinned snapshot as well as its blocks.

Snapshots are immutable in memory and returned on demand. Persistence and retention belong to a later milestone.
