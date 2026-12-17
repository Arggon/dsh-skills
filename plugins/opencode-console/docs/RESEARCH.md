# OpenCode Console in DeepSeek Harness

Research done 2026-12-17 against the OpenCode Console documentation
(`anomalyco/opencode` → `services/site/src/docs/content/console`), the public
API discovery (`https://opencode.ai/console/api/v2`, its `llms.txt` and
`openapi.json`), `@opencode/console` 0.1.18 (published npm package and its
`opencode-console-cli` source), the OpenCode client source (`dev`
`61ec90d9`), and live read-only probes with the workspace sign-in already
stored on this machine. This document records what Console offers, what DSH
already gets from the official integration, what is missing, and what this
plugin adds.

## What OpenCode Console offers

| Surface | What it provides | How a harness consumes it |
| --- | --- | --- |
| Workspaces | Team workspaces, shared access, a Personal workspace for every account | OAuth sign-in with an `orgID` and the `x-org-id` header; API keys are workspace-scoped |
| Members, roles, tags, invitations | People management, budgets by member/tag, role changes | Console API v2 management (personal/service-account keys); not needed in DSH UI |
| Inference | OpenCode Models (pay-as-you-go paid models plus free ones), connected providers (`console-<slug>`) | `GET /api/v1/models` returns the active providers and models; inference at `/inference/...` (OpenAI Chat/Responses, Anthropic Messages, Gemini) |
| Go, Go Plus, Go Teams | Monthly Go subscriptions with rolling, weekly, and monthly allowances | `opencode-go` provider and `/inference/go`; usage meters at `/zen/go/v1/usage` |
| Budgets and policies | Monthly spend limits (server-enforced `429`) and Provider/Tools rules | Budgets: `GET /api/policies/current-budgets`. Policies: delivered in `GET /api/v2/config`, evaluated locally by each harness |
| Usage tracking | Activity by day, member, provider, model; CSV export | `GET /api/v2/usage/export?range=7d|30d|90d` (owner/admin + `usage:read`; members get `403`) |
| Billing | Prepaid credits, auto-recharge, invoices, Go renewal, payment methods | Console web UI only; no verified API returns the prepaid balance |
| Web search | Hosted search through the workspace gateway | `POST /api/websearch` (OpenCode provider) |
| MCP servers, skills, instructions, agents | Workspace-managed runtime configuration | `GET /api/v2/config`, `/api/v2/instructions`, `/api/v2/skills` |
| Event watches | Slack threads, GitHub PRs/issues/commits/Actions, MCP server events wake a session | `/api/event-watches*` REST and WebSocket |
| Artifacts | Share folders and web apps through the workspace | Console CLI `artifact ...`, `/api/artifacts*` |
| Harnesses | One-command setup for Claude Code, Codex, Hermes, OpenClaw, Pi, Raycast, and DeepSeek Harness; manual API key + base URL; Console MCP | Console CLI, API keys, or `https://opencode.ai/console/mcp` (OAuth with dynamic client registration) |
| SSO and SCIM | SSO enforcement, SCIM provisioning | Console administration; harnesses only inherit the resulting sign-in rules |

The documented Console intro lists workspaces, inference, providers, usage
tracking and budgets, policies, web search, harnesses, and Go as the product
surfaces.

## Authentication

- **Personal API key** (`oc_sk_...`): any member, acts as that member, one
  workspace, `Models only` by default. Owners/admins choose `Models only`,
  `Read only`, `Full access`, or `Custom`.
- **Service account key**: created by an owner/admin, acts as the service
  account, same permission model.
- **OAuth device sign-in** (what the Console CLI uses): client id
  `opencode-console-cli`; `POST /auth/device/code`, poll
  `/auth/device/token`, refresh with the same endpoint. Requests carry
  `Authorization: Bearer <access>` and, for OAuth, `x-org-id`. The stored
  credential is `~/.local/share/opencode-console/credential.json`
  (`$XDG_DATA_HOME` respected), mode `0600`.
- Sign-in can be overridden with `OPENCODE_API_KEY` and
  `OPENCODE_CONSOLE_SERVER`.

