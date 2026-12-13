# NOTICE - baku

Port of the upstream `baku` skill (Tier B) from `anomalyco/baku`, with the
upstream sibling `style-pack` skill included as a reference file (see
Porting decisions). This file records provenance, the exact licence
finding, porting decisions and the verification actually run for this
port. It does not replace the upstream licence, which is quoted in full
below.

## Upstream source

| Item | Value |
|---|---|
| Repository | https://github.com/anomalyco/baku |
| Skill (main) | `.opencode/skills/baku/SKILL.md` (16953 bytes in the fetched raw) |
| Skill references | `.opencode/skills/baku/references/{js,animation,scene}.md` |
| Sibling skill | `.opencode/skills/style-pack/SKILL.md` (17669 bytes in the fetched raw), ported to `references/style-pack.md` |
| Tool | Baku `ba` CLI v0.5.1 - agent-first headless Blender 5.3 daemon; agents write Psychoscript (bpy-style JavaScript) programs, no Python. Psychoscript itself is `anomalyco/psychoscript` (MIT per `gh api repos/anomalyco/psychoscript`, checked 2026-12-13), a confined JavaScript runtime; it is a separate project and is not vendored here. |
| Release verified | v0.5.1, asset `baku-0.5.1-linux-x64.tar.zst` (316338132 bytes), sha256 `d562c4a528cefd33eb1f56c62f3581f168c1e1d008812ebcebd342edfb06f6ca` |

Fetched raws used as the port source were saved by the batch-1 smoke job
under the scratch upstream dir; the three `baku` reference files were
fetched fresh from repo HEAD for this port (see below). The release
tarball's bundled `skills/baku/` copy was used only to cross-check:
its `animation.md` and `scene.md` are byte-identical to repo HEAD,
while its `js.md` (4380 bytes) is older than repo HEAD (5184 bytes) -
the repo HEAD version is the one ported.

## Licence - exact finding (critical)

GitHub's licence detection reports **Other / NOASSERTION** for this
repository (`gh api repos/anomalyco/baku` -> licence spdx `NOASSERTION`,
name `Other`, url null). That label is misleading. The repository root
`LICENSE` file (920 bytes; verified 2026-12-13 via
`gh api repos/anomalyco/baku/contents/LICENSE` raw, and identical in
size and text to the copy in the release tarball root) states, verbatim:

> GNU GENERAL PUBLIC LICENSE
> Version 3, 29 June 2007
>
> Baku links directly against Blender 5.3 in-process via libbaku.so.
> In accordance with Blender's licensing terms, the entire Baku codebase
> is licensed under the GNU General Public License, version 3 or (at your option)
> any later version (GPL-3.0-or-later).
>
> This program is free software: you can redistribute it and/or modify it under
> the terms of the GNU General Public License as published by the Free Software
> Foundation, either version 3 of the License, or (at your option) any later
> version.
>
> This program is distributed in the hope that it will be useful, but WITHOUT
> ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
> FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
>
> You should have received a copy of the GNU General Public License along with
> this program. If not, see <https://www.gnu.org/licenses/>.

So the exact licence is **GPL-3.0-or-later** for the entire Baku
codebase, despite the `other` label from GitHub. **Flag:** this is a
strong-copyleft licence, not a permissive one. This port therefore
carries this notice and attribution, modifies the text only as listed
under Porting decisions, and does not relicense the upstream text.
Anyone redistributing this port should treat the ported upstream skill
text as GPL-3.0-or-later. The bundled Blender runtime inside the
release tarball is Blender's own GPL software and is **not** copied
into this repo (no `ba` binaries, no Blender runtime, no tarballs).

## Porting decisions

