# ADR-002: Database Choice – PostgreSQL vs SQLite

**Date:** 2024-04-01  
**Status:** Superseded (see ADR-005)  
**Decision:** We will use PostgreSQL as the primary database.

## Context
We evaluated PostgreSQL, MySQL, and SQLite. PostgreSQL offers advanced features (JSONB, full-text search, GIS), excellent concurrency, and a strong ecosystem.

## Decision
PostgreSQL 15 will be the primary database. We will use connection pooling (PgBouncer) for production deployments.

## Consequences
- Requires Docker or native installation for local development.
- Mature tooling and monitoring.
- Higher operational complexity than SQLite.

## Note
This decision was later revisited in ADR-005 for the demo prototype.
