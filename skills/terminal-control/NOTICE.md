# NOTICE — terminal-control (port)

| Item | Value |
|---|---|
| This port | `skills/terminal-control/SKILL.md` (this directory) |
| Upstream repository | `anomalyco/terminal-control` — https://github.com/anomalyco/terminal-control |
| Upstream skill path | `skills/terminal-control/SKILL.md` |
| Upstream commit at port time | `6c255aa4816d48fad78b45c9700235f3b7b71bc5` (clone HEAD, `origin https://github.com/anomalyco/terminal-control.git`) |
| Upstream version at port time | `termctrl 1.2.1` (`Cargo.toml`: package `terminal-control` 1.2.1, bin `termctrl`); crates.io max version also 1.2.1 |
| Licence | MIT (SPDX: `MIT`) — full text below, verbatim from the upstream `LICENSE` file at the commit above |
| Port date | 2026-12-13 |

## Licence (verbatim)

```text
MIT License

Copyright (c) 2026 Kit Langton

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Porting decisions

- Copied the upstream `skills/terminal-control/SKILL.md` (at commit `6c255aa4816d48fad78b45c9700235f3b7b71bc5`) into this repo as `skills/terminal-control/SKILL.md`; the upstream clone was never edited in place. Upstream triggers, the smallest-workflow-first routing, observation choice, precise input, OpenTUI operation, deliberate evidence retention, and problem recovery are preserved faithfully.
- Frontmatter rewritten to state when **not** to use the skill (plain piped commands whose stdout is the whole answer, inventing alternate-screen contents from logs, raw escape injection where typed input exists), keeping the upstream trigger text.
- Host-neutral edits: added the paths-relative-to-working-directory note; no absolute home paths and no host-plugin-required routing were introduced. The one host-relative path named is the tool's own install location `~/.local/bin/termctrl` in the verified-install note.
- Added a Prerequisites section recording the verified install channel honestly: copy of the exact tested build artifact onto PATH (sha256 `9f4cb2a820ee397f4abd5a4fcb69d34615a63d47114808f7bc6c9654b2fd87a3`, `termctrl 1.2.1`), with the crates.io path (`cargo install --locked terminal-control`) noted as the alternative but **not run**, and the source-rebuild requirements (Rust 1.93+, Zig 0.15.2, Git, network; `ffmpeg` for video) stated from the upstream README.
- Added explicit MCP, video, and cleanup-proof sections bounded to what was measured: MCP `initialize`/`tools/list` only, plain video export only, stop/prune/list/pgrep cleanup only.
- Code snippets carry no comments (repo rule); upstream snippets carried none.
- Excluded, deliberately: the rest of the upstream repo (Rust source, packages, schemas, docs, screenshots, scripts). No `termctrl` binary is bundled in this repo. The skill is prose only.

## Verification (2026-12-13, Wave 1 measurement; cheap items re-run at port time)

Evidence: Wave 1 full-session/MCP/video smokes in scratch (artifacts under the throwaway captures directory, not committed), plus the live re-runs at port time below.

- Install: tested artifact copied to `~/.local/bin/termctrl`; sha256 `9f4cb2a820ee397f4abd5a4fcb69d34615a63d47114808f7bc6c9654b2fd87a3`; `termctrl 1.2.1`; source clone at commit `6c255aa4816d48fad78b45c9700235f3b7b71bc5`. The copy was chosen to preserve the exact tested binary; `cargo install` paths were not run (crates.io max was also 1.2.1).
- Port-time re-verify: `command -v termctrl` -> `~/.local/bin/termctrl`; `termctrl --version` -> `termctrl 1.2.1`; `sha256sum` -> the sha above (exit 0). `termctrl show -- /bin/echo hello-termctrl` -> exit 0, printed `hello-termctrl`.
- Named session `wave1-smoke-361476`: `start bash -i --record`, `send` `echo WAVE1_MARKER_42`, `wait`/`show`/`logs` showed the marker, `save` PNG (1872x1152) + TXT, `stop`/`prune`, `list --json []`, no leftover processes. All exit 0 except one `wait` on a `$` prompt glyph (exit 1; the live prompt glyph differs).
- MCP stdio: real JSON-RPC `initialize` (protocol 2024-11-05, server rmcp 2.2.0, capabilities tools) + `notifications/initialized` + `tools/list` (9 tools: `get_screen`, `get_session_status`, `interact`, `list_sessions`, `resize_session`, `save_screen`, `send_input`, `send_mouse`, `stop_session`), exit 0, clean EOF close.
- Video: `ffmpeg` present at `/usr/bin/ffmpeg`; `termctrl video recording.termctrl --tail-ms 0 --out captures/session.mp4` exit 0; MP4 12342 bytes, duration 6.05s.
- Not verified: MCP `tools/call` in any form; the cargo-install path; `svg` and `semantic` output formats; `run`, `restart`, `resize`, and `mouse` flows (CLI or MCP); video edit-plan/footer/pointer-overlay forms; visual inspection of exported video frames.

## Wave 2 preference pass (2026-12-13)

- Added a Preference section to `SKILL.md`: prefer `termctrl` over `tmux capture-pane` for alternate-screen/full-screen TUI verification (capture-pane can lose alternate-screen contents), with exceptions for plain pipeline stdout tasks (run normally), tmux session orchestration itself, and when no termctrl session is available.
- Honesty labels carried over unchanged: measured locally (termctrl 1.2.1 at `~/.local/bin/termctrl`; tmux 3.8a present, re-checked 2026-12-13) vs unverified (MCP `tools/call`, `svg`/`semantic`, `run`/`restart`/`resize`/`mouse`). The preference upgrades no unverified claim.
