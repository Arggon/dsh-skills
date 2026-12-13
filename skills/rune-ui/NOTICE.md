# NOTICE — rune-ui (distilled skill)

| Item | Value |
|---|---|
| This skill | `skills/rune-ui/SKILL.md` (this directory), with `references/` detail files |
| Purpose | Build and polish Rune GUIs; headless render-iterate workflow; component and token lookup. Distilled from upstream sources, not a copy of any upstream skill |
| Date | 2026-12-13 (Wave 1 measurement session, Wave 2 ship) |

## Sources and revisions

| Source repo | Revision measured | Role in this skill |
|---|---|---|
| `anomalyco/rune` | `9df3a862e74dde8a28dbb5eb638a07664e41a6db` | Renderer, headless tooling flags, rune-motion springs and tokens, rune-theme-opencode base palette, `hello` example |
| `anomalyco/anomaly-rune-ui` | `649dc92519d7c48f2f3cc7357579c61243e1ec8b` | The 26 public component modules, design tokens, and the Anomaly Studio showcase (46 scenes) |
| `anomalyco/graft` | `b4514343d61c1306d5278b4e62f929b6dcb92668` | Neighbour app source-read for dense desktop metrics (theme, toolbar, scenes) |
| `anomalyco/hokum` | `e2e31b146792da21b9c6c691703433a6d2d72bbe` | Neighbour app source-read for KDL theme tokens |
| `anomalyco/textjs` | `e021286a89383f81a5b9e4a5771c94901f6b3ce2` (remote HEAD) | README skim only: browser-console reactor framework |
| `anomalyco/knobs` | `594fb308d3ed0a8289f198f636cddebad7ad37f8` (remote HEAD) | README skim only: keyboard-first tuning panels |
| `anomalyco/opentui` | `5cbcc0598cc6159b6491369536ea52b202b0ffe1` (remote HEAD) | README skim only: TUI library counterpart |

Pinning facts that shape the workflow: rune HEAD moved during the Wave 1 session (a pre-restart clone sat at `413bddc4e26ff675b41af3f9c602f826976c23fa`), so pin a revision, never a branch. The showcase build compiled against the anomaly-rune-ui pinned rune revision `fc59d05def3b911b387951afd12027bc87b32d79`, not against rune HEAD. The upstream opencode-rune skill by the same name was deliberately not used as a source for this skill; everything here is distilled from the two renderer-side repositories above plus the labelled neighbour skims. Wave 2 spot-checked that the cited clone paths still exist and that the four cloned revisions above still match (existence checks only, no rebuilds).

## Licence flags

- `anomalyco/rune`: MIT. A `LICENSE` file is present in the checkout and the root Cargo metadata declares MIT.
- `anomalyco/anomaly-rune-ui`: **verify before reuse or redistribution of code.** The repository has no LICENSE file and its API licence reads as none, while its Cargo workspace metadata declares MIT with publishing disabled. Until upstream adds a licence file, treat its code as unlicensed for reuse purposes.
- `anomalyco/graft` and `anomalyco/hokum`: MIT (licence file present, Cargo metadata MIT), per Wave 1 source reads.
- `anomalyco/textjs`, `anomalyco/knobs`, `anomalyco/opentui`: MIT per remote licence metadata measured in Wave 1; README skim only.

Because of the anomaly-rune-ui flag, this skill and its references contain only distilled catalogue facts — module names, purposes in original wording, source paths, and token values — with no large verbatim upstream code dumps. Neighbour-repo performance figures (for example graft binary-size and frame-time claims) are labelled as claims wherever mentioned, never as measured results.

## Measured evidence (Wave 1, rechecked by existence in Wave 2)

All Wave 1 runs were headless (display variables unset), in scratch clones, dev profile.

| Command | Exit | Evidence |
|---|---|---|
| `timeout 540 cargo build -p hello` | 0 | finished in 1m 52s; binary 332 MB |
| `hello --list-scenes` | 0 | printed exactly one scene, `on` |
| `hello --snap out/hello-on.png --scene on --settle --scale 2 --tree out/hello-on.json` | 0 | PNG 640x400; tree valid JSON; PNG read back showed the on state (centred label, switch on) |
| scripted tap via `--script` plus snap and tree | 0 | tree showed the switch in the checked state; the scripted interaction flipped state as documented |
| `timeout 420 cargo build -p anomaly-showcase` | 0 | finished in 1m 55s against the pinned rune revision above; binary 225 MB |
| `anomaly-showcase --list-scenes` | 0 | 46 scenes listed |
| showcase snaps for `palette`, `appearance`, `general` (snap plus settle, scale 2, tree) | 0 each | PNGs 1960x1360; trees valid JSON; palette and appearance PNGs eyeballed and matched their panes |
| windowed flag probe in a no-display environment | 1 | confirms the headless snap path is the verified route; no window was launched on the real session |
| `cargo test -p hello` (240 s timeout) | not completed | cancelled during the rune test-profile compile; no test executed, no pass claimed |

## Not verified

- `cargo test` on either main repository: did not complete for `hello`, not run for anomaly-rune-ui. Its contrast, perception, colour-vision, and profile-invariant tests are source-read claims in this skill, not run evidence.
- Graft and hokum builds and runs: not built in Wave 1 (hokum also needs PipeWire headers and a Wayland session for real use). Graft performance numbers remain README claims.
- textjs, knobs, and opentui: README-level skims only, never cloned or built here. OpenTUI development needs Zig 0.17.1 per its README, against a host pin of Zig 0.15.2 measured in Wave 1 — a version mismatch to resolve before any native build.
- Windowed interaction, real GPU presentation timing, release-profile builds (including the tooling-feature requirement for headless flags), and macOS/Windows behaviour: all unverified. Every measured run was a dev-profile headless capture.
- The general-pane showcase PNG was snapped with a valid tree but was not among the two PNGs eyeballed in Wave 1; palette and appearance were.
