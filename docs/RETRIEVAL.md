# Standards corpus and retrieval

Milestone 2 ships a local search CLI and a provider-independent retrieval service. Alder Point is fictional. Its 33 independently written policies cover security, identity, networking, data protection, applications, reliability, operations, delivery, cloud, and responsible AI. The reviewed JSON Lines file inside the Python package is authoritative. Keep its raw bytes under source control.

## Search offline

```bash
uv sync --locked
uv run aara-standards search "oldest message age and queue lag" \
  --domain operations --requirement-type mandatory --policy-version 1.0.0 \
  --tag production --top-k 3
```

The result includes the corpus fingerprint, ranked chunks, original policy fields, source name, inclusive line locator, snapshot ID, block ID, and checksums. For example, this search returns `SYN-OPS-002` from line 22 of `alder-point-v1.jsonl`. Within domain and requirement-type filters, listed values are alternatives. Across fields, all configured constraints must match. Every supplied applicability tag must be present. Tags help find policy candidates. Reviewers still determine applicability from policy conditions, exceptions, effective date and architecture context. The corpus ships one version of each policy. A version filter is exact, and the service does not select policies by effective date.

## Source and chunk identity

Schema validation checks record shape, IDs, versions, effective dates, enums, tags and bounded, nonempty text. Duplicate ID/version pairs fail ingestion. Each nonempty source line becomes one immutable snapshot block with its original one-based line number. The raw byte SHA-256 identifies the corpus revision. Normalization trims boundary whitespace, uses NFC, and preserves original numeric line positions. Source block checksums cover normalized source JSONL text.

One chunk contains the whole policy. The rendered search content groups the requirement with applicability, exceptions and severity guidance. Its SHA-256 is separate from the source block checksum. Chunk IDs incorporate snapshot ID, block ID, strategy version and rendered content hash. Set `--max-chunk-chars` to change the length budget. Over-budget policies fail the build so a condition or exception cannot be silently dropped. A change anywhere in the source file changes its snapshot ID, which deliberately invalidates all snapshot-scoped references for that revision.

`RetrievalService.search_block` accepts an existing ingestion snapshot and a member block ID. It preserves that block's original checksum and locator and returns the snapshot's extraction warnings. A member check ties the query to the supplied snapshot. Callers should pass snapshots from trusted application ingestion and retain the original snapshot for later citation validation.

## Ranking

- **Lexical** uses [BM25](https://www.ccs.neu.edu/home/vip/teach/IRcourse/IR_surveys/robertson_foundations.pdf) with k1=1.2 and b=0.75. It uses corpus-global term statistics and filters eligible candidates before scoring. Tokenization uses Unicode NFKC, case folding and alphanumeric words, with neither stemming nor stop-word removal. Queries without a term overlap produce no lexical hits.
- **Semantic** uses cosine similarity from the local Chroma adapter. It requests all eligible IDs for this small corpus, then sorts by descending score and chunk ID before applying candidate depth. Chroma's HNSW backend is approximate. The adapter does not provide a minimum relevance threshold.
- **Hybrid** uses equal-weight [Reciprocal Rank Fusion](https://cormack.uwaterloo.ca/cormack/cormacksigir09-rrf.pdf), summing `1/(rrf_k + rank)` across lists in which the chunk appeared. RRF combines BM25 and cosine without calibrating incompatible score scales, at the cost of discarding the magnitude of the source scores. Default `rrf_k` is 60. The two lists use a depth of at least `max(top_k, candidate_k)`, with defaults of 5 and 20 respectively. Final ties break by standard ID, version, then chunk ID. Final scores are mode-specific and should not be compared across modes.

The application filters against the canonical corpus before calling either backend, checks returned IDs, then resolves evidence from the same corpus. Chroma stores only IDs and vectors. Retrieved policy text and uploaded architecture text remain untrusted evidence.

## Enable semantic or hybrid search

Install the optional dependency and supply an already installed local embedding model. Configure the actual model tag, immutable revision or digest, and vector dimensions used by the operator.

```bash
uv sync --locked --extra semantic
embedding_args=(
  --embedding-provider ollama --embedding-endpoint http://127.0.0.1:11434
  --embedding-model "$AARA_EMBEDDING_MODEL"
  --embedding-revision "$AARA_EMBEDDING_REVISION"
  --embedding-dimensions "$AARA_EMBEDDING_DIMENSIONS"
)
uv run --extra semantic aara-standards rebuild "${embedding_args[@]}"
uv run --extra semantic aara-standards search "restore backed-up data" \
  --mode hybrid "${embedding_args[@]}"
```

The [Ollama adapter](https://docs.ollama.com/api/embed) accepts a literal HTTP loopback address, disables redirects and environment proxy configuration, and sends bounded batches with truncation disabled. The operator supplies the installed model revision. The adapter does not independently attest model weights or control upstream behavior of the local server. Use an offline Ollama deployment with an installed local model for a no-egress semantic run. Default lexical search makes no network requests, and the program performs no model downloads.

## Index lifecycle

The manifest pins raw corpus fingerprint, parser and normalization versions, chunking configuration, canonical chunk fingerprint, embedding provider/model/revision and dimensions, vector-engine version and index schema. A rebuild writes a fresh Chroma collection and publishes a manifest-bearing pointer via atomic file replacement after insertion. An interrupted rebuild leaves the earlier publication available. Opening checks manifest equality and the complete chunk ID inventory. Inputs such as corpus changes, embedding revisions and dimensions require a compatible rebuild. Previous generations remain available for active readers and accumulate on disk. Use a dedicated local directory and retire old generations with the process stopped. The index is disposable, and its integrity assumes a trusted local filesystem. Embedding vectors are not independently attestable from the manifest.

[ChromaDB](https://github.com/chroma-core/chroma) is Apache-2.0 and provides embedded persistent vector search with cosine and ID filtering. The locked optional build adds 47 resolved packages here, including native wheels and ONNX Runtime despite explicit embeddings. SQLite, native platform support, local disk and dependency scanning are operational considerations. Chroma telemetry and its default embedding function are disabled. A small exact cosine implementation would have fewer dependencies and fully deterministic distances at this corpus size. The Chroma adapter demonstrates a replaceable persistent index. This milestone establishes no production scale, isolation or availability properties.

## Evaluation

```bash
uv run aara-standards evaluate --gold tests/fixtures/retrieval-gold-v1.json --top-k 5
```

For semantic and hybrid comparisons, repeat with the same gold file, mode, and embedding arguments after rebuilding. The command emits macro recall@k, truncated MRR@k, ranking parameters, corpus fingerprint and gold-file SHA-256. Include a model manifest when reporting semantic and hybrid runs.

On December 10, 2026, BM25 returned recall@5 and MRR@5 of **1.00** on the 12 hand-labeled synthetic queries in `retrieval-gold-v1.json`, using Python 3.12.11 on macOS and the packaged v1 corpus. This is a small, corpus-aware development set with strong vocabulary overlap. It does not estimate production relevance. Deterministic fixture vectors verify hybrid fusion and the Chroma lifecycle. Semantic quality and the relative ranking quality of hybrid remain unmeasured without an installed embedding model.
