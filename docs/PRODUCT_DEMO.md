# Five-minute portfolio demonstration

Audience: principal AI engineering interview. Start Streamlit on loopback
using the [quick start](../README.md#quick-start). Open the [historical replay](../demo/README.md)
and [model comparison](MODEL_COMPARISON.md) in separate tabs. Use only the
checked-in Birch Ledger fixture. No provider credential is needed.

| Time | Show | Explain |
| --- | --- | --- |
| 0:00–0:45 | Upload [Birch Ledger](../tests/fixtures/security-review-example.md) and extract it. | Architecture review needs traceable evidence. The fictional proposal says its restricted production records and backups are unencrypted and omits key ownership. |
| 0:45–1:30 | Expand a normalized source block and the selected standards. Point out the locator and SYN-DP-001's applicability, requirement and scratch exception. | Immutable snapshots and whole-policy chunks preserve context. Review uses BM25 plus deterministic mandatory-policy coverage. Optional semantic retrieval lives in the separate standards CLI. |
| 1:30–2:20 | Run **Mock · no analysis**, then switch to the archived JSON. Show candidate classification, severity, exact evidence and locator. | Mock proves the offline pipeline and yields zero findings. The separately labeled historical run detected a high encryption violation and a medium documentation gap. |
| 2:20–3:20 | Show the failed historical smoke. Compare the two evidence roles and the original versus final classification. | Strict output and reference resolution both succeeded. The same excerpt was assigned opposing roles, and the application downgraded the finding. The later rule flags exact duplication and can retain an unresolved proposal for a human. |
| 3:20–4:20 | Show the three-run scorecard. | V4 mini matched 3/10 gold findings, full GPT-5.4 matched 9/10 and recovered four high-severity cases. Precision was 21.4% for full GPT-5.4, median latency 17.650 s and estimated cost $0.45513250 for 16 runs. The v1 baseline was historical. |
| 4:20–5:00 | Close on the trust-boundary diagram and limitations. | Direct REST keeps provider behavior explicit. Human adjudication remains pending. Live production review and held-out evaluation are on hold. Before multi-user use, address authorization, isolation, quotas and auditability. |

Use the [architecture diagrams](ARCHITECTURE.md) to discuss boundaries and the
[adjudication rubric](MODEL_COMPARISON.md#requirement-level-rubric-for-independent-review)
to explain why exact source matching does not certify semantic correctness.
