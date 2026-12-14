# pstack in DSH (port)

Port of [pstack](https://github.com/cursor/plugins/tree/main/pstack)
v0.15.51 (MIT, Copyright (c) 2026 Lauren Tan) from `cursor/plugins`
at commit 67f6abcbeaa4b549c30f7fd7074424b3f747dcab, adapted for
DeepSeek Harness (DSH). The upstream checkout at
`~/Projects/pstack/pstack` is read-only source; this repo holds the port.

## Layout

- `skills/<name>/` (repo root) — the 60 pstack skills, one directory
  per skill (`SKILL.md` + `references/`, `scripts/`, `playbooks/`),
  each with upstream `LICENSE` and a porting `NOTICE.md`.
- `docs/pstack/guide/` — upstream guide, adapted.
- `docs/pstack/dsh-adapter.md` — the Cursor→DSH mapping contract.
- `docs/pstack/pstack-models.md` — per-role model choices (plain file).
- `docs/pstack/automations-benny/` — dormant benny pack (reference only).
- `docs/pstack/MIGRATION.md` — porting ledger.
- `evals/<name>/smoke-checklist.md` — manual smoke per skill (no auto trials).

## Install in DSH

Copy or symlink `skills/<name>/` into a DSH skill root:
`<project>/.dsh/skills/`, `<project>/.agents/skills/`, `<dshHome>/skills/`,
or `<agentsHome>/skills/`. Discovery is one level deep, so each skill
must sit directly under a root. Validate in this repo with
`bash scripts/validate-skills.sh`.

## Regenerate

`python3 scripts/migrate-pstack.py` (`--check` verifies without writing).
Re-running refreshes only pstack-owned paths; it never touches the other
skills in this repo and refuses name collisions with non-pstack skills.
