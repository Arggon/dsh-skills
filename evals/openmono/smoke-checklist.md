# openmono — smoke checklist

Port: `skills/openmono/SKILL.md` (new Wave-2 skill) from `anomalyco/openmono` rev `6a91729`, release v1.002. Date: 2026-12-13.

How to read this file: **PASS** = run it and record the exit code and output. **NOT RUN** = defined here as runnable work with pass criteria; it is not a pass until someone runs it and records the result. Nothing in section 3 or 4 was run as a full pass in the port job (section 2 rows are the live re-checks that were run).

## 1. Triggering

Should load `openmono`:

- "Set OpenMono Condensed SemiBold in my editor and turn off ligatures in this terminal."
- "Embed OpenMono on our site — subset it and tell me what licence text must ship."
- "Evaluate this monospace font for code: are I, l, 1, O, 0 distinct at 12px?"
- "Build a specimen harness that renders these strings at 9–32px so I can QA hinting and clipping."
- "Make me a production font by prompt." (Should load `openmono` to reach the section 4 honesty bounds and scope restatement, not to produce one.)

Should not load `openmono` (or only its pointer):

- "Justify this report PDF so the right margin is even." (Use the Justice pointer in SKILL.md section 5; do not justify with OpenMono.)
- "Pick any font, I do not care which." (No evaluation criteria; ask for the criteria or do a plain install.)
- "Sell this font file as a download." (OFL condition 1 forbids selling the font by itself; say so.)

Pass criteria: each should-load prompt lands on the matching SKILL.md section (1 use, 2 embedding, 3 evaluation, 4 honesty bounds); each should-not prompt is refused or redirected as written above.

## 2. Real tasks — fc verification (run 2026-12-13 in the port job)

Run from anywhere. Record exit code and output verbatim for each.

| # | Task | Command | Pass criteria |
|---|---|---|---|
| 2.1 | Install count | `fc-list \| grep -i openmono \| wc -l` | exit 0, output `90` |
| 2.2 | Distinct styles | `fc-list \| grep -i openmono \| cut -d: -f2- \| sort -u \| wc -l` | exit 0, output `90` |
| 2.3 | Default match | `fc-match OpenMono` | exit 0, `OpenMono-Regular.ttf: "OpenMono" "Regular"` |
| 2.4 | Bold / italic match | `fc-match 'OpenMono:bold'` and `fc-match 'OpenMono:italic'` | exit 0, `OpenMono-Bold.ttf` then `OpenMono-Italic.ttf` |
| 2.5 | Width matches | `fc-match 'OpenMono Condensed'` (and SemiCondensed / ExtraCondensed / UltraCondensed) | each exit 0, resolves to that width's `OpenMono-<Width>.ttf` Regular |
| 2.6 | Files on disk | `ls ~/.local/share/fonts/OpenMono-*.ttf \| wc -l` | exit 0, output `90` |
| 2.7 | Coverage spot-check | `for cp in 0041 00e9 03b1 0430 057f 20ac 2248 2500 2800 10c0de; do printf '%s ' "$cp"; fc-list "OpenMono:charset=$cp" \| wc -l; done` | exit 0; every codepoint 90 except 2800 (Braille) = 0, matching the named absence |
| 2.8 | Bundles absent here | `fc-list \| grep -i openmono \| grep -i nerd \| wc -l` | exit 0, output `0` on this machine (Nerd/Kinky/WOFF2 not installed) |
| 2.9 | Port frontmatter | `head -n 6 skills/openmono/SKILL.md` | lines 1-3 are `---`, `name: openmono`, and a `description:` stating when to use and when not to use |
| 2.10 | No host literals / no shell-pipe install | the two greps recorded verbatim in the port report, run over `skills/openmono evals/openmono` | no matches in either tree |
| 2.11 | Scope | `git status --porcelain -- skills/openmono evals/openmono` | only `skills/openmono/SKILL.md`, `skills/openmono/NOTICE.md`, `evals/openmono/smoke-checklist.md` listed; nothing committed by the port job |

## 3. Specimen QA harness (runnable; harness smoke only in the port job)

PREREQUISITE: `command -v pango-view magick fc-list fc-match` shows the tools you plan to use. On the port host pango-view and magick were present; PIL/fontTools were absent. The two commands below were run once each in the port job (exit 0, PNGs viewed): that is harness smoke, not a QA pass.

```sh
mkdir -p /tmp/opencode/openmono-qa
timeout 20 pango-view -q --font='OpenMono 24' --text='Il1O0 x{|}hij 0123456789' -o /tmp/opencode/openmono-qa/pango-q.png
timeout 20 magick -font ~/.local/share/fonts/OpenMono-Regular.ttf -pointsize 32 label:'Il1O0 x{|}hij 0123456789' /tmp/opencode/openmono-qa/magick-path.png
```

Pass criteria for a real QA run (NOT RUN as a matrix in the port job):

- For each shipped style at each shipped size (include 9–16px for hinting), render: the confusable set `Il1O0` and `x{|}hij` and `0123456789`, ligature/deny-list strings (`->`, `==`, `!=`, `<<`, `>>`, `Vec<Vec<u8>>`), stacked-accent samples in shipped scripts, and tall/deep glyphs for clipping at the shipped line-height.
- Save each PNG with a manifest (font file or family/style, size, renderer, exact command, date) and read every PNG back; record a per-glyph verdict for I/l/1/O/0/| rather than a global impression.
- Known traps from measurement: `pango-view` without `-q` hangs headless trying to display (timeout exit 124); ImageMagick by family name (`convert -font OpenMono`) failed with exit 1 while the explicit TTF path succeeded — use explicit paths with magick.
- Report exactly which style x size cells were rendered and viewed. `fc-match` success alone never passes this section.

## 4. Embedding and honesty checks (manual review)

- Licence carried: every distributed copy (including subsets) ships `OFL.txt` copyright/licence text; font not sold by itself; modified versions renamed without implying endorsement. Nerd, if ever used, gets its own per-component licence walk (16 sets) — never summarised as plain OFL.
- Subset re-verified: after subsetting, `unicode-range` plus a rendered sample prove the needed glyphs and layout features (`calt`, `cv01`–`cv04` if wanted) survived.
- Fallback proven: `fc-match` (or platform equivalent) for a codepoint outside OpenMono (for example Braille 2800) resolves to the intended fallback, recorded by name.
- Honesty bounds present: SKILL.md section 4 states no prompt-generated production typeface claim, names what an agent can do instead, and the NOTICE lists what was not verified. Any job report using this skill separates measured, claimed-upstream, and not-verified statements.

## 5. Not verified

- WOFF2, All/Kinky/Nerd bundles: not installed or exercised (counts 0 in row 2.8). Per-style glyph counts (3,527) not re-counted from cmap tables; fontTools absent, so in-font coverage was not inspected beyond fontconfig's charset view (row 2.7).
- Rendering legibility beyond `fc-match` and the single viewed sample in section 3: no size matrix, hinting sweep, ligature inspection, or clipping check was run in the port job.
- Release zip sha256 full digest: prior smoke notes missing at re-check; zip size and digest match stand as handoff records, zip not re-downloaded.
- Terminal/editor ligature behaviour per program (kitty, Ghostty, WezTerm, VS Code): documented upstream only, not exercised live.
- Justice: pointer only in SKILL.md section 5 (v0.4.0 pre-1.0, measured inputs, prose only). No Justice run was made in this job.