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
  validation JS, fixture difference, secondary outputs).
- oracles/T1..T6 - minimal hand-authored workspaces that pass grade.py
  for each task (T5 oracle ships fixture/input.html plus the redesigned
  output and its baseline snapshot). They prove the grader is passable;
  the model never sees them.
- runner.py - the trial runner (see below).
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
   workspace; if it still does not trigger it is recorded honestly as
   pass=false, trigger_fail=true. Triggering is never assumed.
5. The artifact is graded by grade.py logic (imported, same code path
   as the CLI). One row per trial is appended to results.jsonl with
   run_id, task, arm, variant (skill tree sha256 short hash, or
   baseline-none), trial, seed (20261211), triggered, pass, pass_rate,
   checks, audit (null), time_s, exit, workspace and evidence paths.
   Transcript and artifact are copied into the results dir.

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
seed 20261211, stdlib only).

## Grading limits (honest)

- Interactive behaviour (price toggle swap, table filter, form error
  display, keyboard paging) is graded statically: presence of the
  control, both data sets and a JS handler. No headless-browser probe
  runs in this suite yet; a page whose handler is broken but present
  would pass those checks. This is the known gap, not a hidden one.
- Static gates cannot judge visual quality. They measure contract
  compliance (standalone file, required facts, no emoji/external), which
  is what the skill's output contract pins down. Visual judgement would
  need a separate rubric/judge arm and is out of scope here.
- n is small by design (3 trials/arm standard): treat deltas as
  directional unless the bootstrap CI excludes zero.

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
