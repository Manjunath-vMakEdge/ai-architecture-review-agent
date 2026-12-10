"""Validate the authored JSON Lines corpus and retain exact source coordinates."""

from hashlib import sha256
from importlib.resources import files
from unicodedata import normalize

from architecture_review_agent.application.ingest import make_snapshot
from architecture_review_agent.domain.documents import (
    DocumentFormat,
    DocumentIdentity,
    ExtractedBlock,
    Extraction,
    ParserMetadata,
    SourceLocator,
)
from architecture_review_agent.domain.standards import Corpus, EvidenceSource, PolicyEntry, Standard

CORPUS_FILE = "alder-point-v1.jsonl"


class JsonlStandardsRepository:
    def __init__(self, data: bytes | None = None, source_name: str = CORPUS_FILE) -> None:
        self._data = data
        self._source_name = source_name

    def load(self) -> Corpus:
        data = self._data
        if data is None:
            data = files("architecture_review_agent").joinpath("corpus", CORPUS_FILE).read_bytes()
        if len(data) > 2_000_000:
            raise ValueError("Policy corpus exceeds the byte limit.")
        checksum = sha256(data).hexdigest()
        parser = ParserMetadata(name="standards-jsonl", version="1")
        rows: list[Standard] = []
        blocks: list[ExtractedBlock] = []
        seen: set[tuple[str, str]] = set()
        for number, line in enumerate(data.decode("utf-8").split("\n"), 1):
            line = normalize("NFC", line.strip())
            if not line:
                continue
            row = Standard.model_validate_json(line)
            key = (row.standard_id, row.version)
            if key in seen:
                raise ValueError(f"Duplicate standard ID and version at line {number}.")
            seen.add(key)
            rows.append(row)
            blocks.append(
                ExtractedBlock(
                    kind="policy",
                    text=line,
                    locator=SourceLocator(line_start=number, line_end=number),
                )
            )
        snapshot = make_snapshot(
            DocumentIdentity(
                sha256=checksum,
                size_bytes=len(data),
                format=DocumentFormat.POLICY_JSONL,
                media_type="application/x-ndjson",
            ),
            Extraction(parser=parser, blocks=tuple(blocks)),
        )
        return Corpus(
            fingerprint=checksum,
            parser=parser,
            entries=tuple(
                PolicyEntry(
                    standard=row,
                    source=EvidenceSource(
                        source_name=self._source_name,
                        snapshot_id=snapshot.snapshot_id,
                        block_id=block.block_id,
                        locator=block.locator,
                        text_sha256=block.text_sha256,
                    ),
                )
                for row, block in zip(rows, snapshot.blocks, strict=True)
            ),
        )
