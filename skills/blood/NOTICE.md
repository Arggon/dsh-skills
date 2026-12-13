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

Re-verified live on 2026-12-13 (all five `--help` exits 0): `bgrep 0.1.7`, `bfd 0.1.2`, `bdu 0.1.1`, `bjq 0.1.1`, `bawk 0.1.1` in `~/.local/bin`; incumbents `rg 16.0.0`, `fd 10.5.2`, `jq 1.8.2`, `gawk 5.4.1`, `du 9.12`; `dust`/`dua`/`hyperfine` absent. The skill now prefers each Blood tool over its incumbent for equivalent simple tasks when installed (`command -v` first, silent fallback to the incumbent when absent), with the exceptions listed in `SKILL.md` (project/CI-mandated tool, advanced `jq` or formatting flags `bjq` lacks, `gawk` extensions, exact `du` semantics, `fd` ordering/exit codes, flags not in `--help`). Cheap A/B: `bgrep -l` median 2.0 ms vs `rg -l` 5.9 ms repo-wide, same 9 files — parity smoke only, not a speedup claim. Larger upstream ratios remain claimed-upstream and unverified here. All five tools list `--self-update`; agents must not run it mid-task (pre-1.0 churn, pinned installs for reproducibility).
