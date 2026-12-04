# ADR-001: Architecture Decision – Monolith vs Microservices

**Date:** 2024-03-15  
**Status:** Approved  
**Decision:** We will build the initial version as a modular monolith.

## Context
The team debated whether to adopt a microservices architecture or start with a monolith. Both approaches have tradeoffs. Microservices promise independent scaling, but add complexity. A monolith simplifies deployment and local development.

## Decision
We will begin with a modular monolith architecture and extract services only when bottlenecks emerge. The codebase will be organised into modules with clear boundaries to enable future extraction.

## Consequences
- Faster time-to-market.
- Simplified deployment and debugging.
- Risk: If we do not enforce module boundaries, the monolith may become tightly coupled.
- Future extraction requires refactoring but remains feasible.

## References
- Martin Fowler, "Monolith First"
- Sam Newman, "Building Microservices"
