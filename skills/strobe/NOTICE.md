# NOTICE — strobe (port)

| Item | Value |
|---|---|
| This port | `skills/strobe/SKILL.md` and `skills/strobe/references/strobe-upstream-notes.md` (this directory) |
| Upstream repository | `anomalyco/strobe` — https://github.com/anomalyco/strobe |
| Upstream skill path | `skill/SKILL.md` |
| Upstream version at port time | npm `@hona/strobe` 0.44.1 (bin `strobe`, scope `@hona`); repo pushedAt 2026-12-11T22:22:00Z in smoke evidence |
| Licence | MIT (SPDX: `MIT`) — full text below, verbatim from the upstream `LICENSE` file |
| Port date | 2026-12-13 |

## Licence (verbatim)

```text
MIT License

Copyright (c) 2026 the strobe authors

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

- Copied the upstream `skill/SKILL.md` (57770 bytes at port time) into this repo as `skills/strobe/SKILL.md`; the upstream scratch copy was never edited in place. The port is 61358 bytes: the added Prerequisites section, frontmatter, and the small degraded pointers below account for the growth.
- Frontmatter rewritten to state when **not** to use the skill (correctness debugging unrelated to performance, hand-timed/single-run guesses presented as verdicts, timing on a shared CI runner, and installing strobe itself). Upstream triggers, playbooks, exit-code rules, commands, targets, bench-file API, machine behaviour, and `strobe.json` guidance are otherwise preserved faithfully, including upstream code-snippet comments in the HTTP-probe example.
- Host-neutral audit: upstream contained no absolute home-directory paths and no host-plugin routing, so there was nothing to strip. Project-relative paths (`perf/`, `strobe.json`, `node_modules/@hona/strobe/...`, `<state>/...`) were kept as upstream project-relative forms. The one home-relative path introduced by this port names strobe's own tool state as `~/.local/share/strobe`. Bundled reference paths resolve relative to the directory containing `SKILL.md`.
- Install channel: no pipe-to-shell installer appears in the upstream skill and none was added. The verified channel is npm/npx: `npx -y @hona/strobe` (package `@hona/strobe` 0.44.1). Upstream's primary Bun channel (`bun add -d @hona/strobe`, `bunx strobe ...`) is preserved in the text but degraded honestly: Bun was absent on the smoke host (`command -v bun` found nothing; `status --fast` reported `bun none`), so Bun pinning/running and Bun-hosted bench/record paths are unverified there and must be labelled as such until run with Bun present.
- `strobe up` NOT run at port time (superseded by the real run recorded below on 2026-12-13): upstream uses it to install the skill, start the daemon, fetch the trace engine, and set up MCP/deep helpers, calibration, autostart, and phone browser channels. It was not run in smoke or in this port, and `status --fast` reported the skill not installed, the daemon not running, and the engine not downloaded. Every `strobe up` mention retained from upstream is therefore marked unverified/prerequisite-blocked in the Prerequisites section; the phone-channel and Windows-deep-helper mentions stay as upstream facts under that umbrella.
- MCP degraded honestly: upstream MCP tools are described as available where a host exposes them through the daemon; the port states the daemon comes from the `strobe up` setup (unverified at port time, verified 2026-12-13 below), that no host MCP surface should be assumed, and that the CLI is the fallback.
- Moved sections (surgical, not wholesale): no standalone contributor-only heading existed upstream — every heading is user-facing — so no section was moved whole. Three upstream-internal items moved to `references/strobe-upstream-notes.md`, each leaving a pointer in `SKILL.md`: (1) the `SPEC.md` design-document pointer and its section references (§10, §11.2), which point at a document not shipped with this port; (2) the Node-host script-series history-revision sentences for releases 0.31.0/0.32.0, removed from "Where is the memory?"; (3) the CI scrubbing implementation sentences (§11.2), removed from "In CI" while keeping the user-facing no-names guarantee in `SKILL.md`.
- Excluded, deliberately: the rest of the upstream repo was not copied (no `SPEC.md`, source, schema JSON, README, examples, or CI action code). Paths such as `node_modules/@hona/strobe/schema/result.v1.json` therefore require the installed `@hona/strobe` package in the user's project, exactly as upstream intends.
- No bundled scripts: this skill ships prose plus the one references file above.

## Verification (2026-12-13, smoke and port)

Evidence: `smoke-batch1.md` (strobe section) in scratch, upstream raw copy `strobe/SKILL.md.raw` (57770 bytes) in scratch.

- `gh repo view anomalyco/strobe --json description,licenseInfo,homepageUrl,pushedAt,url,isArchived` -> exit 0; MIT licence, pushedAt 2026-12-11T22:22:00Z.
- `gh api repos/anomalyco/strobe/license` and `gh api repos/anomalyco/strobe/contents/LICENSE` -> exit 0; MIT, Copyright (c) 2026 the strobe authors (text above).
- `gh api repos/anomalyco/strobe/contents/skill/SKILL.md` -> exit 0; size 57770, path `skill/SKILL.md`.
- `npm view @hona/strobe version bin license repository.url` -> exit 0; version 0.44.1, bin `strobe`, licence MIT, repository `anomalyco/strobe`.
- `npx -y @hona/strobe --version` -> exit 0; `strobe 0.44.1 (53da950254, build 95b6262b3a099dd1)`.
- `npx -y @hona/strobe status --fast` -> exit 0; `os` Omarchy kernel line OK, `cpu` Ryzen 5 5600X OK, `bun none`, `daemon not running: strobe up starts it`, `skill not installed: strobe up installs it`, `engine ... (not downloaded)`, `data 0 recordings`. Status wrote about 4.0 KB of tool state under `~/.local/share/strobe`.
- `command -v bun`, `command -v strobe` -> not found on the smoke host (npx on-demand was the channel used).
- Not verified: `strobe up` in any form; any `bench`/`record`/`run --check` timed comparison; Bun (`bun add`, `bunx`, Bun-hosted script targets) paths; MCP through the daemon; the GitHub Action; `report --update-pr`; phone/emulator/iPhone paths; Windows and macOS specifics. Only `--version` and `status --fast` passed.

## Wave-2 recheck (2026-12-13)

- bunx @hona/strobe --version -> exit 0, strobe 0.44.1 (53da950254, build 95b6262b3a099dd1). bunx @hona/strobe status --fast -> exit 0, bun line /usr/bin/bun · 1.4.5. At that point strobe up and Bun-hosted bench/record paths remained unverified; both were then verified in the real run below (`record` still unverified).

## Wave-2 real `strobe up` + bench (2026-12-13)

Real `HOME` run, after isolated-`HOME` practice in Wave 1 proved no repo clobber. No `leave` was run; the daemon is left in the state `up` intends.

- Pre-snapshot: `git status --porcelain` clean (exit 0); repo `skills/strobe/SKILL.md` sha256 `32c98d680899993f36b73c4c46310ada21b3132493dc27c5f62f68916d5aaafb` (61,507 bytes) before `up`; `~/.agents/skills/strobe` symlink -> this repo's `skills/strobe`; `pgrep -x strobe` none; `~/.local/bin/strobe`, `~/.config/opencode/skills/strobe` and `~/.config/systemd/user/strobe.service` all absent.
- Config backup before `up`: `~/.config/opencode/opencode.json` copied to `/tmp/opencode/strobe-real-backup/opencode.json.pre-up` (mode 600, 5,270 bytes, sha256 `3331870baab17e3f01711e2529b6693244053556915d01c53d1ba1da5d0f59f2`). Top-level keys before (names only, values never printed): `$schema`, `update`, `compaction`, `experimental`, `providers`, `mcp`; MCP servers present: `rea`, `unreal`, `browse`.
- `bunx @hona/strobe up --help` and `leave --help`/`bench --help` inspected first (each exit 0). Real run: `timeout 300 bunx @hona/strobe up` with stdin `</dev/null` -> exit 0 in about 16 s. Output: binary `~/.local/bin/strobe` replaced; engine `trace_processor v59.1` (sha256 prefix `2434129a3af4...`) at `~/.local/share/strobe/engine/v59.1/`; daemon running on `127.0.0.1:47575`, starts at login via `~/.config/systemd/user/strobe.service`; MCP registered `strobe` at `http://127.0.0.1:47575/mcp`, live in 6 opencode locations; skill at `~/.config/opencode/skills/strobe/SKILL.md`; calibrate 4/4; then `strobe up: done`.
- Post-up status: installed `~/.local/bin/strobe status` and `status --fast` both exit 0, with `daemon running on 127.0.0.1:47575 (MCP)`, `autostart starts at login`, `skill installed, this build's`, engine `trace_processor v59.1`, calibrate `15,900 us`. `systemctl --user is-enabled strobe` -> `enabled` (exit 0); `systemctl --user status strobe` -> active (running). `pgrep -x strobe` -> exactly one daemon process.
- Repo clobber check: repo `SKILL.md` sha256 unchanged after `up` and after the benches (`32c98d680899993f36b73c4c46310ada21b3132493dc27c5f62f68916d5aaafb`, 61,507 bytes at up time), `~/.agents/skills/strobe` symlink intact, `git status --porcelain` clean before docs edits. This port file was then edited only by the docs update recording this run, so its later hash differs for that reason alone.
- Second (upstream) skill, expected-new and left in place: `~/.config/opencode/skills/strobe/SKILL.md`, 57,837 bytes, sha256 `87bff9255f899a40136b900612380b995ad552365484255d2ef7f0f88255f3b1`. It differs from this repo port. Which copy a host discovers first when both `~/.agents/skills/strobe` (this repo) and `~/.config/opencode/skills/strobe` (upstream) are present is untested.
- Config integrity: top-level keys unchanged after `up` (`$schema`, `update`, `compaction`, `experimental`, `providers`, `mcp`); only addition is `mcp.servers.strobe` (file 5,270 -> 5,488 bytes; post sha256 `74dda4bdf9e2860c583d59bf06310a2b557ce9cbbf31368bc30de73dc2b92cba`). No keys lost, file not corrupt, backup not restored. Header/token values were never printed.
- Bench, scratch dirs outside the repo (`/tmp/opencode/strobe-bench-test`, `/tmp/opencode/strobe-init-test`): `strobe run --base true --head 'sleep 0.2' --check --primary run.duration` -> exit 0, pass (exp_56e403, no verdict by design). Timed pair `strobe run --base /usr/bin/true --head '/usr/bin/sleep 0.2' --primary run.duration --pairs 8` -> exit 0, primary `run.duration` `1,438 us -> 201,775 us +13900% [+13324% ... +14287%] slower (warned)` (exp_bf005c). Bench file (`cli("/usr/bin/true")` fast vs `cli("/usr/bin/sleep 0.2")` slow, `ctx.exec()`, primary `run.duration`): `--head slow --check` -> exit 0 pass `201,841 us` (exp_3a77cd); timed `--base fast --head slow --pairs 8` -> exit 0, primary `1,405 us -> 201,772 us +14123% [+13350% ... +14910%] slower` (exp_903218). True-vs-sleep is a sanity A/B, not a product claim; an `OverheadBudget` warning fired on the fast block.
- Stop/remove (not run): `strobe leave` undoes `up`; `strobe leave --yes` also deletes recordings and experiments (per `strobe leave --help`, exit 0 when inspected).
- Still unverified: `record` in any form; deep mode/UAC helpers (`status` shows `! deep native stacks: perf events, user frames (kernel frames need perf_event_paranoid 1 or CAP_PERFMON)`); phone/mobile/emulator paths; web/lib/server/native/electron/tty bench targets; MCP tool calls through a host surface (registration and daemon verified, host tool use not exercised here); the GitHub Action; `report --update-pr`; Windows and macOS specifics.

## Wave 2 preference pass (2026-12-13)

- Added a Preference section to `SKILL.md`: prefer strobe over hyperfine/hand-timing when the daemon is up and a defensible verdict or explanation is needed (paired stats/verdicts, overhead budget, trace/attribution), with exceptions for quick shell-loop timing in scripts/CI where strobe setup is absent and for microbenchmarks inside a bench harness itself.
- Honesty labels: measured locally (strobe 0.44.1 daemon running on `127.0.0.1:47575` with autostart; `cli()`-target timed verdict, true vs `sleep 0.2`) vs hyperfine absent on this host, so no local A/B and no measured strobe-over-hyperfine claim. `record`, deep/UAC, phone, and web/lib/server/native/electron/tty targets remain unverified and were not upgraded. `strobe leave` remains the documented stop/remove verb; no `leave`/`up` was run for this pass. The upstream copy at `~/.config/opencode/skills/strobe/SKILL.md` was not edited (sha256 before/after checked separately by the editor).
