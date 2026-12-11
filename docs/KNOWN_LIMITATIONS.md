# Known limitations after Milestone 3.1

The [3.2C smoke attempts](COMPARATIVE_EVALUATION.md) confirmed provider acceptance of schema v2 on
the pinned model. All five typed candidates failed policy snapshot validation across two requests.
Until a clean smoke retains usable findings, v2 quality and comparative latency remain unknown.

The 3.2C.1 handle contract also passed strict provider parsing. Its one live smoke rejected all
three candidates for wrong-kind handles before canonical validation. The revised wire failure
does not establish a comparative quality result. [Evaluation record](COMPARATIVE_EVALUATION.md)

The later authorized 3.2C.3 smoke failed because the model assigned the same plaintext
excerpt to supporting and contrary roles. The offline correction now flags exact duplicate
roles and keeps an otherwise eligible proposed violation visible for human review. It does
not establish the correct role, resolve semantically equivalent but nonidentical excerpts,
or validate the underlying claim. Distinct reported contrary evidence still triggers
clarification. The correction has no new live result. [Evaluation record](COMPARATIVE_EVALUATION.md)

The 3.2C.2 smoke cleared reference validation for all three candidates, then failed to
retain the documented encryption conflict. A generic `no_conflict` disposition obscures
which assessment drove suppression in that historical export. Future reviews expose the
decision branch and model assessment enums without adding rejected prose. An exact quotation
still need not semantically support an exception. [Disposition report](DISPOSITION_RELIABILITY.md)

- **The live provider baseline covers one model snapshot and a small synthetic set.** The credentialed run verified structured responses and recorded latency, token usage, and estimated cost. It also found source-valid classification and exception-handling errors. [Evaluation results](EVALUATION_RESULTS.md)
- **Exact excerpts establish provenance.** The validator leaves semantic support, policy applicability, conflicting evidence, exception approval and proposed severity to human judgment.
- **Input and corpus coverage are bounded.** Image-only PDF needs OCR, complex layout can obscure order, DOCX extraction covers a subset of structure, and deeply nested Markdown may omit material. Context limits may exclude blocks or policies. Coverage warnings can inform review but cannot recover missing evidence.
- **Injection remains possible.** Separate roles and encrypted transport protect boundaries, and the model has no tools. A hostile document may still influence findings or suppress them. Inspect both the isolated adversarial test and the eventual real-model result.
- **Measurement is preliminary.** A small corpus-aware benchmark and a policy-plus-classification matcher can miss nuance. Candidate reference and excerpt validity are measured jointly. Productivity requires paired manual and assisted timings. Cost estimates depend on verified rates and do not include provider pricing adjustments.
- **Deployment controls are incomplete.** The local API has no authentication or shared usage quota. Parser subprocesses share OS privileges. Use only synthetic content and keep the demo on loopback. Provider retention and debug tracing remain operator concerns.

Milestone 4 should wait for architectural review of the live baseline and a decision on handling unsupported violation claims, severity disagreements, and compound policy requirements.
