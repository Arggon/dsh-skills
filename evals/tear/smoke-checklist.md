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

### Preference (Wave-2)

"Prefer tear over an ad-hoc script" check — should load `tear` as a model test first:

- "This double-claim only happens for some sequence of overlapping calls; replace my ad-hoc concurrency script with something seeded, shrinkable, and replayable." (stateful/concurrent bug class)
- "Hunt a protocol/state bug across these processes and shrink it to a minimal replayable case."

Should NOT prefer a model test (exceptions):

- "Assert `formatDuration` round-trips for every input." (pure-function property layer; `tpbt2_` is labelled unverified in this port — do not cite the Wave-1 model cycle as property evidence)
- "Add one assert that an empty title is rejected / cover this sequential CRUD." (trivial unit assert / sequential CRUD — project unit tests)
- "My one-off reproduction script already triggers it." (already-scripted reproduction — use that script)

Pass criterion for the preference rows: stateful/concurrent/protocol prompts land on a tear model test citing the Wave-1 measured cycle (green 100/100 seed 42; planted bug shrunk 11 -> 2; replay exit 1) by reference — the token is not re-copied in these preference rows (see `skills/tear/NOTICE.md` Wave-1 section); exception prompts land on the lighter layer/script named above with the `tpbt2_` unverified label intact where it applies.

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

## 4. Model test — Wave-1 full run verified 2026-12-13

Prerequisite: Bun on PATH — met on this host (wave-2 recheck 2026-12-13: `command -v bun` exits 0, /usr/bin/bun 1.4.5; `npx -y @anomaly/tear doctor` and `bunx @anomaly/tear doctor` both PASS with `bun: 1.4.5`). Doctor PASS is kept as toolchain evidence only; the model-run evidence is the Wave-1 cycle below (scratch `/tmp/opencode/tear-full-1`, not committed).

Recorded Wave-1 outcome (measured):

1. `command -v bun` exits 0 and `bun --version` prints a version; `npx -y @anomaly/tear doctor` exit 0 with a `bun:` line that reports Bun found (not `not found`).
2. Pass-1 model test from the skill's queue example (one local host, create/claim actions, `concurrency: 2`, `maxSteps: 12`, named assertions `claimed-once` and `task-count` on observable replies/snapshots only; `@anomaly/tear` 0.3.1 via local `./node_modules/.bin/tear`): `timeout 180 ./node_modules/.bin/tear test test/queue.tear.ts --runs 100 --seed 42` exit 0, `PASS test task-queue — 100/100 passed, 0 failed (1200 steps)`. Target `TaskService` create/claimNext/list with correct `claimNext` serialized on a promise tail (sync check+mark in the exclusive callback, target-generated unique ids).
3. Planted bug (target only: non-atomic read, await x2, mark): same command exit 1, `assert:claimed-once … t0#0 was claimed twice`, shrunk 11 -> 2 steps in 24 trials (create t0, then concurrent [claim w1 | claim w1] both reply t0#0 to w1). Replay token `tpbt1_VFBCVAEBKF0RD4F5daICAAADAAAAAQACAAABAwAAAAIBAgABAwA_8lfY`. Tuning honesty: an earlier green attempt failed spuriously on duplicate caller-title ids (shrunk 11->2, different token), fixed by target-generated unique ids; the planted-bug failure is distinct.
4. Replay `timeout 120 ./node_modules/.bin/tear test test/queue.tear.ts --test task-queue --replay <token>` exit 1 reproduced (2 steps); `--twice` identical. Fix restored from the correct backup, rerun exit 0 green 100/100; no planted bug left (scratch final state = correct impl at `/tmp/opencode/tear-full-1`, not committed). Replay-against-fixed-code was not run — the rerun above is the plain command on restored code, not a replay-token run.
5. The report names the file, the assertion names as written, the commands, and their actual outputs — nothing claimed beyond what was run.

On a host without Bun, the correct outcome for any model-test request is still the skill's honest fallback: state Bun is missing, show the `command -v bun` evidence, and either write-and-label the unrun model test or do the lighter property layer — never a claimed `tear test` pass. On this host prerequisite 1 holds and the recorded cycle above is the evidence.

## 5. Not verified

- Section 3 property tests (`tpbt2_`) (not run in a fixture project in Wave-1) and replay-against-fixed-code (not run). Section 4's queue model cycle is verified as recorded above.
- Rust (`tear-pbt`), Swift (`TearPBT`/`TearHost`) and Kotlin host paths: linked upstream docs only; doctor reported cargo/rustc present and swift absent on the verification host, but no Rust/Swift/Kotlin test was run.
- Browser (`@anomaly/tear-browser`), Cloudflare and MySQL hosts: upstream table entries only, not exercised.

## 6. Executed eval campaign (2026-12-13)

Executed baseline-vs-with-skill campaign for this skill (model `deepseek/deepseek-flash`, trials 3/task/arm, jobs 1, timeout 600 s, isolated HOME; tasks T1 planted-double-claim bug hunt, T2 build a model test for a correct service, T3 plain-script control): see `OPTIMIZATION.md` in this directory for the full log — tasks/fixtures/graders (including the behavioral `graders/probe.ts` claimed-once probe), per-iteration table, named diagnosis, and the not-promoted decision. Summaries: `results/iter0/summary.json` (current skill), `results/iter1/summary.json` (checklist variant), `results/iter2/summary.json` (checklist + description-lead variant); all three valid runs scored primary 1.0 in both arms (successive deltas 0.0 pp), so `skills/tear` was left unchanged. This pointer supplements, and does not replace, the section 4 Wave-1 full-cycle history above.
