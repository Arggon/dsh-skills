# poteto-mode — smoke checklist

Manual smoke checklist for the `poteto-mode` skill (pstack port). No automated
trial has been run for this skill yet; do not treat unchecked boxes as passed.
Validate with `bash scripts/validate-skills.sh poteto-mode` first, then run the
manual prompts below in a disposable workspace and record what happened.

## Should trigger (explicit invocation)

- "/poteto-mode" typed by the user loads this skill's body.
- "Work in poteto mode on this bug" loads the mode, picks a playbook, and opens its checklist.

## Should not trigger

- An unrelated task with no mention of this workflow — the skill stays unloaded.
- Host operations this skill cannot perform are reported as unavailable, never faked.

## Manual checks

- [ ] `bash scripts/validate-skills.sh poteto-mode` passes.
- [ ] Frontmatter: `name: poteto-mode` equals the directory; `description` non-empty.
- [ ] Relative links in `SKILL.md` resolve (references/, scripts/, playbooks/).
- [ ] Bundled scripts (if any) run with `--help` or a dry fixture; record exit code.
- [ ] Subagent/model routing follows `docs/pstack/dsh-adapter.md` (no invented slugs).

## Notes

Upstream pstack 0.15.51 port. Subagent/model names in the body are upstream
defaults unless mapped through `docs/pstack/pstack-models.md`.
