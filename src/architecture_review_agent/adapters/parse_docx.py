"""Read a bounded subset of the Office Open XML package."""

import re
import stat
from collections.abc import Iterator
from io import BytesIO
from pathlib import PurePosixPath
from xml.etree.ElementTree import Element
from zipfile import ZipFile

from defusedxml.ElementTree import fromstring

from architecture_review_agent.domain.documents import (
    ExtractedBlock,
    ExtractionWarning,
    IngestionCode,
    IngestionError,
    IngestionLimits,
    SourceLocator,
)

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
CONTENT_TYPES = "{http://schemas.openxmlformats.org/package/2006/content-types}"
MAIN_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"


def xml_part(archive: ZipFile, name: str) -> Element:
    return fromstring(
        archive.read(name), forbid_dtd=True, forbid_entities=True, forbid_external=True
    )


def validate_archive(archive: ZipFile, limits: IngestionLimits) -> None:
    entries = archive.infolist()
    if (
        len(entries) > limits.max_archive_entries
        or sum(entry.file_size for entry in entries) > limits.max_archive_bytes
    ):
        raise IngestionError(IngestionCode.ARCHIVE_LIMIT, "The DOCX exceeds archive limits.")
    names: set[str] = set()
    for entry in entries:
        name = entry.orig_filename
        key = name.rstrip("/").casefold()
        if (
            not key
            or any(part in {"", ".", ".."} for part in name.rstrip("/").split("/"))
            or PurePosixPath(name).is_absolute()
            or not name.isprintable()
            or "\\" in name
            or ":" in name
            or key in names
            or stat.S_ISLNK(entry.external_attr >> 16)
        ):
            raise IngestionError(IngestionCode.MALFORMED_DOCUMENT, "Unsafe DOCX archive entry.")
        names.add(key)
        if entry.flag_bits & 1:
            raise IngestionError(IngestionCode.ENCRYPTED_DOCUMENT, "Encrypted DOCX is rejected.")
        if "vbaproject" in key or "vbadata" in key:
            raise IngestionError(IngestionCode.ACTIVE_CONTENT, "DOCX macros are rejected.")
    if not {"[content_types].xml", "word/document.xml"} <= names:
        raise IngestionError(IngestionCode.TYPE_MISMATCH, "The ZIP is not a supported DOCX.")
    types = xml_part(archive, "[Content_Types].xml")
    if any("macroenabled" in node.get("ContentType", "").lower() for node in types):
        raise IngestionError(
            IngestionCode.ACTIVE_CONTENT, "Macro-enabled Office files are rejected."
        )
    if types.tag != CONTENT_TYPES + "Types" or not any(
        node.tag == CONTENT_TYPES + "Override"
        and node.get("PartName") == "/word/document.xml"
        and node.get("ContentType") == MAIN_TYPE
        for node in types
    ):
        raise IngestionError(IngestionCode.TYPE_MISMATCH, "Invalid DOCX content type.")


def paragraph_text(node: Element) -> str:
    parts: list[str] = []
    for child in node.iter():
        if child.tag == W + "t":
            parts.append(child.text or "")
        elif child.tag == W + "tab":
            parts.append("\t")
        elif child.tag in {W + "br", W + "cr"}:
            parts.append("\n")
    return "".join(parts)


def heading_level(node: Element) -> int | None:
    outline = node.find(f"{W}pPr/{W}outlineLvl")
    if outline is not None:
        value = outline.get(W + "val", "")
        if value in "012345678" and len(value) == 1:
            return int(value) + 1
    style = node.find(f"{W}pPr/{W}pStyle")
    if style is not None:
        match = re.fullmatch(r"heading\s*([1-9])", style.get(W + "val", ""), re.I)
        if match:
            return int(match[1])
    return None


def docx_blocks(
    data: bytes, limits: IngestionLimits, warnings: list[ExtractionWarning]
) -> Iterator[ExtractedBlock]:
    with ZipFile(BytesIO(data)) as archive:
        validate_archive(archive, limits)
        root = xml_part(archive, "word/document.xml")
        settings = (
            xml_part(archive, "word/settings.xml")
            if "word/settings.xml" in archive.namelist()
            else None
        )
    if settings is not None and settings.find(W + "documentProtection") is not None:
        raise IngestionError(IngestionCode.ENCRYPTED_DOCUMENT, "Protected DOCX files are rejected.")
    body = root.find(W + "body")
    if root.tag != W + "document" or body is None:
        raise IngestionError(
            IngestionCode.MALFORMED_DOCUMENT, "The DOCX has no valid document body."
        )
    if any(node.tag in {W + "altChunk", W + "drawing", W + "object"} for node in body.iter()):
        warnings.append(
            ExtractionWarning(
                code="docx_embedded_content_omitted",
                message="Embedded content was omitted.",
            )
        )
    headings: dict[int, str] = {}
    paragraph = table = 0
    for node in body:
        if node.tag == W + "p":
            paragraph += 1
            value = paragraph_text(node)
            level = heading_level(node)
            if level is not None and value.strip():
                headings = {k: v for k, v in headings.items() if k < level}
                headings[level] = value.strip()
            yield ExtractedBlock(
                kind="heading" if level else "paragraph",
                text=value,
                locator=SourceLocator(
                    paragraph=paragraph, heading_path=tuple(headings.values()), heading_level=level
                ),
            )
        elif node.tag == W + "tbl":
            table += 1
            for row, tr in enumerate(node.findall(W + "tr"), 1):
                cells = tuple(
                    "\n".join(paragraph_text(p) for p in cell.findall(W + "p"))
                    for cell in tr.findall(W + "tc")
                )
                yield ExtractedBlock(
                    kind="table_row",
                    text=" | ".join(cells),
                    cells=cells,
                    locator=SourceLocator(
                        table=table, row=row, heading_path=tuple(headings.values())
                    ),
                )
