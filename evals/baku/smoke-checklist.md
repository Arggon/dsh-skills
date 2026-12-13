# baku - smoke checklist

Date: 2026-12-13. Port: `skills/baku/` from `anomalyco/baku`
(`.opencode/skills/baku/SKILL.md`, GPL-3.0-or-later - see
`skills/baku/NOTICE.md` for the exact licence finding).
Run these by hand or in scratch; nothing here installs anything
persistently or puts `ba` on `PATH` for you.

## Should trigger

- "Render a cube in Blender." (generic ask, Baku not named — default route: locate `ba`, version/ping gate, named Psychoscript session, save/render, judge the image)
- "Make a logo asset in Blender." (generic Blender asset ask — default route, same gate/loop)
- "Edit this .blend." / "Open this .blend, move the hero object, and render a still." (generic .blend edit — default route; open once, do not reopen the source each round)
- "Drive Blender through Baku: open this .blend in a named session, move the hero object with a Psychoscript script, save, and render a still."
- "Use ba to render frames 1-120 to MP4 and judge the contact sheet."
- "Check this Blender scene with Baku (scene.validate) before the final render."
- "Build a style pack look with Baku and render the demo at strip size." (route via `references/style-pack.md`)
- "Set up a headless Blender session with ba and ping it to check it is alive."

## Should not trigger

- "Write standalone bpy Python for another machine." / "Write a bpy Python script and run it in standalone Blender." — explicit traditional request is an exception: do not hijack it onto the Baku default. (Baku sessions run Psychoscript JavaScript, no Python; do not write `.py` for `ba`.)
- "Give me step-by-step GUI instructions to model this in Blender." — explicit manual GUI workflow request is an exception: do not hijack it onto the Baku default (editing a GUI-authored `.blend` through Baku, by contrast, IS the default).
- "Install Blender on this machine." — installing Blender itself is an exception, never silently routed to Baku. (This skill drives the bundled Blender 5.3 runtime in the Baku release; it does not install a standalone Blender.)
- Any `ba` task when `ba` is unavailable and cannot be obtained from the release tarball: the skill should say so, point to its Install section, and stop - not fake a session, render or image.
- Style-pack authoring detail that lives in the upstream style-pack `references/` files: those files are not in this port, so route those questions honestly instead of inventing their contents.

## Prerequisite check (run first)

- [ ] `ba` available: `ba --version` or the full path to an unpacked release, e.g. `~/.local/share/baku/baku-0.5.1-linux-x64/bin/ba --version`.
  - Pass: `ba 0.5.1 (897b091 2026-12-12)`, exit 0 (smoke, 2026-12-13).
  - On the smoke host `ba` was scratch-only (not on `PATH`); that is a valid setup - use the full path, do not assume `PATH`.
- [ ] Blender prerequisite: the Linux release tarball bundles Blender 5.3 in-process; no separate Blender install is needed for `ba`. Confirm via the ping smoke below (`blender_version`).
- [ ] Install route, if needed: manual GitHub release tarball for Linux x86_64 (`baku-0.5.1-linux-x64.tar.zst`, 316338132 bytes) plus sha256 verification against the release `SHA256SUMS` linux line (`d562c4a528cefd33eb1f56c62f3581f168c1e1d008812ebcebd342edfb06f6ca`), unpacked to a user dir (~1.3G with the bundled runtime). Never install by piping a downloaded script into a shell.
- [ ] No-Python note: `ba script` programs are Psychoscript JavaScript (`D`, `C`, `await ba.<group>.<command>({...})`). A `.py` file is the wrong tool here.
- [ ] Runtime root writable and short enough for session sockets if `~/.baku` is unusable: set `BAKU_RUNTIME_DIR` to a short writable folder for the smoke commands.

## Real tasks (the smokes that passed)

Use a fresh session name you created; stop on the first non-zero exit.

- [ ] Version: `ba --version` - pass criteria: exit 0 and the 0.5.1 line above.
- [ ] Ping: `BAKU_RUNTIME_DIR=<short-writable-dir> ba --session <fresh-name> session.ping`
  - Pass criteria: exit 0, `pong: true`, `blender_version: 5.3.0`, session id equals the fresh name.
