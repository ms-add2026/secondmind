# Incident Report: INC-001 – Embedding Dimension Mismatch

**Date:** 2024-09-14  
**Severity:** P2  
**Status:** Resolved  
**Reporter:** Alice Chen  
**Responders:** Bob Martinez, Carol Okonkwo

## Summary
Retrieval quality degraded to near-random on 2024-09-14. Similarity scores collapsed to ~0.5 for all queries regardless of relevance.

## Timeline
- 09:00 – Bob deployed embedding model upgrade from `all-minilm-l6-v2` (384 dims) to `nomic-embed-text` (768 dims).
- 09:45 – Alice notices all search results are irrelevant and reports the issue.
- 10:00 – Investigation identifies that old 384-dim embeddings are still in the database.
- 10:30 – Decision: re-embed all chunks using the new model, then delete old embeddings.
- 12:00 – Re-embedding complete. Quality restored.

## Root Cause
No dimension validation was performed when switching embedding models. Old vectors stored as float32 bytes were interpreted as 768-dim instead of 384-dim, producing garbage cosine similarities.

## Fix
1. Added `EMBEDDING_DIM` to environment configuration.
2. Added an assertion in the ingest pipeline to validate vector dimension before storage.
3. Added a migration guard: refuse to mix embedding models in a single brain.

## Action Items
- [ ] (Bob) Write a dimension validation test.
- [ ] (Carol) Add embedding model metadata to each brain record.

## Lessons Learned
Embedding model changes are breaking changes. Treat the embedding model name as part of the brain schema.
