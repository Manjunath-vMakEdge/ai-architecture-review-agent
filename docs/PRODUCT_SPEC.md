# Product specification

## 1. Product statement

AI Architecture Review Agent is a decision-support application that helps enterprise architects review architecture documents against a versioned, synthetic set of organizational standards. It produces traceable findings with architecture evidence, policy evidence, classification, severity, explanation, and remediation guidance for a human reviewer to accept, amend, or reject.

It is not an autonomous approval authority, compliance certification service, or substitute for accountable architecture governance.

## 2. Users and jobs

### Primary user: enterprise architect

- Upload a proposed architecture and obtain a consistent first-pass review.
- Trace every finding back to both the proposal and the applicable standard.
- Separate demonstrable violations from unanswered questions and optional advice.
- Edit and disposition findings, then export or share the reviewed result.

### Secondary user: architecture standards owner

- Maintain a synthetic standards corpus with stable IDs, versions, applicability, and effective dates.
- Understand which standards create false positives, ambiguity, or reviewer disagreement.

### Secondary user: AI/platform engineer

- Configure model providers without changing application logic.
- Compare quality, latency, and cost on a fixed evaluation set.
- Diagnose failures without exposing document content or secrets in telemetry.

## 3. In scope

- PDF, DOCX, and Markdown ingestion with type/size validation.
- Text and structural extraction with stable source locators.
- Synthetic organizational standards ingestion, versioning, chunking, and retrieval.
- Security, identity, networking, reliability, operational-readiness, and cost review skills.
- Structured findings and deterministic schema/citation validation.
- Three evidence classes: `verified_violation`, `missing_information`, and `advisory`.
- Human disposition and feedback history.
- Configurable OpenAI Responses REST is implemented. Anthropic, Amazon Bedrock and optional shared transport remain future work.
- Accuracy, retrieval, citation, latency, token/cost, and review-productivity measurement.
- Local Docker execution and CI; AWS deployment is a later phase.

## 4. Out of scope for the initial product

- Production customer data or real proprietary standards.
- Automatic architecture approval, denial, or enforcement.
- Executing code, macros, URLs, or instructions embedded in uploaded files.
- General-purpose autonomous agents or unrestricted tool use.
- OCR for scanned documents in the first ingestion milestone.
- Fine-tuning, online learning from user feedback, or automatic policy changes.
- Enterprise SSO, multi-tenancy, and production AWS infrastructure before the local quality bar is met.

## 5. Principal workflow

1. A reviewer uploads a synthetic architecture document.
2. The system validates the file and extracts normalized, source-addressable blocks.
3. The reviewer confirms the extraction or sees explicit parser warnings.
4. The orchestrator selects the configured review skills in a deterministic order.
5. Each skill retrieves applicable standards and receives only its scoped evidence.
6. A configured model proposes structured candidate findings.
7. Deterministic validators reject malformed output and unresolved citations, deduplicate candidates, and classify evidence sufficiency.
8. The UI displays findings and evidence side-by-side.
9. The reviewer accepts, edits, rejects, or requests follow-up information and records a reason.
10. The system stores an audit record and aggregated, non-fabricated metrics.

## 6. Finding contract

Each finding will include:

| Field | Purpose |
| --- | --- |
| `finding_id` | Stable identifier within a review |
| `skill` / `skill_version` | Provenance of analysis |
| `kind` | Verified violation, missing information, or advisory |
| `severity` | Impact rating using a documented rubric |
| `standard_id` / version | Applicable policy identity |
| Architecture evidence | Resolvable source ID, locator, and bounded excerpt |
| Policy evidence | Resolvable standard source ID, locator, and bounded excerpt |
| Explanation | Why the evidence supports the classification |
| Recommendation | Specific, actionable remediation or information request |
| Validation state | Schema, citation, and entailment checks performed |
| Human disposition | Accepted, edited, rejected, deferred, and reason |

A `verified_violation` requires resolved architecture and policy evidence. Absence or ambiguity in the proposal becomes `missing_information`, not a violation. Guidance that is not mandated by a standard becomes `advisory`.

## 7. Functional requirements

### Ingestion and retrieval

- Reject unsupported extensions, mismatched content types, password-protected files, macros, and configured size/page limits.
- Preserve headings, paragraphs, tables where feasible, pages, and line ranges without executing active content.
- Store source checksums and parser versions so derived content is reproducible.
- Return standards with stable IDs, corpus version, similarity scores, and applicability metadata.

### Analysis and validation

- Run only explicitly enabled skills and models.
- Treat all document and retrieval content as data, never instructions.
- Validate model output against a strict schema and reject unknown fields.
- Resolve citations against the exact input snapshot and verify excerpt fidelity.
- Record partial failures per skill; do not silently produce a complete status.

### Human review

- Display proposal and policy evidence near each claim.
- Preserve original output separately from human edits.
- Record actor, timestamp, disposition, and optional reason.
- Make uncertainty, missing evidence, model identity, and validation failures visible.

## 8. Non-functional requirements and initial targets

These are design targets, not measured results.

| Quality attribute | Initial target / constraint |
| --- | --- |
| Reproducibility | Version document snapshot, corpus, skills, prompts, schemas, configuration, and models |
| Availability | Local single-process development first; production SLO deferred until measured |
| Security | Synthetic data only; least privilege; no active-content execution; secrets outside source control |
| Privacy | Content omitted from default logs; explicit retention/deletion controls before production data |
| Latency | Capture stage-level p50/p95; set a target only after baseline measurement |
| Cost | Per-review token and estimated provider cost captured; configurable budget limit before external rollout |
| Accessibility | Keyboard-usable review flow and meaningful labels; formal audit later |
| Portability | Provider-neutral domain contracts and containerized API |

## 9. Success measures

No baseline exists yet. The evaluation milestone will define and measure:

- Finding precision, recall, and F1 by class and skill on a versioned synthetic gold set.
- Citation resolution rate and citation-support rate.
- Retrieval recall@k and mean reciprocal rank for known applicable standards.
- Schema-valid response rate and skill completion rate.
- End-to-end and stage-level latency, token use, and estimated cost.
- Reviewer time per document, acceptance/edit/rejection rates, and time-to-disposition.
- Inter-reviewer agreement on a calibrated subset.

Model/provider comparisons must use the same dataset and configuration and report uncertainty and sample size. Results are artifacts, not marketing claims.

## 10. Current release

The Milestone 1 release supports stateless synthetic document preview by API and Streamlit. Reviewers can inspect source-addressable blocks and warnings, including pages that have no extractable text. PDF supports text-layer extraction by page, DOCX supports main-body paragraphs and tables, and Markdown supports source lines, headings and tables. See the [ingestion design](INGESTION.md) for exact coverage and limits.

Milestone 2 adds local standards search and evaluation through a CLI and application service. Each result points to the pinned policy snapshot and includes the complete policy context. A ranking score or matching metadata filter indicates retrieval relevance. A reviewer still determines applicability. [Retrieval guide](RETRIEVAL.md)

Milestone 3 adds security review, model selection, selected policy preview, source-checked candidate findings, and JSON and Markdown export. Potential violations require human semantic assessment before they can be treated as verified. [Security review workflow](SECURITY_REVIEW.md)

## 11. Open product decisions

- What severity rubric and escalation thresholds best fit the synthetic organization?
- Should a single review permit multiple model configurations for comparison, or only evaluation runs?
- What evidence-support check is sufficient before a finding can be labeled verified?
- Which feedback reasons are required to diagnose false positives without burdening reviewers?
- What retention and export behavior is appropriate before any non-synthetic pilot?
