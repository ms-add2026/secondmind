# ADR-005: SQLite for Demo Prototype

**Date:** 2024-11-20  
**Status:** Deployed  
**Decision:** Use SQLite + FTS5 for the Kiroween 2026 Frankenstein hackathon demo.

## Context
ADR-002 selected PostgreSQL. However, for the hackathon demo, we need zero-dependency setup and fast local iteration. SQLite FTS5 provides full-text search, and the dataset is small.

## Decision
We will use SQLite with FTS5 for the demo. We will abstract the database layer behind SQLAlchemy so we can swap to PostgreSQL post-hackathon.

## Consequences
- Zero Docker dependencies.
- Simple `.db` file for version control and sharing.
- Limited concurrency; not suitable for production scale.
- FTS5 keyword search is competitive for small corpora.

## Migration Path
Post-hackathon, we will switch to PostgreSQL by updating `DATABASE_URL` and running Alembic migrations. The ORM layer remains unchanged.
