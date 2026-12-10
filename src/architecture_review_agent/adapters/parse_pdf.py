"""Extract text with page provenance without following PDF actions."""

from collections.abc import Iterator
from io import BytesIO

from pypdf import PdfReader

from architecture_review_agent.domain.documents import (
    ExtractedBlock,
    ExtractionWarning,
    IngestionCode,
    IngestionError,
    SourceLocator,
)


def pdf_blocks(
    data: bytes, page_limit: int, warnings: list[ExtractionWarning]
) -> Iterator[ExtractedBlock]:
    reader = PdfReader(BytesIO(data), strict=True)
    if reader.is_encrypted:
        raise IngestionError(IngestionCode.ENCRYPTED_DOCUMENT, "Encrypted PDFs are rejected.")
    if len(reader.pages) > page_limit:
        raise IngestionError(IngestionCode.PAGE_LIMIT, "The PDF exceeds the page limit.")
    for number, page in enumerate(reader.pages, 1):
        locator = SourceLocator(page=number)
        content = page.extract_text()
        if content.strip():
            yield ExtractedBlock(kind="page", text=content, locator=locator)
        else:
            warnings.append(
                ExtractionWarning(
                    code="pdf_page_no_text",
                    locator=locator,
                    message="This page has no extractable text. Image-only pages require OCR.",
                )
            )
