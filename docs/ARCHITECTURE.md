# Architecture

The OpenAI adapter uses the [review-scoped reference registry](decisions/0011-review-scoped-reference-handles.md) to translate v3 wire references to canonical citations before the existing claim gate.

## Context and architectural style

The proposed application is a modular monolith with ports and adapters. FastAPI and Streamlit are delivery mechanisms; Pydantic domain contracts and deterministic application services define behavior; parsing, retrieval, model, persistence, and telemetry implementations sit behind explicit ports.

This keeps local development and debugging simple while preserving seams for model providers and a later AWS deployment. It is deliberately not a microservice system and not an autonomous-agent platform.

## Proposed component view

```mermaid
flowchart LR
    U[Human reviewer] --> UI[Streamlit review UI]
    U --> API[FastAPI API]
    UI --> API

    subgraph App[Modular application]
        API --> ING[Ingestion service]
        ING --> EXT[PDF / DOCX / Markdown parsers]
        ING --> SRC[(Source-addressable document store)]
        API --> ORCH[Deterministic review orchestrator]
        ORCH --> REG[Skill registry]
        REG --> SK[Security · Identity · Network<br/>Reliability · Operations · Cost]
        SK --> RET[Standards retriever port]
        RET --> VDB[(ChromaDB synthetic standards index)]
        SK --> MP[Model execution port]
        MP --> MM[Mock adapter]
        MP --> LL[LiteLLM provider adapters]
        LL --> OAI[OpenAI]
        LL --> ANT[Anthropic]
        LL --> BR[Amazon Bedrock]
        ORCH --> VAL[Schema + citation + evidence validators]
        VAL --> REV[(Reviews and feedback store)]
        API --> REV
        ORCH --> OBS[Metrics / traces / audit events]
    end

    KB[Synthetic, versioned standards] --> VDB
    REV --> UI
    OBS --> OT[OpenTelemetry-compatible backend]
```

Dashed future deployment concerns are intentionally omitted: the first implementation remains local and process-local where reasonable. AWS CDK will map these logical boundaries to managed services only after workload and control requirements are measured.

## Runtime review sequence

1. Ingestion validates the file envelope before format-specific parsing.
2. A parser emits immutable normalized blocks: `source_id`, document checksum, structural path, page/paragraph/line locator, content, and parser metadata.
3. The orchestrator creates a review manifest pinning document, standards corpus, skills, prompt/schema, model, and configuration versions.
4. For each enabled skill in deterministic order, the retriever applies metadata filters and returns a bounded evidence set.
5. The skill builds separated instruction and evidence messages. Untrusted content is delimited and explicitly denied authority.
6. The model adapter requests strict structured output with timeouts and bounded retries.
7. Validators parse the response, resolve every source reference, compare excerpts to source snapshots, enforce finding-kind rules, and reject unsupported verified violations.
8. The aggregator deduplicates findings while retaining provenance and reports partial skill failures.
9. The reviewer dispositions findings; original model output remains immutable.

## Module boundaries

| Module | Owns | Must not own |
| --- | --- | --- |
| `domain` | Review, finding, evidence, feedback, execution types and invariants | Framework or provider types |
| `application` | Use cases, skill selection, orchestration, validation policy | HTTP/UI concerns or SDK calls |
| `ports` | Protocols for parsing, retrieval, model execution, persistence, telemetry | Implementations |
| `adapters` | PDF/DOCX/Markdown, ChromaDB, LiteLLM/providers, persistence, telemetry | Business classification policy |
| `api` | HTTP validation, authentication hook, error mapping | Review logic |
| `ui` | Human workflow and evidence presentation | Direct model or database access in the target design |

Streamlit invokes the shared application services in-process. A persisted multi-user workflow should have a shared authorization and audit boundary.

## Data and trust boundaries

### Core records

- `DocumentSnapshot`: checksum, media type, size, parser/version, status, normalized blocks.
- `Standard`: stable ID, title, version, effective dates, mandate level, applicability tags, content checksum.
- `ReviewManifest`: immutable versions/configuration used for one run.
- `SkillExecution`: inputs by reference, status, model metadata, timing, usage, validation events.
- `Finding`: candidate output plus resolved evidence and classification.
- `Feedback`: append-only human disposition and reason, separate from original output.

### Trust zones

- **Untrusted:** uploads, extracted text, standards content, metadata, model responses, feedback text.
- **Controlled application policy:** system instructions, skill definitions, validation rules, schemas, allowlists.
- **External:** model provider endpoints and future telemetry backends.
- **Privileged:** credentials, provider configuration, administrative corpus changes.

Untrusted content never becomes executable code, a tool instruction, or a system message. Logs carry IDs, hashes, counts, timing, and error classes by default—not raw document or prompt content.

## Structured output and citation policy

Pydantic validates syntax and field constraints but cannot establish truth. Citation validation is a separate deterministic stage:

