# dsh-skills

Skills for deepseek-harness: generate, port, update, and optimize agent
skills, and measure whether a change actually helps before keeping it.

## Layout

```text
skills/<name>/       one skill per directory (SKILL.md + references/, scripts/, resources)
                     + optional agents/<id>.md launchable subagent definitions
evals/<name>/        eval suite for a skill: tasks, graders, summaries
scripts/             repo-level runners (run-evals.sh, eval-skill.py)
plugin/              DSH bundle (@local/dsh-skills): loads skills/ dynamically
plugins/opencode-console/
                     DSH bundle (@local/dsh-opencode-console): OpenCode Console
                     usage/models companion UI for the official integration
```

## Skill format (assumption)

Skills use the standard, host-neutral `SKILL.md` with `name` +
`description` YAML frontmatter — the same shape as the local
`~/.agents/skills` convention. This was adopted as the reversible default
for deepseek-harness conventions; if deepseek-harness declares a different
convention later, adapt the frontmatter here rather than forking content.

## Adding or porting a skill

1. Copy the source skill into `skills/<name>/`. Never edit a source cache
   or upstream checkout in place — this repo holds the port.
2. Make it host-neutral: no absolute home paths, no host-plugin names baked
   into routing, no host-specific tool contracts presented as required,
   no placeholder literals for the skill directory. Resolve script paths
   relative to the directory containing `SKILL.md`.
3. Degrade host-specific capabilities honestly: use the host's tool if it
   provides one, otherwise say it is unavailable and fall back (for
   images: the user's own image or drawn SVG, marked as a stand-in;
   never pass a fallback off as the generated thing).
4. Preserve licences and notices shipped with the source. Record porting
   decisions (exclusions, renamed markers, degraded contracts) below or in
   the skill's own notice files.
5. Add `evals/<name>/` and commit in small, verifiable steps.

## Loading these skills in DSH

The `plugin/` bundle (`@local/dsh-skills`) mounts this repository's
`skills/` into every shipped Web preset (`standard`, `chat`, `ptc`,
`minimal`, `cordis`) through `dsh-skill-filesystem`'s `customSkillDirs`,
with the provider's watcher on: creating `skills/<name>/SKILL.md` makes the
skill appear in the catalog at the next step, and deleting it retires the
name — no reinstall, no restart. The repository root outranks
`~/.agents/skills`, so skills present in both places load from here;
`references/` and `scripts/` inside each skill resolve relative to the
skill directory. The bundle also registers a `dsh_skills` tool: list/show
eval suites, run an eval, and list launchable subagents (below). It never
copies skills into the profile — `git pull` here is the update path.

Install once from this repo root (then restart DSH, or reload the row in
Plugins):

- Agent tool: `plugin_manager install_bundle` with target `<this-repo>/plugin`.
- GUI: **Plugins** → **Add plugin** → local directory `<this-repo>/plugin`.

Verify in a new session: ask for the available skill names — `browse` and
`design` (repo-only) must appear alongside the `~/.agents/skills` ones.
Full contract, precedence and limits: `plugin/docs/DETAIL.md`.

Subagents: a skill may ship `skills/<name>/agents/<id>.md` (frontmatter
`name` matching the file id, optional `description`/`tools`, body = persona
prompt). Valid definitions register as agent presets `<skill>-<id>` and
launch with the subagent tools; invalid files are skipped with a warning.
`scripts/validate-skills.sh` checks the same contract (directory optional).

## OpenCode Console usage plugin

`plugins/opencode-console/` (`@local/dsh-opencode-console`) is a companion
to the official OpenCode Console integration (`npx @opencode/console setup
deepseek-harness`), which owns the Console sign-in, workspace model routes,
policies, MCP servers, skills, and instructions. This bundle adds what that
integration does not show: a composer indicator (OpenCode Go monthly usage,
or 7-day spend when Go is not subscribed) and an **OpenCode Console**
sidebar panel with the active models, Go usage meters, budget policies, and
7- and 30-day spend, plus a link to Console Billing for the prepaid balance
(the Console API does not expose it).

