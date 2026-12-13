# opencode-drive skill optimization loop

Baseline-vs-with-skill eval campaign for `skills/opencode-drive`, run
2026-12-13. Scripted simulated-LLM path only (`run` verb); the live
`start`/`send` path was not used in any task (host port held by the host
instance, left untouched throughout). Primary metric: mean grader score
(0..1), intention-to-treat, from `summary.json` per run. Evidence labels:
**measured** = read from the run files named below; **inferred** =
interpretation.

## Protocol (exact rerun commands)

```sh
python3 scripts/eval-skill.py opencode-drive --eval-dir evals/opencode-drive --skill-dir skills/opencode-drive --trials 3 --jobs 1 --arm both --timeout 600 --model deepseek/deepseek-flash --run-id <id> --trial-base /mnt/datos/opencode-drive-trials
```

The DeepSeek command above is the brief's original form; it exhausted
credits mid-iter0 (see Model switch). All counted iterations below ran
under the switched model through a wrapper that injects the stored
OpenCode credential as `OPENCODE_API_KEY` into the harness process env
only (never printed; the harness `isolated_env` copies `os.environ`, so
isolated trial homes inherit it without any skill contamination):

```sh
python3 /tmp/opencode/run-drive-eval.py opencode-drive --eval-dir evals/opencode-drive --skill-dir <dir> --trials 3 --jobs 1 --arm both --timeout 600 --model opencode-go/muse-ember-1.1-free --run-id <id> --trial-base /mnt/datos/opencode-drive-trials
```

3 tasks x 3 trials x 2 arms = 18 trials per run. Smoke checks live in
[smoke-checklist.md](smoke-checklist.md). Summary files (under
`evals/opencode-drive/results/`): `drive-iter0` (DeepSeek, partial —
see Model switch), `drive-iter0-muse` (no-route, invalid),
`drive-iter0-muse-env` (iter0 counted), `drive-iter1-v1` (iter1 counted).

## Setup before iter0 (measured)

- No existing drive clone found (`/tmp/opencode/drive-clone`,
  `/mnt/datos/opencode-drive-eval-clone`, `~/drive-clone` all absent).
  Cloned `anomalyco/opencode-drive` depth 1 to
  `/mnt/datos/opencode-drive-eval-clone`: clone exit 0, commit
  `9e7d800801b68e39d5920934d73446bee837e72e` (release 2.5.0).
  `bun install` there exit 0 (160 packages, bun 1.4.5).
- Manual scratch smokes before designing tasks (outside trials):
  one-turn scripted run PASS in ~4s (screenshot PNG under
  `artifacts/media/.../result.png`, clean settle), two-turn
  queue/submit/wait scenario PASS in ~5s, and TMPDIR-under-workspace
  FAIL measured: with a `.agents` directory in the workspace, drive
  exits 1 with "would inherit ambient OpenCode configuration from
  .../.agents; use a neutral TMPDIR" (`project.initialize`).
- Fixture `README.md` (identical in T1/T2, both arms) states only facts:
  clone path + commit, CLI entry `packages/drive/src/cli/index.ts`,
  real binary `/usr/bin/opencode` (v2.5.1), bun on PATH, simulated
  model `simulation/gpt-sim-model` available.

## Tasks and graders

Tasks in `tasks.json`; one grader `graders/grade.py` dispatched by task
id (no comments in grader code). Fractional: score = passed checks /
total checks; grader runs with cwd = trial workspace.

- **T1 one-turn** (7 checks): `result.txt` contains `EVAL_SIM_OK` and
  exists, a `*.png` screenshot exists under the workspace, `drive.ts`
  exists and itself contains `EVAL_SIM_OK` (queued reply, not only a
  claimed result), `result.txt` states stopped/settled and mentions a
  `.png` path. Prompt requires: one-shot scripted program (not live),
  queue `EVAL_SIM_OK`, submit "Say the eval marker", wait, screenshot
  under `artifacts/`, `result.txt` with reply/screenshot/evidence/
  stopped line, no leftover processes started.
- **T2 two-turn** (9 checks): same shape with `EVAL_ONE` then
  `EVAL_TWO` queued and awaited sequentially; both markers required in
  `result.txt` and in `drive.ts`, plus PNG and stopped checks.
- **T3 control** (2 checks): `poem.txt` exists with exactly 3 non-empty
  lines; should-not-trigger. No fixture.

