# NOTICE — blood skill

## Upstream source

- Project: Blood tools (`bgrep`, `bfd`, `bdu`, `bjq`, `bawk`) from `anomalyco/blood`.
- Repository: https://github.com/anomalyco/blood
- Release site: https://blood-lang.org — per-tool release directories under `releases/<tool>/v<version>/`, each holding `<tool>-<version>-<target>.tar.gz` archives and `SHA256SUMS.txt`. The per-tool version is also published at `releases/<tool>/latest`.

## Licence

MIT License, Copyright (c) 2026 Anomaly — as shipped in the `LICENSE` file inside each verified tarball (identical licence head in all five).

This skill redistributes no binaries and no upstream source. Each release tarball also ships a `UNICODE-LICENSE.txt` for the binary distribution; that file is not reproduced here because no Unicode data is included in this skill. Consult the tarball for the binary licence text.

## Provenance of this skill

Original writing for this repository, based solely on live-verified evidence: each binary's `--version` and `--help` output and a five-tool fixture smoke, measured on 2026-12-13. It is not a port of an upstream skill; the upstream repository contained no skill at verification time. No upstream text is copied beyond short flag and usage facts needed to operate the tools.

## Versions verified 2026-12-13

Target `linux-x86_64`, SHA-256 verified against the release `SHA256SUMS.txt` before extraction:

| Tool | Version | Archive |
|---|---|---|
| `bgrep` | 0.1.7 | `bgrep-0.1.7-linux-x86_64.tar.gz` |
| `bfd` | 0.1.2 | `bfd-0.1.2-linux-x86_64.tar.gz` |
| `bdu` | 0.1.1 | `bdu-0.1.1-linux-x86_64.tar.gz` |
| `bjq` | 0.1.1 | `bjq-0.1.1-linux-x86_64.tar.gz` |
| `bawk` | 0.1.1 | `bawk-0.1.1-linux-x86_64.tar.gz` |

Versions are 0.1.x and may drift; `--version` on the installed binary is authoritative.

## Preference evidence — Wave-3 note (2026-12-13)

Re-verified live on 2026-12-13 (all five `--help` exits 0): `bgrep 0.1.7`, `bfd 0.1.2`, `bdu 0.1.1`, `bjq 0.1.1`, `bawk 0.1.1` in `~/.local/bin`; incumbents `rg 16.0.0`, `fd 10.5.2`, `jq 1.8.2`, `gawk 5.4.1`, `du 9.12`; `dust`/`dua`/`hyperfine` absent. The skill now prefers each Blood tool over its incumbent for equivalent simple tasks when installed (`command -v` first; when absent, use the incumbent and say Blood was unavailable for that task), with the exceptions listed in `SKILL.md` (project/CI-mandated tool, advanced `jq` or formatting flags `bjq` lacks, `gawk` extensions, exact `du` semantics, `fd` ordering/exit codes, flags not in `--help`). Cheap A/B: `bgrep -l` median 2.0 ms vs `rg -l` 5.9 ms repo-wide, same 9 files — parity smoke only, not a speedup claim. Larger upstream ratios remain claimed-upstream and unverified here. All five tools list `--self-update`; agents must not run it mid-task (pre-1.0 churn, pinned installs for reproducibility).

## Local routing decision — Blood tools as default route (2026-12-13)

- User decision 2026-12-13: the Blood tools (`bgrep`, `bfd`, `bdu`, `bjq`, `bawk`) are the default route for generic equivalent simple shell tasks on this machine. This is a local routing override on top of the port above; it does not change any upstream mechanics, and the upstream licence/attribution text above is preserved unchanged (MIT License, Copyright (c) 2026 Anomaly; this port is not relicensed).
- `SKILL.md` frontmatter `description` now leads with generic triggers (search text/code, find files by name/extension, measure disk usage, query JSON/NDJSON, sum/reformat columns) even when Blood is never named, including incumbent-phrased asks ("grep/search for X", "find all .ts files", "how big is this dir", "jq this file", "awk sum this") instead of leading with Blood-tool naming. The exceptions are stated in the description itself: a project/script/CI-mandated incumbent; an explicit user request for the incumbent; advanced features Blood lacks; and Blood not installed / not authorised to install (use the incumbent and say Blood was unavailable for that task, never fake a Blood run). A "Default route" section near the top of `SKILL.md` states the `command -v <tool>` gate -> `--help` flag-compat check -> Blood run -> leave-only-on-exception order (mapping `rg`/`grep` -> `bgrep`, `fd`/`find` -> `bfd`, `du`/`dust`/`dua` -> `bdu`, `jq` -> `bjq`, `awk`/`gawk` -> `bawk`); the traditional tools are the fallback/exception path, not a co-equal suggestion, for equivalent simple tasks.
- Live gate re-run for this decision (2026-12-13, fresh shell): `bash -lc 'command -v bgrep bfd bdu bjq bawk'` exit 0, listing `~/.local/bin/bgrep`, `~/.local/bin/bfd`, `~/.local/bin/bdu`, `~/.local/bin/bjq`, `~/.local/bin/bawk`. Each `--version` exit 0: `bgrep 0.1.7`, `bfd 0.1.2`, `bdu 0.1.1`, `bjq 0.1.1`, `bawk 0.1.1` (unchanged from the pins above; `--version` on the installed binary remains authoritative). Incumbents present: `rg 16.0.0`, `fd 10.5.2`, `jq 1.8.2`, `gawk 5.4.1`, `du 9.12`; `dust`, `dua` and `hyperfine` absent (each `command -v` exit 1). All five `--help` exits 0; `bjq --help` is 28 lines, consistent with the missing-advanced-flags caveat in `SKILL.md`.
- Five-tool live tasks for this decision (2026-12-13, scratch fixture `/tmp/opencode/blood-default-fixture`, all exit 0): `bgrep needle a.txt` printed `alpha needle here` / `needle again` (and `bgrep -l Blood skills/blood/SKILL.md` hit that file); `bfd -e txt` from the fixture listed `nums.txt` and `a.txt`; `bdu -s <fixture>` printed one total line (`20<TAB>/tmp/opencode/blood-default-fixture`) and `bdu --json <fixture>` exit 0 with `root`/`total_bytes:20480`/`file_count:5` fields; `bjq -c '.a.b' data.json` printed `42`, `bjq -c '.items|add' data.json` printed `6`, NDJSON `bjq -c '.name' data.ndjson` printed `"alpha"`/`"beta"`; `bawk '{s+=$2} END{print s}' nums.txt` printed `6` and `bawk '{print $1, $2*10}' nums.txt` printed `x 10`/`y 20`/`z 30`.
- Performance honesty for this decision: the grounded rationale is that the tools are installed here in `~/.local/bin`, they are drop-in equivalents for the simple tasks above, and their structured output (`bdu --json`, `bjq`) is agent-useful, with a 0.1.x maturity caveat (pin versions, re-check `--version`/`--help`, no `--self-update` mid-task). Larger upstream speed/RAM ratios are claimed-upstream and were not verified here; the only local evidence remains the parity smoke (`bgrep -l` median 2.0 ms vs `rg -l` 5.9 ms repo-wide, same 9 files). No universal superiority claim is made.
- Still unverified beyond the fixture/repo tasks above: Blood flags beyond those exercised are help-documented, not fixture-proven; the other platform archives were not run. The verified flag-compat caveats in `SKILL.md` are unchanged by this routing decision (`bjq` missing advanced flags, `bawk` POSIX-only, `bfd` ordering/exit codes, `bdu` not drop-in `du` semantics, `bgrep --mmap` accepted and ignored).
