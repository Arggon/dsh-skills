# dsh-skills repository

Loads this repository's skills into DeepSeek Harness and keeps them current
without reinstalling anything.

## What it does

- **All five shipped presets** (`standard`, `chat`, `ptc`, `minimal`,
  `cordis`) mount the filesystem skill provider over this repository's
  `skills/` directory in addition to the builtin preset skills. In
  `chat`/`minimal` the provider and the `skill` tool are added; the other
  three presets only gain the extra root.
- **Dynamic discovery.** The provider watches `skills/`: adding
  `skills/<name>/SKILL.md` makes the skill appear in the session catalog at
  the next step, and deleting it retires the name. Editing a skill body
  needs no action either — bodies are re-read on every load.
- **Repository wins overlaps.** The repository root ranks above
  `~/.agents/skills`, so a skill present in both places loads from this
  repository. Project roots (`.dsh/skills`, `.agents/skills` inside a
  checkout) still win over the repository.
- **references/ and scripts/** inside each skill resolve relative to the
  skill directory, as the skill tool reports. Nothing is copied into the
  profile; `git pull` in the repository is the update path.

## Subagent definitions: skills/<name>/agents/

A skill may ship launchable subagent definitions at
`skills/<name>/agents/<id>.md`:

```markdown
---
name: <id>
description: When to delegate to this subagent.
tools: [bash, read]
---
Prompt body that becomes the subagent's persona prefix.
```

Valid definitions register as agent presets named `<skill>-<id>` and can be
launched with the subagent tools. Invalid files (bad frontmatter, name/file
mismatch, empty body) are skipped with a warning and never break the skill
catalog. Duplicate ids are first-wins.

## Evals on demand: the dsh_skills tool

Eval suites stay out of the skill catalog. The `dsh_skills` tool operates on
the repository's `evals/<name>/` suites:

- `list-evals` — suites present in the repository.
- `show-eval` — inspect a suite (tasks, optimization notes, graders).
- `run-eval` — run `scripts/run-evals.sh` for a skill.
- `list-agents` — launchable subagent presets from `skills/*/agents/`.

## Limitations

- Preset overrides replace the full shipped plugin lists. When DSH ships a
  new version, re-check its `presets/*.patch.yml` files and re-emit the
  overrides in `cordis.patch.yml` (the bundle pins DSH `^0.3.0-rc.2`).
- The bundle resolves the repository relative to its own patch file
  (`<repo>/plugin/` → `<repo>/`). Moving the bundle without the repository
  breaks the paths; cloning the whole repository elsewhere keeps working.
- Skills are discovered one level deep (`<root>/<name>/SKILL.md`), matching
  the filesystem provider.
