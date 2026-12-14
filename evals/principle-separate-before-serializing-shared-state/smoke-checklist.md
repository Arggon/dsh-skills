# principle-separate-before-serializing-shared-state — smoke checklist

Manual smoke checklist for the `principle-separate-before-serializing-shared-state` skill (pstack port). No automated
trial has been run for this skill yet; do not treat unchecked boxes as passed.
Validate with `bash scripts/validate-skills.sh principle-separate-before-serializing-shared-state` first, then run the
manual prompts below in a disposable workspace and record what happened.

## Should trigger (explicit invocation)

- "/principle-separate-before-serializing-shared-state" typed by the user loads this skill's body.
- "/principle-separate-before-serializing-shared-state" typed by the user loads this skill.

## Should not trigger

- An unrelated task with no mention of this workflow — the skill stays unloaded.
- Host operations this skill cannot perform are reported as unavailable, never faked.

## Manual checks

- [ ] `bash scripts/validate-skills.sh principle-separate-before-serializing-shared-state` passes.
- [ ] Frontmatter: `name: principle-separate-before-serializing-shared-state` equals the directory; `description` non-empty.
- [ ] Relative links in `SKILL.md` resolve (references/, scripts/, playbooks/).
- [ ] Bundled scripts (if any) run with `--help` or a dry fixture; record exit code.
- [ ] Subagent/model routing follows `docs/pstack/dsh-adapter.md` (no invented slugs).

## Notes

Upstream pstack 0.15.51 port. Subagent/model names in the body are upstream
defaults unless mapped through `docs/pstack/pstack-models.md`.
