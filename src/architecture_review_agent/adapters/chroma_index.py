"""Optional local Chroma index. Only IDs and vectors cross this boundary."""

import os
from collections.abc import Collection, Sequence
from importlib.metadata import version
from pathlib import Path
from uuid import uuid4

from pydantic import ValidationError

from architecture_review_agent.application.ingest import digest
from architecture_review_agent.domain.documents import DocumentRecord
from architecture_review_agent.domain.standards import IndexManifest, PolicyChunk, RankedChunk
from architecture_review_agent.ports.retrieval import IndexManager, Vector, VectorRetriever


class PublishedIndex(DocumentRecord):
    collection: str
    manifest: IndexManifest


def chroma_engine() -> str:
    return f"chroma-{version('chromadb')}-cosine-v1"


def _backend_vectors(vectors: Sequence[Vector]) -> list[Sequence[float] | Sequence[int]]:
    return [list(vector) for vector in vectors]


def chroma_index(path: Path) -> IndexManager:
    import chromadb
    from chromadb.config import Settings

    client = chromadb.PersistentClient(
        path=str(path), settings=Settings(anonymized_telemetry=False)
    )

    class LocalIndex:
        def rebuild(
            self, manifest: IndexManifest, chunks: Sequence[PolicyChunk], vectors: Sequence[Vector]
        ) -> None:
            key = digest(manifest.model_dump(mode="json"))
            generation = "policy-" + uuid4().hex
            collection = client.create_collection(
                generation,
                configuration={"hnsw": {"space": "cosine"}},
                embedding_function=None,
                metadata={"manifest_key": key},
            )
            marker = path / f"{key}.{generation}.tmp"
            try:
                collection.add(
                    ids=[chunk.chunk_id for chunk in chunks],
                    embeddings=_backend_vectors(vectors),
                )
                marker.write_text(
                    PublishedIndex(collection=generation, manifest=manifest).model_dump_json(),
                    encoding="utf-8",
                )
                os.replace(marker, path / f"{key}.ready")
            except Exception:
                marker.unlink(missing_ok=True)
                client.delete_collection(generation)
                raise

        def open(self, manifest: IndexManifest, chunk_ids: Collection[str]) -> VectorRetriever:
            key = digest(manifest.model_dump(mode="json"))
            try:
                published = PublishedIndex.model_validate_json((path / f"{key}.ready").read_bytes())
                if published.manifest != manifest:
                    raise ValueError("Index manifest does not match.")
                collection = client.get_collection(published.collection, embedding_function=None)
                if collection.metadata != {"manifest_key": key} or set(
                    collection.get(include=[])["ids"]
                ) != set(chunk_ids):
                    raise ValueError("Index inventory does not match the corpus.")
            except Exception as exc:
                raise ValueError("No compatible local vector index. Rebuild it first.") from exc

            class Search:
                def search(
                    self, vector: Vector, eligible: Collection[str], limit: int
                ) -> tuple[RankedChunk, ...]:
                    if not eligible:
                        return ()
                    response = collection.query(
                        query_embeddings=_backend_vectors([vector]),
                        n_results=len(eligible),
                        ids=sorted(eligible),
                        include=["distances"],
                    )
                    try:
                        distances = response["distances"]
                        if distances is None:
                            raise ValueError("Vector index returned no distances.")
                        scores = [
                            RankedChunk(chunk_id=item, score=1 - distance)
                            for item, distance in zip(response["ids"][0], distances[0], strict=True)
                        ]
                    except (IndexError, ValidationError) as exc:
                        raise ValueError("Vector index returned invalid scores.") from exc
                    return tuple(
                        sorted(scores, key=lambda item: (-item.score, item.chunk_id))[:limit]
                    )

            return Search()

    return LocalIndex()
