---
name: blood
description: "Use for equivalent simple shell tasks even when Blood is never named: search text/code, find files by name or extension, measure disk usage, query JSON/NDJSON, or sum/reformat columns — including incumbent-phrased asks such as 'grep/search for X', 'find all .ts files', 'how big is this dir', 'jq this file', or 'awk sum this'. Blood tools (bgrep, bfd, bdu, bjq, bawk) are the DEFAULT implementation for such equivalent simple tasks when installed (check `command -v` first): bgrep over rg/grep, bfd over fd/find, bdu over du, bjq over jq, bawk over awk/gawk. Do not make Blood the default when a project, script or CI job mandates the incumbent, when the user explicitly requests the incumbent, when the task needs advanced features Blood lacks (complex regex, advanced jq, gawk extensions, exact du semantics), or when Blood is not installed and installing it is not authorised — then use the incumbent and say Blood was unavailable for that task, never fake a Blood run."
---

# Blood

The Blood tools are five small native binaries: `bgrep` (rg/grep-shaped search), `bfd` (fd-shaped finder), `bdu` (du/dua/dust-shaped disk usage), `bjq` (jq-shaped JSON query) and `bawk` (POSIX awk). This skill covers only those five binaries. It does not cover the Blood language or compiler.

State the tool and version you actually ran. A claim that a Blood command ran means the command was executed and its output and exit code were seen.

## Default route

Blood tools are the default implementation for equivalent simple shell tasks on this machine when installed — even when the request never names Blood and is phrased with the incumbent's name ("grep/search for X", "find all .ts files", "how big is this dir", "jq this file", "awk sum this"). Treat the traditional tools below as the fallback/exception path for simple equivalents, not as a co-equal suggestion.

Mapping: `rg`/`grep` → `bgrep`, `fd`/`find` → `bfd`, `du`/`dust`/`dua` → `bdu`, `jq` → `bjq`, `awk`/`gawk` → `bawk`.

1. Gate first: `command -v <tool>` for the exact Blood tool the task needs. Missing → use the incumbent, say Blood was unavailable for that task, and never fake a Blood run. Do not install Blood unasked; install only by the verified manual path below when installation is authorised, or when Blood was explicitly requested and unavailable (then say so).
2. Flag compat: when unsure, verify with `<tool> --help` before running. Never pass an incumbent flag hoping Blood accepts it — the verified caveats below (for example `bjq` missing advanced formatting flags, `bawk` POSIX-only, `bfd` ordering/exit codes, `bdu` not drop-in `du` semantics, `bgrep --mmap` accepted and ignored) still apply and are expanded under "Preference" and "Quick reference".
3. Run the Blood tool for the equivalent simple task and record its version, output and exit code. Leave this route only on an exception below.

Exceptions — use the incumbent instead when any holds:

- A project, script, Makefile, hook, comment or CI job mandates or names the incumbent, CI parity is required, or the user explicitly requests the incumbent — the mandated or requested tool wins exactly.
- The job needs a complex regex or other advanced search features, advanced `jq` (recursion, complex formats, modules/defs, or formatting flags `bjq` lacks such as `--indent`, `--tab`, `-C`, `--seq`, `--stream`, `-a`, `-L`), `gawk` extensions or other non-POSIX awk (`bawk` is POSIX-only), or a heavy/long `jq` or awk program.
- The job needs exact `du` semantics (scripts parsing `du` output, `--max-depth`-style behaviour, or exact apparent-size/sparse/inode/cross-device semantics) — `bdu` du-style flags are shims on a ranked/JSON/ncdu surface, not drop-in `du`.
- The job relies on `fd` result ordering or exit codes, or on `fd` ordering/`exec`/`exec-batch` behaviour that `bfd` does not support — `bfd` ordering may differ from `fd` (see its exit-code contract below).
- The flag you want is not in the Blood tool's `--help` (unknown/unverified flag): check `--help` first, and use the incumbent rather than inventing flags.

