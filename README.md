# Codex Bug Reproducer

A consent-first Codex skill that turns bug reports, stack traces, screenshots, and failing behavior into minimal reproducible cases, then proves approved fixes with red-to-green evidence.

Bug Reproducer does not claim a bug from matching error text and does not claim a fix because the patch looks plausible. It creates the smallest credible regression test, confirms that it fails for the reported reason, runs the exact same test after an approved fix, and verifies the broader project checks.

## What it does

- Converts bug reports into explicit expected and actual behavior
- Maps failures to likely code paths using read-only inspection
- Requires approval before creating reproduction files
- Builds minimal deterministic tests or harnesses
- Rejects setup errors and unrelated failures as false reproductions
- Isolates the root cause
- Requires separate approval before changing production code
- Captures the same targeted command before and after
- Returns `FIX_PROVEN`, `STILL_FAILING`, `NOT_REPRODUCED`, or another honest evidence status
- Creates a native Markdown report that opens directly in Codex

## Installation

```bash
npx --yes codex-bug-reproducer@latest
```

This installs the skill into:

```text
~/.codex/skills/bug-reproducer
```

Restart Codex after installation.

## Usage

Call it directly in a project:

```text
$bug-reproducer
```

Or provide the report:

```text
Use $bug-reproducer to investigate this bug: requesting page 1 skips the first results. Propose a minimal reproduction and wait for my approval before changing project files.
```

For a reproduction without a production fix:

```text
Use $bug-reproducer in reproduce-only mode to turn this stack trace into a minimal failing test. Ask before creating any files.
```

## Two approval gates

The first approval covers only the proposed test or reproduction harness. After the bug is reproduced, the skill explains the root cause and requests a separate approval for the exact production patch.

If the required files or approach change, it must stop and ask again. It cannot use a broad initial instruction as permission to modify the project.

## Evidence labels

- `REPRODUCED`
- `NOT_REPRODUCED`
- `INCONCLUSIVE`
- `STILL_FAILING`
- `FIX_UNVERIFIED`
- `FIX_REGRESSION`
- `FIX_PROVEN`

## Output

```text
outputs/bug-reproducer-evidence.json
outputs/bug-reproducer-report.md
```

The report includes the original bug, expected versus actual behavior, minimal reproduction, root cause, approved files, red/green evidence, broader checks, limitations, and residual risks.

## Manual installation

```bash
git clone https://github.com/Kappaemme-git/codex-bug-reproducer.git
mkdir -p ~/.codex/skills
cp -R codex-bug-reproducer/bug-reproducer ~/.codex/skills/bug-reproducer
```

Restart Codex after installation.

## License

MIT
