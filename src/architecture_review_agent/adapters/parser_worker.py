"""One-shot parser subprocess. Standard output carries only a typed result."""

import logging
import math
import resource
import sys
import unicodedata
from importlib.metadata import version
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from defusedxml import DefusedXmlException
from pypdf.errors import PyPdfError

from architecture_review_agent.adapters.parse_docx import docx_blocks
from architecture_review_agent.adapters.parse_markdown import markdown_blocks
from architecture_review_agent.adapters.parse_pdf import pdf_blocks
from architecture_review_agent.domain.documents import (
    DocumentFormat,
    ExtractedBlock,
    Extraction,
    ExtractionWarning,
    IngestionCode,
    IngestionError,
    IngestionLimits,
    ParserMetadata,
)


def normalize(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return unicodedata.normalize(
        "NFC", "".join(c for c in text if c in "\n\t" or unicodedata.category(c) != "Cc")
    ).strip()


def extract(document_format: DocumentFormat, data: bytes, limits: IngestionLimits) -> Extraction:
    warnings: list[ExtractionWarning] = []
    if document_format is DocumentFormat.PDF:
        name = "pypdf"
        source = pdf_blocks(data, limits.max_pdf_pages, warnings)
    elif document_format is DocumentFormat.DOCX:
        name = "defusedxml"
        source = docx_blocks(data, limits, warnings)
    else:
        name = "markdown-it-py"
        source = markdown_blocks(data, warnings)
    blocks = []
    total = 0
    for block in source:
        cells = tuple(normalize(cell) for cell in block.cells)
        value = " | ".join(cells) if cells else normalize(block.text)
        if not (any(cells) if cells else value):
            continue
        locator = block.locator.model_copy(
            update={"heading_path": tuple(normalize(part) for part in block.locator.heading_path)}
        )
        total += len(value) + sum(map(len, locator.heading_path))
        if total > limits.max_text_chars:
            raise IngestionError(IngestionCode.TEXT_LIMIT, "The extracted text exceeds the limit.")
        blocks.append(ExtractedBlock(kind=block.kind, locator=locator, text=value, cells=cells))
    return Extraction(
        parser=ParserMetadata(name=name, version=version(name)),
        blocks=tuple(blocks),
        warnings=tuple(warnings),
    )


def main() -> None:
    logging.disable()
    document_format = DocumentFormat(sys.argv[1])
    limits = IngestionLimits.model_validate_json(sys.argv[2])
    cpu = math.ceil(limits.parser_timeout_seconds) + 1
    resource.setrlimit(resource.RLIMIT_CPU, (cpu, cpu))
    if sys.platform == "linux":
        memory = 512 * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
    try:
        result = extract(
            document_format, sys.stdin.buffer.read(limits.max_upload_bytes + 1), limits
        )
    except IngestionError as exc:
        print(exc.issue.model_dump_json())
    except UnicodeDecodeError:
        error = IngestionError(IngestionCode.TYPE_MISMATCH, "Markdown must be UTF-8 text.")
        print(error.issue.model_dump_json())
    except (
        BadZipFile,
        DefusedXmlException,
        ParseError,
        PyPdfError,
        KeyError,
        ValueError,
        NotImplementedError,
        EOFError,
        OverflowError,
        RecursionError,
        IndexError,
    ):
        error = IngestionError(
            IngestionCode.MALFORMED_DOCUMENT, "The document could not be parsed."
        )
        print(error.issue.model_dump_json())
    else:
        print(result.model_dump_json())


if __name__ == "__main__":
    main()
