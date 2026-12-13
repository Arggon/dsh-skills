---
name: rune-ui
description: "Use when building or polishing Rune GUIs (Rust native UI with anomaly-rune-ui components or the Anomaly Studio showcase), when you need the headless render-iterate workflow (build, snap a PNG, read the layout/accessibility tree, script taps, iterate), or when you need Rune component or design-token lookup. Not for terminal/TUI work or plain HTML/browser pages, and not for launching a windowed app on the real desktop session. Verified headless-only on 2026-12-13: dev-profile builds and snaps measured with exits recorded in NOTICE.md; windowed, release, macOS, and Windows behaviour unverified, cargo test incomplete, and anomaly-rune-ui has no LICENSE file (verify before reuse/redistribution of its code)."
---

# rune-ui

Build and polish native GUIs with Rune (Rust) and the shared Anomaly component library, using a headless render-iterate loop: build, snap a PNG, read the layout/accessibility tree, script input, and repeat — no window needed to verify most changes.

Paths are relative to this skill's directory for paths under this directory. Paths to the user's project, its checkout, and its build artifacts resolve relative to that project (the working directory), not to this skill. Component, token, and polish detail lives in the reference files linked below; provenance, licences, measured evidence, and unverified items live in `NOTICE.md` in this directory.

## When to use this skill

- Use when building or polishing a Rune GUI, adding or restyling a settings-like window, modal, palette, menu, picker, toast, or surface in Rune, or checking an existing Rune screen against the Anomaly design system.
- Use when the task needs the headless workflow: enumerate scenes, render a PNG plus layout/accessibility tree, view the PNG, replay scripted taps or keys, and assert roles, names, states, and bounds in the tree.
- Use when the task needs component or token lookup: which public module owns a widget, which density profile fits, which status/accent value, radius, surface level, type role, or spring to use.

Not for:

- Terminal or TUI work. A terminal app needs a PTY surface, not a GPU quad renderer; use the terminal-control skill for that, and textjs/opentui only as design references.
- Plain HTML or browser pages. Rune components are Rust views over a native renderer; a web page should be built and verified in a browser, not snapped through Rune scenes.
- Launching a windowed Rune app on the real desktop session to check a change. The verified path is headless snap plus tree (see Verified scope); a windowed run is a separate, unverified step that needs an explicit go-ahead.

## Verified scope and limits (read first)

Verified headless on 2026-12-13 (Wave 1 measured builds, limits in `NOTICE.md`):

- Smallest example and the Anomaly showcase build and snap headlessly with exit 0; scripted taps flip state and are visible in the tree. Exact commands, exits, times, and artifacts are in Build and snap commands below.
- Only dev-profile (debug) builds were measured. Binaries are large: 332 MB for the smallest example, 225 MB for the showcase.
- Windowed behaviour, real GPU presentation timing, release builds, and macOS/Windows behaviour are unverified. A windowed flag probe in a no-DISPLAY environment exited 1, which is why the headless `--snap` path is the verified route.
- `cargo test` did not complete in Wave 1 (cancelled during the test-profile compile inside a 240 s timeout; no test ran, so no pass is claimed). The anomaly-rune-ui contrast and profile tests were source-read only.
- Neighbouring apps graft and hokum were source-read, not built. textjs, knobs, and opentui were README-level skims only. OpenTUI development needs Zig 0.17.1 per its README, against a host pin of 0.15.2 measured in Wave 1 — flag that mismatch before any native OpenTUI build.
- Licence flag: rune is MIT. anomaly-rune-ui has no LICENSE file (its Cargo metadata says MIT with publish disabled), so verify before reusing or redistributing its code. This skill is distilled catalogue facts — names, paths, and values in original wording — not copied upstream code.

## Workflow: headless render-iterate

1. **Pin a revision, never a branch.** Rune HEAD moved mid-wave (two different revs within one session, recorded in `NOTICE.md`; both upstream READMEs say to pin). Record the exact rune rev in the app's dependencies and check it out explicitly; a shallow clone may need that rev fetched before checkout.
2. **Carry the patch block.** An app depending on Rune must copy the whole `[patch.crates-io]` block (vendored wgpu-hal, naga, winit, sctk-adwaita, parley_engine) into its own workspace root. Cargo does not inherit patches from dependencies, and the showcase build measured in Wave 1 used its pinned rev `fc59d05def3b911b387951afd12027bc87b32d79`, not rune HEAD.
3. **Build the smallest example first.** `cargo build -p hello` in the rune checkout proves the toolchain, the pinned rev, and the headless CLI before any app code is touched.
4. **Enumerate scenes.** Run the binary with `--list-scenes` (add `--json` for machine form). Design the scene list first — a named scene per state worth checking — then screenshot second.
5. **Snap plus tree in one shot.** Render with `--snap`, `--scene`, `--settle`, `--scale 2`, and `--tree`. No display is needed; without a Vulkan driver the capture falls back to a CPU painter.
6. **View the PNG, then read the tree.** A file existing is not verification: read the PNG back as an image, and assert role, name, states (for example `checked` on a switch), and bounds in the tree JSON.
7. **Script the interaction.** Write a JSON event file and replay it with `--script` together with snap and tree. Tap steps address elements by key; `type` steps need prior focus. Focus and hover can also be baked into a scene instead of a script.
8. **Iterate on the smallest scene.** Change one visual variable (profile, appearance, shell style, spring), re-snap the same scene, and compare. The showcase carries dark/light and profile variants of the same pane as separate scenes, which is the pattern to copy.

