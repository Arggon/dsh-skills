---
name: terminal-control
description: "Use termctrl to drive and verify terminal applications in a real PTY: read visible screens, run named live sessions, send typed keyboard and mouse input, wait for text, save txt/png evidence, record timelines with markers, export edited MP4 video, or expose the same sessions over MCP stdio. Use when an agent must operate or test a TUI, REPL, interactive CLI, shell process, or OpenTUI application and needs the actual visible screen, not piped stdout. Not for plain pipeline commands whose stdout is the whole answer (run them normally), not for inventing screen contents from logs of alternate-screen apps, and not for raw escape-sequence injection where typed input exists. Verified 2026-12-13: installed termctrl 1.2.1, named-session lifecycle with save png/txt, MCP initialize and tools/list over stdio, and video export to MP4; MCP tools/call, cargo-install path, svg/semantic formats, and run/restart/resize/mouse flows remain unverified (see Prerequisites)."
---

# Terminal Control

Use `termctrl` to observe the actual visible terminal state and drive interaction deterministically. Paths to the user's project, recordings, and artifacts resolve relative to that project (the working directory), not to this skill. This skill bundles no scripts of its own.

## Prerequisites and getting termctrl (verified channel)

- **Installed binary, verified 2026-12-13.** `termctrl 1.2.1` at `~/.local/bin/termctrl`, sha256 `9f4cb2a820ee397f4abd5a4fcb69d34615a63d47114808f7bc6c9654b2fd87a3`. Check before trusting it:

  ```bash
  bash -lc 'command -v termctrl; termctrl --version; sha256sum $(command -v termctrl)'
  termctrl show -- /bin/echo hello-termctrl
  ```

  Expected: the binary path, `termctrl 1.2.1`, the sha256 above above, and `hello-termctrl` with exit 0. That install was a copy of the exact tested build artifact, chosen to preserve the tested binary; a sha or version mismatch means you are not running the verified artifact — re-verify or reinstall deliberately, and record what changed.

- **Install methods.** The verified method is copying a built `termctrl` artifact onto PATH (for example into `~/.local/bin/`). The crates.io alternative is `cargo install --locked terminal-control` (crates.io max version was also 1.2.1 at verification time); that cargo path itself was **not run**, so label it unverified until you run it and re-check `--version` and the sha. Rebuilding from source needs Rust 1.93 or newer, Zig 0.15.2, Git, and network access while the pinned terminal core builds; video export additionally needs `ffmpeg` on PATH. No pipe-into-a-shell install is used or needed.

- **Verified surface (2026-12-13).** Named-session lifecycle: `start bash -i --record`, `send` a marker echo, `wait`/`show`/`logs` showed the marker, `save` produced PNG (1872x1152) and TXT, `stop`/`prune`, then `list --json []` and no leftover processes (all exit 0; one `wait` on a `$` prompt glyph exited 1 because the live prompt glyph differs — wait on real visible text). MCP stdio: `termctrl mcp` answered a real JSON-RPC `initialize` (protocol 2024-11-05, server rmcp 2.2.0, tools capability), `notifications/initialized`, and `tools/list` with 9 tools (`get_screen`, `get_session_status`, `interact`, `list_sessions`, `resize_session`, `save_screen`, `send_input`, `send_mouse`, `stop_session`), exit 0 with a clean EOF close. Video: `termctrl video recording.termctrl --tail-ms 0 --out captures/session.mp4` exited 0 and produced a 12342-byte MP4 of 6.05s duration (recorded frames were not visually inspected).

- **Not verified — say so, do not imply otherwise.** MCP `tools/call` in any form, the cargo-install path, `svg` and `semantic` output formats, the `run`, `restart`, `resize`, and `mouse` CLI flows, and visual inspection of exported video frames. A passing `initialize`/`tools/list` is not a tool call; a produced MP4 file is not a watched video.

## Preference: termctrl over tmux capture-pane for TUI verification

