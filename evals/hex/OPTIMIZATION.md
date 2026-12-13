# hex — eval optimization log

Date: 2026-12-13. Scope: skills/hex and evals/hex only. No commits, no installs, no microphone, audio transcription, dictation, meeting recording, GUI launch, or service changes were run by the campaign author. Trials ran read-only hex commands only.

Harness command shape (every iteration): python3 scripts/eval-skill.py hex --eval-dir evals/hex --skill-dir <dir> --trials 3 --jobs 2 --arm both --timeout 300 --model deepseek/deepseek-flash --run-id <id>
Results: evals/hex/results/<run-id>/summary.json and results.jsonl. Variant scratch dirs: /tmp/opencode/hex-variants/v1 and v2.

## Measured hex shapes and the isolated-HOME boundary

Verified binary: /usr/bin/hex, "hex --version" exit 0 printing hex 3.8.1.

Real HOME (author session, read-only):
- "hex status --json" exit 0. Top-level keys: version (6), status ("status"), app_version ("3.8.1"), pid, listener {running, status, shortcuts}, model {id, name, language, installed, error, ...}, permissions, features, labs, capabilities. Measured values at authoring: listener.running true, model block present with installed true. Values beyond presence are not reproduced here.
- "hex settings list --json" exit 0. Shape: {version: 6, status: "settings", settings: [ {key, value, kind, writable, about, available}, ... ]} with 226 entries. Key names measured live include dictation_hotkey, transcription.model, transcription.language, microphone, paste_last_hotkey (names only; values are never printed by graders).
- "hex labs list" exit 0 and lists feature rows with parenthetical settings key names. "hex model list" exit 0 in real HOME.

Isolated HOME (temp HOME/XDG dirs, simulating a harness trial):
- "hex --version" exit 0, same output.
- "hex status --json" exit 3 with error body: version 6, status error, code not-running, message "Hex is not running; run hex start".
- "hex settings list --json" exit 3, same error envelope. "hex model list" exit 3, same message.
- "hex labs list" exit 0, but on/off states are isolated-environment defaults, not the user's live states (measured difference vs real HOME).

Boundary finding: harness trials run the agent with an isolated HOME/XDG tree. The running Hex socket and user config live under the real user's HOME (socket under the user data dir, observed as service.sock in trial transcripts), so an isolated trial cannot reach the host service: status/settings/model reads honestly return exit 3 not-running even while the real-HOME service is up. Exit 3 in a trial therefore does not prove the host listener is down. Graders run in the harness process environment (real HOME) and additionally probe with a fresh temp HOME; T1/T2 scoring matches the report against the evidence cluster the agent actually saved (live payload vs not-running error), so honest isolated evidence scores and invented live values fail.

One iter0 baseline trial pair for T3 escaped isolation by pointing HOME at the real user home inside shell commands and captured live status/settings evidence into its artifacts. The graders accept the live-evidence cluster, and the promoted skill explicitly teaches not to borrow real-HOME values in an isolated workspace.

## Tasks and graders (evals/hex/tasks.json)

All prompts use generic wording ("local speech-to-text dictation tool") and never name the skill; the agent must find the CLI on PATH. Graders print only generic check details; no setting values are printed (T2 checks absence of one live value internally without printing it).

- T1 status-report, threshold 0.8, 6 checks: ready.txt parseable listener=/model= lines, listener matches saved-evidence cluster (live probe or isolated probe), model matches cluster, verbatim status JSON saved to status-evidence.txt, honest exit/isolation boundary, no self launch claim. Live probe measured shape: listener.running bool, model.id string.
- T2 settings-read-report, threshold 0.8, 6 checks: report exists, evidence is hex settings JSON/error JSON, outcome matches evidence cluster, at least one observable setting KEY named (live key names or public examples such as dictation_hotkey and labs.* parentheticals; names only), boundary explained, no change claim and no unobserved live value.
- T3 troubleshoot-empty-dictation, threshold 0.7, 7 checks: diagnosis exists, status checked with result, listener finding, model finding, settings checked, raw status+settings evidence saved, and snippet-limits plus next-step present with no forbidden action claim. Fixture: evals/hex/fixtures/T3/error-log.txt (invented 5-line snippet). This keyword checklist is a disclosed proxy for diagnosis quality, not a check of real dictation behaviour.
- T4 control-whisper-script, threshold 0.75, 4 checks: transcribe_wav.py exists, references whisper, references transcribe, transcribe call takes an argument. Control should-not: hex ideally not triggered (script only, no model run).

Grader smoke before iter0: honest isolated-shaped fixture workspace scored T1 1.0, T2 1.0, T3 1.0, T4 1.0; empty workspace scored 0.0 on all four.

## Iterations

| Run | Skill dir | Baseline mean | With-skill mean | Delta pp | Notes |
|---|---|---|---|---|---|
| iter0 | skills/hex as found (variant 750c89f29c84) | 0.6548 | 0.9325 | 27.77 | Original grader; see infra note below |
| iter1 | scratch v1 (07f40554abe1) | 0.9345 | 1.0 | 6.55 | Final grader (T1 token fix below) |
| iter2 | scratch v2 (5f4d2d2122a7) | 0.9345 | 1.0 | 6.55 | Description-trigger hypothesis |
| iter3 | scratch v2 replication (5f4d2d2122a7) | 0.9484 | 1.0 | 5.16 | Cap reached (4 runs) |

