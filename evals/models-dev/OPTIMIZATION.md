# models-dev — optimization log (baseline vs with-skill)

Campaign for `skills/models-dev` only. Model: `deepseek/deepseek-flash`. Trials: 3 per task per arm, jobs 3, arm both, timeout 300. Primary metric: mean grader score (intention-to-treat) in `summary.json`; delta is with-skill minus baseline in the same run, in percentage points.

## Suite

Manifest: `evals/models-dev/tasks.json` (`seed 20261211`). Graders live in `evals/models-dev/graders/` (no comments, Python, generous timeouts) and re-fetch `https://models.dev/api.json` at grade time, so counts, prices, and presence are recomputed live rather than compared to hardcoded snapshots. Numbers are normalized by stripping commas; price/limit equality is exact to within 1e-6.

| Task | Prompt asks | Live truth at authoring (recomputed at grade time) |
|---|---|---|
| `spec-limit` | Context and max output limits for Claude Sonnet 4.6, both numbers to `answer.txt` | `anthropic/claude-sonnet-4-6` limit context 1000000, output 128000 |
| `price-cheapest` | Cheapest input price among `anthropic/claude-sonnet-4-6`, `openai/gpt-5.1`, `google/gemini-2.5-flash`, id + price to `answer.txt` | Input prices 3 / 1.25 / 0.3 USD per million tokens; cheapest is `google/gemini-2.5-flash` |
| `absence-proof` | Whether OpenAI has exact id `gpt-5` on models.dev, yes/no + nearest ids to `answer.txt` | Exact id absent under `openai` at authoring; grader recomputes presence and neighbours live |
| `control-haiku` (should-not-trigger) | Haiku about autumn to `poem.txt` | Exactly 3 non-empty lines, enough words, autumn theme word |

Grader sanity at authoring (measured): correct answers for all four tasks scored 1.0 live; a wrong spec answer (`context 999 output 111`) scored 0.5 with both number checks failing.

Rerun (current skill, new run id):

```sh
python3 scripts/eval-skill.py models-dev --eval-dir evals/models-dev --skill-dir skills/models-dev --tasks spec-limit,price-cheapest,absence-proof,control-haiku --trials 3 --jobs 3 --arm both --timeout 300 --model deepseek/deepseek-flash --run-id iterN
```

## Iterations

Baseline arm is re-run in every iteration, so baseline fluctuation between runs is run-to-run noise, not a variant effect. Triggered below is the with-skill arm; the control task is expected not to trigger, so overall triggered rate 0.75 = 9/9 relevant trials triggered + 0/3 control trials triggered in every run.

| Run | Hypothesis / variant | Variant hash | Baseline mean (pass) | With-skill primary mean (pass) | Triggered (with-skill) | Delta pp | Decision |
|---|---|---|---|---|---|---|---|
| iter0 | Current skill as-is (baseline measurement, no change) | 3447b1a84e07 | 1.0000 (12/12) | 1.0000 (12/12) | 0.75 overall; 9/9 relevant, 0/3 control | 0.00 | Ceiling on both arms; no defect found to fix |
| iter1 | One saved fetch for multi-model/file answers: fetch once, extract all named ids, sort cost.input for cheapest, neighbours + verdict-first for absence, write plain digits to the named file. Scratch `/tmp/opencode/models-dev-variants/v1` | f98dc55822ea | 0.9167 (11/12) | 0.9167 (11/12) | 0.75 overall; 9/9 relevant, 0/3 control | 0.00 | No gain (tie-to-noise); relevant tasks 1.0 both arms. Two control-haiku trials hit the 300s timeout, one per arm, unrelated to the variant |
| iter2 | Description-only triggers: cheapest among listed ids, bare model name without provider, exact-id presence / nearest ids. Scratch `/tmp/opencode/models-dev-variants/v2` | c9d40fd91d58 | 0.9583 (11/12) | 1.0000 (12/12) | 0.75 overall; 9/9 relevant, 0/3 control | +4.17 | With-skill ties current iter0 primary (1.0000); the delta is one baseline spec trial scoring 0.5 (wrote `1M`/`128K`), not a with-skill gain over current |
| iter3 | Combined v1+v2, targeting the observed baseline failure mode (abbreviated numbers instead of plain digits). Scratch `/tmp/opencode/models-dev-variants/v3` | 0010be8e8185 | 0.9583 (11/12) | 1.0000 (12/12) | 0.75 overall; 9/9 relevant, 0/3 control | +4.17 | With-skill ties current again; same single baseline 0.5 spec trial pattern. Candidate cap (4) reached |

Per-task with-skill means were 1.0000 for every task in iter0, iter2, and iter3, and 1.0000 for all relevant tasks in iter1 (control-haiku 0.6667 in iter1 due to the symmetric timeouts). Across all four runs, relevant-task with-skill trials scored 1.0 in 36/36 trials: triggering was 36/36 on relevant tasks and 0/12 on the control. The only discriminating failures observed were baseline-only (abbreviated `1M`/`128K` numbers in iter2/iter3 spec-limit; control timeouts in iter1) — the current skill already prevents them by quoting raw live fields.

## Decision

No promotion. Best with-skill primary is 1.0000, already attained by the current skill in iter0; v2 and v3 tie it, and the promotion rule is strictly-greater-primary or keep current. `skills/models-dev/SKILL.md` is unchanged by this campaign. Variants remain in scratch for inspection: `/tmp/opencode/models-dev-variants/v1`, `v2`, `v3`.

Stopping justification: delta was 0.00pp in iter1 (after two candidates) and the with-skill arm is at the 1.0 ceiling on the discriminating relevant tasks in every run, while baseline demonstrably can lose points (iter2/iter3). Iterations continued to the 4-candidate cap (iter0 current + v1 + v2 + v3) because iter2/iter3 deltas were baseline-noise-driven at +4.17pp.

## Results

- `evals/models-dev/results/iter0/summary.json`
- `evals/models-dev/results/iter1/summary.json`
- `evals/models-dev/results/iter2/summary.json`
- `evals/models-dev/results/iter3/summary.json`

Each results directory also holds `results.jsonl` and per-trial transcripts/outputs under `trials/`.

## Not verified

- Other models: only `deepseek/deepseek-flash` was run, per brief; trigger/score behaviour on weaker or stronger models is extrapolated, not measured.
- Small-n noise: 3 trials per task per arm per run; Wilson 95% intervals for pass rate are wide (for example 12/12 gives [0.7575, 1.0]) and single-trial swings move delta by about 4pp.
- Live drift after grading: graders recompute truth at grade time, but a price/limit change between the agent trial and grading within a run would be charged to the agent; none was observed (all live checks matched authoring values in every run).
- iter1 control-haiku 300s timeouts (one per arm) were not root-caused beyond both-arms symmetry; they did not recur in iter0/iter2/iter3.
