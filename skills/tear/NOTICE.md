# NOTICE — tear (port)

| Item | Value |
|---|---|
| This port | `skills/tear/SKILL.md` (this directory) |
| Upstream repository | `anomalyco/tear` — https://github.com/anomalyco/tear |
| Upstream skill path | `skills/tear/SKILL.md` (raw saved at port time as `/tmp/opencode/upstream-batch1/tear/SKILL.md.raw`, 21370 bytes) |
| Upstream version at port time | npm `@anomaly/tear` 0.3.1 (bin `tear`); repo pushedAt 2026-12-13T12:40:08Z per `gh repo view` |
| Licence | MIT (SPDX: `MIT`) — verified via `gh repo view anomalyco/tear` (`licenseInfo.key: mit`) and `gh api repos/anomalyco/tear/license` (`MIT`); full text below, verbatim from the upstream `LICENSE` file |
| Port date | 2026-12-13 |

## Licence (verbatim)

```text
MIT License

Copyright (c) 2026 Anomaly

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

## Porting decisions

- Copied the upstream `skills/tear/SKILL.md` into this repo (`skills/tear/SKILL.md`); the upstream raw file was never edited in place. Upstream triggers, the pass loop, layer choice, property-test and model-test workflows, hosts, concurrency/rounds, planted-bug proof, failure reading and replay, rules and CLI essentials are preserved faithfully.
- Frontmatter rewritten to state when to use **and** when not to use (this repo's format rule): the upstream trigger text is kept, and a not-for clause covers single examples/validation/sequential CRUD better served by the project's own runner, shadow-model re-implementation, and fake Bun-dependent runs.
- Host-neutral edits: added the paths-relative-to-this-SKILL.md note (project paths resolve from the working directory); no absolute home paths, no host-plugin-required routing, and no host skill-install step were introduced. The CLI's `tear skill` output is mentioned only as a way to read the embedded upstream skill, not as an install route for this port.
- Added a Prerequisites section and a verified Install section stating the Bun requirement honestly: TypeScript model/system/host runs through `tear test` need Bun on PATH even in a Node project; the `/bun` property adapter needs Bun too, while Vitest/Jest/node:test property adapters run in the project's runner. Without Bun the skill says unavailable, names the `command -v bun` proof, and offers only honest fallbacks (write and label the lighter layer, or stop and report) — a `doctor` PASS must not be presented as a model run.
- Verified install channel recorded: on-demand `npx -y @anomaly/tear` (0.3.1) for `--version`/`doctor`/`skill` smokes, and `npm i -D @anomaly/tear` (or the project's pnpm/yarn/bun equivalent) inside a user project. No pipe-into-a-shell install is used or instructed.
- Inline comments inside upstream code examples were stripped (repo rule: no comments in generated code); the code itself is otherwise unchanged.
- Excluded, deliberately: the upstream raw directory contained only `SKILL.md.raw` — no sibling scripts or reference files — so there is nothing to copy into `skills/tear/references/`. The book pages and examples the SKILL links to (`web/book/...`, `examples/...`) are external upstream URLs, not bundled; the skill keeps those links. No `tear` binary, package, or test fixture is bundled.
- Degraded honestly in text: where a flow needs Bun (absent on the verification host) or Swift (optional, also absent there), the skill labels it unavailable on those toolchains instead of implying it ran.

## Verification (2026-12-13, re-run at port time)

Evidence: `/tmp/opencode/smoke-batch1.md` (tear section) plus the live re-runs below. Machine: linux/x86_64, node v26.14.0, cargo/rustc 1.100.1, ffmpeg present.

- `command -v bun` -> exit 1, not found (`bunx` also exit 1). Bun is absent from PATH on this host; this is recorded truthfully wherever the port mentions it.
- `timeout 60 npx -y @anomaly/tear --version` -> exit 0, `tear 0.3.1`.
- `timeout 60 npx -y @anomaly/tear doctor` -> exit 0: `PASS tear doctor`, host linux/x86_64, cargo/rustc 1.100.1, node v26.14.0, ffmpeg present, swift not found (optional), and `bun: not found (core; runs TypeScript tests, hosts, systems and property tests)`. That PASS measures core toolchains only.
- `timeout 60 npx -y @anomaly/tear --help` -> exit 0, commands test/export/pin/view/det/pbt/doctor/init/skill, exit codes 0/1/2/3 as documented in the port.
- `timeout 30 npx -y @anomaly/tear skill` -> exit 0, printed the embedded upstream skill with the identical `name: tear` header.
- `gh repo view anomalyco/tear --json nameWithOwner,licenseInfo,url,pushedAt,isArchived` -> exit 0: MIT License, not archived, pushedAt 2026-12-13T12:40:08Z. `gh api repos/anomalyco/tear/license` -> `MIT | MIT License`; LICENSE body fetched raw for the verbatim text above (Copyright (c) 2026 Anomaly).
- Not verified (Bun-gated, see `evals/tear/smoke-checklist.md`): any `tear test` model or system run, any TypeScript host run, and any Bun-adapter property run. No model-test pass is claimed anywhere in this port.

## Wave-2 recheck (2026-12-13)

- bash -lc 'command -v bun; bun --version' -> /usr/bin/bun, 1.4.5, exit 0. npx -y @anomaly/tear doctor -> exit 0 PASS with bun: 1.4.5. bunx @anomaly/tear doctor -> exit 0 PASS with bun: 1.4.5. No tear test model/host/Bun-adapter run was exercised in this recheck.

## Wave-1 full run (2026-12-13)

- Scratch project `/tmp/opencode/tear-full-1` (not committed), `@anomaly/tear` 0.3.1 via local `./node_modules/.bin/tear`. Model test `test/queue.tear.ts` via `host()`/`test()` from `@anomaly/tear/mbt`, `concurrency: 2`, `maxSteps: 12`, named assertions `claimed-once` + `task-count` on observable replies/snapshots only. Target: `TaskService` create/claimNext/list; correct `claimNext` serialized on a promise tail with sync check+mark inside the exclusive callback, unique ids generated in the target.
- Green: `timeout 180 ./node_modules/.bin/tear test test/queue.tear.ts --runs 100 --seed 42` exit 0, `PASS test task-queue — 100/100 passed, 0 failed (1200 steps)`.
- Planted bug (target only: non-atomic read, await x2, mark): same command exit 1, `assert:claimed-once … t0#0 was claimed twice`, shrunk 11 -> 2 steps in 24 trials (create t0, then concurrent [claim w1 | claim w1] both reply t0#0 to w1).
- Replay token (public evidence): `tpbt1_VFBCVAEBKF0RD4F5daICAAADAAAAAQACAAABAwAAAAIBAgABAwA_8lfY`. Replay `timeout 120 ./node_modules/.bin/tear test test/queue.tear.ts --test task-queue --replay <token>` exit 1 reproduced (2 steps); `--twice` identical.
- Fix restored from the correct backup, rerun exit 0 green 100/100. Scratch final state = correct impl at `/tmp/opencode/tear-full-1` (not committed).
- Tuning honesty: an earlier green attempt failed spuriously on duplicate caller-title ids (shrunk 11->2, different token); fixed by target-generated unique ids. The planted-bug failure is distinct.
- Still unverified: property tests (`tpbt2_`), browser/Cloudflare/MySQL/Rust/Swift/Kotlin hosts, replay-against-fixed-code (not run). The port-time and wave-2 doctor records above stand as dated history; this section supersedes their "no model run" wording.

## Wave-2 preference pass (2026-12-13)

- Preference wording added to `SKILL.md` (Preference section): prefer tear model tests over ad-hoc fuzz/concurrency scripts when the bug class is stateful, concurrent, or protocol-shaped (seeded sequences, shrink, exact replay); exceptions are pure-function property tests (`tpbt2_` unverified here — labelled as such), trivial unit asserts/single examples/sequential CRUD (project unit tests), and one-off reproductions already scripted.
- Measured basis cited by reference to the Wave-1 full run above (green 100/100 seed 42 exit 0; planted concurrency bug FAIL shrunk 11 -> 2; replay reproduced exit 1; fix green). The replay token is recorded once in that Wave-1 section and is not duplicated here.
- Cheap proof this pass: `timeout 60 bunx @anomaly/tear doctor` -> exit 0, `PASS tear doctor`, `bun: 1.4.5`. Doctor PASS is toolchain evidence only, not a model run. Scratch `/tmp/opencode/tear-full-1` was absent at this recheck (`ls` no such file), so no model cycle was re-run; the Wave-1 record stands as the dated measurement.
- Still unverified, unchanged: property tests (`tpbt2_`), browser/other hosts, replay-against-fixed-code.