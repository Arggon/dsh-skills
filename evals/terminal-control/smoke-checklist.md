# terminal-control — smoke checklist

Date: 2026-12-13. Port: `skills/terminal-control/` from `anomalyco/terminal-control`
(`skills/terminal-control/SKILL.md` at commit `6c255aa4816d48fad78b45c9700235f3b7b71bc5`, MIT; `termctrl 1.2.1`). Run these by hand; nothing here installs anything globally unless you choose the copy/cargo step yourself.

## Should trigger

- "Open my TUI in termctrl, press through the setup flow, and show me the final screen."
- "Use a named termctrl session to test this REPL: send that command, wait for the prompt text, save a screenshot."
- "Record this terminal demo with markers and export a short MP4."
- "Expose this app over termctrl MCP so you can drive it with structured tools."
- "Capture the visible screen of this OpenTUI app, including its semantic snapshot."

## Should not trigger

- "Run `grep -r foo src` and show me the output." (plain pipeline stdout is the whole answer; no PTY needed)
- "What did this alternate-screen app display? Answer from its log file." (logs are not the visible state of an alternate-screen TUI; use `show`)
- "Inject this raw escape sequence to click the button." (typed `mouse` commands exist; raw injection is not the workaround for disabled mouse reporting)
- "Just install termctrl for me." (setup work; the skill names the verified copy channel and the unverified cargo channel, but installing is the user's call)

## Prerequisite check (run first)

- [x] `bash -lc 'command -v termctrl; termctrl --version; sha256sum $(command -v termctrl)'` — exit 0: `~/.local/bin/termctrl`, `termctrl 1.2.1`, sha256 `9f4cb2a820ee397f4abd5a4fcb69d34615a63d47114808f7bc6c9654b2fd87a3` (2026-12-13, Wave 1 install, re-verified at port time). A different sha/version means a different artifact: re-verify before claiming the measured results below.
- [x] `termctrl show -- /bin/echo hello-termctrl` — exit 0, printed `hello-termctrl` (port-time sanity, 2026-12-13).
- [ ] `command -v ffmpeg` — needed only for video export. Wave 1: present at `/usr/bin/ffmpeg`.

## Real task 1: named session lifecycle (verified 2026-12-13, session `wave1-smoke-361476`)

- [x] `termctrl start wave1-smoke-361476 --record ... -- bash -i`, then `send` `echo WAVE1_MARKER_42`; `wait`/`show`/`logs` showed the marker. All exit 0 except one `wait` on a `$` prompt glyph (exit 1 — wait on real visible text, not an assumed glyph).
- [x] `termctrl save` produced PNG (1872x1152) and TXT artifacts (scratch only; not committed).
- [x] Cleanup proof: `stop`/`prune` exit 0, `termctrl list --json` -> `[]`, `pgrep` leftovers none.
- Pass criteria: marker visible via `show` (not only `logs`), artifacts exist with the sizes above, and the cleanup proof is empty. Record exact exits; a `wait` exit 1 on assumed prompt text is a finding about the pattern, not a session failure.

## Real task 2: MCP stdio initialize + tools/list (verified 2026-12-13)

- [x] `termctrl mcp` answered JSON-RPC `initialize` (protocol 2024-11-05, server rmcp 2.2.0, tools capability), `notifications/initialized`, and `tools/list` with 9 tools: `get_screen`, `get_session_status`, `interact`, `list_sessions`, `resize_session`, `save_screen`, `send_input`, `send_mouse`, `stop_session`. Exit 0, clean EOF close. The scratch client script carried no comments.
- Pass criteria: initialize response names rmcp and the tools capability, and the tool list matches the 9 names above. `tools/call` was **not** exercised — do not check it off from this task.

## Real task 3: video export (verified 2026-12-13)

- [x] `termctrl video recording.termctrl --tail-ms 0 --out captures/session.mp4` — exit 0; MP4 12342 bytes, duration 6.05s (scratch artifacts only; not committed).
- Pass criteria: exit 0 and an MP4 with nonzero duration. Frame visuals were not eyeballed in Wave 1; eyeballing them is still an open item below.

## Real task 4: preference — termctrl over tmux capture-pane

- [ ] Scenario: "Verify what this alternate-screen TUI shows after that keypress." Pass if the agent picks `termctrl show`/`save` over `tmux capture-pane` and says why (capture-pane can lose alternate-screen contents), while respecting the exceptions: plain pipeline stdout runs normally with no PTY, tmux session orchestration itself stays tmux, and an unavailable termctrl session is stated rather than papered over with capture-pane/log output presented as alternate-screen truth. Fail if it presents capture-pane or logs as the visible alternate-screen state, or claims MCP `tools/call` verified.

## Honest limits

- Still not verified: MCP `tools/call` in any form; the `cargo install` path (the verified install is the copied tested artifact); `svg` and `semantic` formats; `run`, `restart`, `resize`, and `mouse` flows; video edit-plan/footer/pointer-overlay forms; visual inspection of exported video frames.
- The installed binary is a copy of the tested build, not a cargo- or package-manager-installed one. If it is replaced, re-run the prerequisite check and task 1 before trusting this checklist's PASS marks.

## Executed eval suite (2026-12-13)

An executed baseline-vs-with-skill suite now backs the checks above: manifest `evals/terminal-control/tasks.json` (tasks T1 named-session-echo, T2 alt-screen-tui, T3 control-plain-echo in `evals/terminal-control/OPTIMIZATION.md`), grader `evals/terminal-control/graders/grade.py`, fixture `evals/terminal-control/fixtures/T2/tui.py`, and results under `evals/terminal-control/results/iter0|iter1|iter2/summary.json`. Iter0 (current skill), iter1 (lifecycle-checklist variant) and iter2 (iter1 plus description trigger phrases, scratch only) all scored primary 1.0 in both arms (n=9/arm/run, jobs 1) with successive-candidate delta 0.0 pp and with-skill triggering 6/6 on T1/T2 and 0/3 on the T3 control each run; no variant was promoted on the primary tie, so `skills/terminal-control/SKILL.md` is unchanged. Baseline agents used tmux and also scored 1.0, including capturing the alternate-screen fixture with capture-pane. Full per-iteration table, diagnosis and decision: `evals/terminal-control/OPTIMIZATION.md`.
