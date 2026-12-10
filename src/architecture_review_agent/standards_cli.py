"""Local standards search, vector rebuild and reproducible retrieval evaluation."""

import argparse
import json
from pathlib import Path

from pydantic import Field, TypeAdapter

from architecture_review_agent.adapters.bm25 import BM25
from architecture_review_agent.adapters.chroma_index import chroma_engine, chroma_index
from architecture_review_agent.adapters.ollama_embeddings import OllamaEmbeddings
from architecture_review_agent.adapters.standards_repository import JsonlStandardsRepository
from architecture_review_agent.application.retrieve import (
    RetrievalService,
    index_manifest,
    policy_chunks,
    rebuild_index,
)
from architecture_review_agent.domain.documents import DocumentRecord
from architecture_review_agent.domain.standards import (
    ChunkingConfig,
    PolicyDomain,
    PolicyFilter,
    RankingConfig,
    RequirementType,
    RetrievalMode,
)


class GoldQuery(DocumentRecord):
    query: str
    relevant: tuple[str, ...] = Field(min_length=1)
    filters: PolicyFilter = Field(default_factory=PolicyFilter)


def evaluate(
    service: RetrievalService,
    queries: tuple[GoldQuery, ...],
    mode: RetrievalMode,
    ranking: RankingConfig,
) -> dict[str, object]:
    if not queries:
        raise ValueError("The evaluation dataset is empty.")
    recalls = []
    reciprocal_ranks = []
    last = None
    for case in queries:
        last = service.search(case.query, mode, case.filters, ranking)
        relevant = set(case.relevant)
        ids = [hit.chunk.standard.standard_id for hit in last.hits]
        correct = [rank for rank, key in enumerate(ids, start=1) if key in relevant]
        recalls.append(len(relevant.intersection(ids)) / len(relevant))
        reciprocal_ranks.append(1 / correct[0] if correct else 0.0)
    assert last is not None
    return {
        "mode": mode,
        "queries": len(queries),
        "ranking": ranking.model_dump(),
        "recall_at_k": sum(recalls) / len(queries),
        "mrr_at_k": sum(reciprocal_ranks) / len(queries),
        "corpus_fingerprint": last.corpus_fingerprint,
        "index_manifest": last.index_manifest.model_dump(mode="json")
        if last.index_manifest
        else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["search", "rebuild", "evaluate"])
    parser.add_argument("query", nargs="?")
    parser.add_argument("--gold", type=Path)
    parser.add_argument("--mode", choices=list(RetrievalMode), default=RetrievalMode.LEXICAL)
    parser.add_argument("--domain", type=PolicyDomain, action="append", default=[])
    parser.add_argument("--requirement-type", type=RequirementType, action="append", default=[])
    parser.add_argument("--policy-version")
    parser.add_argument("--tag", action="append", default=[])
    parser.add_argument("--top-k", type=int, default=5)
    parser.add_argument("--candidate-k", type=int, default=20)
    parser.add_argument("--rrf-k", type=int, default=60)
    parser.add_argument("--max-chunk-chars", type=int, default=5000)
    parser.add_argument("--index-dir", type=Path, default=Path("data/chroma"))
    parser.add_argument("--embedding-provider", choices=["ollama"])
    parser.add_argument("--embedding-endpoint")
    parser.add_argument("--embedding-model")
    parser.add_argument("--embedding-revision")
    parser.add_argument("--embedding-dimensions", type=int)
    args = parser.parse_args()
    try:
        corpus = JsonlStandardsRepository().load()
        config = ChunkingConfig(max_chars=args.max_chunk_chars)
        chunks = policy_chunks(corpus, config)
        mode = RetrievalMode(args.mode)
        semantic = None
        if args.action == "rebuild" or mode != RetrievalMode.LEXICAL:
            if not all(
                (
                    args.embedding_provider,
                    args.embedding_endpoint,
                    args.embedding_model,
                    args.embedding_revision,
                    args.embedding_dimensions,
                )
            ):
                raise ValueError(
                    "Specify the embedding provider, endpoint, model, revision and dimensions."
                )
            provider = OllamaEmbeddings(
                args.embedding_endpoint,
                args.embedding_model,
                args.embedding_dimensions,
                args.embedding_revision,
            )
            manager = chroma_index(args.index_dir.resolve())
            manifest = index_manifest(corpus, chunks, config, provider, chroma_engine())
            if args.action == "rebuild":
                rebuild_index(manager, manifest, chunks, provider)
                print(manifest.model_dump_json(indent=2))
                return
            semantic = (manifest, provider, manager.open(manifest, [c.chunk_id for c in chunks]))
        service = RetrievalService(corpus, chunks, BM25(chunks), semantic)
        ranking = RankingConfig(top_k=args.top_k, candidate_k=args.candidate_k, rrf_k=args.rrf_k)
        if args.action == "evaluate":
            if args.gold is None:
                raise ValueError("Specify a labeled query file with --gold.")
            gold = args.gold.read_bytes()
            queries = TypeAdapter(tuple[GoldQuery, ...]).validate_json(gold)
            known = {chunk.standard.standard_id for chunk in chunks}
            if any(not set(case.relevant).issubset(known) for case in queries):
                raise ValueError("Evaluation labels reference unknown standards.")
            from hashlib import sha256

            report = evaluate(service, queries, mode, ranking)
            report["gold_sha256"] = sha256(gold).hexdigest()
            print(json.dumps(report, indent=2))
        else:
            filters = PolicyFilter(
                domains=tuple(args.domain),
                requirement_types=tuple(args.requirement_type),
                version=args.policy_version,
                applicability_tags=tuple(args.tag),
            )
            print(
                service.search(args.query or "", mode, filters, ranking).model_dump_json(indent=2)
            )
    except (ValueError, OSError, ImportError) as exc:
        parser.error(str(exc))
