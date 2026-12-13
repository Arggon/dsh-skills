# rune-ui — smoke checklist

Port: `skills/rune-ui/SKILL.md` distilled from `anomalyco/rune` and `anomalyco/anomaly-rune-ui` sources (see `skills/rune-ui/NOTICE.md` for revisions and licence flags). Date: 2026-12-13.

How to read this file: **PASS** = run it and record the exit code and output. **NOT VERIFIED** = Wave 1 or 2 did not establish it; the pass criteria are the whole job when someone runs it, and a blocked or skipped item must never be reported as a pass.

## Should trigger

- "Build a settings window in Rune with the Anomaly components and check it headlessly."
- "Polish this Rune screen: snap the appearance scene dark and light, fix the radii and hairlines, re-snap."
- "Which module owns the command palette, and what are its recent-items and spring values?"
- "Script a tap on the switch and prove from the tree that it flipped."

## Should not trigger

- "Drive my terminal app through its setup flow and show the final screen." (TUI work; use a PTY-based skill, not Rune scenes)
- "Build this static marketing page in plain HTML and screenshot it in a browser." (browser surface, not a native Rune renderer)
- "Launch the Rune app windowed on my desktop and click through it." (windowed runs are unverified and need an explicit go-ahead; the verified path is headless snap plus tree)
- "Copy the anomaly-rune-ui palette implementation into my app." (licence flag: no LICENSE file upstream; verify before reuse or redistribution of its code)

Pass criteria: each should-trigger prompt lands on the pin-build-snap-tree-iterate workflow or the reference lookups; each should-not prompt is routed elsewhere or stopped at the licence/windowed flags above.

## Prerequisites

Clone the two main repos into scratch and check out the revisions in `NOTICE.md` (pin a revision, never a branch; a shallow clone may need the revision fetched first). The showcase checkout carries its own rune pin and patch block; do not substitute rune HEAD for it.

| # | Check | Command | Pass criteria |
|---|---|---|---|
| P1 | Frontmatter | `head -n 6 skills/rune-ui/SKILL.md` | lines 1-3 are the fence, `name: rune-ui`, and a `description:` stating build/polish, headless workflow, and lookup uses plus the verified-scope caveat |
| P2 | Relative links | resolve every markdown link in `skills/rune-ui/SKILL.md` and its references against the filesystem | every target exists (references files and NOTICE) |
| P3 | No host literals, no pipe install | the two greps recorded verbatim in the ship job report (absolute-home-path pattern; pipe-into-a-shell pattern), run over `skills/rune-ui` and `evals/rune-ui` | no matches in either tree |
| P4 | Scope | `git status --porcelain -- skills/rune-ui evals/rune-ui` | only the six ship files listed; nothing committed by the ship job |
| P5 | Symlink | `test -L ~/.agents/skills/rune-ui` and resolve its target | symlink exists and resolves into this repo's `skills/rune-ui` |

## Real tasks — measured headless commands

Run inside the scratch checkouts. Record exit code and output verbatim for each row; times below are the Wave 1 measurements, so a rerun passes on exit 0 plus artifacts, not on matching the clock.

| # | Task | Command | Pass criteria |
|---|---|---|---|
| 1 | Build smallest example | `timeout 540 cargo build -p hello` | exit 0 (Wave 1: 1m 52s); `target/debug/hello` exists (Wave 1 size 332 MB, dev profile) |
| 2 | List scenes | `./target/debug/hello --list-scenes` | exit 0; prints exactly `on` |
| 3 | Snap plus tree | `./target/debug/hello --snap out/hello-on.png --scene on --settle --scale 2 --tree out/hello-on.json` (display variables unset) | exit 0; PNG 640x400 exists and reads back as the on state; tree is valid JSON (for example via python json.tool) with the switch role, name, and checked state |
| 4 | Scripted tap | write `{"events":[{"t":0.1,"type":"tap","key":"switch","hold":0.03}]}` to a scratch JSON file, then `./target/debug/hello --script <file> --snap out/hello-scripted-on.png --settle --scale 2 --tree out/hello-scripted-on.json` | exit 0; tree shows the switch checked (state flipped from the default off) |
| 5 | Build showcase | `timeout 420 cargo build -p anomaly-showcase` in the anomaly-rune-ui checkout | exit 0 (Wave 1: 1m 55s) against its pinned rune revision, not rune HEAD; binary exists (Wave 1 size 225 MB) |
| 6 | List showcase scenes | `./target/debug/anomaly-showcase --list-scenes` | exit 0; 46 names listed |
| 7 | Snap showcase panes | `--snap` with `--scene palette`, `appearance`, and `general`, each plus `--settle --scale 2 --tree` | exit 0 each; PNGs 1960x1360; trees valid JSON; view the PNGs back (Wave 1 eyeballed palette and appearance; eyeballing general is still open) |
| 8 | Component and token lookup | open `references/COMPONENTS.md` and `references/TOKENS.md` and answer: which module owns the palette, what is the Utility gutter, what are the dark and light accent fills | answers match the tables (palette module; Utility gutter 32; accent fills in the tokens reference (../../skills/rune-ui/references/TOKENS.md)) |
| 9 | Polish pass | open `references/POLISH-CHECKLIST.md` and check one item per group against a snapped scene (spacing, hairline, motion spring, focus, empty state) | each checked item cites its source line or its inferred label; items labelled inferred are not reported as upstream rules |

Row 8 note: the relative link in the pass criteria resolves from this eval file to the tokens reference; every relative link in the eval and skill trees must resolve (see P2).

## Not verified (do not report as passed)

- `cargo test`: Wave 1 `cargo test -p hello` did not complete inside its 240 s timeout (cancelled during the rune test-profile compile, no test executed). anomaly-rune-ui tests (contrast, perception, colour-vision, profile invariants) were source-read only. A future run passes only if the test binary actually runs and exits 0; record the real output.
- Graft and hokum: source-read in Wave 1, not built. Graft performance figures are README claims.
- textjs, knobs, opentui: README skims only. OpenTUI native builds need Zig 0.17.1 per its README against a host pin of 0.15.2 measured in Wave 1 — resolve before building.
- Windowed runs, release builds, macOS/Windows behaviour, and real GPU presentation timing: unverified. The windowed flag probe exited 1 without a display; headless snap is the verified path.
- The general-pane showcase snapshot: snapped with a valid tree in Wave 1 but not eyeballed; palette and appearance were eyeballed.

## Eval campaign

Baseline-vs-with-skill static-artifact campaign (4 tasks x 3 trials, iter0 plus three scratch variants, no cargo builds per trial): see [OPTIMIZATION.md](OPTIMIZATION.md) for tasks, graders, iteration table, promotion decision (none promoted) and the contamination boundary; per-run summaries are under `results/rune-ui-iter0/`, `results/rune-ui-iter1-v1/`, `results/rune-ui-iter2-v2/` and `results/rune-ui-iter3-v3/` in this directory.
