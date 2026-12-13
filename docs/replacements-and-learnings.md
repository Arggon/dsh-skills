# Replacements and learnings

What was measured on this host, what each Anomalyco replacer was
judged against, and what the shipped skills teach beyond their own
tool. Evidence labels used throughout:

- **measured** — a command was run here and its output/exit was seen
  (dated example; re-run live before relying on it).
- **claimed-upstream** — stated in upstream README/docs/metadata at
  the pinned revision; not re-measured here.
- **inferred** — a synthesis for a later skill/doc, not a source claim.

Wave sources: R1/R2/R3 replacer deep-dives, L1 (OpenMono/Justice),
L2 (Rune UI) scratch notes, the Wave-2 skill NOTICE files, and this
repo's catalog (`docs/anomalyco-catalog.*`). Where scratch notes were
lost in a server restart, the brief's condensed measured summaries
and the surviving NOTICE files are the record; nothing beyond them
is claimed here. Wave-3 catalog edits are hand-synced, not a full
regeneration (see section 6).

## 1. Incumbent census (measured here, 2026-12-13 unless dated in a NOTICE)

Present and usable as the incumbent a replacer must beat:

| Incumbent | Measured version | Role it held |
| --- | --- | --- |
| ripgrep `rg` | 16.0.0 | text search |
| `fd` | 10.5.2 | file finding |
| `jq` | 1.8.2 | JSON query |
| `gawk`/`awk` | 5.4.1 | column/awk work |
| coreutils `du` | 9.12 | disk usage |
| `tmux` | 3.8a | terminal sessions (but see terminal-control) |
| Hyprland (`hyprctl`) | 0.57.2 | Wayland compositor |
| Bitwarden (`bitwarden-bin` + `bw`) | 2026.11.1-1 + bw 2026.11.2 | password manager / vault |
| Obsidian (pacman) | 1.15.1-1 | notes |
| `grim` (pacman) | 1.5.0-2 | screenshot tool — **not** the anomalyco `grim` |
| Quickshell | owns `org.freedesktop.Notifications` | notification daemon (pid seen Wave 1) |

Absent here (measured `command -v` failures / not installed), so a
verdict against them cannot be a local A/B: `dust`, `dua`,
`hyperfine`, `obs` (OBS Studio), `whisper`/`whisper-cpp`,
`cloudflared`, `ngrok`, `terraform`, `pulumi`, `wmctrl`, `mako`,
`dunst`, `swaync`, `thunderbird`, `geary`, `anki`, `jellyfin`,
`plex`, a Home Assistant CLI. Playwright's driver is also absent
(browsers cached, about 1.4G, no driver) — `browse` therefore has
no local Playwright driver to defer to, only a fit preference.

## 2. Replacer matrix

Verdicts: **adopt-prefer** (reach for it first for its job),
**adopt-optional** (usable when its conditions hold; keep the
incumbent path), **learn-only** (read it, ship no adoption here),
**reject** (do not adopt here). Conditional verdicts reconcile the
R1 headline with the shipped skill text; the reason column says
which condition flips the outcome.

