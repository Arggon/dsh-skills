# NOTICE — browse (write-from-verified-docs, Tier C)

| Item | Value |
|---|---|
| This skill | `skills/browse/SKILL.md` (this directory) |
| Upstream repository | `anomalyco/browse` — https://github.com/anomalyco/browse |
| Upstream skill path | none: upstream ships no `SKILL.md`. Its agent guide is `cli/src/agent-guide.ts` |
| Licence | MIT (verified 2026-12-13: `gh repo view anomalyco/browse --json licenseInfo` -> key `mit`, name `MIT License`, exit 0) |
| Written | 2026-12-13, from the upstream agent guide plus the verified local CLI surface. Not a ported file. |
| Smoke evidence | `/tmp/opencode/smoke-batch1.md` (browse section, Job J2, 2026-12-13); raw guide at `/tmp/opencode/upstream-batch1/browse/agent-guide.ts.raw` (3317 bytes) |

## Collision / reconciliation record

This skill reconciles two different things that share the name `browse`:

1. Upstream has no skill file to port. The recursive tree of
   `anomalyco/browse` contains no `SKILL.md`; the guidance lives in
   `cli/src/agent-guide.ts`, whose text is shared between the MCP server's
   initialize instructions and the help output. This skill is distilled
   from that guide plus `browse --help` / `browse tools`. Short upstream
   sentences are paraphrased, not copied wholesale; the upstream licence
   (MIT, above) covers the source material.

2. On the smoke host, a `browse:browse` skill is visible in the session's
   available-skills list, but it is runtime-injected, not a file:
   - `~/.agents/skills/browse`: absent (re-verified 2026-12-13).
   - `~/.config/opencode/skills/browse`: absent (re-verified 2026-12-13).
   - Search for any `SKILL.md` with frontmatter `name: browse` under
     `~/.config/opencode`, `~/.local/share/opencode`, `~/.agents`, and
     `~/.cache/opencode`: no matches (smoke evidence, grep exit 1).
   - The injection source is the local MCP registration in
     `~/.config/opencode/opencode.json` at line 199 (`"browse"`), whose
     command is the locally installed `browse` binary (under
     `~/.local/bin/`) run as `mcp`, with `"pool": true`. Paths are written
     in `~/...` form here so this directory stays free of absolute home
     paths.

Decision:

- `dsh-skills/skills/browse/` is the source-of-truth file skill for other
  hosts. It is written host-neutrally: `browse` on PATH, or an MCP server
  running `browse mcp`, generically.
- On the smoke host, this file skill and the runtime-injected
  `browse:browse` skill may both match the same triggers. That duplicate
  is expected and documented here rather than hidden.
- This job creates no symlink and edits no host config. A later
  integration job must decide symlink vs no-symlink (skipping the symlink
  is the likely choice if the runtime-injected skill already covers this
  host) and must document that decision where the symlink would live.
- Nothing in this job was copied from a local cache or an injected skill;
  the text was written from the upstream agent guide and the verified CLI.

## Verified commands (2026-12-13, re-run for this skill)

- `browse --version` -> `0.4.0`, exit 0.
- `browse --help` -> exit 0, 58 lines: setup commands (`install`,
  `extension`, `firefox`, `disconnect`, `pair`, `set hostname`, `update`,
  `status`, `uninstall`, `version`) and running commands (`serve`,
  `restart`, `mcp`, `tools`, `show`, `<tool>`, `execute --file`).
  Note: the installed 0.4.0 `--help` does not print a separate AGENT GUIDE
  section even though `agent-guide.ts` describes shared help/MCP text, so
  this skill treats the raw guide and the live `--help`/`tools` output as
  two sources and defers to the live CLI for exact options.
- `browse status` -> exit 0: `Setup: installed`, `Version: 0.4.0`,
  `Relay: not running at http://127.0.0.1:19988 (it starts when an agent
  uses browse)`. Relay-not-running is the expected idle state, not a
  failure.
- `browse tools | head -100` -> exit 0, 27 lines listing `status`, `tabs`,
  `handoff`, `demonstrate`, `settings`, `navigate`, `snapshot`, `click`,
  `fill`, `type`, `press`, `select`, `hover`, `drag`, `scroll`, `eval`,
  `wait_for`, `dialog`, `upload`, `emulate`, `webmcp`, `screenshot`,
  `screenshot_diff`, `network`, `console`, `recording`, `execute`.
- `gh repo view anomalyco/browse --json description,licenseInfo,homepageUrl,pushedAt,url,isArchived`
  -> exit 0; MIT, pushed 2026-12-13, not archived.

Not run, by design: `navigate`, `snapshot`, `execute`, `handoff`, `serve`,
`install`, and every other command that would launch the browser, start
the relay, or change setup. The binary on the smoke host is a native
x86-64 ELF (`browse` version 0.4.0); no pipe-to-shell install was run.

## Porting decisions

- Host-neutral: no absolute home paths, no host binary location, no
  host-plugin names presented as required routing. The skill resolves the
  binary as `browse` on PATH / the MCP server command.
- Degrades honestly: missing binary, incomplete setup, or no connected
  browser must be reported as unavailable / setup needed; relay-not-running
  alone is the normal idle state described above.
- Description states when to use and when not to use, including the
  headless, already-covered-by-host-tools, and credentials-entry cases.
- No bundled scripts or references: the skill is prose plus the verified
  CLI surface. No symlink, catalog, or README edit in this job.
- Limitation: browser-driving behaviour (navigation, snapshot refs,
  execute scripts, handoff) is documented from upstream docs, not
  exercised. First real use on a host should run one small, user-confirmed
  page read and verify the inspect-act-verify loop before relying on it.

## Wave-2 preference pass (2026-12-13)

- Preference wording added to `SKILL.md` (Preference section): prefer browse over Playwright or computer-use automation when the task needs the user's real logged-in browser profile, a long-lived session/open tabs, or human handoff; exceptions are deterministic headless regression/end-to-end suites in CI (Playwright standard there, driver installed by the project), tasks with no profile need (host web search/fetch first), and incomplete setup (report unavailable/setup needed).
- Cheap proof this pass: `browse --version` -> `0.4.0`, exit 0; `browse --help | head` pipe exit 0. `command -v playwright` -> exit 1 on this host (browsers cached, no driver) — host fact only, not a skill claim.
- Navigation remains **UNVERIFIED this wave**: no navigate/snapshot/execute/handoff was run, and existing unverified labels are unchanged. This preference is about fit for real-profile work, not evidence navigation ran.
- No `~/.agents/skills/browse` symlink was created (re-checked absent this pass); the repo copy above remains the only file skill edited here.