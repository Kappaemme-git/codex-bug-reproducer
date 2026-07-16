# Plan 008: package.json engines + Python smoke on install

> **Drift check**: `git diff --stat 52a7a22..HEAD -- package.json scripts/install.js`

## Status

- **Priority**: P3
- **Effort**: S
- **Risk**: LOW
- **Depends on**: 004 (preferred; can land alone)
- **Category**: dx
- **Planned at**: commit `52a7a22`, 2026-07-15

## Why this matters

Installer uses `fs.rmSync` (needs modern Node). Skill scripts need `python3`. Install currently “succeeds” without checking Python, so first agent use fails opaquely.

## Current state

`package.json` has no `engines` field. Installer never spawns `python3 --version`.

## Scope

**In scope**:
- `package.json` — `"engines": { "node": ">=18" }` (or >=16.14 if you confirm rmSync floor)
- `scripts/install.js` — after successful copy, run `python3 -m py_compile` on installed scripts (or `python3 --version`); print warning (non-fatal) if missing, or non-zero exit if `--require-python` flag set

**Out of scope**: bundling Python; Windows py launcher complexity beyond a clear warning

## Steps

### Step 1: engines field

```json
"engines": {
  "node": ">=18"
}
```

### Step 2: post-install smoke

```js
const { spawnSync } = require("child_process");
const py = spawnSync("python3", ["--version"], { encoding: "utf8" });
if (py.status !== 0) {
  console.warn("Warning: python3 not found. Bug Reproducer scripts require Python 3.");
} else {
  console.log(`Python check: ${py.stdout.trim() || py.stderr.trim()}`);
  // optional: py_compile each installed script
}
```

### Step 3: Document in README under Installation

“Requires Node 18+ to install and Python 3 to run evidence scripts.”

### Step 4: Mark DONE

## Done criteria

- [ ] engines declared
- [ ] install prints Python warning or success line
- [ ] dry-run still works
- [ ] plans/README.md 008 → DONE

## STOP conditions

- Project policy forbids engines field on pure skill packages — skip engines, keep warning only.
