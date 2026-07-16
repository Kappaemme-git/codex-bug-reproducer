# Plan 005: Complete secret redaction; honest secrets_redacted flag

> **Drift check**: `git diff --stat 52a7a22..HEAD -- bug-reproducer/scripts/capture_command.py tests/`

## Status

- **Priority**: P1
- **Effort**: S
- **Risk**: LOW
- **Depends on**: 001
- **Category**: security
- **Planned at**: commit `52a7a22`, 2026-07-15

## Why this matters

Evidence JSON is meant to be shareable. Today OpenAI-style `sk-…` keys survive redaction, and `secrets_redacted` is **always** `true` even when nothing was redacted — a false assurance.

## Current state

`capture_command.py` L17–21, L24–31, L98:

```python
SECRET_PATTERNS = [
    re.compile(r"(?i)(authorization\s*:\s*bearer\s+)[^\s]+"),
    re.compile(r"(?i)((?:api[_-]?key|access[_-]?token|token|password|secret)\s*[:=]\s*)[^\s]+"),
    re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|npm_[A-Za-z0-9]{20,})\b"),
]
# ...
"secrets_redacted": True,  # always
```

Verified: `Authorization: Bearer` and `api_key=` redacted; `sk-abc123…` left intact.

## Scope

**In scope**:
- `bug-reproducer/scripts/capture_command.py` — `SECRET_PATTERNS`, `redact`, evidence field
- `tests/test_capture_redact.py`

**Out of scope**: full secret scanning product; encrypting evidence at rest

## Steps

### Step 1: Expand patterns (high-signal only)

Add patterns for at least:

- OpenAI-style: `\bsk-[A-Za-z0-9]{20,}\b` and `\bsk-proj-[A-Za-z0-9_-]{20,}\b`
- AWS access key id: `\bAKIA[0-9A-Z]{16}\b`
- Slack bot: `\bxox[baprs]-[A-Za-z0-9-]{10,}\b`
- Private key headers: `-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----`

Keep replacements as `[REDACTED]` (or preserve prefixes where group-based like Bearer).

### Step 2: Track whether any redaction occurred

Change `redact` to return `(text, did_redact: bool)` or compare before/after. Set:

```python
"secrets_redacted": did_redact,  # True only if something was substituted
```

Optional second field `"redaction_applied": did_redact` if you want backward-compatible always-present key — prefer honest `secrets_redacted`.

### Step 3: Tests

- `sk-` keys redacted
- clean output → `secrets_redacted` is False when loading JSON after capture of `print("hello")`
- existing Bearer / api_key cases still pass

### Step 4: Mark DONE

## Done criteria

- [ ] `sk-` and listed patterns redacted in unit tests
- [ ] `secrets_redacted` is false when no pattern matched
- [ ] unittest suite green
- [ ] plans/README.md 005 → DONE

## STOP conditions

- Pattern causes massive false positives on normal test UUIDs — narrow the pattern and document.

## Maintenance notes

Never log raw secrets in tests; use obvious fake values only.
