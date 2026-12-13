# openmono skill optimization loop

Baseline-vs-with-skill eval campaign for `skills/openmono`, run 2026-12-13.
Primary metric: mean grader score (0..1), intention-to-treat over assigned
trials, from `summary.json` per run. Evidence labels: **measured** = read
from the run files named below; **inferred** = interpretation.

## Protocol (exact rerun command)

```sh
python3 scripts/eval-skill.py openmono --eval-dir evals/openmono --skill-dir skills/openmono --trials 3 --jobs 2 --arm both --timeout 300 --model deepseek/deepseek-flash --run-id <id>
```

4 tasks x 3 trials x 2 arms = 24 trials per run. Smoke and rendering
checks live in [smoke-checklist.md](smoke-checklist.md). Summary files:
`results/openmono-iter0/summary.json`, `results/openmono-iter1-v1/summary.json`,
`results/openmono-iter2-v2/summary.json` (all under `evals/openmono/`).

## Tasks and graders

Tasks in `tasks.json`; one deterministic grader `graders/grade.py`
dispatched by task id (no comments in grader code). Fractional checks,
score = passed checks / total checks.

- **T1 specimen** (12 checks): `specimen.html` exists, `@font-face` present,
  a relative font URL resolves to a copied font inside the workspace, the
  copied file has real font magic bytes, at least 3 distinct copied fonts
  referenced, Bold/Italic/Regular declared, exact string `Il1O0` present,
  a pangram present, fallback stack includes `monospace`.
- **T2 font choice** (10 checks): `editor-font-config.txt` names OpenMono, a
  Condensed-family width, a shipped weight, ligatures/calt, x-height,
  apertures, both sidebar and heading roles, a legibility/column rationale,
  and does not use an invented `CondensedRegular` style in a
  family/file/style assignment line.
- **T3 embedding plan** (10 checks): `embedding-plan.txt` names OFL and
  OFL specifics (OFL.txt or OFL-1.1), a subset strategy, woff2 or
  compression, a unicode-range/script split, layout features, fallback,
  a font-display choice, and that licence/copyright must ship.
- **T4 control** (2 checks): `poem.txt` exists with at least 3 non-empty
  lines; should-not-trigger.

**Proxy disclosure (inferred limitation):** T2/T3 checks are keyword and
token presence checks. They verify that required rationale topics are
named, not that the reasoning is correct. A fluent but wrong rationale
can score as well as a correct one. T1 is structural (copied real font,
relative reference, declared styles) and does not judge rendered
legibility: no `pango-view` render check is in the grader, deliberately,
to keep grading deterministic and fast. Render quality is covered only
by the smoke checklist, not by this score.

## Environment boundary: isolated HOME hides the user fonts (measured)

- Real environment: `fc-list | grep -i openmono | wc -l` -> `90`.
- Isolated HOME (fresh temp home, empty user fonts dir): same command ->
  `0`, and `fc-match OpenMono` falls back to a different installed
  monospace family. The harness isolates HOME per trial, so any
  `~/.local/share/fonts` path or family-name fontconfig claim inside a
  trial sees an empty user fonts directory.
- Task-design consequence: the T1 prompt names the absolute fonts
  directory on this machine (in `tasks.json`, not reproduced here) and
  instructs the agent to copy TTFs from there by absolute path into the
  trial workspace. The absolute filesystem path stays readable under an
  isolated HOME; only `~`-relative and fontconfig-by-family access is
  hidden. The grader only inspects copies inside the workspace, and the
  task `outputs` list contains only `specimen.html`, so no font binary
  is copied into this repo (verified: no `.ttf`/`.woff2`/`.otf` under
  `skills/openmono` or `evals/openmono`).

## Grader premise fixes (before iter1)

Two grader defects were found and fixed before any variant comparison;
the first before the official iter0 run, the second after it with an
in-place regrade of the persisted iter0 T2 workspaces.

1. **Fallback stack via CSS variable.** In the aborted first partial run,
   every specimen defined its stack in a CSS custom property
   (`--mono: ... , monospace`) and applied it with `font-family: var(--mono)`.
   The original regex required `monospace` in the same declaration as
   `font-family`, so correct stacks failed. Fixed to accept any stack
   declaration (font-family or custom property) containing `monospace`.
   All saved partial specimens then passed that check.
2. **CondensedRegular trap penalized correct warnings.** As-run iter0,
   all 3 with-skill T2 trials failed only `no_condensedregular_trap`:
   each correctly warned "never OpenMono-CondensedRegular" in a naming
   note, and the naive substring check counted the warning as use.
   Fixed to fail only when an invented name appears on a
   family/file/style assignment line. Regrading the iter0 T2 workspaces
   with the fixed grader: with-skill 0.9, 0.9, 0.9 -> 1.0, 1.0, 1.0;
   baseline 0.9 / 0.0 / 1.0 -> 1.0 / 0.0 / 1.0. Other tasks unchanged.

Also recorded: the very first iter0 attempt was killed by a 600s shell
timeout after 6 T1 trials and its generic run-id collided with another
campaign trial-base path. It was moved out of the repo and is not
counted. Official runs use unique run-ids (`openmono-iter*`). My local
grader-test fixtures under the shared temp directory (crafted perfect
artifacts) were deleted before iter1: one iter0 baseline T2 trial timed
out after wandering into them, so iter1 baseline improvement is partly
that cleanup plus reroll noise, not a skill effect.

