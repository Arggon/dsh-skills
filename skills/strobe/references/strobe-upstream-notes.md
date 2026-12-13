# Strobe upstream notes (port)

Upstream-internal material moved out of the main flow of `../SKILL.md` during the port. Everything else in the upstream skill — playbooks, commands, targets, bench files, machine behaviour and `strobe.json` — stays in `SKILL.md`. No standalone contributor-only heading existed upstream; the moves below are the only ones, and each leaves a pointer in `SKILL.md` where the text was removed.

## The upstream design document (SPEC.md)

Upstream `SKILL.md` opened with: "The design and every rule behind this file: SPEC.md." That design document is not shipped with this port, and upstream section pointers to it (for example SPEC §10 for the full warning list and SPEC §11.2 for CI scrubbing) are pointers into a document the reader of this port does not have. They are collected here instead of in the main flow. The warning names themselves stay in `SKILL.md` under "When strobe refuses".

## Script-series history across strobe releases (moved verbatim)

Removed from "Where is the memory? Does it leak?" in `SKILL.md`, where a one-sentence pointer now stands:

> On
>   a Node host it adds ArrayBuffer contents in releases after 0.31.0 (which left them out): compare
>   across that upgrade as two histories (`track` starts a new series, `metric revision 2`; Bun series
>   keep theirs). Every Node-hosted script series, any metric, started a new history once in 0.32.0:
>   its identity records `runtime node` (`strobe history` shows it).

## CI scrubbing implementation (moved verbatim)

Removed from "In CI: every pull request" in `SKILL.md`, where the user-facing guarantee (step summary, job log, artifacts, PR block, summary, card and badge name no other process, window title or person's folder) stays and a pointer now stands:

> The PR
>   block, summary, card and badge name no other process, window title or person's folder either:
>   every string of the result is scrubbed before they read it (a covering window by its process id, a
>   plain folder variant as `<base folder>`/`<head folder>`; SPEC §11.2).
