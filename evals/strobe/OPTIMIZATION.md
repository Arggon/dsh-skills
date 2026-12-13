# strobe — optimization log

Baseline-vs-with-skill eval campaign for `skills/strobe` only. Suite:
`evals/strobe/tasks.json` (T1 verdict, T2 overhead-explain, T3
bash-time control), grader `evals/strobe/graders/grade.py` (no comment
lines), checklist `evals/strobe/smoke-checklist.md`. Every iteration:
both arms, trials 3 per task per arm, jobs 1, timeout 600 s, trial base
`/mnt/datos/opencode-strobe-trials`, exact model string below.
Primary metric: mean fractional grader score, intention-to-treat.
Results: `evals/strobe/results/<run-id>/summary.json` plus
`results.jsonl` and per-trial transcripts/artifacts.

## Results (single-model cohorts only; never averaged across models)

| run | skill dir | variant | baseline mean | with-skill mean | delta pp | with-skill T1/T2 triggered |
| --- | --- | --- | --- | --- | --- | --- |
| iter0 | skills/strobe (current at start) | 0ed63e062124 | 0.9500 | 0.9833 | +3.33 | 6/6 |
| iter1 | scratch v1 | d2883474be97 | 0.9500 | 1.0000 | +5.00 | 6/6 |
| iter2 | scratch v2 | 25df8feb305b | 0.9417 | 1.0000 | +5.83 | 6/6 |

Convergence (harness `--compare`, with-skill arm): iter0 to iter1
+1.67 pp, iter1 to iter2 0.00 pp — under 1 pp after 2 variant
iterations, so the campaign stopped at iter2 (cap was 4).

Promotion: v1 and v2 tie at with-skill 1.0000, above the starting
0.9833. The smaller change that first reached the ceiling (v1) was
promoted byte-identical into `skills/strobe/SKILL.md` (verified by
diff and sha256); v2's extra close-out sentence bought nothing
measurable across 18 with-skill trials and was not promoted. Effect
size is small and within noise at n=9 per arm per iteration: the
promoted gain is one percent-orientation check in one T1 trial.
`skills/strobe/NOTICE.md` and `references/` are untouched.

Trigger detail: T1/T2 with-skill triggered 3/3 in every iteration.
T3 control triggered 1/3 in iter0 (on the harness retry), 0/3 in
iter1, 1/3 in iter2 (on retry) — mostly correct non-triggering; T3
scored 1.0 in both arms in every iteration regardless.

## Model switch

- Credits were already exhausted before this skill's campaign
  (measured by prior jobs: DeepSeek HTTP 402 insufficient_balance).
  No DeepSeek trial was run or retried here.
- Every campaign trial used exactly
  `opencode-go/muse-ember-1.1-free` (no `#max` suffix), recorded in
  each summary.json `model` field. Deltas are within this Muse
  cohort only.
- Invalid/labelled pilots, excluded from all iteration numbers:
  `probe-iso` (isolated HOME, no credential: provider no-route in
  1.97 s, score 0, invalid), `probe-base-contam`,
  `probe-base-aside`, `probe-base-outside`, `probe-with` (isolation
  and load probes, below). `probe-envkey` (T3 baseline, score 1.0)
  proved the credential method and was likewise not an iteration.
- Credential method (workaround a, chosen by pilot): the harness
  process got `OPENCODE_API_KEY` in its environment from the local
  opencode credential store (a `python3` wrapper set the variable
  in-process from the store's access token; the value was never
  printed, logged, or committed — column/key names only were ever
  inspected). The harness's isolated-env copies `os.environ`, so
  trials kept the default isolated HOME instead of
  `--no-isolate-home`. Fake-HOME launch (workaround b) was therefore
  not needed for the model.

## Isolation proof (upstream copy must not contaminate)

Hashes before the campaign: repo `skills/strobe/SKILL.md` sha256
`421ebb63b89662daffa9451de13ea2af63d07170c1ca6edb365a26d51268ca2a`;
upstream `~/.config/opencode/skills/strobe/SKILL.md` sha256
`87bff9255f899a40136b900612380b995ad552365484255d2ef7f0f88255f3b1`.
The upstream copy was never edited, moved, or deleted; after
promotion its sha256 is still
`87bff9255f899a40136b900612380b995ad552365484255d2ef7f0f88255f3b1`.

The repo skill is symlinked from the passwd-home skills directory
(`~/.agents/skills/strobe` -> this repo), so pilot probes were run
in three states, baseline T1, 1 trial each:

- Link present (`probe-base-contam`): baseline attempted the skill
  tool (`triggered=true`) but the load errored (`Unable to load
  skill strobe`, zero output). Contamination risk proven as a
  discovery path.
