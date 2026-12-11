# Ingestion design and parser selection

| Format | Selection and licensing | Alternatives and tradeoffs |
| --- | --- | --- |
| PDF | [pypdf](https://github.com/py-pdf/pypdf), BSD-3-Clause, pure Python with no required rendering engine. Strict reading and text extraction support page provenance. | [pdfplumber](https://github.com/jsvine/pdfplumber), MIT, offers geometry and table heuristics with pdfminer, Pillow and PDFium dependencies. Defer until tests demonstrate a need for PDF layout recovery. |
| DOCX | Standard-library ZIP inspection and [defusedxml](https://github.com/tiran/defusedxml), PSF license, with no native package dependency. Read selected OOXML parts with DTDs, entities and external references forbidden. | [python-docx](https://github.com/python-openxml/python-docx/blob/master/pyproject.toml), MIT, provides richer Word semantics and depends on lxml. A shallow OOXML reader gives explicit control of the archive boundary at the cost of broader layout and formatting support. |
| Markdown | [markdown-it-py](https://github.com/executablebooks/markdown-it-py), MIT, with mdurl. CommonMark source maps and the table rule preserve line spans and cells. No HTML renderer runs. | A line-based scanner has no extra dependency but cannot reliably interpret CommonMark nesting, fences and tables. |

## Local preview

```bash
curl -sS -F 'file=@tests/fixtures/architecture.md' \
  http://127.0.0.1:8000/v1/documents/preview
```

HTTP 200 returns a snapshot with raw byte SHA-256, detected format and media type, parser and normalization versions, blocks, and warnings. Each block includes its ID, normalized text checksum and source locator. HTTP 400 covers invalid multipart or filename, 413 upload size, 415 format/type errors, 422 document rejection or extraction limits, 503 parser failure or saturation, and 504 parser timeout. An example error is `{"error":{"code":"type_mismatch","message":"The content does not match the extension."}}`.

The first Markdown block includes these fields.

```json
{
  "kind": "heading",
  "locator": {
    "line_start": 1,
    "line_end": 1,
    "heading_path": ["Cedar Relay"],
    "heading_level": 1
  },
  "text": "Cedar Relay",
  "block_id": "a00a74fa92140ba9487b8006e33a072b612937f16634cbb5fd3999dbaa4a6f88"
}
```

| Setting suffix after `AARA_INGESTION__` | Default |
| --- | --- |
| `MAX_UPLOAD_BYTES` | 5242880 |
| `ENABLED_FORMATS` | JSON array containing `pdf`, `docx`, `markdown` |
| `MAX_PDF_PAGES` | 100 |
| `MAX_ARCHIVE_ENTRIES` | 256 |
| `MAX_ARCHIVE_BYTES` | 20971520 expanded bytes declared in the ZIP directory |
| `MAX_TEXT_CHARS` | 200000 characters including repeated heading paths |
| `PARSER_TIMEOUT_SECONDS` | 10 seconds |

The API caps the streamed multipart envelope at the upload limit plus 16 KiB before form parsing, accepts one file, and applies the exact file limit. Starlette can spool a multipart file to an anonymous temporary file that it closes after parsing. Streamlit rounds its widget limit up to MiB and applies the exact limit before extraction. For both entry points, the parser gets bytes and an allowlisted format, with no user filename as a filesystem path.

PDF requires a PDF header and strict parsing. ZIP signatures require a valid Word document part and its main content type. Markdown has no magic signature, so the service uses UTF-8 text with a control-character check and the enabled extension. Plain UTF-8 and Markdown syntax are intentionally accepted together. Client MIME is informational and does not select a parser.

## Extraction boundaries

- PDF emits one block per text-bearing page and warns on pages without extractable text. Reading order can differ from visual order. OCR, heading inference, and PDF table reconstruction are deferred.
- DOCX emits main-body paragraphs in order, recognizes conventional heading styles and direct outline levels, and emits top-level table rows with ordered cells. Merged cells retain stored XML structure. Nested tables, headers, footers, footnotes, comments, custom style inheritance and pagination are outside this subset.
- Markdown emits headings, paragraphs, code and table rows with inclusive source lines. Inline Markdown syntax is retained. Link targets, HTML and instructions remain inert text. Reference definitions and markup-only separators are omitted. Deep nesting at the parser limit can omit text and now produces a warning.
- Empty extraction returns an empty block list and an explicit warning. No successful extraction truncates to fit the configured text limit.

## Runtime boundary

macOS and Linux use a per-request subprocess with a clean environment, a wall-time kill, a CPU limit and two concurrent workers per host process. Linux also limits parser address space to 512 MiB. DOCX checks archive totals, paths, duplicates, symlinks, encrypted entries and macro indicators before reading selected XML. No archive path is extracted to disk and relationship targets are never opened. PDF extraction reads text without opening attachments, actions or links.

The child runs under the same OS identity with ordinary filesystem and network permissions. Its timeout and resource limits are containment for resource use. Before exposing it to untrusted tenants, move parsing into an OS sandbox with blocked egress, a read-only filesystem and limited privileges. Add ingress authentication, request timeouts, rate limits and aggregate resource budgets. macOS has no enforced parser address-space limit in this implementation.

### Linux CI worker timing

[Hosted run 48830989559](https://github.com/Manjunath-vMakEdge/ai-architecture-review-agent/actions/runs/48830989559)
reported 25 failures in the ingestion suite. The table identifies parametrized
cases by their settings and expected result, without reproducing fixture bytes.

| Cases in `tests/test_ingestion.py` | Observed failure |
| --- | --- |
| `test_stable_identity_and_markdown_locations`, `test_pdf_pages_and_docx_structure`, `test_instructions_html_and_code_remain_text`, `test_deep_markdown_reports_possible_omitted_evidence`, `test_docx_external_relationship_is_inert`, `test_scanned_and_empty` | `IngestionError`, parser timeout. |
| `test_service_rejections`, settings 6, 10, 11, 13, 14, 15 and 16 | Received `parser_timeout` instead of, respectively, text limit, two type mismatches, malformed PDF, page limit and two archive-limit rejections. |
| `test_encrypted_pdf` | Received `parser_timeout` instead of encrypted-document rejection. |
| `test_docx_refuses_adversarial_packages`, extras 0 through 5 | Received `parser_timeout` instead of active content, three malformed-document rejections, type mismatch and encrypted-document rejection. |
| `test_api_preview_detects_bytes`, Markdown, PDF and DOCX | HTTP 504 instead of 200. |
| `test_api_errors_and_request_body_cap` | HTTP 504 instead of 422 for malformed PDF. |
| `test_streamlit_upload_preview_and_warning` | The AppTest frontend deadline expired during preview. |

The first failure was the worker subprocess deadline, before any normalized
result reached the parent. The API and UI failures followed the same parser path.
The separately collected API, historical replay and review suites passed. Their
workers do not inherit the ingestion test module's coverage filter fixture.

In Linux ARM64 Docker with CPython 3.12.13 and the frozen semantic dependencies,
a phase probe of synthetic Markdown measured about 0.11–0.43 seconds for an
uninstrumented worker and 5.99–6.13 seconds with the old coverage tracer.
The covered worker spent almost all its time starting and importing dependencies.
A stack sample caught it importing pypdf's glyph definitions before resource
limits and extraction. The plain and instrumented workers completed extraction
in about 1–5 ms. The covered worker exited successfully in the unconstrained
container with peak virtual memory around 170 MiB. The original hosted logs
show parent-side deadline termination and have no child phase measurements.
They do not show an address-space or CPU-limit exit.

Tests now measure the same Python statements using Coverage.py's
`sys.monitoring` core. The Linux probe measured about 0.13 seconds with that
core. The regression checks that an isolated worker loads the configured core,
records actual parser lines and completes under the existing deadline.
Coverage still includes subprocesses, with the same 85% gate. Production worker
commands, environment isolation, deadlines, CPU and memory limits, worker
concurrency, streaming input limits and archive protections are unchanged.
The worker exchanges bytes and a typed result over pipes. It does not create
document staging files. Coverage may write test-only measurement data.

## Fixture corpus

`tests/fixtures/` contains the synthetic Cedar Relay proposal in all three formats, plus malformed PDF, unsupported text and instruction-bearing Markdown. Tests construct additional encrypted, image-only and unsafe OOXML variants in memory. The binary samples were generated with ReportLab and python-docx using the optional authoring script in that directory. Neither authoring package is an application dependency.
