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
