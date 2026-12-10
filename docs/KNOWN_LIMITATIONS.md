# Known limitations after Milestone 3.1

- **The live provider baseline covers one model snapshot and a small synthetic set.** The credentialed run verified structured responses and recorded latency, token usage, and estimated cost. It also found source-valid classification and exception-handling errors. [Evaluation results](EVALUATION_RESULTS.md)
- **Exact excerpts establish provenance.** The validator leaves semantic support, policy applicability, conflicting evidence, exception approval and proposed severity to human judgment.
- **Input and corpus coverage are bounded.** Image-only PDF needs OCR, complex layout can obscure order, DOCX extraction covers a subset of structure, and deeply nested Markdown may omit material. Context limits may exclude blocks or policies. Coverage warnings can inform review but cannot recover missing evidence.
- **Injection remains possible.** Separate roles and encrypted transport protect boundaries, and the model has no tools. A hostile document may still influence findings or suppress them. Inspect both the isolated adversarial test and the eventual real-model result.
- **Measurement is preliminary.** A small corpus-aware benchmark and a policy-plus-classification matcher can miss nuance. Candidate reference and excerpt validity are measured jointly. Productivity requires paired manual and assisted timings. Cost estimates depend on verified rates and do not include provider pricing adjustments.
- **Deployment controls are incomplete.** The local API has no authentication or shared usage quota. Parser subprocesses share OS privileges. Use only synthetic content and keep the demo on loopback. Provider retention and debug tracing remain operator concerns.

Milestone 4 should wait for architectural review of the live baseline and a decision on handling unsupported violation claims, severity disagreements, and compound policy requirements.
