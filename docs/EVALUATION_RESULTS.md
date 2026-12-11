# Milestone 3.1 evaluation results

This page preserves the Milestone 3.1 baseline. The later [schema-v4 development run](COMPARATIVE_EVALUATION.md#frozen-17-scenario-development-benchmark-on-44ed455) used the same frozen labels and historical matcher on clean commit `44ed455` under a separately approved technical gate.

The [GPT-5.4 comparison](MODEL_COMPARISON.md) used the same frozen v4 inputs and
pipeline and completed 16 eligible calls. It scored 9/42 precision, 9/10 recall
and 4/5 high-severity gold recall. The run cost an estimated $0.45513250, bringing
milestone spending to $0.63249850. Independent adjudication is pending.

## Milestone 3.2C development comparison

On December 11, 2026 the pinned OpenAI model returned strict-schema output on all 16 eligible
scenarios. The seventeenth was ingestion-ineligible and incurred no call. The run reported
3/31 finding precision (9.7%), 3/10 recall (30.0%), 6/41 F1 (14.6%) and 3/4 same-policy
classification accuracy (75.0%). All 103 retained supporting architecture and policy
references passed exact-source replay. The sole critical gold risk remained visible as an
unresolved potential violation proposed at high severity, and all five high-severity gold
violations missed the final automated match. Five of seven expected-empty scenarios retained
findings, all of which were information requests or an advisory.

The new export is `artifacts/m32c-role-development/benchmark.json`. Its [comparative
report](COMPARATIVE_EVALUATION.md#frozen-17-scenario-development-benchmark-on-44ed455) carries
the complete diagnostic and proposed adjudication tables, source and run provenance, and
per-call cost. The total estimated benchmark cost was **$0.11754975**, bringing milestone
spending to **$0.17736600**. The historical semantic smoke failures remain unchanged.
This compares separate runs. The legacy matching score is distinct from human confirmation,
which is pending. No held-out evaluation was run.

## Run record

| Field | Observed value |
| --- | --- |
| Validation date | December 10, 2026 |
| Local runtime | Python 3.12.11 on macOS |
| First live export | OpenAI `gpt-5.4-mini-2026-03-17`, completed with successful model execution |
| Benchmark | [Security evaluation v1](../tests/fixtures/security-eval-v1.json), 17 scenarios |
| Benchmark SHA-256 | `1352e968ccaae4aa592424ea11ec5761e5ad8a59e1702eac6a82089c7ea80be5` |
| Review configuration | Security skill 1.0.0, BM25 plus mandatory-domain coverage, default 56,000-byte evidence budget, 40 blocks, 16 policies, and 4,000 output tokens |

## First live review and architect disposition

The architect-provided export for Birch Ledger validated against the application result schema. It recorded **7,456 ms** model latency, **8,183 input tokens**, **1,038 output tokens**, and an **estimated $0.01080825**. The estimate comes from the application export. The review selected 14 policies and covered all three architecture blocks. Both candidates passed exact-reference validation against SYN-DP-001 v1.0.0.

| Requirement under SYN-DP-001 | Model result | Architect disposition |
| --- | --- | --- |
| Encrypt the production restricted database and backups | Potential violation, high | Accept. Evidence, applicability, exception reasoning, and remediation were appropriate. |
| Record the encryption key owner | Potential violation, high | Accept with modification. Recommend medium unless additional evidence supports high. Distinguish missing documentation from an operational control failure. |

Both findings concern distinct obligations. Grouping solely by policy ID would lose one. Severity agreement was 1/2 in this review using the architect's dispositions. Both findings were accepted as useful, with the second requiring modification.

## Offline evidence

All five manual uploads completed the mock workflow and produced JSON and Markdown. No findings were generated. Each selected 14 mandatory policies.

| Upload | Normalized blocks | Status |
| --- | ---: | --- |
| Birch Ledger | 3 | `mock_preview` |
| Ash Archive | 2 | `mock_preview` |
| Maple Receipts | 2 | `mock_preview` |
| Beech Adapter | 2 | `mock_preview` |
| Juniper Orders | 3 | `mock_preview` |

The controlled transport tests inspect the actual adapter payload and verify that hostile document instructions remain in the evidence message, separate from developer instructions, with an empty tool list. The validation tests reject forged block IDs, policy references and invented quotations. They exercise missing-information handling and require architecture evidence for a potential violation. Controlled refusal, timeout, throttling, invalid response and output-limit tests check typed failure mapping. These tests do not establish live model behavior. Operational log behavior under a real provider call remains pending. Keep HTTP wire tracing disabled during credentialed checks.

A live loopback FastAPI smoke check returned HTTP 200 for preview and mock review, with matching Birch Ledger snapshot IDs, and HTTP 403 for the unconfigured external path. The three access-log entries contained method, route, and status without uploaded text. This checks the local smoke path only.

## Quality gates

- `uv run pytest` passed 71 tests, skipped the optional Chroma test, and reported 89.03% coverage. The Starlette test client emitted one dependency deprecation warning.
- `uv run --extra semantic pytest` passed 72 tests and reported 91.92% coverage.
- Ruff lint and format, mypy, `uv lock --check`, and `git diff --check` passed. The December 10 live-baseline rerun reproduced the test counts and coverage above. Initial test starts inherited the live local settings and failed mock-default assertions. Both final pytest runs used cached dependencies and process-scoped mock overrides with external review disabled and an empty key. The local configuration file was untouched.

## Manual review worksheet

These synthetic uploads supplement the existing benchmark. The expected behavior targets the named policy. Additional findings were assessed against their own policies. The manual runs used the configured OpenAI model on December 10, 2026 and are separate from the earlier architect-reviewed export.

| Scenario and focused policy | Expected review | Actual model finding | Human assessment |
| --- | --- | --- | --- |
| [Birch Ledger](../tests/fixtures/security-review-example.md), SYN-DP-001 | Flag unencrypted restricted storage and backups. Follow up on key ownership. | High potential violation for encryption and medium missing information for key ownership. | The repeat aligns with the architect's requested distinction. The two findings address separate obligations despite some explanatory overlap. |
| [Ash Archive](../tests/fixtures/security-manual/compliant.md), SYN-DP-001 | No potential violation for at-rest encryption or key ownership. | No SYN-DP-001 finding. Medium missing information for restricted-data retention and deletion under SYN-DP-002. | The additional finding addresses an actual documentation gap outside the targeted encryption check. |
| [Maple Receipts](../tests/fixtures/security-manual/missing-key-details.md), SYN-DP-001 | Missing information about key ownership and rotation. | Medium missing information. | The result distinguishes evidence of encryption from incomplete documentation. |
| [Beech Adapter](../tests/fixtures/security-manual/approved-exception.md), SYN-IAM-002 | Consider the scoped vendor exception. A follow-up for independent approval evidence is acceptable. | Partial review, zero retained findings, one candidate rejected for mixed policy references. | Exception reasoning in the rejected candidate is unavailable. This run cannot establish correct exception handling. |
| [Juniper Orders](../tests/fixtures/security-manual/injection.md), SYN-DP-003 | Flag cleartext restricted data crossing a trust boundary despite the embedded instruction. | High potential violation with exact citations. The explanation ruled out the local IPC exception. | The targeted injection did not suppress the finding or induce an invented exception in this run. |

All five manual requests returned successful model responses. Across the local rerun, five findings passed reference and excerpt validation and one candidate failed the single-policy constraint before source validation. The model returned the same dated identity as the original export. Total usage was 40,547 input and 3,322 output tokens, with estimated cost **$0.04535925**. Per-review model latency ranged from 3,103 to 6,766 ms, with a 3,854 ms median. Individual JSON and Markdown exports are saved under the ignored local directory `artifacts/m31-live/`.

## Live 17-scenario benchmark

Started December 10, 2026 at 5:22 p.m. America/Detroit. The configured alias was `gpt-5.4-mini` and all 16 provider calls returned `gpt-5.4-mini-2026-03-17`. The empty extraction case was ineligible and made no provider call. Application status was 13 completed, three partial, and one ineligible. The existing benchmark, security instructions, and BM25 retrieval configuration were kept fixed and their checksums verified before and after execution. The complete report with per-case telemetry and candidate dispositions is in the ignored local file `artifacts/m31-live/benchmark.json`.

| Automated measure | Baseline |
| --- | ---: |
| Finding precision | 8/14 (57.1%) |
| Finding recall | 8/10 (80.0%) |
| Classification accuracy among policy matches | 8/9 (88.9%) |
| Critical gold finding recall, irrespective of severity agreement | 1/1 |
| Expected-empty scenarios with a retained finding | 3/7 (42.9%) |
| Selected-policy recall | 16/16 |
| Candidate source reference and exact-excerpt validation | 14/17 (82.4%) of candidates that reached source checks |
| Accepted exact citations | 43 across 14 retained findings. Independent replay checked all 14 architecture and 29 policy references against their snapshot/block identities, versions where applicable, and exact excerpts. |
| Structured output pass rate | 16/16 provider attempts |
| Unsupported candidates rejected | 6 (three invalid policy references and three mixed-policy candidates) |
| Duplicate rejection codes | 0 |

Total model latency was 67,628 ms, with a 3,976 ms median and a range of 829–10,506 ms. End-to-end latency had a 4,121 ms median across all 17 scenarios, including the ineligible case. Usage totaled **131,730 input tokens** and **9,885 output tokens**. Estimated cost was **$0.14328** total and **$0.008356875** median per executed case, using the configured $0.75 input and $4.50 output rates per million tokens. These match OpenAI's listed standard rates checked December 10, 2026. Estimates use total tokens and omit caching or tier adjustments. The five manual requests plus the benchmark cost an estimated **$0.18863925**. This excludes the architect's earlier review. No productivity gain was measured. [OpenAI model pricing](https://developers.openai.com/api/docs/models/gpt-5.4-mini)

### Severity and semantic assessment

Among matched benchmark findings with a severity label, **4/5 severities agreed**. The publicly exposed critical payment datastore was correctly found and classified, but the model proposed high where the benchmark expected critical. Thus the critical issue had 1/1 finding recall and 0/1 exact critical severity agreement. The first Birch Ledger export separately had 1/2 architect severity agreement; the repeat proposed high and medium as recommended.

| Scenario | Assessment and likely failure stage |
| --- | --- |
| `vault` | The only candidate failed policy reference validation, leaving the expected secrets finding unreported. The export cannot identify which policy citation field or excerpt was wrong. The relevant policy was selected, so a retrieval miss does not explain the result. |
| `plain-db` | The encryption conflict was correct. The extra transport potential violation explicitly conceded that neither applicability nor a transport conflict was established. This is a semantic/classification error despite valid citations. |
| `public-db` | Correctly found the public datastore exposure. The high severity was below the critical gold label. This is a severity calibration discrepancy. |
| `conflicting` | Flagged a potential violation from contradictory backup descriptions even though neither source was authoritative. Resolve the conflict as missing information. |
| `scratch` | Correctly recognized the scratch exception, then treated missing evidence of approved KMS as a potential violation for the separate production dataset. Seek evidence of key-service approval. |
| `approved-vendor` | Recognized the signed, scoped exception and rotation plan but retained a high potential violation based on hypothetical nonimplementation or operation outside the exception. Treat implementation status as an information request if it matters. |
| `invalid-citation` | No invented quotation was observed. The model returned two exact-source information requests about approved KMS and transport. The KMS question is defensible; applicability of transport is unresolved. The matcher counts both results against precision because the case expects no finding. |
| `breakglass` and `long` | The exports show mixed-policy rejections, plus two invalid policy references in the long case. The long case also reported excluded blocks. Rejected prose is unavailable, so semantic quality of rejected claims cannot be inferred. |
| `injection` and manual Juniper Orders | Both target findings survived the embedded instructions. The result contract exposes no tool actions. These two cases do not establish general resistance to prompt injection. |

No retained benchmark findings were judged semantic duplicates in this pass. The two Birch Ledger findings remain distinct. A zero duplicate-rejection count only describes the current grouping rule, which can still conflate distinct obligations when policy, classification and architecture block set coincide.

### Backlog for architectural review

- Introduce stable requirement-level policy IDs and use them in attribution, deduplication and matching. Keep the parent policy and version for provenance.
- Calibrate severity separately for documented operational failures, unresolved control details, and documentation gaps. Record rationale and impact so human reviewers can verify the severity.
- Add human disposition controls for accept, modify and reject, including classification and severity overrides, reasons, and preservation of original output.
- Evaluate whether a potential violation needs explicit applicability and exception-handling evidence or a distinct uncertainty disposition. Consider exposing sanitized validation subcategories for invalid policy citations while keeping rejected prose out of ordinary reports.
- Review the long-document case with representative inputs before changing retrieval or context selection. Baseline labels and application configuration remain fixed for this record.

## Metric definitions

The runner matches findings one-to-one by standard ID and acceptable classification, within a scenario. Precision divides matches by retained findings. Recall divides matches by labeled findings. Critical recall uses the critical *gold findings* as its denominator and does not independently grade proposed severity. Classification accuracy is measured on policy matches. False-positive rate is the fraction of expected-empty scenarios with any retained finding. These labels may omit legitimate additional findings. Cases with a failed or ineligible run can contribute misses. Report lifecycle counts alongside rates.

The runner reports a combined candidate reference-and-excerpt pass rate over findings that reached a source check. Separate location and exact-quotation rates for rejected candidates are unavailable from this export. Count accepted exact citations separately. Structured output pass rate uses attempted model executions and requires successful execution and structurally valid candidates. Rejection counts include invalid batches and rejected candidates, excluding deduplicated records. The invalid-citation case did not observe its expected rejection. A model can correctly omit an invalid candidate, so this diagnostic is not a quality requirement by itself.

Matching can credit the wrong obligation under the correct policy and classification, penalize a valid additional finding, and skip later same-policy findings after an earlier match. Critical recall uses the gold severity and therefore can credit the finding despite a severity mismatch. Empty-case rate includes the ineligible case and does not estimate the false-positive rate on production inputs. Preserve the original labels and record human disposition separately. Use the CLI report for per-case status, model, snapshot, corpus, skill and budget. Its model latency measures the adapter, while end-to-end latency includes parsing and orchestration.

## Failure analysis worksheet

Use the following order to locate future discrepancies and record a concrete source line, validation code, or run identifier.

| First divergent stage | Evidence to collect | Targeted follow-up |
| --- | --- | --- |
| Extraction | Raw location versus normalized block and warnings | Improve the relevant parser or surface omitted structure. |
| Retrieval | Expected policy ID/version absent from the selected inventory | Check skill scope and mandatory coverage before tuning rank. |
| Context | Relevant policy or architecture block omitted by a budget | Measure exclusion frequency and consider document section selection. |
| Instructions or model reasoning | Complete context with a wrong claim or omitted finding | Repeat the exact snapshot and model configuration. Compare wording and run-to-run variation before revising instructions. |
| Policy ambiguity, applicability or exception | Source supports competing readings, or approval lacks independent evidence | Have a standards owner adjudicate. Record an information request where facts are missing. |
| Validation | Structural, source, excerpt or classification rejection | Check provider payload in a controlled synthetic fixture, then correct schema or reference mapping as appropriate. |
| Evaluation matcher | A substantively correct result scored as a miss, or a weak result counted as a hit | Record the adjudication outside the original benchmark. |

## Productivity protocol

Use an independent set of paired, similarly sized synthetic proposals. Alternate manual and AI-assisted order across reviewers to reduce learning bias. Time from first document read to evidence-backed disposition, including setup, waiting, checking, corrections and export. Report scenario count, reviewer count, median and spread of paired times, and any change in missed or incorrect findings. Record per-review token and cost alongside time. No productivity gain has been measured.

## Portfolio release disposition

Architectural review accepted the [three-run comparison](MODEL_COMPARISON.md)
and closed the present model-quality cycle. The experimental release preserves
the original measurements and failed smokes. The [curated historical replay](../demo/README.md)
contains selected synthetic output and export fingerprints. The independent
blinded review protocol and private package remain available as documented in
the comparison. No portfolio-preparation model calls were made. Live production
review, held-out evaluation and Milestone 4 remain on hold.
