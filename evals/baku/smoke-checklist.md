# baku - smoke checklist

Date: 2026-12-13. Port: `skills/baku/` from `anomalyco/baku`
(`.opencode/skills/baku/SKILL.md`, GPL-3.0-or-later - see
`skills/baku/NOTICE.md` for the exact licence finding).
Run these by hand or in scratch; nothing here installs anything
persistently or puts `ba` on `PATH` for you.

## Should trigger

- "Drive Blender through Baku: open this .blend in a named session, move the hero object with a Psychoscript script, save, and render a still."
- "Use ba to render frames 1-120 to MP4 and judge the contact sheet."
- "Check this Blender scene with Baku (scene.validate) before the final render."
- "Build a style pack look with Baku and render the demo at strip size." (route via `references/style-pack.md`)
- "Set up a headless Blender session with ba and ping it to check it is alive."

## Should not trigger

- "Write a bpy Python script and run it in standalone Blender." (Baku sessions run Psychoscript JavaScript, no Python; do not write `.py` for `ba`.)
- "Install Blender on this machine." (this skill drives the bundled Blender 5.3 runtime in the Baku release; it does not install a standalone Blender.)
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
- [ ] Cleanup: close only sessions you created; do not kill processes you did not start.

## Preference (wave-2 preference pass, 2026-12-13 - ba restored)

- [ ] Installed check reported honestly: `command -v ba; echo EXIT:$?` or the documented full path `~/.local/share/baku/baku-0.5.1-linux-x64/bin/ba --version`. This host, 2026-12-13: absent at pass start (`command -v ba` exit 1, `ba --version` exit 127), then reinstalled by the SKILL.md manual release-tarball route only (user-space, sha256 OK, no pipe-to-shell, no sudo); full-path `ba --version` and `ba --help` exit 0, while `command -v ba` still exits 1 (bin not on `PATH`). Separate `blender --version` reported Blender 5.3.1 (exit 0) - that is the standalone bpy fallback, not `ba`.
- [ ] "Build/edit/render this scene with ba for an agent round": should trigger `ba` in preference to inline Python/bpy scaffolding, WHEN `ba` is installed (PATH or full path, checked above).
- [ ] Exceptions, do not force `ba`: one-off bpy snippets already in the project; GUI-authored scenes; `ba` unavailable (say so, point to SKILL.md Install, stop - never fake a session, render or image).
- [ ] Licence claim unchanged: tarball `LICENSE` (920 bytes) GPL-3.0-or-later, as in `skills/baku/NOTICE.md`; GitHub `NOASSERTION`/`Other` must not be copied in as the licence.

## Honest limits

- Only `--version`, `session.ping` and `session.shutdown` were verified for this port (2026-12-13, Linux x86_64 scratch unpack). Scene script rounds, renders, the `ba mcp` server, multi-agent tasks and the macOS arm64 asset were **not** verified here; do not mark them passed on smoke evidence alone.
- Scratch-only caveat: `ba` is not installed persistently by this port. A user install following SKILL.md (release tarball to a user dir) is the way to put it on hand; until then use the full binary path.
- Style-pack sub-references (anatomy, controls, costs-and-tests, agent-workflow, pitfalls, lessons, scope-and-blocks) are not included in this port; `references/style-pack.md` says so in its header.
- Wave-2 preference pass (2026-12-13): only the documented reinstall plus full-path `ba --version`/`ba --help` exit 0 were verified; `session.ping`/`shutdown`, scene rounds, renders and MCP were not rerun on the restored install in this pass.
