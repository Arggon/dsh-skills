# OpenCode Console usage

A companion plugin for the official `@opencode/console` integration. The
official plugin (installed by `npx @opencode/console setup deepseek-harness`)
already owns the Console sign-in, replaces DSH's model routes with the
workspace's active models, enforces workspace policies, and loads the
workspace's MCP servers, skills, and instructions. This plugin reads the same
sign-in and adds the part that integration does not show:

- **Composer indicator.** A compact button beside the composer's left
  controls shows the highest OpenCode Go usage meter (or 7-day spend when Go
  is not subscribed); when Console is signed out or unreachable it shows
  `Console —` instead of disappearing. Clicking it opens the Console panel.
- **OpenCode Console panel.** A sidebar entry and main panel show the
  workspace's active chat models per provider, live Go usage meters
  (rolling, weekly, monthly), budget policies, and usage spend for the last
  7 and 30 days. A failed refresh keeps the last snapshot visible with its
  error and time; sources that are denied or unreachable are named in their
  card rather than shown as empty.
- **Open Console.** Links to the workspace's Activity page, where Console
  Billing shows the prepaid credit balance.

## Data sources

All requests use the existing Console sign-in: `OPENCODE_API_KEY` when set,
otherwise `~/.local/share/opencode-console/credential.json` (or the
`XDG_DATA_HOME` equivalent) written by the Console CLI. The plugin never
writes the token into DSH configuration and never returns it to the browser;
only the normalized snapshot crosses the Host Remote. An OAuth token near
expiry is refreshed by invoking the installed Console CLI (`token --json`),
so the CLI keeps ownership of the single-use refresh token and its
cross-process lock.

| Data | Source | Notes |
| --- | --- | --- |
| Workspace and role | `GET /api/v2/me` | Same session endpoint Console uses |
| Active models | `GET /api/v1/models` | Already filtered by the workspace; the panel lists tool-capable chat models and counts the rest |
| Go usage | `GET /zen/go/v1/usage` | Rolling, weekly, and monthly percent used; 403 means no Go subscription |
| Budgets | `GET /api/policies/current-budgets` | Spent versus limit per policy; 403 is treated as none |
| Usage spend | `GET /api/v2/usage/export?range=7d` and `30d` | CSV aggregated to totals, daily spend, and top models; 403 is treated as unavailable |

The snapshot is cached in the Host for the configured interval (default 60
seconds) and the panel refreshes on the same cadence.

## Limits

- **Prepaid credit balance is not an API value.** The public Console API
  (v1 and v2), the OpenAPI document, and the endpoints OpenCode itself uses
  expose budgets and Go meters but no prepaid balance. The panel shows those
  real values and links to Console Billing for the balance.
- **Budgets and usage export require an owner/admin session or a suitable
  key.** A member's key can list models but gets 403 for budgets and the
  export; the panel simply omits those cards and keeps the rest.
- **The official plugin remains required** for the Console sign-in at
  runtime (its credentials service answers `OPENCODE_CONSOLE_TOKEN`) and for
  policy enforcement, MCP, skills, instructions, and watches.
- The plugin runs no timers in the Host beyond the request cache; the panel
  and the composer chip poll only while mounted and clear their interval on
  unmount.

## Install

Install this directory as a bundle in DSH:

- Agent tool: `plugin_manager` `install_bundle` with the absolute path
  `<this-repo>/plugins/opencode-console`.
- GUI: **Plugins** → **Add plugin** → local directory
  `<this-repo>/plugins/opencode-console`.

The bundle row is `opencode-console-panel`; its refresh interval can be set
in the plugin's configuration (`refreshIntervalMs`, clamped to 5–600
seconds).

## Verification

- Unit tests (fake Console, no network):
  `node --test plugins/opencode-console/tests/lib.test.mjs` — 17 tests
  covering credential resolution, model/budget/Go normalization, CSV
  aggregation, and snapshot assembly.
- Live check against the signed-in workspace (sanitized output; no token or
  email):
  `node plugins/opencode-console/tests/live.mjs`.
- UI evidence captured from the running Web page:
  `docs/evidence/console-panel.png`,
  `docs/evidence/console-panel-models-billing.png`,
  `docs/evidence/composer-chip.png`, and
  `docs/evidence/sidebar-entry.png`.
- The full Console feature/API research, including the live values and the
  unverified items, is in `docs/RESEARCH.md`.
