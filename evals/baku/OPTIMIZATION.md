# baku — optimization log

Baseline-vs-with-skill eval campaign for `skills/baku` (recent
default-route flip under test). Suite: `evals/baku/tasks.json`
(T1 create+render, T2 two-round edit, T3 standalone-Python control),
grader `evals/baku/graders/grader.py`, checklist
`evals/baku/smoke-checklist.md`. Trials 3 per task per arm, jobs 1,
timeout 600 s, trial base `/mnt/datos/opencode-baku-trials`.
Primary metric: mean fractional grader score (intention-to-treat).

## Results (single-model cohorts only; never averaged across models)

| run | model | baseline mean | with-skill mean | delta pp | with-skill triggered |
| --- | --- | --- | --- | --- | --- |
| iter0 | deepseek/deepseek-flash | 0.000 (quota-killed, invalid) | 0.222 (2 early T1 passes only) | +22.22 (invalid) | 3/9 |
| iter0m | opencode-go/muse-ember-1.1-free | 0.000 (provider no-route, invalid) | 0.000 (invalid) | 0.00 (invalid) | 0/9 |
| iter0f (iter0 clean) | opencode-go/muse-ember-1.1-free | 1.000 | 1.000 | 0.00 | 6/9 |
| iter1f (v1) | opencode-go/muse-ember-1.1-free | 1.000 | 1.000 | 0.00 | 6/9 |
| iter2f (v2) | opencode-go/muse-ember-1.1-free | 1.000 | 1.000 | 0.00 | 6/9 |

Summaries: `evals/baku/results/<run-id>/summary.json` for iter0,
iter0m, iter0f, iter1f, iter2f (plus labelled probe runs probe0 and
probe1). Convergence (harness `--compare`, within the Muse cohort):
iter0f to iter1f 0.0 pp, iter1f to iter2f 0.0 pp — under 1 pp after
2 iterations. Promotion rule was strict (primary greater than
current): v1/v2 scored 1.000, current skill scored 1.000, so nothing
was promoted and `skills/baku/` is unchanged (GPL-3.0-or-later
NOTICE text untouched).

Trigger detail (Muse cohort): T1 and T2 with-skill triggered 3/3
each; T3 control triggered 0/3 (correct exception behaviour — the
harness still records it as a retry/trigger-fail with e2e false,
but its artifact score counts and was 1.0 in every trial).

## Model switch

- Triggered: yes. During iter0 (deepseek/deepseek-flash), trials
  after the first two T1 with-skill passes failed in about 3 s with
  provider quota errors (HTTP 402, "Insufficient Balance",
  insufficient_balance_error) in their transcripts. That is credit
  exhaustion wording, not ordinary task failure.
- Switch: remaining campaign trials only, to exactly
  `opencode-go/muse-ember-1.1-free` (no `#max` suffix; the `#max`
  probe under an isolated home returned the same provider no-route
  error, and the plain exact string succeeded in the first switched
  probe). DeepSeek was not retried after the switch.
- Comparability: iter0 is kept only as a labelled DeepSeek
  quota-exhausted cohort and excluded from all Muse-cohort means.
  The current-skill iteration was restarted clean as iter0f under
  the new model (both arms, trials 3), and baselines were rerun
  under the new model in every iteration (iter0f/iter1f/iter2f each
  include a fresh baseline arm).
- Isolation deviation (required for the new model): under the
  harness isolated HOME the Muse model returns provider no-route
  (auth for this provider lives in the real-home opencode database,
  which the harness does not seed). Verified by probe: isolated
  exact string and isolated `#max` both no-route; non-isolated
  exact string answered OK. The Muse cohort therefore ran with
  `--no-isolate-home` plus a fake home at
  `/mnt/datos/opencode-baku-trials/fakehome-muse` (seeded config
  JSON only, real opencode data dir symlinked for auth, no user
  skill directories). A baseline contamination probe (probe1, T1,
  fake home) showed no baku skill load in the transcript
  (triggered false, no skill content), so the baseline arm was not
  handed the skill; the residual risk (real-home skill discovery
  paths are bypassed, not removed from the machine) is disclosed
  here rather than hidden.
- Deltas above are computed within the Muse cohort only.

## Pilot (isolated trial-like env, before iter0)

