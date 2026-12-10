"""CommonMark extraction without rendering HTML or resolving links."""

import unicodedata
from collections.abc import Iterator

from markdown_it import MarkdownIt

from architecture_review_agent.domain.documents import (
    ExtractedBlock,
    ExtractionWarning,
    IngestionCode,
    IngestionError,
    SourceLocator,
)


def markdown_blocks(data: bytes, warnings: list[ExtractionWarning]) -> Iterator[ExtractedBlock]:
    text = data.decode("utf-8-sig")
    if any(unicodedata.category(c) == "Cc" and c not in "\t\r\n" for c in text):
        raise IngestionError(IngestionCode.TYPE_MISMATCH, "Markdown must be UTF-8 text.")
    max_nesting = 20
    tokens = (
        MarkdownIt("commonmark", {"html": False, "maxNesting": max_nesting})
        .enable("table")
        .parse(text)
    )
    if any(token.level >= max_nesting - 1 for token in tokens):
        warnings.append(
            ExtractionWarning(
                code="markdown_nesting_limit",
                message="Deeply nested Markdown may contain text omitted by the parser.",
            )
        )
    headings: dict[int, str] = {}
    cells: list[str] = []
    row_span: list[int] | None = None
    table = row = 0
    for index, token in enumerate(tokens):
        if token.type == "table_open":
            table += 1
            row = 0
        elif token.type == "tr_open":
            row += 1
            row_span = token.map
            cells = []
        elif token.type == "tr_close" and row_span is not None:
            yield ExtractedBlock(
                kind="table_row",
                text=" | ".join(cells),
                cells=tuple(cells),
                locator=SourceLocator(
                    line_start=row_span[0] + 1,
                    line_end=row_span[1],
                    table=table,
                    row=row,
                    heading_path=tuple(headings.values()),
                ),
            )
            row_span = None
        elif token.type == "inline":
            if row_span is not None:
                cells.append(token.content)
                continue
            parent = tokens[index - 1]
            span = parent.map or token.map
            level = int(parent.tag[1]) if parent.type == "heading_open" else None
            if level is not None:
                headings = {k: v for k, v in headings.items() if k < level}
                headings[level] = token.content.strip()
            if span:
                yield ExtractedBlock(
                    kind="heading" if level else "paragraph",
                    text=token.content,
                    locator=SourceLocator(
                        line_start=span[0] + 1,
                        line_end=span[1],
                        heading_path=tuple(headings.values()),
                        heading_level=level,
                    ),
                )
        elif token.type in {"fence", "code_block"} and token.map:
            yield ExtractedBlock(
                kind="code",
                text=token.content,
                locator=SourceLocator(
                    line_start=token.map[0] + 1,
                    line_end=token.map[1],
                    heading_path=tuple(headings.values()),
                ),
            )
