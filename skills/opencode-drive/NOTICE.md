# NOTICE — opencode-drive (port)

| Item | Value |
|---|---|
| This port | `skills/opencode-drive/SKILL.md` (this directory) |
| Upstream repository | `anomalyco/opencode-drive` — https://github.com/anomalyco/opencode-drive |
| Upstream skill path | `skills/opencode-drive/SKILL.md` |
| Upstream version at port time | npm `opencode-drive` v2.5.0; repo pushes noted 2026-12-01 in smoke evidence |
| Licence | MIT (SPDX: `MIT`) — full text below, verbatim from the upstream `LICENSE` file in the scratch clone |
| Port date | 2026-12-13 |

## Licence (verbatim)

```text
MIT License

Copyright (c) 2026 opencode-drive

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

- Copied the upstream `skills/opencode-drive/SKILL.md` into this repo and ported it here; the upstream cache/clone was never edited in place.
- Frontmatter rewritten to state when to use **and** when not to use (this repo's format rule). Upstream triggers, workflow, commands, Effect examples, catalog, recording, network-chaos, live-interaction, issue-reporting, and prune guidance are otherwise preserved faithfully, including upstream code-snippet comments.
- Host-neutral edits only: example checkout paths changed from `~/projects/...` to `$HOME/projects/...` and from `/path/to/...` placeholders to `<path-to-...>`; the macOS `/Applications/OpenCode.app` default is kept but labelled macOS-only with an explicit-path alternative. A reference to `test/manual/tui-regressions/optimistic-create-demo.ts` is now qualified as living in a drive source checkout. No absolute home-directory paths were introduced.
- Added a Prerequisites section stating the bun requirement honestly: Bun >=1.3.14 on PATH (repo pins `bun@1.4.2`), the published bin's bun shebang, and the measured failure without it (npm bin alone exit 127). The smoke fallback `npx -y bun@1.4.2` is labelled a fallback used because bun was absent on the smoke host, not an install. Also stated: exact `effect@4.0.1` peer, `opencode2` taken from PATH (Drive downloads/pins no OpenCode), and ffmpeg only for MP4 export.
- Degraded host surfaces honestly in text: OpenCode Desktop (`launch: "gui"`) and Rune (`launch: "gui-rune"`) need their own builds; if unavailable, the skill now says to say so and fall back to TUI scripts rather than implying the surface exists. Upstream host-specific skill-install routing (a `--agent` flag) was not baked in as required routing.
- Excluded, deliberately: the rest of the drive repo was **not** copied (no `packages/drive` sources, no `apps/catalog`, no test/manual demos, no assets/fonts). The upstream skill directory contained only `SKILL.md`, so there were no sibling scripts/references to copy into `scripts/` or `references/`. Commands that need a drive checkout (catalog reproduce/capture, the manual demo script) are kept as text and now say a checkout is required.
- No bundled scripts: paths in the skill resolve relative to the user's workspace, a drive checkout, or an OpenCode checkout, as stated at the top of the ported skill.

## Verification (2026-12-13, smoke)

Evidence: `/tmp/opencode/smoke-batch2.md` (opencode-drive section), scratch clone `/tmp/opencode/drive-clone`.

- `command -v bun` -> NOTFOUND on the smoke host (node v26.14.0 and cargo present). Fallback: `npx -y bun@1.4.2` (verified `1.4.2`).
- `git clone --depth 1 https://github.com/anomalyco/opencode-drive.git /tmp/opencode/drive-clone` -> exit 0; `npx -y bun@1.4.2 install` -> exit 0.
- `cd /tmp/opencode/drive-clone && npx -y bun@1.4.2 run check` -> exit 0, `41 pass / 0 fail`.
- CLI `--help` via `npx -y bun@1.4.2 run src/cli/index.ts --help` in `packages/drive` -> exit 0, listed `init script check run start send list prune dir restart stop`.
- Negative check: `npx -y opencode-drive@2.5.0 --help` without bun on PATH -> exit 127, `env: 'bun': No such file or directory`.
- Not verified: launching OpenCode itself or running an Effect drive program end to end. Only `check` and `--help` passed in smoke.

## Wave-2 recheck (2026-12-13)

- Bun 1.4.5 on PATH. bunx opencode-drive --help -> exit 0; bunx opencode-drive --version -> exit 0 (opencode-drive v2.5.0). Scratch clone: bun run src/cli/index.ts --help in packages/drive -> exit 0; root bun run check -> exit 0 (41 pass / 0 fail catalog tests). Launching OpenCode end to end remains unverified.
