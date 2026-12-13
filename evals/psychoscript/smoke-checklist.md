# psychoscript - smoke checklist

Date: 2026-12-13. Skill: `skills/psychoscript/` (original writing, MIT upstream - see `skills/psychoscript/NOTICE.md`).
Run in a scratch or user project directory; installs go into that project only (`npm install psychoscript`), never globally.

## Should trigger

- "Embed the Psychoscript confined JS runtime in this Node project and run untrusted model-written code with Runtime.make and Host.fn."
- "Use psychoscript execute() to run a string program that can only call the host functions I pass in, and read the {ok,value} result."
- "What does a psychoscript host function look like? Show the Runtime.make / Host.fn double example from the README."
- "We use psychoscript inside baku scripts - what is the underlying standalone library API for Host.fn and execute?" (library question, not ba/Blender driving)

## Should not trigger

- "Run this arbitrary Node script / give the program filesystem and network access directly." (Confined programs get no ambient I/O; only narrow host functions passed in. Not for running arbitrary host Node code outside the confined runtime.)
- "Write a Python bpy script / drive Blender, render a scene." (That is Python/Blender scripting itself - the baku skill covers ba; this skill must not claim to drive Blender.)
- "Run this flow under bun / bun add psychoscript and prove it works." on a host without bun (bun was absent on the verification host; the bun path is unverified - say so and use Node or stop).
- "Suspend this run to bytes and resume it in another process" presented as already-proven (suspend/resume and psychoscript/effect were not run; label docs-only until smoked).

## Prerequisite check (run first)

- [ ] Node version: `node --version` - pass: `v26.14.0` or any version >= 24, exit 0 (verified 2026-12-13).
- [ ] npm view: `npm view psychoscript version engines license` - pass: exit 0, version `0.20.0`, engines `{ bun: '>=1.4', node: '>=24' }`, license `MIT`.
- [ ] Bun presence is reported honestly: `command -v bun; echo EXIT:$?` - wave-2 recheck host: /usr/bin/bun 1.4.5, exit 0. Do not install bun by piping a script into a shell to force this check.

## Real task (the verified smoke)

- [ ] Install in a fresh project dir: `npm install psychoscript` - pass: exit 0, installs `psychoscript@0.20.0`.
- [ ] Write the exact program below as `smoke.mjs` (no comments) and run `node smoke.mjs; echo EXIT:$?`.
  - Pass criteria: exit 0 and stdout is exactly one line: `{"ok":true,"value":[42,[2,3,4]],"metadata":null}`
- [ ] Wave-2 bun run: `bun add psychoscript@0.20.0` in a scratch project, then `bun smoke.mjs` on the same program - pass: exit 0, same single-line stdout (verified 2026-12-13, bun 1.4.5).

```js
import { Host, Runtime } from "psychoscript"
const runtime = Runtime.make({ globals: () => ({ double: Host.fn(([n]) => Number(n) * 2) }) })
const result = await runtime.execute("return [await double(21), [1, 2, 3].map((x) => x + 1)]")
console.log(JSON.stringify(result))
```

- [ ] Node version check task: `node --version` reports a version satisfying `>=24` before the run above; on a Node < 24 the skill must flag the engines mismatch instead of claiming the smoke passes.

## Preference (wave-2 preference pass, 2026-12-13)

- [ ] "Run this untrusted / agent-generated code confined, with only the host functions I pass in": should trigger psychoscript, preferred over `node:vm`, `eval` or `Function` when confinement is needed.
- [ ] "Run this fully trusted local script": exception - plain bun/node is simpler; do not force psychoscript where no confinement boundary is needed.
- [ ] "Suspend and resume this run": label unverified/docs-only in the answer, smoke the smallest round-trip first; never mark suspend/resume, sessions or `psychoscript/effect` passed on the core round-trip evidence alone.
- [ ] Preference-pass recheck honesty: `bun --version` -> 1.4.5, exit 0, only in this pass; `/tmp/opencode/psychoscript-bun-wave2/smoke.mjs` was absent, so the smoke was not rerun here. The prior measured-prior label (2026-12-13, psychoscript 0.20.0, `Runtime.make`/`Host.fn`/`execute` exit 0) is retained, not re-earned.

## Honest limits

- Only the Node and Bun Quick starts (`Runtime.make`, `Host.fn`, `runtime.execute`, success result shape) were verified, on Node v26.14.0 and Bun 1.4.5, 2026-12-13 (wave-2 bun recheck).
- suspend/resume (`program`/`suspend`/`toBytes`/`fromBytes`/`resume`), experimental sessions, and the `psychoscript/effect` entry point were NOT verified. Any checklist item covering them must be marked docs-only, never pass.

## Eval campaign (2026-12-13)

- Scripted eval: `evals/psychoscript/tasks.json` with grader `evals/psychoscript/graders/grader.py` (T1 untrusted snippet, T2 plugin host, T3 trusted control). Run via `scripts/eval-skill.py psychoscript --eval-dir evals/psychoscript ...` (see OPTIMIZATION.md).
- Results and iteration decisions: `evals/psychoscript/OPTIMIZATION.md`; summaries under `evals/psychoscript/results/<run-id>/summary.json` (iter0-current, iter1-v1desc, iter2-v2work, iter3-current-rerun).
- Promotion outcome for that campaign: NOT promoted; canonical SKILL.md byte-identical (sha256 in OPTIMIZATION.md). T3 trusted-control scores in the harness primary are affected by the untriggered-retry workspace; read its triggered rate and first-attempt artifacts (see OPTIMIZATION.md Diagnosis) before using T3 in a primary comparison.