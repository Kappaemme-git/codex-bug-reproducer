# Plan 006: Document same-command equality; light normalize helper

> **Drift check**: `git diff --stat 52a7a22..HEAD -- bug-reproducer/scripts/compare_evidence.py bug-reproducer/SKILL.md`

## Status

- **Priority**: P2
- **Effort**: S
- **Risk**: LOW
- **Depends on**: 001
- **Category**: docs / correctness
- **Planned at**: commit `52a7a22`, 2026-07-15

## Why this matters

`compare_evidence` requires **exact argv list equality**. That is correct for true red/green (same test command, code changed). It is a footgun when agents retype slightly different commands (`exit 1` vs `exit 0` in `sh -c`, or path spelling). Operators need explicit guidance; optional normalization of trivial path differences is nice-to-have.

## Current state

```python
if before.get("command") != after.get("command"):
    return "INCONCLUSIVE", "Before and after did not run the exact same targeted command."
```

## Scope

**In scope**:
- `bug-reproducer/SKILL.md` — prove red-to-green section: “reuse the exact same argv; do not retype”
- `bug-reproducer/scripts/compare_evidence.py` — improve error reason to include a short diff of the two command lists (truncated)
- Optional: normalize only `Path` string equality for absolute vs relative **if** both resolve to same path — **only if tests stay simple**; otherwise skip code change

**Out of scope**: fuzzy matching that could claim FIX_PROVEN across different tests

## Steps

### Step 1: Richer mismatch reason

When commands differ, reason string should include both commands (redacted/truncated to ~200 chars) so agents can see the typo.

### Step 2: SKILL.md note

Under prove red-to-green:

> Capture before and after with the **identical** command argv. Prefer re-running the stored command list from the before JSON rather than retyping.

### Step 3: Test

Unit test: mismatched commands → INCONCLUSIVE and reason contains a snippet of both commands.

### Step 4: Mark DONE

## Done criteria

- [ ] Mismatch reason is actionable
- [ ] SKILL documents exact-command requirement
- [ ] tests pass
- [ ] plans/README.md 006 → DONE

## STOP conditions

- Temptation to auto-equate different test paths — do not; STOP and leave as docs-only.
