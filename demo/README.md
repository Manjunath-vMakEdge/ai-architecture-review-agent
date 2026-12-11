# Historical replay · synthetic data

Open this page after the live local mock preview. These selected results came
from earlier model executions on the checked-in synthetic fixture. Viewing the
files makes no API call. The archive is a curated read-only example without
upload history, credentials, provider request IDs or raw provider responses.

| Replay example | Historical observation |
| --- | --- |
| Correctly detected violation | The Milestone 3.1 Birch Ledger repeat classified unencrypted restricted production storage and backups as a high potential violation under SYN-DP-001. Check the supporting quote at line 3 of the fixture. |
| Documentation gap | In that same repeat, the undocumented key owner was a distinct medium missing-information result. Check line 5. The text establishes a documentation gap. |
| Evidence-role and disposition failure | In the v4 3.2C.3 smoke, the model correctly proposed the encryption violation and assigned the same exact excerpt to supporting and contrary roles. Both citations resolved. The application at that revision reclassified it as missing information, and the semantic smoke failed. Inspect the original classification, final classification and opposing citations together. The later evidence-role rule preserves the ambiguity for human review. |
| Comparative evaluation | Three archived runs show 8/10, 3/10 and 9/10 legacy recall, with different precision, latency and cost. The v4 comparison shares the application and inputs. The v1 run is a historical baseline. |

[Birch Ledger fixture](../tests/fixtures/security-review-example.md) ·
[Selected structured findings and provenance](birch-ledger-historical.json) ·
[Comparative score replay](benchmark-historical.json) ·
[Complete evaluation and limitations](../docs/MODEL_COMPARISON.md)

To display the same artifacts from a terminal, run from the project root:

```bash
uv run --no-sync python -m json.tool demo/birch-ledger-historical.json
uv run --no-sync python -m json.tool demo/benchmark-historical.json
```

The Birch Ledger replay retains the fixture digest, canonical snapshot and block
IDs, literal model excerpts, skill versions, and source-export hashes. The 3.1
manual repeat export lacks runtime commit provenance. The 3.2C.3 record
identifies its source commit. Selected findings omit unrelated candidates.
The score replay pins the original dataset digest and all three export digests.
