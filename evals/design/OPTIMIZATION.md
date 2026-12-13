# Design skill optimization loop

Record of the measured optimization loop for the `design` skill:
premise test, grader v2, two optimization iterations, promotion
decisions, and the convergence calculation. Machine-readable numbers:
`results-summary-final.json` (this directory). Regrade source for the
first two arms: `results-summary-v2.json`.

Evidence labels used below:

- **Measured** — recomputed from the on-disk files named in
  `results-summary-final.json` (`results-summary-v2.json` records for
  the regraded arms; `results/<run>/results.jsonl` + `summary.json`
  for the v2-native runs), or from `git show` / `sha256sum` at
  HEAD `50c37af`.
- **Recorded** — the iteration hypothesis/decision as recorded for
  that run when it was made. Variant tree hashes are measured from
  `results.jsonl`; only Variant A's diff is in git (commit `50c37af`),
  the B/C/D variants exist only as run hashes + recorded intent.
- **Inferred / caveat** — interpretation. Flagged where it matters;
  in particular the convergence result at the 100% ceiling.

Canonical skill at the time of writing: **Variant A** — `SKILL.md`
sha256 `877b2f5c38fefd44ec3a9a4d5db63a267862f52485dbde299558111026c38bcf`
(measured, `sha256sum skills/design/SKILL.md`), skill-tree short hash
`a78ffdfaaf4f` (measured: the runner's `tree_hash(skills/design)`
recomputed today equals iter1A's recorded variant). Promoted in
commit `50c37af` ("feat: sharpen design skill trigger description").

## Primary metric and protocol

- **Primary metric:** v2 artifact pass rate — static contract pass
  AND rendered-audit must-fix total == 0 AND interaction-probe pass,
  intention-to-treat over assigned trials. Triggering is reported
  separately and never folded into the artifact pass. Secondary:
  triggered rate, and end-to-end rate (artifact pass AND, for
  with-skill arms, triggered).
- **Sample:** 6 tasks (T1–T6) × 3 trials = **n = 18 per arm/condition**,
  paired across arms/iterations: same tasks, same model settings,
  same opencode trial harness.
- **Seed:** `20261211` recorded per row for analysis reproducibility.
  Model sampling is **not** seed-controlled (`opencode run` exposes
  no seed flag) — recorded, not hidden.
- **Graders:** deterministic (static contract in `grade.py`,
  rendered audit via the skill's `scripts/audit.mjs`, interaction
  probe in `probe.mjs` under headless Chromium). No LLM judge —
  deterministic grading was available, so none was used.
- **Lever:** `scripts/run-evals.sh design` (see root `README.md`).

## Premise: the v1 static grader was at ceiling

Measured (v1 runs `base1` / `skillv0`, `results.jsonl` +
`results-summary-v2.json:premise_v1`):

| arm (v1) | static artifact | binary pass | note |
| --- | --- | --- | --- |
| baseline (no skill) | 18/18 | 18/18 | micro pass rate 1.0 |
| with-skill v0 | 17/18 | 14/18 | binary 14/18 only because the v1 runner forced `pass=false` on trigger failure (4 trigger fails); runner micro pass rate 0.9933 vs binary 0.7778 |

The v1 premise — that the static contract grader discriminates skill
value — failed its direct test: a grader at ceiling in the baseline
arm cannot measure a skill delta (inferred conclusion from the
measured 18/18 above).

**Premise test (measured):** the same 36 artifacts were regraded
under grader v2 with no new trials and no skill edits
(`results-summary-v2.json`). V2 discriminates: baseline 5/18 vs
with-skill v0 15/18 (below). The discriminating gate is the rendered
audit, not the probe: every applicable probe passed in both arms
(12/12 applicable each), and static pass was 18/18 vs 17/18.

## Grader v2 definition

Artifact pass = **static AND audit AND probe**:

- **Static:** `grade.py` contract checks (output exists, lang, h1,
  inline style, `:root` vars, minimum SVG, no external resources /
  `type=module` / fetch / parent paths / emoji, plus per-task gates
  from `tasks.json`).
- **Audit:** rendered page must-fix total == 0 at 1440 and 390 px
  for pages; the T6 deck uses the audit's native 1920.
- **Probe:** interaction check on T2 (billing toggle), T3 (status
  filter), T4 (empty/valid submit), T6 (ArrowRight paging). T1/T5
  have no probe (audit/static only). Probe infra failure is
  inconclusive, never a pass.

All six oracles pass v2 (recorded in `results-summary-v2.json`).

## Iteration table

Measured artifact/triggered/e2e counts and times; Wilson 95% and
SEM recomputed per arm from the binary artifact indicator (see
"Uncertainty"). Deltas are exact-fraction percentage points.
Hypotheses are as recorded for each run (Variant A's wording is
confirmed by the `50c37af` diff).

| condition | hypothesis | artifact % (n=18) | Δ vs baseline | Δ vs previous best | triggered % | e2e % | mean time |
| --- | --- | --- | --- | --- | --- | --- | --- |
| baseline v2 (regraded) | no-skill control | 27.8% (5/18) | — | — | 0.0% (0/18) | 27.8% | 61.2 s* |
| with-skill v0 (regraded) | ported design skill, unmodified | 83.3% (15/18) | +55.6 pp | — (first best) | 77.8% (14/18) | 77.8% | 178.6 s* |
| **iter1 A** | frontmatter trigger rewrite + "When to use" body section | **100% (18/18)** | **+72.2 pp** | **+16.7 pp** (vs v0) | 100% (18/18) | 100% | 181.8 s |
| iter1 B | body-only mandatory workflow, frontmatter unchanged | 77.8% (14/18) | +50.0 pp | −5.6 pp (vs v0) | 83.3% (15/18) | 77.8% | 135.9 s |
| iter2 C | A + Delivery gate checklist | 100% (18/18) | +72.2 pp | 0.0 pp (vs A) | 100% (18/18) | 100% | 212.2 s |
| iter2 D | A frontmatter only, body section trimmed | 100% (18/18) | +72.2 pp | 0.0 pp (vs A) | 100% (18/18) | 100% | 212.5 s |

\* Baseline/v0 mean time is the v1-run trial `time_s` from their
`results.jsonl`; the v2 regrade added no trial time. Iter1/iter2
times are v2-native run `time_s`. Variant tree hashes (measured):
v0 `0f80b0326e0b`, A `a78ffdfaaf4f`, B `50add107a30c`,
C `cef7ec003e95`, D `9e8454f94808`, baseline `baseline-none`.
Supplemental measured gates: static/audit/probe-applicable —
baseline 18/5/12-of-12, v0 17/15/12-of-12, A 18/18/12-of-12,
B 17/15/12-of-12, C and D 18/18/12-of-12.

## Promotion decisions

Rule applied: promote only a strict improvement over the previous
best on the primary metric (recorded); a tie keeps the incumbent
(simpler, already-canonical A).

- **Iter1 A → PROMOTED** (`50c37af`). 100% vs previous best 83.3%
  (+16.7 pp), triggered and e2e both 18/18. Its diff adds the
  trigger rewrite plus the "When to use this skill" body section.
- **Iter1 B → not promoted.** 77.8%, −5.6 pp vs previous best.
- **Iter2 C → not promoted.** Ties A at 100% (0.0 pp); mean time
  higher (212.2 s vs A's 181.8 s).
- **Iter2 D → not promoted.** Ties A at 100% (0.0 pp); mean time
  higher (212.5 s). Trimming the body bought nothing measurable.

Final canonical = Variant A (see header for sha256/tree hash).

## Convergence

Rule (root `README.md`): stop when iteration-to-iteration change is
< 1 percentage point after at least 2 iterations, with at least
2 variants per iteration.

- Iter1 (2 variants): best improvement over previous best =
  A 100.0% − v0 83.3% = **+16.7 pp** → not converged.
- Iter2 (2 variants, both based on A): best improvement =
  100.0% − 100.0% = **0.0 pp < 1.0 pp** → formally met after
  2 iterations.

**Ceiling caveat (inferred, important):** at 100% no variant can
strictly beat the previous best, so the iter2 improvement is capped
at 0.0 pp and convergence is **partly ceiling-forced**. It is not
proof that A, C and D are equivalent — on this suite at n=18 they
are indistinguishable, and a harder suite (or a visual-quality
judge, which v2 does not have) might separate them.

## Uncertainty

Wilson 95% (z=1.96) and SEM recomputed per arm with python stdlib,
from the binary artifact passes: Wilson via `aggregate.py`'s
`wilson()` formula on the artifact indicator; SEM via its `sem()`
(sample SD / √n) on the 0/1 indicator. Do **not** copy the
`wilson95`/`sem` stored in each run's `summary.json` for the
regraded arms — those are v1 `pass`/`pass_rate`-based (e.g. base1's
stored [0.8241, 1.0] is its v1 18/18; skillv0's stored SEM 0.0067 is
pass-rate-based). The [0.8241, 1.0] interval is correct only for an
18/18 arm at n=18.

| condition | artifact | Wilson 95% | SEM (binary) |
| --- | --- | --- | --- |
| baseline v2 | 5/18 (27.8%) | [0.1250, 0.5087] | 0.1086 |
| with-skill v0 | 15/18 (83.3%) | [0.6078, 0.9416] | 0.0904 |
| iter1 A | 18/18 (100%) | [0.8241, 1.0000] | 0.0000 |
| iter1 B | 14/18 (77.8%) | [0.5478, 0.9100] | 0.1008 |
| iter2 C | 18/18 (100%) | [0.8241, 1.0000] | 0.0000 |
| iter2 D | 18/18 (100%) | [0.8241, 1.0000] | 0.0000 |

SEM = 0 at the ceiling is in-sample arithmetic (no variance in 18/18
identical outcomes), not zero uncertainty — the Wilson lower bound
of 0.8241 is the honest statement of what 18/18 at n=18 proves.

## Leakage and isolation guardrails

- Task magic strings must not appear in `skills/design`. Recomputed
  for this record (grep -riF, 0 hits each): `FaroAnalytics`,
  `Nimbus`, `Clarity Ops`, `ORD-1042`, `TallerLumen`, `Lumenfield`,
  and all six output file names. (The bare word "clarity" occurs in
  upstream skeleton text; it is not the magic string "Clarity Ops".)
- Instructions use realistic user phrasing and never name the skill;
  oracles are never shown to the model.
- Isolated workspace per trial; baseline arms get nothing extra,
  with-skill arms get a copy of the skill at `.agents/skills/design`;
  transcripts are parsed for an actual skill invocation (triggering
  is never assumed), with one retry on non-trigger then
  `trigger_fail` recorded separately (v1) / triggered reported
  separately from artifact pass (v2).

## Limitations

- **n=18 per arm is a screening sample.** Wilson intervals are wide
  (even 18/18 only bounds the true rate above 82.4%); treat small
  deltas as directional.
- **No separate holdout.** The same 6 tasks drove the iteration
  decisions and the final estimate, so selection/overfitting risk
  remains (inferred).
- **No visual-quality judge.** Static + audit + probe only: must-fix
  audit hints (contrast, collisions, overflow…) are measured;
  aesthetics beyond them are not. The probe was saturated
  (12/12 applicable in every arm here), so the audit gate is what
  discriminated.
- **Model sampling unseeded** (see seed note above).
- **Harness proxy (earlier runs).** deepseek-harness loading in the
  earlier eval runs was proxied by the `.agents/skills` copy inside
  the opencode trial harness; real deepseek-harness behaviour was
  not tested in those runs. The native deepseek-harness run below
  supersedes the harness-loading evidence for that limitation.
- **Mixed provenance.** Baseline/v0 v2 numbers are a regrade of
  v1-run artifacts (`results-summary-v2.json` is the source);
  iter1/iter2 numbers are v2-native runner runs. Both go through
  the same v2 grader definition above.

## Final fresh verification (post-iteration)

Measured: a fresh both-arm run after the iteration loop,
`results/finalverify/results.jsonl` (36 rows; canonical HEAD at run
`50c37af`, docs commit `525d99f` since). With-skill variant tree
hash `a78ffdfaaf4f` (canonical A), baseline `baseline-none`. This
run postdates the convergence decision above and does not change
it (see Conclusion below).

| arm (fresh) | T1 | T2 | T3 | T4 | T5 | T6 | artifact | triggered | e2e | Wilson 95% | SEM (binary) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | 0/3 | 2/3 | 0/3 | 3/3 | 2/3 | 0/3 | 7/18 (38.9%) | 0/18 | 7/18 | [0.203, 0.6138] | 0.1182 |
| with-skill (canonical A) | 2/3 | 3/3 | 2/3 | 3/3 | 3/3 | 3/3 | 16/18 (88.9%) | 15/18 (83.3%) | 15/18 | [0.672, 0.969] | 0.0762 |

Static pass was 18/18 in both arms and the probe passed 12/12
applicable in both arms, so the audit gate again discriminated
(measured). Mean trial time: baseline 57.1 s, with-skill 153.8 s
(measured). With-skill failures (measured): T1-t1 and T3-t3 are
artifact failures on untriggered trials (trigger failed after
retry); T4-t2 is an artifact pass on an untriggered trial, so
it counts for artifact but not e2e. Equivalently, triggered
with-skill trials were 15/15 artifact-pass and untriggered
with-skill trials 1/3.

Derived (measured arithmetic, via the fixed `aggregate.py`):
delta **+50.0 pp**, normalized gain **0.8182**, task-bootstrap
95% CI **[22.22, 72.22] pp** (seed 20261211, 10000 reps, tasks
resampled; raw [0.2222, 0.7222]).

### Discrepancy vs prior runs

- Canonical A was 18/18 artifact and 18/18 triggered in iter1A;
  the fresh run is 16/18 and 15/18. Both fresh artifact failures
  are untriggered trials (above).
- Baseline v2 regrade was 5/18 (27.8%); fresh baseline is 7/18
  (38.9%).
- Wilson intervals overlap in both comparisons: with-skill
  fresh [0.672, 0.969] vs iter1A [0.8241, 1.0]; baseline fresh
  [0.203, 0.6138] vs regrade [0.125, 0.5087] (measured). The
  fresh arms separate from each other ([0.203, 0.6138] vs
  [0.672, 0.969]).
- Model sampling is not seed-controlled (`opencode run` exposes
  no seed flag; 20261211 is recorded for analysis only), so
  run-to-run trigger/sampling variance is expected (inferred).
  The two fresh artifact failures being untriggered is
  consistent with trigger stochasticity rather than a
  triggered-trial quality regression (inferred from the
  measured 15/15 triggered artifact passes above).

Pooled arithmetic over distinct trials (derived; mixed
provenance, verified from disk): baseline regrade 5/18
(`results-summary-v2.json` per-task sum) + fresh 7/18 = **12/36
(33.3%)**, Wilson [0.2021, 0.4967]; canonical with-skill iter1A
18/18 + fresh 16/18 = **34/36 (94.4%)**, Wilson [0.8186, 0.9846];
pooled delta **+61.11 pp**, normalized gain 0.9167. Pooling mixes
a regrade with v2-native runs; it is arithmetic over the listed
trials, not a new run.

### Aggregate bug found and fixed

Pre-fix `aggregate.py` computed micro/macro/SEM, per-task means,
`delta_pp`, `normalized_gain` and the bootstrap from `pass_rate`
-- the static-contract fraction, 1.0 on every finalverify trial --
while Wilson/passes were already counted from `pass`. On
finalverify it printed `delta_pp=0.0 normalized_gain=None
bootstrap95=[0.0, 0.0]` with `sem=0.0` and micro/macro 1.0 in both
arms next to artifact 0.3889/0.8889 (measured, reproduced before
the fix). Fix commit `aeb5049` ("fix: compute eval aggregate
delta on artifact pass"): primary metrics now use the binary
artifact pass (explicit `artifact_pass`, then `pass_v2`, then
`pass`, which equals `pass_v2` in v2-native rows); `pass_rate` is
reported separately as `static_micro`/`static_macro`/`static_sem`
/`static_task_means` and `static_delta_pp`. Wilson unchanged.
Post-fix finalverify output (measured): `delta_pp=50.0
normalized_gain=0.8182 bootstrap95=[0.2222, 0.7222]`, SEM
0.1182/0.0762, matching the independent recomputation above.

Caveats: (1) stored per-run `summary.json` files predate the fix
and still show pass_rate-based micro/macro/SEM/delta for their
runs (regenerate with the fixed aggregator; results trees are
git-ignored). (2) Old v1 rows (`base1`, `skillv0`) have no
`pass_v2`, so the aggregator falls back to v1 `pass` for them
(baseline 18/18 static binary) -- that does **not** reproduce
the v2 regrade baseline 5/18 from `results.jsonl` alone; the
regrade source remains `results-summary-v2.json`. (3) The
committed `results-summary-final.json` / `results-summary-v2.json`
Wilson/SEM values were recomputed from the artifact indicator
and verified against the binary counts for all six conditions
(measured check, all match); unchanged by the fix.

### Conclusion (unchanged, not overclaimed)

Final >> baseline holds in the fresh run (+50.0 pp, bootstrap CI
excludes 0, Wilson intervals disjoint). Convergence was an
iter2 point estimate at the 100% ceiling; the fresh run shows
residual trigger variance for canonical A across its two runs:
triggered 15/18 (83.3%) fresh vs 18/18 (100%) iter1A, artifact
16/18 vs 18/18. Canonical remains A; no new promotion decision
follows from one fresh run at n=18/arm.

## Sources

- `evals/design/results-summary-v2.json` — v2 regrade of base1+skillv0.
- `evals/design/results/{base1,skillv0,iter1A,iter1B,iter2C,iter2D}/results.jsonl`
  and `summary.json` — per-trial rows (git-ignored; regenerable).
- `evals/design/results-summary-final.json` — committed
  machine-readable summary of all conditions, including the
  recomputed Wilson/SEM values above and the
  `final_fresh_verification` record.
- `evals/design/results/finalverify/results.jsonl` — fresh
  post-iteration both-arm run behind the final-verification
  section (git-ignored tree; numbers also in
  `results-summary-final.json`).
- `git show 50c37af` — Variant A promotion diff.
- `git show aeb5049` — aggregate.py artifact-pass fix.

Note (measured): a pre-push GH007 email-privacy rejection rewrote
the author/committer email to the GitHub noreply address on the
then-unpublished history; the tree hash is unchanged
(`efed50173ead59b90121ff91c86a407328a3efb8`). Hashes in this doc
are post-rewrite.

## Native deepseek-harness verification (2026-12-13)

Measured (native run, reproduced from raw artifacts by an
independent verification pass and an evidence hunt; numbers below
were spot-checked again before this doc was written — clone HEAD,
artifact size, and skill SHA all matched):

- **Evidence level:** native CLI, headless profile. This is the
  first run in this repo that loaded the skill inside a real
  deepseek-harness process rather than the opencode trial harness
  proxy described in Limitations above.
- **Harness:** deepseek-harness v0.2.3-alpha.4 at
  `~/Projects/deepseek-harness`, invoked as
  `node apps/cli/lib/bin.js headless --patch <muse.patch> --json --approval-policy never`
  (no model flag; model selection is patch-based).
- **Model-selection arbiter:** `--dump-config` with the patch file
  showed provider `opencode-go` and model
  `opencode-go/muse-ember-1.1-free` selected (a patched-by line
  naming `muse.patch.yml`); `glm-5.3` appeared only as an
  available model id.
- **Fresh clone:** `git clone` HEAD
  `6d9956bd9109f2a7e3c2a78cd267dde4e8c463e9` at
  `/tmp/opencode/dsh-native-test` (canonical repo clean at that
  HEAD before the run).
- **Skill install:** copied the clone's `skills/design` to
  `.agents/skills/design` inside the clone (dsh discovers skills
  at rank-200 root `.agents/skills`; the clone's `skills/` alone
  is not discovered). `SKILL.md` sha256
  `877b2f5c38fefd44ec3a9a4d5db63a267862f52485dbde299558111026c38bcf`.
- **Session and serving evidence:** session
  `session-e1f5ee57-10a7-438b-917f-b1cc6d6aaa86`, stored generically
  at `~/.dsh/sessions/.../session.v4.jsonl.zstd` (no credential
  files were read for this record). Harness-recorded fields:
  request/header and request/context config provider/model =
  `opencode-go` / `opencode-go/muse-ember-1.1-free`; per-message
  source fields the same; system message "powered by the
  opencode-go/muse-ember-1.1-free model". Counts in the store:
  provider x55, model x53. Caveat: this is harness-recorded
  attribution; no upstream HTTP receipt was inspected.
- **Prompt naturalness:** the stored user prompt (user/message
  seq 9) is a natural Río Fit request with no explicit
  skill-load instruction.
- **Skill load:** the first tool call in the transcript is the
  skill tool loading design, completed, with base dir the clone's
  `.agents/skills/design`; then the create/page/check references
  were read and an audit loop ran to must-fix none.
- **Artifact (in the test clone, not committed):**
  `prototypes/rio-fit.html` (34352 bytes; path in the test clone
  was `/tmp/opencode/dsh-native-test/prototypes/rio-fit.html`).
- **Grades:** static checks 26/26 pass (execution and independent
  re-check). Cloned audit rerun by the independent verifier:
  exit 0, total 0, per-width `[[1440, 0], [390, 0]]`,
  sha-identical to the claimed audit (`78ca1ffe…`). Advisories
  (not must-fix, still open): repeatedText, leftEdge@390, and
  unverifiedContrast 17/width.
- **Caveats:** single task, single run; harness-recorded model
  attribution only (no upstream HTTP receipt); advisories above
  remain.
- **Cleanup:** the CLI test path started no web server; a
  pre-existing `127.0.0.1:3080` listener (pid 2932936, a
  pre-existing user instance found again on the spot-check) was
  untouched; the canonical repo was clean at
  `6d9956bd9109f2a7e3c2a78cd267dde4e8c463e9` before this doc edit.

Machine-readable record:
`evals/design/results-summary-native.json`. No skill or eval
code changed for this verification; the `/tmp` artifact,
transcripts, and session stores are not committed.