| project | incumbent | measured here | claim label | Linux | licence | verdict | reason |
| --- | --- | --- | --- | --- | --- | --- | --- |
| blood (`bgrep`/`bfd`/`bdu`/`bjq`/`bawk`) | `rg` 16.0.0, `fd` 10.5.2, `du` 9.12, `jq` 1.8.2, `gawk` 5.4.1; `dust`/`dua` absent | 0.1.7/0.1.2/0.1.1/0.1.1/0.1.1 in `~/.local/bin`; five-tool fixture PASS; default-route live gate 2026-12-13 (`/tmp/opencode/blood-default-fixture`, all exit 0): `bgrep` search, `bfd -e txt`, `bdu --json` `total_bytes 20480`/`file_count 5`, `bjq` `.a.b=42`/`.items|add=6`/NDJSON names, `bawk` sums 6 and `x10/y20/z30`; A/B `bgrep -l` median 2.0ms vs `rg -l` 5.9ms, same 9 files (parity smoke only) | measured (smoke+A/B); larger ratios claimed-upstream | yes (linux-x86_64 tarballs, SHA-256 verified) | MIT | adopt-prefer (default for equivalent simple tasks, with exceptions) | Default for equivalent simple tasks, upgraded from R1 adopt-optional via Wave-3 adopt-prefer by user decision 2026-12-13: Blood tools are the default route for generic equivalent simple shell tasks when installed (`command -v` gate, then `--help` flag check; absent → incumbent and say Blood was unavailable, never fake a run). Exceptions where the incumbent wins: project/script/CI-mandated or explicitly requested incumbent, advanced features Blood lacks (complex regex, advanced `jq` or flags `bjq` lacks (`--indent`, `--tab`, `-C`, `--seq`, `--stream`, `-a`, `-L`), `gawk` extensions (POSIX-only `bawk`), exact `du` semantics, `fd` ordering/exit codes/`exec`, any flag not in `--help`). 0.1.x churn: pin versions, never `--self-update` mid-task; larger upstream speed/RAM ratios claimed-upstream, local evidence is parity smoke only. |
| rift | `git worktree` | full init/create/edit/remove/gc cycle PASS on btrfs scratch; tmpfs `rift init` FAIL exit 1 os error 95, no marker | measured (btrfs pass, tmpfs fail); CoW speed/size claimed-upstream (no benchmark, tiny repo) | yes, CoW fs only | none found | learn-only in general; adopt-optional (conditional) where a scratch cycle passes | R1 said learn-only on this repo's filesystem and no licence was found. The shipped `skills/rift/SKILL.md` reconciles this: prefer rift only after a scratch init/create/remove/gc cycle passes on the repo's actual filesystem; fall back to `git worktree` on tmpfs, unverified filesystems (ext4 unmeasured), or when a project mandates worktrees. Re-`cd` after `rift init` (inode replaced). |
| terminal-control (`termctrl`) | `tmux capture-pane` (tmux 3.8a) | 1.2.1 sha `9f4cb2a8...` verified; named session lifecycle, `save` PNG/TXT, MCP `initialize`+`tools/list` (9 tools), video MP4 6.05s — all exit 0 | measured (above); MCP `tools/call`, `svg`/`semantic`, cargo-install path unverified | yes | MIT | adopt-prefer | Prefer `termctrl show`/`save` over `tmux capture-pane` for alternate-screen/full-screen TUI verification, where capture-pane can lose contents. Exceptions: plain pipeline stdout (run normally), tmux orchestration itself, no termctrl session (fall back explicitly, never present logs as screen truth). |
| strobe | `hyperfine` (absent), hand-timing | 0.44.1; `strobe up` verified 2026-12-13 (daemon/autostart/engine/MCP); `cli()` bench verdict `slower exp_903218` (+14123% vs `sleep 0.2`) | measured (daemon+cli verdict); no hyperfine A/B possible (absent) | yes | MIT | adopt-prefer | Prefer strobe over hyperfine/hand-timing when the daemon is up and a defensible verdict is needed (paired stats, overhead budget, trace). Exceptions: quick shell-loop timing in a script/CI without strobe (label rough, never a verdict); microbenchmarks inside a harness (time the inner loop with the harness). No measured claim strobe beats hyperfine here. |
| hex | `whisper`/`whisper-cpp` (absent); bot meeting notes | hex 3.8.1 `status --json` PASS | measured (status); transcription quality not benchmarked here | yes | MIT | adopt-prefer | Desktop-local dictation/transcription is the shipped `skills/hex` job; no local whisper incumbent exists to prefer. Model/quality claims stay upstream until a transcript is compared. |
| tear | ad-hoc fuzz/concurrency scripts, unit tests | doctor PASS via npx and bunx (bun 1.4.5); Wave-1 model cycle green 100/100 seed 42, planted bug shrank 11->2, replay reproduced exit 1; token `tpbt1_VFBC..._8lfY` (full token in `skills/tear/NOTICE.md`) | measured (model test only); property `tpbt2_` unverified | yes (with Bun for TS model tests) | MIT | adopt-prefer | Prefer a tear model test when the bug class is stateful/concurrent/protocol-shaped (seeded sequences, shrinking, exact replay). Exceptions: one pure function -> property test (labelled unverified here); trivial assert/validation/sequential CRUD -> project unit tests; a working one-off reproduction -> keep it. |
| psychoscript | `node:vm`, `eval`, `Function` | prior smoke PASS exact output `{"ok":true,"value":[42,[2,3,4]],"metadata":null}` on Node and bun 1.4.5 (0.20.0); scratch lost in a restart, not rerun in the preference pass | measured-prior (dated); suspend/effect unverified | yes | MIT | adopt-prefer | Prefer for untrusted/agent-generated code needing confinement: no ambient fs/network/process/timers, host reaches the program only via passed-in `Host.fn` functions. Exceptions: fully trusted local scripts (plain bun/node is simpler); resumability tasks must smoke suspend/resume first and label it unverified until it passes. |
| baku (`ba`) | inline Python/bpy scaffolding | `ba` was ABSENT at pass start (`command -v ba` exit 1); restored documented full path `~/.local/share/baku/baku-0.5.1-linux-x64/bin/ba` 0.5.1, sha-verified, `--version`/`--help` exit 0; NOT on PATH; prior scratch `session.ping`/`shutdown` PASS; default-route pass 2026-12-13 re-verified full-path `--version`/`ping`/`shutdown` exit 0 plus one tiny cube script/save/still round exit 0 (PNG 160x120, near-black luma — path proven, not quality) | measured (restore + light smoke; default-route ping/shutdown/tiny still); MCP/animation/GPU/multi-agent not rerun | yes (linux-x64 asset) | GPL-3.0 text in NOTICE (API: NOASSERTION) | adopt-prefer (default, with exceptions) | Default route for generic Blender work **when installed** (full path works without PATH; bare `ba` is not on PATH on this host — never claim it is). User decision 2026-12-13 upgrades the Wave-2 adopt-optional: generic Blender asks trigger Baku even unnamed. Exceptions: explicit standalone bpy/GUI-manual requests, installing Blender itself, `ba` unavailable and not installable (stop, never fake a render), operations the Psychoscript API cannot express (say so, no silent fallback). |
| browse | Playwright driver (absent; browsers cached), computer-use | 0.4.0 `--version`/`--help`/`status`/`tools` PASS read-only; relay idle-not-running is normal | measured (read-only surface); navigation/snapshot/execute/handoff unverified (Wave 1) | yes | MIT | adopt-prefer | Prefer for real-profile work: logged-in profile, long-lived session/open tabs, human handoff. Exceptions: deterministic headless CI/E2E suites (Playwright standard, project installs its driver, never touch the real profile); no profile need (host web search/fetch first); setup incomplete (report unavailable). Fit preference, not evidence navigation ran. |
| models.dev | guessing model specs from memory | `api.json` HTTP 200 snapshot 330 providers / 10100 models; `?type=decision` 12/96 | measured (live GETs, dated snapshot) | yes (public JSON API) | MIT | adopt-prefer | Query the live API with `curl`+`jq` and quote returned fields before stating specs/prices/limits; re-fetch per task (`last_updated` staleness check), never substitute a nearest model for an absent exact id, never run inference with it. Snapshot counts are a dated example only. |
| opentunnel | `cloudflared`, `ngrok` (both absent) | 0.7.0 `--version`/`--help`/status PASS in isolated XDG; no process left | measured (help/status isolated); blind TLS claimed-upstream; live tunnel UNVERIFIED by design | yes | MIT | adopt-optional | Optional quick public URL publishing a local service. Live `up`/`route add`/`serve` were intentionally not run (see section 5). URL knowledge is access, not authentication; loopback-peer trust inside an app does not survive a tunnel. Status-first, explicit confirmation before any publishing command. |
| opencode-drive | hand-driving the user's own OpenCode session | scripted launch PASS (`WAVE1_SIM_OK` screenshot); live start PARTIAL — managed port 49374 held by host Rune, untouched | measured (scripted); live path blocked, GUI/Desktop unverified | yes (Bun >=1.3.14 required) | MIT | adopt-prefer (scripted only) | Prefer `defineScript`/Effect one-shot scripted runs against an isolated instance with a simulated LLM. Live `start`/`send`/`stop` stays unverified until the host-port block is resolved without touching the host session. |
| sst | `terraform`/`pulumi` (absent) | catalogue/gh evidence only; binary untested here (AWS absent) | claimed-upstream (catalogue); npx version smoke in catalog record | yes (upstream claim) | MIT | adopt-optional | Full-stack-on-your-infra deployment is attractive, but nothing AWS-shaped can be proved on this host. Adopt only for a project that actually deploys that way; the upstream document-component skill is internal, not a user skill here. |
| openauth | hand-rolled auth / user management | no local run; beta, no user-management claim found | claimed-upstream (beta status) | yes (library claim) | MIT | learn-only | Standards-based auth provider worth reading; beta shape and missing user-management story mean no adoption verdict here. |
| thermite | `terraform`/`pulumi` (absent) | release URLs on anoma.ly all 404 (measured x5); dev docs HTTP 200 | measured (404s) | unknown | none | learn-only | Agents-as-IaC idea to learn from; install channel dead and no licence found, so nothing to adopt. |
| torpedo | VPN/bastion for private-VPC databases | `~/.local/bin/torpedo` x86-64 ELF, `--help` PASS; AWS absent | measured (help only); everything past help unproven | yes (binary present) | MIT | adopt-optional | Real binary, real help. Adopt only for a genuine private-VPC database job with AWS available to finish the proof; do not claim more than `--help` here. |
| harbor | `evals/` suites in this repo, ad-hoc agent evals | anomaly fork of `harbor-framework/harbor`; help-only uvx smoke in catalog record | claimed-upstream (fork provenance) | yes (Python, claimed) | Apache-2.0 | learn-only | Evaluate upstream harbor, not an anomaly fork with no independent value evident. Relates to this repo's `evals/` (design suite + per-skill smoke checklists), which stay the local mechanism. |
| opencode-console-cli | direct multi-agent session setup | `~/.local/bin` 0.1.18 `--help`/`--version` PASS; sign-in/setup NOT run | measured (help/version only) | yes | MIT | adopt-optional | Connects Claude Code/Codex/Pi/DeepSeek Harness/Hermes to an OpenCode Console workspace. Adopt only when that workspace is wanted and account sign-in is authorised; sign-in/setup remain unrun. |
| hokum | Quickshell notification daemon (present, owns the notifications interface) | help-only smoke in catalog record; Wayland service not launched; source-read in L2 (KDL theme tokens) | measured (help only); visuals claimed-upstream | yes (Linux/Wayland) | MIT | learn-only | Replacing the live notification daemon is a desktop change, deliberately not made. Learn its Rune/KDL theming from source; do not displace Quickshell here. |
| niri | Hyprland 0.57.2 (present) | anomalyco fork lags the `niri-wm` parent | measured (fork relationship); runtime untested | yes | GPL-3.0 (fork API) | learn-only | Evaluate only against the parent `niri-wm/niri`, never adopt the lagging fork over a working Hyprland without a compositor-swap trial this host deliberately does not get. |
| isocast | OBS Studio (absent) | linux tarball asset exists (v0.0.10); runtime unverified; dual-licence unresolved | measured (asset exists); CPU/recording claims claimed-upstream | partial (linux asset; product is macOS-first per catalog) | Apache-2.0 in API; dual unresolved | learn-only | ISO-per-source recording + CLI/MCP control is the lesson. No recording was captured here and the licence question is open, so no adoption. |
| deadbolt | Bitwarden 2026.11.x (present) | alpha, no stable release (verified in upstream README); zero executed evidence by design, no vault created | measured (alpha/no-stable in README) | yes (claimed Linux/macOS) | MIT | reject | Reject adoption/migration here: a no-stable password manager does not displace a working Bitwarden, and creating a vault to test it is exactly the blast radius Wave 1 refused. Security over novelty. |
| nightmail | local mail client (`thunderbird`/`geary`, absent); transactional mail infra | `--help` token-gated FAIL in catalog record | claimed-upstream (transactional-mail infra, per R3) | yes (claimed) | MIT (API) | reject | Reject as a mail-client replacement: it is transactional-mail infrastructure, not a daily mailbox a user lives in. Token-gating also left nothing measurable. |
| crypt | local mail client (absent) | help-only `inboxctl` build in catalog record; accounts/GUI unverified | claimed-upstream (synthetic mail; macOS-built-only, per R3) | claimed (macOS-built) | none | learn-only | Local-first mail-as-server idea worth reading. No licence and macOS-built-only claim keep it out of adoption on this Linux host. |
| flicks | `plex`/`jellyfin` (absent) | no app here; linux server claimed code-complete (R3) | claimed-upstream | server claimed; app Mac-first | none | learn-only | Media-server-owns-folders lesson only. Rejected as an adoption here in practice: no linux app to run against a library. |
| totem | Home Assistant (absent here) | help-only PASS; hub/token prerequisite | measured (help only) | yes (upstream claim) | Apache-2.0 | learn-only | Plugin-everything home-automation research. With no hub/token on this host there is nothing to adopt against. |
| furiten | `anki` (absent) | single `.dmg` release asset (measured in R3) | measured (asset inventory) | no (macOS dmg) | none | reject | A macOS-only spaced-repetition app cannot replace anything on this Linux host; the `.dmg`-only release is the whole verdict. |
| grim (anomalyco) | host `grim` 1.5.0-2 screenshot tool; Obsidian collaboration | licence fetch 404 (measured in R3); bun smoke SKIP in catalog record (bun has since arrived, but the licence 404 stands) | measured (404) | unknown to claim | none (404 on licence fetch) | reject | Reject as an Obsidian-collaboration replacement: unidentifiable purpose plus a 404 licence, and a name collision with the installed screenshot `grim`. Name collisions are a verdict input, not a footnote. |
| spaceman | Hyprland 0.57.2 (present) | macOS-only tiling window manager (catalog: macOS, MIT) | measured (catalog platform) | no | MIT | reject | Irrelevant on this host: wrong operating system. The upstream `spaceman-setup` skill does not change the platform fact. |
| clip | `obs`/screen recording (absent) | macOS-only Rune screen recorder (catalog) | measured (catalog platform) | no | none | reject | Irrelevant here for the same reason as spaceman: a macOS app with no Linux claim to test. |

