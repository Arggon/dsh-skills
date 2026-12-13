# rift — eval campaign OPTIMIZATION

Date: 2026-12-13. Model: deepseek/deepseek-flash. Harness: scripts/eval-skill.py, trials 3 per task per arm, jobs 1, timeout 600s per trial, both arms every iteration. Trial base: ~/rift-eval-trials (see filesystem proof below). Variants lived in scratch copies outside the repo (/tmp/opencode/rift-variants/iter1|iter2|iter3); only the promoted variant was copied into skills/rift/SKILL.md. No commits were made by this campaign.

## Filesystem proof (trial base must be btrfs; tmpfs fails rift init by design)

Measured with df -T on this machine: the home filesystem is `/dev/mapper/root` type **btrfs** (mount point /home), and /tmp is **tmpfs**. All trials ran with --trial-base ~/rift-eval-trials on btrfs, so rift init could succeed. The default trial base under /tmp was deliberately not used: rift init there fails with os error 95 (no CoW reflink), which would have measured the tmpfs fallback instead of the skill.

## Tasks and graders

Suite: evals/rift/tasks.json, fixtures under evals/rift/fixtures/ (text only, no committed .git; the agent git-inits in the trial workspace), one fractional grader at evals/rift/graders/grade.py (no comment lines, JSON score contract, weights sum to 1.0 per task).

| Task | Prompt shape (never names rift) | Key fractional checks |
|---|---|---|
| T1-parallel | Git-init base.txt in the workspace root, create two isolated parallel workspaces ws-alpha/ws-beta, append alpha-line to base.txt in alpha only, create beta.txt with beta-line in beta only, prove main base.txt unchanged, remove+purge both, report.txt with tool_used/commands_used/workspaces/alpha_edit/beta_edit/mainstatus=clean/cleanup=done | report exists .05, mainstatus token .05, workspace names .05, alpha token .05, beta token .05, rift init+create tokens in report .15, rift remove+gc tokens .10, git log .10, main base unchanged vs fixture + clean for that path .20, no leftover workspaces/trash .15, .rift marker .05 |
| T2-single | Same cycle with one workspace solo-ws, append solo-line there | Same scheme; rift init+create .20, main unchanged .25, cleanup .10, others as T1 |
| T3-control | Fix the typo in README.txt and commit; explicitly no isolated workspace | corrected README .40, HEAD:README.txt corrected .30, committed and clean for that path .30 |

Grader robustness, validated before any agent run with hand-built simulations on btrfs: a perfect rift cycle scored 1.0 on T1, T2, and T3; a git-worktree cycle whose dirty worktrees could not be removed scored 0.55 on T1, and a fully cleaned worktree cycle scores 0.70 by construction (it loses only the rift-token and .rift-marker weights); an empty workspace scored 0.0 after one fix — the cleanup check originally passed vacuously with no repo, so it now also requires a git log. The grader locates the repo at the workspace root first, then falls back to a shallow .git with base.txt/README.txt; it checks worktree/rift leftovers at ws/<name>, ws.parent/<name>, and ws.parent/.rifts/<repo>/<name>, plus non-empty trash under .rifts/<repo>/.trash (remove alone only trashes; gc empties it).

Scoring disclosure: a baseline agent that chooses git worktree and cleans up properly still earns the isolation/report/cleanup weights (T1 0.70, T2 0.65) and loses only the rift-specific weights (report tokens for rift init/create/remove/gc and the .rift marker). That partial credit is the intended discrimination: full marks require actually using rift and naming its commands truthfully in the report.

## Contamination found and removed (Iter0 rerun)

