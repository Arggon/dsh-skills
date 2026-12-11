#!/usr/bin/env bash
set -euo pipefail

skill="${1:-}"
if [[ -z "$skill" ]]; then
  echo "usage: $0 <skill-name> [--arm both|with_skill|without_skill] [--skill-dir PATH] [--tasks T1,T2] [--trials N] [--jobs N] [--run-id ID]" >&2
  exit 2
fi
shift

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ "$skill" != "design" ]]; then
  echo "no eval suite for skill '$skill' (only design is wired)" >&2
  exit 2
fi

arm="both"
skill_dir=""
tasks=""
trials="3"
jobs="3"
run_id=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --arm) arm="$2"; shift 2 ;;
    --skill-dir) skill_dir="$2"; shift 2 ;;
    --tasks) tasks="$2"; shift 2 ;;
    --trials) trials="$2"; shift 2 ;;
    --jobs) jobs="$2"; shift 2 ;;
    --run-id) run_id="$2"; shift 2 ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [[ -z "$run_id" ]]; then
  run_id="$(date +%Y%m%d%H%M%S)"
fi
out_dir="$repo_root/evals/design/results/$run_id"
runner="$repo_root/evals/design/runner.py"

args=(--arm "$arm" --trials "$trials" --jobs "$jobs" --run-id "$run_id" --out "$out_dir")
if [[ -n "$skill_dir" ]]; then
  args+=(--skill-dir "$skill_dir")
fi
if [[ -n "$tasks" ]]; then
  args+=(--tasks "$tasks")
fi

python3 "$runner" "${args[@]}"

if [[ -f "$out_dir/results.jsonl" ]]; then
  python3 "$repo_root/evals/design/aggregate.py" --results "$out_dir/results.jsonl" --out "$out_dir/summary.json"
fi

echo "results: $out_dir/results.jsonl"
echo "summary: $out_dir/summary.json"