Verdict summary: **adopt-prefer** — blood (default for equivalent simple tasks, with exceptions), terminal-control,
strobe, hex, tear, psychoscript, browse, models.dev, baku (default
Blender route, with exceptions), opencode-drive
(scripted only). **adopt-optional** — rift (conditional on a CoW
scratch pass), opentunnel, sst, torpedo, opencode-console-cli.
**learn-only** — openauth, thermite, harbor, hokum, niri, isocast,
crypt, flicks, totem (and rift as a general, unconditional claim).
**reject** — deadbolt, nightmail, furiten, grim, spaceman, clip.

## 3. L1 — Typography: OpenMono and Justice

Sources (pinned): `anomalyco/openmono` @ `6a91729ee0fcdd22894bac658db77145cf128401`
(branch `dev`), licence OFL-1.1 in upstream `OFL.txt`; `anomalyco/justice`
@ `86fdb296868bebf488cae44b2144ea42b214decd`, MIT, v0.4.0 (pre-1.0);
`anomalyco/identity` @ `a140a96...`, archived (brand guidelines only).
Detail and checklists live in `skills/openmono/SKILL.md` sections 2-5
and `skills/openmono/NOTICE.md`; this section is the grounded summary.

Facts:

- **Style matrix (claimed-upstream + measured-in-tree):** 90 styles =
  5 widths (Normal, SemiCondensed, Condensed, ExtraCondensed,
  UltraCondensed) x 9 weights (Thin 100 ... Black 900) x 2 slopes.
  Naming trap (measured in installed filenames): at Regular weight the
  width token alone names the style (`OpenMono-Condensed`, never
  `OpenMono-CondensedRegular`); only Normal width carries `Regular`.