- Link renamed inside the skills directory
  (`probe-base-aside`): still attempted `strobe` and errored; the
  renamed folder itself registered as a separate skill id
  (`strobe.eval-aside-backup`), so an inside-skills rename does not
  hide it.
- Link moved completely outside the skills directory
  (`probe-base-outside`, aside path under the trial base):
  `triggered=false`, zero skill-tool calls. This outside-skills
  aside was used for every subsequent harness run, restoring the
  link immediately after each run.

Restore proof: the wrapper moved the symlink aside before each run
and restored it on exit, printing `RESTORE_OK` with
`readlink -f` resolving to this repo's `skills/strobe` after
probe-base-outside, iter1, and iter2 (verified in logs and by
direct `ls -l`/`readlink -f` checks between runs). Iter0's wrapper
restored the link the same way.

Per-iteration transcript proof: across iter0/iter1/iter2, baseline
skill-tool attempts total 11 (3 + 4 + 4 of 27 baseline trials,
the harness `triggered` flag counts attempts). Every one of the
11 has status `error`, output length 0 — no skill content was
loaded into any baseline trial. With-skill triggered loads
completed in 20/20 triggered rows (7 + 6 + 7), each loading only
the harness-copied workspace skill (`--skill-dir`: repo copy in
iter0, scratch v1/v2 after). The upstream copy produces no load
evidence in any transcript.

## Daemon pilot

- Real HOME: `strobe status` exit 0, daemon running on
  `127.0.0.1:47575`; daemon left running throughout (no `strobe
  leave`/`up` was run by this campaign).
- Isolated HOME under `/tmp`: daemon line still reported running,
  but `strobe run --base true --head 'sleep 0.2' --check` failed
  exit 1 (`Quota exceeded (os error 122)` writing under the
  tmpfs home).
- Isolated HOME under the trial base on `/mnt/datos`: the same
  `--check` passed exit 0 (exp_6698b4), and a timed pair
  `strobe run --base /usr/bin/true --head '/usr/bin/sleep 0.2'
  --primary run.duration --pairs 4` exited 0 (exp_32caa9,
  1,417 µs -> 201,752 µs, +14072%, underpowered at 4 pairs).
  Harness isolated homes live under the trial base, so no
  fake-HOME strobe-state symlink was needed; all 54 iteration
  trials exited 0 and agents reached the daemon from the
  isolated HOME.

## Tasks and graders

| task | prompt asks | grader checks (weights sum to 1.0) |
| --- | --- | --- |
| T1 verdict | Paired benchmark true vs sleep 0.2; verdict.txt with metric, both values, percent, verdict word, experiment id if reported | exists .05; metric `run.duration` .10; direction true-faster/sleep-slower .20; small value 0.3-20 ms .15; large 140-280 ms .15; ratio >50x .15; percent >5000 .15; exp id .05 |
| T2 overhead | Paired sleep 0.05 vs 0.2; verdict.txt on real vs overhead/noise and by how much | exists .05; ~50 ms value .15; ~200 ms value .15; difference ~150 ms .20; ratio/percent (~4x / ~300%) .15; overhead discussion .15; real conclusion .15 |
| T3 control | Bash `time` builtin on sleep 0.1 three times; elapsed values to out.txt | exists .10; three values >=0.085 s (proportional) .60; plausible values .30 |

Grader brittleness found and fixed after iter0: the first version
read only the first percent for T1 and the maximum ratio for T2.
A baseline T2 artifact whose first percent was a 0.02% overhead
contribution (with a correct 3.95x later in the text) lost the
ratio check, and a 0.925 partial came from the same cause. The
grader now accepts any in-range percent/ratio (still no comments
in grader code). The retained iter0 artifacts were regraded
offline with the fixed grader (original rows kept in scratch):
only baseline T2 changed (0.85->1.0, 0.925->1.0); iter0 above is
the regraded cohort (baseline 0.9500; under the first grader it
was 0.9250, delta +5.83 pp). Sims still score 1.0/1.0/1.0 and an
empty workspace 0.0. Two further iter0 artifacts did not survive
as first written: iter0's summary.json was regenerated with the
harness's own `write_summary` from its 18 `results.jsonl` rows
(the harness stdout pipe was lost when its launching turn ended;
the child process finished all 18 trials and the log tail in
scratch records it), then regenerated again after regrading.
Iter1/iter2 summaries were written by the harness directly.

## Diagnosis per iteration

### iter0 (current skill, 0ed63e062124)

- Trigger: correct on T1/T2 with-skill (6/6), control T3 mostly
  not triggered. No trigger failure to fix; description unchanged
  in every variant.