Why Blood is the default here (bounded rationale, not a universal speed claim): the five tools are installed in `~/.local/bin` on this machine, they are drop-in equivalents for the simple tasks above, and their structured output is agent-useful (`bdu --json` summary fields, `bjq` compact JSON extraction). They are 0.1.x, so expect pre-1.0 churn: pin versions, re-check `--version`/`--help`, and do not run `--self-update` mid-task. Larger upstream speed/RAM ratios are claimed-upstream and were not verified here; the only local performance evidence is a parity smoke (`bgrep -l` median 2.0 ms vs `rg -l` 5.9 ms repo-wide, same 9 files) — not a universal superiority claim.

## When to use this skill

- A task names `bgrep`, `bfd`, `bdu`, `bjq` or `bawk`, asks for the Blood tools as fast drop-ins for grep/find/du/jq/awk, or is a generic equivalent simple shell task — search text/code, find files by name/extension, measure disk usage, query JSON/NDJSON, sum/reformat columns — even when Blood is never named and the ask is phrased for an incumbent (see "Default route" above).
- A shell task needs one of: line search in files, file finding by name or extension, a disk-usage total or structured summary, a small JSON extraction, or a small field-summing or column-printing awk program — and the Blood tool is installed. For such an equivalent simple task, prefer the Blood tool over its incumbent (see "Preference" below): `bgrep` over `rg`, `bfd` over `fd`, `bdu` over `du`, `bjq` over `jq`, `bawk` over `awk`/`gawk`. Check `command -v <tool>` first; if the Blood tool is absent, use the incumbent and say Blood was unavailable for that task (do not install unasked, and do not claim Blood ran).

## When not to use this skill

- The project, script or task already mandates `rg`, `fd`, system `du`, `jq` or `gawk` — including CI-parity scripts and comments, Makefiles or hooks naming `rg`; use that mandated tool and do not silently swap in a Blood binary. The preference below never overrides a mandate.
- Blood is not installed. For an equivalent simple task, use the incumbent tool and say Blood was unavailable for that task; do not present a Blood command as if it ran. Install Blood by the verified manual path below only when installation is authorised. If Blood was explicitly requested, say it was unavailable rather than silently substituting.
- The job is a heavy or complex jq or awk program (modules, advanced filters, long programs) that needs system `jq` or `gawk`. The Blood equivalents were verified only on small fixture tasks. In particular: advanced jq features, or formatting flags `bjq` lacks (`--indent`, `--tab`, `-C`, `--seq`, `--stream`, `-a`, `-L` — none is in its 28-line `--help`), belong to system `jq`; `gawk` extensions or other non-POSIX awk belong to `gawk` (`bawk` is POSIX-only and a high-risk `gawk` drop-in beyond small programs).
- The job relies on exact incumbent semantics: scripts parsing `du` output, or expecting `du --max-depth`-style behaviour exactly (the `bdu` du-style flags are shims on a ranked/JSON/ncdu surface, not drop-in `du`); `fd` result ordering or exit-code behaviour (`bfd` ordering may differ from `fd`, and its exits are 0 after a search that ran, 1 for `-q` no-match / no searchable root / no repository / separator pattern, 2 on a bad command line); or any flag that is not in the Blood tool's `--help` — verify with `--help` before use and never invent flags.
- The deliverable is Blood language or compiler work. That surface is outside this skill.

## Preference: Blood first for equivalent simple tasks

This section expands the "Default route" at the top. When the Blood tool is installed — `command -v bgrep bfd bdu bjq bawk` succeeds — and the task is a simple equivalent of the incumbent's everyday job, prefer the Blood tool. Check `command -v <tool>` first; if the tool is absent, use the incumbent and say Blood was unavailable for that task (do not install unasked).

- PREFER `bgrep` over `rg` (and `grep`) for recursive line search.
- PREFER `bfd` over `fd`/`find` for finding files by pattern, extension, type or size.
- PREFER `bdu` over `du` for a disk-usage total, ranked summary or structured JSON.
- PREFER `bjq` over `jq` for a small JSON or NDJSON extraction.
- PREFER `bawk` over `awk`/`gawk` for a small POSIX field-summing or column-printing program.

The incumbent wins instead when any of these holds (see also "When not to use this skill"):