- **Coverage (claimed-upstream; binaries not cmap-inspected here):**
  3,527 characters per style = a native Iosevka instance (3,526:
  Latin incl. Vietnamese/IPA, Greek monotonic+polytonic, Cyrillic,
  Armenian, punctuation/currency/maths/box-drawing/blocks) plus the
  OpenCode logo at U+10C0DE. Stacked diacritics (74 letters) are
  redrawn per style under a height budget. Named absences matter:
  no Braille in base OpenMono (Nerd patch only; measured
  `charset=2800` -> 0 while Latin/Greek/Cyrillic/math/box samples
  each matched 90 styles), no circled/squared letters in any family.
- **Metrics (claimed-upstream; cite the definition used):** cells
  600/562/525/488/450 units per 1000em by width; cap height 690,
  x-height 520; italic angle 11.8 degrees. Two descender numbers
  exist upstream and must not be merged: a headline -220 and
  clipping bounds (ascender 965 / descender -285) that apps clipping
  at line metrics actually cut against.
- **Ligatures (claimed-upstream; renderer-dependent):** 55 `calt`
  sequences on by default, every ligature occupying exactly as many
  cells as its characters (41 new shapes, 14 tightened). Deny-list
  by design: `<<`, `>>`, `<<<`, `>>>`, `<<=`, `>>=`, tilde runs,
  closing generics like `Vec<Vec<u8>>`. Optional `cv01`-`cv04`
  alternates are off by default. Whether they appear depends on the
  editor/terminal consuming the font, not the font alone.
