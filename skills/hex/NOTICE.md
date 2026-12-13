# NOTICE — hex (port)

| Item | Value |
|---|---|
| This port | skills/hex/SKILL.md, skills/hex/references/hex-annotate.md, skills/hex/references/hex-personal-commands.md |
| Upstream repository | anomalyco/hex — https://github.com/anomalyco/hex |
| Upstream licences | MIT, verified 2026-12-13 via gh repo view licenceInfo (MIT License) and the upstream LICENSE file head |
| Port date | 2026-12-13 |
| Verified binary | hex-bin 3.8.1-1 (pacman), /usr/bin/hex, hex --version → hex 3.8.1 |

## Upstream sources merged

| Local raw used at port time | Size | Upstream path in anomalyco/hex (branch dev) | Port destination |
|---|---|---|---|
| SKILL-hex-annotate.md.raw | 9694 B | skills/hex-annotate/SKILL.md | skills/hex/references/hex-annotate.md |
| SKILL-hex-personal-commands.md.raw | 2486 B | skills/hex-personal-commands/SKILL.md | skills/hex/references/hex-personal-commands.md |
| skill-site.md.raw | 6540 B | site/public/skill.md (name: hex) | Merged into skills/hex/SKILL.md |

Upstream file sizes above were re-verified with the GitHub contents API for branch dev on 2026-12-13 and match the local raws byte for byte in size. The raws were read from a scratch evidence directory; no upstream checkout in this repository was edited in place, and no upstream tree was copied into this repository tree.

## Merge justification: one discoverable hex skill

This port ships ONE discoverable skill named hex, not three directories (hex, hex-annotate, hex-personal-commands), for four reasons:

1. One binary, one product surface: all three sources describe the same installed hex CLI and the same running Hex app. Discovery by binary name (hex) matches how a user or agent actually encounters the tool, and a single frontmatter entry avoids three near-identical triggers competing for the same requests.
2. The site skill (name: hex) is already the general entry point and explicitly covers classify-then-drive behaviour: checking the install with hex --version and hex status --json, reading meetings and history, vocabulary, settings, models, file transcription, and the read-only MCP server. The two specialised skills are narrower subsets of that surface that only fire inside sub-workflows (reading an Annotate bundle; editing the personal transformations config). They fit the standard references/ pattern of this repository: main SKILL.md routes, references carry the detail.
3. Shared rules would drift if split: locality (never upload audio or transcripts), never launching Hex just to read, never deleting or clearing data or changing settings unasked, and transcript-is-machine-recognition caveats are stated by the site skill and presupposed by both specialised skills. One skill states them once and both references inherit them; three directories would need the same rules repeated and would diverge on port updates.
4. No capability is lost: both specialised upstreams are substantive (9694 B and 2486 B) and are preserved in full as references with their triggers converted into routing rules in SKILL.md. Nothing was summarised away. The cost of the merge is one extra routing read for capture and config tasks, which the eval checklist in evals/hex/smoke-checklist.md exercises explicitly.

## Licence (verbatim from upstream LICENSE)

