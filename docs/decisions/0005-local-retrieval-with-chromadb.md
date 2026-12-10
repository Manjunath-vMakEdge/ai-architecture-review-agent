# ADR 0005: Rebuildable ChromaDB index for local retrieval

- Status: Accepted for optional local semantic retrieval in Milestone 2
- Date: 2026-12-10

## Context

The preferred stack includes ChromaDB and the initial corpus is small, synthetic, and local. Organizational standards also contain exact IDs and applicability metadata that semantic search alone may miss. Production scale and availability needs are unknown.

## Decision

Use source-controlled, versioned synthetic standard documents as the system of record and build a disposable ChromaDB index locally. Apply metadata filters before ranking and evaluate semantic retrieval against lexical/hybrid baselines. Pin corpus, chunker, embedding configuration, and index versions in review manifests.

## Consequences

- Local setup and RAG demonstration are straightforward.
- The index is reproducible and contains no authoritative-only copy of standards.
- Exact matching/hybrid logic adds retrieval work beyond ChromaDB defaults.
- ChromaDB is not automatically endorsed for the later AWS production topology.

## Alternatives considered

- Managed vector service now: deferred until scale, availability, networking, and cost requirements exist.
- Semantic-only search: rejected as an assumption pending evaluation.
- Keyword-only search: retained as a baseline but likely insufficient for paraphrased architecture language.
