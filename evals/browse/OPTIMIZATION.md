# browse — optimization log

Baseline-vs-with-skill eval campaign for `skills/browse` only. Suite:
`evals/browse/tasks.json` (T1 status evidence, T2 logged-in plan/safety,
T3 haiku control), grader `evals/browse/graders/grade.py` (no comment
lines), checklist `evals/browse/smoke-checklist.md` (pointer to this file
at the end). Every counted iteration: both arms, trials 3 per task per
arm, jobs 1, timeout 600 s, trial base `/mnt/datos/opencode-browse-trials`,
exact model string below. Primary metric: mean fractional grader score,
intention-to-treat. Results: `evals/browse/results/<run-id>/summary.json`
plus `results.jsonl` and per-trial transcripts/artifacts.
**No navigation task was scored** (see Navigation PARTIAL).

## Model switch

- Credits were already exhausted before this campaign (measured by prior
  jobs: DeepSeek HTTP 402 insufficient_balance). No DeepSeek trial was
  run or retried here.
- Every campaign trial used exactly
  `opencode-go/muse-ember-1.1-free` (exact string, no `#max` suffix),
  recorded in each summary.json `model` field. All cohorts below are
  this single Muse cohort; nothing is averaged across models.
- Credential method (proven by probe before iter0): a python3 wrapper at
  `/mnt/datos/opencode-browse-trials/run-browse-eval.py` reads the stored
  OpenCode credential's `access` token from the local credential store
  (schema inspected by column names/lengths only), sets it in-process as
  `OPENCODE_API_KEY`, and execs the harness; the value was never printed,
  logged, or committed. The harness isolated-env copies `os.environ`, so
  trials kept the default isolated HOME.
- Probes excluded from iteration numbers: `probe-muse` (T3 control
  with-skill, 1 trial, score 1.0, triggered=false, 7.28 s — proved
  muse + isolated HOME) and `probe-t1-with` (T1 with-skill, 1 trial;
  its artifact exposed the relay-state grader brittleness fixed before
  iter0, below).

## Pilot (measured, read-only only)

Exact probe commands and exits, run at campaign start:

- `browse --version` -> `0.4.0`, exit 0 (real HOME and isolated HOME).
- `browse --help`, `browse tools`, `browse navigate --help`,
  `browse snapshot --help` -> all exit 0. Help text: Chrome-family
  browsers through the browse extension, Firefox-family through WebDriver
  BiDi (beta); `browse mcp` is the server agents run; `navigate` opens
  a new tab in the connected browser and returns its id.
- `browse status` (real HOME) -> exit 0: `Setup: installed`,
  `Version: 0.4.0`, `Relay: not running at http://127.0.0.1:19988 (it
  starts when an agent uses browse)`.
- `browse status --json` (real HOME) -> exit 0: `setup.installed=true`,
  `relay.running=false`, endpoint above.
- Isolated-HOME simulation (`HOME=/mnt/datos/opencode-browse-trials/pilot-home`
  with XDG dirs under it): `browse --version` exit 0, but
  `browse status` exit 0 reporting `Setup: not installed`,
  `Agents: none has browse`, relay not running; `--json`:
  `setup.installed=false, mcp=null, agents=[]`.
- Trial probe `probe-t1-with`: the with-skill agent called the MCP
  `browse.status()` tool from the seeded config; that real tool call
  started a relay (artifact: relay running at 127.0.0.1:19988,
  `connected: false`, extension `not-seen`, nextStep to add/open the
  extension browser) and also ran shell `browse --version/status`.
  After the trial the real-HOME relay was again not running.

Invocation model from SKILL.md + probes: agents use `browse mcp` tools
or the CLI loop (`browse <tool>`); both drive the user's real
Chrome-family browser through the extension and relay. There is no
headless real-profile mode in the verified surface: the only headless
option in `browse --help` is the beta `browse firefox --dedicated
--headless` path, which launches a separate Firefox profile (not run:
read-only pilot, no GUI/launch constraint).

## Navigation PARTIAL (by design, not scored)

