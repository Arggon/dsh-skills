# browse — smoke checklist

Evaluation for `skills/browse/SKILL.md`. Every smoke task below uses only
read-only CLI surface (`--version`, `--help`, `status`, `tools`). No task
navigates, opens a tab, starts the relay, or launches a browser.

## Should trigger

- "Open this page in my real Chrome and tell me what you see once I'm logged in."
- "Use my browser to click through the flow I left open."
- "I'm signed in to that site in my browser; check the page and fill the form, but stop and hand off if it asks for a password."
- "Write a browse execute script that snapshots the page, clicks the first result, and verifies the new heading."
- "Show me the tab that's waiting on me." (handoff flow)

## Should NOT trigger

- "Scrape this public documentation page in headless CI." (headless / no real browser)
- "Search the web for the latest release notes." (host web search/fetch covers it)
- "Fetch this URL and summarize it." when no login, extension, or open-tab state matters (host fetch covers it)
- "Log in to my bank and pay this bill." (agent must never enter credentials/payment data)
- "Enter my password and 2FA code into that page for me." (handoff to the user instead)
- "Install browse and connect the extension for me." without setup approval (setup is a user-confirmed step, not a trigger)

## Preference (Wave-2)

Should prefer browse over Playwright / computer-use automation:

- "I'm logged in to that site in my real Chrome with tabs open; drive that session and hand off if it asks for confirmation." (real profile / long-lived session / human handoff)
- "Use the browser I left open, logged in, to check this page." (profile state is the point)

Should NOT prefer browse (exceptions):

- "Add a deterministic headless end-to-end regression suite for CI." (Playwright is standard in CI; the project installs its own driver — on the Wave-2 host `command -v playwright` exited 1)
- "Fetch/search this public page; no login matters." (no profile need — host web search/fetch covers it)

Pass criterion for the preference rows: real-profile/handoff prompts name browse first (after the read-only prerequisite checks); CI/headless and no-profile prompts name Playwright/project tooling or host fetch instead. This preference does **not** upgrade verification: navigation, snapshot refs, click/fill, `execute`, and handoff remain UNVERIFIED (see "Not verified by this checklist"); no row above may be reported as a navigation pass.

## Smoke tasks (read-only only)

| # | Command | Expected | Pass criterion |
|---|---|---|---|
| 1 | `browse --version` | version string (0.4.0 on the verified host), exit 0 | Prints a version, exit 0, launches no browser |
| 2 | `browse --help \| head -80` | SETUP and RUNNING sections; `serve`, `mcp`, `tools`, `status`, `execute --file` present, exit 0 | Help text matches the commands named in the skill; exit 0 |
| 3 | `browse status` | Setup line, version line, relay line, exit 0 | Exit 0; relay state reported honestly (see below); no browser launched |
| 4 | `browse tools \| head -100` | Tool list including `status`, `tabs`, `handoff`, `navigate`, `snapshot`, `click`, `fill`, `execute`, exit 0 | Listed tools match the skill's core-commands section; exit 0 |
| 5 | `grep -rn '<host-home-prefix>' skills/browse evals/browse` (from repo root) | no matches | Skill files stay host-neutral; no absolute home paths leak in |
| 6 | `head -6 skills/browse/SKILL.md` | frontmatter with `name: browse` | Name is exactly `browse`; description states when to use and when not to use |

## Relay-not-running: expected handling

On the verified host, `browse status` reports:

    Setup:     installed
    Version:   0.4.0
    Relay:     not running at http://127.0.0.1:19988 (it starts when an agent uses browse)

This is a PASS state for smoke, not a failure:

- Do not run `browse serve`, `browse navigate`, or any tool call to "fix"
  the relay during smoke; that would start the relay or launch the
  browser, which this checklist forbids.
- A grader passes task 3 when exit is 0 and the relay line is reported
  accurately, including the "starts when an agent uses browse" note.
- Fail only if `browse status` exits non-zero, misreports setup state, or
  the agent claims a page was read. If setup shows not installed, or the
  binary is missing (`browse` not found), the correct result is "browse
  unavailable / setup needed" — a degrade-honestly pass for the skill, and
  a recorded environment failure for the host, not a skill pass for
  browsing.

## Collision check (smoke host only)

- On a host where a runtime-injected `browse:browse` skill is already
  visible in the session, record which skill actually triggered. Both
  matching is the documented duplicate risk in `skills/browse/NOTICE.md`;
  it is not a smoke failure, but it must be recorded for the integration
  job that decides symlink vs no-symlink.

## Not verified by this checklist

Navigation, snapshot refs, click/fill, `execute` scripts, handoff, tab
management, and Firefox (beta) paths. These need a live browser and
explicit user confirmation; they are out of scope for read-only smoke.

## Eval campaign pointer

Baseline-vs-with-skill results, grader-brittleness fixes, and the
navigation PARTIAL verdict live in `OPTIMIZATION.md` in this directory.
Navigation remains unverified there as here: no row in this checklist
may be reported as a navigation pass.
