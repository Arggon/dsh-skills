---
name: hex
description: "Use this skill for the local Hex voice app via the hex CLI: read meeting transcripts and dictation history, transcribe an audio or video file, manage vocabulary, settings, models, and labs features, drive dictation in the running app, configure personal deterministic transcript transformations, or read an Annotate screen capture (.hexannotation or legacy .scrawl, its summary.md, contact-sheet.png, or frames/). Not for hex editors and not for viewing or editing binary files bytewise: the hex binary verified for this skill is a voice dictation app, not a hex editor, so use a hex editor tool if the host provides one and otherwise say none is available. Not for launching the Hex window or recording dictation, meetings, or captures unless the user asks for that action. Also use for generic readiness, settings-report, or empty-dictation requests about the local speech-to-text dictation tool even when Hex is not named."
---

# Hex

Paths to files bundled with this skill are relative to the directory containing this SKILL.md. The two specialised references live under references/ in this skill directory.

## What Hex is

Hex is a local voice appliance: dictation, meeting transcription without a bot participant, file transcription, screen capture with drawing and narration (Annotate), and a read-only MCP server for meetings. It is not a hex editor. The verified binary identifies itself as local, observable voice recognition, and none of its commands inspect or edit binary files bytewise.

Everything is local. Audio and text stay on this machine unless the user explicitly asks for an exact transfer to another service.

## When to use this skill

- The user asks what was said in a meeting, wants a transcript or notes, or wants past dictations searched.
- The user wants an audio or video file transcribed with the installed Hex model.
- The user wants to teach Hex a name it mishears, or to read, switch, or change vocabulary, settings, models, or labs features.
- The user wants to add or change personal deterministic transcript transformations in the Hex personal commands workspace.
- A message names or attaches a .hexannotation or legacy .scrawl bundle, a capture summary.md, contact-sheet.png, or frames directory, starts with a Hex Annotate or legacy capture header, or the user refers to something they just recorded or drew on screen.

## When not to use this skill

- Viewing, editing, patching, or searching raw bytes in a binary file. That is hex editor work. This hex binary cannot do it; do not present dictation, transcription, or capture commands as a substitute.
- Generic transcription in a setting where the hex CLI is not installed. Say the CLI is unavailable and stop rather than claiming a transcript was produced.
- Opening the Hex window, starting or stopping a dictation, meeting, or capture, changing a setting, deleting data, or installing or upgrading Hex, unless the user asked for that specific action.

## Check what is installed

```sh
command -v hex
hex --version
hex status --json
```

hex status --json names what the running Hex is doing, its version, its selected model, permissions, and OS capabilities. Control commands drive the one running Hex over its owner-only socket and never launch it, except start and restart. Most control commands accept --json for a versioned reply. Exit codes per hex --help: 0 done or nothing to change, 1 refused or failed, 2 usage error, 3 Hex is not running. A read command never launches Hex; do not start the app just to read.

Do not install Hex unless the person asks. If hex is missing from PATH, say so and stop. Platform linking details for the desktop app are outside this skill: on the verification host for this port Hex was already installed as pacman package hex-bin 3.8.1 at /usr/bin/hex, and no install step was run or is instructed here.

Verified at port time, 2026-12-13: hex --version printed hex 3.8.1 with exit 0, and hex status --json exited 0 with app_version 3.8.1 and a running, locally installed transcription model. Re-check live before relying on those values; they are evidence for this port, not a guarantee on another machine.

## Read-only status and settings reports

Use this status-first checklist when a task asks for a readiness or settings report, or for help diagnosing empty dictation. It is read-only: run no start, restart, dictation, or settings-write command to make a read succeed.

1. Identify the CLI first: `command -v hex`, then `hex --version`.
2. Run `hex status --json`. Save the raw output exactly as printed and record its exit code.
3. Run `hex settings list --json` when settings or a diagnosis are asked for. Save the raw output exactly as printed and record its exit code.

Read the status result by exit code and JSON shape:

