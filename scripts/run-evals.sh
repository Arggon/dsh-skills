#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
usage:
  scripts/run-evals.sh design [--arm both|with_skill|without_skill] [--skill-dir PATH]
      [--tasks T1,T2] [--trials N] [--jobs N] [--run-id ID] [--out DIR]
      [--grade-v2|--no-grade-v2]
  scripts/run-evals.sh <skill> [generic eval-skill.py args]

design keeps its legacy runner, defaults (arm both, trials 3, jobs 3) and
results location evals/design/results/<run-id>/. Any other skill needs
evals/<skill>/tasks.json and is dispatched to scripts/eval-skill.py
(--help there documents the manifest, grader contract and isolation).
EOF
}

skill="${1:-}"
if [[ -z "$skill" ]]; then
  usage >&2
  exit 2
fi
if [[ "$skill" == "-h" || "$skill" == "--help" || "$skill" == "help" ]]; then
  usage
  exit 0
fi
if [[ "$skill" == *"/"* || "$skill" == *".."* ]]; then
  echo "invalid skill name: $skill" >&2
  exit 2
fi
shift

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ "$skill" != "design" ]]; then
  if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
    exec python3 "$repo_root/scripts/eval-skill.py" --help
  fi
  if [[ ! -f "$repo_root/evals/$skill/tasks.json" ]]; then
    echo "no eval suite for skill '$skill' (expected evals/$skill/tasks.json; see scripts/eval-skill.py --help)" >&2
    exit 2
  fi
  exec python3 "$repo_root/scripts/eval-skill.py" "$skill" "$@"
fi

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
  exec python3 "$repo_root/evals/design/runner.py" --help
fi

arm="both"
skill_dir=""
tasks=""
trials="3"
jobs="3"
run_id=""
out_override=""
grade_args=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --arm) arm="$2"; shift 2 ;;
    --skill-dir) skill_dir="$2"; shift 2 ;;
    --tasks) tasks="$2"; shift 2 ;;
    --trials) trials="$2"; shift 2 ;;
    --jobs) jobs="$2"; shift 2 ;;
    --run-id) run_id="$2"; shift 2 ;;
    --out) out_override="$2"; shift 2 ;;
    --grade-v2) grade_args+=(--grade-v2); shift ;;
    --no-grade-v2) grade_args+=(--no-grade-v2); shift ;;
    *) echo "unknown argument: $1" >&2; exit 2 ;;
  esac
done

if [[ -z "$run_id" ]]; then
  run_id="$(date +%Y%m%d%H%M%S)"
fi
if [[ -n "$out_override" ]]; then
  out_dir="$out_override"
else
  out_dir="$repo_root/evals/design/results/$run_id"
fi
runner="$repo_root/evals/design/runner.py"

args=(--arm "$arm" --trials "$trials" --jobs "$jobs" --run-id "$run_id" --out "$out_dir")
if [[ ${#grade_args[@]} -gt 0 ]]; then
  args+=("${grade_args[@]}")
fi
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