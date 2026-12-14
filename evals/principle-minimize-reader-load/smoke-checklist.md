# principle-minimize-reader-load — smoke checklist

Manual smoke checklist for the `principle-minimize-reader-load` skill (pstack port). No automated
trial has been run for this skill yet; do not treat unchecked boxes as passed.
Validate with `bash scripts/validate-skills.sh principle-minimize-reader-load` first, then run the
manual prompts below in a disposable workspace and record what happened.

## Should trigger (explicit invocation)

- "/principle-minimize-reader-load" typed by the user loads this skill's body.
- "/principle-minimize-reader-load" typed by the user loads this skill.

## Should not trigger

- An unrelated task with no mention of this workflow — the skill stays unloaded.
- Host operations this skill cannot perform are reported as unavailable, never faked.

## Manual checks

- [ ] `bash scripts/validate-skills.sh principle-minimize-reader-load` passes.
- [ ] Frontmatter: `name: principle-minimize-reader-load` equals the directory; `description` non-empty.
- [ ] Relative links in `SKILL.md` resolve (references/, scripts/, playbooks/).
- [ ] Bundled scripts (if any) run with `--help` or a dry fixture; record exit code.
- [ ] Subagent/model routing follows `docs/pstack/dsh-adapter.md` (no invented slugs).

## Notes

Upstream pstack 0.15.51 port. Subagent/model names in the body are upstream
defaults unless mapped through `docs/pstack/pstack-models.md`.