- **Prefer `termctrl` over `tmux capture-pane` when you need to verify what an alternate-screen or full-screen TUI actually shows.** `tmux capture-pane` can lose alternate-screen contents, whereas `termctrl show`/`save` read the terminal's visible screen state. This is a deliberate preference for that verification job, not a claim that tmux is generally inferior.
- **Exceptions — do not apply the preference when:** the task is plain pipeline stdout (run it normally, no PTY needed); the work is tmux session orchestration itself; or no termctrl session is available (then say so and fall back explicitly, rather than presenting capture-pane or log output as alternate-screen truth).
- **Honesty labels.** Measured 2026-12-13: `termctrl 1.2.1` at `~/.local/bin/termctrl` — named-session lifecycle, `save` PNG/TXT, video MP4 export, MCP `initialize` + `tools/list`; tmux 3.8a present on this host (re-checked). Claimed but unverified, and not upgraded by this preference: MCP `tools/call` in any form, plus `svg`/`semantic` formats and the `run`/`restart`/`resize`/`mouse` flows.

## Start With The Smallest Workflow

Read a disposable terminal application's settled visible screen when no further interaction is required:

```bash
termctrl show -- my-terminal-app
```

Keep an application alive when interaction or repeated inspection is required:

```bash
termctrl start app -- my-terminal-app
termctrl wait app "Ready"
termctrl show app
termctrl send app text:help enter
termctrl wait app "Commands"
termctrl show app
termctrl stop app
```

Always stop named sessions after use unless the user explicitly wants the live process retained.

Keep an application visible and human-controlled in the current terminal pane while exposing the same session controls to agents:

```bash
termctrl run -- /usr/bin/nvim
termctrl run editor -- nvim
```

The form without `NAME` uses the executable basename (`nvim`) and fails on a name collision; it never chooses a suffixed name. Pass an explicit name when running multiple copies. The `run` flow was not exercised in the 2026-12-13 verification; treat it as upstream-documented until run.

## Choose The Correct Observation

- Use `show` for current visible screen text. Prefer it for reasoning about full-screen TUIs.
- Use `logs` for readable retained output from normal-screen tools and log-like commands.
- Use `save --format ... --out ...` only when a persisted artifact is required.
- Use `video` only after explicitly recording a timeline with `--record`.

Do not treat logs as the visible state of an alternate-screen TUI.

Named-session reads return immediately by default. Add settling only when intentionally waiting for quiet output. `wait` defaults to five seconds; set `--timeout` only when choosing another limit.

For fast demos, keep the session alive, omit `--pace-ms` unless slow typing is intentional, and combine a known transition into one shell call:

```bash
termctrl send app text:help enter && termctrl wait app "Commands" && termctrl show app
```

The wait ends as soon as the text appears; its timeout is a maximum, not a fixed delay. Do not insert sleeps between these commands. Inspect text during interaction, save PNGs only for visual checks or requested evidence, and export video after driving the app. With MCP, prefer `interact` with `waitFor` to combine keyboard input, readiness, and a screen read in one tool call (note: `interact` via MCP was listed by `tools/list` but no `tools/call` was exercised in verification).

## Drive Input Precisely

Send plain text with `text:<value>` and named keys as separate input atoms:

```bash
termctrl send app text:/connect enter
termctrl send app down enter
termctrl send app ctrl-c
printf '%s' 'multiline prompt' | termctrl send app --stdin
```

Use `wait` after sending input instead of sleeping or assuming that the interface has updated.

For mouse-enabled applications, use typed mouse commands with zero-based cell coordinates:

```bash
termctrl mouse app move 12 4
termctrl mouse app click 12 4
termctrl mouse app down 12 4
termctrl mouse app move 20 4
termctrl mouse app up 20 4
```

`move` hovers when no button is held; down/move/up drags. `--button right` or `middle`, `--shift`, `--alt`, and `--ctrl` are optional. The app must enable mouse reporting; hover requires any-event tracking. Coordinates outside the resized viewport fail. Do not work around disabled reporting by injecting raw escape sequences. Restart older named sessions if the command requests it. The mouse flow was not exercised in the 2026-12-13 verification (CLI or MCP); report it unverified until run against an app that enables mouse reporting.

For recorded demos, opt into `video --pointer-overlay` to show mouse input with smooth travel, subtle press compression, and fades. This defaults to 60 fps and does not delay actual input. Use `--pointer-reduced-motion` to keep fades only. Trim/speed/hold edits stay on the same source clock. Only typed mouse commands provide overlay evidence; raw bytes and forwarded human input do not. `show`/`save` remain plain terminal evidence, separate from the video overlay.

