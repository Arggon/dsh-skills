# NOTICE — openmono (new skill, Wave 2)

| Item | Value |
|---|---|
| This skill | `skills/openmono/SKILL.md` (this directory), with `evals/openmono/smoke-checklist.md` |
| Upstream repository | `anomalyco/openmono` — https://github.com/anomalyco/openmono |
| Upstream rev measured (L1 deep-read) | `6a91729ee0fcdd22894bac658db77145cf128401` (short `6a91729`, branch `dev`, 2026-12-11) |
| Upstream release | OpenMono v1.002 (2026-12-11); release asset `OpenMono-1.002.zip`, 53,347,268 bytes per handoff smoke record; handoff recorded the published sha256 digest matching (prefix `2b07d381`, suffix `613b`; full digest was in the prior smoke notes, which were missing at re-check — see Verification) |
| Licence | SIL Open Font License 1.1 (SPDX: `OFL-1.1`) for base OpenMono — see Licence section. Nerd bundle components carry mixed licences; see the warning there. |
| Port date | 2026-12-13 |
| Fonts in this repo | None. No font files are bundled or committed. The 90 TTFs live user-local in `~/.local/share/fonts/` only. |

## Licence

Base OpenMono upstream `OFL.txt` (94 lines at rev `6a91729`) carries copyrights `Copyright (c) 2015-2026, Renzhi Li (aka. Belleve Invis)`, `Copyright (c) 2025, Ahmed Hatem`, and `Copyright (c) 2026, Anomaly.`, followed by the full SIL Open Font License 1.1 text. No Reserved Font Name line appears in that file (measured absence in the L1 read). The upstream README's shorthand copyright line is incomplete; `OFL.txt` governs. Conditions in summary (not legal advice; read the shipped `OFL.txt` for any redistribution): use/study/modify/redistribute/embed/bundle freely, including commercially with software; never sell the font by itself; carry copyright and licence with every copy; a Modified Version must not use a Reserved Font Name without written permission (none is named for base OpenMono); do not use holder/author names to endorse a Modified Version; distribute the font software itself entirely under OFL (documents created using the font are exempt).

Nerd mixed-licence warning: `OpenMonoNerd` icons come from 16 component licence sets listed in upstream `NERD-FONTS.md` and `licenses/` — including CC-BY-4.0, MIT, OFL-1.1 (one component carries a Reserved Font Name), Apache-2.0, Unlicense, and dual/triple combinations. "The font is OFL" is false for the Nerd bundle. Redistributing Nerd requires walking and carrying the per-component licences. The Nerd bundle is not installed on this machine.

Full OFL-1.1 text is not reproduced here; it ships upstream in `OFL.txt` inside every release zip and at https://github.com/anomalyco/openmono/blob/dev/OFL.txt . This NOTICE summarises provenance and conditions so the skill's embedding checklist can be audited; the upstream file is authoritative.

## Porting decisions

- This is a new Wave-2 skill authored from the L1 deep-read notes (rev `6a91729`) plus live fontconfig re-verification on 2026-12-13, not a copy of an upstream skill file. Frontmatter `name: openmono` matches the directory; the description states when to use and when not to use, in this repo's format.
- Format follows `skills/tear/`: frontmatter, when-to-use with a not-for clause, an honest verified-state section, runnable proof commands with expected exits, and a report-what-you-ran close. Sections are the five the brief required: use installed OpenMono; choosing/embedding; evaluating a typeface; generating/polishing honesty bounds; Justice pointer.
- No absolute home paths: the skill and this NOTICE use `~` paths. No pipe-into-a-shell install is used or instructed; installation already happened user-local outside the repo, and the skill only verifies it.
- Justice is a short pointer only (when to use Knuth–Plass total-fit justification for prose/reports/PDFs, measured inputs, upstream v0.4.0 pre-1.0). Detail belongs to a later learnings doc, per the brief.
- Excluded deliberately: no README/catalog edits, no validator changes, no commits, no font binaries, no WOFF2/Nerd/Kinky installs. The symlink from the machine skill directory into this repo is created and verified separately (see the job report).