1. Source and standard IDs must exist in the pinned snapshots.
2. Locators must resolve to normalized blocks.
3. Excerpts must match normalized source text after documented normalization.
4. A verified violation must include architecture and mandatory-policy evidence.
5. A support/entailment check determines whether evidence actually supports the claim; low-confidence cases are downgraded or routed to human review, never silently accepted.

## Model strategy

The domain uses a provider-neutral `ReviewModel` port. LiteLLM is proposed for normalized transport and usage metadata, with explicit adapters for OpenAI, Anthropic, and Bedrock behavior. Provider and model names are configuration, not code constants. Mock and replay adapters support deterministic tests.

Tradeoff: a common transport reduces duplication, but lowest-common-denominator abstractions can hide provider differences. Adapters therefore expose normalized results while retaining provider/model identity, native request IDs, finish reasons, usage, and mapped error categories.

## Retrieval strategy

Milestone 2 ships a validated 33-policy corpus, whole-policy chunking, a BM25 baseline, and optional Chroma cosine search with RRF fusion. The application filters canonical metadata before ranking and resolves evidence from immutable sources using returned IDs. Chroma is optional and receives only corpus vectors and IDs. Uploaded architecture blocks serve as query context. [Retrieval design and index lifecycle](RETRIEVAL.md)

ChromaDB is appropriate for a local synthetic corpus and portfolio demonstration. Retrieval should combine metadata filtering (domain, applicability, mandate, version) with semantic ranking. A lexical/hybrid option should be evaluated because policy IDs and exact terms often matter more than semantic similarity.

ChromaDB is not assumed to be the production system of record. Source standards remain versioned files initially; the vector index is disposable and reproducible.

## Observability and evaluation

Instrument a review as a trace with spans for parsing, retrieval, each skill/model call, validation, aggregation, and persistence. Record safe attributes: IDs, versions, provider/model, token usage, estimated cost, result counts, retry/error categories, and durations. Never attach raw content by default.

Evaluation is a separate deterministic harness over a versioned synthetic dataset. It must distinguish retrieval failure, model reasoning failure, schema failure, citation failure, and reviewer disagreement.

## Deployment evolution

1. Local processes, filesystem fixtures, ChromaDB persistence, and mock model.
2. Local containers with external providers explicitly enabled.
3. CI evaluation on mock/replay fixtures; credentialed provider tests are opt-in and isolated.
4. AWS reference deployment described in CDK after local controls stabilize. Candidate services may include ECS/Fargate or App Runner, S3, a relational store, Secrets Manager, CloudWatch/OpenTelemetry, and an approved vector option. Service selection remains an ADR pending workload and security requirements.

## Key alternatives and tradeoffs

| Decision | Chosen direction | Alternative | Tradeoff |
| --- | --- | --- | --- |
| System shape | Modular monolith | Microservices | Less independent scaling, much lower initial operational complexity |
| Orchestration | Deterministic pipeline | Agent framework | Less adaptive, but auditable, testable, and bounded |
| Domain validation | Pydantic strict models | Unstructured dictionaries | Some schema evolution work for earlier failure and clearer contracts |
| Model integration | Port + explicit provider adapters, LiteLLM transport | Provider SDKs throughout | Added adapter work avoids provider coupling |
| Local vector search | ChromaDB, rebuildable index | Managed vector database now | Fast local progress; production scale/HA deliberately deferred |
| UI | Streamlit review workbench | React SPA | Faster portfolio iteration; less control over complex UX |
| Calls | Synchronous first, job abstraction later | Queue from day one | Simpler debugging; long-running review needs async evolution |

## Current implementation versus proposal

```mermaid
flowchart LR
    API[FastAPI multipart preview] --> S[Ingestion service]
    UI[Streamlit upload] --> S
    S -->|Bytes and enabled format| W[Bounded parser subprocess]
    W -->|Blocks and warnings| S
    S --> D[Immutable snapshot]
```

Milestone 1 adds an ingestion service, parser port, bounded subprocess adapters and immutable snapshots. FastAPI exposes a multipart preview and the Streamlit workbench uses the same service in process. The returned snapshot carries structured locators and checksums. See the [ingestion design](INGESTION.md) and [snapshot ADR](decisions/0006-immutable-document-snapshots.md).

The legacy mock API remains a foundation check. Milestone 3 introduces versioned security context, explicit review lifecycle and provider-neutral candidate generation. The application validates references and labels retained claims for human semantic review. FastAPI and Streamlit share the same review service. OpenAI requires operator configuration and request consent. [Security review workflow](SECURITY_REVIEW.md)

Milestone 3.2B places a claim consistency gate after exact-reference validation. Candidate assessments and final classification are separate. A pilot requirement overlay augments the selected policies without replacing their versioned retrieval records. The same context budget covers the additional metadata. Evaluation captures source and runtime provenance so future comparisons can identify configuration differences. [Claim consistency ADR](decisions/0009-claim-consistency-and-requirement-identity.md) · [Evaluation provenance ADR](decisions/0010-evaluation-provenance.md)
