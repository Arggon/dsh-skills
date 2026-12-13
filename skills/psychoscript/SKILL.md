---
name: psychoscript
description: "Use when embedding the confined, resumable Psychoscript JavaScript runtime as a standalone library (npm psychoscript): build a Runtime.make with Host.fn host functions, run untrusted or model-written code with runtime.execute, and read the {ok,value|error} result. Also for baku psychoscript scripts when the question is the underlying library API rather than ba/Blender. Do not use for running arbitrary host Node code outside the confined runtime (programs get no filesystem, network, process or timers; only host functions you pass in), for Python or Blender scripting itself (that is the baku skill), or for any bun-specific flow on a host without bun."
---

# Psychoscript

Psychoscript is a confined, resumable JavaScript interpreter. Programs compile to bytecode and run on a VM with no ambient access: no filesystem, network, process or timers. The only way a program reaches the outside world is through host functions you give it. This skill covers the standalone library API. Baku agents also write bpy-style Psychoscript scripts with no Python; for driving Blender through `ba`, use the baku skill instead.

## Prerequisites

- **Node >= 24 (verified here).** The verified smoke ran on Node v26.14.0 with npm 11.21.3, date 2026-12-13. Check with `node --version` before claiming a run will work; a Node below 24 does not satisfy the package engines.
- **Bun >= 1.4 (verified here, core round-trip).** Bun 1.4.5 is on PATH (`/usr/bin/bun`). Wave-2 recheck 2026-12-13: `bun add psychoscript@0.20.0` in a scratch project, then `bun smoke.mjs` on the Verified example below, exited 0 with exactly `{"ok":true,"value":[42,[2,3,4]],"metadata":null}`. On a host without bun, say the bun path is unverified there and stop or switch to the Node path.
- **A user project, not a global install.** Install into the project that imports `psychoscript`. Do not assume the package is present; check its manifest or `node_modules` first.

## Install

In your own project directory:

```sh
npm install psychoscript
```

Verified pin for this skill: `psychoscript@0.20.0` (MIT). `npm view psychoscript version engines license` reported version `0.20.0`, engines `{ bun: '>=1.4', node: '>=24' }`, license `MIT` (exit 0, re-checked 2026-12-13). A fresh pin is a new claim: re-run that command and the smoke below before trusting a different version.

## Preference

Prefer psychoscript over `node:vm`, `eval` or `Function` when executing untrusted or agent-generated code that needs confinement: the program gets no ambient filesystem, network, process or timers, and reaches the host only through functions you pass in. Exceptions: a fully trusted local script is simpler in plain bun/node, with no confinement boundary to maintain; suspend, resume, snapshots, sessions and the `psychoscript/effect` entry point are unverified here (docs-only, see below), so a task that needs resumability must smoke that flow first and label it unverified until it passes, not present it as proven.

Evidence labels: the core round-trip (`Runtime.make` / `Host.fn` / `execute`, `{"ok":true,"value":[42,[2,3,4]],"metadata":null}`, exit 0, psychoscript 0.20.0) is measured-prior, dated 2026-12-13, on Node v26.14.0 and Bun 1.4.5. Preference-pass recheck, 2026-12-13: `bun --version` reported 1.4.5, exit 0, only; the scratch smoke at `/tmp/opencode/psychoscript-bun-wave2/smoke.mjs` was absent, so the smoke was not rerun in this pass and the prior dated label above is retained unchanged.

## Verified example

This is the exact program that was run in scratch, with the exact expected output. Run it as `node smoke.mjs` in a project where `npm install psychoscript` has succeeded.

```js
import { Host, Runtime } from "psychoscript"
const runtime = Runtime.make({ globals: () => ({ double: Host.fn(([n]) => Number(n) * 2) }) })
const result = await runtime.execute("return [await double(21), [1, 2, 3].map((x) => x + 1)]")
console.log(JSON.stringify(result))
```

Expected stdout, exactly, exit 0:

```text
{"ok":true,"value":[42,[2,3,4]],"metadata":null}
```

Pass criteria: exit 0 and that single JSON line. Anything else is a failed run, not a variant to explain away.

## API essentials

### Verified by running

- `Runtime.make({ globals })` builds a runtime. `globals` is a function returning the program's globals for a run.
- `Host.fn(fn)` wraps a host function. The wrapper receives the arguments array; the example maps `[n]` to `Number(n) * 2`.
- `runtime.execute(code)` runs a string program and resolves to a result object. On success that shape is `{ ok: true, value, metadata }`, where `value` crosses as `JSON.stringify` would serialize it and `metadata` is the run's host-kept metadata (`null` when none was set).
- The program is strict-mode JavaScript with no ambient I/O. It could only reach `double` because the host passed it in; it has no `fetch`, filesystem, `process` or timers of its own.