## Verification (2026-12-13, live re-check in this job)

Prior smoke notes (`/tmp/opencode/deepdive/openmono-smoke.md`) were missing at re-check (exit 1, "No such file or directory"; a tmp restart had wiped `/tmp` once during Wave 1). L1 notes (`/tmp/opencode/deepdive/l1.md`, 248 lines) were present and read in full. Live evidence below was re-measured in this job; handoff smoke facts (release zip size, published digest match) are labelled as handoff because the notes file did not survive.

- `fc-list | grep -i openmono | wc -l` -> `90`, exit 0. Distinct family+style (`cut -d: -f2- | sort -u | wc -l`) -> `90`. `ls ~/.local/share/fonts/OpenMono-*.ttf | wc -l` -> `90`.
- `fc-match OpenMono` -> `OpenMono-Regular.ttf: "OpenMono" "Regular"`, exit 0. `fc-match 'OpenMono:bold'` -> `OpenMono-Bold.ttf`. `fc-match 'OpenMono:italic'` -> `OpenMono-Italic.ttf`. `fc-match 'OpenMono Condensed'` -> `OpenMono-Condensed.ttf`; SemiCondensed, ExtraCondensed, UltraCondensed likewise resolve to their Regulars.
- Charset spot-checks (fontconfig view): `fc-list "OpenMono:charset=<cp>" | wc -l` -> 0041: 90, 00e9: 90, 03b1: 90, 0430: 90, 057f: 90, 20ac: 90, 2248: 90, 2500: 90, 2800: 0, 10c0de: 90. The 2800 zero matches upstream's named absence (no Braille in base OpenMono).
- Bundle check: `fc-list | grep -i openmono | grep -i nerd | wc -l` -> 0; Kinky/Nerd filenames in `~/.local/share/fonts/` -> 0; `.woff2` files there -> none.
- Render harness smoke: `pango-view -q --font='OpenMono 24' --text='Il1O0 x{|}hij 0123456789'` -> exit 0, PNG 476x61, viewed once. `magick -font ~/.local/share/fonts/OpenMono-Regular.ttf -pointsize 32 label:'...'` -> exit 0, PNG 462x42. Counter-examples measured: `pango-view` without `-q` timed out headless (exit 124 under `timeout 30`); ImageMagick `convert -font OpenMono` by family name -> exit 1. PIL and fontTools imports -> exit 1 (absent); hb-view/hb-shape/fontforge -> not found.
- Installed-file spot hash (not the zip digest): `sha256sum ~/.local/share/fonts/OpenMono-Regular.ttf` -> `bbda8a0991d8b6383c5c47dd4b77dbe7520bc8ccb4cf053958222bca2421be5b`.

## Not verified

- WOFF2 webfonts were not installed or exercised; only TTFs are user-local. The All, Kinky, and Nerd release bundles were not installed (counts 0 above).
- Glyph coverage inside the font binaries was not inspected with fontTools (absent on this host). Coverage evidence here is fontconfig's charset view plus upstream claims labelled as claimed; per-style character counts (3,527) were not re-counted from cmap tables.
- Rendering legibility was not QA'd beyond `fc-match` resolution and the single `Il1O0 x{|}hij 0123456789` sample renders above (harness smoke, viewed once). No size matrix, hinting sweep, ligature inspection, or clipping check was run in this job; section 3 of the skill defines that harness, and the eval checklist lists it as runnable work with pass criteria, not as passed.
- The release zip's full sha256 could not be re-read (prior smoke notes missing) and the zip was not re-downloaded in this job; the digest match and zip size stand as handoff records.
- Terminal/editor ligature behaviour (kitty, Ghostty, WezTerm, VS Code) was not exercised live; skill statements there are upstream-documented behaviour with the consuming program's own docs as authority.