- **Sources (measured absence):** the upstream tree ships compiled
  fonts, site and packaging — no `.glyphs`/`.ufo`/`.designspace`/
  `.fea` sources (Iosevka instances + the private Punch plan are
  claimed-upstream). A polished OFL repo does not imply editable
  type sources exist in it.
- **Licence:** base OpenMono is OFL-1.1 (carry copyright+licence with
  every copy, never sell the font by itself, no Reserved Font Name is
  named). The Nerd bundle is **not** plain OFL: 16 mixed component
  licence sets (CC-BY-4.0, MIT, OFL-1.1 with a Reserved Font Name in
  one component, Apache-2.0, Unlicense, dual/triple combos) must be
  walked per component. This paragraph is a summary, not legal advice.
- **Local install (measured):** 90 base TTFs only in
  `~/.local/share/fonts/`; `fc-list | grep -i openmono | wc -l` -> 90;
  no Nerd/Kinky/WOFF2 installed. No fonts are committed to this repo.

Choosing/embedding checklist (skill section 2): carry `OFL.txt` with
every copy including subsets; never sell font files standalone;
rename modified families; check coverage with `fc-list "OpenMono:charset=..."`
before committing (a gate, not a cmap inspection — fontTools was
absent here); write an explicit fallback stack and verify it with
`fc-match` on a codepoint the primary lacks; subset webfonts keeping
layout features (`calt`, `cv01`-`cv04`) or ligatures vanish silently.

