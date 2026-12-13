---
name: openmono
description: "Use when choosing, installing, configuring, embedding or evaluating OpenMono (or another monospace typeface) for coding and UI text: setting the family/width/weight/slope in an editor or terminal, turning calt ligatures and cv01-cv04 alternates on or off, checking glyph coverage and metrics, subsetting or embedding webfonts, building a specimen/render QA harness, or judging x-height, apertures and I/l/1/0 distinction. Also use for typeface evaluation and honest type-polishing work on existing open fonts. Not for claiming a prompt generated a production typeface, for selling or redistributing a font by itself, or for justified prose layout (that is the Justice pointer at the end of this skill)."
---

# openmono

OpenMono is Anomaly Code's monospace family for code and terminals: 90 static styles (5 widths x 9 weights x 2 slopes), cell-preserving `calt` ligatures, and an OFL-1.1 licence. This skill teaches an agent to use the locally installed OpenMono correctly (family and style naming, ligatures, coverage, metrics), to choose and embed a monospace font without licence overclaiming, to evaluate a typeface with a render-based specimen harness it can actually build, and to stay inside honest bounds when asked to "generate" or "polish" type.

Paths in this skill use `~` (for example `~/.local/share/fonts/`), never a literal home directory. Paths relative to this skill's directory mean the directory containing this SKILL.md.

## When to use this skill

- Use when setting OpenMono (or choosing a monospace alternative) in an editor, terminal, or web/UI stylesheet; when picking width, weight, or slope; when ligatures look wrong or columns drift; or when checking whether a character (Vietnamese, Greek, Cyrillic, Braille, a circled letter) is in the font or will fall back.
- Use when embedding, bundling, or subsetting a font for a site or app, and you must carry the licence and copyright correctly.
- Use when evaluating any typeface for code/UI text: x-height, apertures, confusable glyphs (I/l/1/O/0/|), weight and style completeness, hinting at small sizes, and clipping.
- Use when asked to generate, polish, or tune a font: apply the honesty bounds in section 4 before promising anything.
- Not for a prompt-generated production typeface (section 4), not for selling a font by itself (OFL condition, section 2), and not for paragraph justification in prose (section 5).

## Verified install state on this machine (2026-12-13)

Re-verify live; do not trust this paragraph as a substitute for running the commands.

- Upstream release OpenMono v1.002 (2026-12-11), asset `OpenMono-1.002.zip` (53,347,268 bytes in the handoff smoke record). The prior smoke notes file was missing at re-check (tmp restart had wiped it), so the zip digest could not be re-read from surviving notes; the installed result below was re-measured live instead.
- 90 static TTFs installed user-local in `~/.local/share/fonts/`, filenames unchanged (for example `OpenMono-Regular.ttf`, `OpenMono-CondensedSemiBoldItalic.ttf`). No fonts are committed to this repo; font files stay user-local.
- `fc-list | grep -i openmono` -> 90 lines, exit 0. Distinct family+style lines -> 90.
- `fc-match OpenMono` -> `OpenMono-Regular.ttf: "OpenMono" "Regular"`, exit 0. `fc-match 'OpenMono:bold'` -> Bold; `fc-match 'OpenMono:italic'` -> Italic; `fc-match 'OpenMono Condensed'`, `'OpenMono SemiCondensed'`, `'OpenMono ExtraCondensed'`, `'OpenMono UltraCondensed'` each resolve to that width's Regular.
- No Nerd or Kinky files, and no `.woff2` files, in `~/.local/share/fonts/` at re-check (counts 0). Only the base OpenMono 90 TTFs are installed.
- Render tools present at re-check: `pango-view`, `magick`/`convert`, `rsvg-convert`, `fc-list`/`fc-match`/`fc-cache`. Absent: PIL (python3), fontTools, hb-view/hb-shape, fontforge. Probe with `command -v <tool>` before relying on any of them; installing anything is the user's call through their normal channel.

## 1. Use installed OpenMono

### 1.1 Prove it is there (run these, record exits)

```sh
fc-list | grep -i openmono | wc -l
fc-match OpenMono
fc-match 'OpenMono:bold'
fc-match 'OpenMono:italic'
fc-match 'OpenMono Condensed'
fc-match 'OpenMono SemiCondensed'
fc-match 'OpenMono ExtraCondensed'
fc-match 'OpenMono UltraCondensed'
ls ~/.local/share/fonts/OpenMono-*.ttf | wc -l
```