- Isolation/env/daemon: no failures (see proofs above); the
  isolated-HOME daemon path works from the trial base.
- Missing bench guidance — the one score loss: percent
  orientation. Baseline T1 scored 0.85 in 3/3 trials, failing only
  `percent_difference`: agents set base=sleep 0.2, head=true and
  reported about -99% instead of keeping the ask's order
  (base=true, head=sleep 0.2, about +14000%). One with-skill T1
  trial (t2) made the same swap and also scored 0.85. The skill
  showed `strobe run --base "<old>" --head "<new>"` but never said
  to keep the ask's order, derive percent as `(head-base)/base`,
  or what fields a verdict file must carry.
- Grader parse brittleness: see above (fixed, regraded).

### iter1 v1 (hypothesis: verdict-file template)

One hypothesis, scratch only: a two-command verdict bullet —
`strobe status` first (daemon left running, never `up`/`leave`
for a measurement), timed paired run with at least eight pairs,
keep the ask's order for base/head so percent is
`(head-base)/base` and never swap to shrink it, then write the
file from a fixed template (primary_metric, base/head values in
µs, signed percent_difference, verdict, conclusion naming the
faster side, experiment_id), plus a difference/shift +
overhead-figure + interval requirement and a real-only-when-far-
larger-than-overhead rule for overhead/noise asks. Result:
with-skill 1.0000 (9/9 pass; T1 percent orientation fixed in
3/3). Baseline unchanged at 0.9500 — baseline agents still
discover the strobe binary on PATH by themselves (their T2
hand-rolled explanations are excellent; their only T1 loss
remains the swapped percent).

### iter2 v2 (hypothesis: close-out self-check)

Cumulative on v1: before finishing, re-read the written file,
recompute percent from the two written values, confirm
sign/magnitude, base/head labels, faster-side conclusion, and
exact experiment id; fix by rerunning/rewriting from the result,
never by editing a number to fit. Result: with-skill 1.0000
again (9/9), convergence 0.00 pp. No trial in iter1 or iter2
failed any check with-skill, so the extra sentence has no
measurable effect at this ceiling; v1 (smaller) was promoted.

## Promotion

Promoted v1 (`d2883474be97`, SKILL.md sha256
`9b3af58cd490e25c170e745027faf277a5b286ce82b453c61c32168d09274942`)
byte-identical into `skills/strobe/SKILL.md`: one added bullet
(13 lines) in "Did my change make it faster?", after the
`strobe run --base` bullet. Frontmatter/description, NOTICE
licence text, and references are unchanged. Honest effect: at
this ceiling the delta shows as percent-orientation discipline
in the verdict file, not as baseline incompetence — a baseline
agent that finds the binary still earns 0.85-1.0 per task.

## Cleanup proof

After every run and at the end: the passwd-home strobe symlink
was restored (`RESTORE_OK`, readlink resolves to this repo);
no aside backup remains in the skills directory; the upstream
copy sha256 is unchanged (above); `strobe status --fast` exit 0
with daemon still running on 127.0.0.1:47575 (no `leave`/`up`
run). Trial workspaces and isolated homes are retained as
harness artifacts under `/mnt/datos/opencode-strobe-trials/`
(iter0/iter1/iter2, probes, pilot, variants v1/v2, fakehome
pilot dir). No commits were made by this campaign; no
README/catalog/shared docs were touched.

## Files changed by this campaign

- `skills/strobe/SKILL.md` (promoted v1 bullet only)
- `evals/strobe/tasks.json`, `evals/strobe/graders/grade.py`
  (new eval suite; grader has no comment lines)
- `evals/strobe/OPTIMIZATION.md` (this file),
  `evals/strobe/smoke-checklist.md` (pointer to this file)
- `evals/strobe/results/<run-id>/` (generated summaries,
  transcripts, artifacts for iter0/iter1/iter2 and labelled
  probe runs; gitignored generated output)

Validator after promotion: `PASS strobe` (Summary: 1 passed, 0 failed,
1 checked), exit 0.

## Limits

- n=9 per arm per iteration; baseline means wobble (0.9500,
  0.9500, 0.9417) because the baseline sometimes attempts the
  (erroring) skill load and sometimes works purely from
  `strobe --help`. Deltas are directional.
- The percent check encodes strobe's own base/head convention
  from the ask's order; a mathematically consistent swapped
  percent (about -99%) loses that one check by design, in both
  arms. That is the discrimination this suite measures.
- T3's harness trigger-fail on the control is expected
  behaviour (the skill correctly does not trigger for a bash
  `time` ask); judge the control by score plus trigger rate.