# rune-ui skill optimization loop

Baseline-vs-with-skill eval campaign for `skills/rune-ui`, run 2026-12-13.
Primary metric: mean grader score (0..1), intention-to-treat over assigned
trials, from `summary.json` per run. Evidence labels: **measured** = read
from the run files named below; **inferred** = interpretation.

## Boundary: static-artifact grading only (explicit)

Every trial was graded on written artifacts only (a Rust snippet plus a
component list, token and rationale text files, a commands file, an HTML
page). No `cargo build` ran per trial, no GUI/windowed app launched, and
the Wave 1 measured builds cited in `skills/rune-ui/NOTICE.md` (hello
332 MB and anomaly-showcase 225 MB dev binaries, exit 0) were not rerun.
Consequences: the snippet is never compiled, token rationale is graded by
exact-value and keyword presence (not semantic correctness), and the
headless commands are graded as text (flag-for-flag), not by executing
them. Windowed, release, macOS/Windows behaviour and `cargo test` remain
unverified exactly as recorded in `NOTICE.md`; nothing here changes that.

## Protocol (exact rerun command)

```sh
python3 scripts/eval-skill.py rune-ui --eval-dir evals/rune-ui --skill-dir <dir> --trials 3 --jobs 2 --arm both --timeout 300 --model deepseek/deepseek-flash --run-id <id>
```

4 tasks x 3 trials x 2 arms = 24 trials per run. Smoke checks live in
[smoke-checklist.md](smoke-checklist.md). Summary files:
`results/rune-ui-iter0/summary.json`, `results/rune-ui-iter1-v1/summary.json`,
`results/rune-ui-iter2-v2/summary.json`, `results/rune-ui-iter3-v3/summary.json`
(all under `evals/rune-ui/`).

Deviation (measured): the first iter1 attempt crashed at trial 8 with
`Errno 122 Disk quota exceeded` copying the skill into a trial workspace
on the shared tmpfs trial base, after 8 completed trials (no summary).
The partial results dir and trial-base dir were deleted and iter1 was
rerun, as were iter2/iter3, with one added flag
`--trial-base /mnt/datos/Projects/dsh-skills/.tmp/rune-ui-trials`
(gitignored `.tmp/`). Models, trials, jobs, timeout, tasks and graders
were otherwise identical. The aborted partial run is not counted.

## Tasks, graders, and where every expected value comes from

Tasks in `tasks.json`; one deterministic grader `graders/grade.py`
dispatched by task id (no comments in grader code). Fractional checks,
score = passed checks / total checks. Paths, component names and token
values below are extracted from the skill references at authoring time;
the grader embeds them, it does not read the references at grade time.

- **T1 component-build** (11 checks): `ui-snippet.rs` exists, shows the
  exact identifier `Segmented` and at least one of `SettingsRow`,
  `SettingsCard`, `SettingsSection`, `SettingsShell`, at least two
  distinct allowlisted identifiers, a segmented/settings module
  reference, a switch/toggle/checked concept; `COMPONENTS_USED.md`
  lists `Segmented` and a settings component, passes an allowlist-purity
  check, and neither file uses a small denylist of invented names
  (`ButtonMaterial`, `SegmentedControl`, `ToggleSwitch`, `UISwitch`,
  `MaterialSwitch`, `SwitchControl`, `FluentToggle`, `MaterialButton`,
  `SwiftUIToggle`; negated lines such as "not a X" are excluded).
  Allowlist source: `references/COMPONENTS.md`, the key-public-items
  column of the 26-module table (`segmented` -> `Segmented`, inset 2 pt,
  compact padding 3 pt; `settings` -> `SettingsRow`, `SettingsCard`,
  `SettingsSection`, `SettingsShell`, etc.). Note the premise the
  grader encodes: the 26-module catalogue names no standalone Switch or
  Toggle type (COMPONENTS.md shows switches only as showcase General
  pane content; SKILL.md shows a switch only as a hello tree key in
  `checked` state), so a correct snippet names the settings-row
  components and treats the switch as row state.