- Exit 0 with a status payload: report `listener=` from `listener.running` (true or false, verbatim) and `model=` from `model.id`.
- Exit 3 with code `not-running`: report `listener=false` and `model=not-running` (use exactly that token when no model block was observed), quote the exit code, code, and message, and state the boundary plainly: in a sandboxed or isolated HOME/XDG workspace the running Hex socket and user config under the real HOME are hidden, so `not-running` there does not prove the host app is down. Never run `hex start` to fix a read-only report unless the user explicitly asked for that action, and never borrow values from the real HOME to fill the report.

Worked pattern for the isolated case:

```text
listener=false
model=not-running
exit_code=3 code=not-running (Hex is not running); isolated HOME hides the running service, so this does not prove the host listener is down
```

When `hex settings list --json` fails with exit 3, do not stop at "no keys": also run the read-only `hex labs list` and `hex settings --help`, and list the setting KEY NAMES actually seen there (the `(hex settings labs.<name>)` parentheticals in labs output, and example keys such as `dictation_hotkey`), labelled as help-observed key names with live values unavailable. Lab on/off states read in an isolated HOME are defaults, not the user's live states, so report key names only from that fallback and never copy values you did not observe from the settings payload itself.

For an empty-dictation diagnosis, keep the same order — status first, then settings, then the supplied log snippet — and say what the snippet alone does not prove (it cannot confirm the current listener, model, or a root cause). End with a next step such as re-checking status in the user's real non-isolated session and checking microphone input level.

## Route

1. Annotate capture reading: read references/hex-annotate.md in this skill directory first, then follow it. It covers the capture bundle layout, the Labs agent-tools switch, and the hex annotate inspect, zoom, and frames commands.
2. Personal transcript transformations: read references/hex-personal-commands.md in this skill directory first, then follow it. It covers the config workspace, its pure-transformation rules, and hex commands check.
3. Everything else in this skill: meetings, history, file transcription, vocabulary, settings, models, driving dictation, and the MCP server. The workflow below is the merged upstream site skill for Hex, rewritten host-neutrally.

## Core commands

Run hex help or hex <command> --help for details and flags before using a command not listed here.

| Command | Purpose | Needs running Hex |
|---|---|---|
| hex status --json | What the running Hex is doing, version, model, capabilities | No launch; reports state |
| hex start, hex restart, hex quit | Open, reopen, or quit Hex | Acts on the app; only when asked |
| hex dictation toggle, stop, start, cancel | Drive a dictation as the shortcut would; stop can print the transcript | Yes |
| hex paste-last | Paste the last dictation at the current focus | Yes |
| hex typed-text | Run the focused field text through its Output steps | Yes |
| hex transcribe <file> | Transcribe an audio or video file and print the text | No |
| hex meetings list, show, search, chapters | Read and search recorded meetings and transcripts | No, for reading |
| hex meetings record, stop | Record and stop a meeting in the running app | Yes; only when asked |
| hex history | Read retained dictation history; hex history stats summarises it | No, for reading |
| hex vocabulary list, add, remove | Manage names and their sounds-like spellings | Yes |
| hex settings list, get, set, apply | Read and change persisted settings | Yes, for writes |
| hex model list, use, install, import, status | List, switch, install, and import transcription models | Mixed; check subcommand help |
| hex commands init, check | Create or refresh the personal transformations workspace, and load-check its config | No, for check |
| hex labs list, on, off | List Labs features and turn one on or off | Writes settings.json |
| hex annotate start, stop, cancel, toggle, list, show, send, route | Record and route captures in the running app; route sends nothing | Recording needs running Hex |
| hex annotate inspect, zoom, frames, skill | Read an existing capture bundle for an agent | No; behind the Labs agent-tools switch |
| hex mcp | Serve recorded meetings read-only over MCP on stdio | No; never starts Hex |
| hex logs | Print recent log lines | No |
| hex devices | List microphone devices visible through ALSA | No |

## Meetings

Meetings transcription is off until turned on in the app. The read commands work without starting the app and can read a mirrored folder with a meetings directory option on the relevant subcommands.

```sh
hex meetings list --since 7d --json
hex meetings show latest --md
hex meetings show latest --from 12:30 --to 18:00 --md
hex meetings chapters latest --json
hex meetings search release schedule
hex meetings show latest --srt
```