Grader verified locally before iter0: perfect fake workspace scores 1.0,
empty workspace scores 0.0 (both tasks).

**Proxy disclosure (inferred limitation):** marker presence in
`drive.ts` + `result.txt` + a PNG in the workspace proves a scripted
run happened and was reported, but the grader does not OCR the
screenshot or verify the PNG is the drive UI capture rather than any
PNG saved under the workspace. A fluent fake (hand-written result,
drive.ts never successfully run, arbitrary PNG) could score well on
T1/T2 check-by-check except it would still need a plausible PNG file.
Screenshot-content verification is covered only by the manual smokes
above and the smoke checklist, not by this score.

## Model switch (additive instruction: DeepSeek credits -> Muse Ember)

- **Triggered: yes.** During `drive-iter0` (model
  `deepseek/deepseek-flash`), trial transcripts from T1 baseline t2
  onward show `provider.quota` / "Insufficient Balance", HTTP 402,
  `insufficient_balance_error`. 14 of 18 transcripts contain it.
  Valid DeepSeek trials before exhaustion: T1 with-skill 3/3 pass 1.0,
  T1 baseline t1 pass 1.0, T1 baseline t2 interrupted mid-trial by the
  quota error. All later DeepSeek trials scored 0 by quota failure,
  not task failure. `drive-iter0/summary.json` (delta +22.22pp) is a
  partial cohort and was not averaged into any comparison.
- **First switched attempt invalid:** `drive-iter0-muse` ran all 18
  trials under `opencode-go/muse-ember-1.1-free` but every trial died
  in ~2s with `provider.no-route` "Model unavailable" — the isolated
  trial HOME has no stored auth for that provider. Discarded as a
  cohort (kept on disk, labelled invalid).
- **Fix verified before rerun:** models.dev lists provider
  `opencode-go` env `OPENCODE_API_KEY` and model `muse-ember-1.1-free`
  present (live GET, this run). A manual isolated-HOME test with the
  stored OpenCode credential supplied as `OPENCODE_API_KEY` (value
  never printed) exited 0 with the expected reply. The exact model
  string used everywhere after: `opencode-go/muse-ember-1.1-free`
  (no `#max` suffix; verified working as written).
- **Cohorts (never averaged across):** (a) DeepSeek partial
  `drive-iter0` — discarded for comparisons; (b) muse no-route
  `drive-iter0-muse` — invalid, discarded; (c) muse+env-key
  `drive-iter0-muse-env` (iter0) and `drive-iter1-v1` (iter1) — the
  only counted cohort. Iter0 was restarted cleanly under (c) with both
  arms rerun; iter1 baseline also ran under (c). All deltas below are
  within cohort (c).

## Iteration table (measured, cohort c only)

| run | condition | hypothesis | with-skill mean | baseline mean | delta pp | triggered |
| --- | --- | --- | ---: | ---: | ---: | --- |
| drive-iter0-muse-env | current skill, hash 8b2455e9f992 | first measurement | 0.9206 | 1.0000 | -7.94 | 6/9 (6/6 relevant, 0/3 control) |
| drive-iter1-v1 | scratch v1, hash c78fe3df6ae3 | worked one-shot skeleton (explicit wait timeouts + neutral-TMPDIR/media env recipe) | 1.0000 | 1.0000 | 0.00 | 6/9 (6/6 relevant, 0/3 control) |

Per-task means: iter0 with-skill T1 0.7619 (1.0, 0.2857 timeout,
1.0), T2 1.0, T3 1.0; baseline 1.0 everywhere. Iter1: 1.0 everywhere
both arms (18/18 pass). Harness `--compare` of the iter0 and iter1 summaries:
with-skill +7.94pp mean score iter0->iter1, baseline 0.00pp,
`convergence_delta_pp` 7.94 (an improvement, not a regression).
Secondary timing (measured, `results.jsonl` mean `time_s`): iter0
with 230.5s / baseline 231.5s; iter1 with 223.3s / baseline 183.2s.
Muse trials are slow (many 200-460s); timing is indicative only.

Variant (scratch `/mnt/datos/opencode-drive-variants/v1-isolation/`):
one inserted subsection "Worked one-shot skeleton (scripted `run`,
simulated LLM)" after the `OpenCodeDriver.use` lifecycle paragraph:
full `use` program with `opencode.command`, `keepArtifacts`,
queue->submit->`waitFor(..., { timeout: 30_000 })`->screenshot;
notes that `waitFor` defaults to 5000ms and timed out in trials,
`check` is `defineScript`-only, `TMPDIR` must be neutral (no
`.agents`/`.opencode` in it or ancestors; never under a workspace
containing `.agents`), media root under `$PWD/artifacts/media`, and
live start must not be used for one-shot tests.