Expected on this machine: 90, 90, and `OpenMono-Regular.ttf`, `OpenMono-Bold.ttf`, `OpenMono-Italic.ttf`, `OpenMono-Condensed.ttf`, `OpenMono-SemiCondensed.ttf`, `OpenMono-ExtraCondensed.ttf`, `OpenMono-UltraCondensed.ttf` respectively, each exit 0. A count below 90 or a match that resolves to a different family means the install is partial; say so and name the missing styles instead of configuring around silence.

### 1.2 Family and style naming, including the Condensed asymmetry

The shipped matrix is 5 widths x 9 weights x 2 slopes = 90 static styles. Widths: Normal (no token), SemiCondensed, Condensed, ExtraCondensed, UltraCondensed. Weights (CSS numbers): Thin 100, ExtraLight 200, Light 300, Regular 400, Medium 500, SemiBold 600, Bold 700, ExtraBold 800, Black 900. Slopes: upright and Italic. No SemiLight 350 ships, whatever any upstream plan once listed.

Naming trap, measured in upstream docs and visible in the installed filenames: at Regular weight the width token alone names the style. There is `OpenMono-Condensed.ttf` and `OpenMono-CondensedItalic.ttf`, never `OpenMono-CondensedRegular.ttf`. Only Normal width carries the `Regular` token (`OpenMono-Regular.ttf`). Family names follow the same shape: `OpenMono` plus optionally the width (and, in fontconfig's family list, the weight): `OpenMono Condensed`, `OpenMono SemiCondensed`, `OpenMono Condensed SemiBold`, and so on. Any stylesheet generator, packaging script, or `@font-face` block you write must replicate this asymmetry exactly; a generated `CondensedRegular` name matches nothing.

Cells (units per 1000 to the em): Normal 600 (100%), SemiCondensed 562 (87.5%), Condensed 525 (75%), ExtraCondensed 488 (62.5%), UltraCondensed 450 (50%). Sidebearings scale with the cell (85, 80, 74, 69, 64) so narrower widths keep Normal spacing proportions instead of thinning every stem. Choose width by column budget and legibility at your real size, not by taste alone: UltraCondensed buys columns and pays in aperture and small-size clarity.

### 1.3 Ligatures and alternates are renderer-dependent

OpenMono ships 55 `calt` ligature sequences, on by default in most editors and browsers, with one invariant: every ligature occupies exactly as many cells as the characters typed, so columns never drift. 41 sequences draw a new shape; 14 keep their characters but tighten them (for example `||`, `*/`, `::`, `:=`, `<*>`). Deliberately plain, by design and not by omission: `<<`, `>>`, `<<<`, `>>>`, `<<=`, `>>=`, tilde runs, and closing generics such as `Vec<Vec<u8>>` — shift and generic syntax must not read as one arrow.

Four optional alternates are OFF by default: `cv01` zero with tall slash, `cv02` single-storey a, `cv03` tailed f, `cv04` double-storey g. Enable them with `calt` together in `font-feature-settings` (CSS) or your editor's feature string.

Whether ligatures appear depends on the consuming program, not the font alone:

- Editors that default ligatures off (VS Code is the documented example) need an explicit opt-in; the inverse setting turns them off again.
- Terminals differ. Some discover ligature parts from TTF glyph names (the documented kitty case, which is why the 1.002 TTFs carry `post` format-2 names); others take a feature flag such as disabling `calt`. Check the specific terminal's own docs and settings rather than copying a snippet for a different terminal.
- Two-cell symbols behave differently outside editors: OpenMono draws 341 characters (arrows, maths, geometric shapes, keyboard symbols, ellipsis/dash-class glyphs) two cells wide. In an editor the second cell is honoured; in a strict 1-cell terminal they overlap the next cell by design. The Nerd bundle (not installed here) respaces everything to one cell. If symbols overlap in your terminal, that is the expected split, not a broken install.

Verify ligature behaviour with the render harness in section 3 (render `->`, `==`, `!=`, `<<`, `>>` at a large size and look), not by assuming a feature flag took effect.

### 1.4 Coverage facts that decide fallbacks

Claimed upstream, per style: 3,527 characters (3,526 from the Iosevka instance plus the OpenCode logo glyph at U+10C0DE). Scripts: Latin including Vietnamese and IPA, Greek (monotonic and polytonic), Cyrillic, Armenian. Symbol classes: punctuation, currency, letterlike, number forms, arrows, maths, technical/keyboard, box drawing, blocks and geometric shapes. Stacked diacritics are redrawn per style (74 letters with two accents) with a height budget, so Vietnamese tone stacks are a designed case, not an accident.

Named absences matter as much as inclusions:

- Braille (U+2800–U+28FF) is NOT in OpenMono or OpenMonoKinky; it comes from the Nerd patch. Live check on this machine: `fc-list "OpenMono:charset=2800" | wc -l` -> 0, while `charset=0041`, `00e9`, `03b1`, `0430`, `057f`, `20ac`, `2248`, `2500`, and `10c0de` each -> 90.
- Circled and squared letters are in no OpenMono family; the terminal falls back to another font and the width then depends on that fallback.
- No letter is two cells wide; only the 341 symbols noted above are.

## 2. Choosing and embedding checklist

### 2.1 Licence (OFL-1.1 summary, not legal advice)

Base OpenMono is under the SIL Open Font License 1.1. Upstream `OFL.txt` copyrights: Renzhi Li (2015–2026), Ahmed Hatem (2025), Anomaly (2026); no Reserved Font Name is named in it. In plain terms, from the licence text itself: you may use, study, modify, redistribute, embed, and bundle the font, including in commercial software, subject to conditions — (1) never sell the font by itself, only with software; (2) every copy carries its copyright notice and licence (standalone file, header, or machine-readable metadata); (3) a Modified Version must not use a Reserved Font Name without written permission (none is reserved here, so condition 3 currently binds nothing, but do not invent one); (4) do not use holder or author names to promote or endorse a Modified Version (simple acknowledgement is fine); (5) distribute the font software itself entirely under OFL, while documents created using the font are exempt. The README's shorter paraphrase omits conditions (2)–(4); cite `OFL.txt`, not the paraphrase. This paragraph is a summary for engineering decisions, not legal advice; for a redistribution decision, read the licence file that ships in the release zip.

Nerd bundle warning: OpenMono Nerd icons are NOT plain OFL. The upstream Nerd licensing manifest lists 16 component licence sets (CC-BY-4.0, MIT, OFL-1.1 with a Reserved Font Name in one component, Apache-2.0, Unlicense, and dual/triple combinations). Anyone redistributing the Nerd family must walk the per-component licences and carry them along. "The font is OFL" is false for that bundle. Nerd is not installed on this machine; treat any Nerd use as its own licence review.

Embedding checklist:

- Carry `OFL.txt` (or its copyright and licence text in metadata) with every copy, including subsetted webfonts.
- Do not sell the font files standalone, renamed, or as a paid download by themselves.
- If you modify glyphs or names, do not reuse the primary name in a way that implies upstream endorsement; rename modified families and keep the original notices.
- Documents and images rendered with the font do not inherit the licence; the font software does.

### 2.2 Coverage check before you commit to a font

`fc-list` with a charset query checks what fontconfig believes the installed font contains. It is a good gate and not a cmap inspection: fontTools was absent at re-check, so in-font cmap contents were not inspected with it (see NOTICE).

```sh
for cp in 0041 00e9 03b1 0430 057f 20ac 2248 2500 2800 10c0de; do printf '%s ' "$cp"; fc-list "OpenMono:charset=$cp" | wc -l; done
fc-list OpenMono:charset=20ac
fc-match 'OpenMono:charset=2800'
```

Interpretation: a count of 90 means every installed style reports the codepoint; 0 means plan for fallback (or a different bundle) for that class. `fc-match` with an unsatisfiable charset shows you the fallback the system will actually pick — prefer that visible fallback over a guess. Check the classes your real text uses (your scripts, your currency and maths symbols, your box-drawing in tables), plus the known absences (Braille, circled letters) if your UI uses them.

### 2.3 Metrics to read with their definitions

Claimed upstream (units per 1000 to the em): cap height 690, x-height 520, italic angle 11.8 degrees in every style, own line height 1250 (1.25 em). The descender number has two definitions in upstream sources and they must not be merged: a headline metric of −220, and clipping/ink-extent figures (ascender 965, descender −285) that apps clipping at line metrics actually cut against. Some glyphs exceed even those bounds by small amounts and can be clipped by an app that clips exactly at line metrics. When you set line-height or debug clipping, cite which definition you used; "the descender is −220" and "glyphs clip below −285" are different statements about different bounds.

### 2.4 Webfont subsetting pointer (upstream's own pipeline)

Upstream's site subsets its webfonts from the TTFs with fontTools (woff2 flavour, all layout features kept, notdef outline kept, DSIG dropped), splits output into latin / cyrillic / rest (plus an icons subset for Nerd containing only icon codepoints the site actually uses), and emits `unicode-range`, `font-display: swap`, and content-hashed URLs. Its specimen page instead loads the uncut woff2 files with `font-display: block` and one `@font-face` per style (90). Two lessons transfer to any embedding job:

- Subset to what your text uses, but keep the layout features (`calt`, `cv01`–`cv04`) if you want ligatures and alternates; a subset that drops features silently loses them.
- After subsetting, re-run the coverage check (section 2.2) against the subset's `unicode-range` and a rendered sample. A subset proves nothing until the glyphs your text needs survive it.
- Choose `swap` vs `block` display deliberately for the reading context; do not copy either blindly.

### 2.5 Fallback stack

Write the stack so the fallback is a decision, not an accident. For code/UI text a sane shape is: the chosen OpenMono width/weight for the role, then a general monospace fallback, then the generic `monospace`. For symbols OpenMono lacks (Braille, circled letters, some icons), name the Nerd bundle or a symbol-capable fallback explicitly in the stack and accept its width behaviour, or avoid those glyphs. Verify the stack by running `fc-match` (or your platform equivalent) for a codepoint the primary font lacks, and record what it resolves to.

## 3. Evaluating a typeface

Evaluate against rendered evidence in the stack that will ship it. Installation (`fc-match`) proves resolution only; legibility is a rendering claim and needs renders.

### 3.1 What to judge

- X-height relative to cap height (OpenMono claimed 520 against 690): a tall x-height reads clearly at small sizes but tightens ascenders/descenders; judge at your smallest shipped size, not at display size.
- Apertures: how open c, e, a, s, and g stay at small sizes and in light weights. Closed apertures fill in first; check Thin/Light at the sizes you ship.
- Confusable set, rendered side by side: capital I, lowercase l, digit 1, capital O, digit 0, pipe, and the pairs `Il1`, `O0`. Also `x{|}`, `hij`, `0123456789`, and `0Oo`. This is a pass/fail visual check per size; "the font has distinct glyphs" as a docs claim is not evidence.
- Weight and style completeness: every weight and width you plan to use must exist as a real style (remember the Condensed asymmetry: generating `CondensedRegular` proves nothing). Check italic is a true italic style in the matrix, not a synthesised slant you did not ask for.
- Hinting and small-size rendering: render at small pixel sizes (for example 9–16px) in the actual stack (FreeType-based Linux rendering, a browser, another OS text engine — they hint differently). Upstream documents a 1.002 fix where 6/9 terminal corners moved onto cap-height/baseline so FreeType's autohinter snaps them as edges, verified upstream over 90 styles x 9–32px; that is their sweep, not yours. Re-run your own sizes and look at 6/9, round letters, and dotted glyphs.
- Clipping: render tall and deep glyphs (stacked accents, `ĥ`, `Ѽ`-class characters, combining marks) at your line-height and confirm the app is not cutting ink at its line bounds (see the two descender definitions in 2.3).
- Ligature behaviour: render `->`, `==`, `!=`, `<<`, `>>`, `Vec<Vec<u8>>` large and confirm column alignment is preserved and the deny-list still reads as typed.

### 3.2 Specimen QA harness an agent can build

Probe first: `command -v pango-view magick convert fc-list fc-match`. On this machine pango-view and magick are present; PIL and fontTools are not. Do not assume a library; use what `command -v` shows, and say which path you used.

Rendered and viewed during this skill's verification (2026-12-13): `pango-view -q` with the family name, and `magick` with an explicit TTF path, both produced readable PNGs of `Il1O0 x{|}hij 0123456789`. Two traps measured there: `pango-view` without `-q` waits to display and times out headless; ImageMagick `convert -font OpenMono` by family name failed (exit 1) while the explicit path form succeeded. Prefer explicit TTF paths with ImageMagick.

```sh
mkdir -p /tmp/opencode/openmono-qa
timeout 20 pango-view -q --font='OpenMono 24' --text='Il1O0 x{|}hij 0123456789' -o /tmp/opencode/openmono-qa/pango-q.png
timeout 20 magick -font ~/.local/share/fonts/OpenMono-Regular.ttf -pointsize 32 label:'Il1O0 x{|}hij 0123456789' /tmp/opencode/openmono-qa/magick-path.png
```

Harness rules:

- One sample string set, many sizes: confusables, `x{|}hij`, digits, the ligature and deny-list strings, stacked-accent samples in the scripts you ship, and tall/deep glyphs for clipping.
- Render each candidate style at each shipped size; save the PNG plus a small manifest (font file or family/style, size, renderer and command, date) next to it. An unlabelled PNG is not evidence.
- Actually look at the PNGs (read the image back). Record per-glyph verdicts for the confusable set rather than a global "looks fine".
- A single viewed sample is a harness smoke test, not a specimen QA pass. Full QA is the matrix above, in the shipping stack, with verdicts written down. Report exactly which cells of that matrix you rendered and viewed.

## 4. Generating and polishing: honesty bounds

Full type design is a craft pipeline: drawing letterforms, spacing, kerning, feature logic, hinting, and proofing across sizes and renderers, iterated against rendered evidence. OpenMono itself was built as native Iosevka instances driven by a private plan and editor (Punch); the upstream repo at rev `6a91729` contains no `.glyphs`, `.ufo`, `.designspace`, or `.fea` sources — it ships compiled fonts, site, and packaging. A polished OFL repo does not imply editable type sources exist in it.

Hard bounds for an agent:

- Never claim a prompt (yours or the user's enthusiasm) generated a production typeface. Generating outlines with a script, tracing letterforms, or perturbing an existing font's points does not yield a designed, spaced, kerned, hinted, proofed family, and must not be presented as one.
- Never present `fc-match` resolution, a fontconfig charset query, or one rendered PNG as legibility QA. Each proves exactly what section 3 says it proves.
- Never silently substitute a different font, bundle, or renderer and keep the original claim. Name the substitution.

What an agent legitimately can do:

- Evaluate and choose: run section 3's harness on existing open fonts, compare widths/weights/coverage/metrics with definitions cited, and recommend with rendered evidence.
- Tune configuration of an existing font: pick width/weight/slope, set feature flags (ligatures, alternates), set line-height with the metric-definition caveat, and fix the Condensed-Regular naming asymmetry in generators instead of inventing names.
- Subset and embed correctly (section 2.4), carrying the licence and re-verifying coverage after subsetting.
- Build QA and specimen harnesses (section 3.2) and keep their manifests and verdicts as the deliverable.
- Document decisions and known limits in the upstream FONTLOG style: what changed, per glyph or per style, measured how, and what still clips or falls back.
- If the user supplies editable sources for a font they own (for example an Iosevka plan), edit those sources as specified, rebuild with their toolchain, and re-run the harness — and still label the result as a modified existing design proofed by renders, not a new production typeface.

If asked to "make me a font", restate the scope plainly: offer evaluation, configuration, subsetting, and QA harnesses on existing open fonts, or edits to user-supplied editable sources with render proofing. Do not promise an original production typeface.

## 5. Justice pointer (justified prose, not code)

For justified reports, PDFs, and web prose where even colour matters, the companion tool is Justice (`@kitlangton/justice`, upstream v0.4.0, pre-1.0), a Knuth–Plass total-fit paragraph justification engine: every break in a paragraph is chosen together to minimise a paragraph-wide cost (cubic strain, four fitness classes with an adjacency penalty, hyphen penalties, an emergency-stretch second pass), instead of the browser's greedy line-by-line wrapping. Pointer facts only (detail lives in later learnings): the consumer supplies the measurements (measure and render with the same kerning/ligature settings), inputs are horizontal LTR space-delimited prose, and code/monospace text, headings and short lines, CJK, and bidi are out of scope — monospace columns are preserved by OpenMono's cell invariant, not by justification. Because upstream is pre-1.0, pin the version and keep a visual regression sample before depending on it.

## Report what you ran

Close every job that uses this skill with: the exact commands run, their exit codes, and what was actually rendered and viewed. Separate measured evidence (counts, matches, viewed PNGs) from upstream claims (glyph counts, metric definitions, sweep results) from anything not verified. See [NOTICE.md](NOTICE.md) for this port's provenance and unverified list, and [the smoke checklist](../../evals/openmono/smoke-checklist.md) for the runnable checks.