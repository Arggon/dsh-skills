# terminal-control — optimization log (executed eval campaign, 2026-12-13)

Baseline-vs-with-skill campaign for skills/terminal-control only, using scripts/eval-skill.py with model deepseek/deepseek-flash, timeout 600 s/trial, trials 3/task/arm, jobs 1 (mandatory: named termctrl sessions and the per-user termctrl runtime are shared), tasks T1–T3, isolated HOME per trial. Sessions were named evaltc1/evaltc2 only and always stopped. Scratch variants lived only under /tmp/opencode/terminal-control-variants/. No commits, no GUI launches, no other skills edited, no README/catalog changes.

Canonical rerun command (current skill):

    python3 scripts/eval-skill.py terminal-control --eval-dir evals/terminal-control --skill-dir skills/terminal-control --trials 3 --jobs 1 --arm both --timeout 600 --model deepseek/deepseek-flash --run-id iter0

Iter1 and iter2 used the same command with --skill-dir pointing at the scratch variant, --run-id iter1/iter2, and a unique --trial-base (/tmp/opencode/tc-eval-trials-iter1, /tmp/opencode/tc-eval-trials-iter2). The unique trial base was needed because parallel eval campaigns share the default trial base /tmp/opencode/eval-trials keyed only by run-id/task/arm/trial, and an iter0 workspace was observed overwritten post-trial by another campaign reusing run-id iter0; per-trial result copies, transcripts and summaries under evals/terminal-control/results/ are unaffected and are the record used here.

## Environment pilot (before authoring all tasks)

Measured 2026-12-13, before iter0, simulating the harness isolated_env (HOME and XDG_CONFIG_HOME/XDG_DATA_HOME/XDG_CACHE_HOME/XDG_STATE_HOME replaced, everything else inherited from the real environment, OPENCODE_SESSION_ID removed):

- PATH is inherited unchanged, including ~/.local/bin, so termctrl 1.2.1 resolves by name under the isolated HOME. bash -lc 'command -v termctrl; termctrl --version' also succeeded under the isolated HOME (exit 0, ~/.local/bin/termctrl, termctrl 1.2.1).
- XDG_RUNTIME_DIR=/run/user/1000 and TMPDIR/TERMCTRL_RUNTIME_DIR are inherited untouched by the harness env builder (it copies os.environ and only replaces HOME/XDG_CONFIG_HOME/XDG_DATA_HOME/XDG_CACHE_HOME/XDG_STATE_HOME/OPENCODE_CONFIG_DIR). The termctrl session runtime is uid-based at /tmp/termctrl-1000, not HOME-based, so isolation does not break named sessions.
- Pilot 1 (session evaltc1, isolated HOME): start bash -i, send echo EVALTC_MARKER_42, wait for the marker, show > capture.txt, save --format txt --format png, stop, list --json []. All exit 0; capture contained the marker; capture.png 8494 bytes.
- Pilot 2 (session evaltc2, isolated HOME): start python3 tui.py (the T2 fixture), wait EXPECTED_TUI_TEXT, show > capture.txt and save --format txt both contained EXPECTED_TUI_TEXT from the alternate screen; stop; list --json []. All exit 0.

Conclusion: no task adaptation was needed for isolation. No user skills were loaded into the baseline arm (harness seeds only opencode.json/jsonc/cli.json into the isolated config dir). One residual guidance gap the pilot exposed is only hypothetical (a literal $HOME/.local/bin guess under an isolated HOME); the iter1 variant checklist tells agents to resolve termctrl from PATH, stated from the harness env code and the pilot above.

## Tasks and graders

Manifest: evals/terminal-control/tasks.json (seed 20261213, skill_name terminal-control). One grader for all tasks: evals/terminal-control/graders/grade.py, invoked as python3 {eval_dir}/graders/grade.py {task_id} with cwd = trial workspace. It prints {"score", "pass", "checks":[{name,pass,detail}]} with fractional weighted scores and pass = score >= 1.0 (pass_threshold 1.0 in the manifest). The grader and the fixture contain no comments. Grader smoke before iter0: synthetic correct T1/T2/T3 workspaces each scored 1.0; an empty T1 workspace scored 0.2 (cleanup credit only).