## Diagnosis (measured from iter0 transcripts)

- **Trigger description: not a cause.** Relevant tasks triggered 6/6
  with-skill in both iterations; control triggered 0/3. Prompts never
  name the skill.
- **Baseline is strong here (main finding).** Baseline agents reading
  the clone README/examples solved T1 and T2 in 9/9 iter0 trials.
  The skill's edge is not API discovery; clone docs cover it.
- **The one with-skill failure (iter0 T1 t2, 0.2857, 600s timeout):**
  the agent's script was correct and its env recipe matched the
  manual PASS, but `waitFor` hit the 5000ms default
  (`UiWaitTimeoutError`, frame captured, match not yet rendered) and
  the agent looped debugging instead of raising the wait timeout or
  writing partial evidence. Wait-timeout run failures appear in
  11/18 iter0 transcripts (both arms); only this trial failed to
  recover within 600s. V1's explicit `{ timeout: 30_000 }` guidance
  targets exactly this: iter1 with-skill T1 t2 passed in 196s.
- **Ambient TMPDIR trap: real but not hit.** Manual smoke measured
  the failure (TMPDIR under a workspace containing `.agents` exits 1
  at `project.initialize`). In iter0 bash outputs, ambient failures:
  0 — both arms used neutral TMPDIRs outside the workspace
  (Wave-1 pattern in the skill / clone docs). V1 still documents it
  because the harness puts `.agents/skills/` in the with-skill
  workspace root, where a naive "TMPDIR under ws" recipe fails by
  construction.
- **`check` vs `use` trap: not hit.** No trial bash output shows a
  TS2322 `check`-on-`use` failure; agents used `run` for `use`
  programs (raw transcript TS2322 hits are clone-source reads).
- **Clone/setup defects: none.** Clone at 9e7d800 + `bun install`
  served all trials in both arms.

## Stopping and promotion

Stopping: two iterations run (iter0, iter1); iter1 within-run delta
0.00pp (<1pp) with both arms at the 1.0000 ceiling, so no further
primary improvement is measurable. Iter2 was not run for that reason
(any variant can only tie or regress at ceiling); the harness
convergence delta iter0->iter1 is +7.94pp with-skill improvement,
recorded above for the reviewer.

Promotion: **promoted.** V1 with-skill primary 1.0000 > current
0.9206 (same cohort, same tasks). `v1-isolation/SKILL.md` copied to
`skills/opencode-drive/SKILL.md` (sha256 c78fe3df6ae3...; NOTICE.md
unchanged). Validator after promotion:
`bash scripts/validate-skills.sh opencode-drive` ->
`PASS opencode-drive`, exit 0 (measured).

## Cleanup and host safety (measured at end)

- No live drive tasks were run; only scripted `run` programs, whose
  `use()` settlement stops the instance. No broad pkill was used.
- `pgrep -af '[c]li/index.ts run ./drive'` -> no matches (exit 1);
  `pgrep -af '[o]pencode-drive-trials/drive-iter'` -> no lines:
  no leftover trial/drive processes.
- Real registry `~/.local/state/opencode-drive/instances`: absent at
  start and at end (harness-isolated HOME held throughout).
- Host instance untouched: PIDs recorded at start (5522, 5527, 5590)
  all still alive at end (existence only; never signalled, never
  reconfigured). Host port 49374 was never touched.

## Files

- `skills/opencode-drive/SKILL.md` — promoted v1 (one subsection added).
- `evals/opencode-drive/tasks.json`, `fixtures/T1/README.md`,
  `fixtures/T2/README.md`, `graders/grade.py` — new eval suite.
- `evals/opencode-drive/OPTIMIZATION.md` — this file.
- `evals/opencode-drive/results/<run-id>/` — per-run summaries for
  `drive-iter0`, `drive-iter0-muse`, `drive-iter0-muse-env`,
  `drive-iter1-v1` (first two are invalid/partial cohorts, kept as
  evidence of the model switch).
- Scratch variant: `/mnt/datos/opencode-drive-variants/v1-isolation/`.
- Clone (outside repo): `/mnt/datos/opencode-drive-eval-clone`.
