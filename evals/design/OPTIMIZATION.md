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
  HEAD `0219d1d`.
- **Recorded** — the iteration hypothesis/decision as recorded for
  that run when it was made. Variant tree hashes are measured from
  `results.jsonl`; only Variant A's diff is in git (commit `0219d1d`),
  the B/C/D variants exist only as run hashes + recorded intent.
- **Inferred / caveat** — interpretation. Flagged where it matters;
  in particular the convergence result at the 100% ceiling.

Canonical skill at the time of writing: **Variant A** — `SKILL.md`
sha256 `877b2f5c38fefd44ec3a9a4d5db63a267862f52485dbde299558111026c38bcf`
(measured, `sha256sum skills/design/SKILL.md`), skill-tree short hash
`a78ffdfaaf4f` (measured: the runner's `tree_hash(skills/design)`
recomputed today equals iter1A's recorded variant). Promoted in
commit `0219d1d` ("feat: sharpen design skill trigger description").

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
confirmed by the `0219d1d` diff).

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

- **Iter1 A → PROMOTED** (`0219d1d`). 100% vs previous best 83.3%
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
- **Harness proxy.** deepseek-harness loading is proxied by the
  `.agents/skills` copy inside the opencode trial harness; real
  deepseek-harness behaviour was not tested.
- **Mixed provenance.** Baseline/v0 v2 numbers are a regrade of
  v1-run artifacts (`results-summary-v2.json` is the source);
  iter1/iter2 numbers are v2-native runner runs. Both go through
  the same v2 grader definition above.

## Sources

- `evals/design/results-summary-v2.json` — v2 regrade of base1+skillv0.
- `evals/design/results/{base1,skillv0,iter1A,iter1B,iter2C,iter2D}/results.jsonl`
  and `summary.json` — per-trial rows (git-ignored; regenerable).
- `evals/design/results-summary-final.json` — committed
  machine-readable summary of all conditions, including the
  recomputed Wilson/SEM values above.
- `git show 0219d1d` — Variant A promotion diff.