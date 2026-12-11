# evals/design

Deterministic eval suite for the ported design skill. Paired design: every
task runs once without the skill (baseline) and once with it, same
instruction, same model settings, isolated workspace per trial. The delta
is the skill's contribution.

## Layout

- tasks.json - task config: instruction file, output path, required
  strings, shared contract, per-task gates (instructed facts only).
- instructions/T1.md .. T6.md - the exact prompt sent verbatim to both
  arms. Realistic user phrasing ("Create a standalone HTML design
  file... save to the workspace at prototypes/..."), never "use skill X".
- fixtures/T5/input.html - flawed input page for the redesign task.
- grade.py - deterministic stdlib grader. CLI:
  python3 grade.py --task T1 --workspace DIR
  prints JSON {pass, checks[{name,passed,evidence}], pass_rate}.
  Shared contract: output exists, lang attr, h1, inline <style>, :root
  custom properties, minimum inline SVG count, no external resources
  (http(s)/protocol-relative in link/script/img/etc, url(http, @import),
  no type=module, no fetch/XHR, no parent-directory paths, no emoji
  pictographs. Per-task gates come from tasks.json (required strings,
  regexes, table rows, slides/notes counts, label-to-control matching,
  validation JS, fixture difference, secondary outputs). With --v2 it
  also runs the rendered audit and the interaction probe (below) and
  pass means static AND audit must-fix total 0 AND probe pass. Without
  --v2 behaviour is the unchanged v1 static grader.
- oracles/T1..T6 - minimal hand-authored workspaces that pass grade.py
  for each task (T5 oracle ships fixture/input.html plus the redesigned
  output and its baseline snapshot). They prove the grader is passable;
  the model never sees them.
- runner.py - the trial runner (see below). --grade-v2 (default on)
  grades each artifact with the v2 audit+probe path; --no-grade-v2
  keeps fast static-only grading.
- probe.mjs - headless-Chromium interaction probe (playwright-core or
  playwright; /usr/bin/chromium or bundled browser). CLI:
  node probe.mjs --task T2 --file ARTIFACT.html
  prints one JSON line {task, pass, applicable, probe_error, evidence,
  error}; exit 0 pass, 1 assertion failed, 2 infra unavailable
  (inconclusive, never a silent pass). T2 drives the billing toggle to
  the annual prices, T3 applies a status filter and requires fewer
  visible rows, T4 submits empty (inline errors must appear) then valid
  data (success region must appear), T6 presses ArrowRight (current
  slide must change). T1/T5 have no probe (audit/static only).
- results-summary-v2.json - committed summarized v2 regrade of the
  base1 + skillv0 artifacts (numbers only, no transcripts).
- aggregate.py - reads results and writes summary.json + a markdown table.
- results/<run-id>/ - raw per-run evidence (git-ignored): results.jsonl
  (one row per trial), summary.json, trials/<task>-<arm>-t<n>/
  (transcript.jsonl + graded artifact copies).

## Tasks

- T1 landing-create: prototypes/faro-analytics.html (fictional SaaS
  landing, hero+CTA, >=3 features, pricing, FAQ, demo data labelled).
- T2 pricing-toggle: prototypes/nimbus-pricing.html (3 plans, exact
  monthly 19/49/99 EUR/mo and annual 190/490/990 EUR/yr prices, toggle
  swaps prices, featured plan marker).
- T3 dashboard: prototypes/clarity-ops.html (4 KPI cards, >=8-row orders
  table with seeded ids ORD-1042..ORD-1049, inline SVG bar chart, status
  filter).
- T4 form-validation: prototypes/alta-registro.html (labelled fields
  nombre/email/plan/terms, inline validation errors, success region).
- T5 redesign: fixture/input.html in, prototypes/redisenada.html out,
  brand/product names/prices preserved verbatim, original snapshot at
  prototypes/redisenada-baseline.html, external font and emoji removed.
- T6 deck: prototypes/pitch-lumen.html (6 section.slide slides, page
  numbers, aside.notes per slide, keyboard paging, print CSS).

## Running

From the repo root, the lever is:

    scripts/run-evals.sh design [--arm both|with_skill|without_skill] [--skill-dir PATH] [--tasks T1,T2] [--trials N] [--jobs N] [--run-id ID]

Defaults: --arm both --trials 3 --jobs 3. Example smoke test (one task,
one trial per arm):

    scripts/run-evals.sh design --tasks T2 --trials 1 --jobs 2 --run-id smoke1

Standard suite: 6 tasks x 3 trials x 2 arms = 36 trials. With-skill
trials following the skill (including its audit step) take much longer
than baseline trials, so expect a full run to take tens of minutes.

## How a trial works

1. Fresh isolated workspace under /tmp/opencode/eval-trials/<run-id>/.
   Baseline arms get nothing extra. With-skill arms get a real copy of
   the skill at .agents/skills/design (318 files, ~5 MB).
2. T5 also gets fixture/input.html copied into the workspace.
3. opencode run --format json --auto "<instruction>" runs in the
   workspace (900s timeout); the JSON transcript is captured.
4. The transcript is parsed for a skill-tool invocation of design.
   A with-skill trial that does not trigger is retried once in a fresh
   workspace; if it still does not trigger, trigger_fail=true is recorded
   separately from the artifact outcome. Triggering is never assumed.
5. The artifact is graded by grade.py logic (imported, same code path
   as the CLI). With --grade-v2 (default) the row's primary pass is the
   v2 artifact pass (static AND audit AND probe); static_pass,
   audit_mustfix, probe {pass, applicable, probe_error, evidence} and
   end_to_end_pass (artifact pass AND (baseline arm OR triggered)) are
   recorded alongside the v1 fields (pass_rate, checks). Trigger failure
   no longer forces pass=false: pass measures the artifact,
   end_to_end_pass measures the full path, and the triggered rate is
   reported separately. The primary artifact rate is intention-to-treat:
   every assigned trial counts, triggered or not. One row per trial is
   appended to results.jsonl with run_id, task, arm, variant (skill tree
   sha256 short hash, or baseline-none), trial, seed (20261211),
   triggered, trigger_fail, pass, static_pass, audit_mustfix, probe,
   end_to_end_pass, pass_rate, checks, audit, time_s, exit, workspace and
   evidence paths. Transcript and artifact are copied into the results
   dir. v2 grading adds roughly 15-30 s per trial (audit about 9 s at two
   widths, probe a few seconds).

Note on seeds: the fixed seed is recorded per row for reproducibility of
the analysis (bootstrap, task sampling); opencode run exposes no seed
flag, so model sampling itself is not seed-controlled. Recorded, not
hidden.

## Aggregating

    python3 evals/design/aggregate.py --results evals/design/results/<run-id>/results.jsonl --out evals/design/results/<run-id>/summary.json

Or --baseline FILE --with-skill FILE for two separate result files.
Reports per-arm micro and task-macro pass rates, SEM, Wilson 95% CI,
pass@1, delta in percentage points, normalized gain, a per-task table,
and a paired bootstrap CI for the delta (resamples tasks, 10000 reps,
seed 20261211, stdlib only). For v2 rows it also reports the artifact
primary rate (mean of pass), the triggered rate and the end-to-end rate
per arm, plus per-task artifact means.

## Grading limits (honest)

- Interactive behaviour is probed in headless Chromium (probe.mjs):
  the billing toggle must actually swap to the annual prices, the status
  filter must actually narrow the visible rows, empty form submit must
  show inline errors and a valid submit must show the success region,
  and ArrowRight must change the current slide. In the first v2 regrade
  (36 artifacts) every applicable probe passed in both arms (24/24), so
  interaction correctness is currently saturated too; the audit gate is
  what discriminates (see the v2 regrade section). Probe infra failure
  is reported as probe_error/inconclusive, never as a pass.
- The v2 audit runs at 1440 and 390 px for pages (decks at the audit's
  native 1920). Extra intermediate widths for T2/T3 (1024/768) are not
  yet part of the gate; add them only with a regrade.
- Static gates cannot judge visual quality. They measure contract
  compliance (standalone file, required facts, no emoji/external), which
  is what the skill's output contract pins down. Visual judgement would
  need a separate rubric/judge arm and is out of scope here.
- n is small by design (3 trials/arm standard): treat deltas as
  directional unless the bootstrap CI excludes zero.

## v2 regrade (premise test)

The v1 premise - that the static contract grader discriminates skill
value - failed its direct test. Under v1 the baseline arm scored
18/18 binary pass (static artifact pass rate 1.0 on every trial) while
the with-skill arm scored 14/18 binary pass only because the old runner
forced pass=false on trigger failure; its static artifact pass was
17/18 (one T2 trial computed the annual prices in JS instead of
carrying the literal strings) and its runner micro pass rate was
0.9933 against a binary 0.7778. A grader at ceiling in the baseline arm
cannot measure a skill delta.

All 36 existing artifacts (base1, skillv0) were regraded in place under
v2 (static AND audit must-fix total 0 AND probe pass) with no new
trials and no skill edits. Summarized numbers are committed in
results-summary-v2.json; per-artifact detail sits in each trial's
grade-v2.json under the git-ignored results tree.

| arm | static | audit pass | probe (applicable) | v2 artifact | triggered | end-to-end |
| --- | --- | --- | --- | --- | --- | --- |
| without_skill (base1) | 18/18 | 5/18 | 12/12 | 5/18 | 0/18 | 5/18 |
| with_skill (skillv0) | 17/18 | 15/18 | 12/12 | 15/18 | 14/18 | 14/18 |

Per-task v2 artifact pass (of 3): baseline T1 0, T2 1, T3 0, T4 1, T5 3,
T6 0; with-skill T1 3, T2 2, T3 2, T4 3, T5 3, T6 2. V2 discriminates,
and the discriminating gate is the rendered audit, not the probe:
every applicable interaction probe passed in both arms. Baseline audit
failures (deduped hint occurrences summed over artifacts): edge 28,
smallText 23, lowContrast 22, textCollision 21, tightLeading 11,
canvasBounds 4, horizontalOverflow 3, consoleError 1. With-skill:
smallText 18, lowContrast 9, textCollision 4, tightLeading 2. Zero
artifacts were inconclusive (audit and probe infra ran on all 36).

Primary metric going forward: v2 artifact pass rate (intention-to-
treat over assigned trials). Report triggered rate and end-to-end rate
alongside it; never fold trigger failure into the artifact pass.

## Leakage guard

Task magic strings (FaroAnalytics, Nimbus, Clarity Ops, ORD-1042...,
TallerLumen, the T5 product names, Lumenfield, output file names) must
not appear in skills/design. Preflight:

    grep -ri "FaroAnalytics" skills/design

(repeat per string; all absent at suite build time, verified by grep).

## Convergence rule

Stop optimizing a skill when iteration-to-iteration change is < 1
percentage point after at least 2 iterations. Two flat iterations in a
row means further edits are noise, not signal. (Same rule as the root
README; restated here so the eval dir is self-contained.)

## Oracles

Verify all six oracles still pass after any grader change:

    for t in T1 T2 T3 T4 T5 T6; do python3 evals/design/grade.py --task $t --workspace evals/design/oracles/$t; done

Under v2 all six oracles pass audit (must-fix total 0) and probe:

    for t in T1 T2 T3 T4 T5 T6; do python3 evals/design/grade.py --task $t --workspace evals/design/oracles/$t --v2; done
