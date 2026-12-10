# ADR 0008 — Security candidate generation and evidence validation

- Status: Accepted for Milestone 3
- Date: 2026-12-10

Package each application review skill as reviewed metadata and model instructions with a versioned typed candidate contract. Keep representative examples in the skill package and evaluation scenarios in a distinct dataset.

The model returns only candidate claims and references. The application owns review identity, lifecycle, policy facts, citation checks, deduplication and final result assembly. Exact source checks are deterministic. Semantic support, applicability and exception decisions remain with the human reviewer. An automated verifier could improve triage but adds another probabilistic judgment and requires measured validation.

Use direct OpenAI Responses REST with a strict JSON schema and independent validation. Keep provider-specific transport behind the model port. A future second provider will give better evidence about SDK and LiteLLM tradeoffs. Use BM25 and deterministic mandatory-domain coverage in the first skill. Revisit optional semantic retrieval for review after measuring benefit.