- `SKILL.md` is a faithful host-neutral port of the upstream
  `baku` skill. Bulk text (loop, sessions, scripts, renders,
  multi-agent productions, camera, traps, look-up) is copied from the
  fetched raw with only these changes:
  - Frontmatter `description` rewritten to state when to use the
    skill and when not to use it (no standalone-Python/bpy work, no
    Blender installation, stop honestly when `ba` is unavailable).
  - Added Prerequisites and Install sections (manual GitHub release
    tarball + sha256 verification; bundled Blender 5.3 prerequisite;
    Psychoscript-not-Python rule; Linux x86_64 verified, macOS arm64
    asset unverified). The official README install channel is a
    pipe-to-shell install script; it was **not** used for the smoke or
    this port and the skill never instructs it. The verified channel
    is the release tarball route documented in SKILL.md.
  - Pooled-MCP guidance is conditioned on the host providing the
    `baku` MCP server; the plain-shell CLI heredoc is presented as
    the canonical round, with code-execution wrappers as an optional
    host-specific alternative.
  - Added a pointer to `references/style-pack.md` in the reference
    list, and to the three upstream reference files, which are
    included verbatim under `references/`.
- **Style-pack: included.** The upstream `baku` SKILL.md does not
  reference `style-pack` (checked by grep: it references only
  `references/js.md`, `references/animation.md` and
  `references/scene.md`). It is included anyway as
  `references/style-pack.md` because the batch-1 smoke explicitly
  recommended porting it as a second skill, and it is the upstream
  sibling skill for making films in a consistent look with Baku.
  Its frontmatter was replaced with a port note. Its own upstream
  `references/` files (anatomy, scope-and-blocks, controls,
  costs-and-tests, agent-workflow, pitfalls, lessons) are **not**
  included - they were not in the fetched raws for this job - so
  links to them inside the file do not resolve in this port. That
  exclusion is stated in the file's header note rather than hidden.
- **Not copied:** `ba` / `ba-daemon` binaries, `libbaku.so`, the
  bundled Blender 5.3 runtime, release tarballs and the release
  `install.sh`. Only Markdown skill text was ported.
- Paths in the port are relative to `SKILL.md` or user-relative
  (`~`); no absolute home-directory paths from any machine were
  carried over. Upstream `/abs/...` examples remain placeholders.

## Verification (2026-12-13, scratch only)

Verification used the already-unpacked scratch release at
`/tmp/opencode/baku-scratch/baku-0.5.1-linux-x64/` (sha256 of the
tarball matches the release `SHA256SUMS` linux line, above). `ba`
was **not** installed to a persistent location and is not on `PATH`
from this port; every run used the scratch binary path or a
user-local unpack as documented in SKILL.md.

- `<scratch>/bin/ba --version` -> `ba 0.5.1 (897b091 2026-12-12)`, exit 0.
- `BAKU_RUNTIME_DIR=<scratch-runtime> <scratch>/bin/ba --session jb1 session.ping`
  (fresh session name) -> exit 0, `pong: true`, `blender_version: 5.3.0`,
  `protocol: 4`, `session_id: jb1`.
- `BAKU_RUNTIME_DIR=<scratch-runtime> <scratch>/bin/ba --session jb1 session.shutdown`
  -> exit 0, `bye: true`, `exited: true`; a follow-up
  `ba daemon list` returned `{"count":0,"sessions":[]}`, exit 0
  (no leftover session). A process scan matched only the invoking
  shell's own command line, not a running daemon.
- Licence checked via `gh api repos/anomalyco/baku/contents/LICENSE`
  (raw) and the tarball-root copy; release assets listed via
  `gh release view v0.5.1`.
- NOT verified in this port job: running a scene script round,
  renders, the MCP server, multi-agent tasks, and the macOS arm64
  asset. The batch-1 smoke likewise verified only version,
  ping and shutdown. Do not claim more than ping/shutdown passed.

## Wave-2 preference pass (2026-12-13) - ba restored

- Start-of-pass check on this host: `command -v ba` exit 1 and
  `ba --version` exit 127 (`ba` ABSENT, not on `PATH`); a separate
  `blender --version | head -2` reported Blender 5.3.1, exit 0.
  This supersedes the scratch-only state recorded above for the
  present host, without rewriting that earlier verification.
