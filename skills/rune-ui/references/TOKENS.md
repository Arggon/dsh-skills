# rune-ui tokens

Distilled design-token values for Rune plus anomaly-rune-ui, with the source file each value was read from. There are no token files or exporters upstream: tokens are Rust constants, and the base palette is the rune-theme-opencode kit. Values are in points (pt) unless stated. Back to [skill](../SKILL.md) and [components](COMPONENTS.md).

## Density profiles

Source: `crates/anomaly-rune-ui/src/theme/profiles.rs` (profile table) and `crates/anomaly-rune-ui/src/theme.rs` (shared chrome and invariants). Each profile was proven by a shipping app: Utility by Hex/Spaceman, Vault by Deadbolt, Workspace by the OpenCode desktop.

| Field | Utility | Vault | Workspace |
|---|---|---|---|
| gutter (text rail) | 32 | 28 | 40 |
| section gap / label gap | 24 / 8 | 20 / 6 | 32 / 10 |
| row padding x / y / row gap | 16 / 8 / 24 | 14 / 6 / 20 | 20 / 10 / 28 |
| row height / described / compact | 48 / 60 / 28 | 40 / 52 / 26 | 52 / 66 / 30 |
| icon / icon lead / dot | 16 / 28 / 8 | 16 / 26 / 7 | 16 / 30 / 8 |
| sidebar width / sidebar padding x | 220 / 8 | 208 / 6 | 236 / 10 |
| segment padding x / nav gap | 8 / 4 | 8 / 2 | 12 / 4 |
| content max width | 720 | 640 | 780 |
| radii xs / sm / md / lg / xl | 2 / 4 / 6 / 8 / 10 | 2 / 5 / 7 / 10 / 14 | 2 / 5 / 7 / 10 / 12 |

Shared chrome (all profiles, `theme.rs`): header height 48 (on the traffic-lights centre line), panel inset 8, panel radius 10, window size 980x680, window minimum 520x480, modal rhythm top 20 / bottom 16 / gap 16 / margin 24, modal widths narrow 460 / medium 560 / wide 640, key geometry rim 0.5 / gap 3 / tray padding 3 / focus padding 2. Compile-time invariants asserted in `theme.rs`: positive card edge, ascending radii, described row taller than plain taller than compact, medium modal clears the sidebar at the 860 pt desktop reference, narrow modal fits the minimum window, compact cards at least 440 wide at minimum width, small key tray no taller than its row, cards capped at content max.

Sidebar and breakpoints: sidebar resize range 180 to 380, sidebar spring duration 0.30 bounce 0, traffic-lights end 85, sidebar fade floor 0.5, seam edge 2 (source `settings/sidebar.rs`); settings disclosure spring 0.26 bounce 0, feather 12 (source `settings/controls.rs`); compact navigation below 800 pt, stacked rows below 520 pt (source `layout.rs`).

## Colour: status and accent

Source: `crates/anomaly-rune-ui/src/color.rs` and `theme.rs` (build overrides). Neutrals come from the OpenCode base palette (`themes/opencode/src/lib.rs` in the rune checkout, resolved from its theme asset tokens); status roles and accent are Anomaly overrides. Each status role has an ink (for words and icons) and a signal (for 7 to 8 pt dots); surfaces use a wash at 8 percent of signal over the card with a rim at 20 percent.

| Role | Dark ink | Dark signal | Light ink | Light signal |
|---|---|---|---|---|
| success | `0x8de8b8` | `0x46c97f` | `0x1d6746` | `0x04a341` |
| warning | `0xfcbe54` | `0xf0b429` | `0x7c4b02` | `0xc27c08` |
| danger | `0xfc9382` | `0xeb5a46` | `0x7f1f29` | `0xd0121c` |
| info | `0x8cb8ff` | `0x5b8def` | `0x2558b8` | `0x086feb` |

Accent (steel blue, replacing the base indigo): dark fill `0x5181c7`, dark focus `0x8fb9f7`, light fill `0x366dbe`, light focus `0x3673cb`; accent ink is the info ink. Panel ring: dark white alpha 0x29 of 255, light black alpha 0x14 of 255. Panel shadow: black alpha 0x4d in dark, 0x14 in light. Kit overrides in `theme.rs` also set checkbox fill to the accent, large-button radius to the profile medium radius plus 12 pt side padding, segments-fit-labels on, popover escape on, and kit motion retuned to the anomaly springs below.

Contrast gates are tests in `color.rs` (source-read only, not run in Wave 1 or 2): every neutral and status pair held to WCAG 2.1 floors plus polarity-aware perception floors (absolute value at least 75 for body text, 55 for quiet text, 34 for faint text), and success/warning/danger held at least 0.045 colour difference apart under deuteranopia and protanopia simulation.

## Surfaces and elevation

Source: `crates/anomaly-rune-ui/src/surface.rs`. Levels rise Panel below Card below Floating below Overlay, all lit by one overhead light: rim width 0.5 pt as a top-lit gradient (alpha varies by level and appearance), shadows that grow with height, frosted glass at Floating and Overlay. Panel fill is the base background.

