# Plan 001: Add Python unit tests + CI verification baseline

> **Executor instructions**: Follow this plan step by step. Run every verification command and confirm the expected result before moving on. If anything in STOP conditions occurs, stop and report — do not improvise. When done, update the status row for this plan in `plans/README.md`.
>
> **Drift check (run first)**: `git diff --stat 52a7a22..HEAD -- bug-reproducer/scripts/ package.json`
> If in-scope files changed, compare Current state excerpts to live code before proceeding.

## Status

- **Priority**: P1
- **Effort**: M
- **Risk**: LOW
- **Depends on**: none
- **Category**: tests
- **Planned at**: commit `52a7a22`, 2026-07-15

## Why this matters

This package’s product is evidence-backed bug reproduction, yet the repo has **zero automated tests and no CI**. Regressions in `classify`, redaction, or report generation ship uncaught. Establishing a stdlib unittest suite + GitHub Actions is the verification baseline every later plan relies on.

## Current state

- `bug-reproducer/scripts/capture_command.py` — capture + redact CLI
- `bug-reproducer/scripts/compare_evidence.py` — red/green classifier (`classify` at lines 22–42)
- `bug-reproducer/scripts/generate_report.py` — Markdown report builder
- `package.json` — name `codex-bug-reproducer` v0.2.0; **no** `scripts`, `devDependencies`, or test entry
- No `.github/workflows/`, no `tests/` directory

Exemplar classify API (`compare_evidence.py`):

```python
def classify(before, after, reproduction, full_suite) -> tuple[str, str]:
    if before.get("command") != after.get("command"):
        return "INCONCLUSIVE", "..."
    if before.get("exit_code") == 0:
        return "NOT_REPRODUCED", "..."
    if reproduction != "confirmed":
        return "INCONCLUSIVE", "..."
    # ... STILL_FAILING / FIX_REGRESSION / FIX_UNVERIFIED / FIX_PROVEN
```

## Commands you will need

| Purpose | Command | Expected on success |
|---------|---------|---------------------|
| Compile | `python3 -m py_compile bug-reproducer/scripts/*.py` | exit 0 |
| Unit tests | `python3 -m unittest discover -s tests -v` | all pass |
| (after CI file) | push not required; file must be valid YAML | — |

## Scope

**In scope**:
- `tests/` (create): unit tests for classify, redact/limit_output, build_report
- `package.json` — add `"scripts": { "test": "python3 -m unittest discover -s tests -v", "compile": "python3 -m py_compile bug-reproducer/scripts/capture_command.py bug-reproducer/scripts/compare_evidence.py bug-reproducer/scripts/generate_report.py" }`
- `.github/workflows/ci.yml` (create) — run compile + unittest on push/PR (ubuntu-latest, python 3.11+)

**Out of scope**:
- Changing classify defaults (plan 003)
- Changing redaction patterns (plan 005)
- Installer behavior (plans 004/008)
- Adding pytest/poetry/tox unless unittest is blocked (prefer stdlib)

## Git workflow

- Branch: `advisor/001-verification-baseline`
- Commits: conventional style if possible, e.g. `test: add unittest baseline for evidence scripts`
- Do NOT push or open a PR unless the operator instructed it.

## Steps

### Step 1: Make scripts importable without installing a package

Ensure tests can import functions. Preferred approach (no package layout change):

- In tests, use `sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bug-reproducer" / "scripts"))` then `import compare_evidence`, etc.

Alternatively, add empty `bug-reproducer/scripts/__init__.py` only if needed — avoid if path insert works.

**Verify**: `python3 -c "import sys; from pathlib import Path; sys.path.insert(0,'bug-reproducer/scripts'); import compare_evidence, capture_command, generate_report; print('ok')"`

### Step 2: Unit tests for `classify`

Create `tests/test_compare_evidence.py` covering at least:

| Case | before exit | after exit | reproduction | full_suite | expected status |
|------|-------------|------------|--------------|------------|-----------------|
| command mismatch | 1 | 0 | confirmed | passed | INCONCLUSIVE |
| before pass | 0 | 0 | confirmed | passed | NOT_REPRODUCED |
| unconfirmed fail→pass | 1 | 0 | unconfirmed | passed | INCONCLUSIVE |
| still failing | 1 | 1 | confirmed | passed | STILL_FAILING |
| fix regression | 1 | 0 | confirmed | failed | FIX_REGRESSION |
| fix unverified | 1 | 0 | confirmed | not-run | FIX_UNVERIFIED |
| fix proven | 1 | 0 | confirmed | passed | FIX_PROVEN |
| before timeout | timed_out True | 0 | confirmed | passed | INCONCLUSIVE |

Use minimal dicts with keys `command`, `exit_code`, `timed_out`, `stdout`, `stderr`.

**Verify**: `python3 -m unittest tests.test_compare_evidence -v` → all pass

### Step 3: Unit tests for redaction helpers

Create `tests/test_capture_redact.py` importing `redact` and `limit_output` from `capture_command`:

- Bearer tokens redacted
- `api_key=...` redacted  
- Output truncation marks `... [output truncated] ...` when over max
- (Document current gap: `sk-` keys may NOT redact yet — assert **current** behavior so plan 005 flips the assertion intentionally)

**Verify**: `python3 -m unittest tests.test_capture_redact -v`

### Step 4: Unit tests for report builder

Create `tests/test_generate_report.py`:

- `build_report` with FIX_PROVEN evidence + full context includes status headline and UEI-safe sample fields
- Escapes `|` in table cells via `cell()`
- Missing candidates still produces valid Markdown

**Verify**: `python3 -m unittest tests.test_generate_report -v`

### Step 5: Wire package.json scripts

Add only `test` and `compile` scripts as above. Do not bump version unless asked.

**Verify**: `npm test` (or `npm run test`) runs unittest and exits 0

### Step 6: Add GitHub Actions CI

`.github/workflows/ci.yml`:

```yaml
name: ci
on:
  push:
  pull_request:
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Compile
        run: npm run compile
      - name: Test
        run: npm test
```

**Verify**: YAML exists; local `npm run compile && npm test` still pass

### Step 7: Update plans index

Set plan 001 status to DONE in `plans/README.md`.

## Test plan

- New files under `tests/` as above.
- Pattern: stdlib `unittest.TestCase`.
- Full suite: `python3 -m unittest discover -s tests -v` → all pass.

## Done criteria

- [ ] `python3 -m py_compile bug-reproducer/scripts/*.py` exits 0
- [ ] `python3 -m unittest discover -s tests -v` exits 0 with tests for classify, redact, report
- [ ] `package.json` has `test` and `compile` scripts
- [ ] `.github/workflows/ci.yml` exists and runs compile + test
- [ ] No production logic behavior change beyond importability helpers
- [ ] `plans/README.md` row 001 → DONE

## STOP conditions

- Repo already has a different test framework mid-migration — STOP and report.
- `classify` signature differs from excerpts — re-read and adapt tests, but do not “fix” classify in this plan.
- Cannot import scripts without large package refactor — STOP and report preferred layout.

## Maintenance notes

- Later plans 003/005/006 must update these tests when behavior changes.
- Reviewers: reject flaky subprocess tests in unit suite; keep classify pure.