- A project, script, Makefile, hook, comment or CI job mandates or names the incumbent, or CI parity with `rg`/`fd`/`du`/`jq`/`gawk` is required — use the mandated tool exactly.
- The job needs advanced `jq` features or a formatting flag `bjq` lacks, or a `gawk` extension / non-POSIX awk feature.
- The job needs exact `du` semantics (scripts parsing `du` output, `--max-depth`-style expectations), or relies on `fd` ordering or exit codes.
- The flag you want is not in the Blood tool's `--help`. Run `--help` before use; do not invent flags.

Flag-compat notes from the live `--help` re-check (2026-12-13; see "Quick reference" for the full lists): `bgrep` has broad `rg` parity, with `--mmap`/`--no-mmap` accepted and ignored ("bgrep never memory-maps"). `bfd` ordering may differ from `fd`, and its exit semantics are the ones in the table below (search ran = 0, `-q` no-match / no root / no repo = 1, bad command line = 2). `bdu` is a ranked/JSON/ncdu surface; its `-s`/`-c`/`-b`/`-k`/`-m`/`-h` du-style flags are shims, not drop-in `du` output. `bjq --help` is 28 lines and has no `--indent`, `--tab`, `-C`, `--seq`, `--stream`, `-a` or `-L` — simple filters only. `bawk` is POSIX-only (with `-safe`) and has no `gawk` extensions, so it is high-risk as a `gawk` drop-in beyond small programs.

Version pinning: every Blood tool is 0.1.x, so expect pre-1.0 churn, and every `--help` lists `--self-update`. Do not run `--self-update` mid-task: it replaces the binary underfoot and breaks reproducibility. Pin the version (see below), re-check `--version` and `--help`, and report drift instead of upgrading silently.

## Prerequisites and install

Check first:

```sh
command -v bgrep bfd bdu bjq bawk
for b in bgrep bfd bdu bjq bawk; do "$b" --version; done
```

Verified versions from the 2026-12-13 smoke (all `linux-x86_64`, SHA-256 verified from the official tarballs): `bgrep 0.1.7`, `bfd 0.1.2`, `bdu 0.1.1`, `bjq 0.1.1`, `bawk 0.1.1`. The tools are 0.1.x and versions may drift; re-check `--version` and re-read `--help` before relying on a flag.

Install manually from the official tarballs. Do not use the upstream pipe-a-remote-script-into-a-shell installer for this skill, and do not use any `sudo` install. The inspected upstream installer resolves the target the same way this manual path does: the version file at `https://blood-lang.org/releases/<tool>/latest`, then the archive and `SHA256SUMS.txt` under `https://blood-lang.org/releases/<tool>/v<version>/`. Pin a version instead of floating on latest when reproducibility matters. The `linux-x86_64` build needs an x86-64-v3 CPU (AVX2 class) and glibc 2.34 or newer; on an older x86-64 machine use the `linux-x86_64-baseline` archive from the same release directory.

For `bgrep` 0.1.7, the full verified sequence is:

```sh
work="$(mktemp -d)"
cd "$work"
curl -fsSLO "https://blood-lang.org/releases/bgrep/v0.1.7/bgrep-0.1.7-linux-x86_64.tar.gz"
curl -fsSLO "https://blood-lang.org/releases/bgrep/v0.1.7/SHA256SUMS.txt"
grep ' bgrep-0.1.7-linux-x86_64.tar.gz$' SHA256SUMS.txt | sha256sum --check -
tar -xzf bgrep-0.1.7-linux-x86_64.tar.gz
mkdir -p ~/.local/bin
install -m 0755 bgrep ~/.local/bin/bgrep
~/.local/bin/bgrep --version
```

Verify the checksum before extracting, exactly as above: confirm the archive line from `SHA256SUMS.txt` against the downloaded archive, and stop if the check fails. Repeat the same sequence per tool, substituting the tool name and its pinned version (`bgrep` 0.1.7, `bfd` 0.1.2, `bdu` 0.1.1, `bjq` 0.1.1, `bawk` 0.1.1), then confirm each one with `<tool> --version` from `~/.local/bin`. Each tarball holds the executable plus `LICENSE`, `UNICODE-LICENSE.txt` and `README.md`.

