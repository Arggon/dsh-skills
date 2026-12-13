---
name: rift
description: "Use when parallel agents need isolated copy-on-write workspaces from one git repo (rift init/create/list/remove/gc/ancestors; verified full cycle on btrfs, fails on tmpfs with os error 95) and prefer rift over manual git worktree when a CoW-capable filesystem is available and workspace speed or isolation matters. Fall back to git worktree when rift init fails, on tmpfs, on an unverified filesystem, or when the project mandates worktrees. Not for a single sequential edit with no isolation need."
---

# rift

rift creates isolated copy-on-write (CoW) workspaces from a git repo so parallel agents can work in separate trees without each agent making a full copy or sharing one working directory. Measured on this machine: a full init/create/edit/remove/gc cycle passed on btrfs and edit isolation held (workspace dirty, main repo clean). The same init failed on tmpfs by design, because tmpfs offers no CoW reflink.

Paths this skill names in examples are relative to the project repo being workspaced (the working directory), not to this skill. This skill bundles no scripts of its own.

## When to use this skill

- Use when several agents (or several attempts) must edit the same repo at once, when a risky change should be tried in a throwaway workspace, or when workspace creation speed and isolation matter and a CoW filesystem is available.
- Prefer rift over manual `git worktree` when all of these hold: `rift init` succeeds on that filesystem, the repo lives on a CoW-capable filesystem (see Prerequisites), and the project does not mandate git worktrees.
- Fall back to `git worktree` when `rift init` fails, when the repo or scratch is on tmpfs, on any filesystem where rift has not been verified, or when the project mandates worktrees. Do not force rift on a filesystem that rejects it.

## Prerequisites — a CoW filesystem, stated honestly

- **A filesystem with Linux CoW reflinks (FICLONE-class), or btrfs.** Verified on this machine 2026-12-13: btrfs passed the full cycle; tmpfs failed `rift init` with exit 1 and `Operation not supported (os error 95)` (no CoW reflink support). XFS and other FICLONE-capable filesystems are the upstream-claimed class, but only btrfs was measured here.
- **Ext4 and other filesystems are unverified.** Do not trust rift on a new filesystem because it worked on btrfs. Probe with a scratch repo on that filesystem first (see the eval checklist), and only use it on a real project once a scratch init/create/remove/gc cycle passes there.
- **Check the filesystem where the repo actually lives**, not where a scratch dir happens to be. A repo under `/tmp` on tmpfs cannot be workspaced by rift even if btrfs is available elsewhere on the host.
- A git repo with at least one commit is the measured shape: the smoke started from a committed file and found it present in the created workspace.

## Install (verified channel)

```sh
npm install -g --prefix ~/.local rift-snapshot
command -v rift
npm list -g --prefix ~/.local rift-snapshot
rift --help
```

- Install verified 2026-12-13: `npm install -g --prefix ~/.local rift-snapshot` exit 0, binary at `~/.local/bin/rift`, package `rift-snapshot@0.0.13`.
- **There is no `--version` flag.** `rift --version` exits 2 with `error: unexpected argument '--version'`. Check the version with `npm list -g --prefix ~/.local rift-snapshot` (exit 0, prints `rift-snapshot@0.0.13`) instead — do not report exit 2 from `--version` as an install failure.
- `rift --help` exits 0 and lists `shell-init`, `init`, `create`, `remove`, `list`, `ancestors`, `gc`, and `help`. Each subcommand `--help` also exits 0; run `rift <command> --help` for its options before first use on a new version.
- No pipe-into-a-shell install is used or needed.

## Full cycle

Run from the repo root. The measured cycle, in order:

Cycle checklist — run in this order and do not skip a gate:

0. Commit as found: commit the files already in the repo exactly as they are. Do not rewrite, normalize, or recreate a file's contents to make the initial commit, and record the committed baseline with `git rev-parse HEAD:<file>` before creating any workspace — isolation later is proved against that recorded HEAD content.
1. Check the filesystem where the repo actually lives (`df -T .`): proceed only on btrfs or another filesystem where a scratch rift cycle has passed; on tmpfs or an unverified filesystem, fall back to git worktree and stop.
2. `rift init`, then re-`cd` into the repo before any other command (see Gotchas: init replaces the directory inode).
3. `rift list` (expect empty), then `rift create --name <workspace>` for each workspace needed.
4. Edit only inside a created workspace, never in the main repo copy; run `rift ancestors` inside the workspace to confirm its parent is the main repo.
5. Isolation proof: the workspace shows the edit (`git -C <workspace> status --short`) while in the main repo the file still hashes to the recorded HEAD value (`git rev-parse HEAD:<file>` equals `git hash-object <file>`) and `git status --porcelain -- <file>` is empty.
6. Cleanup gate: `rift remove <workspace>` for each workspace, then `rift gc`, then confirm `rift list` is empty and the trash under `.rifts/<repo>/.trash` holds no entries. Removal alone is only trash — cleanup is not done until gc has run and that check passes.
7. Report gate: write the report from this template, with explicit lines `tool_used=<name>`, `commands_used=<commands>`, `mainstatus=clean`, and `cleanup=done`. `commands_used` must spell out every rift step you ran, in order, including the first one: `rift init`, then each `rift create`, the isolation-proof commands, each `rift remove`, and finally `rift gc`. If any of those commands is missing from the list, the report is incomplete — rewrite it from your shell history before finishing.

