"""Provider-independent corpus, embedding, ranking and index contracts."""

from collections.abc import Collection, Sequence
from typing import Protocol

from architecture_review_agent.domain.standards import (
    Corpus,
    EmbeddingIdentity,
    IndexManifest,
    PolicyChunk,
    RankedChunk,
)

Vector = tuple[float, ...]


class StandardsRepository(Protocol):
    def load(self) -> Corpus: ...


class EmbeddingProvider(Protocol):
    @property
    def identity(self) -> EmbeddingIdentity: ...

    def embed(self, texts: Sequence[str]) -> tuple[Vector, ...]: ...


class LexicalRetriever(Protocol):
    def search(
        self, query: str, eligible: Collection[str], limit: int
    ) -> tuple[RankedChunk, ...]: ...


class VectorRetriever(Protocol):
    def search(
        self, vector: Vector, eligible: Collection[str], limit: int
    ) -> tuple[RankedChunk, ...]: ...


class IndexManager(Protocol):
    def rebuild(
        self, manifest: IndexManifest, chunks: Sequence[PolicyChunk], vectors: Sequence[Vector]
    ) -> None: ...

    def open(self, manifest: IndexManifest, chunk_ids: Collection[str]) -> VectorRetriever: ...
