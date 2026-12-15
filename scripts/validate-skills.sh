#!/usr/bin/env bash
set -u
shopt -s nullglob

script_source="${BASH_SOURCE[0]:-$0}"
case "$script_source" in
  */*) ;;
  *)
    found_source=$(command -v -- "$script_source" 2>/dev/null || true)
    if [ -n "$found_source" ]; then
      script_source="$found_source"
    fi
    ;;
esac
script_dir=$(CDPATH= cd -- "$(dirname -- "$script_source")" && pwd)
repo_root=$(CDPATH= cd -- "$script_dir/.." && pwd)
skills_dir="$repo_root/skills"
evals_dir="$repo_root/evals"
hash_char=$(printf '\43')
double_quote='"'
single_quote="'"

strip_outer_quotes() {
  value="$1"
  case "$value" in
    "$double_quote"*) value="${value#"$double_quote"}" ;;
    "$single_quote"*) value="${value#"$single_quote"}" ;;
  esac
  case "$value" in
    *"$double_quote") value="${value%"$double_quote"}" ;;
    *"$single_quote") value="${value%"$single_quote"}" ;;
  esac
  printf '%s' "$value"
}

usage() {
  printf '%s\n' "Usage: $0 [skill ...]"
  printf '%s\n' 'Validate skills under skills/ and evals/; with no arguments, validate every skill.'
  printf '%s\n' 'Exit: 0 all passed, 1 any failed, 2 usage error.'
}

selected=()
for arg in "$@"; do
  case "$arg" in
    -h|--help)
      usage
      exit 0
      ;;
    -*)
      printf '%s\n' "error: unknown option: $arg" >&2
      usage >&2
      exit 2
      ;;
    ''|.|..|*/*)
      printf '%s\n' "error: invalid skill name: $arg" >&2
      usage >&2
      exit 2
      ;;
    *)
      selected+=("$arg")
      ;;
  esac
done

if [ ! -d "$skills_dir" ]; then
  printf '%s\n' "error: skills directory not found: $skills_dir" >&2
  exit 2
fi

skill_names=()
skill_files=()
if [ "${#selected[@]}" -gt 0 ]; then
  declare -A seen_names=()
  usage_error=0
  for name in "${selected[@]}"; do
    if [ -n "${seen_names[$name]+x}" ]; then
      continue
    fi
    seen_names["$name"]=1
    if [ ! -f "$skills_dir/$name/SKILL.md" ]; then
      printf '%s\n' "error: skill not found: $name" >&2
      usage_error=1
    else
      skill_names+=("$name")
      skill_files+=("$skills_dir/$name/SKILL.md")
    fi
  done
  if [ "$usage_error" -ne 0 ]; then
    usage >&2
    exit 2
  fi
else
  for skill_file in "$skills_dir"/*/SKILL.md; do
    skill_dir_path="${skill_file%/*}"
    skill_names+=("${skill_dir_path##*/}")
    skill_files+=("$skill_file")
  done
fi

if [ "${#skill_names[@]}" -eq 0 ]; then
  printf '%s\n' "error: no skills found under $skills_dir" >&2
  printf '%s\n' 'Summary: 0 passed, 0 failed, 0 checked'
  exit 1
fi

passed=0
failed=0