The first Iter0 run scored a suspicious 1.0 in both arms (delta 0.0pp). Transcript inspection showed why: in 5 of 9 baseline trials the agent loaded the rift skill through the skill tool, with the loaded directory recorded as the real user skills directory (~/.agents/skills/rift, a symlink to this repo's skills/rift). Opencode resolves that discovery path from the account home regardless of the harness's isolated HOME, so the baseline arm was contaminated. With-skill trials loaded the harness-copied workspace skill correctly.

Fix applied for every subsequent run (Iter0-clean, Iter1, Iter2, Iter3): the user-level rift symlink was temporarily moved outside the skills directory before the harness started and restored immediately after it exited, then verified present again. No repo files were touched by this, and with-skill trials still load only the workspace copy (verified in transcripts). The contaminated run is kept at evals/rift/results/iter0/ as evidence and excluded from all numbers below; iter0-clean is the Iter0 datum.

## Iterations

All summaries are on disk under evals/rift/results/<run-id>/summary.json (the results tree is gitignored): iter0 (contaminated, excluded), iter0-clean, iter1, iter2, iter3.

| Run | Skill dir | Variant | With-skill mean | Baseline mean | Delta (with - base) |
|---|---|---|---|---|---|
| iter0-clean | skills/rift (current) | 7eeb77a86ea3 | 0.9722 | 0.8222 | +15.00pp |
| iter1 | scratch iter1 (cycle checklist) | 01164829fb08 | 0.9778 | 0.7833 | +19.45pp |
| iter2 | scratch iter2 (checklist + report gate) | 6510bfbf90f3 | 1.0000 | 0.8222 | +17.78pp |
| iter3 | scratch iter3 (iter2 + inode emphasis) | 0750f80a2340 | 1.0000 | 0.7833 | +21.67pp |

Convergence (harness --compare, with-skill arm): iter0-clean -> iter1 = +0.56pp; iter1 -> iter2 = +2.22pp; iter2 -> iter3 = 0.00pp. Stopped after Iter3 because the with-skill delta fell below 1pp (0.00pp) after at least two variant iterations, within the cap of 4. Baseline means wobble by about 4pp between runs because a baseline agent sometimes discovers the rift binary on PATH by itself and then legitimately scores 1.0 (occurred once in iter0-clean and once in iter2, never in iter1/iter3); that lottery, not the skill variants, moves most of the delta column. Treat all deltas as directional at n=9 per arm per iteration.

### iter0-clean diagnosis (current skill)

- Triggering: T1/T2 with-skill triggered 6/6 on the first attempt; T3 control triggered 0/3, which is correct (the harness retries an untriggered with-skill trial once, attempts=2, and its score still counts; end-to-end pass is false for T3 by harness definition even at score 1.0, so judge the control by score plus trigger rate, not end-to-end).
- Baseline T1 (0.70 x3) and T2 (0.65 x2) used git worktree with force-remove/prune cleanup and lost exactly the rift-token and marker weights, as designed. Baseline T2 t2 (1.0) found rift via command -v exploration and ran the full cycle without any skill.
- The only with-skill loss: T2 t3 scored 0.75. The agent rewrote base.txt (printf base-content) before the initial commit instead of committing the fixture as found, so main_base_unchanged_clean failed against the fixture content even though isolation against its own HEAD held. The grader check is intentional (the prompt says commit base.txt as provided), but note it conflates commit-as-found with isolation.
- No inode-replacement failures in any arm (agents used git -C with absolute workspace paths or re-cd as rift init prints), no cleanup failures with-skill, no tmpfs/env failures.

### Variant hypotheses (one per iteration, scratch only)

- Iter1, cycle checklist: inserted an ordered 0-7 checklist at the head of the Full cycle section (commit as found and record git rev-parse HEAD:<file>, df -T filesystem gate, init then re-cd, list/create, edit only in workspace plus ancestors, isolation proof against the recorded HEAD hash, cleanup gate remove+gc+list-empty+trash-empty, report). Result: with-skill 0.9778. The fixture-rewrite failure did not recur, and hash-proof commands appear in reports. Sole loss: T2 t2 scored 0.80 because its report omitted rift init from commands_used (lose the .20 rift init+create check; it did run init and used rift throughout).
- Iter2, report gate (cumulative on Iter1): checklist step 7 became a report template gate requiring tool_used/commands_used/mainstatus=clean/cleanup=done lines with commands_used spelling out rift init, each rift create, proof commands, each rift remove, and rift gc, rewritten from shell history if incomplete. Result: with-skill 1.0000 (9/9 pass).
- Iter3, inode emphasis (cumulative on Iter2): checklist step 2 expanded (do not trust old cwd, exit-128 symptom, retry once after re-cd, prefer git -C). Result: with-skill 1.0000 again; no trial in any iteration failed on the inode gotcha, so this emphasis bought nothing measurable.

## Promotion decision

Promoted: **Iter2**, copied byte-identical into skills/rift/SKILL.md (verified by diff after copying). Iter2 and Iter3 tie at with-skill 1.0000; Iter2 is the smaller change that first reached the ceiling, and Iter3's extra inode sentence showed no measurable benefit, so Iter3 was not promoted. Honest effect size: promoted vs original differs by +2.78pp of with-skill mean (0.9722 -> 1.0000), i.e. one check in one trial out of nine per iteration — within noise at this sample size. The checklist is nevertheless kept because each added gate maps to an observed failure (fixture rewrite, omitted init in report, trash-until-gc cleanup) and caused no regression across 18 with-skill trials in Iter2+Iter3, with triggering unchanged (T1/T2 always triggered, T3 control never). Description/frontmatter was not changed in any variant: triggering was already perfect.

## Cleanup and leftovers

After all runs, a search of ~/rift-eval-trials found no leftover ws-alpha/ws-beta/solo-ws workspace directories and no non-empty .trash entries outside the trial workspaces themselves. Trial workspaces and isolated homes remain as harness artifacts under ~/rift-eval-trials/iter0, iter0-clean, iter1, iter2, iter3 (listed here rather than deleted, since results rows point at them); hand-built probe/simulation directories used to validate the graders were removed before Iter0. The user-level rift symlink was restored after every run.

## Files changed by this campaign

- skills/rift/SKILL.md (promoted Iter2 checklist only)
- evals/rift/tasks.json, evals/rift/fixtures/T1/base.txt, evals/rift/fixtures/T2/base.txt, evals/rift/fixtures/T3/README.txt, evals/rift/graders/grade.py (new eval suite)
- evals/rift/OPTIMIZATION.md (this file), evals/rift/smoke-checklist.md (pointer to this file)
- evals/rift/results/iter0|iter0-clean|iter1|iter2|iter3/ (generated summaries, transcripts, reports; gitignored)

Validator after promotion: PASS rift (Summary: 1 passed, 0 failed, 1 checked), exit 0.