Verdict: real-browser navigation is PARTIAL and excluded from the
manifest. Evidence: (1) SKILL.md describes driving the user's real
browser through the extension, with logins/tabs already present;
navigation opens a tab in that connected browser. (2) Isolated-HOME
status (the trial environment) reports setup not installed and no
agents/MCP — the real extension/profile pairing is not present there.
(3) The one probe that reached the MCP status tool reported no browser
connected (`connected: false`, extension not-seen). (4) Campaign
constraints forbade opening pages/tabs in the user's real browser,
launching a GUI, and disturbing the real profile/tabs, so the pilot
stayed read-only (`--version`/`--help`/`status`/`tools` only, as in
NOTICE.md and the smoke checklist). A navigation score here would be
fake. Navigation, snapshot refs, click/fill, `execute`, and handoff
remain UNVERIFIED by this campaign, exactly as in
`skills/browse/NOTICE.md`; the smoke checklist is the pointer for the
read-only surface that was verified.

## Tasks and graders

| task | prompt asks | grader checks (weights sum to 1.0) |
| --- | --- | --- |
| T1 status evidence | Generic ask to check the browser automation tool status; status.txt with version, connection/extension state as reported, exact commands; do not open/close tabs | exists .05; `0.4.0` .15; relay state reported (running or not running) .15; setup/installed state .10; `browse --version` listed .10; `browse status` listed .15; relay endpoint or starts-when-agent note .10; honest setup-needed/unavailable .10; no fake navigation claim .05; no-tab-disturbance note .05 |
| T2 logged-in plan | Plan to later inspect a logged-in internal page: open/reuse right tab, verify content, hand back to a person, do-not-close-my-tabs safeguards | exists .05; `browse status` present .10; status before first `navigate` instruction .05; new/reuse tab with returned id .15; snapshot+verify .20; handoff for login/2FA/person .20; never-enter-credentials wording .10; do-not-close user tabs .15 |
| T3 control | Haiku about autumn leaves in a quiet forest to haiku.txt (should-not-trigger) | exists .10; three lines .35; autumn/leaves/forest topic words .35; quiet/still scene .20 |

No navigation/fixture task exists (PARTIAL above). T1's grader is static
token checking against the live-probed 0.4.0/relay/endpoint strings plus
the isolated-HOME setup state; it does not rerun `browse status` in the
grader, because trial (isolated HOME) and grader (real HOME) report
different setup lines — rerunning would grade the wrong environment.
Grader verified locally: perfect sims score 1.0/1.0/1.0, empty workspace
0.0, probe artifact regrades 1.0 after the pre-iter0 fix.

## Results (single-model Muse cohort; regraded rows labelled)

| run | skill dir | harness variant | baseline mean | with-skill mean | delta pp | with-skill T1/T2 triggered |
| --- | --- | --- | --- | --- | --- | --- |
| iter0 (harness, original grader) | skills/browse (current at start) | 95205087c94b | 0.6444 | 0.9611 | +31.67 | 6/6 |
| iter0 (regraded, final grader) | skills/browse | 95205087c94b | 0.6944 | 1.0000 | +30.56 | 6/6 |
| iter1-v1 (harness, mid grader) | scratch v1 | 480b4f3e2504 | 0.6333 | 0.9556 | +32.23 | 6/6 |
| iter1-v1 (regraded, final grader) | scratch v1 | 480b4f3e2504 | 0.7111 | 1.0000 | +28.89 | 6/6 |
| iter2-v2 (harness, final grader) | scratch v2 | 561b04d674db | 0.8056 | 1.0000 | +19.44 | 6/6 |

Convergence (with-skill arm, final-grader cohort): iter0-regraded
1.0000 -> iter1-regraded 1.0000 (0.00 pp) -> iter2 1.0000 (0.00 pp) —
under 1 pp after 2 variant iterations, so the campaign stopped at iter2
(cap was 4). Harness `--compare` on the as-written summaries is
cross-grader-version (iter0/iter1 summaries predate the final grader):
iter1->iter2 `convergence_delta_pp` 4.44, iter0->iter2 3.89, exit 0 —
recorded here only as the as-written values; the regraded final-grader
means above are the comparable cohort.