## API endpoints relevant to a harness

| Endpoint | Auth | Verified live |
| --- | --- | --- |
| `GET /console/api/v2/me` | Any member session/key | 200; workspace, credential kind, role |
| `GET /console/api/v1/models` | Any member session/key; service/custom need `models:read` | 200; the workspace's active providers (`opencode`, `opencode-go`, `console-<slug>`) and models with `limit`, `cost`, `capabilities`, `modalities`, `api` |
| `GET /console/api/v2/config` | Session/key | 200; `providers` with workspace-disabled models |
| `GET /console/api/policies/current-budgets` | Owner/admin session/key | 200 array; `[]` for this workspace. Used by OpenCode itself, not in the public API docs |
| `GET <origin>/zen/go/v1/usage` | Go-covered session/key + `x-opencode-org-id` | 200 `{usage:{rolling,weekly,monthly:{status,percent,resetsAt}}}`. Also used by OpenCode itself |
| `GET /console/api/v2/usage/export?range=7d|30d|90d` | Owner/admin + `usage:read` | 200 CSV with per-day/member/provider/model cost and tokens |
| `GET /console/api/v2/instructions`, `/api/v2/skills(...)` | Session/key | Used by the CLI; consumed by the official DSH plugin |
| `GET /console/api/v2/stats` | Session/key | 200 `{otlpLogsUrl, headers}`: telemetry routing only, not usage or credits |

Discovery is public and needs no key: `GET /console/api/v2` (endpoint index),
`/console/api/v2/llms.txt`, and `/console/api/v2/openapi.json` (18 paths, 24
operations at the time of research).

## What DSH gets today

- **Base DSH (`dsh-llm-pi-ai`)**: a static vendored pi-ai catalog with
  providers `opencode` and `opencode-go`, API-key auth only
  (`OPENCODE_API_KEY`), no workspace model list, no custom connections, no
  budgets, no Go meters, and no usage UI. It is what the user saw before the
  Console CLI setup.
- **Official Console CLI plugin** (`@opencode/console` 0.1.18,
  `dsh-plugin.js`, installed by `npx @opencode/console setup
  deepseek-harness` into `~/.dsh/cordis.patch.yml`):
  - adds the `opencode-console` row and `agent-loop` injection;
  - replaces `llm-pi-ai` providers with the workspace's active chat models
    (`opencode`, `opencode-go`, connected providers), the workspace default
    model, `OPENCODE_CONSOLE_TOKEN` isolation, and the
    `x-opencode-plugin` header;
  - enforces tool/provider/skill policies on `tools/pre-execute`,
    `tools.guard`, `llm/stream`, and `agent/pre-step`;
  - adds the workspace `x-opencode-session` header on requests;
  - provides the workspace instructions as a system-prompt section, MCP
    server rows, downloaded skills, and event watches;
  - syncs workspace config every 60 seconds and refetches models / rewrites
    the home patch when the workspace `providers` hash or the CLI version
    changes (DSH HMR recomposes the running host).
  - declares no per-model `reasoningEfforts` on its route profiles (the
    manifest routes carry id, name, capacity, and input only), so DSH shows
    no Effort row for those models.

Live check: the `opencode-console` row is active in the running DSH, its
`console_watch_*` tools are present, and the effective model routes are the
workspace's (3 `opencode` chat models + 6 `opencode-go` chat models).

## What is missing

- **No usage surface in DSH.** The official plugin never calls
  `/api/policies/current-budgets` or `/zen/go/v1/usage`, and writes no
  budgets/Go/spend data into DSH. `/api/v2/stats` is only OTLP telemetry.
- **No prepaid credit balance API.** The public v1/v2 API, its OpenAPI
  document, and the endpoints OpenCode itself uses expose budgets and Go
  meters but not the prepaid balance. The Docs describe the balance only in
  the Console web UI (owners/admins). The plugin shows the real budget, Go,
  and usage values and links to Console Billing for the balance.
