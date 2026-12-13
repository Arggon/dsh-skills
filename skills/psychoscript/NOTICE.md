# NOTICE - psychoscript

Original writing for this repo. No upstream SKILL.md was ported: a GitHub code search on 2026-12-13 for `filename:SKILL.md` in `anomalyco/psychoscript` returned total_count 0, and the batch-4 smoke evidence (`smoke-batch4.md`, psychoscript section) records no upstream skill file. The text in `SKILL.md` was written from the upstream README and the live-verified smoke run listed below, not copied from an upstream skill.

## Upstream source

| Item | Value |
|---|---|
| Repository | https://github.com/anomalyco/psychoscript |
| Package | npm `psychoscript` |
| Version verified | 0.20.0 |
| Licence | MIT (see below) |
| Homepage (package metadata) | https://psychoscript.com |

## Licence - verified finding

- `npm view psychoscript version engines license` exit 0 on 2026-12-13 reported: version `0.20.0`, engines `{ bun: '>=1.4', node: '>=24' }`, license `MIT`.
- `gh api repos/anomalyco/psychoscript` on 2026-12-13 reported licence SPDX `MIT`, not archived, pushed 2026-12-13T00:21:42Z.
- The installed package manifest in scratch likewise reported `"license": "MIT"`, `"version": "0.20.0"`, engines node `>=24` and bun `>=1.4`.

This skill is original prose and a minimal usage example written for this repo. It does not vendor upstream code. Anyone redistributing upstream Psychoscript code itself must follow the upstream MIT licence.

## Verification actually run

Date: 2026-12-13. Scratch only; nothing was installed globally and no files were added to this repo by the smoke job.

- `npm view psychoscript version engines license` - exit 0: version `0.20.0`, engines `{ bun: '>=1.4', node: '>=24' }`, license `MIT`.
- In scratch: `npm init -y` exit 0, then `npm install psychoscript` exit 0 (added 2 pkgs, 0 vulns per the batch-4 smoke record).
- `node --version` - `v26.14.0` (satisfies `node >=24`). `npm --version` - `11.21.3`.
- `command -v bun` - exit 1 (NOT FOUND). The bun path is therefore unverified on this host.
- `node smoke.mjs` (the README Quick start program reproduced in SKILL.md) - exit 0, stdout exactly: `{"ok":true,"value":[42,[2,3,4]],"metadata":null}`. Re-run for this port on 2026-12-13 with the same exit code and output.

## Not verified

- Any bun-specific flow (`bun add psychoscript`, running under Bun, Bun/JSC engine behaviour, `Runtime.warmup` on Bun).
- Suspend and resume: `runtime.program`, `suspend()`, `toBytes` / `fromBytes`, `runtime.resume`, snapshot errors, and the experimental persistent sessions.
- The `psychoscript/effect` entry point and any Effect-based host functions.
- Abort signals, limits enforcement, `Host.namespace`, `Host.getter`, `Host.observe`, `Host.durableFn`, `StreamingResponse`, `runtime.compile`, and browser support. These are documented in the upstream README only and are labelled as such in SKILL.md.

## Porting decisions

- New Tier C/D skill from live-verified evidence only; paths in SKILL.md are relative to the skill directory or to the user's own project, never host-specific absolute paths.
- Only the Quick start program (`Runtime.make` + `Host.fn` double + `runtime.execute`) is presented as verified. Everything else sourced from the README is explicitly labelled docs-only.
- Baku note: Baku agents write bpy-style Psychoscript scripts, but driving Blender through `ba` belongs to the baku skill. This skill covers only the standalone library API.

## Wave-2 recheck (2026-12-13)

- Bun 1.4.5 on PATH (/usr/bin/bun). Scratch project: bun add psychoscript@0.20.0 -> exit 0; bun smoke.mjs on the SKILL.md verified example -> exit 0, stdout exactly {"ok":true,"value":[42,[2,3,4]],"metadata":null}. Suspend/resume and psychoscript/effect remain unverified.

## Wave-2 preference pass (2026-12-13)

- Preference added to SKILL.md: prefer psychoscript over `node:vm`, `eval` or `Function` when executing untrusted or agent-generated code that needs confinement. Exceptions: fully trusted local scripts (plain bun/node is simpler); suspend/resume flows (unverified here - label docs-only and smoke first).
- Preference-pass recheck in this pass: `bun --version` -> 1.4.5, exit 0, only. The scratch smoke at `/tmp/opencode/psychoscript-bun-wave2/smoke.mjs` was absent (`ls` exit 2, no `smoke.mjs` found under `/tmp/opencode` to depth 3), so the smoke was not rerun here; the prior measured label above (2026-12-13, psychoscript 0.20.0, exit 0, `{"ok":true,"value":[42,[2,3,4]],"metadata":null}`) is retained unchanged.
- Suspend/resume, snapshots, experimental sessions and `psychoscript/effect` remain unverified. No licence change: MIT, as verified above.