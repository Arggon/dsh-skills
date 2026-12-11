#!/usr/bin/env bash
set -euo pipefail

skill="${1:-}"
if [[ -z "$skill" ]]; then
  echo "usage: $0 <skill-name>" >&2
  exit 2
fi

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
runner="$repo_root/evals/$skill/run-evals.sh"

if [[ -x "$runner" ]]; then
  echo "TODO: eval runner is a stub; would call $runner ${*:2}"
  exit 0
fi

echo "no eval runner yet for skill '$skill' (expected $runner); eval suites are built in a later wave" >&2
exit 1