| Level | Fill (dark) | Fill (light) | Glass blur | Drop shadows (y, blur, alpha) |
|---|---|---|---|---|
| Panel | base background | base background | none | dark: (2,4,.30) (1,2,.30); light: (2,4,.04) (1,2,.06) |
| Card | `0x1b1b1d` | `0xf7f7f8` | none | none in either appearance |
| Floating | `0x1c1c1e` at alpha .95 | white at alpha .93 | 18 | dark: (12,28,.48) (4,10,.36) (1,2,.42); light alphas .12/.08/.06 |
| Overlay | `0x1d1d1f` at alpha .98 | white at alpha .97 | 14 | dark: (24,60,.56) (8,20,.38) (1,2,.42); light alphas .14/.10/.06 |

Header scroll rule: a hairline whose opacity ramps 0 to 1 as scroll moves 2 to 18 pt. Controls: rest fill dark white alpha .04 (active .07), light base background moving to hover over base; contact shadow alpha .28 dark / .05 light; fields use a control-field mould (rim gradient plus contact shadow). Mini caps: height h, inset floor of h times 0.25, gap 2 to 3, translucent fill with a 0.5 inset rim shadow.

## Type ramp

Fonts (bundled in the theme crate, source `themes/opencode/src/lib.rs` in the rune checkout): Inter Variable for UI text, IBM Plex Mono Regular and Medium for mono. Base Type roles (size / weight / line height / tracking): ui 13/440/20/-0.04; ui_medium 13/530/20/-0.04; ui_compact 13/440/16/-0.04; small 11/440/12/+0.05; small_medium 11/530/12/+0.05; body 14/400/21/0; body_medium 14/500/21/0; text_small 13/400/19.5; text_small_medium 13/500/19.5; text_xsmall 12/400/18; text_xsmall_medium 12/500/18; mono 12/400/18.

Anomaly Paint roles (source `theme.rs`): title 14/500/21 tracking -0.10; label 13/530/16 tracking -0.04 (section labels); row_title 13/440/20 tracking -0.04; strong 13/530/20 tracking -0.04; description 12/440/16 tracking 0; meta 11/440/12 tracking +0.04; tag 11/530/12 tracking +0.04; display 18/600/24 tracking -0.22; headline 22/600/28 tracking -0.35. Section label line height 16. Changing numbers and columns use tabular figures. A pulsing dot loops opacity 2.0 s between 0.45 and 1.0 (held full under Reduce Motion).

Neighbour reference (graft, source-read, `apps/desktop/src/theme.rs`): Inter at 12/440 line height 16 as its base scale, IBM Plex Mono 12/400 line height 20 for diffs. Hokum default tokens (source `src/theme.rs` in the hokum checkout): width 360, radius 16, padding 12 by 4, gap 6, spacing 10, badge radius 7, icon 20, font 13/550, 1 px border, motion duration 0.38 bounce 0.12.

## Springs and motion

Primitive (source `crates/rune-motion/src/spring.rs` in the rune checkout): a spring takes duration and bounce; mass 1, angular frequency 2pi over duration, damping ratio 1 minus bounce, so bounce 0 is critically damped. Anomaly tokens (source `crates/anomaly-rune-ui/src/motion.rs`), all bounce 0, given as enter/exit duration:

| Token | Enter / exit seconds | Notes |
|---|---|---|
| SWIFT | .22 / .15 | general control and overlay entrances |
| SNAP | .22 / .16 | quick snapping moves |
| MENU | none / .18 | menus open in the same frame, exit fades/shrinks |
| SETTLE | .30 / .24 | settling moves |
| DISCLOSURE | .20 / .15 | kit-wide disclosure; the settings fold uses its own .26 spring (see Density profiles) |
| FOLD | .24 / .24 | field errors fold open under the field |
| REDUCED | .15 / .15 | Reduce Motion replacement: fade only, no travel |

Anomaly constants: enter scale 0.96, modal rise 6 pt, popover travel 4 pt (corner travel 0.12), press scale 0.97, press spring 0.14 s in / 0.22 s out, sliding-pill lead 0.11 s ahead and trail 0.28 s behind. Exits run roughly a fifth to a third faster than entrances. The command palette opens with no transition at all when invoked by shortcut.

Shared rune-motion tokens (source `crates/rune-motion/src/tokens.rs`): INSTANT .10/.10; SNAP .25/.20; SETTLE .30/.24; REFLOW .40/.32; GLIDE .32/.26; MORPH .30/.27 with bounce .16 enter / .08 exit; POP .25/.20 with bounce .15/.05; DRIFT .85/.60; CAMERA 1.2 (both ways); plus a reduced-motion fade token and CSS-style curves (enter 150 ms cubic-bezier(.2,.8,.2,1), exit 110 ms cubic-bezier(.4,0,1,1)). Aliases such as SNAPPY for SNAP exist in that file. Graft springs for reference (source-read): popover .24, tab .28, panel .32, undo .35, all bounce 0.