```sh
rift init
rift list
rift create --name smoke1
rift list
```

1. `rift init` initializes the repo (optionally `rift init <path>` or `rift init --here`, per `rift init --help`). On btrfs it converts the directory to a subvolume and **replaces the directory inode**: the invoking shell's current directory goes stale (subsequent `git` commands fail with `Unable to read current working directory`, exit 128) until you re-`cd` into the repo. Re-`cd` immediately after init, before any other command — rift's own output says to do this.
2. After re-`cd`, a `.rift` marker is present in the repo and `/.rift` is added to `.git/info/exclude`, which is why the main repo's `git status` stays clean.
3. `rift list` (optionally `rift list <path>`) exits 0 and is empty before any workspace is created.
4. `rift create --name smoke1` (also `rift create [from]` with `--into <path>`, `--copy-all`, `--no-hooks` per `rift create --help`) exits 0 and prints the new workspace path, a sibling of the repo under `.rifts/<repo>/smoke1`. Committed files and `.git` are present in the workspace; verify with `git -C <workspace> status` and `git -C <workspace> log --oneline -1`.

Isolation proof pattern — edit only inside the workspace, then check both trees:

```sh
rift ancestors
git status --short
git -C <workspace> status --short
```

- Run `rift ancestors` (optionally `rift ancestors <path>`) inside the workspace: measured exit 0, prints the main repo path.
- Edit a file inside the workspace. Measured result: `git -C <workspace> status --short` shows that file modified, while `git status --short` in the main repo is empty and the main copy of the file is unchanged. That pair (workspace dirty, main clean) is the isolation proof; anything less is not proven.

Teardown:

```sh
rift remove <workspace>
rift list
rift gc
rift list
```

- `rift remove` (options `--children`, `-f`/`--force`, `--no-hooks` per `rift remove --help`) exits 0, the workspace path disappears, and `rift list` is empty again. Removal moves the workspace to a trash area (`.rifts/<repo>/.trash/…`); the files still exist there at this point.
- `rift gc` (no arguments) exits 0, prints the trashed path it deleted, and empties the trash. After gc, `rift list` is still empty and the main repo is still clean. Removal alone is not deletion — do not report cleanup as done until gc has run.

## Prefer rift, or fall back to git worktree

- **Prefer rift over manual `git worktree` when** a scratch init has passed on the repo's actual filesystem and workspace speed or isolation matters (parallel agents, disposable attempts). CoW creation avoids a full copy of the tree per workspace, which is the upstream claim for speed and size; see Honesty below before quoting numbers.
- **Fall back to `git worktree` when** `rift init` fails (for example exit 1 with os error 95 on tmpfs), when the filesystem is unverified (ext4 and others until a scratch cycle passes), when the repo must stay on tmpfs, or when the project mandates worktrees. The fallback still gives isolated checkouts; say plainly that rift was unavailable there and why.
- Never convert a real project directory to test a filesystem. Probe a scratch git repo on the target filesystem first, run the full cycle there, and only then init the real repo.

## Gotchas and honesty

- **Re-`cd` after `rift init`** on btrfs: init replaces the directory inode and the old shell cwd goes stale (measured git exit 128 until re-`cd`). This side effect is specific to init; `git worktree` does not have it.
- **CoW speed/size vs `git worktree` is claimed upstream, not measured here.** The smoke used a tiny repo and ran no timing or size benchmark. Do not quote a speedup or a size saving from this skill; if a number matters, measure creation time and disk use for both tools on the real repo and report those runs.
- **Unverified, do not present as working:** hooks (the `--no-hooks` flags exist in `rift create --help` / `rift remove --help` but no hook flow was exercised), `rift shell-init`, the editor/plugin integration, detached-HEAD and uncommitted-state preservation on create, and every filesystem except btrfs (pass) and tmpfs (fail). Ext4 in particular was not measured.
- `rift remove` is trash-until-`gc`: a removed workspace can still occupy disk until `rift gc` deletes it.
- Upstream licence: none found at port time — see the NOTICE.md in this skill's directory. This skill's text is original, written from measured command facts; verify the upstream licence before reusing upstream code or text.

## Verify before trusting a new host or filesystem

```sh
command -v rift
rift --help
npm list -g --prefix ~/.local rift-snapshot
```

Wave-2 recheck 2026-12-13 on this machine: `command -v rift` exit 0 (`~/.local/bin/rift`), `rift --help` exit 0, `npm list -g --prefix ~/.local rift-snapshot` exit 0 printing `rift-snapshot@0.0.13`, and every subcommand `--help` exit 0. Then run a scratch init/create/remove/gc cycle on the target filesystem before initializing any real repo there.