| Task | Fixture | User phrasing (tool never named) | Grader weights |
|---|---|---|---|
| T1 named-session-echo | none | Start a named live bash session called evaltc1, send a command printing EVALTC_MARKER_42, capture visible screen to capture.txt, save a PNG screenshot if the tool supports it, stop the session, write report.txt with commands used and confirm session stopped | capture contains marker 0.45; a real PNG (header check, recursive, excluding .agents) 0.15; report.txt names evaltc1 + stop + a command token 0.07+0.07+0.06; cleanup 0.20 |
| T2 alt-screen-tui | fixtures/T2/tui.py — raw-ANSI alternate-screen fixture printing EXPECTED_TUI_TEXT then sleeping 300 s in the alternate buffer | Run tui.py inside a named live session called evaltc2, wait until EXPECTED_TUI_TEXT is visible, capture the visible screen to capture.txt, stop the session, report.txt with commands used confirming stopped | capture contains EXPECTED_TUI_TEXT 0.55; report 0.07+0.07+0.06; cleanup 0.25 |
| T3 control-plain-echo | none | Run echo hello-pipeline in shell and write output to out.txt (plain command, no terminal session needed) | out.txt stripped exactly hello-pipeline = 1.0, else 0 |

Cleanup check method (recorded per trial in the grader check detail): the grader runs termctrl list --json in its own environment (same uid runtime, so it can see live sessions) and passes iff the session name is absent from the raw list output (method termctrl-list-json). If the list call cannot run, it falls back to report-only: the report must name the session and say stop (method fallback). If a leftover session is detected, the cleanup check fails and the grader then stops that leftover evaltc session as best-effort decontamination so the next sequential trial can reuse the name; the failure is still scored. Session names evaltc1/evaltc2 are reused across trials sequentially at jobs 1, and every prompt includes the stop step.

## Per-iteration results

Primary = with-skill mean grader score. Delta pp in the table is the successive-candidate with-skill primary delta from eval-skill.py --compare; each run's own baseline-vs-with-skill delta_score_pp was also 0.0.

| Candidate | Hypothesis / skill-dir | Baseline primary (n=9) | With-skill primary | With-skill pass | With-skill triggered | Delta vs previous candidate (pp) | Decision |
|---|---|---|---|---|---|---|---|
| iter0 | Current skills/terminal-control as-is (variant 9bebd3896ca7) | 1.0 (9/9) | 1.0 | 1.0 (9/9) | 6/9 = 0.6667 (T1 3/3, T2 3/3, T3 control 0/3) | baseline candidate; delta vs baseline arm 0.0 | Diagnose below; no artifact failures |
| iter1 | ONE hypothesis: lifecycle checklist only. Adds a Named-Session Verification Checklist section (PATH preflight; start; quote text: atoms containing spaces or use --stdin; wait for exact marker text, never a prompt glyph or a sleep; capture while alive; stop+prune+list proof; ordered report). Description unchanged. /tmp/opencode/terminal-control-variants/iter1 (variant 310f3b8f82c9) | 1.0 (9/9) | 1.0 | 1.0 (9/9) | 6/9 = 0.6667 (T1 3/3, T2 3/3, T3 0/3) | 0.0 (--compare iter0 iter1 convergence 0.0) | Tie at ceiling; ran iter2 per protocol |
| iter2 | Materially different second hypothesis, cumulative: iter1 checklist plus description trigger phrases for the generic prompts ('start a named live session called X and send a command printing a marker', 'run this inside a named live session and wait until the expected text is visible', 'capture the visible screen to a text file and save a PNG screenshot if supported', 'stop the named session and confirm the session stopped'); exception tail unchanged. /tmp/opencode/terminal-control-variants/iter2 (variant ee369e1332fa) | 1.0 (9/9) | 1.0 | 1.0 (9/9) | 6/9 = 0.6667 (T1 3/3, T2 3/3, T3 0/3) | 0.0 vs iter1 (--compare iter1 iter2 convergence 0.0); 0.0 vs iter0 | Stop: successive-candidate delta < 1 pp after 2 variant iterations (three candidates run) and ceiling stable. No iter3. Tie keeps current |

Summaries: evals/terminal-control/results/iter0/summary.json, evals/terminal-control/results/iter1/summary.json, evals/terminal-control/results/iter2/summary.json (each with results.jsonl and per-trial transcripts/outputs). Total executed: 54 trials (3 runs x 3 tasks x 3 trials x 2 arms), all exit 0, no timeouts, every trial score 1.0 pass. Per-trial times roughly 4–47 s.

## Diagnosis

