# ADR 0002: Deterministic skill orchestration before agents

- Status: Accepted
- Date: 2026-12-10

## Context

Reviews require six known skill domains, traceability, bounded spend, reproducibility, and clear failure states. An autonomous planner could select tools dynamically but introduces variable paths and broader prompt-injection exposure.

## Decision

Use an application-controlled pipeline that selects enabled skills from configuration, executes them in a defined order (with bounded concurrency later), validates each result, and deterministically aggregates findings. Models generate candidate structured findings inside a skill; they do not choose tools, policies, permissions, or workflow state.

## Consequences

- Execution paths, costs, permissions, and tests are easier to reason about.
- Partial failures and per-skill metrics are explicit.
- Adding a skill requires code/configuration rather than model discovery.
- The system is less adaptive to unexpected document types.

## Alternatives considered

- General agent framework: deferred until an evaluation demonstrates a quality/productivity benefit that exceeds reliability and security costs.
- One monolithic prompt: rejected because it weakens skill isolation, retrieval focus, testability, and failure diagnosis.
