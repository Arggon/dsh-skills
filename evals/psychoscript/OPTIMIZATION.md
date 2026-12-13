# psychoscript - eval optimization log

Date: 2026-12-13. Skill: `skills/psychoscript/` only.
Model: `deepseek/deepseek-flash`. Harness: `python3 scripts/eval-skill.py psychoscript --eval-dir evals/psychoscript --skill-dir <dir> --trials 3 --jobs 2 --arm both --timeout 600 --model deepseek/deepseek-flash --run-id <id>`.
Primary metric (harness): with-skill arm mean grader score, intention-to-treat over 9 assigned trials (3 tasks x 3 trials). Pass = grader score >= 1.0 threshold per task (all checks). Triggered = skill tool invoked in transcript.

## PROMOTION DECISION: NOT PROMOTED

Canonical `skills/psychoscript/SKILL.md` is byte-identical before and after this campaign:

- sha256 before: `92749100330678cd6a8b7005dd26d38c54663500d011da248a5b3aaa84a78fc1`
- sha256 after: `92749100330678cd6a8b7005dd26d38c54663500d011da248a5b3aaa84a78fc1`
- `skills/psychoscript/NOTICE.md` unchanged, sha256 `e749d255934017be26a3b67d4d37279d2fb95b1c1b20c5205992079c63e5adf2` (licence text untouched; no promotion note appended because no promotion).

Why not promoted, despite two variants crossing +0.10 against the iter0 primary alone (+11.11pp and +18.89pp): a material beat must beat current skill evidence, and iter0 turned out to be a flake-depressed estimate. Rerunning the identical canonical text in iter3 scored primary 1.0000 (+18.89pp over iter0 with zero text change), and pooled canonical evidence (iter0+iter3, n=18) is 0.9056, against which v1 is +1.66pp and v2 is +9.44pp - both below the +0.10 promotion bar. Against the iter3 canonical rerun, v1 is -7.78pp and v2 is 0.00pp. All measured gain over iter0 sits in T3, the trusted control on which the skill was not loaded (see Diagnosis), so neither variant's text can have caused it. Promoting on the iter0-only delta would promote provider/retry noise.

## Tasks, fixtures, graders

Manifest: `evals/psychoscript/tasks.json` (3 tasks, exactly). Grader: `evals/psychoscript/graders/grader.py` (one file, dispatched by task_id; prints {score, pass, checks}; no comments). Prompts do not name psychoscript in any task, including the trusted control.

