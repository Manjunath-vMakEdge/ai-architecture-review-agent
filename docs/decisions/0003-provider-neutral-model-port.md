# ADR 0003: Provider-neutral model port with LiteLLM adapters

- Status: Accepted
- Date: 2026-12-10

## Context

The application must support OpenAI, Anthropic, and Amazon Bedrock while keeping tests offline and model selection configurable. Provider SDKs differ in structured output, errors, usage reporting, identifiers, and content handling.

## Decision

Application code depends on a narrow provider-neutral model port. Use a deterministic mock/replay adapter by default. Implement explicit provider adapters, using LiteLLM to normalize transport where it adds value while retaining provider-specific capability checks, metadata, and error mapping. Provider and model identifiers are runtime configuration.

## Consequences

- Domain and skills can be tested without credentials or paid calls.
- Providers can be compared on the same contracts and dataset.
- The adapter layer adds code and must not pretend all providers behave identically.
- LiteLLM becomes an integration dependency, not the domain abstraction.

## Alternatives considered

- Direct SDK calls from skills: rejected due to coupling and inconsistent behavior.
- LiteLLM types throughout the application: rejected because a transport library would become the domain contract.
- One provider only: rejected because multi-provider integration is an explicit product goal.

## Shipping status

The provider-neutral port remains in force. [ADR 0008](0008-security-candidate-boundary.md)
records the direct OpenAI Responses REST implementation for v0.1.0. LiteLLM
and further provider adapters remain deferred. The offline replay is a static
demonstration outside the model port.