- Reinstall attempted only by the documented route in SKILL.md
  Install (user-space, no sudo, no pipe-to-shell):
  `gh release download v0.5.1 --repo anomalyco/baku` of
  `baku-0.5.1-linux-x64.tar.zst` plus `SHA256SUMS` into
  `~/.local/share/baku` (gh exit 0), filtered sha256
  `d562c4a528cefd33eb1f56c62f3581f168c1e1d008812ebcebd342edfb06f6ca`
  verified OK (exit 0), then `tar --zstd -xf` exit 0 (1.3G unpacked).
- Light smoke after reinstall, full path only:
  `~/.local/share/baku/baku-0.5.1-linux-x64/bin/ba --version` ->
  `ba 0.5.1 (897b091 2026-12-12)`, exit 0; `ba --help` -> exit 0.
  `command -v ba` still exits 1 afterwards (`bin` not added to
  `PATH`); use the full path.
- Preference added to SKILL.md, conditional on installation:
  prefer `ba` over inline Python/bpy scaffolding for agent Blender
  work when `ba` is installed (check `command -v ba` or the
  documented full path); exceptions are one-off bpy snippets
  already in the project, GUI-authored scenes, and `ba` unavailable.
- Licence unchanged: the unpacked tarball `LICENSE` (920 bytes) was
  read in this pass and states GPL-3.0-or-later verbatim, matching
  the exact finding above. GitHub's `NOASSERTION`/`Other` label was
  not used to change the licence claim.
- Not rerun in this pass: `session.ping`/`shutdown` on the restored
  install, scene script rounds, renders, or the MCP server. This
  pass claims only reinstall plus `--version`/`--help` exit 0.

## Local porting decision - baku as default Blender route (2026-12-13)

- User decision 2026-12-13: baku is the default route for generic
  Blender work on this machine. This is a local routing override on
  top of the faithful port above; it does not change any upstream
  mechanics, and the upstream licence text quoted earlier in this
  file is preserved verbatim and unchanged (GPL-3.0-or-later; this
  port is not relicensed).
- SKILL.md frontmatter `description` now leads with generic Blender
  triggers (creating/editing .blend scenes, modelling, rendering
  stills/animation, Blender assets; Blender/render/model wording even
  when Baku is not named) instead of Baku-named phrasing. The
  exceptions are stated in the description itself: explicit request
  for traditional standalone Python/bpy or a manual GUI workflow;
  installing Blender itself; `ba` unavailable and not installable
  (say so and stop, never fake a render); and operations the Baku
  Psychoscript API cannot express (say so, do not silently fall
  back). A Default route section near the top of SKILL.md states the
  locate -> version/ping gate -> named-session loop -> leave-only-on-
  exception order; traditional bpy/Python is an exception path, not
  a co-equal suggestion.
- Live gate re-run for this decision (2026-12-13, bounded, headless,
  no GUI launch, no reinstall needed): `command -v ba` exit 1;
  documented full path
  `~/.local/share/baku/baku-0.5.1-linux-x64/bin/ba` present and
  executable; `~/.local/bin/ba` and `~/.baku` absent; bounded
  `/tmp/opencode/baku*` scratch search found no scratch `ba`.
  Full-path `--version` exit 0 (`ba 0.5.1 (897b091 2026-12-12)`).
  With `BAKU_RUNTIME_DIR=/tmp/opencode/baku-rt`, fresh session
  `defsmoke1`: `session.ping` exit 0 (`pong: true`, Blender 5.3.0),
  `session.shutdown` exit 0, `daemon list` `count: 0`. Tiny scene
  smoke, fresh session `cubesmoke1`: one Psychoscript round
  (`session.reset`, cube + camera + point light, save to
  `/tmp/opencode/baku-cube/cube.blend`, `render.frame` to
  `/tmp/opencode/baku-cube/cube.png`) exit 0; PNG 160x120 and
  Blender 5.3 `.blend` confirmed by `file`; shutdown/list clean.
  The smoke render was near-black (`mean_luma` 0.0024), so it proves
  the script/save/render path runs, not visual quality.
- Still unverified: the `ba mcp` server, animation ranges/MP4, GPU
  renders, multi-agent tasks, and the macOS arm64 asset. Bare `ba`
  remains off `PATH` on this host; use the full path unless `bin`
  is added to `PATH` and `command -v ba` then succeeds.
