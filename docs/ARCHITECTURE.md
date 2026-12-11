# Architecture

The experimental release is a local Python modular monolith. FastAPI and
Streamlit invoke the same typed application services. Streamlit calls them
in-process. The current security review is synchronous and stateless outside
Streamlit session state. Human assessment takes place outside the automated
pipeline. [Security review contract](SECURITY_REVIEW.md)

## System context and trust boundaries

```mermaid
flowchart LR
    Person[Human reviewer] -->|Synthetic upload| UI
    Person -->|Synthetic multipart request| API
    subgraph Local[Local process boundary, loopback only]
        UI[Streamlit] --> App[Shared application services]
        API[FastAPI] --> App
        Corpus[Versioned synthetic corpus] -->|Untrusted evidence| App
        App --> Result[Source-linked result]
        Offline[Static historical replay]
    end
    Person --> Offline
    App -->|Explicit configuration and request consent| Provider[External OpenAI Responses API]
    Provider -->|Untrusted structured response| App
    Result --> Person
```

The model receives selected synthetic evidence only when an operator explicitly
configures a provider and the requester consents. The local API lacks
production-grade authentication, authorization, quotas and tenant isolation.
Parser subprocesses share the host's OS privileges. [Threat model](THREAT_MODEL.md)

## Ingestion and normalization

```mermaid
flowchart LR
    Upload[PDF, DOCX or Markdown bytes] --> Limits[Format and size limits]
    Limits --> Service[Ingestion service]
    Service -->|Allowlisted format and bounded bytes| Worker[Parser subprocess]
    Worker -->|Text, structure, locators and warnings| Service
    Service --> Snapshot[Immutable snapshot with versioned block IDs and checksums]
    Snapshot --> Preview[Preview blocks and extraction coverage]
    Snapshot --> Security[Prepare security review]
```

Page, paragraph, line and table locators survive normalization where supported.
PDF extraction uses the text layer. [Extraction coverage](INGESTION.md)

## Retrieval and security orchestration

```mermaid
flowchart LR
    Blocks[Snapshot blocks] --> Query[Bounded query text]
    KB[Alder Point synthetic standards] --> Whole[Whole-policy chunks]
    Query --> BM25[BM25 with domain filters]
    Whole --> BM25
    Whole --> Coverage[Mandatory-domain coverage]
    BM25 --> Pack[Deterministic evidence packing]
    Coverage --> Pack
    Blocks --> Pack
    Overlay[Version-pinned requirement overlay] --> Pack
    Pack --> Skill[Security skill 4.0.0]
    Whole --> CLI[Standards CLI]
    CLI --> Optional[Optional ChromaDB cosine and RRF]
```

Policies keep applicability, obligation, exception and severity guidance
together. Selection assists review and does not prove applicability. Optional
semantic and hybrid retrieval are implemented in the CLI. The security skill
uses lexical retrieval with bounded coverage. [Retrieval design](RETRIEVAL.md)

## Model provider abstraction

```mermaid
flowchart LR
    Skill[Security review service] --> Port[Provider-neutral ReviewModel port]
    Port --> Mock[Offline default mock, no AI analysis]
    Port --> REST[Explicit OpenAI adapter, HTTPX direct REST]
    Developer[Versioned developer instructions] --> REST
    Evidence[Delimited untrusted evidence] --> REST
    Consent[Enabled provider and explicit consent] --> REST
    REST -->|Strict schema v4 and bounded request| API[OpenAI Responses without tools]
    Port -.-> Later[Deferred Anthropic and Amazon Bedrock adapters]
```

Direct REST keeps the one implemented provider's refusal, output limits and
usage mapping explicit. LiteLLM remains a future transport option. The
package has no LiteLLM dependency. Curated replay is a static demo artifact
outside the port. [Provider ADR](decisions/0003-provider-neutral-model-port.md)
· [Current REST integration ADR](decisions/0008-security-candidate-boundary.md)

## Constrained references and canonical citations

```mermaid
flowchart LR
    Context[Bounded blocks, policies and requirement IDs] --> Registry[Build per-request handles]
    Registry --> Schema[Bind handle enums per wire field]
    Schema --> Model[Strict structured candidate response]
    Model --> Parse[Parse and resolve against this request]
    Parse -->|Resolved| Canonical[Verify snapshot, block, version, exact excerpt and obligation alignment]
    Parse -->|Failed| Reject[Sanitized ordinal and failure stage]
    Canonical -->|Failed| Reject
    Canonical -->|Passed| Roles[Evidence-role and disposition checks]
```

Handle selection reduces identifier-copying errors. Canonical checks still gate
the claim. They establish source integrity and leave semantic judgment to a
reviewer. [Constrained reference ADR](decisions/0012-constrain-reference-selection.md)

## Evidence roles and application disposition

```mermaid
flowchart TD
    Valid[Source-valid candidate] --> Compare[Compare supporting and contrary canonical excerpts]
    Compare --> Rule[Apply applicability, control state and exception rules]
    Compare --> Role[Record exact opposing-role overlap independently]
    Role --> Rule
    Rule --> Unresolved[Otherwise eligible PV with only duplicate-role evidence stays visible as unresolved]
    Rule --> Clarify[Distinct contrary evidence or unresolved assessments can require clarification]
    Rule --> Suppress[Rules can suppress inapplicable, satisfied or duplicate claims]
    Rule --> Retain[Retain other eligible candidates for human review]
    Unresolved --> Report[Report original proposal, disposition and diagnostics]
    Clarify --> Report
    Retain --> Report
    Suppress --> Report
```

Role checking preserves both model assignments. It cannot establish fact
entailment or identify which role is correct. Distinct excerpts in one block can
genuinely conflict. [Evaluated role behavior](COMPARATIVE_EVALUATION.md)

## Evaluation and benchmarking

```mermaid
flowchart LR
    Input[Frozen synthetic scenarios] --> Prep[Prepare input and verify source and runtime]
    Prep --> Execution[One consented call per eligible scenario]
    Prep --> Ineligible[Record ineligible scenario without a call]
    Execution --> Export[Separate export with all observable outcomes, usage and latency]
    Ineligible --> Export
    Labels[Offline frozen labels] --> Score[Historical automated matcher]
    Export --> Score
    Export --> Blind[Randomized A/B requirement-level review packet]
    Blind -.-> Human[Independent adjudication pending]
    Score --> Docs[Versioned reports and curated offline replay]
```

Strict schema, reference validity, disposition and semantic correctness are
distinct metrics. A legacy parent-policy match may credit a different obligation.
One response per scenario cannot establish reliability. [Three-run comparison](MODEL_COMPARISON.md)

## Implemented and deferred

| Implemented locally | Deferred |
| --- | --- |
| Typed parser, retrieval and review ports with deterministic orchestration | Multi-skill, asynchronous, or autonomous review |
| Source-addressable evidence, source checks and candidate disposition diagnostics | Independently verified semantic support and held-out evaluation |
| Mock and opt-in OpenAI adapter | Other providers, possible shared transport and controlled production live review |
| Local metadata and export, versioned evaluation reports | Durable reviewer feedback, tenant controls, shared quotas and production audit |
| Local API container and CI configuration | AWS deployment and shared runtime |

A modular monolith keeps the pipeline debuggable and its failure stages
observable. The tradeoffs are synchronous latency, application-owned provider
contract tests and explicit work before supporting multi-user operation.
[Decision records](decisions/README.md)