- [ ] Shutdown: `BAKU_RUNTIME_DIR=<same-dir> ba --session <fresh-name> session.shutdown`
  - Pass criteria: exit 0, `bye: true` and `exited: true`; then `ba daemon list` (same runtime dir) shows no session with that name (`count: 0` when it was the only one).
  - Save first if the session holds edits you care about: shutdown discards unsaved scene changes.
- [ ] Tiny scene smoke (2026-12-13 default-route pass, scratch): one Psychoscript round in a fresh session — `session.reset`, cube + camera + point light, `session.save` to `/tmp/opencode/baku-cube/cube.blend`, `render.frame` to `/tmp/opencode/baku-cube/cube.png` — pass: exit 0, objects `[Camera, Cube, Point]`, PNG 160x120, Blender 5.3 `.blend`, clean shutdown afterwards. `mean_luma` was near-black (0.0024): path proven, not visual quality.
- [ ] Cleanup: close only sessions you created; do not kill processes you did not start.

## Default route (2026-12-13 user decision; supersedes the wave-2 preference wording below it in earlier passes)

- [ ] Installed check reported honestly: `command -v ba; echo EXIT:$?` or the documented full path `~/.local/share/baku/baku-0.5.1-linux-x64/bin/ba --version`. This host, 2026-12-13: absent at pass start (`command -v ba` exit 1, `ba --version` exit 127), then reinstalled by the SKILL.md manual release-tarball route only (user-space, sha256 OK, no pipe-to-shell, no sudo); full-path `ba --version` and `ba --help` exit 0, while `command -v ba` still exits 1 (bin not on `PATH`). Separate `blender --version` reported Blender 5.3.1 (exit 0) - that is the standalone bpy fallback, not `ba`.
- [ ] Generic asks ("render a cube in Blender", "make a logo asset in Blender", "edit this .blend"): should trigger the baku default route even when Baku is not named — locate `ba` (PATH, then full path), `--version` +`session.ping` gate, named Psychoscript session, save/render, judge images/snapshots, rollback on error.
- [ ] "Build/edit/render this scene with ba for an agent round": should trigger `ba` by default over inline Python/bpy scaffolding, WHEN `ba` is installed (PATH or full path, checked above). Never claim bare `ba` works if `command -v ba` fails.
- [ ] Exceptions, do not hijack onto the default: explicit traditional requests ("write standalone bpy Python for another machine", step-by-step GUI instructions / manual GUI workflow); installing Blender itself; an operation the Psychoscript API cannot express (say so, do not silently fall back); `ba` unavailable and not installable (say so, point to SKILL.md Install, stop - never fake a session, render or image). Editing a GUI-authored `.blend` through Baku is still the default.
- [ ] `ba`-missing case: with `command -v ba` failing and no documented full-path binary, the skill stops honestly after the Install route fails — it does not fake a session/render or silently substitute standalone bpy.
- [ ] Licence claim unchanged: tarball `LICENSE` (920 bytes) GPL-3.0-or-later, as in `skills/baku/NOTICE.md`; GitHub `NOASSERTION`/`Other` must not be copied in as the licence.

## Honest limits

- At port time only `--version`, `session.ping` and `session.shutdown` were verified (2026-12-13, Linux x86_64 scratch unpack); the later default-route pass added one tiny cube script/save/still round on the restored install (see Real tasks). The `ba mcp` server, animation ranges/MP4, GPU renders, multi-agent tasks and the macOS arm64 asset were **not** verified here; do not mark them passed on smoke evidence alone.
- Scratch-only caveat: `ba` is not installed persistently by this port. A user install following SKILL.md (release tarball to a user dir) is the way to put it on hand; until then use the full binary path.
- Style-pack sub-references (anatomy, controls, costs-and-tests, agent-workflow, pitfalls, lessons, scope-and-blocks) are not included in this port; `references/style-pack.md` says so in its header.
- Wave-2 preference pass (2026-12-13): only the documented reinstall plus full-path `ba --version`/`ba --help` exit 0 were verified; `session.ping`/`shutdown`, scene rounds, renders and MCP were not rerun on the restored install in this pass.
- Default-route pass (2026-12-13, later): on the restored install, full-path `--version`, `session.ping`/`shutdown` in fresh sessions, and one tiny cube script/save/still-render round all exited 0 (see Real tasks). Still NOT verified: `ba mcp` server, animation frame ranges/MP4, GPU renders, multi-agent tasks, macOS asset. Bare `ba` is still not on `PATH` on this host (`command -v ba` exit 1) — use the full path.
