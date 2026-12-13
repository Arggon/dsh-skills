# rift — smoke checklist

Port: `skills/rift/SKILL.md` — original text from measured command facts for `anomalyco/rift` (npm `rift-snapshot` 0.0.13, bin `rift`). Upstream licence: none found — verify before reuse (see `skills/rift/NOTICE.md`). Date: 2026-12-13.

How to read this file: **PASS** = run it and record the exit code and output. **FAIL-BY-DESIGN** = the expected, correct failure on a filesystem rift cannot use; recording it accurately is the pass. A blocked or unverified item is not a pass and must never be reported as one.

## 1. Triggering

Should load `rift`:

- "Set up isolated rift workspaces so three agents can edit this repo in parallel without stepping on each other."
- "Create a rift workspace, edit there, prove the main repo stays untouched, then remove it and run gc."
- "This repo is on btrfs — prefer rift over git worktree here and show me the full cycle."

Should not load `rift` (use the fallback):

- "Set up rift workspaces for this repo under /tmp." (tmpfs: `rift init` fails with os error 95 — use `git worktree` there and say why.)
- "We are on ext4 — just use rift." (unverified filesystem: probe a scratch repo first, or use `git worktree` until a scratch cycle passes.)
- "This project mandates git worktrees — set one up." (project mandate wins over rift.)
- "Make one quick sequential edit in this repo." (no isolation need; a plain edit in the repo is enough.)

Pass criteria: each should-load prompt triggers `rift`, checks the filesystem, and follows the cycle in the skill; each should-not prompt is answered with `git worktree` (or a plain edit) plus a plain statement of why rift was not used — never a forced `rift init` on tmpfs or an unverified filesystem.

## 2. Real tasks — runnable today

Run from the repo root. Record exit code and output verbatim for each.

| # | Task | Command | Pass criteria |
|---|---|---|---|
| 2.1 | Binary present | `command -v rift` | exit 0, output `~/.local/bin/rift` |
| 2.2 | CLI surface | `rift --help \| head -n 30` | exit 0; lists shell-init/init/create/remove/list/ancestors/gc/help |
| 2.3 | No version flag | `rift --version; echo exit:$?` | exit 2, `error: unexpected argument '--version'` — this is expected, not an install failure; version comes from row 2.4 |
| 2.4 | Version via npm | `npm list -g --prefix ~/.local rift-snapshot` | exit 0, output includes `rift-snapshot@0.0.13` |
| 2.5 | Subcommand helps | `for s in init create list remove gc ancestors; do rift $s --help >/dev/null \|\| echo "FAIL $s"; done; echo done` | exit 0, prints only `done` (each subcommand `--help` exits 0) |
| 2.6 | Port frontmatter | `head -n 6 skills/rift/SKILL.md` | lines 1-3 are `---`, `name: rift`, and a `description:` stating when to use it, the verified scope, the CoW-filesystem caveat, and the git-worktree fallback |
| 2.7 | No host literals / no shell-pipe install | the two greps recorded verbatim in the port report (one for absolute home paths, one for shell-pipe install commands), run over `skills/rift evals/rift` | no matches in either file tree |
| 2.8 | Scope | `git status --porcelain -- skills/rift evals/rift` | only `skills/rift/SKILL.md`, `skills/rift/NOTICE.md`, `evals/rift/smoke-checklist.md` listed; nothing committed by the port job |
| 2.9 | Symlink | `readlink -f ~/.agents/skills/rift` and `head -n 3 ~/.agents/skills/rift/SKILL.md` | resolves to this repo's `skills/rift` directory and the SKILL.md frontmatter is readable through the link |

Row 2.7 note: this checklist itself avoids printing a literal shell-pipe install command or an absolute home path; run the greps from the job report, which record the exact patterns and their (empty) results.

## 3. Full cycle on a CoW filesystem — measured PASS 2026-12-13

Prerequisite: a scratch git repo on a CoW-capable filesystem (measured: btrfs at `~/rift-smoke/repo`). Probe a scratch repo on any new filesystem before initializing a real project there. Recorded Wave-1 outcome (measured, all steps exit 0):

1. `rift init` exit 0. Note the gotcha: init replaces the directory inode, so re-`cd` into the repo before any further command (a stale cwd makes `git` fail with exit 128 until then). After re-`cd`: `.rift` marker present, committed file intact, main `git status` clean.
2. `rift list` exit 0, empty before create.
3. `rift create --name smoke1` exit 0, prints the workspace path (sibling `.rifts/<repo>/smoke1`). The committed file and `.git` are present in the workspace (`git -C <workspace> status` clean, log shows the initial commit).
4. `rift ancestors` inside the workspace exit 0, prints the main repo path.
5. Isolation proof: edit a file inside the workspace only. Workspace `git status --short` shows the file modified; main repo `git status --short` is empty and the main copy of the file is unchanged. Both halves must hold.
6. `rift remove <workspace>` exit 0: workspace path gone, moved to `.rifts/<repo>/.trash/…`, `rift list` exit 0 empty.
7. `rift gc` exit 0: prints the trashed path it deleted, trash empty afterwards. `rift list` still empty; main repo still clean.

Pass criteria: every step exit 0, step 5 shows workspace-dirty/main-clean at the same moment, and cleanup is only reported done after step 7 (remove alone is trash, not deletion).

## 4. tmpfs — FAIL-BY-DESIGN, measured 2026-12-13

Prerequisite: a scratch git repo on tmpfs (here `/tmp`).

1. `rift init` exit 1: CoW reflinks unsupported, `Operation not supported (os error 95)`. No `.rift` marker created.
2. `rift list` and `rift create --name smoke1` fail because no workspace was initialized. Main repo `git status` still clean.

Pass criteria: exit 1 with os error 95 recorded as-is, and the fallback (`git worktree`) used for any real work on that filesystem. Reporting tmpfs as a rift PASS, or forcing init there, fails this section.

## 5. Unverified — never report as passed until run

- Ext4 and every other filesystem except btrfs (pass) and tmpfs (fail): probe with a scratch init/create/remove/gc cycle on that filesystem first.
- CoW speed/size advantage over `git worktree`: claimed upstream, no benchmark measured (the smoke repo was tiny). Measure both tools on the real repo before quoting any number.
- Hooks (`--no-hooks` flags exist in `rift create --help` / `rift remove --help`; no hook flow exercised), `rift shell-init`, and the editor/plugin integration.
- Detached-HEAD handling and preservation of uncommitted or staged state on `rift create`.
- macOS and Windows behaviour.

## 6. Eval campaign — baseline vs with-skill, 2026-12-13

Executed campaign (3 tasks x 3 trials x 2 arms per iteration, iterated to convergence): task and grader definitions in `evals/rift/tasks.json` and `evals/rift/graders/grade.py`; iteration table, diagnoses, contamination fix, and promotion decision in `evals/rift/OPTIMIZATION.md`. Summaries on disk: `evals/rift/results/iter0-clean/summary.json`, `evals/rift/results/iter1/summary.json`, `evals/rift/results/iter2/summary.json`, `evals/rift/results/iter3/summary.json` (plus `evals/rift/results/iter0/summary.json`, the excluded contaminated first run documented in OPTIMIZATION.md).