- Bare `ba` not on PATH (`command -v ba` exit 1); documented full
  path binary `--version` exit 0 (`ba 0.5.1`).
- Under an isolated HOME the tilde path does not exist (exit 2 on
  test), while the absolute binary works; default runtime under
  that HOME (`~/.baku`) pinged fine (pong true, Blender 5.3.0,
  protocol 4), and a workspace-local `BAKU_RUNTIME_DIR` also worked
  for ping/script/shutdown with `daemon list` count 0 after.
- Worked cube round proven: reset, cube+camera+point light, save,
  render.frame — exit 0, blend with BLENDER magic (444135 bytes),
  PNG 320x240. Two-round sphere-to-cube rename round proven in the
  same session with no reset/reopen. Script files must live under
  `--root` (a file outside the workspace root was refused, exit 2);
  stdin heredoc also works. Render was near-black (mean_luma
  0.0003 in the pilot): the grader must not judge visual quality,
  and it does not.

## Diagnosis

- Trigger on generic Blender wording: correct in the Muse cohort
  (T1/T2 triggered, T3 standalone-Python control did not).
- Locate gate: the real first-round friction. In iter0's two
  surviving DeepSeek T1 trials, one agent re-downloaded the whole
  release tarball into its isolated home (266 s) because the tilde
  path was absent, the other searched the filesystem and found the
  absolute binary (40 s). v1 targeted exactly this.
- Session/ping env: default home runtime and workspace-local
  runtime both work; socket paths stayed short enough with the
  short run ids used here.
- Psychoscript guidance gaps: minor (one `new Vector` constructor
  error in a discarded DeepSeek trial; the current skill already
  documents calling Vector as a function).
- Grader brittleness found and fixed before the Muse cohort:
  standalone Blender saves Zstd-compressed blends, so BLENDER
  magic is not at offset 0. The grader now accepts BLENDER at
  offset 0 or within the first 64 bytes, or a Zstd/gzip frame
  magic. Revalidated at 1.0 on pilot and probe artifacts.
- Ceiling: under Muse Ember the baseline passes every task
  (standalone `blender --background` bpy scripts, or self-locating
  `ba` via its own `--help`/`describe`), so artifact score cannot
  show a skill delta on these tasks. The skill's visible effect in
  this cohort is routing (ba route with skill, standalone without;
  control untriggered) — not score.

## Variants tried (scratch only: /tmp/opencode/baku-variants/)

- v1 (iter1f, hypothesis: copyable first round): locate fallback
  when the tilde path is absent under an isolated/sandboxed HOME
  (bounded filesystem search for the real binary), workspace-local
  `BAKU_RUNTIME_DIR` guidance, script-under-root rule, and a proven
  minimal cube round with ping/script/shutdown/list sequence.
  Adopted observably (iter1f reports use the workspace-local
  runtime and the search fallback, vs a shared /tmp runtime in
  iter0f) but score stayed 1.000.
- v2 (iter2f, hypothesis: close-out checklist): v1 plus an explicit
  round close-out (exit code first, warnings/problems and render
  stats, preview judgement, rollback-and-rerun on failure,
  shutdown + daemon-list count 0 in the report). Score stayed
  1.000.

## Cleanup proof (after every run and at the end)

`ba daemon list` returned `count: 0` in every runtime used: fake
home, real home, shared /tmp runtime, pilot home, pilot workspace
runtime, all iter2f workspace `.rt` dirs checked, and all 27 iter0
trial homes checked after the quota run. No stray baku/blender
daemon processes at the end. Trial workspaces are retained as
harness artifacts under `/mnt/datos/opencode-baku-trials/
<run-id>/` (iter0, iter0m, iter0f, iter1f, iter2f, probe0, probe1,
pilot dirs, fakehome-muse).

## Limits

- T2 grading is report-based by design (blend exists/magic/size
  plus EvalSphere/EvalCube tokens in report.txt); no blend-parsing
  grader was added, and no object-list command was run by the
  grader. (Manual `strings` evidence from the pilot showed the
  renamed objects in the saved blend, but that is not a grader.)
- Scores are at ceiling for this model; a weaker-model cohort
  (such as the quota-cut DeepSeek start suggested, with the
  tarball-redownload detour) is where the v1 locate fix would be
  expected to show a score effect. That remains a hypothesis, not
  a measured claim.