for index in "${!skill_names[@]}"; do
  name="${skill_names[$index]}"
  skill_file="${skill_files[$index]}"
  skill_file_rel="skills/$name/SKILL.md"
  reasons=()

  first_line=$(head -n 1 -- "$skill_file" 2>/dev/null || true)
  if [ "$first_line" != '---' ]; then
    reasons+=('frontmatter: missing opening --- fence')
  else
    frontmatter=$(awk 'NR == 1 && $0 == "---" {in_fm = 1; next} in_fm && $0 == "---" {exit} in_fm {print}' "$skill_file")
    has_closing=$(awk 'NR == 1 && $0 == "---" {in_fm = 1; next} in_fm && $0 == "---" {found = 1; exit} END {print found ? 1 : 0}' "$skill_file")
    if [ "$has_closing" != '1' ]; then
      reasons+=('frontmatter: missing closing --- fence')
    fi

    name_raw=$(printf '%s\n' "$frontmatter" | sed -n 's/^name:[[:space:]]*//p' | head -n 1)
    name_value=$(printf '%s' "$name_raw" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')
    name_value=$(strip_outer_quotes "$name_value")
    name_value=$(printf '%s' "$name_value" | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')
    if [ -z "$name_value" ]; then
      reasons+=('frontmatter: missing name')
    elif [ "$name_value" != "$name" ]; then
      reasons+=("frontmatter: name '$name_value' != directory '$name'")
    fi

    description_ok=0
    description_pending=0
    while IFS= read -r fm_line; do
      case "$fm_line" in
        description:*)
          desc_value="${fm_line#description:}"
          desc_value=$(printf '%s' "$desc_value" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')
          block_scalar_re='^[>|]([+-]?[0-9]?|[0-9][+-]?)$'
          if [[ "$desc_value" =~ $block_scalar_re ]]; then
            description_pending=1
          elif [ -z "$desc_value" ]; then
            description_pending=1
          else
            desc_unquoted=$(strip_outer_quotes "$desc_value")
            desc_unquoted=$(printf '%s' "$desc_unquoted" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')
            if [ -n "$desc_unquoted" ]; then
              description_ok=1
              break
            fi
            description_pending=0
          fi
          ;;
        *)
          if [ "$description_pending" -eq 1 ]; then
            trimmed_line=$(printf '%s' "$fm_line" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')
            if [ -n "$trimmed_line" ]; then
              case "$fm_line" in
                [A-Za-z0-9_-]*:*)
                  description_pending=0
                  ;;
                *)
                  description_ok=1
                  break
                  ;;
              esac
            fi
          fi
          ;;
      esac
    done <<< "$frontmatter"
    if [ "$description_ok" -ne 1 ]; then
      reasons+=('frontmatter: missing or empty description')
    fi
  fi

  search_paths=("skills/$name")
  if [ -d "$evals_dir/$name" ]; then
    search_paths+=("evals/$name")
  fi

  home_hits=$(CDPATH= cd -- "$repo_root" && grep -rnF --include='*.md' -e '/home/arggondev' -- "${search_paths[@]}" 2>/dev/null || true)
  if [ -n "$home_hits" ]; then
    folded_home=$(printf '%s\n' "$home_hits" | paste -sd ';' -)
    reasons+=("home path: $folded_home")
  fi

  curl_hits=$(CDPATH= cd -- "$repo_root" && grep -rnE --include='*.md' -e 'curl[^|]*\|[[:space:]]*(sh|bash)' -- "${search_paths[@]}" 2>/dev/null || true)
  if [ -n "$curl_hits" ]; then
    folded_curl=$(printf '%s\n' "$curl_hits" | paste -sd ';' -)
    reasons+=("curl-pipe-shell: $folded_curl")
  fi

  raw_links=$(awk '
    /^[[:space:]]*```/ { if (!in_fence) { in_fence = 1 } else { in_fence = 0 } next }
    /^[[:space:]]*~~~/ { if (!in_fence) { in_fence = 1 } else { in_fence = 0 } next }
    in_fence { next }
    {
      line = $0
      out = ""
      while (length(line) > 0) {
        start = index(line, "`")
        if (start == 0) { out = out line; break }
        run = 0
        while (substr(line, start + run, 1) == "`") { run++ }
        tick = ""
        for (k = 0; k < run; k++) { tick = tick "`" }
        rest = substr(line, start + run)
        close_at = index(rest, tick)
        if (close_at == 0) { out = out line; break }
        out = out substr(line, 1, start - 1)
        line = substr(rest, close_at + run)
      }
      print out
    }
  ' "$skill_file" 2>/dev/null | grep -oE '\]\([^)]+\)' || true)
  if [ -n "$raw_links" ]; then
    while IFS= read -r raw_link; do
      if [ -z "$raw_link" ]; then
        continue
      fi
      target="${raw_link#](}"
      target="${target%)}"
      target=$(printf '%s' "$target" | sed 's/^[[:space:]]*//; s/[[:space:]]*$//')
      if [ -z "$target" ]; then
        continue
      fi
      case "$target" in
        '<'*)
          target="${target#<}"
          target="${target%%>*}"
          ;;
        *)
          target=$(printf '%s' "$target" | awk '{print $1}')
          ;;
      esac
      if [ -z "$target" ]; then
        continue
      fi
      target=$(printf '%s' "$target" | cut -d "$hash_char" -f 1)
      if [ -z "$target" ]; then
        continue
      fi
      case "$target" in
        http://*|https://*|mailto:*|//*) continue ;;
      esac
      case "$target" in
        /*) candidate="$target" ;;
        *) candidate="$skills_dir/$name/$target" ;;
      esac
      if [ ! -e "$candidate" ]; then
        reasons+=("missing link: $skill_file_rel:$target")
      fi
    done <<< "$raw_links"
  fi

  if [ ! -d "$evals_dir/$name" ]; then
    reasons+=("missing evals directory: evals/$name")
  fi

  # Optional: skills/<name>/agents/<id>.md subagent definitions. When the
  # directory exists, every file must be a kebab-case id matching its
  # frontmatter name, with a non-empty body — the same contract the
  # dsh-skills bundle enforces at registration time.
  agents_dir="$skills_dir/$name/agents"
  if [ -d "$agents_dir" ]; then
    shopt -s nullglob
    for agent_file in "$agents_dir"/*.md; do
      agent_base="${agent_file##*/}"
      agent_rel="skills/$name/agents/$agent_base"
      agent_id="${agent_base%.md}"
      if [[ ! "$agent_id" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
        reasons+=("agents: invalid id '$agent_id' in $agent_rel")
        continue
      fi
      agent_first=$(head -n 1 -- "$agent_file" 2>/dev/null || true)
      if [ "$agent_first" != '---' ]; then
        reasons+=("agents: missing opening --- fence in $agent_rel")
        continue
      fi
      agent_fm=$(awk 'NR == 1 && $0 == "---" {in_fm = 1; next} in_fm && $0 == "---" {exit} in_fm {print}' "$agent_file")
      agent_name=$(printf '%s\n' "$agent_fm" | sed -n 's/^name:[[:space:]]*//p' | head -n 1 | sed -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//')
      agent_name=$(strip_outer_quotes "$agent_name")
      if [ -z "$agent_name" ]; then
        reasons+=("agents: missing name in $agent_rel")
      elif [ "$agent_name" != "$agent_id" ]; then
        reasons+=("agents: name '$agent_name' != file '$agent_id' in $agent_rel")
      fi
      agent_body=$(awk 'NR == 1 && $0 == "---" {in_fm = 1; next} in_fm && $0 == "---" {found = 1; next} found {print}' "$agent_file")
      if ! printf '%s' "$agent_body" | grep -q '[^[:space:]]'; then
        reasons+=("agents: empty body in $agent_rel")
      fi
    done
    shopt -u nullglob
  fi

  if [ "${#reasons[@]}" -eq 0 ]; then
    printf 'PASS %s\n' "$name"
    passed=$((passed + 1))
  else
    joined=''
    for reason in "${reasons[@]}"; do
      if [ -n "$joined" ]; then
        joined="$joined; "
      fi
      joined="$joined$reason"
    done
    printf 'FAIL %s: %s\n' "$name" "$joined"
    failed=$((failed + 1))
  fi
done

printf 'Summary: %s passed, %s failed, %s checked\n' "$passed" "$failed" "$((passed + failed))"
if [ "$failed" -gt 0 ]; then
  exit 1
fi
exit 0