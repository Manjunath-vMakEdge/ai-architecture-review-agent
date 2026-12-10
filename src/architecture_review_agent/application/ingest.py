"""Detect supported envelopes and assemble content-addressed snapshots."""

import json
from hashlib import sha256
from pathlib import PurePath

from architecture_review_agent.domain.documents import (
    ContentBlock,
    DocumentFormat,
    DocumentIdentity,
    DocumentSnapshot,
    Extraction,
    ExtractionWarning,
    IngestionCode,
    IngestionError,
    IngestionLimits,
)
from architecture_review_agent.ports.parser import DocumentParser

FORMATS = {
    ".pdf": DocumentFormat.PDF,
    ".docx": DocumentFormat.DOCX,
    ".md": DocumentFormat.MARKDOWN,
    ".markdown": DocumentFormat.MARKDOWN,
}
MEDIA = {
    DocumentFormat.PDF: "application/pdf",
    DocumentFormat.DOCX: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    DocumentFormat.MARKDOWN: "text/markdown",
}
OLE_MAGIC = bytes.fromhex("d0cf11e0a1b11ae1")


def check_size(size: int, limits: IngestionLimits) -> None:
    if size > limits.max_upload_bytes:
        raise IngestionError(IngestionCode.UPLOAD_TOO_LARGE, "The upload exceeds the size limit.")


def detect_format(filename: str, data: bytes, limits: IngestionLimits) -> DocumentFormat:
    if (
        not filename
        or len(filename) > 255
        or filename in {".", ".."}
        or any(c in filename for c in "/\\:")
        or any(not c.isprintable() for c in filename)
    ):
        raise IngestionError(IngestionCode.UNSAFE_FILENAME, "Use a plain filename without a path.")
    declared = FORMATS.get(PurePath(filename).suffix.lower())
    if declared is None or declared not in limits.enabled_formats:
        raise IngestionError(IngestionCode.UNSUPPORTED_FORMAT, "Choose an enabled document format.")
    if not data and declared is not DocumentFormat.MARKDOWN:
        raise IngestionError(IngestionCode.MALFORMED_DOCUMENT, "The document is empty.")
    if data.startswith(OLE_MAGIC) and declared is DocumentFormat.DOCX:
        raise IngestionError(
            IngestionCode.ENCRYPTED_DOCUMENT, "Encrypted and legacy Office containers are rejected."
        )
    if data.startswith(b"%PDF-"):
        detected = DocumentFormat.PDF
    elif data.startswith((b"PK\x03\x04", b"PK\x05\x06")):
        detected = DocumentFormat.DOCX  # The adapter verifies the OOXML package.
    else:
        detected = DocumentFormat.MARKDOWN
    if detected is not declared:
        raise IngestionError(
            IngestionCode.TYPE_MISMATCH, "The content does not match the extension."
        )
    return detected


def digest(value: object) -> str:
    return sha256(json.dumps(value, ensure_ascii=True, sort_keys=True).encode()).hexdigest()


def make_snapshot(identity: DocumentIdentity, extraction: Extraction) -> DocumentSnapshot:
    warnings = extraction.warnings
    if not extraction.blocks:
        warnings += (ExtractionWarning(code="no_text", message="No extractable text found."),)
    snapshot_id = digest([identity.model_dump(mode="json"), extraction.model_dump(mode="json")])
    blocks = tuple(
        ContentBlock(
            **block.model_dump(),
            block_id=digest([snapshot_id, index]),
            text_sha256=sha256(block.text.encode()).hexdigest(),
        )
        for index, block in enumerate(extraction.blocks, 1)
    )
    return DocumentSnapshot(
        snapshot_id=snapshot_id,
        identity=identity,
        parser=extraction.parser,
        blocks=blocks,
        warnings=warnings,
    )


class IngestionService:
    def __init__(self, parser: DocumentParser, limits: IngestionLimits) -> None:
        self.parser = parser
        self.limits = limits

    def ingest(self, filename: str, data: bytes) -> DocumentSnapshot:
        check_size(len(data), self.limits)
        document_format = detect_format(filename, data, self.limits)
        identity = DocumentIdentity(
            sha256=sha256(data).hexdigest(),
            format=document_format,
            media_type=MEDIA[document_format],
            size_bytes=len(data),
        )
        return make_snapshot(identity, self.parser.parse(document_format, data, self.limits))
