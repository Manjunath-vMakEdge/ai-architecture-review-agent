"""Retrieval contracts, source integrity and optional offline Chroma integration."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from unicodedata import normalize

import httpx
import pytest

from architecture_review_agent.adapters.bm25 import BM25
from architecture_review_agent.adapters.chroma_index import chroma_engine, chroma_index
from architecture_review_agent.adapters.ollama_embeddings import OllamaEmbeddings
from architecture_review_agent.adapters.standards_repository import JsonlStandardsRepository
from architecture_review_agent.application.ingest import make_snapshot
from architecture_review_agent.application.retrieve import (
    RetrievalService,
    checked_embeddings,
    index_manifest,
    policy_chunks,
    rebuild_index,
)
from architecture_review_agent.domain.documents import (
    DocumentFormat,
    DocumentIdentity,
    ExtractedBlock,
    Extraction,
    ParserMetadata,
    SourceLocator,
)
from architecture_review_agent.domain.standards import (
    ChunkingConfig,
    EmbeddingIdentity,
    PolicyDomain,
    PolicyFilter,
    RankedChunk,
    RankingConfig,
    RequirementType,
    RetrievalMode,
    Standard,
)
from architecture_review_agent.standards_cli import main


class FixtureEmbeddings:
    identity = EmbeddingIdentity(provider="fixture", model="orthogonal-test-v1", dimensions=2)

    def embed(self, texts):
        return tuple((1.0, 0.0) if "queue" in text.lower() else (0.0, 1.0) for text in texts)


def test_corpus_and_exact_provenance():
    repo = JsonlStandardsRepository()
    corpus = repo.load()
    assert len(corpus.entries) == 33
    assert {entry.standard.domain for entry in corpus.entries} == set(PolicyDomain)
    config = ChunkingConfig()
    chunks = policy_chunks(corpus, config)
    assert chunks == policy_chunks(repo.load(), config)
    original = Path("src/architecture_review_agent/corpus/alder-point-v1.jsonl").read_bytes()
    assert sha256(original).hexdigest() == corpus.fingerprint
    for chunk in chunks:
        line = original.decode().splitlines()[chunk.source.locator.line_start - 1]
        assert Standard.model_validate_json(line) == chunk.standard
        assert chunk.source.text_sha256 == sha256(normalize("NFC", line).encode()).hexdigest()
        assert chunk.content_sha256 == sha256(chunk.text.encode()).hexdigest()
        assert chunk.standard.exceptions in chunk.text
        assert chunk.standard.applicability in chunk.text
    with pytest.raises(ValueError, match="chunk limit"):
        policy_chunks(corpus, ChunkingConfig(max_chars=100))
    line = original.splitlines()[0]
    with pytest.raises(ValueError, match="Duplicate standard"):
        JsonlStandardsRepository(line + b"\n\n" + line).load()
    with pytest.raises(ValueError):
        JsonlStandardsRepository(b'{"unknown":"field"}').load()
    with pytest.raises(ValueError, match="byte limit"):
        JsonlStandardsRepository(b"x" * 2_000_001).load()


def test_lexical_filters_and_immutable_query_provenance():
    corpus = JsonlStandardsRepository().load()
    chunks = policy_chunks(corpus, ChunkingConfig())
    service = RetrievalService(corpus, chunks, BM25(chunks))
    text = "queue lag monitoring"
    snapshot = make_snapshot(
        DocumentIdentity(
            sha256=sha256(text.encode()).hexdigest(),
            format=DocumentFormat.MARKDOWN,
            media_type="text/markdown",
            size_bytes=len(text),
        ),
        Extraction(
            parser=ParserMetadata(name="fixture", version="1"),
            blocks=(
                ExtractedBlock(
                    kind="paragraph", locator=SourceLocator(line_start=3, line_end=3), text=text
                ),
            ),
        ),
    )
    filters = PolicyFilter(
        domains=(PolicyDomain.OPERATIONS,),
        requirement_types=(RequirementType.MANDATORY,),
        version="1.0.0",
        applicability_tags=("production", "messaging"),
    )
    mode = RetrievalMode.LEXICAL
    ranking = RankingConfig()
    result = service.search_block(snapshot, snapshot.blocks[0].block_id, mode, filters, ranking)
    assert result.hits[0].chunk.standard.standard_id == "SYN-OPS-002"
    assert result.query_source.snapshot_id == snapshot.snapshot_id
    assert result.query_source.locator.line_start == 3
    assert service.search(text, mode, PolicyFilter(version="2.0.0"), ranking).hits == ()
    assert service.search("xyznonexistent", mode, filters, ranking).hits == ()
    with pytest.raises(ValueError, match="does not belong"):
        service.search_block(snapshot, "wrong", mode, filters, ranking)
    with pytest.raises(ValueError, match="explicitly configured"):
        service.search(text, RetrievalMode.HYBRID, filters, ranking)
    with pytest.raises(ValueError, match="Search query"):
        service.search(" ", mode, filters, ranking)


def test_chroma_rebuild_filters_manifest_and_fusion(tmp_path):
    pytest.importorskip("chromadb")
    corpus = JsonlStandardsRepository().load()
    config = ChunkingConfig()
    chunks = policy_chunks(corpus, config)
    provider = FixtureEmbeddings()
    manager = chroma_index(tmp_path)
    manifest = index_manifest(corpus, chunks, config, provider, chroma_engine())
    ids = [chunk.chunk_id for chunk in chunks]
    with pytest.raises(ValueError, match="Rebuild"):
        manager.open(manifest, ids)
    rebuild_index(manager, manifest, chunks, provider)
    with pytest.raises(ValueError, match="Rebuild"):
        manager.open(manifest, ids[:-1])
    with pytest.raises(ValueError, match="Rebuild"):
        manager.open(manifest.model_copy(update={"schema_version": 2}), ids)
    first = manager.open(manifest, ids)
    rebuild_index(manager, manifest, chunks, provider)
    service = RetrievalService(
        corpus, chunks, BM25(chunks), (manifest, provider, manager.open(manifest, ids))
    )
    assert first.search((1.0, 0.0), set(ids), 1)
    filters = PolicyFilter(domains=(PolicyDomain.OPERATIONS,))
    ranking = RankingConfig(top_k=2)
    for mode in (RetrievalMode.SEMANTIC, RetrievalMode.HYBRID):
        result = service.search("queue lag oldest message", mode, filters, ranking)
        assert result.hits[0].chunk.standard.standard_id == "SYN-OPS-002"
        assert result.index_manifest == manifest
        assert result == service.search("queue lag oldest message", mode, filters, ranking)
        assert all(hit.chunk.standard.domain == PolicyDomain.OPERATIONS for hit in result.hits)
        assert not service.search("queue", mode, PolicyFilter(version="9.0.0"), ranking).hits
    assert result.hits[0].score == pytest.approx(2 / 61)


def test_ollama_adapter_uses_explicit_model_and_loopback_only():
    def respond(request: httpx.Request) -> httpx.Response:
        assert request.url.host == "127.0.0.1"
        assert request.url.path == "/api/embed"
        assert json.loads(request.content) == {
            "model": "fixture",
            "input": ["x"],
            "truncate": False,
        }
        return httpx.Response(200, json={"embeddings": [[1, 0]]})

    provider = OllamaEmbeddings(
        "http://127.0.0.1:12345", "fixture", 2, "digest", httpx.MockTransport(respond)
    )
    assert provider.identity.model == "fixture@digest"
    assert checked_embeddings(provider, ["x"]) == ((1.0, 0.0),)
    with pytest.raises(ValueError, match="loopback"):
        OllamaEmbeddings("https://example.invalid", "fixture", 2, "digest")
    with pytest.raises(ValueError, match="revision"):
        OllamaEmbeddings("http://127.0.0.1", "fixture", 2, " ")
    provider = OllamaEmbeddings(
        "http://127.0.0.1", "fixture", 3, "digest", httpx.MockTransport(respond)
    )
    with pytest.raises(ValueError, match="invalid vectors"):
        checked_embeddings(provider, ["x"])
    failing = OllamaEmbeddings(
        "http://127.0.0.1",
        "fixture",
        2,
        "digest",
        httpx.MockTransport(lambda _: httpx.Response(500)),
    )
    with pytest.raises(ValueError, match="provider failed"):
        checked_embeddings(failing, ["x"])


def test_out_of_scope_adapter_result_is_rejected():
    class BadRetriever:
        def search(self, query, eligible, limit):
            return (RankedChunk(chunk_id="a" * 64, score=1),)

    corpus = JsonlStandardsRepository().load()
    chunks = policy_chunks(corpus, ChunkingConfig())
    service = RetrievalService(corpus, chunks, BadRetriever())
    with pytest.raises(ValueError, match="out-of-scope"):
        service.search("queue", RetrievalMode.LEXICAL, PolicyFilter(), RankingConfig())


def test_cli_search_and_report(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["aara-standards", "search", "queue lag", "--top-k", "1"])
    main()
    assert json.loads(capsys.readouterr().out)["hits"][0]["chunk"]["standard"]["standard_id"] == (
        "SYN-OPS-002"
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "aara-standards",
            "evaluate",
            "--gold",
            "tests/fixtures/retrieval-gold-v1.json",
        ],
    )
    main()
    report = json.loads(capsys.readouterr().out)
    assert report["queries"] == 12
    assert 0 < report["recall_at_k"] <= 1
    monkeypatch.setattr(sys, "argv", ["aara-standards", "search", "queue", "--mode", "semantic"])
    with pytest.raises(SystemExit, match="2"):
        main()