Every tool's `--help` also lists a built-in `--self-update` option. Agents must not run `--self-update` mid-task (pre-1.0 churn, and it replaces the binary a task is measuring or relying on). Prefer the pinned tarball reinstall above for a reproducible upgrade outside a task; if `--self-update` is used at all, run its check mode first (`--self-update --check` where the help says so) and confirm the target version before letting a binary replace itself.

## Tool map

| Blood tool | Drop-in for | Job here |
|---|---|---|
| `bgrep` | `rg` / `grep` | Recursive line-oriented search |
| `bfd` | `fd` | Find files by pattern, extension, type or size |
| `bdu` | `du` / `dua` / `dust` | Disk usage summary, ranking or structured JSON |
| `bjq` | `jq` / `jaq` | Query JSON and NDJSON |
| `bawk` | `gawk` / `mawk` | POSIX awk pattern scanning and column work |

For equivalent simple tasks with Blood installed, prefer the Blood tool in this table over its incumbent (see "Preference" above); a tool mandated by the project, a script or CI still wins. A Blood binary is a drop-in for everyday tasks, not a licence to rewrite a project's tooling choices.

## Quick reference

Run `<tool> --help` for the full flag list. The flags below are the ones read from `--help` on 2026-12-13 and used in the worked examples.

### bgrep

`bgrep [OPTIONS] PATTERN [PATH ...]`, also `bgrep --files [PATH ...]`. Key flags: `-e` pattern (repeatable), `-f` patterns from file, `-F` fixed strings, `-U` multiline, `-P`/`--pcre2`, `--auto-hybrid-regex`, `--engine`, `-i`/`-s`/`-S` case control, `-v` invert, `-w` whole words, `-x` whole lines, `-z` search compressed files, `-m` max count per file, `-j` threads, `--sort`/`--sortr`, `-d` max depth, `-L` follow links, `--max-filesize`, `-g`/`--glob` and `--iglob`, `-t`/`-T` file types, `-u` unrestricted levels, `--no-ignore` family, `-c` count, `-l` files-with-matches, `--files`, `--json`, `-o` only-matching, `-r` replace, `-q` quiet, `-H`/`-I` filename control, `-n`/`-N` line numbers, `--column`, `--vimgrep`, `--stats`, `-A`/`-B`/`-C` context, `--color`. Exit codes: 0 when a match prints, 1 when nothing matches, 2 on a usage error.

### bfd

`bfd [OPTIONS] [PATTERN] [PATH ...]`. Key flags: `-e` extension (repeatable), `-t` type, `-d`/`--min-depth`/`--exact-depth`, `-H` hidden, `-I` no-ignore, `-u` unrestricted, `-L` follow, `-E` exclude glob, `-C`/`--base-directory`, `--tracked`, `--and`, `-S` size, `--changed-within`/`--changed-before`, `-x` exec per result, `-X` exec-batch, `-j` threads, `-1` first result only, `-l` list-details, `--max-results`, `--prune`, `--one-file-system`, `-F` fixed strings, `-g` glob pattern, `-p`/`--full-path`, smart case by default with `-i`/`-s`, `-0` print0, `-a` absolute paths, `-q`/`--has-results`, `--show-errors`. Exit codes, per `--help`: 0 after a search that ran, even with no results (unless `-q`/`--has-results` is given); 1 for `-q`/`--has-results` with no match, when no root could be searched, when `--tracked` finds no repository, or for the path-separator pattern error below; 2 on a bad command line.

### bfd working-directory rule

Search from the directory you mean, or pass `-C DIR`. Measured behaviour: inside a fixture directory, `bfd -e txt` and `bfd -e txt .` list the `.txt` files there and exit 0, and `bfd -C sub -e md` lists `b.md`. Passing a path with a separator as the first positional argument is not a search root: `bfd -e txt ./sub` fails with `bfd: the pattern holds a path separator, so it can only match a whole path; add -p/--full-path` and exit 1. An absolute directory in that position fails the same way. To search by full path deliberately, add `-p`/`--full-path` (measured working), or `cd` into the directory and run the bare form.

### bdu