Optional loop and audit tools: `--snap-on-patch` with `--hot-control` re-renders PNG plus tree on patch or on JSON control commands (tap, scroll, pause, step); `--trace` writes per-frame rects and opacity for motion audits; `--at`, `--frames`, `--every`, `--strip`, and `--video` capture motion over time. Debug builds always carry the headless CLI; release builds need the tooling feature.

## Build and snap commands (measured)

Run inside the respective checkout. Measured 2026-12-13, headless environment, no display.

| Step | Command shape | Result |
|---|---|---|
| Build smallest example | `timeout 540 cargo build -p hello` | exit 0 in 1m 52s; `target/debug/hello`, 332 MB |
| List scenes | `./target/debug/hello --list-scenes` | exit 0; prints exactly `on` |
| Snap plus tree | `./target/debug/hello --snap out/hello-on.png --scene on --settle --scale 2 --tree out/hello-on.json` | exit 0; PNG 640x400, tree valid JSON; PNG read back shows the on state |
| Scripted tap | `./target/debug/hello --script out/tap-switch.json --snap out/hello-scripted-on.png --settle --scale 2 --tree out/hello-scripted-on.json` | exit 0; tree shows the switch in `checked` state |
| Build showcase | `timeout 420 cargo build -p anomaly-showcase` | exit 0 in 1m 55s against the pinned rune rev above; binary 225 MB |
| List showcase scenes | `./target/debug/anomaly-showcase --list-scenes` | exit 0; 46 scenes (see [components](references/COMPONENTS.md)) |
| Snap showcase panes | `--snap` with `--scene palette`, `appearance`, or `general`, plus `--settle --scale 2 --tree` | exit 0 each; PNGs 1960x1360, trees valid JSON; palette and appearance PNGs eyeballed in Wave 1 |

All runs above used an environment with the display variables unset. The scripted-tap file that flipped the switch had this shape (event timestamps in seconds, tap addressed by element key):

```json
{"events":[{"t":0.1,"type":"tap","key":"switch","hold":0.03}]}
```

Useful headless flags beyond the ones above: `--size WxH` (window size in pt), `--theme dark|light|system`, `--prefer reduce-motion`, `--text-scale`, `--tree-at`, `--html`, `--crop` and `--cols` for contact sheets, `--until-idle` and `--max-duration` to bound captures, `--playground` with `--list-stories` for the story browser, and `--keys` / `--pointer` to draw scripted input into the capture. The flag registry in the rune checkout (`crates/rune/src/tooling/flags.rs`) is the authority.

## Lookup pointers

- [Component catalogue](references/COMPONENTS.md) — the 26 public anomaly-rune-ui modules (purpose, source path, key items), the 46 showcase scenes, and one-line roles for graft, hokum, textjs, knobs, and opentui.
- [Design tokens](references/TOKENS.md) — density profiles, radii, status and accent colours (dark and light), surfaces and elevation, the type ramp, and the spring tables, each with its source file.
- [Polish checklist](references/POLISH-CHECKLIST.md) — spacing rhythm, hairlines, elevation and glass, motion, empty states, focus and keyboard, and contrast gates, each tied to a source example or labelled inferred.
- `NOTICE.md` — upstream sources and revisions, licence flags, measured build and snap evidence with exits, and the unverified list.

## Design defaults at a glance

The Anomaly system is one overhead light for every raised surface: a 0.5 pt top-lit rim, height-growing shadows, and frosted glass only at the floating and overlay levels. Pages hang on one text rail per density profile; radii are concentric (nested corner equals outer radius minus inset); entrances are critically damped springs and exits run faster; status colour is split into ink for words, a faint wash and rim for surfaces, and high-chroma signal only for small dots. Pick a shipped density profile (Utility, Vault, Workspace) instead of inventing a fourth, and prove contrast with the source gates rather than by eye. Detail and values are in the linked references.

## Anti-patterns

- Depending on a branch or on rune HEAD. Pin the rev, copy the patch block, and record both.
- Claiming a visual fix from file existence or a green build alone. View the PNG and assert the tree.
- Eyeballing contrast or dark/light parity. Same geometry in both appearances; only materials change, and the contrast floors are tests (source-read, not re-run in Wave 1 or 2).
- Reusing anomaly-rune-ui code wholesale without resolving its licence flag (no LICENSE file; verify before reuse or redistribution).
- Treating neighbouring-repo claims as measured facts. Graft performance numbers, for example, are README claims; its source constants are catalogued, its binary was not built.
