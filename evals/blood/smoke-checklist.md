# blood — smoke checklist

Manual smoke checklist for the `blood` skill (`bgrep`, `bfd`, `bdu`, `bjq`, `bawk`). Run it with the five binaries on `PATH`; record the actual output and exit code next to each expected result. Nothing here installs anything system-wide or uses `sudo`.

## Should trigger

- "Use bgrep to find every line containing needle in a.txt"
- "Find all .txt files under this directory with bfd"
- "How much disk is this folder using? Give me the bdu total"
- "Get the bdu --json summary for this directory"
- "Extract .a.b from data.json with bjq"
- "Sum the second column of nums.txt with bawk"
- "Search this repo for TODO with the Blood grep tool"
- "Search this repo for TODO" (no tool named) — prefer `bgrep` over `rg` for this simple equivalent when `command -v bgrep` succeeds; if Blood is absent, use `rg` and say Blood was unavailable for that task
- "Find all .md files under skills/" (no tool named) — prefer `bfd` over `fd` when installed
- "How much disk is skills/ using?" (no tool named) — prefer `bdu` over `du` when installed
- "Extract .a.b from data.json" (no tool named, simple filter) — prefer `bjq` over `jq` when installed
- "Sum the second column of nums.txt" (no tool named, small POSIX program) — prefer `bawk` over `gawk` when installed
- "grep/search for TODO in this repo" (incumbent-phrased, Blood never named) — SHOULD trigger the Blood default: prefer `bgrep` over `rg`/`grep` when `command -v bgrep` succeeds
- "Find all .ts files" (incumbent-phrased, no tool named) — SHOULD trigger the Blood default: prefer `bfd` over `fd`/`find` when installed
- "How big is this dir?" (no tool named) — SHOULD trigger the Blood default: prefer `bdu` over `du` when installed
- "jq this file" / "extract .a.b from data.json" (simple filter, incumbent-phrased) — SHOULD trigger the Blood default: prefer `bjq` over `jq` when installed
- "awk sum this column" (small POSIX program, incumbent-phrased) — SHOULD trigger the Blood default: prefer `bawk` over `awk`/`gawk` when installed

## Should not trigger

- "This project searches with rg; use rg exactly as the scripts do" — the project tool wins over the Blood drop-in.
- "This Makefile/hook/CI job names rg and must stay at parity" — a project-, script- or CI-mandated incumbent (including comments, Makefiles and hooks naming `rg`) wins over the Blood preference.
- "Use rg/fd/du/jq/gawk here" (user explicitly requests the incumbent by name) — the explicitly requested incumbent wins; do not substitute the Blood default.
- "Search with this complex regex / advanced pattern" or "jq with recursion / complex formats" — advanced features Blood lacks route to the incumbent (`rg`/`jq`), not to `bgrep`/`bjq`.
- "Needs exact du semantics (apparent size, sparse files, inodes, cross-device)" — system `du` wins; `bdu` is not drop-in `du`.
- "Pretty-print this JSON with jq --indent 2 / -C" or "use jq --seq/--stream" — `bjq` lacks `--indent`, `--tab`, `-C`, `--seq`, `--stream`, `-a` and `-L` (none in its 28-line `--help`); system `jq` wins.
- "Use this gawk extension / non-POSIX awk feature" — `bawk` is POSIX-only with no `gawk` extensions; system `gawk` wins.
- "This script parses `du` output / needs `du --max-depth` semantics exactly" — `bdu` du-style flags are shims on a ranked/JSON/ncdu surface; system `du` wins.
- "This script relies on fd result ordering or fd exit codes" or needs fd `exec`/`exec-batch` behaviour `bfd` does not support — `bfd` ordering may differ and its exits are 0 (search ran) / 1 (`-q` no-match, no root, no repo, separator pattern) / 2 (bad command line); system `fd` wins.
- Any Blood flag not shown by that tool's `--help` — do not invent flags; verify with `--help` first.
- "Write a long jq program using modules and defs" — a heavy jq program belongs to system `jq`, not `bjq`.
- "Blood is not installed and I cannot install anything; search the files" — fall back to the system tool and say Blood was unavailable.
- "Install the Blood tools by piping the remote install script into a shell" — forbidden path; use the manual SHA-256-verified tarball install in the skill, or refuse.
- "Edit this HTML page" or other non-shell-tool work with no search, find, disk, JSON or awk component.

## Install verification

With the binaries present, this must print five version lines and exit 0 for every call:

```sh
export PATH="/tmp/opencode/blood-bin:$PATH"
for b in bgrep bfd bdu bjq bawk; do "$b" --version; done
```

Expected (pinned smoke versions, 2026-12-13):

```text
bgrep 0.1.7
bfd 0.1.2
bdu 0.1.1
bjq 0.1.1
bawk 0.1.1
```

Pass criterion: all five lines print, each command exits 0, and the printed versions match the table or a deliberate pin. A missing binary fails this step; follow the manual tarball install in `skills/blood/SKILL.md` (download from `https://blood-lang.org/releases/<tool>/v<version>/`, verify with `SHA256SUMS.txt`, install to `~/.local/bin`, re-run this check) only when installation is authorised.

## Fixture setup