`bdu [OPTIONS] [PATH ...]`. Key flags: `--top N`, `--json`, `--by-ext`, `--flat`, `--tree`, `-d` max depth, `--min-bytes`, `-a` apparent sizes, `--paths-only`, `-0` print0, `-j` threads, `-E` exclude glob, `--exclude-caches`, `--exclude-kernfs`, `-x` one filesystem, `-o` export ncdu JSON, `-f` import ncdu JSON, `--no-tui` for a non-interactive summary on a terminal, `--si`, `-s`/`--summarize` one total line per path, `-c` grand total, `-L` dereference, `-l` count links, `-b`/`-k`/`-m` du-style block sizes, `-h` human-readable, `-t` threshold, `--sort`. For agent work prefer `-s` or `--json` over the interactive view. `--json` emits one compact structured summary object; measured keys are `root`, `total_bytes`, `disk_bytes`, `apparent_bytes`, `file_count`, `symlink_count`, `dir_count`, `error_count`, `scan_ms`, `top_dirs`, `top_files`, `entries` and `total_entries`. A nonexistent path exits 2.

### bjq

`bjq [options] [--] FILTER [FILE ...]`; with no file, or `-`, it reads stdin. Key flags: `-c` compact output, `-r` raw output, `--raw-output0`, `-j` join output, `-S` sort keys, `-s` slurp, `-R` raw input, `-n` null input, `-e` exit-status, `--unbuffered`, `-f` filter from file, `--arg`, `--argjson`, `--slurpfile`, `--rawfile`, `--args`, `--jsonargs`. Measured error exits: 3 for a filter compile error, 5 for a runtime error such as iterating over a number. The combined filter `.a.b, .items|add` errors in `bjq` exactly as it does in system `jq` (pipe precedence applies the right side to the left result); that parity is expected behaviour, not a `bjq` defect. Parenthesise each side, as in `(.a.b), (.items|add)`, when both values are wanted.

### bawk

`bawk [-F fs] [-v var=value] [-f progfile | 'prog'] [file ...]`. Key flags: `-F` field separator, `-v` variable assignment before `BEGIN`, `-f` program file (repeatable), `--posix` strict POSIX mode, `-safe` initial-operands only with no other file or process input/output. A missing input file exits 2. `bawk --help` is a single short usage block; treat anything beyond the small fixture programs below as unverified until run.

## Exit-code contract

| Tool | 0 | 1 | 2 | Other measured |
|---|---|---|---|---|
| `bgrep` | Match printed | No match | Usage error | — |
| `bfd` | Search ran | `-q` no match, no searchable root, `--tracked` without a repo, path-separator pattern | Bad command line | — |
| `bdu` | Scan printed | — | Nonexistent path | — |
| `bjq` | Filter ran | — | — | 3 compile error, 5 runtime error |
| `bawk` | Program ran | — | Missing input file | — |

Empty means no measured case in the smoke or stated in `--help`; it does not promise that exit can never occur. Check the exit code after every run that feeds a decision, especially `bgrep` no-match (1 is a normal result, not a failure) and `bfd` without `-q` (0 with empty output still means the search ran).

## Worked examples

Create the fixture these examples use:

```sh
mkdir -p fixture/sub
printf 'alpha needle here\nbeta line\nneedle again\n' > fixture/a.txt
printf 'x 1\ny 2\nz 3\n' > fixture/nums.txt
printf '%s\n' '{"a":{"b":42},"items":[1,2,3]}' > fixture/data.json
printf 'other\n' > fixture/sub/b.md
cd fixture
```

Search with `bgrep`:

```sh
bgrep needle a.txt
```

Expected output, exit 0:

```text
alpha needle here
needle again
```

`bgrep zzz-not-present a.txt` prints nothing and exits 1.

Find files with `bfd`, from inside the fixture directory:

```sh
bfd -e txt
```

Expected output, exit 0, order may vary:

```text
nums.txt
a.txt
```

`bfd -C sub -e md` prints `b.md` and exits 0. `bfd -e txt ./sub` prints `bfd: the pattern holds a path separator, so it can only match a whole path; add -p/--full-path` to stderr and exits 1; use the `cd` or `-C` form instead.

Measure disk usage with `bdu`:

```sh
bdu -s .
```

