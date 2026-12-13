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

## Honest limits

- Launching OpenCode itself was **not verified** in smoke. Only `bun run check` and CLI `--help` passed. Do not mark a launch/drive-program trial passed on smoke evidence alone.
- Desktop (`launch: "gui"`) and Rune (`launch: "gui-rune"`) surfaces were not verified; they need their own builds. If unavailable, say so and fall back to TUI scripts.
- Catalog reproduce/capture commands need a drive source checkout plus an explicit OpenCode path; they are not bundled with this skill.