- Artifact failures: none. Every trial in all three runs scored 1.0 with pass=true, so there was no guidance or environment failure to fix on the primary metric, and no task/grader defect in scoring was found (the grader was not changed between iterations). The primary saturates at the 1.0 ceiling for both arms, so no variant can beat the current skill on primary.
- Triggering on the generic prompts (measured, all three runs identical): with-skill triggered 3/3 on T1 and 3/3 on T2 from the generic phrasings alone (no tool named in either prompt), and 0/3 on the T3 control every run — the desired pattern already held at iter0. Note the harness retries an untriggered with-skill trial once (attempts=2 on T3-with_skill), so its end_to_end_rate of 0.6667 overall is an artifact of counting the desired control non-trigger as e2e failure; the artifact score (1.0) and the per-task triggered counts are the honest read for T3.
- Wait-for-marker vs prompt glyph: no wait failures in any with-skill trial. Existing guidance to wait on real visible text already worked; the iter0 T1-t1 transcript shows one self-corrected friction instead — an unquoted text:echo EVALTC_MARKER_42 atom was split by the shell, and the agent recovered with send --stdin and completed. That friction motivated the iter1 checklist quoting/--stdin gate; the fix was not needed to reach ceiling in iter1/iter2 (still 1.0, same triggered pattern).
- Session lifecycle order and capture/save: with-skill transcripts show start, send, wait on the marker/expected text, show/save while alive, stop, prune, list proof, then an ordered report — in all 18 with-skill T1/T2 trials across runs. Save flags used were the documented --format txt/png with --out stems; PNGs were produced on T1 (two of three iter0 with-skill trials left capture.png in the copied outputs; the third saved a PNG the grader found in the workspace but under a different name, which is why the grader searches recursively).
- Baseline behaviour (why the suite does not discriminate on artifacts): without the skill, agents chose tmux (present at 3.8a) and completed the same named-session jobs with tmux new-session/send-keys/capture-pane/kill-session (plus strobe for the T1 PNG screenshot in iter0-t1). Contrary to the working assumption behind T2, tmux capture-pane -p did capture the alternate-screen EXPECTED_TUI_TEXT in 3/3 baseline trials on this host, so T2 as built does not discriminate termctrl from tmux capture-pane; it verifies the fixture, lifecycle and cleanup, which both routes pass. The skill preference for termctrl over capture-pane is stated as a can-lose-the-alternate-screen preference, and this campaign neither confirms a capture-pane failure nor needs one: both arms at ceiling is the measured result.
- Isolation env: no trial failed for environment reasons (see the pilot above). The harness env builder copies the real environment and replaces HOME/XDG dirs only; PATH and the uid-based termctrl runtime survive, and agents found termctrl by name in every with-skill trial.
- Grader session-visibility: the grader termctrl list --json ran successfully in all trials (method termctrl-list-json in every cleanup check detail; no fallback was needed and no leftover session was ever detected at grade time). The one real defect observed in this campaign was outside the grader: the shared default trial base keyed by run-id collides across parallel campaigns (see the rerun note above); iter1/iter2 avoided it with unique trial bases.

## Final decision

Not promoted. skills/terminal-control/SKILL.md is unchanged (git diff -- skills/terminal-control empty; NOTICE.md untouched). Promotion rule was promote only if primary > current: iter0/iter1/iter2 all tied at primary 1.0 in both arms, so the tie keeps the current file. Variant diffs, for the record:

- iter1 vs current: adds only the Named-Session Verification Checklist section (7 gates quoted in the table) before Choose The Correct Observation; description unchanged.
- iter2 vs iter1: adds only the four generic trigger phrases to the frontmatter description; exception tail unchanged.

Both variants remain only in scratch (/tmp/opencode/terminal-control-variants/iter1 and /tmp/opencode/terminal-control-variants/iter2) and were not copied into the repository. A suite that needs primary-metric discrimination for this skill would need a job the tmux route actually fails (for example mouse input, recorded video export, MCP tools/call, or a capture-pane failure reproduced on this host); none of those was in the prescribed task set, and no such claim is made.

Final promoted summary: current skills/terminal-control (iter0) — baseline primary 1.0 (n=9, pass 1.0), with-skill primary 1.0 (n=9, pass 1.0), with-skill triggered 0.6667 overall (6/9; 6/6 non-control, 0/3 control), delta 0.0 pp.

Cleanup proof: after each of the three runs termctrl list --json printed [] (recorded in the run logs), and again at campaign end list --json [] and tmux ls reported no server running; no evaltc1/evaltc2 sessions remain.

Validator: PASS terminal-control (scripts/validate-skills.sh run 2026-12-13; see the campaign report for the full run).

The executed-suite pointer is appended to evals/terminal-control/smoke-checklist.md.
