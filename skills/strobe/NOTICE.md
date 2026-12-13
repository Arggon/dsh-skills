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
- `strobe up` NOT run: upstream uses it to install the skill, start the daemon, fetch the trace engine, and set up MCP/deep helpers, calibration, autostart, and phone browser channels. It was not run in smoke or in this port, and `status --fast` reported the skill not installed, the daemon not running, and the engine not downloaded. Every `strobe up` mention retained from upstream is therefore marked unverified/prerequisite-blocked in the Prerequisites section; the phone-channel and Windows-deep-helper mentions stay as upstream facts under that umbrella.
- MCP degraded honestly: upstream MCP tools are described as available where a host exposes them through the daemon; the port states the daemon comes from the unverified `strobe up` setup, that no host MCP surface should be assumed, and that the CLI is the fallback.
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

- bunx @hona/strobe --version -> exit 0, strobe 0.44.1 (53da950254, build 95b6262b3a099dd1). bunx @hona/strobe status --fast -> exit 0, bun line /usr/bin/bun · 1.4.5. strobe up and Bun-hosted bench/record paths remain unverified.