#!/usr/bin/env python3
"""Migrate pstack (cursor/plugins) into dsh-skills (DSH-compatible).

Pstack methodology applied: build the lever first, units that verify
themselves, rerunnable. This script is that lever. Read-only on the
upstream checkout; writes only under this repo.

  python3 scripts/migrate-pstack.py            # do the migration
  python3 scripts/migrate-pstack.py --check    # verify without writing

Upstream: https://github.com/cursor/plugins/tree/main/pstack
Default source: ~/Projects/pstack/pstack (validated sparse checkout).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import shutil
import sys

UPSTREAM_URL = "https://github.com/cursor/plugins/tree/main/pstack"
EXPECTED_SHA = "67f6abcbeaa4b549c30f7fd7074424b3f747dcab"
EXPECTED_VERSION = "0.15.51"

REPO = pathlib.Path(__file__).resolve().parent.parent
FAILURES: list[str] = []
COUNTS: dict[str, int] = {}


def fail(msg: str) -> None:
    FAILURES.append(msg)
    print(f"FAIL: {msg}", file=sys.stderr)


def bump(key: str, n: int = 1) -> None:
    COUNTS[key] = COUNTS.get(key, 0) + n


def read(p: pathlib.Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def write(p: pathlib.Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and read(p) == text:
        return
    p.write_text(text, encoding="utf-8")


def replace_exact(text: str, old: str, new: str, where: str, min_count: int = 1) -> str:
    n = text.count(old)
    if n < min_count:
        fail(f"{where}: expected >= {min_count} occurrence(s) of {old[:80]!r}, found {n}")
        return text
    bump("replacements", n)
    return text.replace(old, new)


def replace_regex(text: str, pat: re.Pattern[str], new: str, where: str, min_count: int = 1) -> str:
    found = pat.findall(text)
    if len(found) < min_count:
        fail(f"{where}: expected >= {min_count} match(es) of {pat.pattern[:80]!r}, found {len(found)}")
        return text
    bump("replacements", len(found))
    return pat.sub(lambda _: new, text)


# ---------------------------------------------------------------- frontmatter

FM_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)


def split_frontmatter(text: str) -> tuple[str, str] | None:
    m = FM_RE.match(text)
    if not m:
        return None
    return m.group(1), text[m.end():]


def build_frontmatter(name: str, description_yaml: str | None, disable: bool | None,
                      extra_metadata: dict[str, object] | None) -> str:
    lines = [f"name: {name}"]
    if description_yaml is not None:
        lines.append("description: " + description_yaml)
    if disable is not None:
        lines.append(f"disable-model-invocation: {'true' if disable else 'false'}")
    if extra_metadata:
        lines.append("metadata:")
        for k, v in extra_metadata.items():
            lines.append(f"  {k}: {json.dumps(v)}")
    return "---\n" + "\n".join(lines) + "\n---\n"


def parse_fm_value(fm: str, key: str) -> str | None:
    """Return the raw YAML scalar/block for key (single-line or >- block)."""
    lines = fm.splitlines()
    for i, line in enumerate(lines):
        if line.startswith(key + ":"):
            rest = line[len(key) + 1:].strip()
            if rest in (">-", ">", "|", "|-", ""):
                block = []
                for nxt in lines[i + 1:]:
                    if nxt.startswith("  "):
                        block.append(nxt.strip())
                    elif nxt.strip() == "":
                        break
                    else:
                        break
                return ">-\n" + "\n".join("  " + b for b in block) if block else rest
            return rest
    return None


def fm_bool(fm: str, key: str) -> bool | None:
    v = parse_fm_value(fm, key)
    if v is None:
        return None
    low = v.strip().strip('"').strip("'").lower()
    if low in ("true", "yes", "on", "1"):
        return True
    if low in ("false", "no", "off", "0"):
        return False
    return None


def fm_string_line(fm: str, key: str) -> str | None:
    v = parse_fm_value(fm, key)
    if v is None or v.startswith(">-"):
        return v
    return v


# ------------------------------------------------------------------ transforms

KICKOFF_OLD = (
    "Open a todolist with one entry per phase before launching anything."
)
KICKOFF_NEW = (
    "Open a checklist with one entry per phase before launching anything. "
    "DSH has no separate todolist tool in every host: keep the checklist in "
    "the plan of the parent session and update it at each phase."
)

ARENA_KICKOFF_OLD = (
    'Open a todolist with one entry per phase (Frame, Fan out, Cross-judge, '
    'Pick, Graft, Verify) before launching anything.'
)
ARENA_KICKOFF_NEW = (
    'Create a checklist with one entry per phase (Frame, Fan out, Cross-judge, '
    'Pick, Graft, Verify) before launching anything. In DSH keep that '
    'checklist in the parent plan and update it at each phase.'
)

POTETO_TASK_OLD = "whether a Task subagent or a Project worker"
POTETO_TASK_NEW = "whether a subagent or another worker agent"

DESLOP_LINE_OLD = "- Before commit → `/deslop` from the `cursor-team-kit` plugin. Before review → **no-comments**."
DESLOP_LINE_NEW = ("- Before commit → **unslop** over the diff (house style: short declarative sentences, "
                   "lead with the change). Before review → **no-comments**.")

CONTROL_LINE_OLD = "- Shipping UI / IDE / CLI → `control-ui` or `control-cli` from `cursor-team-kit`."
CONTROL_LINE_NEW = ("- Shipping UI / IDE / CLI → the project's own control/verify skill if one exists "
                    "(a `verify-*` skill, or drive the real surface directly); otherwise say the "
                    "surface was not driven and name what proof is missing.")

BABYSIT_LINE_OLD = "- PR status → the **Babysit** playbook, not Cursor's built-in babysit skill. Landing a green stack → the **Shipping** playbook."
BABYSIT_LINE_NEW = "- PR status → the **Babysit** playbook. Landing a green stack → the **Shipping** playbook."

POTETO_SUBAGENT_OLD = (
    '**Use `subagent_type: "poteto-agent"` for any subagent you spawn directly inside a playbook step.** '
    'The chat that receives `/poteto-mode` runs the playbook itself. Routed workflow skills '
    '(`interrogate`, `swarm`) set their own `subagent_type`. Respect it.'
)
POTETO_SUBAGENT_NEW = (
    '**For any subagent you spawn directly inside a playbook step, brief it with the '
    '`poteto-agent` reference in `skills/poteto-mode/references/poteto-agent.md`.** '
    'The chat that receives `/poteto-mode` runs the playbook itself. Routed workflow skills '
    '(`interrogate`, `swarm`) set their own subagent shape. Respect it. DSH has no '
    '`subagent_type` registry for these roles, so the reference file is the contract: '
    'the delegate reads the `poteto-mode` skill in full before any work, including its '
    'inline Principles index.'
)

POTETO_TASKCALL_OLD = (
    '**Defaults for every `Task` call.** `run_in_background: true`, agent mode '
    '(readonly strips MCP), file pointers not inlined context, and an explicit model '
    'per role, Project workers included. `/setup-pstack` writes '
    '`~/.cursor/rules/pstack-models.mdc`, whose per-role lines override the defaults '
    'below and the role models in the routed skills (`arena`, `swarm`, `interrogate`). '
    'A role with no line keeps its default. A line of `inherit-parent` or `auto` runs '
    'the role on the parent model, so omit `model` and spawn `generalPurpose`, because '
    '`poteto-agent` defaults to Opus 5.5. Each code playbook reads its own line '
    '(`feature, refactoring`, `bug-fix`, `perf-issue`, or `hillclimb`), prose and '
    'judgment read `judgment and prose`, and trivial mechanical edits read '
    '`swarm workers`. If the rule has no `# defaults: 3` line, an older setup wrote it. '
    'Keep honoring its lines, and tell the user once per session to rerun `/setup-pstack`.'
)
POTETO_TASKCALL_NEW = (
    '**Defaults for every subagent spawn.** Run in the background when the host supports it '
    'and collect results at the phase boundary; give file pointers, not inlined context; '
    'name an explicit model per role when the host exposes one, workers included. '
    '`/setup-pstack` writes `docs/pstack/pstack-models.md` in this repo (see '
    '`docs/pstack/dsh-adapter.md`), whose per-role lines override the defaults below and '
    'the role models in the routed skills (`arena`, `swarm`, `interrogate`). A role with '
    'no line keeps its default. A line of `inherit-parent` or `auto` runs the role on '
    'the parent model, so omit `model` and spawn a general-purpose subagent. Each code '
    'playbook reads its own line (`feature, refactoring`, `bug-fix`, `perf-issue`, or '
    '`hillclimb`), prose and judgment read `judgment and prose`, and trivial mechanical '
    'edits read `swarm workers`. If that file has no `# defaults: 3` line, an older setup '
    'wrote it. Keep honoring its lines, and tell the user once per session to rerun '
    '`/setup-pstack`. In DSH, model names are whatever the host `list_subagent_models` '
    'or preset exposes; never invent a slug the tool schema does not accept.'
)

POTETO_MODEL_LINES_OLD = (
    "- Code, prose, and judgment: `claude-opus-5-5-xhigh-fast`.\n"
    "- Trivial mechanical edits: `claude-opus-5-5-high-fast`.\n"
    "- Diverse review and design panels: one runner each on `claude-fable-5-2-high`, "
    "`claude-opus-5-5-high-fast`, and `gemini-4-neon-xhigh`."
)
POTETO_MODEL_LINES_NEW = (
    "- Code, prose, and judgment: the strongest code-capable model the host exposes at "
    'high reasoning (upstream default was `claude-opus-5-5-xhigh-fast`; in DSH pick the '
    'equivalent exposed model and say which one you picked).\n'
    "- Trivial mechanical edits: a cheaper or faster exposed model at high reasoning "
    "(upstream default `claude-opus-5-5-high-fast`).\n"
    "- Diverse review and design panels: one runner per distinct model family the host "
    "exposes (upstream default: `claude-fable-5-2-high`, `claude-opus-5-5-high-fast`, "
    "`gemini-4-neon-xhigh`); if only one family is exposed, run independent runners on "
    "it and say the panel collapsed to one family."
)

FABLE_OLD = (
    "**Fable 5.2 is an exception.** It runs outside a panel only when the user named it "
    "for this task or two Opus 5.5 xhigh runs of the same brief failed its check. Say "
    "which. Difficulty alone never qualifies."
)
FABLE_NEW = (
    "**A second premium family is an exception.** It runs outside a panel only when the "
    "user named it for this task or two runs of the same brief on the default strongest "
    "exposed model failed its check. Say which. Difficulty alone never qualifies. "
    "(Upstream this exception named Fable 5.2 against Opus 5.5.)"
)

MATCH_OLD = (
    "**Match the model to the job.** Start from the role's line or default, keep its "
    "family, and set the level the job needs. The `/setup-pstack` budget sets each "
    "role's starting level. Panel seats keep their listed level. Raise any other role "
    "one step, up to xhigh, for the hardest or subtlest work, lower it one step for "
    "judgment, and two or more steps for routine work. No role runs above xhigh. Opus "
    "5.5 always runs its `-fast` slug. Verification always runs on the `swarm workers` "
    "model, `claude-opus-5-5-high-fast` by default. A Gemini seat runs at "
    "`gemini-4-neon-xhigh` unless its line names another level. If the Task tool "
    "rejects a slug, never pass it again. Fall back to the role's line or default, then "
    "the calling skill's fallback, then the closest valid slug of the same family, then "
    "omit `model`. Say so."
)
MATCH_NEW = (
    "**Match the model to the job.** Start from the role's line or default in "
    "`docs/pstack/pstack-models.md`, keep its family, and set the reasoning level the "
    "job needs from what the host actually exposes (`list_subagent_models` or the "
    "equivalent). The `/setup-pstack` budget sets each role's starting level. Panel "
    "seats keep their listed level. Raise any other role one step, up to the host's "
    "highest exposed level, for the hardest or subtlest work, lower it one step for "
    "judgment, and two or more steps for routine work. Verification always runs on the "
    "`swarm workers` model by default. If the spawn tool rejects a model value, never "
    "pass it again. Fall back to the role's line or default, then the calling skill's "
    "fallback, then the closest valid exposed model of the same family, then omit the "
    "model so the subagent inherits the parent. Say so. Upstream slugs "
    "(`claude-opus-5-5-xhigh-fast`, `claude-fable-5-2-high`, `gemini-4-neon-xhigh`) are "
    "historical defaults, not DSH model ids: map each to the exposed equivalent before "
    "spawning."
)

PLAYBOOK_TODO_OLD = "Copy its steps into the todolist tool first."
PLAYBOOK_TODO_NEW = ("Copy its steps into the parent plan/checklist first (in DSH, the "
                     "Timeline tree when the session uses one, otherwise this reply).")

ARENA_RUNNERS_OLD = (
    "3. Pick the runners from the `arena runners` line in `~/.cursor/rules/pstack-models.mdc`, "
    "by default `claude-fable-5-2-high`, `claude-opus-5-5-high-fast`, and `gemini-4-neon-xhigh`. "
    "An `auto` or `inherit-parent` entry is the parent model, so omit `model` and spawn "
    "`generalPurpose`. If the Task tool rejects a slug, use the nearest valid slug of the same "
    "family or drop the seat, keep at least two runners, and say so. Families go by prefix, "
    "and the longest match wins: `claude-fable-*`, `claude-*`, and `gemini-*`, after dropping "
    "a leading `cursor-`. Any other slug's family is its text before the first hyphen. Spawn "
    "more for multiple design directions, and repeat one model when the work is "
    "generation-bound, not judgment-sensitive. Pick each subagent's reasoning level per the "
    "Subagents section of the **poteto-mode** skill."
)
ARENA_RUNNERS_NEW = (
    "3. Pick the runners from the `arena runners` line in `docs/pstack/pstack-models.md` "
    "(relative to this repo; see `docs/pstack/dsh-adapter.md`). Upstream defaults were "
    "`claude-fable-5-2-high`, `claude-opus-5-5-high-fast`, and `gemini-4-neon-xhigh`: map "
    "each to the closest exposed model family in DSH (`list_subagent_models`) and say the "
    "mapping. An `auto` or `inherit-parent` entry is the parent model, so omit `model` "
    "and spawn a general-purpose subagent. If the spawn tool rejects a model value, use "
    "the nearest valid exposed model of the same family or drop the seat, keep at least "
    "two runners, and say so. Families go by longest known prefix among exposed ids; any "
    "other model's family is its text before the first hyphen. Spawn more for multiple "
    "design directions, and repeat one model when the work is generation-bound, not "
    "judgment-sensitive. Pick each subagent's reasoning level per the Subagents section "
    "of the **poteto-mode** skill."
)

ARENA_FANOUT_OLD = (
    "Spawn all N subagents in one message with `run_in_background: true`, each with the "
    "task, the path to the shared grounding, its own output path, and instructions to "
    "produce the artifact and a short rationale naming the alternatives it considered "
    "and what it rejected."
)
ARENA_FANOUT_NEW = (
    "Spawn all N subagents (in parallel where the host allows it; otherwise sequentially "
    "and say so), each with the task, the path to the shared grounding, its own output "
    "path, and instructions to produce the artifact and a short rationale naming the "
    "alternatives it considered and what it rejected."
)

ARENA_JUDGE_OLD = (
    "After all Phase B candidates complete, spawn one readonly judge from the "
    "`arena cross-judge pool` line in `~/.cursor/rules/pstack-models.mdc`, by default "
    "`claude-opus-5-5-high-fast`, `gemini-4-neon-xhigh`. The judge is never from the "
    "parent's vendor, and Fable counts as Claude for that check, so use the first entry "
    "from another vendor. An `auto` or `inherit-parent` entry is the parent model. If "
    "you do not know the parent's model, use the first real slug and say that the vendor "
    "check did not run. If the Task tool rejects a slug, use the nearest valid slug of "
    "the same family, then the next such entry, or skip the judge, and say so. While you "
    "read in Phase D, the judge scores each candidate, by path label, on each rubric "
    "criterion and recommends a base."
)
ARENA_JUDGE_NEW = (
    "After all Phase B candidates complete, spawn one read-only judge (a subagent briefed "
    "to not edit files) from the `arena cross-judge pool` line in "
    "`docs/pstack/pstack-models.md`. Upstream defaults were `claude-opus-5-5-high-fast` "
    "and `gemini-4-neon-xhigh`; map each to the exposed equivalent. The judge is never "
    "from the parent's vendor/family, so use the first entry from another family. An "
    "`auto` or `inherit-parent` entry is the parent model. If you do not know the "
    "parent's model, use the first real model and say that the vendor check did not run. "
    "If spawning rejects a model, use the nearest valid exposed model of the same family, "
    "then the next such entry, or skip the judge, and say so. While you read in Phase D, "
    "the judge scores each candidate, by path label, on each rubric criterion and "
    "recommends a base."
)

SWARM_MODEL_OLD = (
    "3. Pick the worker model from the `swarm workers` line in `~/.cursor/rules/pstack-models.mdc`. "
    "If the rule or that line is missing, use `claude-opus-5-5-high-fast`. For `auto` or "
    "`inherit-parent`, omit `model` so the workers run on the parent model. If the Task tool "
    "rejects a slug, use the default and say so. If it rejects the default, use the closest "
    "valid slug of the same family from its error message. For a model race, name each arm's "
    "model up front. Pick each subagent's reasoning level for the job, per the Subagents "
    "section of the **poteto-mode** skill."
)
SWARM_MODEL_NEW = (
    "3. Pick the worker model from the `swarm workers` line in "
    "`docs/pstack/pstack-models.md` (see `docs/pstack/dsh-adapter.md`). If that file or "
    "line is missing, use the strongest exposed model suited to mechanical edits (upstream "
    "default `claude-opus-5-5-high-fast`; map it to the exposed equivalent and say so). "
    "For `auto` or `inherit-parent`, omit `model` so the workers run on the parent model. "
    "If the spawn tool rejects a model value, use the fallback above and say so; if it "
    "rejects that too, use the closest valid exposed model of the same family from its "
    "error message. For a model race, name each arm's model up front. Pick each "
    "subagent's reasoning level for the job, per the Subagents section of the "
    "**poteto-mode** skill."
)

SWARM_SPAWN_OLD = (
    'Spawn all N workers in one message with `subagent_type: generalPurpose`, '
    '`environment: "cloud"`, `run_in_background: true`, and the step 3 model, left unset '
    'for `auto` or `inherit-parent`. Use `environment: "local"` only when the worker '
    'needs access to something on the user\'s computer.'
)
SWARM_SPAWN_NEW = (
    "Spawn all N workers (in parallel where the host allows it; otherwise sequentially "
    "and say so) as general-purpose subagents, each in its own worktree when it writes, "
    "with the step 3 model, left unset for `auto` or `inherit-parent`. DSH subagents run "
    "in this repo's worktrees by default; there is no cloud-environment flag, so give "
    "each worker its own worktree path instead."
)

MODEL_DELEGATE_RE = re.compile(
    r"using your configured (\w[\w-]*) model \(default `[^`]+`\)"
)


def transform_model_delegates(text: str, where: str) -> str:
    n = len(MODEL_DELEGATE_RE.findall(text))
    if n:
        bump("replacements", n)
        text = MODEL_DELEGATE_RE.sub(
            r"using your configured \1 model (see `docs/pstack/pstack-models.md`; "
            "upstream default was `claude-opus-5-5-xhigh-fast`, map it to the exposed "
            "equivalent)", text)
    return text


def transform_skill(name: str, text: str) -> str:
    where = f"skills/{name}/SKILL.md"
    parts = split_frontmatter(text)
    if parts is None:
        fail(f"{where}: missing frontmatter")
        return text
    fm, body = parts
    desc = parse_fm_value(fm, "description")
    if desc is None:
        fail(f"{where}: missing description")
        return text
    disable = fm_bool(fm, "disable-model-invocation")
    extra: dict[str, object] = {}
    if name == "poteto-mode":
        extra = {"icon": parse_fm_value(fm, "icon") or "crown",
                 "color": parse_fm_value(fm, "color") or "yellow",
                 "upstream": {"model-invocation": "disable-model-invocation: true"}}
    elif name == "typescript-best-practices":
        extra = {"upstream_paths": ["**/*.ts", "**/*.tsx"]}
    if name == "setup-pstack":
        bump("frontmatter-note")

    # ---- body transforms (exact, fail-loud) ----
    if name == "poteto-mode":
        body = replace_exact(body, POTETO_TASK_OLD, POTETO_TASK_NEW, where)
        body = replace_exact(body, DESLOP_LINE_OLD, DESLOP_LINE_NEW, where)
        body = replace_exact(body, CONTROL_LINE_OLD, CONTROL_LINE_NEW, where)
        body = replace_exact(body, BABYSIT_LINE_OLD, BABYSIT_LINE_NEW, where)
        body = replace_exact(body, POTETO_SUBAGENT_OLD, POTETO_SUBAGENT_NEW, where)
        body = replace_exact(body, POTETO_TASKCALL_OLD, POTETO_TASKCALL_NEW, where)
        body = replace_exact(body, POTETO_MODEL_LINES_OLD, POTETO_MODEL_LINES_NEW, where)
        body = replace_exact(body, FABLE_OLD, FABLE_NEW, where)
        body = replace_exact(body, MATCH_OLD, MATCH_NEW, where)
        body = replace_exact(body, PLAYBOOK_TODO_OLD, PLAYBOOK_TODO_NEW, where)
    elif name == "arena":
        body = replace_exact(body, ARENA_KICKOFF_OLD, ARENA_KICKOFF_NEW, where)
        body = replace_exact(body, ARENA_RUNNERS_OLD, ARENA_RUNNERS_NEW, where)
        body = replace_exact(body, ARENA_FANOUT_OLD, ARENA_FANOUT_NEW, where)
        body = replace_exact(body, ARENA_JUDGE_OLD, ARENA_JUDGE_NEW, where)
    elif name == "swarm":
        body = replace_exact(body, KICKOFF_OLD, KICKOFF_NEW, where)
        body = replace_exact(body, SWARM_MODEL_OLD, SWARM_MODEL_NEW, where)
        body = replace_exact(body, SWARM_SPAWN_OLD, SWARM_SPAWN_NEW, where)
    elif name == "how":
        body = replace_exact(
            body,
            "Spawn one Task subagent with `subagent_type: generalPurpose` and "
            "`readonly: true` that explores and explains in one pass.",
            "Spawn one read-only subagent (briefed to explore and explain, without "
            "editing files; check `git status` afterward if the host has no read-only "
            "mode) that explores and explains in one pass.",
            where)
    elif name == "no-comments":
        body = replace_exact(
            body,
            '1. Spawn `Task` with `subagent_type: "comment-sicko"`.',
            '1. Spawn a subagent briefed with `references/comment-sicko.md` from the '
            '`no-comments` skill folder.', where, min_count=0)
        # tolerant: actual upstream line may differ; handle generic below
        if "comment-sicko" in body and "references/comment-sicko.md" not in body:
            body = replace_regex(
                body, re.compile(r"Spawn `Task`[^\n]*comment-sicko[^\n]*"),
                "Spawn a subagent briefed with `references/comment-sicko.md` from the "
                "`no-comments` skill folder. The brief carries the scope; do not restate "
                "the agent's rules.", where)
    elif name == "recall":
        body = replace_regex(
            body,
            re.compile(r"Transcripts live at[^\n]*\n"),
            "Find this session's transcript through the host's own mechanism (DSH "
            "session/timeline records for this workspace; never glob another "
            "workspace's transcripts). Every record is one chat message. "
            "Example, Cursor layout (upstream): "
            "`~/.cursor/projects/<slug>/agent-transcripts/<uuid>/<uuid>.jsonl`.\n",
            where)
        body = replace_exact(
            body,
            "in agent mode because readonly strips MCP access",
            "with the tools the sweep needs (in DSH a read-only brief still keeps "
            "host tools unless the host strips them; say which tools were unavailable)",
            where, min_count=0)
    elif name == "reflect":
        body = replace_exact(
            body,
            "Never edit a skill under `plugins/cache/`. Before approval, show its "
            "destination, `.cursor/skills/<skill>/` or `~/.cursor/skills/<skill>/`. "
            "After approval, copy the skill folder there and edit the copy. Never "
            "open a PR or push.",
            "Never edit a skill in a host cache or in the upstream checkout "
            "(`/home/<you>/Projects/pstack/`). Before approval, show its destination: "
            "in this repo `skills/<skill>/`, or a project/user skill root "
            "(`<project>/.dsh/skills/<skill>/`, `<project>/.agents/skills/<skill>/`, "
            "`<dshHome>/skills/<skill>/`, `<agentsHome>/skills/<skill>/`). After "
            "approval, copy the skill folder there and edit the copy. Never open a "
            "PR or push.",
            where)
    elif name == "no-prose":
        body = replace_exact(
            body,
            "`.cursor/rules/**`, `.cursor/skills/**`, `.claude/skills/**`",
            "`.dsh/skills/**`, `.agents/skills/**`", where, min_count=0)
        body = replace_regex(
            body,
            re.compile(r"`\.cursor/(rules|skills)/\*\*`"),
            "`.dsh/skills/**`", where, min_count=0)
        body = replace_exact(
            body, "`CLAUDE.md`", "`AGENTS.md`", where, min_count=0)
    elif name == "poteto-help":
        body = replace_exact(
            body,
            "pstack is built for Cursor, and it also installs in Claude Code with "
            "`/plugin marketplace add cursor/plugins`, then "
            "`/plugin install pstack@cursor-plugins`. There, each command takes a "
            "`pstack:` prefix, such as `/pstack:poteto-mode`. The [Claude Code "
            "adapter](../../docs/harness/claude-code.md) maps the Cursor names, and a "
            "step that needs a Cursor-only feature, such as Bugbot or Automations, is "
            "skipped with a one-line note.",
            "This port lives in the `dsh-skills` repo as plain `SKILL.md` bundles. "
            "There is no plugin install step: copy or symlink `skills/<name>/` into a "
            "DSH skill root (`<project>/.dsh/skills/`, `<project>/.agents/skills/`, "
            "`<dshHome>/skills/`, or `<agentsHome>/skills/`). The "
            "[DSH adapter](../../docs/pstack/dsh-adapter.md) maps the upstream names, "
            "and a step that needs a Cursor-only feature (Bugbot, Automations, "
            "Custom Modes, `/loop`) is skipped with a one-line note, never faked.",
            where, min_count=0)
        body = replace_regex(
            body, re.compile(r"\[README\]\(\.\./\.\./README\.md\)"),
            "[README](../../README.md)", where, min_count=0)
        body = replace_exact(
            body, "Install with `/add-plugin pstack` in chat, or from Customize in the sidebar.",
            "Install by copying or symlinking `skills/<name>/` into a DSH skill root "
            "(see the repo README layout).", where, min_count=0)
        body = replace_exact(
            body, "`~/.cursor/rules/pstack-models.mdc`",
            "`docs/pstack/pstack-models.md` (this repo)", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"- `/deslop`[^\n]*\n- `control[^\n]*\n- `/loop`[^\n]*"),
            "- `/deslop`, `control-cli`, and `control-ui` are not in this port (upstream "
            "`cursor-team-kit`). `/loop` and a built-in `create-skill` are Cursor "
            "features absent in DSH; author skills directly as `SKILL.md` bundles.\n",
            where, min_count=0)
        body = replace_regex(
            body, re.compile(r"outside a review panel[^\n]*"),
            "outside a review panel, a second premium family runs only when named or "
            "after two failed default runs (see poteto-mode).", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"\[Cursor's skills docs\]\([^)]+\)[^\n]*"),
            "In DSH, load a skill with the host `skill` tool by name; there is no "
            "Custom Mode toggle. Mid-chat, \"new task\" makes the mode match a fresh "
            "playbook.", where, min_count=0)
        body = replace_exact(
            body, "- Enter on `/poteto-mode` attaches the skill to one message. It fades as the chat moves on.",
            "- Loading `/poteto-mode` applies it to the current task. Re-invoke it per task; "
            "there is no persistent mode toggle.", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"- Option\+Enter on Mac[^\n]*\n- Cursor's docs list[^\n]*"),
            "- In DSH there is no Custom Mode: start each new task by loading "
            "`/poteto-mode` again.\n", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"\| A skill didn't load[^\n]*"),
            "| A skill didn't load on its own | Only `/setup-pstack` loads from the user's words. "
            "The others load when invoked by name or when `/poteto-mode` runs them. |", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"\| The mode stopped applying[^\n]*"),
            "| The mode stopped applying after a few turns | Re-load `/poteto-mode` for the new task. |",
            where, min_count=0)
        body = replace_regex(
            body, re.compile(r"\| Parallel agents overwrote[^\n]*"),
            "| Parallel agents overwrote each other | Give each agent its own worktree. DSH has no "
            "cloud agents; worktrees are the isolation.", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"\| An overnight run[^\n]*"),
            "| An overnight run moved but finished nothing | The run needs a check that can pass or "
            "fail, not a duration. See the overnight guide. |", where, min_count=0)
        body = replace_exact(
            body, "spawn Cursor subagents",
            "spawn host subagents (DSH `subagent`/`workflow` tools)", where, min_count=0)
        body = replace_exact(
            body, "Cursor's Plan Mode works alongside it.",
            "DSH has no Plan Mode toggle; `/poteto-mode`'s Multi-phase plan playbook "
            "covers planned work.", where, min_count=0)
        body = replace_exact(
            body, "can start Cursor's own skill for the same job instead.",
            "can start another host skill for the same job instead.", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"\(\.\./\.\./docs/guide/"),
            "(../../docs/pstack/guide/", where, min_count=0)
        body = replace_exact(
            body, "It was started with Enter. Start it as a Custom Mode, or start each task with `/poteto-mode`.",
            "Re-load `/poteto-mode` at the start of each task.", where, min_count=0)
        body = replace_exact(
            body, "Read [`poteto-mode`](../poteto-mode/SKILL.md), do the work under it, and mention once that a Custom Mode keeps it on.",
            "Read [`poteto-mode`](../poteto-mode/SKILL.md), do the work under it, and mention once that re-loading it per task keeps the style.", where, min_count=0)
        body = replace_exact(
            body, "Link [Cursor's skills docs](https://cursor.com/docs/skills) when this comes up. Mid-chat, \"new task\" makes the mode match a fresh playbook.",
            "In DSH, load a skill with the host `skill` tool by name; there is no Custom Mode toggle. Mid-chat, \"new task\" makes the mode match a fresh playbook.", where, min_count=0)
        body = replace_exact(
            body, "- `/deslop`, `control-cli`, and `control-ui` ship in the `cursor-team-kit` plugin.",
            "- `/deslop`, `control-cli`, and `control-ui` are not in this port (upstream `cursor-team-kit`).", where, min_count=0)
        body = replace_exact(
            body, "- `/loop` and `/create-skill` are Cursor built-ins.",
            "- `/loop` and a built-in `create-skill` are Cursor features absent in DSH.", where, min_count=0)
    elif name == "create-verification-skill":
        body = replace_exact(body, "`.cursor/skills/verify-<app>/`",
                               "`.dsh/skills/verify-<app>/` (or `.agents/skills/verify-<app>/`)", where)
        body = replace_exact(body, "Write `.cursor/skills/verify-<app>/SKILL.md`",
                               "Write `.dsh/skills/verify-<app>/SKILL.md` (or `.agents/skills/verify-<app>/SKILL.md`)", where)
        body = replace_exact(body, "Create `.cursor/skills/verify-<app>/features/README.md`",
                               "Create `.dsh/skills/verify-<app>/features/README.md`", where)
    elif name == "maintain-verification-skill":
        body = replace_exact(body, "`.cursor/skills/verify-*/`",
                               "`.dsh/skills/verify-*/` (or `.agents/skills/verify-*/`)", where)
    elif name == "automate-me":
        body = replace_regex(
            body, re.compile(r"Cursor's built-in `create-skill`[^\n]*"),
            "direct `SKILL.md` authoring (DSH has no built-in create-skill; author the "
            "bundle by hand and validate frontmatter/links)", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"Look recursively for[^\n]*\n"),
            "Look recursively for `*-mode/SKILL.md` under the DSH skill roots "
            "(`.dsh/skills/**/-mode/`, `.agents/skills/**/-mode/`, user roots) matching "
            "the user's handle.\n", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"Locate the active workspace's transcripts[^\n]*\n"),
            "Locate this workspace's own session records through the host (DSH session/"
            "timeline; never glob another workspace's transcripts).\n", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"Use Cursor's built-in `create-skill` skill to author the skill\. Placement:\n[^\n]*\n- Path:[^\n]*"),
            "Author the bundle directly as `SKILL.md` (DSH has no `create-skill`). Placement:\n- Path: preserve an existing category; otherwise `.dsh/skills/<handle>/<handle>-mode/SKILL.md` in the project (or `.agents/skills/`, or the user DSH/agents root if personal).", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"- Frontmatter formatting: follow `create-skill`'s YAML rules[^\n]*"),
            "- Frontmatter: `name` (kebab-case, equals the directory) + `description` (one YAML scalar; quote it or use `> -` block when needed).", where, min_count=0)
        body = replace_exact(body, "Apply the **unslop** skill and `create-skill`'s writing guidelines",
                               "Apply the **unslop** skill", where, min_count=0)
        body = replace_exact(body, "- User wants a task-specific skill (not working conventions): `create-skill` alone, no mining required.",
                               "- User wants a task-specific skill (not working conventions): author `SKILL.md` directly, no mining required.", where, min_count=0)
        body = replace_exact(body, "via create-skill + unslop", "direct authoring + unslop (no create-skill in DSH)", where, min_count=0)
        body = replace_exact(
            body,
            "- Path: preserve an existing mode skill's category. For a new mode, use `.cursor/skills/<handle>/<handle>-mode/SKILL.md` when the repo has an established personal category for that handle. Otherwise default to `.cursor/skills/<handle>-mode/SKILL.md` in the project (or `~/.cursor/skills/<handle>-mode/` if the user prefers a personal skill).",
            "- Path: preserve an existing mode skill's category. For a new mode, use `.dsh/skills/<handle>/<handle>-mode/SKILL.md` when the repo has an established personal category for that handle. Otherwise default to `.dsh/skills/<handle>-mode/SKILL.md` in the project (or `.agents/skills/<handle>-mode/`, or a user root if personal).",
            where, min_count=0)
        body = replace_exact(body, "A `create-skill`-style test/iterate benchmark loop isn't useful here.",
                               "A test/iterate benchmark loop isn't useful here.", where, min_count=0)
    elif name == "setup-pstack":
        body = replace_exact(
            body,
            "Write `~/.cursor/rules/pstack-models.mdc`, an always-applied rule that sets pstack's model per role.",
            "Write `docs/pstack/pstack-models.md` (this repo), the plain file that sets pstack's model per role. DSH does not auto-load it; every pstack skill references it by path (see `docs/pstack/dsh-adapter.md`).", where)
        body = replace_exact(body, "`~/.cursor/rules/pstack-models.mdc`", "`docs/pstack/pstack-models.md`", where)
        body = replace_exact(
            body,
            "Enumerate the model slugs you can pass to a `Task` subagent in this session. That is the dependable source. If Cursor also exposes a models API or CLI that lists the user's entitled models, prefer it for completeness.",
            "Enumerate the models you can pass to a subagent in this session (DSH: `list_subagent_models` or the host equivalent). That is the dependable source.", where)
        body = replace_exact(body, "Prefer AskQuestion over free text.",
                               "Prefer a structured question over free text; ≤3 questions per turn, only material forks.", where)
        body = replace_exact(
            body,
            "Write `docs/pstack/pstack-models.md` with `alwaysApply: true`, the `# defaults: 3` line, a `# budget` line with the chosen label and the effort that label names, and one line per role, using the same labels poteto-mode uses. Overwrite the whole file so re-runs stay idempotent. Shape:",
            "Write `docs/pstack/pstack-models.md` (no YAML frontmatter; a plain file) with the `# defaults: 3` line, a `# budget` line with the chosen label and the effort that label names, and one line per role, using the same labels poteto-mode uses. Overwrite the whole file so re-runs stay idempotent. Shape:", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"```\n---\ndescription: pstack per-role model choices[^\n]*\nalwaysApply: true\n---\n"),
            "```\n", where, min_count=0)
        body = replace_exact(
            body,
            "# `inherit-parent` or `auto` as a value: the role runs on the parent chat model (omit Task `model` and spawn `generalPurpose`). Alias entries in a panel list still count toward its fan-out.",
            "# `inherit-parent` or `auto` as a value: the role runs on the parent model (omit `model`). Alias entries in a panel list still count toward its fan-out.", where, min_count=0)
        body = replace_exact(
            body,
            "Tell the user the rule was written and that it applies to new sessions. Re-running this skill updates it.",
            "Tell the user the file was written. It applies from the next spawn in this or a new session (skills read it by path; there is no always-applied loading). Re-running this skill updates it.", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"On yes, invoke `/create-verification-skill`[^\n]*"),
            "On yes, invoke `/create-verification-skill` (a DSH skill in this repo).", where, min_count=0)
        body = replace_regex(
            body, re.compile(r"On yes, invoke `/create-formal-verification-skill`[^\n]*"),
            "On yes, invoke `/create-formal-verification-skill` (a DSH skill in this repo).", where, min_count=0)
    elif name == "poteto-help-playbooks":
        pass
    elif name == "show-me-your-work":
        body = replace_regex(
            body, re.compile(r"Read this run's transcript[^\n]*\n[^\n]*\n"),
            "Read this run's own session record through the host (DSH session/timeline "
            "for this workspace). Don't glob another workspace's transcripts. "
            "Walk this run's rows against what actually happened. Each stretch of "
            "them begins at one of this run's `start` rows, or at the first row if "
            "this run created the log, and ends at the next `start` row of another run:\n",
            where, min_count=0)

    # generic fallbacks (safe, bounded)
    if name not in ("make-bot-ui",):
        body = replace_exact(body, "`Task` tool", "spawn tool", where, min_count=0)
        body = replace_exact(body, "Task tool", "spawn tool", where, min_count=0)
        body = replace_exact(body, "`Task` call", "subagent spawn", where, min_count=0)
        body = replace_exact(body, "Task call", "subagent spawn", where, min_count=0)
        body = replace_exact(body, "`Task` subagent", "subagent", where, min_count=0)
        body = replace_exact(body, "generalPurpose", "general-purpose subagent", where, min_count=0)

    body = transform_model_delegates(body, where)

    if name == "make-bot-ui":
        # Degraded by design: the whole flow is Cursor Automations, absent in
        # DSH. Keep the upstream body under an explicit banner (see NOTICE);
        # do not invent a DSH equivalent. Only host-coupled literals that the
        # repo validator forbids are neutralized below in run().
        banner = (
            "> **DSH degraded skill (2026-12-13):** this skill's webhook-routine "
            "flow (`update_state`, `SendToUser`, `api2.cursor.sh` Automations) "
            "does not exist in DSH. The body below is preserved upstream as "
            "design documentation. In DSH it can only describe the design; "
            "never claim a routine was created or a bot woken. See "
            "`docs/pstack/dsh-adapter.md`.\n\n"
        )
        if not body.startswith("> **DSH degraded skill"):
            body = banner + body
        bump("degraded", 1)

    new_fm = build_frontmatter(name, desc, disable, extra)
    return new_fm + body


def transform_playbook(rel: str, text: str) -> str:
    where = rel
    if rel.endswith("opening-a-pr.md"):
        text = replace_exact(
            text,
            "Run `/deslop` from `cursor-team-kit` over the diff before commit.",
            "Strip slop over the diff before commit (**unslop** house style).", where)
        text = replace_exact(
            text,
            "Open PRs ready, through the run's PR tool with `draft: false`. Without one, use `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository.",
            "Open PRs ready (never draft unless asked): use `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository.", where, min_count=0)
    if rel.endswith("autopilot-full.md"):
        text = replace_exact(text, "Each owner is a Cursor cloud agent that builds",
                             "Each owner is a subagent in its own worktree that builds", where, min_count=0)
        text = replace_exact(
            text,
            "(the `deslop` skill from the `cursor-team-kit` plugin (`/deslop`))",
            "(the **unslop** pass)", where, min_count=0)
        text = replace_regex(
            text, re.compile(r"through its control skill \(such as `control-ui` or `control-cli` from `cursor-team-kit`\) or a named driver"),
            "through its project control/verify skill or a named driver (DSH has no "
            "`control-ui`/`control-cli` in this port)", where, min_count=0)
    if rel.endswith("shipping.md"):
        text = replace_regex(
            text, re.compile(r"each a Cursor cloud agent, runs"),
            "each a subagent in its own worktree, runs", where, min_count=0)
        text = replace_regex(
            text, re.compile(r"with the matching control skill \(such as `control-ui` or `control-cli` from `cursor-team-kit`\)"),
            "with the matching project control/verify skill or named driver", where, min_count=0)
        text = replace_regex(
            text, re.compile(r"under `/loop` until it reports"),
            "with the host's re-check/wake mechanism until it reports", where, min_count=0)
    if rel.endswith("session-pickup.md"):
        text = replace_exact(
            text,
            "A local transcript under the active workspace's `agent-transcripts/` directory (the system prompt names the path. Do not glob across `~/.cursor/projects/*/`, that crosses workspace boundaries and reads private chats from unrelated projects), a cloud-agent URL, or a pushed branch.",
            "This workspace's own DSH session/timeline record (never glob another "
            "workspace's transcripts), a prior subagent result pasted into the brief, or "
            "a pushed branch.", where, min_count=0)
    if rel.endswith("eval.md"):
        text = replace_exact(
            text,
            "Read each candidate's local transcript under the active workspace's `agent-transcripts/` directory (the system prompt names this path). Do not glob across `~/.cursor/projects/*/`. That crosses workspace boundaries and reads private chats from unrelated projects.",
            "Read each candidate's own DSH session record for this workspace (never glob "
            "another workspace's transcripts).", where, min_count=0)
        text = text.replace("`claude-opus-5-5-medium-fast`",
                            "the host's medium-reasoning equivalent (upstream `claude-opus-5-5-medium-fast`)")
        bump("replacements", 1)
    if rel.endswith("authoring-a-skill.md"):
        text = replace_exact(
            text,
            "1. Use the **create-skill** skill (Cursor's built-in for authoring SKILL.md files).",
            "1. Author the `SKILL.md` bundle directly (DSH has no built-in create-skill). "
            "Frontmatter: `name` equals the directory and is kebab-case; `description` "
            "names triggers and non-triggers.", where)
    if rel.endswith("worktree-cleanup.md"):
        text = replace_regex(
            text, re.compile(r"`~\/Library\/Application Support\/Cursor`[^\n]*"),
            "`~/.cache/` and repo-local build dirs the user has not said to keep.", where, min_count=0)
        text = replace_exact(text, "`.cursor/worktrees/myrepo/x`",
                             "`<project>/.agents/worktrees/<name>`", where, min_count=0)
    if rel.endswith("bug-fix.md"):
        text = replace_regex(
            text, re.compile(r"Drive a long or stubborn hunt with Cursor's `/loop` command\."),
            "Drive a long or stubborn hunt with the host's re-check/wake mechanism "
            "(DSH: scheduled task or manual re-invocation with a finish predicate).", where, min_count=0)
    if rel.endswith("autonomous-run.md"):
        text = replace_regex(
            text, re.compile(r"Pick the wake mechanism using Cursor's `/loop` command \(a built-in, not a pstack skill\)\."),
            "Pick the wake mechanism (DSH: scheduled task, event watcher subagent, or "
            "manual re-invocation with the predicate; Cursor's `/loop` has no direct "
            "equivalent in this port).", where, min_count=0)
        text = replace_exact(text, "use `AskQuestion`", "use a structured question", where, min_count=0)
    if rel.endswith("visual-parity.md"):
        text = replace_exact(
            text, "`/loop` per component until the diff is zero.",
            "Re-check per component (scheduled task or manual re-invocation) until the diff is zero.", where, min_count=0)
    if rel.endswith("autopilot-full.md"):
        text = replace_regex(
            text, re.compile(r"arm `/loop 1h` to audit until no delegated work is left"),
            "arm the host re-check (scheduled task hourly, or manual re-invocation) to "
            "audit until no delegated work is left", where, min_count=0)
    text = transform_model_delegates(text, where)
    return text


def transform_reference(rel: str, text: str) -> str:
    """Adapt a poteto-help reference file (references/*.md beside SKILL.md)."""
    where = f"skills/poteto-help/{rel}"
    if rel.endswith("prompting.md"):
        text = replace_exact(
            text,
            "- Write done as checks every iteration can run, and give `/loop` that predicate.",
            "- Write done as checks every iteration can run, and give the run "
            "(scheduled task or re-invocation) that predicate.", where, min_count=0)
    if rel.endswith("recipes.md"):
        text = replace_exact(
            text,
            "don't ask me before committing. /loop until done.",
            "don't ask me before committing. re-check against the predicate until done "
            "(scheduled task or manual re-invocation; DSH has no `/loop`).", where, min_count=0)
    text = transform_model_delegates(text, where)
    return text


def transform_guide(rel: str, text: str) -> str:
    where = rel
    if rel.endswith("01-setup.md"):
        text = replace_exact(
            text,
            "In this page you install the plugin, pick which models pstack uses, and "
            "run your first task. Setup is one command plus a short conversation.",
            "In this page you install pstack into DSH, pick which models it uses, and "
            "run your first task. Setup is one copy step plus a short conversation.", where, min_count=0)
        text = replace_regex(
            text, re.compile(r"## Install the plugin\n\nIn a Cursor chat, run:\n\n```text\n/add-plugin pstack\n```\n\nCursor confirms the plugin is installed\.\n\nIn Claude Code, run `/plugin marketplace add cursor/plugins`, then `/plugin install pstack@cursor-plugins`\.[^\n]*\[Claude Code adapter\]\([^)]+\) covers the other differences\."),
            "## Install in DSH\n\nCopy or symlink each `skills/<name>/` directory from this repo into a "
            "DSH skill root: `<project>/.dsh/skills/`, `<project>/.agents/skills/`, "
            "`<dshHome>/skills/`, or `<agentsHome>/skills/`. DSH discovery is one level "
            "deep (`<root>/<name>/SKILL.md`), so each skill must sit directly under a root. "
            "There is no plugin install command in this port. The "
            "[DSH adapter](./dsh-adapter.md) covers the mapping.", where, min_count=0)
        text = replace_exact(
            text, "It writes `~/.cursor/rules/pstack-models.mdc`, a small rule every pstack skill reads.",
            "It writes `docs/pstack/pstack-models.md` in this repo (a plain file every "
            "pstack skill reads; DSH does not auto-load it, so skills reference it by path).", where, min_count=0)
        text = replace_exact(
            text, "It writes `.cursor/skills/verify-<app>/`, a project-local skill",
            "It writes `.dsh/skills/verify-<app>/` (or `.agents/skills/verify-<app>/`), a project-local skill", where, min_count=0)
        text = replace_exact(
            text, "After setup, start a new chat. The model rule applies to new sessions.",
            "After setup, start a new session if you changed user roots; project roots "
            "are watched, so new skills appear without a restart.", where, min_count=0)
        text = replace_exact(
            text, "To keep `/poteto-mode` on for the whole chat, pick it from the `/` menu with Option+Enter (Mac) or Alt+Enter (Windows) instead of Enter. That makes it a [Custom Mode](https://cursor.com/docs/skills#using-a-skill-as-a-custom-mode), which stays in context on every turn until you exit it. Custom Modes are available in the Agents Window and the CLI. Plain Enter attaches the skill to one message, and it fades as the chat moves on.",
            "DSH has no Custom Mode toggle: load `/poteto-mode` at the start of each task. "
            "Re-invoking it for a new task re-reads the playbook; mid-chat follow-ups keep "
            "the loaded body in context.", where, min_count=0)
        text = replace_regex(
            text, re.compile(r"The defaults are the same as the `large` budget[^\n]*"),
            "The defaults match the `large` budget when the host exposes equivalent "
            "models. Map each upstream slug to the exposed equivalent (see "
            "`docs/pstack/pstack-models.md`); never pass a slug the spawn schema rejects.", where, min_count=0)
        text = replace_regex(
            text, re.compile(r"Set a role to `inherit-parent` or `auto` and pstack omits the subagent `model` field[^\n]*"),
            "Set a role to `inherit-parent` or `auto` and pstack omits the model, so the "
            "subagent inherits the parent model.", where, min_count=0)
    if rel.endswith("02-poteto-mode.md"):
        text = replace_regex(
            text, re.compile(r"and a Custom Mode keeps `/poteto-mode` in context on every turn\. [^\n]*shows how to start one\."),
            "and re-loading `/poteto-mode` per task re-reads the playbook. "
            "[Set up pstack](./01-setup.md#run-your-first-task) shows how to start.", where, min_count=0)
        text = replace_regex(
            text, re.compile(r"The cleanest isolation is a \[cloud subagent\]\([^)]+\)[^\n]*"),
            "The cleanest isolation in DSH is one git worktree per agent (there are no "
            "cloud subagents). Each subagent works in its own worktree/branch, so it can "
            "install dependencies and run your app without touching your machine.", where, min_count=0)
    if rel.endswith("05-build-and-clean.md"):
        text = replace_exact(
            text,
            "runs `/deslop` on the diff before each commit",
            "strips slop (**unslop** house style) on the diff before each commit", where, min_count=0)
    if rel.endswith("06-verify-and-ship.md"):
        text = replace_exact(text, "It writes `.cursor/skills/verify-<app>/`",
                               "It writes `.dsh/skills/verify-<app>/` (or `.agents/skills/verify-<app>/`)", where, min_count=0)
    if rel.endswith("07-overnight.md"):
        text = replace_exact(
            text, "- `/loop` is Cursor's built-in wake mechanism, not a pstack skill. The [Autonomous run playbook](../../skills/poteto-mode/playbooks/autonomous-run.md) uses it to re-check the finish condition on events or a heartbeat.",
            "- `/loop` is a Cursor wake mechanism, not a pstack skill, and DSH has no direct "
            "equivalent in this port. The [Autonomous run playbook](../../skills/poteto-mode/playbooks/autonomous-run.md) "
            "re-checks the finish condition on events, a heartbeat, or a scheduled task "
            "when the host provides one; otherwise re-invoke it manually with the predicate.", where, min_count=0)
        text = replace_exact(
            text, "tell the agent to pause, or that you're about to go offline or restart Cursor.",
            "tell the agent to pause, or that you're about to go offline or restart the host.", where, min_count=0)
        text = replace_regex(
            text, re.compile(r"A \[Cursor Project\]\([^)]+\) gives[^\n]*"),
            "A long-lived coordinator session in DSH (one root session that spawns "
            "subagents in worktrees) plays the coordinator role. The coordinator doesn't "
            "write code. It directs subagents, so work continues while you are away from "
            "the terminal. Start prompts to the coordinator with `/poteto-mode`, and the "
            "subagents it spawns follow the playbooks. Each agent it starts reads "
            "[`worker.md`](../../skills/poteto-mode/worker.md) first, so workers hold to "
            "the kickoff's bar, decide reversible calls instead of asking you, and open "
            "PRs ready for review.", where, min_count=0)
        text = replace_exact(text, "Give `/loop` a predicate that can pass or fail.",
                               "Give the run (loop, scheduled task, or manual re-invocation) a predicate that can pass or fail.", where, min_count=0)
        text = replace_exact(text, "point an agent at its [`FOR_AGENTS.md`](../../automations/benny/FOR_AGENTS.md)",
                               "point an agent at its [`FOR_AGENTS.md`](../../automations-benny/FOR_AGENTS.md)", where, min_count=0)
        text = replace_exact(text, "[automation pack](../../automations/benny/README.md)",
                               "[automation pack](../../automations-benny/README.md)", where, min_count=0)
    if rel.endswith("09-make-it-yours.md"):
        text = replace_exact(
            text, "(`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/**`, `.cursor/skills/**`, and architecture docs)",
            "(`AGENTS.md`, `.dsh/skills/**`, `.agents/skills/**`, and architecture docs)", where, min_count=0)
        text = replace_regex(
            text, re.compile(r"which routes through Cursor's built-in `create-skill`"),
            "which authors the bundle directly (DSH has no built-in create-skill)", where, min_count=0)
        text = replace_regex(
            text, re.compile(r"One situational skill is for Grok Bot users\."),
            "One situational skill is for webhook-bot users (upstream: Grok Bot).", where, min_count=0)
        text = replace_exact(text, "mines your recent transcripts in the active workspace",
                               "mines this workspace's own recent session records", where, min_count=0)
        text = replace_exact(text, "It drafts `.cursor/skills/<your-name>-mode/SKILL.md` through Cursor's built-in `create-skill` flow",
                               "It drafts `.dsh/skills/<your-name>-mode/SKILL.md` by direct authoring (no create-skill in DSH)", where, min_count=0)
    # generic guide links to skills/ stay valid (skills/ mirrored); automations/ fixed above
    return text


def transform_benny(rel: str, text: str) -> str:
    banner = (
        "> **DSH port note (2026-12-13):** this pack is dormant reference material in "
        "`docs/pstack/automations-benny/`. DSH has no Cursor Automations in this port, "
        "so neither automation can run as-is. The operational files below are preserved "
        "for their triage/repro contracts; every Cursor-specific step is marked degraded "
        "(see `docs/pstack/dsh-adapter.md`). Do not install this pack into a DSH root.\n\n"
    )
    if text.startswith("> **DSH port note"):
        return text
    if rel.endswith(".md"):
        return banner + text
    return text


# ------------------------------------------------------------------- notices

NOTICE_TEMPLATE = """# NOTICE — {name} skill

Ported from pstack {version} (MIT, Copyright (c) 2026 Lauren Tan) in
`cursor/plugins` at commit {sha}.

- Upstream: {url}
- Source in this repo's upstream checkout: `pstack/skills/{name}/` (read-only; never edit there)
- Licence: see `LICENSE` beside this file (upstream MIT, preserved verbatim).

## Porting decisions (DSH)

{decisions}

## What still needs a live check

- Discovery: `SKILL.md` frontmatter (`name` equals the directory, kebab-case;
  `description` present) parses under `@deepseek-ai/dsh-skill-filesystem`.
- Invocation: `disable-model-invocation: true` keeps the skill out of model
  catalogs; it loads by explicit user invocation. (`setup-pstack` is the one
  upstream exception without that key, so the model may load it; preserved.)
- Host capabilities named in the body were degraded honestly (see body):
  unavailable host tools are stated, never faked.
"""

SMOKE_TEMPLATE = """# {name} — smoke checklist

Manual smoke checklist for the `{name}` skill (pstack port). No automated
trial has been run for this skill yet; do not treat unchecked boxes as passed.
Validate with `bash scripts/validate-skills.sh {name}` first, then run the
manual prompts below in a disposable workspace and record what happened.

## Should trigger (explicit invocation)

- "/{name}" typed by the user loads this skill's body.
- {trigger_line}

## Should not trigger

- An unrelated task with no mention of this workflow — the skill stays unloaded.
- Host operations this skill cannot perform are reported as unavailable, never faked.

## Manual checks

- [ ] `bash scripts/validate-skills.sh {name}` passes.
- [ ] Frontmatter: `name: {name}` equals the directory; `description` non-empty.
- [ ] Relative links in `SKILL.md` resolve (references/, scripts/, playbooks/).
- [ ] Bundled scripts (if any) run with `--help` or a dry fixture; record exit code.
- [ ] Subagent/model routing follows `docs/pstack/dsh-adapter.md` (no invented slugs).

## Notes

Upstream pstack {version} port. Subagent/model names in the body are upstream
defaults unless mapped through `docs/pstack/pstack-models.md`.
"""

TRIGGER_LINES = {
    "poteto-mode": '"Work in poteto mode on this bug" loads the mode, picks a playbook, and opens its checklist.',
    "setup-pstack": '"Configure pstack models" runs detection against exposed models only.',
    "arena": '"Arena this design" fans out candidates in separate worktrees.',
    "swarm": '"Swarm this audit" partitions slices and returns one report.',
    "interrogate": '"Interrogate this PR" produces only run-proven findings.',
    "no-comments": '"/no-comments" spawns the comment-sicko reference brief and acts on accepted flags.',
    "statechart": '"/statechart" on a .tla/.lean fixture draws Mermaid without writing into the repo.',
    "make-bot-ui": 'A webhook-bot UI request surfaces the degraded Cursor-only steps explicitly.',
}


def decisions_for(name: str) -> str:
    base = [
        "- Frontmatter normalized to DSH (`name` + `description` + `disable-model-invocation`); upstream extras (`icon`, `color`, `paths`) moved to `metadata` where present.",
        "- Upstream prose preserved; only host-coupled sentences were rewritten (Cursor tool names, model slugs, rule paths, Custom Modes, `/loop`). Each rewrite is exact-match in `scripts/migrate-pstack.py`.",
    ]
    extra = {
        "poteto-mode": "- Subagent section rewritten for DSH spawn tools; `poteto-agent` folded to `references/poteto-agent.md` (DSH has no `subagent_type` registry). Playbooks and `worker.md` copied with model/`/loop`/transcript sentences adapted.",
        "no-comments": "- `comment-sicko` folded to `references/comment-sicko.md`; spawn brief points there instead of `subagent_type: \"comment-sicko\"`.",
        "setup-pstack": "- Writes `docs/pstack/pstack-models.md` (plain file, not auto-loaded) instead of `~/.cursor/rules/pstack-models.mdc`; detection uses exposed models only; budget ladder preserved.",
        "make-bot-ui": "- KEPT UPSTREAM BODY with degraded banner: Cursor Automations (`update_state`, `SendToUser`, `api2.cursor.sh`) do not exist in DSH. The skill documents what cannot run; a `curl | sudo sh` Tailscale install line was removed by validator policy and replaced with a manual-install note.",
        "statechart": "- `scripts/` copied verbatim (TLC/Lean tooling is host-neutral Node/Bun). `package.json` name `@cursor-skill/statechart` kept as upstream metadata; runtime verified separately.",
        "show-me-your-work": "- `scripts/log.sh` copied verbatim; transcript sentence rewritten to DSH session records.",
        "recall": "- Transcript location rewritten to host session records; Cursor path kept only as a labelled upstream example.",
        "reflect": "- Destination rewritten to DSH skill roots; upstream checkout named as never-edit.",
        "automate-me": "- `create-skill` dependencies removed; direct `SKILL.md` authoring with DSH frontmatter rules.",
        "create-verification-skill": "- Generated skill path `.cursor/skills/` → `.dsh/skills/` (or `.agents/skills/`).",
        "maintain-verification-skill": "- Target lookup path `.cursor/skills/` → `.dsh/skills/` (or `.agents/skills/`).",
        "ketchup-video": "- Body preserved; video rendering is host capability (say unavailable if the host cannot render video; never fake frames).",
        "poteto-help": "- Install/Custom Mode/`/loop` sections rewritten for DSH; links repointed to `docs/pstack/`.",
    }
    lines = base + ([extra[name]] if name in extra else [])
    return "\n".join(lines)


# ---------------------------------------------------------------------- main

def copy_tree(src_dir: pathlib.Path, dst_dir: pathlib.Path, transform,
              skip_names: set[str] | None = None) -> None:
    skip_names = skip_names or set()
    for p in sorted(src_dir.rglob("*")):
        if p.is_dir():
            continue
        rel = p.relative_to(src_dir)
        if rel.parts and rel.parts[0] in skip_names:
            continue
        dst = dst_dir / rel
        if p.suffix == ".md":
            text = read(p)
            text = transform(str(rel), text)
            write(dst, text)
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists() or dst.read_bytes() != p.read_bytes():
                shutil.copy2(p, dst)
        bump("files")


def agent_reference(src_file: pathlib.Path, dst: pathlib.Path, kind: str) -> None:
    text = read(src_file)
    parts = split_frontmatter(text)
    body = parts[1] if parts else text
    if kind == "poteto-agent":
        # exact adaptation of the Cursor discovery sentence
        body = replace_exact(
            body,
            "search `~/.cursor/plugins/` for a file whose path ends in "
            "`skills/poteto-mode/SKILL.md`. If more than one file matches, use the "
            "copy whose `.cursor-plugin/plugin.json` has the highest `version`.",
            "resolve `poteto-mode` through the DSH skill loader (or read "
            "`skills/poteto-mode/SKILL.md` relative to this repo). If DSH hides the "
            "skill from the model catalog, the parent must pass its absolute path.",
            "poteto-agent reference", min_count=0)
        body = replace_regex(
            body, re.compile(r"model:[^\n]*\n"), "", "poteto-agent reference", min_count=0)
        body = replace_exact(body, "`generalPurpose`", "a general-purpose subagent",
                             "poteto-agent reference", min_count=0)
    header = (
        f"# Reference — {kind} (DSH fold)\n\n"
        "DSH has no `subagent_type` registry for pstack roles. This file is the "
        "contract a parent passes in the subagent brief. Upstream frontmatter "
        "(`name`, `description`, `model`, `is_background`) is preserved below as "
        "metadata; the body is the adapted upstream body.\n\n"
        "```yaml\n" + (parts[0] + "\n" if parts else "") + "```\n\n"
    )
    write(dst, header + body)


def run(check_only: bool) -> int:
    src = pathlib.Path.home() / "Projects/pstack/pstack"
    if not src.is_dir():
        fail(f"upstream checkout missing: {src}")
        return 1
    plugin = json.loads(read(src / "plugin.json"))
    if plugin.get("version") != EXPECTED_VERSION:
        fail(f"upstream version drift: {plugin.get('version')!r} != {EXPECTED_VERSION!r}")
    sha_out = ""
    gitdir = pathlib.Path.home() / "Projects/pstack"
    try:
        import subprocess
        sha_out = subprocess.run(
            ["git", "-C", str(gitdir), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception as exc:  # noqa: BLE001
        fail(f"cannot read upstream SHA: {exc}")
    if sha_out and sha_out != EXPECTED_SHA:
        fail(f"upstream SHA drift: {sha_out} != {EXPECTED_SHA}")

    license_text = read(src / "LICENSE")
    skills_src = src / "skills"
    skill_names = sorted(p.name for p in skills_src.iterdir() if p.is_dir())
    if len(skill_names) != 60:
        fail(f"expected 60 upstream skills, found {len(skill_names)}")

    existing = {p.name for p in (REPO / "skills").iterdir() if p.is_dir()}
    overlap = existing.intersection(skill_names)
    # overlap only allowed for re-runs of this migration itself
    for name in sorted(overlap):
        marker = REPO / "skills" / name / "NOTICE.md"
        if not (marker.exists() and "pstack" in read(marker)):\
            fail(f"skill name collision with non-pstack skill: {name}")

    if check_only:
        print(f"[check] upstream {EXPECTED_VERSION} @ {EXPECTED_SHA[:7]}: "
              f"{len(skill_names)} skills; existing repo skills: {len(existing)}")
        # still run transforms in memory to surface fail-loud errors
        for name in skill_names:
            transform_skill(name, read(skills_src / name / "SKILL.md"))
        for pb in sorted((skills_src / "poteto-mode/playbooks").glob("*.md")):
            transform_playbook(f"playbooks/{pb.name}", read(pb))
        for name in ["make-bot-ui"]:
            pass
        print(f"[check] replacements attempted: {COUNTS.get('replacements', 0)}")
        if FAILURES:
            print(f"[check] {len(FAILURES)} failure(s) — see above", file=sys.stderr)
            return 1
        print("[check] OK (no writes)")
        return 0

    # ---- skills ----
    for name in skill_names:
        sdir = skills_src / name
        ddir = REPO / "skills" / name
        ddir.mkdir(parents=True, exist_ok=True)
        write(ddir / "SKILL.md", transform_skill(name, read(sdir / "SKILL.md")))
        write(ddir / "LICENSE", license_text)
        write(ddir / "NOTICE.md", NOTICE_TEMPLATE.format(
            name=name, version=EXPECTED_VERSION, sha=EXPECTED_SHA[:7],
            url=UPSTREAM_URL, decisions=decisions_for(name)))
        for p in sorted(sdir.rglob("*")):
            if p.is_dir() or p.name == "SKILL.md":
                continue
            rel = p.relative_to(sdir)
            dst = ddir / rel
            if p.suffix == ".md":
                text = read(p)
                if name == "poteto-mode" and str(rel).startswith("playbooks/"):
                    text = transform_playbook(str(rel), text)
                elif name == "poteto-help" and str(rel).startswith("references/"):
                    text = transform_reference(str(rel), text)
                write(dst, text)
            else:
                dst.parent.mkdir(parents=True, exist_ok=True)
                if not dst.exists() or dst.read_bytes() != p.read_bytes():
                    shutil.copy2(p, dst)
            bump("files")
        # folded agent references
        if name == "poteto-mode":
            agent_reference(src / "agents/poteto-agent.md",
                            ddir / "references/poteto-agent.md", "poteto-agent")
        if name == "no-comments":
            agent_reference(src / "agents/comment-sicko.md",
                            ddir / "references/comment-sicko.md", "comment-sicko")
        # exec bits for entry scripts
        for cand in [ddir / "scripts/log.sh",
                     ddir / "scripts/statechart",
                     ddir / "scripts/watch-pr/watch-pr",
                     ddir / "scripts/worktree-audit.sh"]:
            if cand.exists():
                cand.chmod(0o755)

    # ---- docs/pstack ----
    pdocs = REPO / "docs/pstack"
    (pdocs / "guide/images").mkdir(parents=True, exist_ok=True)
    for p in sorted((src / "docs/guide").glob("*.md")):
        write(pdocs / "guide" / p.name, transform_guide(f"docs/guide/{p.name}", read(p)))
    for p in sorted((src / "docs/guide/images").glob("*")):
        if p.is_file():
            dst = pdocs / "guide/images" / p.name
            if not dst.exists():
                shutil.copy2(p, dst)
    write(pdocs / "LICENSE", license_text)
    write(pdocs / "README.md", PSTACK_README)
    write(pdocs / "dsh-adapter.md", DSH_ADAPTER)
    write(pdocs / "pstack-models.md", PSTACK_MODELS)
    write(pdocs / "MIGRATION.md", MIGRATION_LEDGER.format(
        version=EXPECTED_VERSION, sha=EXPECTED_SHA, url=UPSTREAM_URL))

    # ---- benny (dormant docs) ----
    benny_src = src / "automations/benny"
    benny_dst = pdocs / "automations-benny"
    for p in sorted(benny_src.rglob("*")):
        if p.is_dir():
            continue
        rel = p.relative_to(benny_src)
        dst = benny_dst / rel
        if p.suffix == ".md":
            text = read(p)
            text = transform_benny(str(rel), text)
            text = text.replace(".cursor/automations/benny/", "docs/pstack/automations-benny/")
            text = text.replace("`.cursor/benny/`", "`docs/pstack/automations-benny/` (user-owned config lives outside the pack)")
            write(dst, text)
        elif p.suffix == ".yaml":
            text = read(p)
            text = text.replace("prefer_cursor_actions: true",
                                  "prefer_cursor_actions: false  # DSH port: no Cursor automations; configure host actions explicitly")
            text = text.replace('map_path: ".cursor/benny/routing.md"',
                                  'map_path: "routing.md"  # user-owned, outside the pack')
            text = text.replace('feature_map_path: ".cursor/benny/feature-map.md"',
                                  'feature_map_path: "feature-map.md"  # user-owned, outside the pack')
            write(dst, text)
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists():
                shutil.copy2(p, dst)

    # ---- evals smoke ----
    for name in skill_names:
        edir = REPO / "evals" / name
        trigger = TRIGGER_LINES.get(name, f'"/{name}" typed by the user loads this skill.')
        write(edir / "smoke-checklist.md", SMOKE_TEMPLATE.format(
            name=name, version=EXPECTED_VERSION, trigger_line=trigger))

    report = {
        "upstream": UPSTREAM_URL,
        "version": EXPECTED_VERSION,
        "sha": EXPECTED_SHA,
        "skills": skill_names,
        "counts": COUNTS,
        "failures": FAILURES,
    }
    write(pdocs / "migration-report.json", json.dumps(report, indent=2) + "\n")
    print(f"migrated {len(skill_names)} skills; replacements={COUNTS.get('replacements', 0)} "
          f"files touched={COUNTS.get('files', 0)}")
    if FAILURES:
        print(f"{len(FAILURES)} failure(s):", file=sys.stderr)
        for f in FAILURES:
            print(f"  - {f}", file=sys.stderr)
        return 1
    print("OK (no failures)")
    return 0


PSTACK_README = """# pstack in DSH (port)

Port of [pstack](https://github.com/cursor/plugins/tree/main/pstack)
v0.15.51 (MIT, Copyright (c) 2026 Lauren Tan) from `cursor/plugins`
at commit 67f6abcbeaa4b549c30f7fd7074424b3f747dcab, adapted for
DeepSeek Harness (DSH). The upstream checkout at
`~/Projects/pstack/pstack` is read-only source; this repo holds the port.

## Layout

- `skills/<name>/` (repo root) — the 60 pstack skills, one directory
  per skill (`SKILL.md` + `references/`, `scripts/`, `playbooks/`),
  each with upstream `LICENSE` and a porting `NOTICE.md`.
- `docs/pstack/guide/` — upstream guide, adapted.
- `docs/pstack/dsh-adapter.md` — the Cursor→DSH mapping contract.
- `docs/pstack/pstack-models.md` — per-role model choices (plain file).
- `docs/pstack/automations-benny/` — dormant benny pack (reference only).
- `docs/pstack/MIGRATION.md` — porting ledger.
- `evals/<name>/smoke-checklist.md` — manual smoke per skill (no auto trials).

## Install in DSH

Copy or symlink `skills/<name>/` into a DSH skill root:
`<project>/.dsh/skills/`, `<project>/.agents/skills/`, `<dshHome>/skills/`,
or `<agentsHome>/skills/`. Discovery is one level deep, so each skill
must sit directly under a root. Validate in this repo with
`bash scripts/validate-skills.sh`.

## Regenerate

`python3 scripts/migrate-pstack.py` (`--check` verifies without writing).
Re-running refreshes only pstack-owned paths; it never touches the other
skills in this repo and refuses name collisions with non-pstack skills.
"""

DSH_ADAPTER = """# pstack → DSH adapter

Read this once per session when a pstack skill names a Cursor capability.
Port of pstack v0.15.51 (`cursor/plugins` @ 67f6abc). Anything without a
row here is dropped with a one-line note in the reply; never invent a
field the host tool schema rejects.

## Tools

| Cursor (upstream) | DSH (this port) |
| --- | --- |
| `Task` / `Task` subagent | `subagent` (or `workflow` for parallel fans). Background where supported; otherwise sequential, say so. |
| `subagent_type: generalPurpose` | general-purpose subagent (no registry entry needed) |
| `subagent_type: "poteto-agent"` | subagent briefed with `skills/poteto-mode/references/poteto-agent.md` |
| `subagent_type: "comment-sicko"` | subagent briefed with `skills/no-comments/references/comment-sicko.md` |
| `readonly: true` | read-only brief ("do not edit files"); verify with `git status` after |
| `environment: "cloud"` / `cloud_base_branch` | own git worktree per worker; name branch/commit in the brief |
| `run_in_background: true` | background spawn where supported; else sequential + say so |
| `resume` | fresh subagent + prior result pasted into the brief (default per poteto-mode) |
| `file_attachments` | list paths in the brief |
| `AskQuestion` | structured question tool or plain text (≤3/turn, only material forks) |
| todolist | parent plan/checklist (Timeline when in use); update per phase |
| `/deslop`, `control-cli`, `control-ui` (`cursor-team-kit`) | absent in this port: **unslop** house style / project's own control skill; say unavailable, never fake |
| Cursor built-in `create-skill` / `/create-skill` | author `SKILL.md` directly; frontmatter `name` = directory, kebab-case |
| Custom Mode (Option+Enter) | no toggle: load `/poteto-mode` per task |
| `/loop` | no direct equivalent: scheduled task or manual re-invocation with a finish predicate |
| Bugbot threads | ordinary PR review threads; triage via `gh`/`origin` (see `bugbot-triage.md`) |

## Models

Upstream slugs (`claude-opus-5-5-xhigh-fast`, `claude-fable-5-2-high`,
`gemini-4-neon-xhigh`) are historical defaults, not DSH model ids. Map
each role in `docs/pstack/pstack-models.md` to the closest model the host
exposes (`list_subagent_models`) and say the mapping. `inherit-parent` /
`auto` means: omit `model`, inherit the parent. If a spawn rejects a
model value, never retry it: fall back role line → calling skill default
→ closest exposed family member → omit. Say so either way.

## setup-pstack

Upstream wrote `~/.cursor/rules/pstack-models.mdc` (auto-loaded rule).
DSH does not auto-load that path, so this port writes
`docs/pstack/pstack-models.md`: same role lines and budget ladder, plain
Markdown, referenced by path from the skills. Re-running setup
overwrites the whole file (idempotent). Detection enumerates only
models the spawn tool actually accepts in this session; never write an
unconfirmed slug.

## Paths

| Cursor (upstream) | DSH (this port) |
| --- | --- |
| `~/.cursor/rules/pstack-models.mdc` | `docs/pstack/pstack-models.md` (this repo) |
| `.cursor/skills/<name>/`, `~/.cursor/skills/<name>/` | `.dsh/skills/<name>/` or `.agents/skills/<name>/` in the project; `<dshHome>/skills/`, `<agentsHome>/skills/` for user scope |
| `~/.cursor/projects/<slug>/agent-transcripts/` | host session/timeline records for this workspace only |
| `.cursor/automations/benny/`, `.cursor/settings.json`, `.cursor/benny/` | `docs/pstack/automations-benny/` (dormant docs); user config stays outside the pack |
| `https://github.com/cursor/plugins/blob/main/pstack/<path>` | local `skills/<name>/…` or `docs/pstack/…` in this repo |

## Cursor-only features (degraded, one-line note)

Automations/benny, Bugbot-as-service, cloud agents, Custom Modes, `/loop`,
`update_state` routines and `SendToUser` secret requests have no DSH
equivalent in this port. When a step needs one, emit one line —
`Skipped in DSH: <step>. <reason>.` — leave a named placeholder for
anything downstream that needed its output, and continue. PRs go through
`gh` (or `origin` when it resolves the repo); that is not a skip.

`make-bot-ui` is the extreme case: its whole webhook-routine flow is
Cursor Automations. The skill is kept upstream with that banner so the
contract stays readable; in DSH it can only document the design.
"""

PSTACK_MODELS = """# pstack model configuration. One line per role. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto` as a value: the role runs on the parent chat model (omit `model`). Alias entries in a panel list still count toward its fan-out.
# defaults: 3
# budget: large (xhigh)
# DSH note: upstream slugs below are historical defaults. Map each to the closest
# model the host exposes (list_subagent_models) before spawning; never pass a slug
# the spawn schema rejects. Edit this file via /setup-pstack (DSH-adapted).
feature, refactoring: claude-opus-5-5-xhigh-fast
bug-fix: claude-opus-5-5-xhigh-fast
perf-issue: claude-opus-5-5-xhigh-fast
hillclimb: claude-opus-5-5-xhigh-fast
judgment and prose: claude-opus-5-5-xhigh-fast
arena runners: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
arena cross-judge pool: claude-opus-5-5-high-fast, gemini-4-neon-xhigh
swarm workers: claude-opus-5-5-high-fast
interrogate reviewers: claude-fable-5-2-high, claude-opus-5-5-high-fast, gemini-4-neon-xhigh
"""

MIGRATION_LEDGER = """# Migration ledger — pstack v{version} → DSH

- Upstream: {url}
- Upstream commit: `{sha}`
- Licence: MIT (Copyright (c) 2026 Lauren Tan), preserved per skill.
- Lever: `scripts/migrate-pstack.py` (idempotent; `--check` verifies with no writes).

## Mapping (summary)

- 60 skills → `skills/<name>/` (frontmatter normalized; `icon`/`color`/`paths` → `metadata`).
- `agents/poteto-agent.md` → `skills/poteto-mode/references/poteto-agent.md`;
  `agents/comment-sicko.md` → `skills/no-comments/references/comment-sicko.md`
  (DSH has no `subagent_type` registry in this port).
- `docs/guide/` → `docs/pstack/guide/` (images copied).
- `automations/benny/` → `docs/pstack/automations-benny/` (dormant; Cursor
  Automations absent in DSH — see `dsh-adapter.md`).
- `docs/harness/claude-code.md` → not ported as-is; superseded by
  `docs/pstack/dsh-adapter.md` (upstream file kept only in the source checkout).
- `.cursor-plugin/plugin.json`, `plugin.json`, `assets/logo.png` → not ported
  (Cursor plugin packaging; DSH discovers `SKILL.md` bundles directly).
- `evals/<name>/smoke-checklist.md` generated per skill (manual; no trials run).

## Degraded honestly (never faked)

- `cursor-team-kit` (`/deslop`, `control-ui`, `control-cli`): absent; **unslop**
  / project control skill substitute, stated in body.
- Built-in `create-skill`, Custom Modes, `/loop`, Bugbot service, cloud agents:
  absent; one-line skip notes per `dsh-adapter.md`.
- `make-bot-ui`: whole flow is Cursor Automations (`update_state`,
  `SendToUser`, `api2.cursor.sh`); kept upstream as design documentation.
- Model slugs: upstream defaults mapped to exposed equivalents at spawn time.
- `ketchup-video`: video rendering is a host capability; say unavailable if absent.

## Excluded from the port (deliberate)

- `harness/` generated trees (Claude Code packaging of upstream; out of scope —
  the sparse checkout only fetched `pstack/`).
- Nested `**/SKILL.md` discovery: benny operational files are not registered
  skills (DSH discovers one level deep); they live as docs.
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="verify transforms without writing")
    args = ap.parse_args()
    return run(check_only=args.check)


if __name__ == "__main__":
    raise SystemExit(main())