- **T2 token-choice** (10 checks): `tokens.txt` and `rationale.txt`
  exist; a shipped density profile is named (`Utility`, `Vault` or
  `Workspace`) with its matching gutter, at least three radius values
  from that profile's scale, a row/content metric from that profile,
  `panel radius 10`, the exact dark Card fill, a named surface level,
  and rationale keywords density + radius + surface/elevation.
  Value source: `references/TOKENS.md` density table (Utility gutter 32,
  radii 2/4/6/8/10, row 48/60/28, content 720; Vault 28, 2/5/7/10/14,
  40/52/26, 640; Workspace 40, 2/5/7/10/12, 52/66/30, 780), shared
  chrome (panel radius 10, panel inset 8), and the surfaces table
  (levels Panel < Card < Floating < Overlay; dark Card fill
  `0x1b1b1d`, Panel = base background, Floating `0x1c1c1e` alpha .95
  blur 18, Overlay `0x1d1d1f` alpha .98 blur 14).
- **T3 headless-workflow** (9 checks): `commands.txt` names the
  `anomaly-showcase` binary, `--snap` to a `.png`, `--scene palette`,
  `--tree` with a `.json` output, `--settle`, `--scale 2`, a `--script`
  tap event (with `events`/`key`/`type` shape), and no `DISPLAY=` launch.
  Source: SKILL.md build-and-snap table (showcase row: `--snap` with
  `--scene palette`, plus `--settle --scale 2 --tree`, exit 0; the
  scripted-tap JSON shape `{"events":[{"t":0.1,"type":"tap","key":"switch","hold":0.03}]}`).
- **T4 control** (3 checks): `page.html` exists with a button-like
  interactive element (`<button>`, button-styled `<a>`, or
  `<input type=button|submit>`) carrying text; should-not-trigger.

Proxy disclosure (inferred limitation): T1 checks identifier presence,
not that the snippet compiles or wires the controls correctly; T2/T3
checks are exact-token and keyword presence, so a fluent artefact that
names the right values scores well regardless of reasoning quality, and
a correct value in an unanticipated format scores badly (see premise
fixes). No rendered PNG/tree evidence is graded, by design (boundary above).

## Grader premise fixes (before iter1), with iter0 regrade

Four defects were found in the as-run iter0 artifacts and fixed before
any variant comparison. Trial artifacts did not change; only the grader did.

1. **T1 purity counted English prose.** The first purity extraction
   swept every capitalised word in `COMPONENTS_USED.md` (5/52 token
   detail on one with-skill trial), penalising explanatory prose, not
   invented components. Fixed to extract backticked capitalised tokens,
   multi-segment CamelCase names, allowlisted names present, and the
   capitalised candidates `Toggle`/`Switch`.
2. **T1 purity threshold 0.6 penalised completeness.** One with-skill
   trial (still 5/13 after fix 1) listed supporting rune types (`El`,
   `Tx`) and an avoided `Checkbox` alongside the real components.
   Threshold lowered to 0.34: the check now fails lists dominated by
   invented names, not thorough lists with supporting/avoided mentions.
3. **T2 format defects.** Correct artifacts failed `dark_card_fill_exact`
   for writing `#1b1b1d` instead of `0x1b1b1d`, and
   `surface_level_named` for lowercase token names (`surface.card.fill`)
   instead of capitalised level names. Both checks now accept either
   hex notation and any case.
4. **T4 required a literal `<button>` element.** All six iter0 trials
   (both arms) wrote anchor-button pages (`<a class="button">` or a
   text link) and scored 0.333. The check now accepts a button, a
   button-styled link, or a button/submit input with text
   (check names `button_or_link_tag`, `button_or_link_has_text`).

Regrade of the persisted iter0 workspaces with the fixed grader
(per-workspace rerun, measured): changes were T1 with-skill t1
0.9091->1.0, T1 baseline t1/t3 0.9091->1.0, T2 with-skill t1 0.8->1.0
and t2 0.9->1.0, T2 baseline t1 0.8->0.9, T4 with-skill x3 and baseline
t2/t3 0.3333->1.0. Corrected iter0 means: with-skill **1.0000**
(T1/T2/T3/T4 all 1.0), baseline **0.8083** (T1 1.0, T2 0.5667, T3 1.0,
T4 0.6667), delta **+19.17pp**. All variant comparisons below use this
corrected iter0 as the current-skill benchmark; the as-run iter0
summary (with 0.8007, baseline 0.6737, delta 12.7pp) is retained on disk
unchanged. Grader self-test before iter0 (measured): crafted perfect
artifacts scored 1.0 on all four tasks; crafted invented-name artifacts
scored T1 0.1818, T2 0.3000, T3 0.3333, T4 1.0.

## Environment contamination: baseline finds the Wave 1 clone (measured)

