# NOTICE — rift (original skill, measured)

| Item | Value |
|---|---|
| This port | `skills/rift/SKILL.md` (this directory) |
| Upstream repository | `anomalyco/rift` — https://github.com/anomalyco/rift |
| Upstream package | npm `rift-snapshot` 0.0.13, bin `rift` |
| Licence | **None found — verify before reuse.** No licence file or licence declaration was found for the upstream repo/package at port time (measured in the Wave-1 smoke search). No licence text is reproduced here because none was found. Do not reuse or redistribute upstream code or text on the basis of this NOTICE; verify the current upstream licence terms first. |
| Port date | 2026-12-13 |
| Port type | Original skill text written from measured command facts. No upstream code or documentation text was copied beyond brief command facts (command names, flags, and exit codes from `--help` and measured runs). |

## Licence flag

Upstream licence: none found. That is a blocker for copying upstream material, not a permission. This skill therefore contains only original prose and short command examples taken from the tool's own `--help` surface and the measured smoke cycle. Before reusing upstream rift code or text in any project or redistribution, check the upstream repository and the npm package for a licence and comply with whatever terms apply. If a licence appears upstream later, update this file with its exact terms.

## Porting decisions

- Wrote `skills/rift/SKILL.md` as original text for this repo: purpose (parallel-agent CoW workspaces), the verified install channel, the filesystem prerequisite, the full init/create/list/remove/gc/ancestors cycle, the inode-replacement gotcha, the isolation proof pattern, and the prefer-rift / fall-back-to-git-worktree rule.
- Frontmatter `name: rift` with a description stating when to use the skill, the verified scope (btrfs pass, tmpfs fail), the key CoW-filesystem caveat, and the git-worktree fallback.
- Host-neutral edits: paths are home-relative (`~/.local/bin/rift`, `~/rift-smoke/repo`) or repo-relative; no absolute home paths appear in the skill, this NOTICE, or the eval checklist. No pipe-into-a-shell install is used or instructed.
- Code snippets carry no comments (repo rule).
- Excluded, deliberately: all upstream source code, documentation prose, binaries, and plugin/editor integration material. No `rift` binary is bundled in this repo. The skill is prose only.
- The upstream homepage/repository URL is named for provenance only; nothing in this repo depends on fetching it at runtime.

## Verification — measured smoke summary (2026-12-13)

Wave-1 measured smoke, then a cheap Wave-2 live recheck at port time:

- Install: `npm install -g --prefix ~/.local rift-snapshot` exit 0 (`added 1 package`); binary at `~/.local/bin/rift`; `npm list -g --prefix ~/.local rift-snapshot` exit 0 printing `rift-snapshot@0.0.13`. There is no `--version` flag: `rift --version` exit 2. `rift --help` and every subcommand `--help` (`init`, `create`, `list`, `remove`, `gc`, `ancestors`) exit 0.
- Full cycle PASS on btrfs scratch `~/rift-smoke/repo`: `rift init` exit 0 (replaces the directory inode — re-`cd` required before further commands); `rift list` exit 0 empty; `rift create --name smoke1` exit 0, committed file present in the workspace under the sibling `.rifts/<repo>/smoke1`; `rift ancestors` inside the workspace exit 0 printed the main repo path; editing the file inside the workspace left the workspace dirty while the main repo's `git status` stayed clean (isolation proven); `rift remove <workspace>` exit 0 moved it to trash and `rift list` was empty; `rift gc` exit 0 deleted the trash. Main repo clean and its file unchanged at every check. All steps exit 0.
- Fail by design on tmpfs: a scratch repo on `/tmp` (tmpfs) gave `rift init` exit 1, reflink unsupported (os error 95), and no `.rift` marker was created. `rift list`/`rift create` there also failed because no workspace had been initialized.
- Wave-2 recheck at port time: `command -v rift` exit 0, `rift --help` exit 0 listing `shell-init/init/create/remove/list/ancestors/gc/help`, `npm list -g --prefix ~/.local rift-snapshot` exit 0 (`rift-snapshot@0.0.13`), subcommand `--help` for `init/create/list/remove/gc/ancestors` each exit 0.

## Unverified — do not report as working

- Every filesystem except btrfs (measured pass) and tmpfs (measured fail): ext4 and other filesystems unverified; XFS/FICLONE capability is upstream-claimed, not measured here. Probe each new filesystem with a scratch cycle first.
- CoW speed or size advantage over `git worktree`: claimed upstream, no benchmark measured (tiny smoke repo only).
- Hooks (`--no-hooks` flags exist in `--help`; no hook flow exercised), `rift shell-init`, and the editor/plugin integration.
- Detached-HEAD handling and preservation of uncommitted/index state on `rift create`.
- macOS and Windows behaviour.