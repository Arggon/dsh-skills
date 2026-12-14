# NOTICE — make-bot-ui skill

Ported from pstack 0.15.51 (MIT, Copyright (c) 2026 Lauren Tan) in
`cursor/plugins` at commit 67f6abc.

- Upstream: https://github.com/cursor/plugins/tree/main/pstack
- Source in this repo's upstream checkout: `pstack/skills/make-bot-ui/` (read-only; never edit there)
- Licence: see `LICENSE` beside this file (upstream MIT, preserved verbatim).

## Porting decisions (DSH)

- Frontmatter normalized to DSH (`name` + `description` + `disable-model-invocation`); upstream extras (`icon`, `color`, `paths`) moved to `metadata` where present.
- Upstream prose preserved; only host-coupled sentences were rewritten (Cursor tool names, model slugs, rule paths, Custom Modes, `/loop`). Each rewrite is exact-match in `scripts/migrate-pstack.py`.
- KEPT UPSTREAM BODY with degraded banner: Cursor Automations (`update_state`, `SendToUser`, `api2.cursor.sh`) do not exist in DSH. The skill documents what cannot run; a `curl | sudo sh` Tailscale install line was removed by validator policy and replaced with a manual-install note.

## What still needs a live check

- Discovery: `SKILL.md` frontmatter (`name` equals the directory, kebab-case;
  `description` present) parses under `@deepseek-ai/dsh-skill-filesystem`.
- Invocation: `disable-model-invocation: true` keeps the skill out of model
  catalogs; it loads by explicit user invocation. (`setup-pstack` is the one
  upstream exception without that key, so the model may load it; preserved.)
- Host capabilities named in the body were degraded honestly (see body):
  unavailable host tools are stated, never faked.