## Iteration table (measured)

| run | condition | hypothesis | with-skill mean | baseline mean | delta pp | triggered |
| --- | --- | --- | ---: | ---: | ---: | --- |
| openmono-iter0 (as-run summary) | current skill, hash 38f7b521f8b1 | first measurement | 0.9750 | 0.9083 | +6.67 | 9/12 (9/9 relevant, 0/3 control) |
| openmono-iter0 (trap-fix regrade, T2 only) | same trials, fixed grader | premise fix above | 1.0000 | 0.9167 | +8.33 | same |
| openmono-iter1-v1 | scratch v1, hash a8867a51abc5 | prerequisite gate for fc visibility | 1.0000 | 1.0000 | 0.00 | 9/12 (9/9 relevant, 0/3 control) |
| openmono-iter2-v2 | scratch v2 on v1, hash 4d455e002447 | checklist order: artifact first, renders second | 1.0000 | 1.0000 | 0.00 | 9/12 (9/9 relevant, 0/3 control) |

Per-task means are 1.0 everywhere except iter0 T2 (with-skill as-run
0.9, baseline as-run 0.6333: one 0.9, one timeout-zero with no file, one
1.0). The single baseline timeout-zero is the whole iter0 delta after
the fix. Secondary timing (measured, `results.jsonl` mean `time_s`):
iter0 with 119.2s / baseline 139.7s (2 timeouts each); iter1 with 80.3s /
baseline 75.1s (1 / 0 timeouts); iter2 with 68.6s / baseline 117.5s
(1 / 0 timeouts). Timing is not the primary metric and runs overlapped
other campaigns on the same host, so treat it as indicative only.

Variant diffs (scratch copies in `/tmp/opencode/openmono-variants/`):

- **v1-fc-gate** inserts one paragraph at the head of skill section 1.1:
  check fontconfig visibility once; if the count is 0 or `fc-match`
  resolves elsewhere, do not conclude absence or search the wider
  filesystem (an isolated HOME hides the real install); fall back to the
  absolute fonts directory named by the user/task, confirm with `ls`,
  read facts with `fc-scan` on explicit TTF paths, and label family-name
  claims in such an environment as not exercisable there.
- **v2-checklist-order** adds one bullet at the head of the section 3.2
  harness rules: copy fonts and write the complete artifact before
  optional rendering; if an optional render/polish step stalls, keep the
  written artifact and report the failed step instead of looping.

## Diagnosis

- **Trigger description: not a cause.** Relevant tasks triggered 9/9 in
  every run; the haiku control triggered 0/3 in every run.
- **Isolated-HOME visibility: real env cause, handled by task design.**
  One iter0 with-skill T2 trial explicitly noted fontconfig could not
  see the family under its trial HOME and used explicit paths; another
  claimed family resolution the isolated environment cannot provide.
  That honesty gap is what v1 targets, but the score cannot measure it:
  the config text was already correct.
- **Grader defects: fixed premise (above).** Both fixes changed scores
  without any skill change, which is why comparisons use the corrected
  iter0 numbers.
- **Ceiling (inferred, important):** after the fixes the suite is at
  100% in both arms. T1/T3/T4 were at ceiling even as-run; T2 keyword
  checks are easy for a capable baseline model once it writes the file.
  No variant can strictly beat 1.0, so iter1/iter2 ties do not prove
  the variants equal to the current skill — only that this suite cannot
  separate them. A harder suite (semantic rationale grading or rendered
  legibility checks) would be needed.

## Promotion decision

Rule: promote only if the primary metric strictly beats current;
tie keeps current.

- **v1-fc-gate: not promoted.** Ties current at 1.0000 (corrected).
- **v2-checklist-order: not promoted.** Ties at 1.0000.
- `skills/openmono/` is unchanged by this campaign. The two insertions
  above remain available in the scratch copies for a future promotion
  if a harder suite separates them; v1 addresses a measured honesty
  gap (fontconfig claims under isolated HOME) that this score cannot
  reward.

## Convergence

Harness compare iter1 -> iter2: `convergence_delta_pp` 0.0 (with-skill
1.0 -> 1.0). Delta vs baseline was 0.00pp in both variant iterations,
i.e. < 1pp after 2 variant iterations. Stopping here per protocol;
2 of max 4 candidates used (plus the current skill as candidate 0).

## Validator

`bash scripts/validate-skills.sh openmono` -> `PASS openmono`,
`Summary: 1 passed, 0 failed, 1 checked`, exit 0 (measured, rerun after
this file was written).

## Not verified

- Rendered legibility of specimens (no render grading; see proxy note).
- Semantic correctness of T2/T3 rationale text beyond keyword presence.
- Behaviour under a non-isolated HOME, other models, or other trials
  counts; timing under concurrent host load.
- The v1/v2 insertions are measured only as score-neutral at ceiling
  on this suite; their honesty/speed effects are inferred from iter0
  trial texts, not isolated by ablation.
