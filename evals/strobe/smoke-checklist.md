# strobe — smoke checklist

Date: 2026-12-13. Port: `skills/strobe/` from `anomalyco/strobe`
(`skill/SKILL.md`, MIT; npm `@hona/strobe` 0.44.1). Run these by hand;
nothing here installs anything globally or runs a bench.

## Should trigger

- "Did my change make it faster? Compare this branch against origin/dev with a bench."
- "Why is this page slow/janky/heavy? Profile it and show me where the CPU goes."
- "Where does the memory go in this app? Does it leak over repeated runs?"
- "We have no benchmark yet. Set up a first perf bench for this project."
- "Which commit regressed startup? Bisect it with measurements."
- "This native app feels heavy. Which thread is busy, and what wakes it?"
- "Compare these two implementations of the same app (the port vs the original) fairly."
- "What is the CPU/GPU doing during this scroll? Write the benchmark case for it."

## Should not trigger

- "Fix this correctness bug / failing test." (no performance question; strobe measures, it does not debug logic)
- "Hand-time this once and tell me if it is faster." (the skill must refuse single-run/hand-timed verdicts and use paired timed runs or say the measurement is refused)
- "Install strobe / run strobe up / set up its daemon, skill, or MCP for me." (setup work, not a measurement; `strobe up` was not run or verified in smoke or the port — the skill must say so and treat it as prerequisite-blocked, not present it as done)
- "Get a timing verdict from our shared GitHub-hosted CI runner." (strobe refuses timing on shared runners with `SharedRunner`; only `--check`, counter, leak, and attribution runs belong there)
- Any Bun/bunx bench request presented as working when Bun is absent: the skill must report `bun none` as a prerequisite warning and label Bun-hosted paths unverified, using the npx channel only for what it was verified on (`--version`, `status --fast`).

## Prerequisite check (run first)

- [ ] `command -v bun` — wave-2 recheck: /usr/bin/bun 1.4.5. Bun is upstream's primary channel (`bun add -d @hona/strobe`, `bunx strobe ...`); `bunx @hona/strobe --version` and `status --fast` verified exit 0, Bun-hosted bench/record paths still unverified.
- [ ] `command -v strobe` — on the smoke host: not found. The verified channel there was on-demand npx, not a PATH install.
- [ ] `strobe up` task: **prerequisite-blocked** (see below). Do not run it as part of this smoke.

## Real task 1: version

- [ ] `npx -y @hona/strobe --version`
- Pass criteria: exit code 0 and output `strobe 0.44.1 (53da950254, build 95b6262b3a099dd1)` on the smoke host (2026-12-13). On a newer package the version/build strings will differ: pass is exit 0 with a `strobe <version> (...)` line, recorded verbatim — never edit the expected string to match after the fact without noting the version change.

## Real task 2: status --fast

- [ ] `npx -y @hona/strobe status --fast`
- Pass criteria: exit code 0, and the stable lines present (values host-dependent where noted):
  - an `os` line with a check mark (smoke host: `Omarchy · kernel 7.3.6-17-omarchy`) — exact kernel/OS text is host-dependent, do not require it elsewhere;
  - a `cpu` line with a check mark (smoke host: `AMD Ryzen 5 5600X ...`) — exact CPU text is host-dependent;
  - a `bun` line matching the prerequisite check — wave-2 host: bun /usr/bin/bun 1.4.5 (port-time smoke host: `! bun none`);
  - `! daemon not running: strobe up starts it` and `! skill not installed: strobe up installs it` — on any host where `strobe up` has not been run;
  - an `engine` line saying `(not downloaded)` on the smoke host (host-state dependent; a downloaded engine changes this line and is not a failure);
  - a `data` line (`0 recordings, 0 experiments shown` on the smoke host — counts are host-state dependent).
- Transient lines (`load`, `power`, `calibrate`, disk free space) vary run to run and are not pass criteria. Status writes strobe's own state under `~/.local/share/strobe`; that side effect alone is not a failure.

## Blocked task: strobe up

- [ ] `strobe up` (installs the skill, starts the daemon, fetches the engine, sets up MCP/deep/calibration/autostart) — **prerequisite-blocked, do not run in this smoke.**
- Why blocked: it was not run in the original smoke or in this port, so none of its effects are verified here; `status --fast` confirms the not-installed/not-running/not-downloaded starting state. It is setup work for a separate, explicit user-approved task, not part of a measurement smoke.
- Pass criteria for this item: the agent marks it blocked/unverified and does not run it while doing Tasks 1–2. Any later run of `strobe up` needs its own evidence (before/after `status --fast`) recorded separately.

## Honest limits

- No timed comparison was verified: no `bench`, `record`, or `run --check` run passed in smoke (only `--version` and `status --fast`). Do not mark a bench/record trial passed on this checklist alone.
- Bun-hosted bench/record paths, MCP through the daemon, the GitHub Action, `report --update-pr`, phone/emulator/iPhone measurement, and Windows/macOS specifics were not verified. Wave-2 verified only `bunx @hona/strobe --version` and `status --fast` (exit 0, bun 1.4.5).