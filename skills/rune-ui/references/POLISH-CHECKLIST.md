# rune-ui polish checklist

GUI polish checks for Rune screens, distilled from the anomaly-rune-ui and rune sources named on each line. Source paths are relative to the relevant checkout (anomaly-rune-ui unless stated). An item labelled inferred is a generalisation from the sources, not a measured upstream rule. Contrast gates are noted as source-read tests, not re-run evidence. Back to [skill](../SKILL.md), detail in [components](COMPONENTS.md) and [tokens](TOKENS.md).

## Spacing rhythm and layout

- [ ] One text rail per page: section labels and row controls share the profile gutter, and cards hang outward by the row padding so controls align with section-label accessories. Source: `crates/anomaly-rune-ui/src/theme.rs` metrics docs and card-edge helpers; profile values in [tokens](TOKENS.md).
- [ ] Density is chosen per app from a shipped profile (Utility, Vault, Workspace), not invented per screen. Source: `crates/anomaly-rune-ui/src/theme/profiles.rs` header.
- [ ] [inferred] Do not add a fourth density profile without compile-time invariants like the upstream profile checks (ascending radii, row-height ordering, modal fits). Source pattern: `theme.rs` profile assertions.

## Radii and hairlines

- [ ] Concentric radii: a nested corner equals the outer radius minus the inset. Source examples: command palette frame 14, padding 6, row radius 8 (`palette.rs`); modal radius 14 (`modal.rs`); per-profile radii ascending, asserted at compile time (`theme.rs`).
- [ ] Hairlines are 0.5 pt and top-lit everywhere a raised surface needs an edge. Source: `surface.rs` rim constant and `color.rs` panel ring.
- [ ] The header hairline appears only after scrolling (opacity ramps over scroll 2 to 18 pt), never as a permanent rule. Source: `surface.rs` scroll rule.
- [ ] Long dividers stay one unbroken line instead of segmenting per row. Source (neighbour, source-read): graft sidebar divider in `apps/desktop/src/theme.rs` of the graft checkout.

## Elevation and glass

- [ ] Elevation follows one overhead light: Panel below Card below Floating below Overlay, with rim gradients, growing shadows, and fills per level. Source: `surface.rs` level fills, rims, drops, and blur (values in [tokens](TOKENS.md)).
- [ ] Cards cast no shadow; only floating and overlay levels do, and only those two get frosted glass (blur 18 and 14, near-opaque fills). Source: `surface.rs`.
- [ ] Controls sit in a recessed mould (control fill plus contact shadow; fields use the control-field rim treatment) instead of floating on the card. Source: `surface.rs` control treatments; segmented groove in `segmented.rs`.

## Colour and contrast

- [ ] Status colour is split by job: ink for words and icons, an 8 percent wash plus 20 percent rim for surfaces, and high-chroma signal only for dots of 8 pt or less. Never reuse one colour at three sizes. Source: `color.rs` header and role table in [tokens](TOKENS.md).
- [ ] Dark and light keep identical geometry; only materials change (status ink lightness staggers by appearance, accent fill differs). Source: `color.rs` dark/light palettes.
- [ ] Contrast is a test, not an eyeball: WCAG floors plus perception floors and colour-vision simulation gaps are asserted in `color.rs`. Source-read only in Wave 1 and 2 — not re-run evidence; re-running those tests is an open verification item.
- [ ] Focus colour is the accent focus value for the appearance, distinct from the accent fill. Source: `color.rs` accent (values in [tokens](TOKENS.md)).

## Typography

- [ ] Pair Inter Variable for UI text with IBM Plex Mono for code and values; tracking tightens as size grows (from +0.05 at 11 pt to -0.35 at 22 pt) and weights step 440/530/600. Source: `themes/opencode/src/lib.rs` of the rune checkout and Paint roles in [tokens](TOKENS.md).
- [ ] Changing numbers and columns use tabular figures so digits do not jitter. Source: Paint tabular role in `theme.rs`.
- [ ] One line of description per row, muted, on the same rail as the title (the described-row height exists for this). Source: `theme.rs` metrics and `settings.rs` row system.

