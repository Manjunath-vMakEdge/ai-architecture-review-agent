# ADR 0001: Modular monolith with ports and adapters

- Status: Accepted
- Date: 2026-12-10

## Context

The project needs separable parsing, retrieval, model, validation, persistence, and UI concerns, but has no evidence that independently deployable services are needed. A portfolio project also benefits from one-command local execution and end-to-end tests.

## Decision

Build a Python modular monolith. Domain and application code depend on typed ports; FastAPI, Streamlit, model providers, ChromaDB, parsers, persistence, and telemetry are adapters. Begin in one deployable API process, with Streamlit as a separate UI process once the API workflow exists.

## Consequences

- Local development, transactions, debugging, and deployment remain simple.
- Boundaries can be tested and later extracted if measurements justify it.
- Module discipline must be enforced in reviews because process boundaries do not enforce it.
- Components cannot scale or release independently at first.

## Alternatives considered

- Microservices: rejected initially due to operational, consistency, and observability overhead without measured scaling needs.
- Single framework-centric package: rejected because it would couple domain behavior to UI/provider choices.
- Serverless functions per skill: deferred; cold starts, orchestration, and state/audit complexity are premature.
