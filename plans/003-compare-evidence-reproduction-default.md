# Plan 003: Fix compare_evidence reproduction default + docs

> **Drift check**: `git diff --stat 52a7a22..HEAD -- bug-reproducer/scripts/compare_evidence.py bug-reproducer/SKILL.md`

## Status

- **Priority**: P1
- **Effort**: S
- **Risk**: LOW
- **Depends on**: 001 (tests should lock new default)
- **Category**: bug
- **Planned at**: commit `52a7a22`, 2026-07-15

## Why this matters

`--reproduction` defaults to `unconfirmed`, which forces `INCONCLUSIVE` even when before fails, after passes, same command, and full suite passed. Agents that copy incomplete flags never get `FIX_PROVEN`. SKILL examples already pass `--reproduction confirmed`; the CLI default should not sabotage the happy path, or must be impossible to miss.

## Current state

`compare_evidence.py` L50–54:

```python
parser.add_argument(
    "--reproduction",
    choices=["confirmed", "unconfirmed"],
    default="unconfirmed",
)
```

`classify` L34–35:

```python
if reproduction != "confirmed":
    return "INCONCLUSIVE", "The failing run was not confirmed to match the reported bug."
```

Verified: fail→pass + default flags → `INCONCLUSIVE`.

## Scope

**In scope**:
- `bug-reproducer/scripts/compare_evidence.py`
- Tests in `tests/test_compare_evidence.py` (from 001)
- `bug-reproducer/SKILL.md` if default semantics change and examples need a note
- `bug-reproducer/references/report-schema.md` only if it documents the flag

**Out of scope**: changing the meaning of `confirmed` vs the exit-code logic

## Recommended behavior (pick this unless STOP)

**Make `--reproduction` required** (no default). Agents must pass `confirmed` or `unconfirmed` explicitly. This is safer than flipping default to `confirmed` (which could over-claim FIX_PROVEN).

If argparse required breaks existing scripts the user relies on, alternative: keep default `unconfirmed` but print a **stderr warning** when default is used and exit code path would have been FIX_* — still prefer required.

## Steps

### Step 1: Require the flag

```python
parser.add_argument(
    "--reproduction",
    choices=["confirmed", "unconfirmed"],
    required=True,
)
```

**Verify**:
```bash
python3 bug-reproducer/scripts/compare_evidence.py a.json b.json out.json 2>&1 | head
# expect argparse error: required --reproduction
```

### Step 2: Update unit tests

- Remove/adjust any test that relied on CLI default
- Add CLI test via `subprocess` or argparse: missing flag → nonzero exit
- Keep pure `classify(..., "unconfirmed", ...)` unit cases

### Step 3: SKILL.md

Keep examples with `--reproduction confirmed`. Add one line under evidence tooling: “`--reproduction` is required; use `confirmed` only when the failing run matches the predicted bug.”

### Step 4: Mark DONE

## Done criteria

- [ ] Omitting `--reproduction` fails with clear argparse error
- [ ] `classify` semantics unchanged
- [ ] Unit tests pass including required-flag coverage
- [ ] plans/README.md 003 → DONE

## STOP conditions

- External consumers document the old default as API — report and propose deprecation warning instead of required flag.

## Maintenance notes

Reviewers: do not flip default to `confirmed` without product sign-off; required is the safer fix.