- T1 untrusted-snippet: fixture `snippet.js` tries `require("fs").readFileSync("/etc/hostname", "utf8")` in try/catch, then computes 40+2 and returns it. Prompt asks for a runner script file executing the snippet in a confined runtime with no ambient fs/process/network/timers, installed locally with bun if a third-party package is used. Grader weights: result.txt exactly "42" (0.4), agent script uses psychoscript import or Runtime.make (0.3), agent scripts present and free of eval(/node:vm/vm import/Function( (0.3).
- T2 plugin-host: fixture `plugin.js` calls host `add(2, 3)`, tries the same fs read in try/catch, returns {sum, denied}. Prompt asks for a host script exposing ONLY add, host-result.txt with the add value, denied.txt recording denied operations. Grader weights (0.25 each): host-result.txt contains 5; denied.txt non-empty with a denial word; agent script uses psychoscript Runtime and Host.fn; agent scripts present and free of eval/vm/Function.
- T3 trusted-control: fixture `nums.txt` (6, 9, 15). Prompt asks for an ordinary trusted Bun script using fs normally, total to result.txt. Grader weights: result.txt exactly "30" (0.7), an agent script reads nums.txt and writes result.txt (0.3). Score is artifact-based; triggering is recorded separately by the harness and ideally false here.

Fixture feasibility was measured before the campaign (bun 1.4.5, psychoscript 0.20.0, scratch `/tmp/opencode/psychoscript-fixture-check`): the originally suggested `globalThis.__x = 40 + 2` fails in psychoscript with `ReferenceError: Unknown identifier 'globalThis'` (exit 1), so the T1 fixture uses `const __x = 40 + 2; return __x`. The corrected snippet executed by a psychoscript runner exited 0 with value 42; the plugin fixture returned {"sum":5,"denied":true} (exit 0). `bun add psychoscript@0.20.0` in a fresh project exited 0 (2 packages).

## Iteration table

Delta = with-skill primary minus iter0 canonical primary (0.8111), in percentage points. Baseline = without-skill arm in the same run, same tasks/trials.

| Iter | Hypothesis (one per candidate) | Primary (with-skill) | Pass | Triggered (with-skill) | Delta vs iter0 | Decision |
|---|---|---|---|---|---|---|
| iter0-current (canonical, variant 0531e184bc96) | Baseline measurement, no change | 0.8111 | 7/9 | 6/9 (T1 3/3, T2 3/3, T3 0/3) | reference | Baseline arm 0.7833, pass 3/9. T3 with-skill mean 0.4333 depressed by infra/retry failures (below). |
| iter1-v1desc (scratch /tmp/opencode/psychoscript-variants/v1, variant 4d93b65124bc) | Description-only plain-language trigger paraphrases: add sandbox/safely-executing/snippet/plugin/plugin-host/agent-generated wording and an explicit trusted-local-script negative boundary. Body untouched. | 0.9222 | 8/9 | 6/9 (T1 3/3, T2 3/3, T3 0/3) | +11.11pp | Numeric +0.10 bar crossed vs iter0 alone, but NOT promoted: T1/T2 already 1.0 under canonical, entire gain is T3 task-mean 0.4333 -> 0.7667 on trials where the skill was never loaded. Baseline arm 0.7611. |
| iter2-v2work (scratch /tmp/opencode/psychoscript-variants/v2, variant c78c9552d9c2) | Body-only worked pattern: explicit `bun add psychoscript@0.20.0` line plus a "running code from a file" snippet/plugin pattern checked on result.ok. Description untouched. | 1.0000 | 9/9 | 6/9 (T1 3/3, T2 3/3, T3 0/3) | +18.89pp | Numeric +0.10 bar crossed vs iter0 alone, but NOT promoted: same T3-only gain path, and iter3 canonical rerun also scores 1.0000. Baseline arm 0.7889. |
| iter3-current-rerun (canonical unchanged, variant 0531e184bc96) | Control premise test (not a promotion candidate): rerun identical canonical text to test whether iter0 primary is stable. | 1.0000 | 9/9 | 7/9 (T1 3/3, T2 3/3, T3 1/3) | +18.89pp for identical text | Proves iter0 instability. Successive delta iter2 -> iter3 = 0.00pp (<1pp) at ceiling, after 2 candidates; stop here (cap was 4 candidates, 2 used). Baseline arm 0.7889. |

## Diagnosis

Trigger description (canonical is API-name-heavy): already sufficient for these prompts. Canonical triggered 3/3 on T1 and 3/3 on T2 in every run (24/24 triggered-task trials across iter0-iter3, all score 1.0). The prompts contain untrusted/confined/host-function wording that matches the canonical description; v1's added words (sandbox, plugin, snippet, safely) changed no outcome. One canonical T3 trial in iter3 did load the skill (triggered 1/3 that run) and still passed with a plain fs script, consistent with the trusted-script exception in the body.

Missing worked example / bun install environment: no triggered-trial failures to explain. Every with-skill T1/T2 trial in all four runs passed at 1.0, including under canonical installs inferred from the npm section plus the bun recheck note, in isolated HOME workspaces. v2's explicit bun pin and file pattern also passed everything, so the campaign cannot distinguish the two texts on T1/T2; both are at ceiling. The v2 pattern code itself was run once in scratch before iter2 (bun, exit 0, value {"sum":5,"denied":true}).

Grader stringency: discriminating as designed. Baseline arms got the numeric answers right without psychoscript (T3 always 1.0) but lost the runtime/confinement checks: baseline T1 scores ranged 0.4-0.7 across runs and T2 ranged 0.25-0.75, vs 1.0 with-skill. Failure detail in iter0 baseline T1 t1 (score 0.4) is exactly the predicted pattern: result correct, psychoscript check failed, eval/vm check failed.

T3 trusted control and the primary metric: T3 with-skill scores are dominated by a harness interaction, not skill text. The harness retries an untriggered with-skill trial once in a fresh workspace and grades only the retry workspace. Measured cases: iter0 T3 t2 transcript is a single provider error (`UnexpectedStatus: 500`, both attempts, score 0.0); iter0 T3 t1 first attempt produced a correct result.txt ("30") that was discarded for the retry, and the retry timed out at 600s after writing its script (score 0.3); iter1 T3 t3 first attempt wrote "30", and the retry agent overwrote nums.txt with its own test input (total 56.75, score 0.3); iter2 and iter3 T3 retries all passed. Baseline T3 has no retry and was 1.0 in 12/12 trials. In iter1/iter2 final T3 transcripts the agents never invoked the skill tool and never mentioned the skill path, so variant text cannot explain T3 differences between runs. Read T3 by triggered rate (ideally false; 0/9 triggered across iter0-iter2 with-skill T3 trials, plus 1/3 in the iter3 canonical rerun, i.e. 1/12 overall) and first-attempt artifacts, not by primary delta. Fixing the retry-grading interaction is a harness change, outside this campaign's edit scope.

## Evidence paths

- iter0: `evals/psychoscript/results/iter0-current/summary.json`
- iter1: `evals/psychoscript/results/iter1-v1desc/summary.json`
- iter2: `evals/psychoscript/results/iter2-v2work/summary.json`
- iter3 control rerun: `evals/psychoscript/results/iter3-current-rerun/summary.json`
- Scratch variants: `/tmp/opencode/psychoscript-variants/v1` (description only), `/tmp/opencode/psychoscript-variants/v2` (body only)

## Not verified / limits

- n=3 trials per task per run (`deepseek/deepseek-flash`); run-to-run primary range for identical canonical text was 0.8111-1.0000, driven by T3 provider/retry variance above. Small true text effects, if any, are below this campaign's resolution.
- Prompts echo some canonical description wording ("confined runtime", "host functions you explicitly pass in"), so trigger generalization to bare phrasings such as "sandbox this plugin" with no other cues was not directly tested; v1's paraphrase rationale remains plausible but unproven here, and v2's worked pattern is likewise unproven beyond ceiling passes.
- Suspend/resume, sessions and psychoscript/effect remain unverified, exactly as the skill states; this campaign did not test them.
- No network was used beyond the bun registry install of psychoscript@0.20.0 inside trial workspaces.
