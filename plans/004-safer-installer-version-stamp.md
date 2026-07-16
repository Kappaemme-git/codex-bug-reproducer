# Plan 004: Safer installer with version stamp

> **Drift check**: `git diff --stat 52a7a22..HEAD -- scripts/install.js package.json`

## Status

- **Priority**: P2
- **Effort**: S
- **Risk**: LOW
- **Depends on**: none
- **Category**: dx
- **Planned at**: commit `52a7a22`, 2026-07-15

## Why this matters

`install.js` always `fs.rmSync(destination, { recursive: true, force: true })` then copies. Local skill customizations are destroyed with no backup, dry-run, or installed version stamp. Operators cannot answer “what version is installed?”

## Current state

`scripts/install.js` L70–77:

```js
const source = path.resolve(__dirname, "..", "bug-reproducer");
const skillsDir = path.resolve(options.skillsDir || defaultSkillsDir());
const destination = path.join(skillsDir, "bug-reproducer");
// ...
fs.rmSync(destination, { recursive: true, force: true });
copyDirectory(source, destination);
```

`package.json` version: `0.2.0`.

## Scope

**In scope**:
- `scripts/install.js`
- Optionally write `VERSION` into the installed skill tree (generated at install time from package.json)
- README one-line note for `--dry-run` if added

**Out of scope**:
- npm publish
- Multi-skill management UI

## Steps

### Step 1: Read package version in installer

```js
const pkg = JSON.parse(
  fs.readFileSync(path.resolve(__dirname, "..", "package.json"), "utf8")
);
const version = pkg.version || "0.0.0";
```

### Step 2: Add flags

- `--dry-run` — print source, destination, version; do not delete or copy
- `--force` — keep current wipe+replace behavior (default true for npx UX, OR make wipe default but print previous VERSION if present)

Recommended UX:

1. If destination exists and contains `VERSION`, print `Replacing bug-reproducer@<old> with @<new>`
2. Still replace (npx users expect update), but write `VERSION` and `INSTALL_META.json` with `{ "version", "installedAt", "package": "codex-bug-reproducer" }`
3. Support `--dry-run`

### Step 3: After copy, write VERSION

```js
fs.writeFileSync(path.join(destination, "VERSION"), version + "\n", "utf8");
```

Also log: `Installed bug-reproducer skill v${version} at ${destination}`

### Step 4: Manual verify

```bash
node scripts/install.js --dry-run
node scripts/install.js --skills-dir /tmp/cbr-skills-test
cat /tmp/cbr-skills-test/bug-reproducer/VERSION
# expect 0.2.0
```

Do not install into the operator’s real `~/.codex/skills` unless they ask.

### Step 5: Mark DONE

## Done criteria

- [ ] `--dry-run` does not mutate disk
- [ ] Successful install writes `VERSION` matching package.json
- [ ] Console shows version + location
- [ ] plans/README.md 004 → DONE

## STOP conditions

- Destination path resolves outside skills dir due to `..` in user args — still allow but refuse to delete if destination is not named `bug-reproducer` as final segment.

## Maintenance notes

Bump package.json version when releasing; installer should always re-read it.