Evaluating checklist (skill section 3): installation proves
resolution only. Judge rendered evidence in the shipping stack —
x-height vs cap height at the smallest shipped size, apertures in
light weights, the confusable set (`I`/`l`/`1`/`O`/`0`/`|` side by
side), weight/width completeness (beware the Condensed asymmetry),
hinting sweeps at real sizes, clipping of tall/deep glyphs at real
line-height, ligature column alignment. Build the harness the agent
actually has (`pango-view -q` and `magick` with explicit TTF paths
were measured here; bare `convert -font OpenMono` failed, and
`pango-view` without `-q` waits headless), save PNG + manifest per
cell, look at the PNGs, record per-glyph verdicts. One viewed sample
is a harness smoke, not a QA pass.

Generating/polishing honesty bounds (skill section 4): never claim a
prompt generated a production typeface (that pipeline is drawing,
spacing, kerning, feature logic, hinting and proofing — an agent
script perturbing outlines is none of those); never present
`fc-match`, a charset query, or one PNG as legibility QA; never
silently substitute font/bundle/renderer under an unchanged claim.
What an agent legitimately does: evaluate and choose existing open
fonts with rendered evidence, configure width/weight/slope/features
of an existing font, subset/embed correctly, build QA harnesses, and
edit user-supplied editable sources with their toolchain — labelled
as a modified existing design proofed by renders.

Justice (skill section 5): for justified prose/reports/PDFs the
companion lesson is Knuth-Plass total-fit justification
(`anomalyco/justice`, MIT v0.4.0 pre-1.0): every break in a paragraph
is chosen together by dynamic programming to minimise paragraph-wide
cost (cubic strain, four fitness classes with adjacentPenalty 100,
hyphen penalties, an emergency-stretch second pass) instead of the
browser's greedy line-by-line wrapping. The consumer supplies the
measurements, so measure and render with the same kerning/ligature
settings; inputs are horizontal LTR space-delimited prose; code/
monospace, headings/short lines, CJK and bidi are out of scope —
monospace columns are preserved by OpenMono's cell invariant, not by
justification. Pin the pre-1.0 version and keep a visual regression
sample before depending on it.

## 4. L2 — Rune UI (rune + anomaly-rune-ui)

Sources (pinned): `anomalyco/rune` @ `9df3a862...` (MIT) and
`anomalyco/anomaly-rune-ui` @ `649dc925...` (**no LICENSE file**;
Cargo metadata declares MIT with `publish = false` — verify before
reuse/redistribution of its code). Graft and hokum were source-read;
textjs/knobs/opentui were README skims. Full catalogue:
`skills/rune-ui/references/COMPONENTS.md`, `TOKENS.md`,
`POLISH-CHECKLIST.md`; provenance in `skills/rune-ui/NOTICE.md`.