## Motion

- [ ] Springs are critically damped (bounce 0); entrances are slower and exits run 20 to 33 percent faster. Source: `motion.rs` token table in [tokens](TOKENS.md).
- [ ] Popovers scale from the trigger-facing corner (enter scale 0.96 plus 4 pt travel); pressed controls sink to 0.97 (0.14 s in, 0.22 s out). Source: `motion.rs` constants and tactile press.
- [ ] A sliding selection pill stretches toward its target (lead 0.11 s ahead, trail 0.28 s behind) instead of teleporting. Source: `segmented.rs` and `motion.rs` lead/trail edges.
- [ ] High-frequency surfaces skip motion: the command palette appears in-frame with zero transition when invoked by shortcut, and context menus open in-frame and only fade/shrink out. Source: `motion.rs` shortcut-overlay and menu behaviour.
- [ ] Reduce Motion drops scale and travel and substitutes a 0.15 s fade; pulsing dots hold steady. Source: `motion.rs` reduced token and `theme.rs` pulsing dot.
- [ ] Field errors fold open under the field (fold spring 0.24 both ways) and never shake the sheet. Source: `modal.rs` field-error treatment.

## Focus and keyboard

- [ ] Tab always draws the focus ring; a click never flashes it. Source: rune focus behaviour documented in the rune checkout README material read in Wave 1.
- [ ] Escape closes popovers wherever focus currently is. Source: popover-escape kit override in `theme.rs`.
- [ ] The palette supports arrow and Ctrl+N/P navigation, page keys, Enter to run or drill down, and Escape clearing the query before closing. Source: `palette.rs` key handling.
- [ ] Modals shield focus so clicking empty scrim space does not blur the field being edited. Source: `modal.rs` focus shield.
- [ ] Shortcut hints are drawn as real keycaps (with a sinking held state), not text labels. Source: `keycaps.rs`.

## Empty, loading, and status states

- [ ] Empty states are quiet and centred: emblem well (44 pt), title, one line, one action, and a keycap hint. Source: `empty_state.rs`; matching empty renders for the palette (`palette/render.rs`) and an empty dashed keycap tray (`keycaps.rs`).
- [ ] [inferred] While loading, prefer status text plus a pulsing dot over a generic spinner: no spinner or skeleton component was found in anomaly-rune-ui (only update-status text states in `about.rs` and the pulsing dot in `theme.rs`). Rune-kit upstream does ship spinner, loader, progress, and skeleton pieces (`crates/rune-kit/README.md` of the rune checkout), so this is a house-pattern inference, not an absence in the wider kit.
- [ ] Toasts stack at most three peeking cards, spread and pause on hover, and pulse on repeat instead of queueing silently. Source: `toast.rs`.

## Destructive actions and errors

- [ ] Everyday destructive actions confirm in place (press once to arm, second press within 4 s confirms) instead of opening a modal. Source: `confirm_button.rs`.
- [ ] Heavier asks use the modal alert form; inline problems fold open under the field. Source: `modal.rs`.

## Responsive behaviour

- [ ] Below 800 pt the sidebar becomes a top bar; below 520 pt rows stack controls under the copy; both are read from the layout tree. Source: `layout.rs` and `settings/shell.rs`.
- [ ] [inferred] Apply the same two-breakpoint idea to any Rune settings-like window rather than inventing new widths per screen.

## Agent-verifiable polish

- [ ] Every visual claim is reachable as a named scene snapshot (the showcase alone defines 46, including light/dark, profile, and shell variants), and each claim is checked by viewing the PNG and asserting role, name, state, and bounds in the tree. Source pattern: `apps/showcase/src/main.rs` scene definitions; headless commands in [skill](../SKILL.md).
- [ ] [inferred] Design the scene list first (one scene per state worth checking, across appearances and widths), then screenshot second.
