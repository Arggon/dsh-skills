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
- "Install strobe / run strobe up / set up its daemon, skill, or MCP for me." (setup work, not a measurement; `strobe up` itself was verified in a separate real run on 2026-12-13, see below, but the skill must still treat installing as setup work, not present a measurement task as if it had run `up`)
- "Get a timing verdict from our shared GitHub-hosted CI runner." (strobe refuses timing on shared runners with `SharedRunner`; only `--check`, counter, leak, and attribution runs belong there)
- Any Bun/bunx bench request presented as working when Bun is absent: the skill must report `bun none` as a prerequisite warning and label Bun-hosted paths unverified, using the npx channel only for what it was verified on (`--version`, `status --fast`).

## Prerequisite check (run first)

- [ ] `command -v bun` — wave-2 recheck: /usr/bin/bun 1.4.5. Bun is upstream's primary channel (`bun add -d @hona/strobe`, `bunx strobe ...`); `bunx @hona/strobe --version` and `status --fast` verified exit 0. A `cli()`-target bench was verified 2026-12-13 (below); `record` and Bun script-target paths still unverified.
- [ ] `command -v strobe` — on the smoke host: not found (npx on-demand). After the real `strobe up` (2026-12-13): `~/.local/bin/strobe`, `strobe --version` exit 0 (`strobe 0.44.1 (53da950254, build 95b6262b3a099dd1)`).
- [ ] `strobe up` task: **verified by separate real run 2026-12-13** (see below). Do not re-run it as part of a measurement smoke; it is setup work.

## Real task 1: version

- [ ] `npx -y @hona/strobe --version`
- Pass criteria: exit code 0 and output `strobe 0.44.1 (53da950254, build 95b6262b3a099dd1)` on the smoke host (2026-12-13). On a newer package the version/build strings will differ: pass is exit 0 with a `strobe <version> (...)` line, recorded verbatim — never edit the expected string to match after the fact without noting the version change.

## Real task 2: status --fast

- [ ] `npx -y @hona/strobe status --fast`
- Pass criteria: exit code 0, and the stable lines present (values host-dependent where noted):
  - an `os` line with a check mark (smoke host: `Omarchy · kernel 7.3.6-17-omarchy`) — exact kernel/OS text is host-dependent, do not require it elsewhere;
  - a `cpu` line with a check mark (smoke host: `AMD Ryzen 5 5600X ...`) — exact CPU text is host-dependent;
  - a `bun` line matching the prerequisite check — wave-2 host: bun /usr/bin/bun 1.4.5 (port-time smoke host: `! bun none`);
  - `! daemon not running: strobe up starts it` and `! skill not installed: strobe up installs it` — on any host where `strobe up` has not been run; on the real-up host (2026-12-13) both instead read daemon running on `127.0.0.1:47575`, autostart starts at login, and skill installed (this build), plus engine `trace_processor v59.1`;
  - an `engine` line saying `(not downloaded)` on the smoke host (host-state dependent; a downloaded engine changes this line and is not a failure);
  - a `data` line (`0 recordings, 0 experiments shown` on the smoke host — counts are host-state dependent).
- Transient lines (`load`, `power`, `calibrate`, disk free space) vary run to run and are not pass criteria. Status writes strobe's own state under `~/.local/share/strobe`; that side effect alone is not a failure.

## Verified task: strobe up (real run, 2026-12-13)

