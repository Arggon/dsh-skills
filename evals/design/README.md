# evals/design

Placeholder. The design eval suite (tasks, graders, runner) is built in the
next wave; `scripts/run-evals.sh design` will call it from here.

Planned shape: one task per deliverable kind (page/app/deck, create/redesign),
each run as an isolated baseline trial (no skill) and with-skill trial, with
raw outputs under `results/` (git-ignored) and summaries kept at this level.