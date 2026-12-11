# AI Architecture Review Agent v0.1.0

Experimental, synthetic-only, offline-first portfolio release.

- Inspect source-addressable PDF, DOCX and Markdown extraction and search 33 fictional standards.
- Run a local mock preview without credentials. View historical synthetic findings with provenance, including a citation-valid evidence-role failure.
- Explore constrained references, deterministic validation, separate proposal and disposition fields, and the archived three-run benchmark.
- Run FastAPI or Streamlit on loopback using the locked environment. The optional credentialed path requires explicit review consent.

The historical v1 mini, frozen v4 mini and frozen v4 GPT-5.4 runs matched
8/10, 3/10 and 9/10 expected findings respectively. The full v4 model recovered
four high-severity findings over v4 mini, retained a critical finding at high
severity, and achieved 9/42 legacy precision. Human adjudication is pending.

This release is a local engineering demonstration. Production live review, the
remaining skills, held-out evaluation, multi-user controls and AWS deployment
remain deferred. [Quick start](../README.md) · [Comparison](MODEL_COMPARISON.md)
· [Limitations](KNOWN_LIMITATIONS.md)