## Operate OpenTUI Applications

Use the OpenTUI host handshake for applications such as OpenCode:

```bash
termctrl start app --host opentui --cols 112 --rows 34 -- opencode
termctrl wait app "/connect"
termctrl show app
termctrl show app --format semantic
```

Use `resize` when the application requires more visible area. Use `restart app` to reuse stored launch settings after a deliberate application restart. Neither `resize`/`restart` nor the `semantic` format was exercised in the 2026-12-13 verification; the host handshake above is upstream-documented until run.

## MCP Over Stdio

Serve named sessions as MCP tools over stdio:

```bash
termctrl mcp
```

Verified by a real JSON-RPC exchange (2026-12-13): `initialize` (protocol 2024-11-05, server rmcp 2.2.0, tools capability), `notifications/initialized`, and `tools/list` returning 9 tools: `get_screen`, `get_session_status`, `interact`, `list_sessions`, `resize_session`, `save_screen`, `send_input`, `send_mouse`, `stop_session`. Exit 0 with a clean EOF close. No `tools/call` was exercised, so do not present the server as driving a session over MCP until a call (for example `list_sessions` against a live named session) has actually returned. `list_sessions` accepts `state`, `command`, or `cwd` filters; `get_session_status({ name })` returns complete structured status without parsing CLI output.

## Retain Evidence Deliberately

Save only requested formats:

```bash
termctrl save app --format txt --format png --out artifacts/current
```

Record demos only when the user wants a retained timeline or video. Add markers while the session is running, inspect them after stopping, then export with an explicit edit plan:

```bash
termctrl start app --record artifacts/run.termctrl -- my-terminal-app
termctrl wait app "Ready"
termctrl mark app ready
termctrl send app text:demo enter
termctrl wait app "Done" --timeout 60000
termctrl mark app done
termctrl stop app
termctrl markers artifacts/run.termctrl
termctrl show --recording artifacts/run.termctrl --at-marker done
termctrl video artifacts/run.termctrl --edit artifacts/run-edit.json --footer --out artifacts/run.mp4
```

Video export requires `ffmpeg` on PATH. Without `--edit`, timing is preserved as observed; `--tail-ms 0` avoids an artificial final hold, and `--footer` adds caption, timecode, and branding for polished demos. The plain export (`video recording.termctrl --tail-ms 0 --out captures/session.mp4`) was verified 2026-12-13 (exit 0, 12342-byte MP4, 6.05s); the edit-plan, footer, and pointer-overlay forms above were not exercised in that run, and exported frames were not visually inspected.

Use edit-plan `speed` values conservatively when terminal text should remain readable. Use `hold_ms` or `--tail-ms` when the final frame is the payoff. Pass `--footer` when a polished demo should show the clip caption, elapsed timecode, and `TERMINAL CONTROL` branding in a bottom footer; omit it for ordinary videos.

Treat `.termctrl` recordings, ANSI transcripts, screen artifacts, command arguments, and terminal input as potentially sensitive. Do not retain them unless needed, and do not expose their contents unnecessarily.

## Cleanup Proof

After stopping a session, prove nothing is left behind before reporting done:

```bash
termctrl stop app
termctrl prune
termctrl list --json
pgrep -af termctrl
```

Expected on a clean host: `list --json` shows `[]` (or only sessions you deliberately retained) and `pgrep` finds no leftover session processes for the stopped name. The 2026-12-13 verification ended exactly this way: stop/prune exit 0, `list --json []`, no leftovers.

## Recover From Problems

- Run `termctrl status app` to inspect state and launch settings.
- Run `termctrl list` to discover running named sessions. Add `--state`, `--command`, or `--cwd` when narrowing discovery; use `--all` only when retained exited or unavailable entries are relevant.
- MCP agents can pass `state`, `command`, or `cwd` to `list_sessions` and use `get_session_status({ name })` for complete structured status without parsing CLI output.
- If a session socket path is too long, set `TERMCTRL_RUNTIME_DIR` to a short private directory under `/tmp` before starting sessions.
- If `termctrl` is unavailable, install Terminal Control with `cargo install --locked terminal-control` (unverified path, see Prerequisites) or ask the user which installed binary to use.