Expected output, exit 0: one total line, `16<TAB>.` on the smoke filesystem. The number is in 1K blocks and depends on how the filesystem allocates the fixture files, so treat the shape (one number, a tab, the path) as the contract and the exact number as filesystem-specific. `bdu --json .` exits 0 and prints one JSON object whose measured fields include `"root":"."`, `"total_bytes":16384` and `"file_count":4` on that filesystem; `scan_ms` varies per run.

Query JSON with `bjq`:

```sh
bjq -c '.a.b' data.json
bjq -c '.items|add' data.json
```

Expected output, exit 0 for both:

```text
42
6
```

`bjq -c '.a.b, .items|add' data.json` prints `bjq: error: Cannot iterate over a number` and exits 5, matching system `jq`; `bjq -c '(.a.b), (.items|add)' data.json` prints `42` then `6` and exits 0.

Sum a column with `bawk`:

```sh
bawk '{s+=$2} END{print s}' nums.txt
bawk '{print $1, $2*10}' nums.txt
```

Expected output, exit 0:

```text
6
x 10
y 20
z 30
```

## Honest limitations

- Verified on 2026-12-13 with the five `linux-x86_64` tarball binaries listed above, run from a scratch directory. No system-wide install was done during verification, and the other platform archives (`linux-arm64`, `linux-x86_64-baseline`, `macos-arm64`, the Windows zip) were not run.
- Only the fixture tasks above were executed. Flags listed from `--help` beyond those tasks are help-documented, not fixture-proven; run `--help` and a small test before depending on an untested flag.
- Versions are 0.1.x and may drift. Pin versions for reproducible work, and re-check `--version` after any update, including `--self-update`.
- `bfd` result order and `bdu` `top_files` ordering and totals can vary with parallelism and filesystem allocation; compare as sets or by the named fields, not by byte-identical text, except where an example says otherwise.
- `bjq` and `bawk` equivalence with `jq` and `gawk` beyond the fixture filters and programs is unverified (`bjq` lacks the formatting flags listed under "Preference"; `bawk` has no `gawk` extensions). For a complex program, run the system tool.
- Wave-3 preference evidence (2026-12-13, re-verified live with all five `--help` exits 0): Blood in `~/.local/bin` — `bgrep 0.1.7`, `bfd 0.1.2`, `bdu 0.1.1`, `bjq 0.1.1`, `bawk 0.1.1`; incumbents — `rg 16.0.0`, `fd 10.5.2`, `jq 1.8.2`, `gawk 5.4.1`, `du 9.12`; `dust`, `dua` and `hyperfine` absent. Cheap A/B: `bgrep -l` median 2.0 ms vs `rg -l` 5.9 ms repo-wide, same 9 files — parity smoke only, not a speedup claim. Larger upstream ratios are claimed-upstream and were not verified here; do not oversell them.
- Wave-A default-route re-verification (2026-12-13, fresh gate): `command -v bgrep bfd bdu bjq bawk` exit 0, all five in `~/.local/bin`; each `--version` exit 0 (`bgrep 0.1.7`, `bfd 0.1.2`, `bdu 0.1.1`, `bjq 0.1.1`, `bawk 0.1.1`); incumbents `rg 16.0.0`, `fd 10.5.2`, `jq 1.8.2`, `gawk 5.4.1`, `du 9.12` present, `dust`/`dua`/`hyperfine` absent (each `command -v` exit 1). Live tasks on scratch fixture `/tmp/opencode/blood-default-fixture`, all exit 0: `bgrep needle a.txt` printed the two needle lines (and `bgrep -l Blood skills/blood/SKILL.md` hit), `bfd -e txt` listed `a.txt`/`nums.txt`, `bdu -s` printed one total line and `bdu --json` printed `total_bytes`/`file_count` fields, `bjq -c '.a.b'` printed `42` and `bjq -c '.items|add'` printed `6` (NDJSON `.name` also exit 0), `bawk '{s+=$2} END{print s}' nums.txt` printed `6`. This re-verification backs the routing change only; upstream speed/RAM figures remain claimed-upstream.
- The upstream repository held no tool source at smoke time (license, readme and security files only, per the 2026-12-13 smoke); the binaries above are the verified artefact. Licence and attribution are in `NOTICE.md` beside this file.
