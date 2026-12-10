"""Immutable, provider-independent ingestion contracts."""

from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

Sha256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
Position = Annotated[int, Field(ge=1)]


class DocumentFormat(StrEnum):
    PDF = "pdf"
    DOCX = "docx"
    MARKDOWN = "markdown"
    POLICY_JSONL = "policy-jsonl"


class IngestionCode(StrEnum):
    INVALID_MULTIPART = "invalid_multipart"
    UNSAFE_FILENAME = "unsafe_filename"
    UNSUPPORTED_FORMAT = "unsupported_format"
    TYPE_MISMATCH = "type_mismatch"
    UPLOAD_TOO_LARGE = "upload_too_large"
    MALFORMED_DOCUMENT = "malformed_document"
    ENCRYPTED_DOCUMENT = "encrypted_document"
    ACTIVE_CONTENT = "active_content"
    PAGE_LIMIT = "page_limit"
    ARCHIVE_LIMIT = "archive_limit"
    TEXT_LIMIT = "text_limit"
    PARSER_TIMEOUT = "parser_timeout"
    PARSER_FAILURE = "parser_failure"


class DocumentRecord(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class IngestionIssue(DocumentRecord):
    code: IngestionCode
    message: str


class IngestionError(Exception):
    def __init__(self, code: IngestionCode, message: str) -> None:
        super().__init__(message)
        self.issue = IngestionIssue(code=code, message=message)


class IngestionLimits(DocumentRecord):
    max_upload_bytes: int = Field(default=5 * 1024 * 1024, ge=1, le=25 * 1024 * 1024)
    enabled_formats: tuple[DocumentFormat, ...] = (
        DocumentFormat.PDF,
        DocumentFormat.DOCX,
        DocumentFormat.MARKDOWN,
    )
    max_pdf_pages: int = Field(default=100, ge=1, le=500)
    max_archive_entries: int = Field(default=256, ge=1, le=2048)
    max_archive_bytes: int = Field(default=20 * 1024 * 1024, ge=1, le=64 * 1024 * 1024)
    max_text_chars: int = Field(default=200_000, ge=1, le=1_000_000)
    parser_timeout_seconds: float = Field(default=10, gt=0, le=60)


class DocumentIdentity(DocumentRecord):
    sha256: Sha256
    format: DocumentFormat
    media_type: str
    size_bytes: int = Field(ge=0)


class ParserMetadata(DocumentRecord):
    name: str
    version: str
    normalization_version: str = "1"


class SourceLocator(DocumentRecord):
    """Inclusive, one-based positions in the original source."""

    page: Position | None = None
    line_start: Position | None = None
    line_end: Position | None = None
    paragraph: Position | None = None
    table: Position | None = None
    row: Position | None = None
    heading_path: tuple[str, ...] = ()
    heading_level: int | None = Field(default=None, ge=1, le=9)


class ExtractionWarning(DocumentRecord):
    code: str
    message: str
    locator: SourceLocator | None = None


class ExtractedBlock(DocumentRecord):
    kind: str
    locator: SourceLocator
    text: str
    cells: tuple[str, ...] = ()


class ContentBlock(ExtractedBlock):
    block_id: Sha256
    text_sha256: Sha256


class Extraction(DocumentRecord):
    parser: ParserMetadata
    blocks: tuple[ExtractedBlock, ...]
    warnings: tuple[ExtractionWarning, ...] = ()


class DocumentSnapshot(DocumentRecord):
    snapshot_id: Sha256
    identity: DocumentIdentity
    parser: ParserMetadata
    blocks: tuple[ContentBlock, ...]
    warnings: tuple[ExtractionWarning, ...]