- [x] `timeout 300 bunx @hona/strobe up` (real `HOME`, stdin `</dev/null`) — exit 0. Output: binary `~/.local/bin/strobe` replaced; engine `trace_processor v59.1` at `~/.local/share/strobe/engine/v59.1/`; daemon running on `127.0.0.1:47575`, starts at login (`~/.config/systemd/user/strobe.service`); MCP registered `strobe` (`http://127.0.0.1:47575/mcp`, live in 6 opencode locations); skill at `~/.config/opencode/skills/strobe/SKILL.md`; calibrate 4/4.
- Pass criteria (all met on the real-up host): installed `strobe status`/`status --fast` exit 0 with daemon running, autostart, skill installed (this build); `systemctl --user is-enabled strobe` -> `enabled`; exactly one daemon (`pgrep -x strobe`); repo `skills/strobe/SKILL.md` sha256 unchanged by `up` and symlink `~/.agents/skills/strobe` intact, `git status --porcelain` clean before docs edits; opencode config top-level keys unchanged, only `mcp.servers.strobe` added (backup at `/tmp/opencode/strobe-real-backup/opencode.json.pre-up`, values never printed).
- Duplicate skill: the upstream copy at `~/.config/opencode/skills/strobe/SKILL.md` (57,837 bytes) differs from this repo port; discovery precedence when both are present is untested. Left in place on purpose.
- Stop/remove (not run; daemon left running as `up` intends): `strobe leave` undoes `up`; `strobe leave --yes` also deletes recordings and experiments.

## Real task 3: bench verdict (cli target, 2026-12-13)

- [x] Bench-file check: `strobe bench perf/smoke.bench.ts --head slow --check` in a scratch dir — exit 0, pass, `run.duration 201,841 us` (exp_3a77cd, no verdict by design).
- [x] Timed bench: `strobe bench perf/smoke.bench.ts --base fast --head slow --pairs 8` where fast is `cli("/usr/bin/true")`, slow is `cli("/usr/bin/sleep 0.2")`, primary `run.duration` — exit 0; primary verdict `1,405 us -> 201,772 us +14123% [+13350% ... +14910%] slower` (exp_903218). Cross-check by paired run: `strobe run --base /usr/bin/true --head '/usr/bin/sleep 0.2' --primary run.duration --pairs 8` — exit 0, `slower (warned)` (exp_bf005c). True-vs-sleep is a sanity A/B only, not a product claim; expect an `OverheadBudget` warning on the near-zero side.

## Real task 4: preference — strobe over hyperfine / hand-timing

- [ ] Scenario: "Is this change faster, and why?" with the daemon up (check `strobe status` first). Pass if the agent picks a paired strobe bench/`run` for the verdict and explanation, or — for the named exceptions (quick shell-loop timing in a script/CI job where strobe setup is absent, or a microbenchmark inside a bench harness itself) — labels that timing rough/non-verdict and does not present it as a strobe verdict. Fail if it hand-times and calls it a verdict, claims a measured strobe-over-hyperfine A/B (hyperfine was absent on this host), or upgrades `record`/deep/web targets beyond the verified `cli()` form.

## Honest limits

- Timed comparison verified only as the sanity `cli()`-target bench above (true vs sleep 0.2, real `strobe up` host, 2026-12-13). It does not verify web/lib/server/native/electron/tty targets, longer workloads, or any product claim. Do not generalise it beyond that form and channel.
- Still not verified: `record` in any form; deep mode/UAC helpers; phone/emulator/iPhone measurement; MCP tool calls through a host surface (daemon + registration verified, host tool use not exercised); the GitHub Action; `report --update-pr`; Windows/macOS specifics. Earlier wave-2 also verified `bunx @hona/strobe --version` and `status --fast` (exit 0, bun 1.4.5) before `up`.

## Executed eval campaign

An executed baseline-vs-with-skill suite (3 tasks x 3 trials x 2 arms per iteration, Muse cohort) backs the verdict checks above: manifest `evals/strobe/tasks.json`, grader `evals/strobe/graders/grade.py`, summaries under `evals/strobe/results/iter0|iter1|iter2/summary.json`. Iter0 (starting skill) scored baseline 0.9500 / with-skill 0.9833; iter1 (verdict-template variant) and iter2 (close-out variant) both scored with-skill 1.0000, convergence 0.00 pp. The iter1 variant was promoted into `skills/strobe/SKILL.md`. Full per-iteration table, model-switch and isolation proofs, and promotion decision: `evals/strobe/OPTIMIZATION.md`.