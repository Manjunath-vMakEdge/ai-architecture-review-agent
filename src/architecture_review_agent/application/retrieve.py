"""Build policy chunks, bind an index manifest and retrieve source evidence."""

from collections.abc import Sequence
from hashlib import sha256
from math import isfinite

from architecture_review_agent.application.ingest import digest
from architecture_review_agent.domain.documents import DocumentSnapshot
from architecture_review_agent.domain.standards import (
    ChunkingConfig,
    Corpus,
    EvidenceSource,
    IndexManifest,
    PolicyChunk,
    PolicyFilter,
    RankedChunk,
    RankingConfig,
    RetrievalHit,
    RetrievalMode,
    RetrievalResult,
)
from architecture_review_agent.ports.retrieval import (
    EmbeddingProvider,
    IndexManager,
    LexicalRetriever,
    Vector,
    VectorRetriever,
)


def policy_chunks(corpus: Corpus, config: ChunkingConfig) -> tuple[PolicyChunk, ...]:
    chunks = []
    for entry in corpus.entries:
        standard = entry.standard
        text = "\n".join(
            (
                f"{standard.standard_id} {standard.title}",
                standard.description,
                f"Domain: {standard.domain} | Type: {standard.requirement_type}",
                f"Applicability: {standard.applicability}",
                f"Requirement: {standard.requirement}",
                f"Exceptions: {standard.exceptions}",
                f"Severity guidance: {standard.severity_guidance}",
            )
        )
        if len(text) > config.max_chars:
            raise ValueError(f"{standard.standard_id} exceeds the whole-policy chunk limit.")
        content_hash = sha256(text.encode()).hexdigest()
        source = entry.source
        chunks.append(
            PolicyChunk(
                chunk_id=digest(
                    [source.snapshot_id, source.block_id, config.strategy, content_hash]
                ),
                content_sha256=content_hash,
                text=text,
                standard=standard,
                source=source,
            )
        )
    return tuple(chunks)


def index_manifest(
    corpus: Corpus,
    chunks: Sequence[PolicyChunk],
    config: ChunkingConfig,
    provider: EmbeddingProvider,
    vector_engine: str,
) -> IndexManifest:
    return IndexManifest(
        corpus_fingerprint=corpus.fingerprint,
        parser=corpus.parser,
        chunking=config,
        chunks_fingerprint=digest([chunk.model_dump(mode="json") for chunk in chunks]),
        embedding=provider.identity,
        vector_engine=vector_engine,
    )


def checked_embeddings(provider: EmbeddingProvider, texts: Sequence[str]) -> tuple[Vector, ...]:
    vectors = provider.embed(texts)
    if len(vectors) != len(texts) or any(
        len(vector) != provider.identity.dimensions
        or not all(isfinite(value) for value in vector)
        or not any(vector)
        for vector in vectors
    ):
        raise ValueError("Embedding provider returned invalid vectors.")
    return vectors


def rebuild_index(
    manager: IndexManager,
    manifest: IndexManifest,
    chunks: Sequence[PolicyChunk],
    provider: EmbeddingProvider,
) -> None:
    if provider.identity != manifest.embedding:
        raise ValueError("Embedding identity does not match the index manifest.")
    vectors = checked_embeddings(provider, [chunk.text for chunk in chunks])
    manager.rebuild(manifest, chunks, vectors)


class RetrievalService:
    def __init__(
        self,
        corpus: Corpus,
        chunks: Sequence[PolicyChunk],
        lexical: LexicalRetriever,
        semantic: tuple[IndexManifest, EmbeddingProvider, VectorRetriever] | None = None,
    ) -> None:
        self._corpus = corpus
        self._chunks = {chunk.chunk_id: chunk for chunk in chunks}
        self._lexical = lexical
        if semantic and (
            semantic[0].embedding != semantic[1].identity
            or semantic[0].corpus_fingerprint != corpus.fingerprint
            or semantic[0].chunks_fingerprint
            != digest([chunk.model_dump(mode="json") for chunk in chunks])
        ):
            raise ValueError("Vector index dependencies do not match the retrieval corpus.")
        self._semantic = semantic

    def search_block(
        self,
        snapshot: DocumentSnapshot,
        block_id: str,
        mode: RetrievalMode,
        filters: PolicyFilter,
        ranking: RankingConfig,
    ) -> RetrievalResult:
        for block in snapshot.blocks:
            if block.block_id == block_id:
                result = self.search(block.text, mode, filters, ranking)
                return result.model_copy(
                    update={
                        "query_warnings": snapshot.warnings,
                        "query_source": EvidenceSource(
                            source_name="architecture-document",
                            snapshot_id=snapshot.snapshot_id,
                            block_id=block.block_id,
                            locator=block.locator,
                            text_sha256=block.text_sha256,
                        ),
                    }
                )
        raise ValueError("Query block does not belong to the supplied snapshot.")

    def search(
        self,
        query: str,
        mode: RetrievalMode,
        filters: PolicyFilter,
        ranking: RankingConfig,
    ) -> RetrievalResult:
        if not query.strip() or len(query) > 20_000:
            raise ValueError("Search query must contain 1 to 20,000 characters.")
        eligible = {key for key, chunk in self._chunks.items() if filters.matches(chunk.standard)}
        count = max(ranking.top_k, ranking.candidate_k)
        manifest = None
        lexical: tuple[RankedChunk, ...] = ()
        semantic: tuple[RankedChunk, ...] = ()
        if mode != RetrievalMode.LEXICAL:
            if self._semantic is None:
                raise ValueError("Semantic modes require an explicitly configured vector index.")
            manifest, provider, retriever = self._semantic
            if eligible:
                (vector,) = checked_embeddings(provider, [query])
                semantic = retriever.search(vector, eligible, count)
        if mode != RetrievalMode.SEMANTIC and eligible:
            lexical = self._lexical.search(query, eligible, count)
        ranks = []
        for results in (lexical, semantic):
            ids = [item.chunk_id for item in results]
            if len(set(ids)) != len(ids) or not set(ids).issubset(eligible):
                raise ValueError("Retriever returned duplicate or out-of-scope chunks.")
            ranks.append({key: rank for rank, key in enumerate(ids, 1)})
        lr, sr = ranks
        scores = {item.chunk_id: item.score for item in lexical + semantic}
        if mode == RetrievalMode.HYBRID:
            scores = {
                key: sum(1 / (ranking.rrf_k + r[key]) for r in ranks if key in r)
                for key in lr.keys() | sr.keys()
            }
        ordered = sorted(
            scores,
            key=lambda key: (
                -scores[key],
                self._chunks[key].standard.standard_id,
                self._chunks[key].standard.version,
                key,
            ),
        )
        return RetrievalResult(
            mode=mode,
            corpus_fingerprint=self._corpus.fingerprint,
            index_manifest=manifest,
            hits=tuple(
                RetrievalHit(
                    chunk=self._chunks[key],
                    score=scores[key],
                    lexical_rank=lr.get(key),
                    semantic_rank=sr.get(key),
                )
                for key in ordered[: ranking.top_k]
            ),
        )