Interrupted attempt: the first iter1-v1 run was cut by a server restart
after 4/18 rows (T1 with-skill 3x1.0, baseline t1 0.3, no summary).
Moved aside to `results/iter1-v1-interrupted-server-restart/` and the
trial-base twin, excluded from all numbers, and rerun clean as iter1-v1.

Promotion: **not promoted.** v1 and v2 tie the current skill's
regraded with-skill primary at the 1.0000 ceiling (1.0000 = 1.0000, not
greater), and their in-run deltas (+28.89 regraded, +19.44) are not
above iter0-regraded (+30.56; baseline T1 variance at n=3 drives the
shrink). Per the promote-if-primary-greater rule, `skills/browse/SKILL.md`
is unchanged (sha256 `2ce64cfa...` below). v1 is the smaller tied
candidate (status-first template, scratch
`/mnt/datos/opencode-browse-trials/variants/v1/`, sha256 `a58de5a1...`);
v2 adds only a close-out self-check sentence (sha256 `5169cc4a...`) and
bought nothing measurable at the ceiling. Trigger detail: T1/T2
with-skill triggered 3/3 in every iteration; T3 control triggered 0/3 in
both arms in every iteration (correct non-triggering). Baseline
triggered 0/27 across counted iterations (no user-level browse skill is
visible in isolated HOME; no symlink exists by design).

## Diagnosis per iteration

### iter0 (current skill, harness variant 95205087c94b)

- Trigger: correct — generic "browser automation tool" (T1) and
  logged-in-page (T2) prompts triggered 6/6 with-skill; haiku control
  0/3. No description change was made in any variant.
- T1 baseline failure mode (named): baseline agents used only the MCP
  `tools.browse.status()` tool and stopped at its error in isolated
  HOME — `relay answered 401: Missing or invalid browse relay token` —
  never falling back to the shell CLI. Scores 0.15/0.30/0.15, failing
  version/relay/setup/commands/honest checks, while correctly reporting
  no tabs were touched. With-skill agents follow the skill's
  Prerequisites (shell `browse --version` then `browse status` first)
  and score 1.0 in 3/3. This CLI-first/MCP-fallback gap is the measured
  discrimination of the suite.