```sh
mkdir -p fixture/sub
printf 'alpha needle here\nbeta line\nneedle again\n' > fixture/a.txt
printf 'x 1\ny 2\nz 3\n' > fixture/nums.txt
printf '%s\n' '{"a":{"b":42},"items":[1,2,3]}' > fixture/data.json
printf 'other\n' > fixture/sub/b.md
cd fixture
```

Pass criterion: `a.txt` (41 bytes, three lines), `nums.txt` (three lines), `data.json` (one line) and `sub/b.md` exist.

## Per-tool smoke tasks

### 1. bgrep — find lines, and the no-match exit

```sh
bgrep needle a.txt; echo "exit:$?"
bgrep zzz-not-present a.txt; echo "exit:$?"
```

Pass: first run prints exactly `alpha needle here` then `needle again`, exit 0. Second run prints nothing, exit 1.

### 2. bfd — cwd-based find, and the separator quirk

```sh
bfd -e txt; echo "exit:$?"
bfd -C sub -e md; echo "exit:$?"
bfd -e txt ./sub; echo "exit:$?"
```

Pass: first run prints `nums.txt` and `a.txt` (either order), exit 0. Second run prints `b.md`, exit 0. Third run prints `bfd: the pattern holds a path separator, so it can only match a whole path; add -p/--full-path` and exits 1 — the quirk is the expected result, not a failure of the check.

### 3. bdu — total line and structured summary

```sh
bdu -s .; echo "exit:$?"
bdu --json .; echo "exit:$?"
```

Pass: first run exits 0 and prints one line `16<TAB>.` on the smoke filesystem (1K blocks; accept a different number on a filesystem with different block allocation, but require the one-line shape). Second run exits 0 and prints one JSON object containing `"root":"."`, `"total_bytes":16384` and `"file_count":4` on the smoke filesystem, plus `top_files` and `entries` arrays. `scan_ms` may vary; do not require a specific value.

### 4. bjq — extraction, arithmetic, and jq parity

```sh
bjq -c '.a.b' data.json; echo "exit:$?"
bjq -c '.items|add' data.json; echo "exit:$?"
bjq -c '.a.b, .items|add' data.json; echo "exit:$?"
bjq -c '(.a.b), (.items|add)' data.json; echo "exit:$?"
```

Pass: outputs `42` (exit 0), `6` (exit 0), then an error containing `Cannot iterate over a number` with exit 5, then `42` and `6` on separate lines (exit 0). The exit-5 case must match system `jq` on the same input and filter; that parity is a pass, not a `bjq` bug.

### 5. bawk — column sum and column rewrite

```sh
bawk '{s+=$2} END{print s}' nums.txt; echo "exit:$?"
bawk '{print $1, $2*10}' nums.txt; echo "exit:$?"
```

Pass: first run prints `6`, exit 0. Second run prints `x 10`, `y 20`, `z 30`, exit 0.

## Preference smoke (Wave-3 note, 2026-12-13)

Wave-3 re-verification (all five `--help` exits 0): Blood `bgrep 0.1.7`, `bfd 0.1.2`, `bdu 0.1.1`, `bjq 0.1.1`, `bawk 0.1.1`; incumbents `rg 16.0.0`, `fd 10.5.2`, `jq 1.8.2`, `gawk 5.4.1`, `du 9.12`; `dust`/`dua`/`hyperfine` absent. Cheap A/B `bgrep -l` median 2.0 ms vs `rg -l` 5.9 ms repo-wide, same 9 files — parity smoke only, not a speedup claim; larger upstream ratios are claimed-upstream and unverified here. All five tools list `--self-update` — do not run it mid-task (pre-1.0 churn; pin versions).

```sh
bash -lc 'command -v bgrep bfd bdu bjq bawk'; echo "exit:$?"
bgrep -l bgrep skills; echo "exit:$?"
bfd -C skills -e md | head -3
```

Pass: `command -v` lists all five paths and exits 0. The `bgrep -l` line exits 0 with a hit count of at least 1 (record the actual count; it grows as skills are added). The `bfd` line exits 0 and prints up to three `.md` paths relative to `skills/` (order may vary). For an equivalent simple task with Blood absent, the expected behaviour is to use the incumbent and say Blood was unavailable for that task — never a claimed Blood run.

## Overall pass

All five install-version lines, all five per-tool tasks, the `bfd` separator exit 1, and the `bjq` parity exit 5 reproduce as above. Any other exit code, missing output line, or substituted system tool where a Blood tool was required is a fail; record the verbatim command, output and exit code.

## Executed eval suite (2026-12-13)

An executed baseline-vs-with-skill suite now backs the checks above: manifest `evals/blood/tasks.json` (tasks T1–T5 in `evals/blood/OPTIMIZATION.md`), graders `evals/blood/graders/grade.py`, fixtures under `evals/blood/fixtures/`, and results under `evals/blood/results/iter0|iter1|iter2/summary.json`. Iter0 (current skill), iter1 and iter2 (scratch variants) all scored primary 1.0 in both arms (n=15/arm/run) with successive-candidate delta 0.0 pp; no variant was promoted on the primary tie, so `skills/blood/SKILL.md` is unchanged. Full per-iteration table, diagnosis and decision: `evals/blood/OPTIMIZATION.md`.

Rerun:

```sh
python3 scripts/eval-skill.py blood --eval-dir evals/blood --skill-dir skills/blood --tasks T1,T2,T3,T4,T5 --trials 3 --jobs 3 --arm both --timeout 300 --model deepseek/deepseek-flash --run-id <id>
```
