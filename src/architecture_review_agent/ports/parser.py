"""Ingestion infrastructure contract."""

from typing import Protocol

from architecture_review_agent.domain.documents import (
    DocumentFormat,
    Extraction,
    IngestionLimits,
)


class DocumentParser(Protocol):
    def parse(
        self, document_format: DocumentFormat, data: bytes, limits: IngestionLimits
    ) -> Extraction: ...
