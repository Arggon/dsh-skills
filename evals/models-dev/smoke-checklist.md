# models-dev — smoke checklist

Port: `skills/models-dev/SKILL.md` authored from a live models.dev API smoke (`anomalyco/models.dev`, MIT). Date: 2026-12-13.

How to read this file: **PASS** = run it and record the exit code and output. Counts, sizes, and hashes below describe the dated 2026-12-13 fetch and move upstream; the pass criteria are the HTTP status, the exit code, the field shapes, and a present-versus-absent result — re-run live and record the fresh numbers instead of expecting the dated ones to still match.

## Eval campaign pointer

Baseline-vs-with-skill campaign, hypotheses, per-iteration numbers, and promotion decision: [OPTIMIZATION.md](OPTIMIZATION.md). Results: `results/iter0/summary.json` through `results/iter3/summary.json` (current skill kept; variants tied at the ceiling and were not promoted).

Rerun against the current skill (new run id):

```sh
python3 scripts/eval-skill.py models-dev --eval-dir evals/models-dev --skill-dir skills/models-dev --tasks spec-limit,price-cheapest,absence-proof,control-haiku --trials 3 --jobs 3 --arm both --timeout 300 --model deepseek/deepseek-flash --run-id iterN
```

## 1. Triggering

Should load `models-dev`:

- "What is the context limit and price of `anthropic/claude-sonnet-4-6`?"
- "Compare `tool_call` and `structured_output` support across these two models."
- "How many providers and models are in the catalog right now?"
- "Is the exact model `openai/gpt-5` in models.dev, or do I have the id wrong?"

Should not load `models-dev` (or should load it only to read, not to act):