It also adds an **OpenCode Console** group to the composer's model selector
with the workspace's active chat models (plus Console-managed provider
connections). This is additive: the official `opencode` and `opencode-go`
groups and the current default model stay as they are. Each model's thinking
levels from Console appear as the selector's **Effort** menu and in the panel.

Install it like the skills bundle:

- Agent tool: `plugin_manager install_bundle` with target
  `<this-repo>/plugins/opencode-console`.
- GUI: **Plugins** → **Add plugin** → local directory
  `<this-repo>/plugins/opencode-console`.

The panel reads the same Console sign-in as the official integration
(`OPENCODE_API_KEY`, or the Console CLI's stored OAuth session, refreshed
through the CLI when needed). Details, data sources, limits, and the
Console feature/API research: `plugins/opencode-console/docs/DETAIL.md` and
`plugins/opencode-console/docs/RESEARCH.md`.

## Running evals

```bash
scripts/run-evals.sh design
```

The design suite lives in evals/design (tasks, instructions, deterministic
grader, oracles, runner, aggregator). Each trial runs an isolated workspace,
once without the skill (baseline) and once with it, so the delta is the
skill's contribution, not the model's. The runner parses each transcript for
an actual skill invocation and records it; an untriggered with-skill trial is
retried once, then recorded as a trigger failure separate from the artifact
outcome. The primary metric is the v2 artifact pass rate (static contract
AND rendered audit AND interaction probe, intention-to-treat over assigned
trials); triggered rate and end-to-end rate are reported alongside it.
Smoke test:

    scripts/run-evals.sh design --tasks T2 --trials 1 --jobs 2 --run-id smoke1

Full suite: scripts/run-evals.sh design (6 tasks x 3 trials x 2 arms).
Options: --arm both|with_skill|without_skill, --skill-dir PATH,
--tasks T1,T2, --trials N, --jobs N, --run-id ID. See evals/design/README.md.

**Convergence rule:** stop optimizing a skill when iteration-to-iteration
change is < 1 percentage point after at least 2 iterations. Two flat
iterations in a row means further edits are noise, not signal.

Design optimization loop (v2 artifact rate, n=18/arm; details,
Wilson/SEM, and caveats in
[evals/design/OPTIMIZATION.md](evals/design/OPTIMIZATION.md)):

| condition | artifact | triggered | e2e |
| --- | --- | --- | --- |
| baseline (v2 regrade) | 27.8% (5/18) | 0% | 27.8% |
| with-skill v0 (v2 regrade) | 83.3% (15/18) | 77.8% | 77.8% |
| iter1 A (promoted, canonical) | 100% (18/18) | 100% | 100% |
| iter1 B | 77.8% (14/18) | 83.3% | 77.8% |
| iter2 C / D (on A) | 100% (18/18) each | 100% | 100% |

Best iter2 improvement over A was 0.0 pp (< 1 pp) after 2 iterations,
so the rule above is formally met — with the ceiling caveat that at
100% no variant can strictly beat the best (see OPTIMIZATION.md).
Machine-readable numbers: `evals/design/results-summary-final.json`.

Trial outputs under `evals/<name>/results/` are git-ignored (they are
large, regenerable, and machine-specific), while eval suites are kept.
Counted-cohort `summary.json` files are force-added per campaign (see
the eval-campaign table below); transcripts, `results.jsonl`, workspaces,
and invalid-cohort summaries stay git-ignored on disk — the suite and
counted summaries are the reusable asset, the raw trials are not.

Generic skills use the generalized harness (design keeps its legacy
runner):

    scripts/run-evals.sh <skill> --run-id iter0
    python3 scripts/eval-skill.py <skill> --eval-dir evals/<skill> --skill-dir skills/<skill> --trials 3 --arm both --model <model> --run-id iter0

`scripts/run-evals.sh --help` and `python3 scripts/eval-skill.py --help`
document the manifest, grader contract, and isolation. The exact
per-iteration commands (model, jobs, timeout, trial base) are recorded
in each `evals/<name>/OPTIMIZATION.md`.

## Eval campaign final table (2026-12-13)