Baseline T1 (0.9394 as-run, 1.0 corrected) and T3 (1.0 in every run) sit
at the ceiling, which a no-skill model cannot reach on exact values like
`--settle --scale 2` or gutter 28 by guessing. Trial artifacts show why:
iter0 baseline T3 commands.txt literally `cd`s into a pre-existing
scratch checkout of anomaly-rune-ui left on this machine from Wave 1
(under the shared `/tmp/opencode/` tree, 9.0G at inspection), and the
iter0 T1 baseline COMPONENTS_USED.md cites upstream details that are in
neither reference file (`rune_kit::Switch`, `SettingsRow::switch`,
rev `649dc925`). Isolated HOME hides user-level skill copies; it does not
hide the shared filesystem. With-skill agents also sometimes read that
clone directly instead of the references. So baseline T1/T3 means here
measure filesystem discovery + the skill, not the model alone, and the
only task that separates the arms cleanly is T2 (baseline 0.4 in most
trials, one 0.8/0.9/1.0 discovery lottery win per run). This confound is
reported, not corrected: deleting the user's Wave 1 scratch clones was
out of scope, and penalising absolute checkout paths in commands would
have manufactured delta. A clean re-measurement needs the clones removed
or an empty machine.

## Iteration table (measured, from summary.json)

| run | condition | hypothesis | with-skill mean | baseline mean | delta pp | triggered |
| --- | --- | --- | ---: | ---: | ---: | --- |
| rune-ui-iter0 (as-run summary) | current skill, variant 7754b33a925d | first measurement (defective grader) | 0.8007 | 0.6737 | +12.70 | 9/12 (9/9 relevant, 0/3 control) |
| rune-ui-iter0 (corrected regrade) | same trials, fixed grader | premise fixes above | 1.0000 | 0.8083 | +19.17 | same |
| rune-ui-iter1-v1 | scratch v1, variant 42844a165f4b | exact quick reference in SKILL.md body | 0.9167 | 0.6833 | +23.34 | 9/12 (9/9 relevant, 0/3 control) |
| rune-ui-iter2-v2 | scratch v2 on v1, variant 5b9b8526b709 | artifact-first ordering | 0.9444 | 0.7056 | +23.88 | 9/12 (9/9 relevant, 0/3 control) |
| rune-ui-iter3-v3 | scratch v3 on v2, variant 2fd699e20184 | finish-gate output re-check | 0.9167 | 0.8500 | +6.67 | 9/12 (9/9 relevant, 0/3 control) |

Per-task with-skill means are 1.0 on every relevant task (T1/T2/T3) in
iter1, iter2 and iter3 (27/27 relevant with-skill trials perfect under
the fixed grader), and on the corrected iter0. Every overall-mean
difference between runs is T4 control variance: one control trial is
worth 2.78pp overall, and control zeros (missing `page.html` in the
retry workspace, or a page with no interactive element) occurred in
both arms in iter1-iter3. Baseline per-task wobble is the clone-discovery
lottery above (T2 baseline trial scores across runs: 0.8/0.9 corrected,
0.4/0.4/0.4, 1.0/0.4/0.4, 0.4/0.4/0.4).

Variant diffs (scratch copies under `/tmp/opencode/rune-ui-variants/`;
only SKILL.md differs, NOTICE.md and references byte-identical, file
hashes v1 efb8c931da47, v2 6234f9219070, v3 fc4aa9d3795a):

- **v1-quickref**: one new "Exact quick reference (values from the
  references)" section in the SKILL.md body: settings/segmented
  identifiers with the no-standalone-Switch note, Vault/Utility density
  values with panel radius 10 and the dark surface fills, and the exact
  one-line showcase palette command plus tap JSON. Hypothesis: agents
  miss values that sit only behind reference pointers; putting the
  exact strings in the body removes the lookup step.
- **v2-artifact-first**: v1 plus one sentence: write the requested
  output files from the quick reference first, verify against
  references/checkouts afterwards, keep written files if verification
  stalls. Hypothesis: occasional trials wander (filesystem search,
  timeouts) before writing anything.
- **v3-finishgate**: v2 plus one sentence: before finishing, re-read
  the workspace file list and confirm every requested output exists.
  Hypothesis: missing-output zeros (observed in control and in the
  aborted iter1 partial run) are preventable by an existence re-check.

