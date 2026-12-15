#!/usr/bin/env bash
# Apply (idempotently) the maximal solo-owner branch protection for
# Arggon/dsh-skills: ruleset + classic backstop + tag ruleset.
# Usage: scripts/apply-branch-protection.sh [--check]
#   --check   read-only: print current rulesets/protection, change nothing
# Requires: gh authenticated as repo admin (Arggon). Run AFTER the
# validate workflow exists on main (see docs/security/branch-protection.md).
set -euo pipefail

REPO="${REPO:-Arggon/dsh-skills}"
CHECK_CONTEXT="validate / validate-skills"
RULESET_NAME="Protect main branch"
TAG_RULESET_NAME="Protect tags"

check_only=false
[ "${1:-}" = "--check" ] && check_only=true

gh_json() { gh api "$1" "${@:2}"; }

show_state() {
  echo "== rulesets =="
  gh_json "repos/${REPO}/rulesets" --jq '.[] | {id, name, enforcement, target}'
  echo "== rules for main =="
  gh_json "repos/${REPO}/rules/branches/main" --jq '.[] | .rule_type'
  echo "== classic protection =="
  gh_json "repos/${REPO}/branches/main/protection" 2>/dev/null \
    --jq '{enforce_admins: .enforce_admins.enabled, linear: .required_linear_history.enabled, force_pushes: .allow_force_pushes.enabled, deletions: .allow_deletions.enabled}' \
    || echo "not protected (404)"
}

if [ "$check_only" = true ]; then
  show_state
  exit 0
fi

# The required check must exist on main first, or every PR is blocked forever.
gh_json "repos/${REPO}/actions/workflows/validate.yml" --jq '.state' | grep -qx active \
  || { echo "ERROR: validate.yml workflow not active on default branch; merge it first." >&2; exit 1; }

ruleset_payload=$(cat <<JSON
{
  "name": "${RULESET_NAME}",
  "target": "branch",
  "enforcement": "active",
  "bypass_actors": [],
  "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
  "rules": [
    {"type": "pull_request", "parameters": {
      "required_approving_review_count": 0,
      "dismiss_stale_reviews_on_push": false,
      "require_code_owner_review": false,
      "require_last_push_approval": false,
      "required_review_thread_resolution": true,
      "allowed_merge_methods": ["squash", "rebase"]}},
    {"type": "required_status_checks", "parameters": {
      "strict_required_status_checks_policy": true,
      "required_status_checks": [{"context": "${CHECK_CONTEXT}"}]}},
    {"type": "required_linear_history"},
    {"type": "non_fast_forward"},
    {"type": "deletion"}
  ]
}
JSON
)

tag_payload=$(cat <<JSON
{
  "name": "${TAG_RULESET_NAME}",
  "target": "tag",
  "enforcement": "active",
  "bypass_actors": [],
  "conditions": {"ref_name": {"include": ["refs/tags/*"], "exclude": []}},
  "rules": [
    {"type": "deletion"},
    {"type": "non_fast_forward"}
  ]
}
JSON
)

classic_payload=$(cat <<JSON
{
  "required_status_checks": {"strict": true, "contexts": ["${CHECK_CONTEXT}"], "checks": [{"context": "${CHECK_CONTEXT}", "app_id": 15368}]},
  "enforce_admins": true,
  "required_pull_request_reviews": {"dismiss_stale_reviews": false, "require_code_owner_reviews": false, "required_approving_review_count": 0, "require_last_push_approval": false},
  "restrictions": null,
  "required_linear_history": true,
  "allow_force_pushes": false,
  "allow_deletions": false,
  "block_creations": false,
  "required_conversation_resolution": true,
  "lock_branch": false,
  "allow_fork_syncing": false
}
JSON
)

upsert_ruleset() {
  local name="$1" payload="$2"
  local id
  id=$(gh_json "repos/${REPO}/rulesets" --jq ".[] | select(.name==\"${name}\") | .id" | head -n1)
  if [ -n "$id" ]; then
    echo "Updating ruleset '${name}' (#${id})"
    printf '%s' "$payload" | gh api -X PUT "repos/${REPO}/rulesets/${id}" --input - --jq '{id, name, enforcement}'
  else
    echo "Creating ruleset '${name}'"
    printf '%s' "$payload" | gh api -X POST "repos/${REPO}/rulesets" --input - --jq '{id, name, enforcement}'
  fi
}

upsert_ruleset "$RULESET_NAME" "$ruleset_payload"
upsert_ruleset "$TAG_RULESET_NAME" "$tag_payload"

echo "Applying classic branch-protection backstop (enforce_admins)"
printf '%s' "$classic_payload" | gh api -X PUT "repos/${REPO}/branches/main/protection" --input - \
  --jq '{enforce_admins: .enforce_admins.enabled, linear: .required_linear_history.enabled, checks: .required_status_checks.contexts}'

echo "== final state =="
show_state
