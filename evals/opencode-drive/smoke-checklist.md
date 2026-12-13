# opencode-drive — smoke checklist

Date: 2026-12-13. Port: `skills/opencode-drive/` from `anomalyco/opencode-drive`
(`skills/opencode-drive/SKILL.md`, MIT). Run these by hand or in a scratch
checkout; nothing here installs anything globally.

## Should trigger

- "Drive OpenCode with an Effect program and submit a prompt to an isolated instance."
- "Write a drive.ts that queues a simulated LLM reply, submits a prompt, and screenshots the TUI."
- "Record a before/after demo of this OpenCode UI change with opencode-drive."
- "Start a named headless opencode-drive instance, send it a prompt, then stop it."
- "Check my drive script before starting it: opencode-drive check ./drive.ts."
- "Reproduce catalog state patch-success-lifecycle/permission-prompt."

## Should not trigger

- "Fix this bug in my own OpenCode session / edit this TypeScript file." (ordinary coding in the user's own session)
- "Install or configure OpenCode on this machine." (this skill drives an existing OpenCode; it does not install it)
- "Set up SST / OpenAuth / models.dev / a tunnel / a database gateway." (other Batch-2 tools are catalog-only; not this skill)
- Any drive/launch request when bun is absent and cannot be obtained: the skill should state bun >=1.3.14 on PATH is required and stop, not pretend the `opencode-drive` bin works.

## Prerequisite check (run first)

- [ ] `command -v bun && bun --version` — expect a bun >=1.3.14 path and version on a ready host.
  - At port time (2026-12-13) this was NOTFOUND; wave-2 recheck found /usr/bin/bun 1.4.5, so this host is now ready for the published bin check.
  - Labelled fallback used there: `npx -y bun@1.4.2` on demand. It is a fallback, not an install.
  - Without bun on PATH the npm bin fails: `env: 'bun': No such file or directory`, exit 127. Treat that as a prerequisite failure, honestly reported.
- [ ] `effect@4.0.1` available to drive programs (exact peer dependency).
- [ ] `opencode2` on PATH, or an explicit OpenCode checkout passed via `--dev` / command flag. Drive downloads/pins no OpenCode itself.
- [ ] `ffmpeg` on PATH only if MP4 recording export is needed.

## Real task (the smoke that passed)

Task: in a scratch clone of `anomalyco/opencode-drive`, verify the repo with
`bun run check` (root check: lint + typecheck + catalog tests).

- [ ] Clone to scratch, e.g. `git clone --depth 1 https://github.com/anomalyco/opencode-drive.git /tmp/opencode-drive-check` (use a temp dir you control).
- [ ] If bun is on PATH: `cd /tmp/opencode-drive-check && bun install && bun run check`.
- [ ] If bun is absent (fallback, labelled as such): `npx -y bun@1.4.2 install`, then `npx -y bun@1.4.2 run check`.
- Pass criteria: exit code 0, with `41 pass / 0 fail` in the output (smoke, 2026-12-13).
- Secondary check: CLI help exits 0 and lists subcommands. In `packages/drive`: `bun run src/cli/index.ts --help` (or the npx-bun fallback equivalent). Expect `init script check run start send list prune dir restart stop`.
- Wave-2 published-bin check: `bunx opencode-drive --help` and `bunx opencode-drive --version` exit 0 (v2.5.0), verified 2026-12-13 with bun 1.4.5.

## Wave-1 full run (2026-12-13)

SCRIPTED path PASS (the verified path):

- Source: existing clone `/tmp/opencode/drive-clone` commit `9e7d800801b68e39d5920934d73446bee837e72e` (release 2.5.0), CLI via bun `packages/drive/src/cli/index.ts`; published `bunx` v2.5.0 also passes help/version.
- Isolated OpenCode v2.5.1 (`/usr/bin/opencode`) launched headless as a script-owned server, simulation provider model `simulation/gpt-sim-model`, `OPENCODE_SIMULATE=1` etc., every command with `HOME`/`XDG_*`/`TMPDIR`/`DRIVE_REGISTRY_DIR` under `/tmp/opencode/opencode-drive-full/`.
- Program: `llm.queue` `WAVE1_SIM_OK`, `ui.submit "Say the wave1 marker"`, `waitFor WAVE1_SIM_OK`, screenshot. Command `timeout 120 bun …/cli/index.ts run ./drive.ts` exit 0, output `WAVE1_TURN_OBSERVED`; screenshot `media/run-465e417a-…/generation-0/wave1-result.png` shows prompt, reply `WAVE1_SIM_OK`, `Build · Simulated Model`. Clean settle via `use()` (`opencode.log` SIGTERM shutdown started). Artifacts kept (`keepArtifacts true`) under `tmp/opencode-drive/run-465e417a-…/`.

LIVE start/send/stop PARTIAL/blocked:

- `timeout 60 bun …/cli/index.ts start --name wave1 -- /usr/bin/opencode` exit 1, instance exited before ws ready; root cause measured: live TUI elected managed background service port 49374 already held by host Rune PID 44512 (left untouched, still alive).
- `stop --name wave1` on the scratch registry exit 1 not-found (attempt 1 never ready; attempt 2 already settled). Scripted mode bypasses by design (script-owned server free port + explicit `--server` URL).
- Drive `check` verb: on an `OpenCodeDriver.use` program `check` exits 1 TS2322 (measured Wave-1); `check` is `defineScript`-only, while `run` accepts `use`-programs. The "Check my drive script" trigger above is a `defineScript` check; do not expect `check` to accept a `use` program.
- Cleanup proof: `pgrep` filtered to scratch instance/tmp paths and `/usr/lib/opencode/opencode`: none; ports 36933/44631/45207/36607 none listening; real registry `~/.local/state/opencode-drive/instances` absent. Real `~/.config/opencode` not diffed (isolation via scratch env + absent real registry is the evidence).
- Still unverified: live start/send/stop round-trip; `compatibility: "required"` assertion (success inferred from waitFor+screenshot); clone `bun run check` not rerun in Wave-1 (prior 41 pass/0 fail stands as prior); visible GUI/Desktop modes.

## Honest limits

- Launching OpenCode itself was **not verified** in smoke (port-time scope). Wave-1 above verifies the scripted `run` path only; live start/send/stop remains PARTIAL/blocked. Do not mark a live-instance trial passed on scripted evidence alone.
- Desktop (`launch: "gui"`) and Rune (`launch: "gui-rune"`) surfaces were not verified in smoke or Wave-1 (visible GUI/Desktop modes still unverified); they need their own builds. If unavailable, say so and fall back to TUI scripts.
- Catalog reproduce/capture commands need a drive source checkout plus an explicit OpenCode path; they are not bundled with this skill.