### From the upstream README only - not verified here

The following are documented upstream. They were not run for this skill, so label them docs-only in any answer that relies on them and smoke them separately before presenting them as proven.

- **Result shape on failure:** `{ ok: false, error: { kind, message, location?, suggestions? } }`, plus `logs`, `warnings` and `metadata`. A failure `message` reads like Node's uncaught-error print, with the program stack.
- **Abort:** `execute(code, { signal })` and `program.run({ signal })` stop when the signal aborts; host calls see `call.signal` and the run rejects with a `DOMException` named `AbortError`.
- **Host function options:** `Host.fn(f, options)` where `f(args, call)` may return a value or a Promise; `call` carries `key`, `signal` and `suspending()`. `options.type` is `"sync"` (default), `"async"` (the program gets a promise at once; add `idempotent: true` or a per-call predicate if it may run twice across a suspend), or `"sync-thenable"`. Further options documented upstream: `constructible`, `takesFunctions`, `source`, `snapshot: { encode, decode }`, `properties`.
- **Other host helpers:** `Host.getter`, `Host.observe`, `Host.durableFn`, `Host.namespace({ keys, resolve })`, `Host.fail(kind, message, suggestions)`, `Host.missing`, `Host.functionMarker`, and `StreamingResponse`. Plain objects of host functions act as namespaces, and host globals shadow built-ins of the same name.
- **Limits:** `Runtime.make({ limits })` takes `timeoutMs` (none by default), `maxOutputBytes` (none by default) and `maxValueDepth` (default 32). There is no separate memory or step-count limit; upstream advises bounding runs with `timeoutMs`.
- **Translate:** the runtime `translate` option controls program functions/promises inside arguments (`functions` / `promises`), and `arrayBuffers: "preserve"` versus the default `"bytes"`.
- **Compile and warmup:** `runtime.compile(code)`, `Runtime.warmup()`, `Runtime.make({ engine })`, `Runtime.make({ reuse })` and `Runtime.make({ globalObject })` are documented but must be treated as unverified until run.
- **Language surface:** modern strict-mode JavaScript (top-level `await` and `return` included), `import`/`require` only bind host globals, `export` is a syntax error, and there is no `eval`, `Function`, `with`, `Proxy`, `Reflect` or prototype mutation.

## Suspend and resume - UNVERIFIED

Upstream documents `runtime.program(code)` with `run()` and `suspend()`, `toBytes` / `fromBytes`, and `runtime.resume(state).run()`, where an in-flight async host call must be marked `idempotent` or `suspend()` rejects with `SuspendError`. Snapshots are build-pinned and reject with `SnapshotError` on a mismatched build or malformed bytes, and `suspend({ maxBytes })` caps snapshot size. Experimental persistent sessions (`runtime.experimental.session`, `save`, `restore`, `resume`, `trim`, `bindings`, and the pluggable `store`) are also documented upstream.

None of this was run for this skill. Do not present suspend, resume, snapshots or sessions as proven. If a task needs them, write the smallest round-trip program, run it, and only then claim it works.

## Effect entry point - UNVERIFIED

Upstream documents a `psychoscript/effect` entry point exporting the same names over Effect, with `execute`, `program(...).run()`, `suspend()` and `resume(...).run()` as Effects and host functions allowed to return Effects. It was not imported or run here, and the base `psychoscript` API has no dependency on Effect. Label every Effect claim docs-only until a program importing `psychoscript/effect` has been run.

## Limits and honest stops

- No ambient I/O, dynamic code or prototype mutation (see the security model in the README patterns above). If a program needs the filesystem, network or the host process, pass a host function for exactly that narrow operation; do not try to smuggle Node builtins into the program.
- Host arguments and results are copies across the boundary. A host function cannot call a program's callback.
- Bound untrusted runs with `timeoutMs` and treat stored snapshots as code: whoever can edit a snapshot controls the resumed run.
- The Bun core round-trip above is verified here; suspend/resume and `psychoscript/effect` are still unverified here. Browser support (minimum Chrome/Edge, Firefox and Safari versions, secure-context requirement) is likewise README-only. Say so plainly instead of implying coverage.
- If Node is below 24, bun is absent for a bun flow, or `psychoscript` is not installed in the project, say what is missing, point to Install or Prerequisites above, and stop rather than faking a run.