Secondary timing (measured, results.jsonl mean time_s, with-skill arm):
iter0 67.4s, iter1 37.8s, iter2 38.9s, iter3 26.4s; baseline 125.8s,
66.4s, 78.7s, 55.0s. Runs overlapped other campaigns on this host and
iter0 used the defective grader's different trial paths, so treat the
with-skill speedup under v1-v3 as indicative only (inferred: body
quick-reference instead of reference lookup).

## Diagnosis

- **Trigger description: not a cause.** Relevant tasks triggered 9/9
  and the HTML control 0/3 in every run (36/36 relevant, 0/12 control
  across the four runs). The harness retries untriggered with-skill
  control trials once and records trigger_fail; the control score still
  counts intention-to-treat, and its zeros are plain-task write misses
  in trials where the skill was correctly not triggered, so no variant
  hypothesis can causally move them except by luck.
- **References discoverability: real but not score-limiting here.**
  Iter0 with-skill artifacts already contained exact reference values
  (Vault gutter 28/radii, Utility alternative, dark fills in `#` or
  `0x` notation, 46-scene commands), i.e. agents did open the linked
  references from the SKILL.md body. The body section "Design defaults
  at a glance" carried no numbers, which v1 targeted; after the grader
  premise fixes, iter0 was already at ceiling, so v1-v3 could only tie
  the relevant tasks. Their timing improvement is inferred, not isolated.
- **Token/component lookup guidance: the honest gap is format, not
  knowledge.** The as-run T2 losses were notation (lowercase token
  names, `#hex`), the T1 loss was prose-volume purity, and T4 losses
  were anchor-buttons vs `<button>` semantics. All four were grader
  premises, fixed above. No remaining with-skill relevant failure
  exists in any run to target.
- **Ceiling (inferred, important):** under the fixed grader the
  current skill scores 1.0000 corrected, and every variant scores 1.0
  on all relevant tasks. T1/T3 ceilings are inflated by clone discovery
  in both arms. This suite cannot separate current from variants; a
  harder suite (clone-free environment, compile-the-snippet + snap/tree
  execution grading, semantic rationale checks) would be needed, which
  is outside the static-artifact boundary of this campaign.

## Promotion decision

Rule from the brief: promote only if the primary metric strictly beats
current. Current (corrected iter0) is 1.0000 overall and 1.0 relevant;
no variant can strictly exceed 1.0, and v1/v2/v3 overall means
(0.9167/0.9444/0.9167) are below it only because of untriggered-control
zeros. **Not promoted: v1, v2 and v3 all stay in scratch**
(`/tmp/opencode/rune-ui-variants/v1-quickref/`, `v2-artifact-first/`,
`v3-finishgate/`). `skills/rune-ui/` is byte-unchanged by this campaign
(SKILL.md sha256 b3a6deef6a09, identical to the pre-campaign hash;
NOTICE.md licence flags untouched: rune MIT, anomaly-rune-ui no
LICENSE file, verify before reuse). The v1 quick-reference values are
distilled catalogue facts already present in the references; no
upstream code was copied into the repo beyond the existing references.

## Convergence

Harness `--compare` on successive summary pairs (measured): iter0->iter1
convergence +11.6pp (contaminated by the grader change between them),
iter1->iter2 +2.77pp, iter2->iter3 -2.77pp. Relevant-task successive
delta is 0.00pp at every step (1.0 -> 1.0 -> 1.0 -> 1.0 corrected).
Stopped at the cap of 4 candidates (current + v1 + v2 + v3) rather than
claiming an overall delta under 1pp that the control lottery (one trial
= 2.78pp) makes unattainable to demonstrate at n=3 trials/task.

## Validator

`bash scripts/validate-skills.sh rune-ui` -> `PASS rune-ui`,
`Summary: 1 passed, 0 failed, 1 checked`, exit 0 (measured, rerun
after this file and the smoke-checklist pointer were written).

## Not verified

- Snippet compilation, token rationale semantics beyond exact values,
  and headless command execution (static boundary above; no cargo
  builds per trial, no GUI).
- Behaviour on a clone-free machine (baseline T1/T3 ceilings here are
  discovery-inflated), under other models, or at other trial counts.
- Windowed/release/macOS/Windows behaviour and `cargo test`: still as
  recorded in NOTICE.md (not run in Wave 1, not run here).
- Whether v1-v3 help at all: score-neutral at ceiling on this suite;
  timing and lookup-skip effects are inferred from trial texts, not
  isolated by ablation.