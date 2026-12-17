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
- **Model selector group.** An additive pi-ai route, `opencode-console`
  ("OpenCode Console"), offers every active Console chat model in the
  composer's model selector beside the official `opencode` and `opencode-go`
  groups, which stay untouched. Models from the `opencode` provider keep
  their IDs; `opencode-go` and `console-*` connection models use
  `<provider>/<model>`, the same convention the official integration uses on
  its mixed-protocol route. The route is seeded from the CLI's last synced
  manifest at boot and replaced by each live Console snapshot.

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

The `opencode-console` route uses the official integration's Console
gateway (`<Console origin>/inference/anthropic`), its isolated
`OPENCODE_CONSOLE_TOKEN` credential, and the `x-opencode-plugin` header (the
official plugin then adds `x-opencode-session`). Registering the route
through the shared `piAiProviders` service means the existing adapter,
credential realm, and request headers serve it; no duplicate adapter is
created. Model updates replace the profile and announce `llm/models-updated`.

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
- **Policies and the new route.** The official plugin evaluates workspace
  provider rules against the request's provider id; that id is now
  `opencode-console` for the additive route, so rules written for
  `opencode`/`opencode-go` do not automatically cover it. Console's
  server-side model access, budgets, and Go limits still apply. This
  workspace has no workspace policies.
- **Free-tier models** are listed like the official routes, but Console
  limits their use outside OpenCode (the live probe returned `429
  FreeUsageLimitError`); paid/Go models work.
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
  `node --test plugins/opencode-console/tests/lib.test.mjs` — 19 tests
  covering credential resolution, model/budget/Go normalization, CSV
  aggregation, snapshot assembly, and the selector route.
- End-to-end: a headless DSH run with a temporary `--patch` overlay setting
  `agent-default-model` to `opencode-console/opencode-go/deepseek-v4.1-flash`
  answered `OK`; its session log records `"provider":"opencode-console"` and
  `"model":"opencode-go/deepseek-v4.1-flash"`. The same model ID returned
  HTTP 200 from Console's Anthropic endpoint with the route's headers.
- Visual selector check in an isolated omabox validation instance (scratch
  `DSH_HOME` and Console data dir, port 3099, box Chromium; the user's
  desktop and profile were not touched): the model selector showed an
  **OpenCode Console** group with all nine active models, and selecting
  DeepSeek V4.1 Flash 1214 Free there moved the checkmark to that group's
  row. Evidence: `docs/evidence/model-selector-console-group.png`.
- Live check against the signed-in workspace (sanitized output; no token or
  email):
  `node plugins/opencode-console/tests/live.mjs`.
- UI evidence captured from the running Web page:
  `docs/evidence/console-panel.png`,
  `docs/evidence/console-panel-models-billing.png`,
  `docs/evidence/composer-chip.png`, and
  `docs/evidence/sidebar-entry.png`; the selector group is in
  `docs/evidence/model-selector-console-group.png`.
- The full Console feature/API research, including the live values and the
  unverified items, is in `docs/RESEARCH.md`.
