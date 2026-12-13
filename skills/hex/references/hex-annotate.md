# Hex Annotate captures

Upstream skill: hex-annotate from anomalyco/hex. Licence: MIT. Provenance and porting edits are recorded in NOTICE.md beside SKILL.md in this skill directory. This file is a reference for the merged hex skill, not a separately discoverable skill.

Hex's Annotate records someone's screen, their voice, clicks, and red ink, and packs the result into a .hexannotation package (or an older .scrawl bundle). They sent it to show you a problem instead of describing it, so the capture is the bug report. Read it closely before you answer, and do not ask them to explain again what the capture already shows. If something is unclear, look closer with hex annotate zoom first.

Use this reference whenever a message names or attaches a .hexannotation or legacy .scrawl bundle, a capture summary.md, contact-sheet.png, or frames directory, when the user says look at my capture or refers to something they just recorded or drew, or when you need hex annotate to inspect a capture, list its marks, zoom into a moment, or pull frames. It also applies when a message starts with a [hex-annotate …] header, or the older [scrawl …] header from earlier versions.

## The Labs switch

hex annotate inspect, zoom, frames, and skill are behind Labs Agent tools for captures (labs.annotate_agent_tools), off by default. While it is off they refuse and say how to turn it on. Report that switch when refused. Turn it on with hex labs on annotate-agent-tools, or in Settings Labs under Annotate, only when the user asked for the capture reading that needs it or agrees. It writes settings.json, so a running Hex takes it at once.

## Finding hex

command -v hex finds it when it is on PATH. On macOS, if PATH has none, the desktop app bundle provides the same binary, or it can be linked into a user bin directory; treat that as macOS-only platform detail and prefer a hex already on PATH. These four commands work with Hex closed: they read the bundle, decode its video, and write only into its zoom directory.

## Read the bundle first

1. contact-sheet.png shows every keyframe in time order, left to right and top to bottom, each with its number N in a small chip in a corner (the #N in summary.md). Open it, or the individual images in frames/ (frame-03.png is #3), before changing anything: the marks and words only make sense on the images, and an image often shows the problem itself.
2. summary.md names what was recorded, its length, and one line per keyframe: #3 (0:10) [clicked "New tab"] with the narration text. ⚑ marks a moment the person flagged on purpose, and ⟨Name⟩ marks a new screen an app reported.
3. annotation.json (formatVersion 1), or scrawl.json in older bundles, is the full manifest: keyframes, marks with shape and box, events, transcript words with times, the app context, and autocrop. Speech recognition mishears names and code terms, so trust the screen when the two disagree.
4. recording.mp4 or recording.mov, and audio.wav, are the source media. A .media-pending file means the video is still being copied from another machine.

Markers at a glance: red strokes, circles, underlines, and arrows are the person's marks and point at the problem; a ripple is a click, a finger trail a swipe, and a tapering red trail the laser pointer. Coordinates in summary.md are fractions of the captured area from the top left (x 0.51 is just right of centre). When several marks sit on one screen the text numbers them in drawing order (✎①, ✎②, and so on with their times); the image shows only the ink, so use zoom --mark to see which ink is which.

Answer with the moments named the way the summary names them, as in "#3 (0:10)", so the person can find them.

## hex annotate

inspect, zoom, and frames take the bundle as their first argument: a bundle name with its extension optional, a path, or latest (the default) for the newest capture in Hex's annotations folder. skill takes no argument.

```sh
hex annotate inspect <capture>
hex annotate inspect <capture> --marks
hex annotate inspect <capture> --json
hex annotate zoom <capture> --at 0:21
hex annotate zoom <capture> --mark 2
hex annotate zoom <capture> --mark 1 --frame 4
hex annotate frames <capture> --from 0:04 --to 0:06 --fps 4
hex annotate zoom <capture> --at 0:21 --json
hex annotate skill
```

Run hex annotate inspect --help, hex annotate zoom --help, and hex annotate frames --help for the current flags before relying on an option not described here.

### inspect --marks

Lists every mark with its keyframe, the number the summary shows, the time, the shape and what it was drawn on, and the mark id. --marks --json gives the same as JSON, for picking one out yourself. Use it before zoom --mark when the summary numbering is ambiguous.

### zoom

Use zoom when the problem is motion (an animation, a jump, a flicker) or happens between keyframes, or when you cannot tell what a mark points at. It writes a dense contact sheet of frames around the moment into the bundle zoom directory and prints the sheet path, the covered time range with numbered cells, and what was said around that moment. With --mark it prints the mark line first, then the same sheet information.

Open that PNG and look at it before you act on the feedback. The cells are numbered from #1 within the sheet, so they are not keyframe numbers. --span is the seconds the sheet covers (default 2, a quarter of it before the moment and the rest after; for a mark, at least the whole mark, centred), --frames is the number of cells (default 12, at most 48), and --full shows the whole screen instead of the bundle auto-crop. --at takes a time (0:21, 21.5, 21) or a phrase from the narration; --mark takes a mark number from the summary or its id, and --frame says which keyframe the number counts when several have one.

--json prints the same as one JSON object instead: path, from_ms, to_ms, cells (index, time_ms, time), said (empty when nothing was said), and mark (the mark as inspect --marks --json gives it, or null for --at).

### frames

Extracts one plain PNG per frame across a time range, at --fps frames per second (default 4, 1 to 240), into the bundle zoom directory and prints each path. Use it when you need stills at exact times, or when a zoom sheet cells are too small to read. The range must not end before it starts, --to is clamped to the recording length, and one call writes at most 240 frames; narrow the range or lower --fps. Without a video, or over an empty range, it prints the bundle existing keyframe PNGs in frames/ that fall in the range instead. --json prints from_ms, to_ms, fps, and paths, with the range after clamping.

### Leaving the bundle as it is

zoom and frames write only into the bundle zoom directory; repeating a command there replaces the frames it generated. Leave every other file and folder in the bundle alone: Hex manages them, and retention removes the video and audio after a while.

## Where captures go

Hex can route a finished capture toward a destination it can see from the page or app involved. hex annotate route explains that decision without sending anything. It takes a capture, latest by default, or a page URL instead of a capture, and accepts --json.

```sh
hex annotate route latest
hex annotate route --url http://myapp.localhost:1355/board
hex annotate route --url http://myapp.localhost:1355/board --json
```

Read the output top to bottom. URL is the page; Proxy names a local dev proxy route and the app process behind it; Listener is the project folder that process runs in; Rule is a saved routing rule covering the page, if any; Clues, Sessions, and Decision show what was weighed and why. Hex documents the page markers it recognises for naming a destination session; use whatever marker the user host and page actually use, and do not invent one. A *.localhost page can be saved as a port-agnostic rule to a project folder or a session. Plain localhost and loopback IPs never teach a rule: any project can run there. Portless and Nexus put every app behind one proxy port; Hex reads their routes to find the app behind the page, and ignores a stale process. If a capture went to the wrong destination, run hex annotate route latest, fix the page marker or add an always rule, then record again. Routing never rewrites a capture.

## When the CLI is not there

If hex is missing, is an older build without these commands, or the Labs switch cannot be turned on, read the bundle directly: contact-sheet.png, frames/frame-NN.png, summary.md, and the manifest JSON. That covers every keyframe at full size; only zoom and frames add anything, and they need the video. After retention has removed the video and audio, those two commands cannot decode anything, but the sheet, keyframes, and manifest stay.