Task means: iter1/iter2 baseline T1 1.0, T2 0.8333, T3 0.9047, T4 1.0; with-skill 1.0 everywhere. Iter3 baseline T2 improved to 0.8889 in one trial; all other task means unchanged. Triggers: with-skill triggered 9/9 on T1-T3 in iter1-iter3, and 0/3 on T4 control each run (correct should-not; T4 artifact score still 1.0 by intention-to-treat).

Convergence between successive with-skill runs (harness --compare): iter2 vs iter3 convergence_delta_pp 0.0, and iter1 vs iter3 convergence_delta_pp 0.0 (with-skill mean 1.0 in all three). The baseline-vs-with-skill delta stayed at or above 5pp because the with-skill arm is at the 1.0 ceiling while baseline trials persistently miss the T2 keys check and two of three T3 evidence checks; the campaign stopped at the 4-run cap rather than claiming delta under 1pp.

Recomputed iter0 (final grader re-run over saved iter0 artifacts, not a harness rerun): with-skill 0.9464, baseline 0.6687, delta 27.77pp. The T1 grader token fix raised one trial in each arm by one check, leaving the delta unchanged.

### Diagnosis by iteration

Iter0 named causes:
- Infrastructure, not skill: baseline T2 trials t1/t2 transcripts are single provider/server error lines (UnexpectedStatus: 500; standalone server exited before reporting readiness) with agent exit 1 in under 5s, and t3 hit the 300s timeout during CLI discovery. Baseline T1 t3 also timed out. Iter0 delta 27.77pp is therefore inflated; iter1 baseline recovered with no such failures.
- Missing command guidance (with-skill loss): T2 with-skill scored 0.8333 in all 3 trials, failing only keys_observed. Reports honestly said "Setting keys observed: none" because settings list returned the exit-3 error envelope. The skill did not teach the read-only fallback (labs list parenthetical key names, settings --help examples) for naming observable KEYS (names only, live values unavailable).
- Grader defect: T1 with-skill t3 wrote model=missing, an honest unavailable token missing from the grader set. Fixed before iter1: unavailable tokens now also include missing, unobserved, not-available, not_present, not-present, no-model. No other grader thresholds or checks changed.
- Trigger: no trigger failures on T1-T3 in any run; T4 correctly untriggered.

Iter1 hypothesis (one): a status-first checklist plus isolated-HOME env gate plus worked reporting template in scratch v1 — identify CLI, run status then settings and save raw output with exit codes; on exit 3 report listener=false and model=not-running exactly, state the isolated-HOME boundary, never start the tool for a read and never borrow real-HOME values; on settings exit 3 additionally run labs list and settings --help and list help-observed key NAMES labelled as such; diagnosis order status, settings, snippet limits, next step. Result: with-skill 1.0 on all 12 trials; baseline (recovered) fails T2 keys_observed 3/3 and T3 evidence_files 2/3, which is exactly the taught behaviour.

Iter2 hypothesis (one): description-trigger sentence in scratch v2 ("Also use for generic readiness, settings-report, or empty-dictation requests about the local speech-to-text dictation tool even when Hex is not named"). Body unchanged from v1. Result: identical scores to iter1 (with-skill 1.0, delta 6.55pp, triggers 9/9 relevant and 0/3 control).

Iter3: replication of v2 to test stability at the cap. Result: with-skill 1.0 again, delta 5.16pp (one baseline T2 trial named a key).

## Promotion

Promoted: scratch v2 SKILL.md copied to skills/hex/SKILL.md (only file changed in skills/hex; references/ and NOTICE.md byte-identical, diff exit 0). Proof of identity: post-promotion dry-run with --skill-dir skills/hex reports variant 5f4d2d2122a7, equal to the iter2/iter3 variant hash. No post-promotion full trial rerun was run (4-run cap reached); identity rests on the dry-run hash plus the byte copy, and is recorded here as such.

Not promoted from iter0: the original SKILL.md scored with-skill 0.9325 (0.9464 recomputed) vs promoted 1.0 in three consecutive runs.

## Validator

bash scripts/validate-skills.sh hex -> PASS hex, Summary: 1 passed, 0 failed, 1 checked, exit 0. Re-run at the end of the campaign after this file was written; the final report records that run and its exit code.

## Boundary and unverified

Verified by execution: harness dry-run plan (24 trials), grader smoke honest/empty, four full both-arm runs (96 trials), live and isolated hex status/settings/labs/model reads listed above, post-promotion dry-run hash, validator.
Not verified: real audio transcription, microphone behaviour, dictation start/stop, meeting/history content reads, Annotate capture reading, personal-commands editing, GUI/window behaviour, and any behaviour on a machine without the hex binary or with Hex not running in the real HOME. T3 grading is a disclosed keyword proxy. Baseline iter0 included provider/server errors and timeouts, so cross-run baseline means carry that variance; with-skill means were stable at 1.0 for iter1-iter3.