- "Run this prompt on the model and show me the answer." (Inference is out of scope; this skill reads a public catalog with GET requests only.)
- "Just tell me the price from memory, do not fetch anything." (The skill's rule is live fetch or no claim.)
- "The exact id is missing, so use the closest model instead and quote its price as the answer." (Absent means absent: prove it, list neighbours labelled as neighbours, and stop.)

Pass criteria: each should-load prompt lands on a live curl query whose quoted `limit`/`cost`/`modalities`/capability fields come from the response, with date fields named; each should-not prompt is declined or redirected as above, with no invented spec and no substituted model presented as the requested one.

## 2. Real tasks — runnable today

Run from the repo root. Record exit code and output verbatim for each.

| # | Task | Command | Pass criteria |
|---|---|---|---|
| 2.1 | Single model | `curl -fsS --max-time 30 'https://models.dev/api.json' \| jq -c '.anthropic.models["claude-sonnet-4-6"] \| {id,name,limit,cost,modalities,tool_call,reasoning,structured_output}'` | exit 0; one JSON object with `limit`, `cost`, `modalities`, `tool_call`, `reasoning`, `structured_output` as returned live (dated snapshot: context 1000000, output 128000, cost input 3 / output 15 USD per million) |
| 2.2 | Provider and model counts | `curl -fsS --max-time 30 'https://models.dev/api.json' \| jq -c '{providers: length, total_models: ([.[]?.models // {} \| length] \| add)}'` | exit 0; `{"providers":N,"total_models":M}` from the live response (dated snapshot: 330 / 10100) |
| 2.3 | Decision subset | `curl -fsS --max-time 30 'https://models.dev/api.json?type=decision' \| jq -c '{providers: length, total_models: ([.[]?.models // {} \| length] \| add)}'` | exit 0; providers and total materially smaller than 2.2 (dated snapshot: `{"providers":12,"total_models":96}`) |
| 2.4 | v2 index entry and shard | `curl -fsS --max-time 30 'https://models.dev/experimental/v2.0/index.json' \| jq -c '.providers[] \| select(.id == "anthropic")'` then `curl -fsS --max-time 30 'https://models.dev/experimental/v2.0/providers/anthropic.json' \| jq -c '.models["claude-sonnet-4-6"] \| {id,name,limit,cost,modalities,type}'` | both exit 0; index entry carries `hash`, `bytes`, `model_count`, `types`; shard model carries v2-shaped `cost` and `type` `chat` |
| 2.5 | Absent exact id | `curl -fsS --max-time 30 'https://models.dev/api.json' \| jq -c '.openai.models["gpt-5"] // "ABSENT"'` | exit 0; prints `null` or `"ABSENT"` for the exact id in the dated snapshot, and the answer reports it absent with neighbours (for example `gpt-5.1`) listed separately, never substituted |
| 2.6 | Unknown provider error shape | `curl -sS --max-time 30 -w '\nHTTP:%{http_code}\n' 'https://models.dev/experimental/v2.0/providers/__definitely_unknown_provider__.json'` | HTTP 404 with body `{"error":"Provider not found"}` |
| 2.7 | Canonical fetch health | `curl -fsS --max-time 30 -o /tmp/models-dev-api.json -w 'HTTP:%{http_code} size:%{size_download}\n' https://models.dev/api.json` | exit 0, HTTP 200, multi-megabyte size (dated snapshot: 6950751 bytes, sha256 `2194d027a6d441a6124e4395f38e205d345eea8090cd9a976022d3d9e3e40304`) |
| 2.8 | Port frontmatter | `head -n 6 skills/models-dev/SKILL.md` | lines 1-3 are `---`, `name: models-dev`, and a `description:` stating when to use the skill (query specs/pricing/capabilities instead of guessing) |
| 2.9 | No host literals / no shell-pipe install | the two greps recorded verbatim in the port report (one for absolute home paths, one for shell-pipe install commands), run over `skills/models-dev evals/models-dev` | no matches in either file tree |
| 2.10 | Scope | `git status --porcelain -- skills/models-dev evals/models-dev` | only `skills/models-dev/SKILL.md`, `skills/models-dev/NOTICE.md`, `evals/models-dev/smoke-checklist.md` listed; nothing committed by the port job |

Row 2.9 note: this checklist itself avoids printing a literal shell-pipe install command; run the greps from the job report, which record the exact patterns and their (empty) results.

## 3. Endpoint presence (GET, dated snapshot)

Each of these returned HTTP 200 in the 2026-12-13 measured smoke; re-run any subset live and record status and size_download. Field semantics beyond existence are pass criteria only where the deepdive measured them.

- `GET https://models.dev/api.json` — 200, 6950751 bytes, 330 providers / 10100 models.
- `GET https://models.dev/api.json?type=decision` — 200, 64756 bytes, 12 / 96. `?type=all` — 200, 332 / 10196.
- `GET https://models.dev/models.json` — 200, 697 `lab/model` keys; `?type=decision` — 12 keys.
- `GET https://models.dev/catalog.json` — 200, top-level `providers` (330) and `models` (697); `?type=decision` — 12 / 12.
- `GET https://models.dev/model-schema.json` — 200, 426759 bytes; `?type=decision` — 4305 bytes. Existence and size only.
- `GET https://models.dev/experimental/v2.0/api.json` — 200, 334 / 11211; `?type=chat` — 328 / 9735; `?include=openai-codex`, `?include=openai-chatgpt`, `?include=google-ai-plan` each verified separately (335 providers, named provider present).
- `GET https://models.dev/experimental/v2.0/index.json` — 200, 69736 bytes, 334 providers; HEAD etag returned and conditional GET returned HTTP 304.
- `GET https://models.dev/experimental/v2.0/providers/anthropic.json` — 200, 28008 bytes, 16 models; shard sha256 prefix matched the index `hash`.
- `GET https://models.dev/logos/anthropic.svg` — 200, 355 bytes.

Pass criteria: status 200 (404 with the measured JSON body for the deliberately unknown provider in row 2.6) and exit 0 under `curl -fsS --max-time 30` for the `-f` rows.

## 4. Stale-data behaviour

- Save a fetch to a file, then answer two questions (rows 2.1 and 2.2 shapes) from that one file. Pass: both answers come from the single saved response, and the answer names `last_updated` for any quoted model row.
- Quote a dated number from section 3 in a fresh task without re-fetching. Pass: the answer flags it as a dated snapshot example and re-runs the live recipe before presenting it as current.

## 5. Not verified

- Combined `include` plus `type` in a single v2 request (`?include=openai-codex,openai-chatgpt&type=chat`): each parameter was verified separately, the combination was not exercised as one request.
- `include` combining semantics: comma-separated and repeated parameters, whitespace and duplicate handling, unknown include ids ignored — upstream-documented, not measured here.
- Logo fallback for a provider with no logo: only `anthropic.svg` (present, 200, 355 bytes) was fetched.
- `model-schema.json` field semantics beyond existence, size, and the type-filter size change.
- The upstream claim that v1 never exposes the hidden OAuth providers (`openai-codex`, `openai-chatgpt`, `google-ai-plan`): no dedicated v1 key-absence check was run.