The 26 public modules (`crates/anomaly-rune-ui/src/<module>.rs`):
about, button, callout, color, confirm_button, copy, decision,
empty_state, fact_row, keycaps, layout, menu, modal, motion,
palette, permissions, picker, segmented, settings, settings_search,
shortcut_recorder, status_pill, surface, theme, toast, wizard.
Grouped: foundations — `color` (status roles + contrast/perception/
colour-vision maths), `theme` (Paint bundle, density profiles,
metrics), `surface` (one overhead light for every raised surface),
`motion` (spring tokens); controls — `button`, `confirm_button`
(first press arms, second press within 4s confirms), `copy`, `picker`,
`segmented`, `shortcut_recorder`, `keycaps`; overlays/composites —
`menu`, `modal`, `palette` (recents limit 4, tiered fuzzy ranking),
`toast` (at most 3 peeking), `callout`, `status_pill`, `decision`
(settle guard before approval enables); settings system —
`settings`, `settings_search`, `fact_row` (secret clears after 90s,
one-time code warns 5s before expiry), `permissions`, `about`,
`empty_state`, `layout` (compact nav below 800pt, stacked rows below
520pt), `wizard`.

Token highlights (source files in `TOKENS.md`): three shipped density
profiles — Utility (gutter 32), Vault (28), Workspace (40) — each
with row heights, radii and sidebar widths, proven by a shipping app
and asserted at compile time; status colour split by job (ink for
words, 8% wash + 20% rim for surfaces, high-chroma signal only for
dots <= 8pt; e.g. success dark ink `0x8de8b8`/signal `0x46c97f`,
light ink `0x1d6746`/signal `0x04a341`) with accent steel blue
replacing base indigo (`color.rs`, `theme.rs`); surfaces Panel <
Card < Floating < Overlay, 0.5pt top-lit rim, frosted glass only at
Floating (blur 18) and Overlay (blur 14) (`surface.rs`); type ramp
Inter Variable + IBM Plex Mono, weights 440/530/600 (`theme.rs`,
rune `themes/opencode`); springs all bounce 0 (critically damped),
exits 20-33% faster than entrances — SWIFT .22/.15, SNAP .22/.16,
SETTLE .30/.24, REDUCED .15/.15 fade-only (`motion.rs`).

Polish checklist summary (`POLISH-CHECKLIST.md`): one text rail per
page; pick a shipped density profile, never invent a fourth without
compile-time invariants; concentric radii (nested corner = outer -
inset); hairlines 0.5pt and top-lit, header rule only after scrolling;
cards cast no shadow, only floating/overlay levels get glass;
contrast is a test (WCAG + perception floors + colour-vision
simulation in `color.rs` — source-read only, not re-run here);
tabular figures for changing numbers; popovers scale from the
trigger corner, pressed controls sink to 0.97; the command palette
appears in-frame with zero transition; Reduce Motion drops travel
for a 0.15s fade; destructive everyday actions confirm in place
instead of opening a modal; empty states are centred/quiet (44pt
emblem, title, one line, one action, keycap hint).

Headless agent workflow (`skills/rune-ui/SKILL.md`): pin a revision,
never a branch (copy the whole `[patch.crates-io]` block; Cargo does
not inherit patches); build the smallest example first; enumerate
scenes (`--list-scenes`); snap PNG + layout/accessibility tree in one
shot (`--snap ... --scene ... --settle --scale 2 --tree ...`), no
display needed; view the PNG and assert role/name/state/bounds in
the tree (a file existing is not verification); replay scripted taps
with `--script`; iterate one visual variable per re-snap.

Build evidence (measured, Wave 1, dev profile, headless): hello
`cargo build` PASS in 1m52s (332MB binary), `--list-scenes` printed
exactly `on`, snap+tree PNG 640x400 read back showing the on state,
scripted tap flipped the switch to `checked` in the tree. Showcase
(Anomaly Studio, 46 scenes) build PASS in 1m55s against pinned rune
rev `fc59d05d...` (225MB); palette/appearance/general snaps PASS
(1960x1360), palette and appearance PNGs eyeballed. Not verified:
`cargo test` did not complete (`timeout` during test-profile compile,
no test ran — no pass claimed); windowed/release/macOS/Windows
behaviour; graft/hokum not built (graft performance numbers are
claimed-upstream only); OpenTUI needs Zig 0.17.1 vs the host pin
0.15.2 measured in Wave 1.

## 5. L3 — Meta principles (each grounded in a repo example)

1. **Label measured vs claimed vs inferred, every time.** Blood's
   A/B (2.0ms vs 5.9ms, same 9 files) is a parity smoke, not a
   speedup claim; graft's frame numbers stay claimed-upstream;
   isocast's linux asset exists but its runtime was never verified.
