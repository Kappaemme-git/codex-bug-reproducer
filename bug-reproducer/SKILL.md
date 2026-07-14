---
name: bug-reproducer
description: Turn bug reports, stack traces, error messages, screenshots, failing behavior, support tickets, or regression descriptions into minimal reproducible cases and regression tests, then propose and prove a fix with red-to-green evidence. Use when Codex needs to reproduce a software bug, isolate a failure, distinguish a product defect from environment or test setup problems, create a failing test, diagnose root cause, or verify that an approved fix resolves the reported behavior without regressions. Always require explicit approval before creating reproduction files and separate approval before changing production code.
---

# Bug Reproducer

Convert an ambiguous bug report into evidence: first reproduce the claimed behavior for the right reason, then prove an approved fix with the same test.

## Enforce two approval gates

Treat invocation of `$bug-reproducer` as consent to inspect only. Even when the user says `fix`, `apply`, or `do it`, do not interpret the initial request as approval for an unseen change.

Before either approval, do not create or edit project files, install dependencies, run formatters or migrations, modify configuration, generate reports, create worktrees, or execute commands likely to mutate project state. Read source, configuration, existing tests, logs supplied by the user, and Git history. Run an existing targeted test only when it is clearly safe and does not require project changes.

### Gate 1 — reproduction

After read-only inspection, present and stop at:

```markdown
## Proposed reproduction

- Reported behavior:
- Expected behavior:
- Suspected path: file and line
- Exact files to create or edit:
- Minimal fixture/input:
- Test or harness command:
- Signal that will confirm the bug:
- Main risk or uncertainty:

No project files have been modified. Do you want me to create and run this reproduction?
```

Continue only after explicit approval. Approval covers only the displayed reproduction files and command.

### Gate 2 — fix

After the bug is genuinely reproduced and the root cause is isolated, present and stop at:

```markdown
## Proposed fix

- Reproduction status: REPRODUCED
- Root cause:
- Exact production files to change:
- Proposed transformation:
- Behavior that must remain identical:
- Regression and broader test plan:
- Main risk:

The reproduction exists, but no production fix has been applied. Do you want me to apply this exact fix?
```

Continue only after explicit approval. If the file list, dependencies, public behavior, or approach changes, request fresh approval. Never bundle an unrelated cleanup or second fix into the approved patch.

## Choose the workflow

- `reproduce-only` — Stop after a minimal failing case is proven. Use when the user asks only to reproduce, isolate, or write a regression test.
- `prove-fix` — Default when the user asks to fix or resolve the bug. Use both approval gates, preserve the reproducer, and prove red to green.
- `flaky` — Reproduce timing, ordering, seed, isolation, or concurrency-dependent failures across repeated controlled runs. Do not label a single intermittent failure as reproduced.

## Run the workflow

### 1. Normalize the report

- Restate expected behavior, actual behavior, triggering action/input, environment, frequency, and last-known-good version.
- Separate observed facts from assumptions.
- Remove secrets, credentials, personal data, and irrelevant log noise from artifacts.
- Ask only for missing information that blocks safe investigation; otherwise continue with stated assumptions.

### 2. Inspect read-only

- Map the report to likely entry points, tests, data transformations, UI states, API handlers, queries, and recent changes.
- Inspect existing test conventions and commands before proposing new files.
- Prefer the narrowest layer that can express the user-visible failure without mocking away the suspected cause.
- Read `references/reproduction-playbook.md` when selecting a reproduction strategy.

### 3. Request reproduction approval

- Show Gate 1 with exact files, fixture, command, expected failing signal, and uncertainty.
- State that no project files have been modified.
- Stop and wait.

### 4. Build the minimal reproduction

- Create only the approved test or harness.
- Use deterministic inputs and the smallest fixture that preserves the failure.
- Assert the intended behavior, not the current bug.
- Run the narrow command and capture evidence with `scripts/capture_command.py` when appropriate:

```bash
python3 scripts/capture_command.py --label reproduced --output reproduced.json -- npm test -- path/to/regression.test.ts
```

- Confirm the test fails because of the reported behavior. Syntax errors, missing dependencies, invalid fixtures, network outages, timeouts without diagnosis, or unrelated failing tests are not reproductions.
- Return `NOT_REPRODUCED` or `INCONCLUSIVE` honestly when the expected signal is absent.

### 5. Isolate root cause

- Trace the reproduced failure to the smallest responsible condition.
- Distinguish root cause from the line where the error surfaced.
- Check boundaries, nullability, ordering, state transitions, time zones, retries, caching, concurrency, permissions, and data-shape assumptions when relevant.
- Keep alternative hypotheses until evidence rules them out.

### 6. Request fix approval

- Show Gate 2 with the root cause, exact production files, transformation, preserved behavior, test plan, and risk.
- State that the reproduction exists but no production fix has been applied.
- Stop and wait.

### 7. Apply only the approved fix

- Preserve the regression test unless the user explicitly requests a temporary harness.
- Change only the approved production files and necessary test expectations.
- Prefer the smallest causal fix over symptom suppression.
- Do not weaken assertions, catch and ignore errors, add arbitrary retries, disable tests, or broaden tolerances merely to turn the test green.

### 8. Prove red to green

- Run the exact same targeted command used for the failing evidence.
- Run the broadest relevant suite, typecheck, lint, or build.
- Capture the fixed run, then classify both artifacts:

```bash
python3 scripts/capture_command.py --label fixed --output fixed.json -- npm test -- path/to/regression.test.ts
python3 scripts/compare_evidence.py reproduced.json fixed.json result.json --reproduction confirmed --full-suite passed
```

- A passing targeted test with a failing relevant suite is `FIX_REGRESSION`, not a proven fix.
- A passing test with no broader verification is `FIX_UNVERIFIED` unless the project genuinely has no broader checks and that limitation is explicit.

## Use evidence labels precisely

- `REPRODUCED` — The minimal case fails deterministically for the reported reason.
- `NOT_REPRODUCED` — The approved case does not produce the reported failure.
- `INCONCLUSIVE` — Environment, nondeterminism, missing access, or ambiguous signals prevent a conclusion.
- `STILL_FAILING` — The same reproducer continues to fail after the attempted fix.
- `FIX_UNVERIFIED` — The reproducer passes, but broader correctness evidence is missing.
- `FIX_REGRESSION` — The reproducer passes or changes, but relevant correctness checks fail.
- `FIX_PROVEN` — The same reproducer goes red to green and relevant broader checks pass.

Never claim a bug is reproduced from matching error text alone when the cause differs. Never claim a fix from code inspection without red-to-green evidence.

## Create the native report

After a completed approved workflow, create:

- `outputs/bug-reproducer-evidence.json` — captured red/green evidence and classification.
- `outputs/bug-reproducer-report.md` — user-facing report that opens directly in Codex and renders on GitHub.

Prepare context JSON following `references/report-schema.md`, then run:

```bash
python3 scripts/generate_report.py result.json context.json outputs/bug-reproducer-report.md
```

Include the original report, minimal reproduction, root cause, approvals and scope, changed files, red/green commands, output excerpts, broader checks, limitations, and residual risks. Link the Markdown report in the final response.

## Hand off

Lead with the evidence label, then report:

1. What reproduced the bug
2. Why the failure matches the report
3. Root cause
4. Approved fix and changed files
5. Red-to-green evidence
6. Broader checks
7. Limitations and residual risk
8. Link to `outputs/bug-reproducer-report.md`

If the bug cannot be reproduced, preserve the user's project and explain the next highest-value observation needed.
