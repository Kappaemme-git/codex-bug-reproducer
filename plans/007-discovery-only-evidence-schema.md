# Plan 007: Discovery-only evidence schema + helper path

> **Drift check**: `git diff --stat 52a7a22..HEAD -- bug-reproducer/scripts/generate_report.py bug-reproducer/references/report-schema.md`

## Status

- **Priority**: P2
- **Effort**: M
- **Risk**: LOW
- **Depends on**: 001
- **Category**: tech-debt
- **Planned at**: commit `52a7a22`, 2026-07-15

## Why this matters

`hunt-and-prove` / `reproduce-only` often end at `REPRODUCED`, `NO_BUG_PROVEN`, or `NOT_REPRODUCED` **without** a fix. Today only `compare_evidence.py` emits a full evidence object, and it is built for red→green. Agents must hand-author JSON for discovery-only reports, which is error-prone.

## Current state

- `compare_evidence.py` always embeds `before`/`after` captures and statuses like FIX_*
- `generate_report.py` accepts any evidence dict with `status`/`reason` and optional before/after
- `references/report-schema.md` documents **context** JSON, not a minimal evidence object for discovery-only

## Scope

**In scope**:
- `bug-reproducer/references/report-schema.md` — document minimal evidence JSON for non-fix statuses
- `bug-reproducer/scripts/generate_report.py` — ensure `REPRODUCED` / `NO_BUG_PROVEN` headlines work (already partly in STATUS_META)
- Optional small CLI or mode: `python3 scripts/write_evidence.py --status REPRODUCED --reason "..." --output evidence.json`  
  Prefer extending compare or a tiny `write_status_evidence.py` if clean

**Out of scope**: changing approval gates; inventing new status labels beyond existing SKILL list

## Steps

### Step 1: Document minimal evidence object

In `report-schema.md` add:

```json
{
  "schema_version": 1,
  "status": "REPRODUCED",
  "reason": "Focused test failed for the predicted off-by-one.",
  "reproduction": "confirmed",
  "full_suite": "not-run",
  "same_command": true,
  "before": { "...capture fields..." },
  "after": {}
}
```

And for `NO_BUG_PROVEN` with empty before/after.

### Step 2: Helper script (recommended)

Add `bug-reproducer/scripts/write_status_evidence.py`:

- Args: `--status` (choices from STATUS list), `--reason`, `--output`, optional `--before` capture path
- Writes schema_version 1 JSON

### Step 3: Tests

- `build_report` with REPRODUCED + empty after still renders
- write_status_evidence round-trip if added

### Step 4: SKILL.md one paragraph under Create the native report for discovery-only path

### Step 5: Mark DONE

## Done criteria

- [ ] Schema docs include discovery-only evidence
- [ ] Agents can produce valid report without inventing fields
- [ ] tests pass
- [ ] plans/README.md 007 → DONE

## STOP conditions

- STATUS_META missing a SKILL label — add it to generate_report in this plan only if SKILL already defines it.
