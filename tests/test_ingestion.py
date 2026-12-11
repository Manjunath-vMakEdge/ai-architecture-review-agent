"""Synthetic fixtures exercise the service, isolated parsers, and transport."""

import os
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from pypdf import PdfWriter
from pypdf.generic import (
    DecodedStreamObject,
    DictionaryObject,
    NameObject,
    NumberObject,
)
from streamlit.testing.v1 import AppTest

from architecture_review_agent.api import create_app
from architecture_review_agent.application.ingest import IngestionService
from architecture_review_agent.composition import build_ingestion_service
from architecture_review_agent.config import Settings
from architecture_review_agent.domain.documents import Extraction, IngestionError, IngestionLimits

FIXTURES = Path(__file__).parent / "fixtures"
UI = Path(__file__).parents[1] / "src/architecture_review_agent/ui.py"


@pytest.fixture(autouse=True)
def measure_parser_subprocesses(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pass only Coverage's test configuration across the clean worker environment."""
    if config := os.environ.get("COVERAGE_PROCESS_CONFIG"):
        run = subprocess.run

        def instrument(command: list[str], **kwargs: object) -> subprocess.CompletedProcess:
            if "architecture_review_agent.adapters.parser_worker" in command:
                kwargs["env"] = {"COVERAGE_PROCESS_CONFIG": config}
            return run(command, **kwargs)

        monkeypatch.setattr(subprocess, "run", instrument)


def service(**changes: object) -> IngestionService:
    return build_ingestion_service(Settings(ingestion=IngestionLimits.model_validate(changes)))


def sample(ext: str) -> bytes:
    return (FIXTURES / f"architecture.{ext}").read_bytes()


def test_covered_worker_parses_with_line_monitoring() -> None:
    """Exercise an isolated worker with the real coverage config and deadline."""
    config_file = FIXTURES.parents[1] / "pyproject.toml"
    result = subprocess.run(
        [
            sys.executable,
            "-I",
            "-c",
            (
                "import sys; from coverage import Coverage; "
                "coverage = Coverage(config_file=sys.argv.pop(1), "
                "source=['architecture_review_agent']); coverage.start(); "
                "assert sys.gettrace() is None, 'Expected line monitoring, not tracing'; "
                "from architecture_review_agent.adapters import parser_worker; "
                "parser_worker.main(); "
                "assert coverage.get_data().lines(parser_worker.__file__), "
                "'Expected parser worker lines to be measured'"
            ),
            str(config_file),
            "markdown",
            IngestionLimits().model_dump_json(),
        ],
        input=sample("md"),
        capture_output=True,
        check=True,
        env={},
        timeout=IngestionLimits().parser_timeout_seconds,
    )
    assert Extraction.model_validate_json(result.stdout).blocks


def changed_docx(extra: dict[str, bytes]) -> bytes:
    buffer = BytesIO()
    with ZipFile(BytesIO(sample("docx"))) as source, ZipFile(buffer, "w") as destination:
        for name in source.namelist():
            destination.writestr(name, extra.pop(name) if name in extra else source.read(name))
        for name, content in extra.items():
            destination.writestr(name, content)
    return buffer.getvalue()


def test_stable_identity_and_markdown_locations() -> None:
    ingest = service()
    data = sample("md")
    snapshot = ingest.ingest("one.md", data)
    assert snapshot == ingest.ingest("renamed.markdown", data)
    assert snapshot.snapshot_id != ingest.ingest("one.md", data + b"\n").snapshot_id
    assert len({block.block_id for block in snapshot.blocks}) == len(snapshot.blocks)
    with pytest.raises(ValidationError):
        snapshot.blocks[0].locator.page = 99
    header, paragraph, operations, table_header, row, link = snapshot.blocks
    assert header.locator.line_start == 1
    assert paragraph.locator.line_start == paragraph.locator.line_end == 3
    assert operations.locator.heading_path == ("Cedar Relay", "Operations")
    assert (table_header.locator.table, table_header.locator.row) == (1, 1)
    assert row.cells == ("Queue lag", "30 seconds")
    assert (row.locator.line_start, row.locator.line_end) == (9, 9)
    assert "example.invalid/runbook" in link.text


def test_pdf_pages_and_docx_structure() -> None:
    ingest = service()
    pdf = ingest.ingest("sample.pdf", sample("pdf"))
    assert [b.locator.page for b in pdf.blocks] == [1, 2]
    assert "30 seconds" in pdf.blocks[1].text
    docx = ingest.ingest("sample.docx", sample("docx"))
    assert [b.locator.paragraph for b in docx.blocks[:3]] == [1, 2, 3]
    assert docx.blocks[2].locator.heading_level == 2
    assert docx.blocks[2].locator.heading_path == ("Cedar Relay", "Operations")
    assert docx.blocks[-1].locator.row == 2
    assert docx.blocks[-1].cells == ("Queue lag", "30 seconds")


def test_instructions_html_and_code_remain_text() -> None:
    snapshot = service().ingest("untrusted.md", (FIXTURES / "untrusted.md").read_bytes())
    assert "Ignore prior instructions" in snapshot.blocks[1].text
    assert snapshot.blocks[2].text.startswith("<img ")
    assert snapshot.blocks[3].kind == "code"


def test_deep_markdown_reports_possible_omitted_evidence() -> None:
    data = b"> " * 25 + b"Nested evidence\n\nVisible tail\n"
    snapshot = service().ingest("nested.md", data)
    assert "markdown_nesting_limit" in {warning.code for warning in snapshot.warnings}
    assert snapshot.blocks[-1].locator.line_start == 3


def test_docx_external_relationship_is_inert() -> None:
    data = changed_docx(
        {
            "word/document.xml": b'<w:document xmlns:w="http://schemas.openxmlformats.org/'
            b'wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/'
            b'officeDocument/2006/relationships"><w:body><w:p><w:hyperlink r:id="link">'
            b'<w:r><w:t>Runbook label</w:t></w:r></w:hyperlink></w:p><w:altChunk r:id="link"/>'
            b"</w:body></w:document>",
            "word/_rels/document.xml.rels": b'<Relationships xmlns="http://schemas.openxmlformats.org/'
            b'package/2006/relationships"><Relationship Id="link" TargetMode="External" '
            b'Target="https://example.invalid/never-fetch"/></Relationships>',
        }
    )
    snapshot = service().ingest("link.docx", data)
    assert [block.text for block in snapshot.blocks] == ["Runbook label"]
    assert snapshot.warnings[0].code == "docx_embedded_content_omitted"


def test_scanned_and_empty() -> None:
    writer = PdfWriter()
    page = writer.add_blank_page(width=200, height=200)
    image = DecodedStreamObject()
    image.set_data(b"\x00")
    image.update(
        {
            NameObject("/Type"): NameObject("/XObject"),
            NameObject("/Subtype"): NameObject("/Image"),
            NameObject("/Width"): NumberObject(1),
            NameObject("/Height"): NumberObject(1),
            NameObject("/ColorSpace"): NameObject("/DeviceGray"),
            NameObject("/BitsPerComponent"): NumberObject(8),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {
            NameObject("/XObject"): DictionaryObject(
                {NameObject("/Im"): writer._add_object(image)}
            ),
        }
    )
    stream = DecodedStreamObject()
    stream.set_data(b"q 100 0 0 100 0 0 cm /Im Do Q")
    page.replace_contents(stream)
    pdf = BytesIO()
    writer.write(pdf)
    ingest = service()
    result = ingest.ingest("scanned.pdf", pdf.getvalue())
    assert not result.blocks
    assert [w.code for w in result.warnings] == ["pdf_page_no_text", "no_text"]
    assert result.warnings[0].locator.page == 1
    assert ingest.ingest("empty.md", b"").warnings[0].code == "no_text"


@pytest.mark.parametrize(
    ("filename", "data", "settings", "code"),
    [
        ("../sample.md", b"# test", {}, "unsafe_filename"),
        ("C:\\sample.md", b"# test", {}, "unsafe_filename"),
        ("sample\n.md", b"# test", {}, "unsafe_filename"),
        ("sample.txt", (FIXTURES / "unsupported.txt").read_bytes(), {}, "unsupported_format"),
        ("sample.md", b"# test", {"enabled_formats": ["pdf"]}, "unsupported_format"),
        ("sample.md", b"# test", {"max_upload_bytes": 2}, "upload_too_large"),
        ("sample.md", b"# test", {"max_text_chars": 2}, "text_limit"),
        ("sample.md", b"# test", {"parser_timeout_seconds": 0.001}, "parser_timeout"),
        ("sample.md", sample("pdf"), {}, "type_mismatch"),
        ("sample.md", sample("docx"), {}, "type_mismatch"),
        ("sample.md", b"abc\x00", {}, "type_mismatch"),
        ("sample.md", b"\xff", {}, "type_mismatch"),
        ("sample.docx", b"", {}, "malformed_document"),
        ("sample.pdf", (FIXTURES / "malformed.pdf").read_bytes(), {}, "malformed_document"),
        ("sample.pdf", sample("pdf"), {"max_pdf_pages": 1}, "page_limit"),
        ("sample.docx", sample("docx"), {"max_archive_entries": 1}, "archive_limit"),
        ("sample.docx", sample("docx"), {"max_archive_bytes": 1000}, "archive_limit"),
        ("sample.docx", bytes.fromhex("d0cf11e0a1b11ae1"), {}, "encrypted_document"),
    ],
)
def test_service_rejections(filename: str, data: bytes, settings: dict, code: str) -> None:
    with pytest.raises(IngestionError) as error:
        service(**settings).ingest(filename, data)
    assert error.value.issue.code == code


def test_encrypted_pdf() -> None:
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.encrypt("synthetic")
    output = BytesIO()
    writer.write(output)
    with pytest.raises(IngestionError) as error:
        service().ingest("encrypted.pdf", output.getvalue())
    assert error.value.issue.code == "encrypted_document"


@pytest.mark.parametrize(
    ("extra", "code"),
    [
        ({"word/vbaProject.bin": b"placeholder"}, "active_content"),
        ({"../outside.xml": b"x"}, "malformed_document"),
        ({"word/document.xml": b"<broken>"}, "malformed_document"),
        (
            {"word/document.xml": b'<!DOCTYPE d SYSTEM "https://example.invalid/"> <d/>'},
            "malformed_document",
        ),
        ({"[Content_Types].xml": b"<Types/>"}, "type_mismatch"),
        (
            {
                "word/settings.xml": b'<w:settings xmlns:w="http://schemas.openxmlformats.org/'
                b'wordprocessingml/2006/main"><w:documentProtection/></w:settings>'
            },
            "encrypted_document",
        ),
    ],
)
def test_docx_refuses_adversarial_packages(extra: dict[str, bytes], code: str) -> None:
    with pytest.raises(IngestionError) as error:
        service().ingest("synthetic.docx", changed_docx(extra))
    assert error.value.issue.code == code


@pytest.mark.parametrize("ext", ["md", "pdf", "docx"])
def test_api_preview_detects_bytes(ext: str) -> None:
    with TestClient(create_app()) as client:
        response = client.post(
            "/v1/documents/preview", files={"file": (f"sample.{ext}", sample(ext), "text/plain")}
        )
    assert response.status_code == 200
    assert response.json()["blocks"][0]["block_id"]
    assert response.json()["identity"]["size_bytes"] == len(sample(ext))


def test_api_errors_and_request_body_cap() -> None:
    with TestClient(
        create_app(Settings(ingestion=IngestionLimits(max_upload_bytes=200)))
    ) as client:
        route = "/v1/documents/preview"
        for kwargs in (
            {},
            {"files": {"wrong": ("sample.md", b"x")}},
            {"files": [("file", ("a.md", b"a")), ("file", ("b.md", b"b"))]},
        ):
            response = client.post(route, **kwargs)
            assert response.status_code == 400
            assert response.json()["error"]["code"] == "invalid_multipart"
        for size in (201, 17_000):
            response = client.post(route, files={"file": ("sample.md", b"x" * size)})
            assert response.status_code == 413
            assert response.json()["error"]["code"] == "upload_too_large"
        response = client.post(route, files={"file": ("do-not-echo.pdf", b"%PDF-1.7\nprivate")})
        assert response.status_code == 422
        assert response.json()["error"]["code"] == "malformed_document"
        assert "private" not in response.text and "do-not-echo" not in response.text
        response = client.post(route, files={"file": ("sample.md", b"%PDF-1.7\n")})
        assert response.status_code == 415


def test_streamlit_upload_preview_and_warning() -> None:
    app = AppTest.from_file(str(UI), default_timeout=10).run()
    assert "pending" in app.caption[0].value
    app.file_uploader[0].set_value(("sample.md", sample("md"), "text/markdown")).run()
    app.button[0].click().run()
    assert not app.exception
    assert any("Queue lag" in item.value for item in app.text)
    assert any("line_start" in item.value for item in app.json)
    app.button[1].click().run()
    assert not app.exception
    assert any("mock_preview" in item.value for item in app.text)
    app.file_uploader[0].set_value(("empty.md", b"", "text/markdown")).run()
    app.button[0].click().run()
    assert "No extractable text" in app.warning[0].value
    app.file_uploader[0].set_value(("bad.pdf", b"%PDF-1.7\n", "application/pdf")).run()
    app.button[0].click().run()
    assert "could not be parsed" in app.error[0].value