- **Active-model changes follow the workspace `providers` hash.** In normal
  workspace edits (enable/disable a model, add a connection) that hash
  changes and the official plugin refreshes. A model-list refresh that does
  not change `providers` is not fetched until the next change.
- **No per-model effort metadata.** `/api/v1/models` reports each model's
  `capabilities.reasoning.effort`, but the official route profiles omit it,
  so DSH offers no effort choice for Console models.

## What this plugin adds

`@local/dsh-opencode-console` is a companion bundle, not a replacement for the
official plugin. It reads the same sign-in and Console API:

- Host (`index.js` + `lib.js`): resolves the credential
  (`OPENCODE_API_KEY`, otherwise the CLI's stored OAuth session, refreshing
  through the CLI's `token --json` when near expiry); fetches `/api/v2/me`,
  `/api/v1/models`, `/api/policies/current-budgets`, `/zen/go/v1/usage`, and
  `/api/v2/usage/export` (7d and 30d) in parallel; normalizes them to a JSON
  snapshot (active models per provider, Go meters, budgets, spend totals,
  daily spend, top models); caches it for the configured interval (default
  60s); and exposes `snapshot()` and `refresh()` through a Host Remote
  (`opencodeConsoleUsage`). Tokens never leave the Host and are never written
  to DSH config.
- Web client (`client.js`): registers an **OpenCode Console** entry in
  `sidebar.panellist` and a panel in `main`; renders the panel with only
  `--dsw-alias-*` theme tokens; adds a compact **Go N%** (the highest of
  the rolling/weekly/monthly meters, or a 7-day spend) chip in
  `conversation.input.left` beside the composer controls. Clicking the chip
  opens the panel. English and Spanish dictionaries are registered through
  the Client locale service. No Host page or iframe is used.
- **Model selector route.** The Host also registers an additive pi-ai route
  `opencode-console` ("OpenCode Console") through `ctx.piAiProviders`, with
  every active Console chat model: `opencode` models keep raw IDs,
  `opencode-go`/`console-*` models use `<provider>/<model>`. It uses
  `<Console origin>/inference/anthropic`, `apiKeyEnv: OPENCODE_CONSOLE_TOKEN`
  and the `x-opencode-plugin` header (so the official plugin resolves the
  isolated credential and adds `x-opencode-session`). It is seeded from the
  CLI's `deepseek-harness.json` manifest at boot and replaced by each live
  snapshot, announcing `llm/models-updated`. The official `opencode` and
  `opencode-go` routes are not touched.
- **Per-model thinking effort.** Console's `capabilities.reasoning.effort`
  lists each model's levels (deepseek-v4.1-flash: low/high/max; hy4-flash:
  none/high; muse-ember: minimal/low/medium/high/xhigh/max; flint: none).
  The route turns them into pi-ai `reasoningEfforts` (Console `none` → DSH
  `off: null`; the other names stay), and sets
  `compat.forceAdaptiveThinking: true`, which makes pi-ai's Anthropic
  provider send `thinking: {type: adaptive}` plus `output_config.effort` on
  the Console gateway. The composer's model menu therefore shows an
  **Effort** row with only that model's levels; the panel prints the detected
  list. The effort map persists at
  `<Console data root>/dsh-opencode-console-route.json` so the boot-time
  seed has levels before the first fetch.

States handled: signed out (hint to run the Console setup/login), expired
session, unreachable Console, per-source failures (`warnings` plus a
per-source `availability` map), and 403s from member keys (budgets/usage
explained as owner/admin-only, models still shown). A failed refresh keeps
the last snapshot visible with its error.

## Live verification

At capture time (2026-12-17), with the owner sign-in:

- `opencode`: 22 models returned, 3 tool-capable chat models (all free);
  `opencode-go`: 6 chat models.
- Go meters: rolling 3%, weekly 97%, monthly 48%.
- Budgets: `[]` (no policies).
- Spend: 7 days `$87.89` (50,535 requests), 30 days `$159.64` (132,145
  requests).
- UI evidence: `docs/evidence/console-panel.png` (meters, budgets, spend,
  active models), `console-panel-models-billing.png` (all active models and
  the Billing link), `composer-chip.png` (composer indicator), and
  `sidebar-entry.png` (sidebar entry).
