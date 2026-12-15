# Protecting `main` on a public, solo-owned repository

Goal: `main` can only change through a pull request merged by the
repository owner (`@Arggon`, the only collaborator). Nobody — not even
the owner acting as admin — can push, force-push, or delete `main`
directly. Everything is reversible by the owner through the same lever.

## What is applied (by `scripts/apply-branch-protection.sh`)

1. **Ruleset `Protect main branch`** (`target: branch`, `refs/heads/main`,
   `enforcement: active`, **no bypass actors**):
   - `pull_request`: PR required, `required_approving_review_count: 0`,
     code-owner review **not** required (see solo-owner trap below),
     unresolved review threads block merge, merge methods: squash/rebase.
   - `required_status_checks`: strict (branch must be up to date),
     context `validate / validate-skills` — the repo's own
     `scripts/validate-skills.sh` run by `.github/workflows/validate.yml`.
   - `required_linear_history`: no merge commits on `main`.
   - `non_fast_forward`: no force-pushes.
   - `deletion`: branch cannot be deleted.
2. **Classic branch protection** on `main` with `enforce_admins: true`
   as a redundant backstop (GitHub enforces the most restrictive of
   ruleset + classic). `restrictions: null` because push restrictions
   are organization-only and a no-op on personal repos.
3. **Ruleset `Protect tags`** (`target: tag`, `refs/tags/*`):
   no tag deletion or force-push.

Deliberately **not** enabled:

- `require_code_owner_review` / approvals > 0: with a single owner who
  authors every PR, self-approval is impossible on GitHub ("authors
  cannot approve their own pull requests"), so any approval requirement
  would permanently lock `main`. The gate is the PR + green check,
  merged only by the owner.
- `required_signatures`: no signing key is configured (`git config
  user.signingkey` is empty). Requiring signatures would block the
  owner's and agents' unsigned commits, including squash merges.
  Enable only after configuring a signing key everywhere.
- Commit-message / author patterns and merge queues: friction without
  extra security when only the owner can merge; merge-queue ruleset
  availability on free public repos was not verified.

## Solo-owner trap (why 0 approvals)

GitHub rules (documented): pull-request authors cannot approve their
own PRs, and a PR touching code-owned content needs the code owner's
approval. With one person, "require 1 approval" or "require code-owner
review" makes `main` unmergeable. `.github/CODEOWNERS` (`* @Arggon`)
still matters: it requests the owner's review on every PR and documents
intent, but the ruleset must not *require* it. Never add other
collaborators to CODEOWNERS without understanding they could then
approve and merge.

## Applying / re-applying

```bash
scripts/apply-branch-protection.sh --check   # read-only state dump
scripts/apply-branch-protection.sh           # create/update (idempotent)
```

The script refuses to run until `validate.yml` is active on the default
branch, so the required check can actually be produced. It is
idempotent: rulesets are matched by name and updated in place.

## Emergency access

There is no break-glass account. The owner is the control plane:
temporarily set the ruleset `enforcement` to `disabled`
(`PATCH /repos/Arggon/dsh-skills/rulesets/{id}`) or delete it, do the
urgent change, then re-run the script. Rule changes themselves are the
only way around the rules — by design.

## Already enabled on this repo (verified via API)

Secret scanning + push protection, Dependabot alerts and security
updates, private vulnerability reporting (`SECURITY.md` points there),
automated security fixes. Non-provider (generic) secret patterns were
left disabled: enabling requires patterns also configured for push
protection and was not verified for a personal repo; enable in
Settings → Code security if wanted.
