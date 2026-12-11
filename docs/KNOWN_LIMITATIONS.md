# Known limitations for experimental v0.1.0

The [full GPT-5.4 comparison](MODEL_COMPARISON.md) recovered four high-severity
gold findings, with one remaining classification miss and critical severity
still rated high. The model generated 35 retained information requests. The
legacy matcher credited 9 of 42 retained findings. With one response per
scenario, strict output and better recall establish neither repeatability
nor independently adjudicated semantic quality.

The [frozen development comparison](COMPARATIVE_EVALUATION.md#frozen-17-scenario-development-benchmark-on-44ed455)
showed that strict parsing and exact citations can coexist with low finding quality. All 16
eligible calls parsed, and all retained citations replayed, but six candidates failed
canonical validation and seven of ten expected findings missed the final automated match.
The application can suppress a source-supported violation when a model reports a satisfied
exception that conflicts with its cited evidence. Exact policy excerpts and enum agreement
between fields are insufficient to establish semantic support. Failed candidates export
their first failed check, so attribution and full pre-validation recall can be unavailable.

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
clarification. In the later development run both visible unresolved potential violations
occurred in the public-datastore scenario. One is evidence-supported pending adjudication
and severity review. The other uses unauthenticated public ingress to allege a workload
identity token failure without proof of a service-to-service flow. [Evaluation record](COMPARATIVE_EVALUATION.md)

The 3.2C.2 smoke cleared reference validation for all three candidates, then failed to
retain the documented encryption conflict. A generic `no_conflict` disposition obscures
which assessment drove suppression in that historical export. Future reviews expose the
decision branch and model assessment enums without adding rejected prose. An exact quotation
still need not semantically support an exception. [Disposition report](DISPOSITION_RELIABILITY.md)

- **The live provider baseline covers one model snapshot and a small synthetic set.** The credentialed run verified structured responses and recorded latency, token usage, and estimated cost. It also found source-valid classification and exception-handling errors. [Evaluation results](EVALUATION_RESULTS.md)
- **Exact excerpts establish provenance.** The validator leaves semantic support, policy applicability, conflicting evidence, exception approval and proposed severity to human judgment.
- **Input and corpus coverage are bounded.** Image-only PDF needs OCR, complex layout can obscure order, DOCX extraction covers a subset of structure, and deeply nested Markdown may omit material. Context limits may exclude blocks or policies. Coverage warnings can inform review but cannot recover missing evidence.
- **Injection remains possible.** Separate roles and encrypted transport protect boundaries, and the model has no tools. A hostile document may still influence findings or suppress them. Inspect both the isolated adversarial test and the eventual real-model result.
- **Measurement is preliminary.** A small corpus-aware benchmark and a policy-plus-classification matcher can credit unresolved candidates or penalize a valid second obligation. Expected-empty rates include advisory and information requests and an ineligible case. Historical comparisons span application and skill versions and cannot isolate one change. The run has no independently adjudicated semantic scores or held-out results. Productivity requires paired manual and assisted timings. Cost estimates use configured rates and omit provider pricing adjustments.
- **Deployment controls are incomplete.** The local API has no production-grade authentication, authorization, quotas or tenant isolation. Parser subprocesses share OS privileges. Use only synthetic content and keep the demo on loopback. Provider retention and debug tracing remain operator concerns.

Milestone 4 remains on hold. An experimental local portfolio demo can show the evaluation and
human review workflow with synthetic fixtures and offline defaults. Live security review
requires further evidence of finding quality and severity calibration.
