# Runbook: Upgrading the Embedding Model

**Version:** 1.1 (updated 2024-09-18, supersedes 1.0)  
**Owner:** Bob Martinez  
**Status:** Approved

## When to Use This Runbook
When switching to a new embedding model that changes vector dimensionality or the semantic space.

## Prerequisites
1. New model is available in Ollama: `ollama pull <model-name>`.
2. A verified backup of the current brain database exists.
3. All in-flight ingestion jobs are drained.

## Steps

### 1. Update configuration
Set `OLLAMA_EMBED_MODEL=<new-model>` and `EMBEDDING_DIM=<new-dim>` in `.env`.

### 2. Re-embed all chunks in the brain
Run the re-embedding script:
```bash
python -m backend.tools.reembed --brain-id <brain_id>
```

### 3. Validate
Run retrieval spot-checks on known queries. Compare results with pre-upgrade expected answers.

### 4. Update brain metadata
Record the new model name on the brain record for future reference.

## Rollback
If quality degrades, restore from backup and revert `.env` changes.

## Notes from INC-001
Do NOT deploy an embedding model upgrade to a brain that still has chunks from the old model.  
Always re-embed all chunks atomically before serving queries.