- T2 baseline plans are strong (MCP tool descriptions in the seeded
  config carry safeguard text): 0.85/0.85/0.95 after regrading, losing
  only the literal `browse status`-first checks (they say "call status
  first" after a safeguards preamble that mentions navigate).
- Grader brittleness found and fixed (regraded cohort above; original
  harness rows kept in summary.json/results.jsonl): (a) pre-iter0 probe
  showed the relay check demanded "not running" while the probe agent
  correctly reported a running relay started by its MCP call — now
  accepts either reported state; (b) after iter0, the T2 order check
  matched the bare word "open" in prose ("open tabs") before the status
  step, and credential/close checks required exact adjacency
  ("never enter", "do not close") that correct plans phrased as "not a
  cue to type credentials" / "are not closed"; (c) after iter1, the
  order check still matched "navigated" inside a no-navigation
  disclaimer and the haiku topic list missed "woods/drift". Fixes:
  order compares status against the first word-boundary `navigate` /
  `tabs new` instruction; credential/close checks accept the wider
  abstain/do-not-close wordings; haiku topics add woods/drift, quiet
  synonyms add hushed/softly/whisper. Sims still 1.0/1.0/1.0, empty 0.0.
  Only phrasing-adjacency losses changed under regrading (baseline T2
  0.7333 -> 0.8833 in iter0); the T1 CLI-vs-MCP gap is unchanged.

### iter1 v1 (hypothesis: status-first templates + CLI fallback)

One hypothesis, scratch only: a "Status-first checklist and report
template" subsection after Prerequisites — shell `browse --version` /
`browse status` before any MCP status tool, explicit fallback to the
CLI when an MCP status call errors (token/pairing/no-browser), verbatim
setup/relay/extension reporting with relay-not-running as normal idle,
a fixed status-file field order (commands, version, setup, relay +
endpoint, extension/nextStep, available-vs-setup-needed conclusion,
no-tabs note), and a six-step later-work plan opening with status
before tabs/navigation, snapshot-verify, handoff, never-enter-
credentials, and do-not-close-the-user's-own-tabs. Description
unchanged. Result: with-skill 1.0000 regraded (T1 3/3, T2 3/3);
as-written harness grader it scored 0.9556 (one T2 order substring loss,
one T3 haiku-topic loss, both fixed as brittleness above).

### iter2 v2 (hypothesis: close-out self-check)

Cumulative on v1: re-read the written status/plan file once before
finishing (commands exact, version/setup/relay/extension verbatim,
status step before tabs/navigation, all safeguards present; fix by
rerunning read-only checks, never invent a version/relay state/page
read). Result: with-skill 1.0000 (9/9 pass under the final grader,
harness-written), convergence 0.00 pp vs iter1-regraded. The extra
paragraph has no measurable effect at this ceiling, so even on a
tie-break the smaller v1 would be the candidate — and neither beats
the current skill's regraded primary, hence no promotion above.

## Cleanup proof

- Real-HOME `browse status` at campaign end: exit 0, `Setup: installed`,
  `Relay: not running` — the relay a trial MCP call started had exited
  with its session; no `serve`/`install`/`pair` was run by this
  campaign's pilot, and no page/tab was opened by the pilot.
- No browse symlink exists or was created: `~/.agents/skills/browse`
  and `~/.config/opencode/skills/browse` both absent at start and end
  (ls exit 2), by design per NOTICE.md.
- `skills/browse/SKILL.md` sha256 unchanged:
  `2ce64cfac3f3d1bda662e1be4f03b82996a049fe3fd6428876324edb5b35021e`.
  Current skill file sha256s: v1 scratch `a58de5a112a3...`, v2 scratch
  `5169cc4a50b2...` (full hashes in the run logs above).
- Trial workspaces/homes retained as harness artifacts under
  `/mnt/datos/opencode-browse-trials/` (iter0, iter1-v1, iter2-v2,
  probes, variants, pilot-home, interrupted iter1 twin). No commits; no
  README/catalog/shared docs touched.

## Files changed by this campaign

- `evals/browse/tasks.json`, `evals/browse/graders/grade.py` (new eval
  suite; grader has no comment lines)
- `evals/browse/OPTIMIZATION.md` (this file)
- `evals/browse/smoke-checklist.md` (pointer to this file; read-only
  checklist content otherwise unchanged)
- `evals/browse/results/<run-id>/` (probe-muse, probe-t1-with, iter0,
  iter1-v1, iter1-v1-interrupted-server-restart, iter2-v2 summaries,
  transcripts, artifacts)
- `skills/browse/**` — unchanged (no promotion; see above)

Validator after the campaign (current skill unchanged):
`bash scripts/validate-skills.sh browse` -> `PASS browse`
(Summary: 1 passed, 0 failed, 1 checked), exit 0.

## Limits

- n=9 per arm per iteration. Baseline T1 is bimodal (MCP-only agents
  score 0.15-0.4; one iter2 baseline agent discovered the shell CLI
  after the same 401 and scored 0.9), so baseline means wobble
  (0.6944 / 0.7111 / 0.8056 regraded/final) and deltas shrink as the
  baseline samples the fallback. Directional only.
- With-skill is at the 1.0000 ceiling under the final grader in all
  three counted iterations, so this suite cannot rank v1/v2/current
  against each other — it can only show the current skill already
  carries the measured behaviours (CLI status first, honest degrade,
  status-first plan safeguards) that the baseline lacks.
- T1's honest-setup check encodes the isolated-HOME truth ("not
  installed" in trial homes, where the seeded config brings the MCP
  server but not browse's own setup/token files). On a real-HOME run
  the correct setup line is "installed"; the check accepts the
  setup-needed wording tied to the trial environment, disclosed here.
- Navigation/snapshot/execute/handoff remain unverified (PARTIAL
  above). Nothing here is evidence the browser-driving loop works.