```text
MIT License

Copyright (c) 2026 Christopher Langton

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

The two specialised upstreams also carry license: MIT in their own frontmatter; that attribution is retained as a provenance line in each reference file.

## Porting decisions and host-neutral edits

- Correction of the porting premise: the commissioning brief described Hex as a hex editor for viewing and editing binary files. Live evidence contradicts that. hex --help on the verified binary opens with Local, observable voice recognition (Linux beta), and its subcommands are dictation, transcription, meetings, vocabulary, settings, models, personal commands, labs, and Annotate screen capture. SKILL.md therefore states when NOT to use this skill for bytewise binary editing, and routes such requests to a hex editor tool if the host provides one, otherwise to an honest unavailable. Nothing in the three upstreams supports binary editing, and none was invented.
- Site skill merged, not copied as a reference: site/public/skill.md became the body of SKILL.md (check-install, meetings, history, vocabulary, MCP, driving the app, file transcription, rules), because it is the general skill named hex. Its macOS app-bundle symlink paragraph was dropped as platform-specific install detail outside a host-neutral skill; SKILL.md instead says to report a missing binary and stop, and records the verified pacman channel as evidence only, with no install instructions.
- MCP client recipes generalised: the site skill gave per-client configuration snippets for named agent hosts. This port keeps only the host-neutral fact that hex mcp serves read-only meeting tools over stdio and that a user who wants an MCP client configured should configure their own client with that command. No named client configuration is presented as required routing.
- Annotate reference, host-neutralised minimally: Hex capture-session routing to a specific host product, its session-marker meta tag and marker filename, and the upstream skill-installer closing line were generalised or dropped, because host-plugin names must not be baked in as required routing. The verified hex annotate route command, its URL, proxy, listener, rule, clues, sessions, and decision output, the localhost rule limits, and the portless/Nexus proxy facts are preserved. Symbol markers from summary.md (flag, named-screen, numbered-mark glyphs) and the [hex-annotate …] / [scrawl …] headers are preserved verbatim. The macOS-only binary-location note is labelled macOS-only.
- Personal-commands reference, host-neutralised minimally: upstream skill-installer lines for the current and older runtimes and the optional npm-based type-check command were dropped or generalised to a TypeScript compiler if available. The older-runtime behaviour is preserved as an honest stop-and-report rule. The upstream macOS scoping of hex commands check was not carried over: on the verified Linux binary 3.8.1, hex commands --help and hex commands check --help both exist, so this port treats check as available wherever the CLI offers it and tells the reader to confirm with --help.
- Labs switch tension resolved: the Annotate upstream says to turn the agent-tools Labs switch on, while the site skill says never change a setting the person did not name. This port follows the stricter rule: report the switch when refused, and turn it on only when the user asked for the capture reading that needs it or agrees.
- Generated-code rule: trailing shell comments from upstream command blocks were removed in this port; the explanatory text those comments carried is kept in prose or tables. No new code comments were added.
- Product-owned paths kept: ~/.config/hex/… paths are Hex own documented workspace (hex commands --help: Manage the ~/.config/hex personal transformations workspace), not this skill directory and not a host home literal. Skill-internal paths are resolved relative to the directory containing SKILL.md.
- Excluded deliberately: no upstream source code, no docs site, no assets, and no older-runtime skill variant were copied. The older Hex 2.3.1 personal-commands runtime is mentioned only as a stop-and-report condition.
- Degradation stated in SKILL.md: if the CLI is missing, a Labs switch is off, or the app is not running (exit 3), the skill says which, falls back to direct bundle or history reads where the references allow, and never claims an action happened that did not.

## Verification (2026-12-13, this host, no TUI launched)

- hex --version → hex 3.8.1, exit 0.
- hex --help → exit 0; opens Local, observable voice recognition (Linux beta); lists status, start, dictation, transcribe, settings, model, vocabulary, history, meetings, mcp, commands, labs, annotate, logs, devices subcommands; states control exit codes 0, 1, 2, 3.
- hex status --json → exit 0; app_version 3.8.1; selected model installed; window closed at check time. Head-only reads were used for the recorded evidence; the full JSON was seen in the smoke evidence.
- hex annotate --help → exit 0; includes inspect, zoom, frames, skill, route subcommands.
- hex commands --help and hex commands check --help → exit 0 on Linux.
- hex transcribe --help, hex meetings --help, hex history --help, hex vocabulary --help, hex settings --help, hex model --help, hex mcp --help → exit 0 at port time.
- pacman -Q hex-bin → hex-bin 3.8.1-1; command -v hex → /usr/bin/hex. Hex was already installed; no installation was run for this port and none is instructed in the skill.
- gh repo view anomalyco/hex → licenseInfo MIT License; upstream LICENSE head: MIT License, Copyright (c) 2026 Christopher Langton.

No interactive Hex window, dictation, meeting recording, or capture recording was launched for this port. Capture-bundle reading, personal-command editing, and file transcription were not exercised end to end; see evals/hex/smoke-checklist.md for the remaining checks.