2. **Prefer CLI + JSON + MCP + headless render over GUI claims.**
   `termctrl` save/list (screen state, not logs), models.dev's JSON
   API through `curl`+`jq`, and rune-ui's snap-PNG-plus-tree loop
   all produce an artifact an agent can read back and assert on.
3. **Deterministic replay beats a convincing story.** Tear's
   `tpbt1_` token shrank a planted concurrency bug 11->2 steps and
   replayed it to the same exit 1; opencode-drive's scripted runs
   replay a simulated-LLM session to a screenshot.
4. **Sandbox agent-written code; give it no ambient authority.**
   Psychoscript programs get no filesystem/network/process/timers
   and reach the host only through passed-in `Host.fn` functions;
   `ba` scripts run confined Psychoscript, never Python, against a
   named session.
5. **Prefer-with-exceptions, with an honest fallback.**
   Blood is the default for equivalent simple tasks and falls back to the incumbent (saying Blood was unavailable) when absent or mandated;
   rift falls back to `git worktree` on tmpfs/unverified filesystems;
   browse defers to Playwright in CI and to web fetch when no
   profile is needed — the exception list is part of the preference.
6. **Pin revisions and versions; heads move.** Rune HEAD changed
   mid-wave (showcase built against pinned `fc59d05d...`), OpenMono
   facts are cited at `6a91729`, Blood 0.1.x installs are pinned and
   `--self-update` is banned mid-task, Justice is pinned pre-1.0
   with a visual regression sample.
7. **Practice isolated before any real `up`.** OpenTunnel status was
   proved in a throwaway XDG profile before (never) a live tunnel;
   rift's cycle was proved on a scratch btrfs repo before any real
   repo init; opencode-drive launches an isolated instance with a
   simulated LLM; baku's restore was smoked with
   `session.ping`/`shutdown` in scratch.
8. **Symlinked skill distribution, with documented exceptions.**
   Repo skills are symlinked into the machine skill directory when
   absent — except `browse`, deliberately not symlinked because a
   runtime-injected `browse:browse` skill already matches its
   triggers on this host (see `skills/browse/NOTICE.md`), and except
   the `strobe` duplicate in section 6, whose precedence is untested.

## 6. Strobe duplicate, unverified-by-design items, hand-sync note

**Duplicate strobe skill.** An upstream copy also lives at
`~/.config/opencode/skills/strobe/SKILL.md` (sha256
`87bff9255f899a40136b900612380b995ad552365484255d2ef7f0f88255f3b1` at
Wave-3 start; re-hashed at Wave-3 end in the job report). This repo's
copy (`skills/strobe/SKILL.md`) is the only one edited here, and only
by the preference pass. Which copy wins when both match a trigger is
**untested** — skill-loading precedence between the two locations was
never probed, so no precedence claim is made. The upstream file must
remain untouched either way.

**Left unverified, on purpose.** (a) Live opentunnel tunnel:
`up`/`route add`/`serve` publish a local service on a public URL;
help/status in an isolated profile were proved instead, and any live
run needs explicit user confirmation in the moment. (b) OpenCode
Drive live path: `start` was blocked because managed port 49374 is
held by the host Rune session, which was left untouched; scripted
mode is the verified path. (c) Desktop replacers (hokum's
notification daemon, niri as a compositor, graft/flicks apps):
adopting any of them means changing the live desktop session, so
they were source-read or help-only here, never built or launched
against the real session.

**Hand-sync, not regeneration.** Wave-3 catalog edits were applied
by hand to `docs/anomalyco-status.tsv`, `docs/anomalyco-catalog.md`,
`docs/anomalyco-catalog.tsv` and `docs/anomalyco-catalog.json`
(blood tier E->C among them; tier counts in the markdown updated to
match) rather than by running `scripts/inventory-anomalyco.py`,
which would rewrite API-snapshot fields wholesale. A later
regeneration must preserve these verdicts or the diff will show it.

**Eval campaign 2026-12-13 (evidence pointer only).** The
baseline-vs-with-skill campaigns recorded in the README eval-campaign
table and each evals/<name>/OPTIMIZATION.md promoted only within
defaults already recorded above (hex v2, rift iter2, opencode-drive
v1 skeleton, strobe v1; blood triggered variant not promoted on a
tie). No verdict, preference, or tier in sections 1-2 changed, so
the status/catalog rows remain accurate and are untouched by the
campaign integration; see README for the per-skill numbers and the
DeepSeek-to-Muse model-switch note.
