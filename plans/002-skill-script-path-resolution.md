# Plan 002: Fix skill script paths after install

> **Executor instructions**: Follow step by step. Update `plans/README.md` when done.
>
> **Drift check**: `git diff --stat 52a7a22..HEAD -- bug-reproducer/SKILL.md bug-reproducer/references/`

## Status

- **Priority**: P1
- **Effort**: S
- **Risk**: LOW
- **Depends on**: none (parallel-safe with 001)
- **Category**: bug
- **Planned at**: commit `52a7a22`, 2026-07-15

## Why this matters

After `npx codex-bug-reproducer`, scripts live at `~/.codex/skills/bug-reproducer/scripts/…`, but `SKILL.md` tells agents to run `python3 scripts/capture_command.py` from the **project** CWD. That path almost never exists in the target repo, so capture/compare/report silently never run.

## Current state

`bug-reproducer/SKILL.md` (examples):

```bash
python3 scripts/capture_command.py --label reproduced --output reproduced.json -- npm test -- path/to/regression.test.ts
python3 scripts/compare_evidence.py reproduced.json fixed.json result.json --reproduction confirmed --full-suite passed
python3 scripts/generate_report.py result.json context.json outputs/bug-reproducer-report.md
```

Installer destination (`scripts/install.js`):

```js
const destination = path.join(skillsDir, "bug-reproducer");
// copies bug-reproducer/* → ~/.codex/skills/bug-reproducer/
```

Codex skills resolve relative to the skill directory for reading `SKILL.md` / `references/`, but shell commands still use the user’s project CWD.

## Commands you will need

| Purpose | Command | Expected |
|---------|---------|----------|
| Grep leftover relative paths | `rg -n 'python3 scripts/' bug-reproducer/` | no hits after fix (except historical notes if any) |

## Scope

**In scope**:
- `bug-reproducer/SKILL.md` — all command examples and path guidance
- Optionally one short note in `README.md` Usage if it duplicates the relative path pattern

**Out of scope**:
- Changing installer layout
- Rewriting Python scripts
- Absolute machine-specific paths hard-coded to one developer’s home

## Git workflow

- Branch: `advisor/002-skill-script-paths` (or same branch as other advisor work if batching)
- Commit: `fix: resolve bug-reproducer script paths from skill root`

## Steps

### Step 1: Define a portable path convention in SKILL.md

Near the top of the skill body (after the title), add a short **Script paths** section:

```markdown
## Script paths

Scripts ship beside this skill file under `scripts/`.
When running shell commands, resolve them from the skill install directory
(not the project CWD), for example:

```bash
# If this skill is installed for Codex:
SKILL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/bug-reproducer"
python3 "$SKILL_DIR/scripts/capture_command.py" --help
```

When editing this repository’s clone, use:

```bash
python3 bug-reproducer/scripts/capture_command.py --help
```

Never invoke bare `python3 scripts/...` from an arbitrary project root.
```

### Step 2: Replace every example invocation

In `SKILL.md`, replace relative `python3 scripts/...` with `"$SKILL_DIR/scripts/..."` form, and mention that agents should expand `SKILL_DIR` to the directory containing this `SKILL.md` when known.

Also document writing outputs into the **project** (e.g. `./outputs/...` relative to project CWD is fine).

### Step 3: Align README if needed

If README shows the same bare `scripts/` commands for evidence tools, add one sentence pointing at skill-root resolution. Keep install instructions unchanged.

**Verify**:
```bash
rg -n 'python3 scripts/' bug-reproducer/SKILL.md README.md || true
# Should return no matches for the bare project-relative pattern
```

### Step 4: Mark DONE in plans/README.md

## Test plan

- Doc-only: manual read of SKILL examples.
- Optional: after install dry-run path exists: `test -f "${CODEX_HOME:-$HOME/.codex}/skills/bug-reproducer/scripts/capture_command.py"` only if skill already installed.

## Done criteria

- [ ] SKILL.md documents `SKILL_DIR` (or equivalent) and all tool invocations use it
- [ ] No bare `python3 scripts/capture_command.py` (project-relative) remains in SKILL.md
- [ ] plans/README.md 002 → DONE

## STOP conditions

- Codex documents a different official variable for skill root — use that name instead of inventing a conflicting one; note it in the plan status.
- SKILL frontmatter forbids env-var examples — adapt to “path of this skill’s scripts/ directory” prose without inventing unsupported magic.

## Maintenance notes

- Any new script examples must use the skill-root convention.
- Reviewers: ensure outputs still land in the user project, not inside `~/.codex/skills`.