- Selector route: a headless DSH run (temporary `--patch` overlay setting
  `agent-default-model` to `opencode-console/opencode-go/deepseek-v4.1-flash`)
  answered `OK`; its session log records `"provider":"opencode-console"` and
  `"model":"opencode-go/deepseek-v4.1-flash"`. A direct probe of
  `/inference/anthropic/v1/messages` with that model ID and the route's
  headers returned 200. The free `deepseek-v4.1-flash-free` probe returned
  429 `FreeUsageLimitError`.
- Selector UI: an isolated DSH instance (scratch `DSH_HOME` and Console data
  dir, port 3099) opened in an omabox box showed the **OpenCode Console**
  group with all nine active models in the selector; selecting DeepSeek V4.1
  Flash 1214 Free there placed the checkmark under that group. Evidence:
  `docs/evidence/model-selector-console-group.png`. The capture also showed
  the panel with Go 7% / 98% / 49%, no budgets, and $88.72 / $160.47 spend
  for 7/30 days; meter and spend values move with usage.
- Thinking efforts: `/api/v1/models` reported per-model
  `capabilities.reasoning.effort` (deepseek-v4.1-flash `low,high,max`;
  hy4-flash `none,high`; muse-ember
  `minimal,low,medium,high,xhigh,max`; flint none). Gateway probes with
  `thinking: adaptive` and `output_config.effort` returned 200 for low,
  high, max, minimal, xhigh, and none (also `thinking: disabled`); `medium`
  on a model that does not list it also returned 200. A headless DSH run
  with `agent-default-model.reasoningEffort: high` answered `OK`; the session
  header records `"reasoningEffort":"high"`. Without the boot effort cache
  the same run fails with `UNSUPPORTED_REASONING_EFFORT` while the first
  fetch is in flight, which is why the map is persisted.
- Effort UI: the isolated DSH instance in omabox showed the **Effort** row
  with Default/Low/High/Max for Console DeepSeek V4.1 Flash 1214; the panel
  lists each model's levels (Hy4 `none · high`, Muse Ember `minimal…max`,
  Flint no effort line). Evidence:
  `docs/evidence/reasoning-effort-selector.png` and
  `docs/evidence/reasoning-efforts-panel.png`.
- Unit suite: `node --test plugins/opencode-console/tests/lib.test.mjs`
  (21 tests, fake Console).
- Live check: `node plugins/opencode-console/tests/live.mjs` (sanitized
  snapshot; no token/email printed).

## Unverified / open

- Key-scope requirements for `/api/v2/config`, `/instructions`, `/skills`,
  and `/stats` are not in the public OpenAPI document.
- The Console MCP tool list cannot be read anonymously; on this workspace it
  returned `403 "The Console MCP is not enabled for this workspace."`
- No prepaid balance endpoint was found by anonymous probes
  (`/api/v2/{billing,credits,balance,usage,go/usage}` → 404) or by reading
  OpenCode/CLI source.
- `/api/policies/current-budgets` and `/zen/go/v1/usage` are used by OpenCode
  but are not documented public API; their stability is not guaranteed.
- Usage export excludes web search spend, and its totals reflect the UTC days
  returned by Console.
- Workspace provider policies are evaluated by the official plugin against
  the request's provider id; the additive route's id is `opencode-console`
  rather than `opencode`/`opencode-go`, so existing provider rules written
  for those IDs do not automatically apply to it. Server-side budgets, Go
  limits, and model access still apply.
- The gateway does not enforce a model's listed effort set: `medium` on
  deepseek-v4.1-flash (listed low/high/max) returned 200 with thinking. The
  selector's levels are therefore Console guidance, not a server-side bound.
- pi-ai 1.10's `AnthropicEffort` type does not name `minimal` or `none`; DSH
  passes the mapped string at runtime and the Console gateway accepted both
  (`none` is mapped to `off`, so pi-ai sends disabled thinking). A future
  pi-ai release that validates levels could reject `minimal`.
