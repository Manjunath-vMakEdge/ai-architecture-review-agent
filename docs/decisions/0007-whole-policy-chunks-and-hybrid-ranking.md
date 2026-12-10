# ADR 0007 — Whole-policy chunks and hybrid ranking

- Status: Accepted for Milestone 2
- Date: 2026-12-10

Use versioned JSON Lines as the corpus source and reuse the ingestion snapshot identity algorithm. One policy occupies one source line and one indivisible retrieval chunk. Oversized records fail visibly. This preserves applicability and exceptions, simplifies citation resolution, and ties all block IDs to the pinned source snapshot.

Use offline BM25 as the default and configured embeddings with a disposable local Chroma index for semantic ranking. Combine candidate lists using reciprocal rank fusion with deterministic tie rules. Directly adding raw scores would require calibration across unrelated score distributions. Semantic score alone can miss literal policy terms, and lexical score alone cannot reliably resolve paraphrases.

The vector store returns only candidate IDs and scores. The application verifies scope and resolves policy evidence from the validated corpus, so a stale index cannot introduce a new policy source. Index manifests pin build inputs and the embedding revision. Uploaded architecture blocks remain query context and are never inserted into the policy index.