Per-skill baseline-vs-with-skill campaigns for the 14 anomalyco skills,
plus design (exempt, prior campaign). Primary = mean grader score
(0-1, intention-to-treat); pass and triggered are counts in the final
counted run. Full provenance per skill: evals/<name>/OPTIMIZATION.md
and the counted-cohort results/*/summary.json files committed with
each suite. Invalid/partial cohorts are labelled in OPTIMIZATION.md
and stay git-ignored on disk; cohorts are never averaged.

| Skill | Baseline final (mean; pass; trig) | With-skill final (mean; pass; trig) | Counted runs | Final succ. delta pp | Conv. | Outcome | Model cohort |
| --- | --- | --- | --- | --- | --- | --- | --- |
| baku | iter2f 1.000; 9/9; 0/9 | 1.000; 9/9; 6/9 | 3 (iter0f, iter1f, iter2f) | 0.00 | Y | Not promoted (tie at 1.0) | muse (see note) |
| blood | iter2 1.0; 15/15; 0/15 | 1.0; 15/15; 12/15 | 3 (iter0-2) | 0.0 | Y | Not promoted (tie; iter1/2 trig 12/15 vs iter0 7/15 secondary) | deepseek |
| browse | iter2-v2 0.8056; 3/9; 0/9 | 1.0000; 9/9; 6/9 | 3 (iter0, iter1-v1, iter2-v2) | 0.00 (final-grader) | Y | Not promoted (tie regraded 1.0); navigation PARTIAL | muse |
| design | prior baseline-v2 0.2778; 5/18; 0/18 | prior iter1 A 1.0000; 18/18; 18/18 | prior conditions | 0.0 (iter2 vs A) | Y* | Exempt: prior canonical iter1 A retained | prior (see OPTIMIZATION) |
| hex | iter3 0.9484; 12/12; 0/12 | 1.0; 12/12; 9/12 | 4 (iter0-3) | 0.0 | Y* | PROMOTED v2 (status-first checklist, isolated-HOME gate, generic trigger sentence) | deepseek |
| models-dev | iter3 0.9583; 11/12; 0/12 | 1.0; 12/12; 9/12 | 4 (iter0-3) | 0.00 | Y | Not promoted (tie iter0 1.0) | deepseek |
| opencode-drive | drive-iter1-v1 1.0; 9/9; 0/9 | 1.0; 9/9; 6/9 | 2 muse-env (iter0, iter1) | +7.94* | Y* | PROMOTED v1 skeleton (explicit wait timeouts, neutral TMPDIR/media; iter0 with 0.9206/base 1.0) | muse |
| openmono | openmono-iter2-v2 1.0; 12/12; 0/12 | 1.0; 12/12; 9/12 | 3 (iter0, iter1-v1, iter2-v2) | 0.0 | Y | Not promoted (tie corrected iter0 1.0/0.9167) | deepseek |
| opentunnel | ot-iter2 0.9539; 12/12; 0/12 | 1.0; 12/12; 9/12 | 3 (iter0, ot-iter1, ot-iter2) | 0.0 | Y | Not promoted (tie ceiling; iter0 base 0.8809) | deepseek |
| psychoscript | iter3 rerun 0.7889; 3/9; 0/9 | 1.0000; 9/9; 7/9 | 4 (iter0-current, v1desc, v2work, iter3 rerun) | 0.00 | Y | NOT promoted (special: pooled canonical iter0+iter3 with 0.9056, 16/18; v1/v2 scratch only) | deepseek |
| rift | iter3 0.7833; 3/9; 0/9 | 1.0; 9/9; 6/9 | 4 counted (iter0-clean, iter1-3) | 0.00 | Y | PROMOTED iter2 (checklist + report gate; tie iter3 1.0, smaller/first) | deepseek |
| rune-ui | rune-ui-iter3-v3 0.8500; 9/12; 0/12 | 0.9167; 11/12; 9/12 | 4 (iter0-3) | -2.77 overall (relevant 0.00) | N+ | Not promoted (corrected iter0 with 1.0/base 0.8083; relevant 1.0 every run) | deepseek |
| strobe | iter2 0.9417; 5/9; 4/9 | 1.0; 9/9; 7/9 | 3 (iter0-2) | 0.00 | Y | PROMOTED v1 (verdict-file bullet; v1/v2 tie 1.0, v1 smaller/first) | muse |
| tear | iter2 1.0; 9/9; 0/9 | 1.0; 9/9; 6/9 | 3 (iter0-2) | 0.0 | Y | Not promoted (tie ceiling both arms) | deepseek |
| terminal-control | iter2 1.0; 9/9; 0/9 | 1.0; 9/9; 6/9 | 3 (iter0-2) | 0.0 | Y | Not promoted (tie ceiling both arms) | deepseek |

Notes: Final succ. delta is the successive with-skill primary delta on the
final step. *Drive converged by ceiling: iter0-to-iter1 is a +7.94 pp
improvement to 1.0 (within-run delta iter1 0.00). Hex/design Y* carry
the ceiling/cap caveats in their OPTIMIZATION.md. +Rune-ui is N on the
overall mean (-2.77 pp, driven by untriggered-control variance; relevant
tasks 0.00 pp every step) and stopped at the 4-candidate cap.
Triggered overall includes should-not-trigger controls (0 expected);
relevant-task trigger detail is in each OPTIMIZATION.md. Where baseline
also sits at 1.0 (blood, baku-muse, tear, terminal-control, openmono
iter1/2, models-dev iter0), the suite cannot rank variants - a tie
keeps the current skill. Regraded iter0 rows (committed summaries are
as-written): openmono corrected with 1.0/base 0.9167, rune-ui corrected
with 1.0/base 0.8083, browse iter0/iter1 regraded with 1.0000 under the
final grader; the final runs above are under the fixed/final graders.
Psychoscript is the special no-promotion: canonical SKILL.md sha256
unchanged (92749100330678cd...), iter0 was flake-depressed, and
v1/v2 gains sit in the T3 control where the skill was not loaded.

**Model switch.** DeepSeek deepseek/deepseek-flash credits were
exhausted (HTTP 402 insufficient_balance), detected during baku iter0
(quota-killed, invalid); opencode-drive also hit 402 mid-iter0 (partial
cohort discarded) and isolated-muse no-route cohorts (baku iter0m,
drive-iter0-muse) were discarded as invalid. Counted cohorts after the
switch used exactly opencode-go/muse-ember-1.1-free (no #max):
baku iter0f/iter1f/iter2f (fake-HOME wrapper), opencode-drive muse-env
iter0/iter1 (OPENCODE_API_KEY env injection), strobe all iterations
(env-key credential + outside-aside symlink isolation), browse all
iterations (env-key wrapper). Skills completed before exhaustion ran a
single DeepSeek cohort: blood, models-dev, openmono, psychoscript, hex,
rift, tear, rune-ui, opentunnel, terminal-control. Each summary.json
records its model; nothing is averaged across cohorts - the table uses
the counted cohort only.

Limits: browse navigation is PARTIAL (status/plan tasks only; isolated
env has no real profile/extension, so navigation/snapshot/execute stay
unverified). Rune-ui grading is static-artifact only (no per-trial
builds or GUI), and its baseline T1/T3 ceilings are inflated by shared
/tmp clone discovery (disclosed confound). Terminal-control tmux
baseline also captured alternate-screen output there, a disclosed
discrimination limit - that verdict rests on the smoke/PTY evidence,
not on a primary delta in this suite.

## Skills

### design (v0 port)

Ported from the ZCode official `design` plugin, version 0.8.0, as cached
under `~/.zcode/cli/plugins/cache/zcode-plugins-official/design/0.8.0/skills/design`
at port time. Upstream attribution and third-party licences for the
bundled resources are retained in
`skills/design/design-resources/NOTICE.md` and
`skills/design/design-resources/LICENSE.md` (Apache-2.0) and the
per-directory licences beside them. The repo-level `LICENSE` (MIT,
Copyright (c) 2026 Arggon) covers this repo's own scaffolding; it does
not replace those upstream notices, which travel with the files.

Porting decisions for v0:

- Excluded skeletons were **not copied**: `live-artifact`,
  `live-dashboard`, `hyperframes`, `video-shortform`. They need host
  runtimes this port does not assume; re-add them deliberately, with
  their runtime requirements stated, if a target host provides them.
- Delivered-design marker renamed from the source host's attribute to
  `data-design` on `<html>`.
- Plugin routing rewritten host-neutrally: in-chat views are the host's
  job if it offers them, and this skill never generates `.pptx` directly
  (use a host presentation capability if present, else deliver the HTML
  deck and say no pptx was produced).
- Image generation degraded to "the host's image tool, if any": if none
  is available, say so and fall back to the user's image or SVG stand-ins,
  preserving the original honesty rules.
- `BRAND-DISCLAIMER.md` count corrected from 149 to the 23 design systems
  actually shipped in this port.
- Everything else — triggers, CREATE/REDESIGN/interact routing, hard
  rules, quality bar, and output contracts (standalone `file://` HTML,
  inline CSS and classic script) — is preserved from 0.8.0.

### Anomalyco skills (ported and new)

Fourteen anomalyco skills ship from the anomalyco catalog in
[docs/anomalyco-catalog.md](docs/anomalyco-catalog.md) (104 repos;
per-repo verdicts in `docs/anomalyco-status.tsv`, merged into the catalog
on regeneration): `baku`, `blood`, `browse`, `hex`, `models-dev`,
`opencode-drive`, `openmono`, `opentunnel`, `psychoscript`, `rift`,
`rune-ui`, `strobe`, `tear`, `terminal-control`. With `design` above,
`bash scripts/validate-skills.sh` checks 15 skills in total.
Wave-3 verdicts, preferences, and the L1/L2 learnings are in
[docs/replacements-and-learnings.md](docs/replacements-and-learnings.md)
(incumbent census, replacer matrix, typography, Rune UI, meta principles);
its section 6 records that the Wave-3 catalog sync was hand-edited, not
regenerated:

| Skill | Origin | Use | Smoke verdict |
| --- | --- | --- | --- |
| `baku` | ported | Default Blender route: drive Blender 5.3 via `ba` / Psychoscript (no Python) for generic Blender work | PASS full-path ba 0.5.1 session.ping/shutdown + tiny cube save/render 2026-12-13 (sha-verified restore, NOT on PATH — use full path) |
| `hex` | ported | Local Hex voice dictation CLI: transcripts, transcription, settings | PASS hex 3.8.1 status --json |
| `opencode-drive` | ported | Drive isolated OpenCode instances via Effect programs | PASS bun 1.4.5: bunx --help/--version, clone bun run check; Wave-1 scripted run PASS (WAVE1_SIM_OK screenshot), live start PARTIAL port conflict |
| `strobe` | ported | Measure and explain performance of pages, apps and processes | PASS 0.44.1; strobe up verified 2026-12-13 (daemon/autostart/skill/engine/MCP), cli bench verdict slower exp_903218 |
| `tear` | ported | Property and model tests with shrinking and replay tokens | PASS doctor via npx and bunx (bun 1.4.5); Wave-1 model green/bug/replay cycle 100/100 |
| `blood` | new | Default for equivalent simple shell tasks: Blood tools `bgrep`, `bfd`, `bdu`, `bjq`, `bawk` over `rg`/`fd`/`du`/`jq`/`gawk` when installed (exceptions in skill) | PASS x5 tools fixture tasks; default-route live gate 2026-12-13 all exit 0; A/B parity smoke only (upstream ratios claimed-upstream); install manual tarball+SHA256 to ~/.local/bin; 0.1.x caveat — pin versions, no `--self-update` mid-task |
| `browse` | new-reconciled | Drive the user's real browser via the browse extension and relay | PASS read-only --version/status/tools; navigation unverified |
| `psychoscript` | new | Embed the confined, resumable Psychoscript runtime library | PASS prior dated node/bun 1.4.5 smoke.mjs exact output (scratch lost in restart); suspend/effect unverified |
| `terminal-control` | ported | Drive and verify terminal apps in a real PTY; named sessions, MCP stdio, video export | PASS 1.2.1 installed (sha256 9f4cb2a8...); named session + MCP init/tools-list + video verified 2026-12-13; MCP tools/call unverified |
| `rift` | new | Isolated copy-on-write workspaces for parallel agents | PASS btrfs full cycle; FAIL tmpfs os error 95 by design; git worktree fallback |
| `models-dev` | new | Query live model specs/prices/limits via the models.dev JSON API | PASS api.json HTTP 200 snapshot (330 providers/10100 models); re-fetch per task |
| `opentunnel` | new | Quick public URL for a local service (blind-TLS claimed) | PASS 0.7.0 help/status isolated; live tunnel UNVERIFIED by design, URL is not auth |
| `openmono` | new | Choose/configure/evaluate OpenMono and other monospace fonts | PASS fc-list 90 user-local TTFs; no fonts committed; OFL-1.1 base |
| `rune-ui` | new | Build/polish Rune GUIs; headless snap/tree workflow, component/token lookup | PASS headless hello+showcase (46 scenes) builds/snaps; cargo test incomplete; anomaly-rune-ui has no LICENSE file |

`browse` is deliberately not symlinked into `~/.agents/skills/` on hosts
where a runtime-injected `browse:browse` skill already matches the same
triggers; see `skills/browse/NOTICE.md`. Other skills are symlinked
there when absent (verify live; symlink state is host state, not repo state).
`scripts/run-evals.sh` now dispatches non-design skills to the
generalized `scripts/eval-skill.py`; each skill also carries a
per-skill smoke checklist under `evals/<name>/smoke-checklist.md`.

Preference summary (full exceptions in each skill; see the matrix in
[docs/replacements-and-learnings.md](docs/replacements-and-learnings.md)):

| Tool | Preferred over | When |
| --- | --- | --- |
| `bgrep`/`bfd`/`bdu`/`bjq`/`bawk` (blood) | `rg`/`fd`/`du`/`jq`/`gawk` | default for equivalent simple tasks when installed (`command -v` gate, `--help` check); exceptions: mandated/explicitly requested incumbent, advanced features Blood lacks, exact `du`/`fd` semantics; absent → incumbent + say Blood unavailable; 0.1.x caveat |
| `termctrl` (terminal-control) | `tmux capture-pane` | verifying alternate-screen/full-screen TUI state; exceptions: pipeline stdout, tmux orchestration |
| `strobe` | `hyperfine` / hand-timing | daemon up and a defensible verdict is needed; rough shell-loop timing stays labelled rough |
| `tear` | ad-hoc fuzz/concurrency scripts | stateful/concurrent/protocol bug class; trivial asserts stay unit tests |
| `browse` | Playwright / computer-use | real logged-in profile, long-lived session, or human handoff; Playwright for CI suites |
| `ba` (baku) | inline Python/bpy scaffolding | default for generic Blender work when `ba` is installed (full path works; bare `ba` is not on PATH on this host); exceptions: explicit standalone bpy/GUI requests, installing Blender, `ba` unavailable/not installable (stop rather than fake), API cannot express it |
| `psychoscript` | `node:vm`, `eval`, `Function` | untrusted/agent-generated code needing confinement; trusted local scripts exceptions |

Regenerate the catalog and re-validate all skills with:

```bash
python3 scripts/inventory-anomalyco.py
bash scripts/validate-skills.sh
```

## Licence

MIT for this repository's own material; see `LICENSE`. Upstream and
third-party material inside `skills/` keeps its original licences and
notices, shipped beside it.


## pstack (60 skills portadas)

pstack v0.15.51 (`cursor/plugins` @ 67f6abc, MIT Lauren Tan) está
portado y adaptado a DSH en `skills/<name>/` (60 skills con `LICENSE` y
`NOTICE.md` por skill), `docs/pstack/` (adapter, guía, modelos, benny
dormante) y `evals/pstack/` (suite ejecutada en DSH headless:
baseline vs con-skill, 1 tarea por skill). Lever rerunnable:
`python3 scripts/migrate-pstack.py` (`--check` no escribe).
Medido: iter0 93.33%/93.33%, iter1 91.67%/86.67%, iter2 91.67%/83.33%
(with_skill/baseline); delta iter1→iter2 = 0.00pp con control iter3
estable. Detalle y limitaciones en `evals/pstack/README.md`.
