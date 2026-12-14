# Migration ledger — pstack v0.15.51 → DSH

- Upstream: https://github.com/cursor/plugins/tree/main/pstack
- Upstream commit: `67f6abcbeaa4b549c30f7fd7074424b3f747dcab`
- Licence: MIT (Copyright (c) 2026 Lauren Tan), preserved per skill.
- Lever: `scripts/migrate-pstack.py` (idempotent; `--check` verifies with no writes).

## Mapping (summary)

- 60 skills → `skills/<name>/` (frontmatter normalized; `icon`/`color`/`paths` → `metadata`).
- `agents/poteto-agent.md` → `skills/poteto-mode/references/poteto-agent.md`;
  `agents/comment-sicko.md` → `skills/no-comments/references/comment-sicko.md`
  (DSH has no `subagent_type` registry in this port).
- `docs/guide/` → `docs/pstack/guide/` (images copied).
- `automations/benny/` → `docs/pstack/automations-benny/` (dormant; Cursor
  Automations absent in DSH — see `dsh-adapter.md`).
- `docs/harness/claude-code.md` → not ported as-is; superseded by
  `docs/pstack/dsh-adapter.md` (upstream file kept only in the source checkout).
- `.cursor-plugin/plugin.json`, `plugin.json`, `assets/logo.png` → not ported
  (Cursor plugin packaging; DSH discovers `SKILL.md` bundles directly).
- `evals/<name>/smoke-checklist.md` generated per skill (manual; no trials run).

## Degraded honestly (never faked)

- `cursor-team-kit` (`/deslop`, `control-ui`, `control-cli`): absent; **unslop**
  / project control skill substitute, stated in body.
- Built-in `create-skill`, Custom Modes, `/loop`, Bugbot service, cloud agents:
  absent; one-line skip notes per `dsh-adapter.md`.
- `make-bot-ui`: whole flow is Cursor Automations (`update_state`,
  `SendToUser`, `api2.cursor.sh`); kept upstream as design documentation.
- Model slugs: upstream defaults mapped to exposed equivalents at spawn time.
- `ketchup-video`: video rendering is a host capability; say unavailable if absent.

## Excluded from the port (deliberate)

- `harness/` generated trees (Claude Code packaging of upstream; out of scope —
  the sparse checkout only fetched `pstack/`).
- Nested `**/SKILL.md` discovery: benny operational files are not registered
  skills (DSH discovers one level deep); they live as docs.
