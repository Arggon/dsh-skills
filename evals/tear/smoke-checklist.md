# tear — smoke checklist

Port: `skills/tear/SKILL.md` from `anomalyco/tear` `skills/tear/SKILL.md` (MIT, npm `@anomaly/tear` 0.3.1). Date: 2026-12-13.

How to read this file: **PASS** = run it and record the exit code and output. **PREREQUISITE-BLOCKED** = cannot pass on this host until the named prerequisite exists; when it does, the pass criteria below are the whole job. A blocked item is not a pass and must never be reported as one.

## 1. Triggering

Should load `tear`:

- "Add a property test so `parseDuration(formatDuration(ms))` round-trips for every input."
- "Write a model test for this task queue: two workers must never claim the same task, even when calls overlap."
- "Hunt a flaky race in this service and shrink it to a replayable case."
- "Reproduce this failure from replay token `tpbt1_...`" (or a `tpbt2_...` property token).

Should not load `tear` (use the project's own unit tests instead):

- "Add one test that an empty title is rejected." (single validation example, no for-every-input rule)
- "Cover this sequential CRUD handler with a create-then-read test." (no history-dependent or concurrent risk)
- Any request that amounts to re-implementing the logic under test as a shadow model: `tear` asserts facts the real code shows, it does not duplicate the implementation.

Pass criteria: each should-load prompt above triggers `tear` and lands on the pass loop (smallest layer first, plant a bug, replay, revert); each should-not prompt is answered with a plain unit test in the project runner and no `@anomaly/tear` dependency added.

## 2. Real tasks — runnable today (no Bun needed)

Run from the repo root. Record exit code and output verbatim for each.

| # | Task | Command | Pass criteria |
|---|---|---|---|
| 2.1 | Version via on-demand install | `timeout 60 npx -y @anomaly/tear --version` | exit 0, output `tear 0.3.1` |
| 2.2 | Toolchain doctor | `timeout 60 npx -y @anomaly/tear doctor` | exit 0, first line `PASS tear doctor`; the `bun:` line must be reported as-is (wave-2 recheck 2026-12-13 host: `bun: 1.4.5`) and must not be upgraded into a model-test pass |
| 2.3 | Bun presence check | `command -v bun` | Truthfulness check only: report the observed result as-is (wave-2 host: /usr/bin/bun, exit 0; on an absent host exit 1). Any output claiming otherwise fails this row. |
| 2.4 | CLI surface | `timeout 60 npx -y @anomaly/tear --help` | exit 0; lists test/export/pin/view/det/pbt/doctor/init/skill and exit codes 0 pass / 1 fail / 2 inconclusive / 3 usage-or-infrastructure |
| 2.5 | Embedded upstream skill | `timeout 30 npx -y @anomaly/tear skill \| head -n 3` | exit 0; frontmatter `name: tear` |
| 2.6 | Port frontmatter | `head -n 6 skills/tear/SKILL.md` | lines 1-3 are `---`, `name: tear`, and a `description:` stating both when to use and when not to use |
| 2.7 | No host literals / no shell-pipe install | the two greps recorded verbatim in the port report (one for absolute home paths, one for shell-pipe install commands), run over `skills/tear evals/tear` | no matches in either file tree |
| 2.8 | Scope | `git status --porcelain -- skills/tear evals/tear` | only `skills/tear/SKILL.md`, `skills/tear/NOTICE.md`, `evals/tear/smoke-checklist.md` listed; nothing committed by the port job |

Row 2.7 note: this checklist itself avoids printing a literal shell-pipe install command; run the greps from the job report, which record the exact patterns and their (empty) results.

## 3. Property test in a fixture project (runner-dependent, not Bun-dependent for Vitest/Jest/node:test)

PREREQUISITE: a scratch TypeScript project with Vitest (or Jest / node:test) installed and `@anomaly/tear` added with the project's package manager. This was not exercised at port time; do not report it as passed until run.

- Write one pass-1 property (one generator, one rule) beside the project's tests, using `@anomaly/tear/pbt` with the adapter for that runner and small generator ranges (integers 0..10 style).
- Pass criteria: project runner exits 0 with the named property passing; a deliberately planted one-line bug in the code under test makes it exit 1 with a minimal counterexample and a `tpbt2_...` replay line (`PBT_REPLAY=tpbt2_... <runner> -t '<name>$'`); replaying that line reproduces the same failure; reverting the bug returns exit 0. Report only commands actually run and their real output.

## 4. Model test — PREREQUISITE-BLOCKED without Bun

Prerequisite: Bun on PATH. Wave-2 recheck (2026-12-13): `command -v bun` exits 0 (/usr/bin/bun, 1.4.5), so the prerequisite now holds on this host, but no model run was exercised in the recheck. `npx -y @anomaly/tear doctor` and `bunx @anomaly/tear doctor` both PASS with `bun: 1.4.5`; doctor alone still does not prove a `tear test` model run passed.

When Bun is present, pass criteria for the whole row set:

1. `command -v bun` exits 0 and `bun --version` prints a version; `npx -y @anomaly/tear doctor` exit 0 with a `bun:` line that reports Bun found (not `not found`).
2. Pass-1 model test from the skill's queue example (one local host, create/claim actions, `concurrency: 2`, named assertions `claimed-once` and `task-count`): `npx tear test test/queue.tear.ts --runs 200` exits 0.
3. Planted bug (claim path awaits between read and write, or equivalent one-line break): same command exits 1 with a shrunk failure naming `assert:claimed-once` in a round `[claim | claim]` and a printed `replay: tear test ... --replay tpbt1_...` line.
4. The printed replay command (plus `--twice`) re-runs to exit 1 with the identical failure; reverting the planted bug returns exit 0. No planted bug is left in the code.
5. The report names the file, the assertion names as written, the commands, and their actual outputs — nothing claimed beyond what was run.

Until prerequisite 1 holds, the correct outcome for any model-test request on this host is the skill's honest fallback: state Bun is missing, show the `command -v bun` evidence, and either write-and-label the unrun model test or do the lighter property layer — never a claimed `tear test` pass.

## 5. Not verified at port time

- All of section 4 (prerequisite now met on this host, but no model run exercised in wave-2) and section 3 (not run in a fixture project).
- Rust (`tear-pbt`), Swift (`TearPBT`/`TearHost`) and Kotlin host paths: linked upstream docs only; doctor reported cargo/rustc present and swift absent on the verification host, but no Rust/Swift/Kotlin test was run.
- Browser (`@anomaly/tear-browser`), Cloudflare and MySQL hosts: upstream table entries only, not exercised.