# Incident Report: INC-002 – Accidental Brain Deletion in Staging

**Date:** 2024-10-02  
**Severity:** P1  
**Status:** Resolved  
**Reporter:** Carol Okonkwo

## Summary
The `engineering-team` brain was accidentally deleted by a misconfigured automation script in staging, causing a loss of 3,200 chunks and 48 documents.

## Timeline
- 14:00 – Automation script runs brain cleanup for brains prefixed with `test-`.
- 14:01 – Script matches `engineering-team` due to a regex bug (`.*test.*` instead of `^test-`).
- 14:05 – Carol discovers brain is missing.
- 14:30 – Recovery from daily backup. All data restored.

## Root Cause
Regex pattern was too broad. The script matched any brain whose name contained the substring "test".

## Fix
1. Changed cleanup regex to `^test-` (prefix match only).
2. Added a soft-delete flag to brains: brains are archived for 30 days before permanent deletion.
3. Added a confirmation step requiring a matching brain_id in delete automation.

## Lessons Learned
Deletion must be hard to do accidentally. Soft-delete with recovery window is non-negotiable.
