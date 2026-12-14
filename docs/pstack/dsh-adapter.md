# pstack → DSH adapter

Read this once per session when a pstack skill names a Cursor capability.
Port of pstack v0.15.51 (`cursor/plugins` @ 67f6abc). Anything without a
row here is dropped with a one-line note in the reply; never invent a
field the host tool schema rejects.

## Tools

| Cursor (upstream) | DSH (this port) |
| --- | --- |
| `Task` / `Task` subagent | `subagent` (or `workflow` for parallel fans). Background where supported; otherwise sequential, say so. |
| `subagent_type: generalPurpose` | general-purpose subagent (no registry entry needed) |
| `subagent_type: "poteto-agent"` | subagent briefed with `skills/poteto-mode/references/poteto-agent.md` |
| `subagent_type: "comment-sicko"` | subagent briefed with `skills/no-comments/references/comment-sicko.md` |
| `readonly: true` | read-only brief ("do not edit files"); verify with `git status` after |
| `environment: "cloud"` / `cloud_base_branch` | own git worktree per worker; name branch/commit in the brief |
| `run_in_background: true` | background spawn where supported; else sequential + say so |
| `resume` | fresh subagent + prior result pasted into the brief (default per poteto-mode) |
| `file_attachments` | list paths in the brief |
| `AskQuestion` | structured question tool or plain text (≤3/turn, only material forks) |
| todolist | parent plan/checklist (Timeline when in use); update per phase |
| `/deslop`, `control-cli`, `control-ui` (`cursor-team-kit`) | absent in this port: **unslop** house style / project's own control skill; say unavailable, never fake |
| Cursor built-in `create-skill` / `/create-skill` | author `SKILL.md` directly; frontmatter `name` = directory, kebab-case |
| Custom Mode (Option+Enter) | no toggle: load `/poteto-mode` per task |
| `/loop` | no direct equivalent: scheduled task or manual re-invocation with a finish predicate |
| Bugbot threads | ordinary PR review threads; triage via `gh`/`origin` (see `bugbot-triage.md`) |

## Models

Upstream slugs (`claude-opus-5-5-xhigh-fast`, `claude-fable-5-2-high`,
`gemini-4-neon-xhigh`) are historical defaults, not DSH model ids. Map
each role in `docs/pstack/pstack-models.md` to the closest model the host
exposes (`list_subagent_models`) and say the mapping. `inherit-parent` /
`auto` means: omit `model`, inherit the parent. If a spawn rejects a
model value, never retry it: fall back role line → calling skill default
→ closest exposed family member → omit. Say so either way.

## setup-pstack

Upstream wrote `~/.cursor/rules/pstack-models.mdc` (auto-loaded rule).
DSH does not auto-load that path, so this port writes
`docs/pstack/pstack-models.md`: same role lines and budget ladder, plain
Markdown, referenced by path from the skills. Re-running setup
overwrites the whole file (idempotent). Detection enumerates only
models the spawn tool actually accepts in this session; never write an
unconfirmed slug.

## Paths

| Cursor (upstream) | DSH (this port) |
| --- | --- |
| `~/.cursor/rules/pstack-models.mdc` | `docs/pstack/pstack-models.md` (this repo) |
| `.cursor/skills/<name>/`, `~/.cursor/skills/<name>/` | `.dsh/skills/<name>/` or `.agents/skills/<name>/` in the project; `<dshHome>/skills/`, `<agentsHome>/skills/` for user scope |
| `~/.cursor/projects/<slug>/agent-transcripts/` | host session/timeline records for this workspace only |
| `.cursor/automations/benny/`, `.cursor/settings.json`, `.cursor/benny/` | `docs/pstack/automations-benny/` (dormant docs); user config stays outside the pack |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | local `skills/<name>/…` or `docs/pstack/…` in this repo |

## Cursor-only features (degraded, one-line note)

Automations/benny, Bugbot-as-service, cloud agents, Custom Modes, `/loop`,
`update_state` routines and `SendToUser` secret requests have no DSH
equivalent in this port. When a step needs one, emit one line —
`Skipped in DSH: <step>. <reason>.` — leave a named placeholder for
anything downstream that needed its output, and continue. PRs go through
`gh` (or `origin` when it resolves the repo); that is not a skip.

`make-bot-ui` is the extreme case: its whole webhook-routine flow is
Cursor Automations. The skill is kept upstream with that banner so the
contract stays readable; in DSH it can only document the design.
