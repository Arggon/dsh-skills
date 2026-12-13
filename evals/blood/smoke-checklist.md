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

## Should not trigger

- "This project searches with rg; use rg exactly as the scripts do" — the project tool wins over the Blood drop-in.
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

## Overall pass

All five install-version lines, all five per-tool tasks, the `bfd` separator exit 1, and the `bjq` parity exit 5 reproduce as above. Any other exit code, missing output line, or substituted system tool where a Blood tool was required is a fail; record the verbatim command, output and exit code.