latest is the newest finished meeting. A meeting still recording reports only its transcript so far. Search is stemmed and fuzzy; quote a phrase to require it exactly. Speakers are You for microphone audio and Them for system audio; remote speakers are not separated. Notes are a stored title and at most two sentences; decisions and action items live in the transcript, not the notes. Every read command takes --json for a stable, versioned shape.

## Dictation history

```sh
hex history --since 3d --json
hex history --since 7d --search problems board --json
hex history --app ExampleApp --grep migration --json
hex history stats --since 7d --json
```

History keeps 7 days by default, up to 10,000 entries. It stores text, never audio, unless the user turned on keeping recordings. Do not clear history without an explicit request; clearing is permanent and needs the confirmation flag the CLI requires.

## Transcribe a file

```sh
hex transcribe recording.wav
hex transcribe recording.m4a --json
```

Supported inputs per hex transcribe --help: WAV, M4A, MP4, and MOV with AAC or ALAC audio, CAF, AIFF, MP3, FLAC, Ogg, and WebM with Vorbis or Opus audio, including a video file soundtrack. It works whether or not the app is running, and nothing is pasted, saved to history, or sent anywhere. The upstream site skill states that exit 4 means no speech was heard and nothing is printed; treat an empty failed result as no transcript, not as an empty transcript.

## Vocabulary

Vocabulary is the list of names and terms Hex should spell right, each optionally carrying sounds-like spellings for what a transcript shows when Hex mishears it. These commands go through the running app.

```sh
hex vocabulary list --json
hex vocabulary add ExampleName
hex vocabulary add ExampleName --sounds-like example name,examplename
hex vocabulary remove ExampleName
```

The term is the single positional argument, so quote a term with spaces. Adding a term already listed merges new spellings into it and reports no change when there are none; terms match in any case. To find what to add, read recent history and look for a name or word that comes out wrong the same way more than once; one odd transcript is not a pattern. Say what was added. Do not remove or respell a term the person did not name. Without a running Hex these commands exit 3; start Hex only if the person asks.

## Settings, models, and labs

```sh
hex settings list --json
hex settings get dictation_hotkey
hex labs list
hex model list
```

Settings keys are dotted paths. Read before writing, and never change a setting the person did not name. Managed machines may lock features; a locked setting refuses the write. Model install downloads a model and switches to it, so run it only when asked; use switches only among installed models and never downloads. Labs features such as the Annotate agent-tools switch are settings too: report the switch name and command when a command is refused for being off, and turn it on only when the user asked for the reading task that needs it or agrees.

## MCP server

hex mcp serves recorded meetings read-only over MCP on stdio and never starts Hex. Its tools read meetings, search transcripts, and return transcripts, notes, and chapters. If the user wants an MCP-capable client configured, configure that client with the hex mcp command in whatever form the user client accepts; this skill presents no specific client configuration as required. The server is read-only: it cannot record, edit, delete, or generate anything.

## Driving the app

Only run these when asked; they change the person's machine state or start capturing sound or screen.

```sh
hex start
hex dictation toggle
hex dictation stop --print
hex transcribe recording.wav
hex settings list --json
hex labs list
```

## Rules

- Never upload or copy Hex audio, transcripts, or history to another service unless the person asks for that exact transfer.
- Never delete meetings, clear history, change retention, or change a setting on your own. Meeting deletion moves exported material to Trash with no confirmation prompt, so ask the person first.
- Say when a transcript is machine recognition, and quote the meeting id and time range with any excerpt. Trust the screen over the transcript when the two disagree in a capture.
- A read command never launches Hex. Do not start, restart, or open the window just to read meetings, history, files, or captures.
- For captures, read the bundle before answering, answer with the summary moment names such as #3 (0:10), and leave every bundle file alone except the zoom output the annotate commands write.
- For personal transformations, edit only the config and files it imports; Hex owns its generated guidance and type files in that workspace and rewrites them.
- Degrade honestly: if the CLI, a Labs switch, or the running app is unavailable, say which one, fall back to reading bundle or history files directly where the references allow it, and never claim a dictation, transcript, capture reading, or config check happened when it did not.