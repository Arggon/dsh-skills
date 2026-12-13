---
name: models-dev
description: "Use when asked for a model's specs, pricing, context or output limits, modalities, or capabilities, when comparing providers or models, or when checking whether a provider or model id exists: query models.dev live with curl and jq and report the fields the data actually shows, instead of guessing a spec, price, or limit from memory. Not for running inference or sending prompts to a model (this skill reads a public catalog with GET requests only), not for inventing a nearest-match model when the exact id is absent, and not for treating a dated snapshot in this file as current pricing or availability."
---

# models-dev

models.dev is a public, open-source catalog of AI models keyed by provider. This skill answers questions about models from that live catalog: limits, cost, modalities, and capability flags for a named provider/model pair, provider and model counts, curated subsets, and whether an exact id exists at all. Every answer comes from a fresh GET in the current task, quoted from the fields returned. Nothing is recalled from memory, and a missing id is reported missing — never replaced with a close match.

Paths are relative to this skill's directory — the directory containing this SKILL.md — for any path this skill names under its own directory. Paths to the user's project resolve relative to that project (the working directory), not to this skill. This skill bundles no scripts and no data snapshot; the catalog is fetched live at the URLs below. Licence and measured-endpoint record: [NOTICE.md](NOTICE.md). Smoke checklist: [smoke-checklist.md](../../evals/models-dev/smoke-checklist.md).

## When to use this skill

- Use when asked for a model's context or output limit, its price, its input/output modalities, or whether it supports tool calls, reasoning, or structured output.
- Use when comparing two or more models or providers on those fields, when counting providers or models, or when checking whether a provider id or model id exists in the catalog.
- Use when a curated subset is wanted (for example decision models) or when polling a large catalog cheaply through the v2 index and per-provider shards.
- Not for running inference, sending prompts, or calling a provider API: this skill only reads the public catalog with GET requests.
- Not for guaranteeing a price or limit: costs and specs change upstream, so quote the live fields and their date fields, and say the snapshot in this file is dated.
- Not for guessing a missing model: if the exact id is absent, prove it (recipe below), list the nearest ids the data does show, and stop. Do not substitute the nearest one as if it were the one asked for.

## Prerequisites — curl and jq, stated honestly

- **curl is required** for every recipe. Check first: `command -v curl`. All requests are GET, with `--max-time 30` so a slow fetch fails instead of hanging.
- **jq is preferred for parsing.** Check first: `command -v jq` and `jq --version`. Verified on this machine 2026-12-13: jq-1.8.2 at /usr/bin/jq, and the single-model recipe below exited 0 through it.
- **Without jq, use the Python fallback** in Recipe 1: save the JSON to a file with curl, then read it with `python3`. Do not hand-read a multi-megabyte JSON document and guess at its contents.
- **No account, key, or install step is needed** for the public endpoints. Provider objects list environment-variable *names* (for example `ANTHROPIC_API_KEY`); no secret values are in this API and none should be reproduced if a future response shape changes.

## Verified live snapshot (dated example only — re-fetch every task)

Measured 2026-12-13 by GET requests only:

- `GET https://models.dev/api.json` — exit 0, HTTP 200, 6950751 bytes, sha256 `2194d027a6d441a6124e4395f38e205d345eea8090cd9a976022d3d9e3e40304`; parsed locally as 330 providers and 10100 models. Counts move upstream as providers and models are added, so these numbers describe that dated fetch only. A later re-fetch in this same port reproduced the identical size and sha256.
- Example model `anthropic/claude-sonnet-4-6` in that fetch: `limit` {context: 1000000, output: 128000}, `cost` {input: 3, output: 15, cache_read: 0.3, cache_write: 3.75}, modalities input [text, image, pdf] and output [text], `tool_call` true, `reasoning` true, `structured_output` true, `last_updated` 2026-03-13, `release_date` 2026-02-17, `knowledge` 2025-08-31, family `claude-sonnet`. `status` and `canonical_model_id` were absent (null through jq) on this entry.
- `GET https://models.dev/api.json?type=decision` — exit 0, HTTP 200, 64756 bytes; 12 providers, 96 models.
- `GET https://models.dev/experimental/v2.0/index.json` — exit 0, 69736 bytes, 334 providers; the anthropic entry gave bytes 28008, model_count 16, hash `d98ccc9d66f91a76`, types [chat]. HEAD returned an etag and a conditional GET with that etag returned HTTP 304.
- `GET https://models.dev/experimental/v2.0/providers/__definitely_unknown_provider__.json` — HTTP 404 with body `{"error":"Provider not found"}`.

Treat every number above as a dated example. The workflow and recipes are the durable part; the fields they print are the evidence for the current task.

## Workflow

1. **Pick the smallest endpoint that answers the question.** Canonical full v1 catalog: `/api.json`. Curated subset: `/api.json?type=decision` (or another documented type, or `type=all` for the complete v1 catalog including specialized types). Lab-only model metadata: `/models.json` (697 lab/model keys in the dated snapshot; it also accepts `type`). Merged provider-plus-lab view: `/catalog.json` with top-level `providers` and `models` keys. Schema: `/model-schema.json` (existence and size measured; field semantics beyond that are listed as unverified in [NOTICE.md](NOTICE.md)). Bandwidth- or polling-sensitive work: the v2 index plus per-provider shards (step 3).
2. **Fetch with curl, GET only.** Use `curl -fsS --max-time 30` and either pipe the response to jq for a one-off question or save it to a file (`-o`) when several questions will be asked of the same payload. The full v1 catalog is about 6.9 MB in the dated snapshot, so repeated full pulls are wasteful: fetch once, query the saved file many times, and prefer a type filter, `/models.json`, or the v2 flow when the question is narrower.
3. **For repeated or large-catalog polling, use v2 index plus shards.** Fetch `/experimental/v2.0/index.json` (about 70 KB): each provider entry carries `id`, `name`, `doc`, `env`, a 16-char sha256-prefix `hash`, `bytes`, `model_count`, and `types`. Fetch only the shard you need at `/experimental/v2.0/providers/<id>.json`, and re-fetch a shard only when its index hash or etag changes; HEAD and `If-None-Match` returning HTTP 304 were measured working on the index and on the anthropic shard. The full v2 catalog at `/experimental/v2.0/api.json` (334 providers, 11211 models in the dated snapshot) includes every model type by default and accepts `?type=chat`; hidden OAuth providers (`openai-codex`, `openai-chatgpt`, `google-ai-plan`) are excluded by default there and added one at a time with `?include=<id>` (each verified separately; combined-parameter behaviour is unverified — see NOTICE).
4. **Parse and quote fields, never memory.** Report `limit`, `cost`, `modalities`, and the capability flags exactly as returned, and name the provider/model pair they came from. State that `cost` values are USD per million tokens (measured-from-data in the dated snapshot; re-confirmed by the live fetch in the current task).
5. **Check the date fields before trusting the row.** Every model carries `last_updated`, and usually `release_date` and `knowledge`. If `last_updated` is old relative to the question, say so, and re-fetch rather than quoting a stale saved file. A saved `/tmp` file from an earlier task is stale data by default.
6. **Prove absence instead of guessing.** If the exact model id requested is not under the provider's `models` object, jq prints null (or the fallback prints ABSENT). Report the id absent, list the nearest ids the catalog does contain for that provider, and ask or stop — do not present the nearest id as the requested one. Measured example: the exact id `gpt-5` is absent under `openai` in the dated snapshot (nearby ids include `gpt-5.1`, `gpt-5.2`, `gpt-5.5`), while `claude-sonnet-4-6` is present under `anthropic`. Absence of a provider key in v1 is proved the same way, by the provider id printing null.
7. **Handle errors by their measured shape.** An unknown v2 provider shard returns HTTP 404 with JSON body `{"error":"Provider not found"}`. Because `curl -f` exits non-zero and suppresses the body on HTTP errors, inspect error responses without `-f` (recipe 4 note) and report the status plus body. Logos live at `/logos/<provider>.svg` (anthropic.svg measured: HTTP 200, 355 bytes); a missing logo's fallback behaviour is unverified.

## Field glossary (from the measured example)

Model fields in v1 `/api.json`, as observed on `anthropic/claude-sonnet-4-6` and documented upstream. Quote these; do not invent sibling field names.

| Field | Meaning | Measured example |
|---|---|---|
| `id`, `name`, `family` | Model id under its provider, display name, model family | `claude-sonnet-4-6`, `Claude Sonnet 4.6`, `claude-sonnet` |
| `limit.context`, `limit.output`, `limit.input` | Token limits. `limit.input` is absent on the example entry | context 1000000, output 128000 |
| `cost.input`, `cost.output`, `cost.cache_read`, `cost.cache_write` | Price in USD per million tokens (measured-from-data; optional siblings upstream include `cost.reasoning`, `cost.input_audio`, `cost.output_audio`) | input 3, output 15, cache_read 0.3, cache_write 3.75 |
| `modalities.input`, `modalities.output` | Modalities in v1 are plain names; in v2 shards they are MIME types | v1 input [text, image, pdf], output [text]; v2 input includes `image/jpeg` and `application/pdf` |
| `tool_call`, `reasoning`, `structured_output` | Capability flags. `structured_output` is optional upstream; `reasoning_options` may describe effort values and budgets | all true on the example; effort values [low, medium, high, max] |
| `attachment`, `temperature`, `open_weights` | Booleans: accepts file attachments, accepts a temperature value, open weights | true, true, false on the example |
| `knowledge`, `release_date`, `last_updated` | Knowledge cutoff, release date, last catalog update for the row — the stale-data check | 2025-08-31, 2026-02-17, 2026-03-13 |
| `status` | Optional lifecycle status: `alpha`, `beta`, or `deprecated` | absent (null) on the example entry |
| `canonical_model_id` | Present in `api.json` and `catalog.json` on generated provider models that use a base model, linking the provider model to its lab model | absent (null) on `claude-sonnet-4-6`; observed upstream on other anthropic entries |
| `type` | Model type, central in v2 and in the `?type=` filters (for example `decision`, `chat`) | `chat` on the example in its v2 shard |

Provider fields observed: `id`, `name`, `doc`, `env` (variable names only), `npm`, `api` (optional), and `models`, an object keyed by model id. V2 shards reshape cost (for example `cost.text.input.price` with cache read/write prices and multipliers) and capabilities (a `capabilities` object), so read the shard's own fields when using v2 instead of assuming the v1 layout.

## Endpoint map (measured 2026-12-13, GET only)

- `GET https://models.dev/api.json` — canonical v1 catalog, HTTP 200, 6950751 bytes, 330 providers / 10100 models in the dated snapshot. Specialized types are omitted by default.
- `GET https://models.dev/api.json?type=decision` — curated decision subset, HTTP 200, 64756 bytes, 12 providers / 96 models. `?type=all` returned the complete v1 catalog (332 providers / 10196 models in the dated snapshot).
- `GET https://models.dev/models.json` — lab/model metadata keyed `lab/model` (697 keys dated snapshot); `?type=decision` returned 12 keys.
- `GET https://models.dev/catalog.json` — merged view with `providers` (330) and `models` (697 lab models, 10100 provider models) dated snapshot; `?type=decision` returned 12 providers / 12 lab models.
- `GET https://models.dev/model-schema.json` — HTTP 200, 426759 bytes (4305 bytes with `?type=decision`). Existence and the type-filter size change are measured; schema semantics beyond that are unverified.
- `GET https://models.dev/experimental/v2.0/api.json` — full v2 catalog (334 providers / 11211 models dated snapshot), `?type=chat` (328 / 9735), and `?include=<id>` verified separately for `openai-codex`, `openai-chatgpt`, and `google-ai-plan` (each took the count to 335 providers).
- `GET https://models.dev/experimental/v2.0/index.json` — polling index (334 providers, about 70 KB) with per-provider `hash`, `bytes`, `model_count`, `types`; etag and HTTP 304 conditional requests measured working.
- `GET https://models.dev/experimental/v2.0/providers/<id>.json` — one provider shard (anthropic: HTTP 200, 28008 bytes, 16 models; the saved shard's sha256 prefix matched its index hash). Unknown ids return HTTP 404 with `{"error":"Provider not found"}`.
- `GET https://models.dev/logos/<provider>.svg` — provider logo (anthropic.svg: HTTP 200, 355 bytes).

## Query recipes

Recipe 1 — one model, with the no-jq Python fallback:

```sh
curl -fsS --max-time 30 'https://models.dev/api.json' | jq -c '.anthropic.models["claude-sonnet-4-6"] | {id,name,limit,cost,modalities,tool_call,reasoning,structured_output}'
```

Expected output in the dated snapshot (exit 0):

```text
{"id":"claude-sonnet-4-6","name":"Claude Sonnet 4.6","limit":{"context":1000000,"output":128000},"cost":{"input":3,"output":15,"cache_read":0.3,"cache_write":3.75},"modalities":{"input":["text","image","pdf"],"output":["text"]},"tool_call":true,"reasoning":true,"structured_output":true}
```

Without jq, save once and read the same fields with Python:

```sh
curl -fsS --max-time 30 'https://models.dev/api.json' -o /tmp/models-dev-api.json
python3 -c 'import json; d = json.load(open("/tmp/models-dev-api.json")); m = d["anthropic"]["models"]["claude-sonnet-4-6"]; print({k: m.get(k) for k in ("id", "name", "limit", "cost", "modalities", "tool_call", "reasoning", "structured_output")})'
```

Recipe 2 — provider and model counts for the full v1 catalog:

```sh
curl -fsS --max-time 30 'https://models.dev/api.json' | jq -c '{providers: length, total_models: ([.[]?.models // {} | length] | add)}'
```

Expected output in the dated snapshot (exit 0): `{"providers":330,"total_models":10100}`. Re-run live and report the fresh numbers; counts move upstream.

Recipe 3 — curated decision subset:

```sh
curl -fsS --max-time 30 'https://models.dev/api.json?type=decision' | jq -c '{providers: length, total_models: ([.[]?.models // {} | length] | add)}'
```

Expected output in the dated snapshot (exit 0): `{"providers":12,"total_models":96}`.

Recipe 4 — v2 index entry plus one provider shard, and the unknown-provider error shape:

```sh
curl -fsS --max-time 30 'https://models.dev/experimental/v2.0/index.json' | jq -c '.providers[] | select(.id == "anthropic")'
curl -fsS --max-time 30 'https://models.dev/experimental/v2.0/providers/anthropic.json' | jq -c '.models["claude-sonnet-4-6"] | {id,name,limit,cost,modalities,type}'
curl -sS --max-time 30 -w '\nHTTP:%{http_code}\n' 'https://models.dev/experimental/v2.0/providers/__definitely_unknown_provider__.json'
```

Expected in the dated snapshot: the index line for anthropic (bytes 28008, model_count 16, hash `d98ccc9d66f91a76`); the shard model with v2-shaped `cost` (`cost.text.input.price` 3, `cost.text.output.price` 15) and `type` `chat`; then `{"error":"Provider not found"}` with HTTP 404 for the unknown id. The last command intentionally omits `-f` so the error body is visible.

Absence proof, run whenever an exact id looks wrong (jq prints `null`, and the second command lists what the provider does contain):

```sh
curl -fsS --max-time 30 'https://models.dev/api.json' | jq -c '.openai.models["gpt-5"] // "ABSENT"'
curl -fsS --max-time 30 'https://models.dev/api.json' | jq -r '.openai.models | keys[] | select(startswith("gpt-5"))'
```

Measured in the dated snapshot: the exact id `gpt-5` is absent under `openai`; the listing begins `gpt-5.1`, `gpt-5.2`, `gpt-5.5`. Report that, and let the user pick a real id — never upgrade a neighbour into the answer.

## Rules that matter

- **Live or it did not happen.** Every spec, price, and count in the answer comes from a fetch in the current task. Dated numbers in this file are examples with a date attached.
- **Quote date fields with specs.** `last_updated` (and `release_date`/`knowledge` when present) travels with any quoted limit or cost, so staleness is visible.
- **Cost is USD per million tokens** in v1 `cost.*` fields (measured-from-data). In v2 shards, prices sit under `cost.text.*.price` with possible multipliers; read them on their own terms.
- **Absent means absent.** A null model, a missing provider key, or a 404 shard JSON body is the answer for that id. List nearest present ids separately, labelled as neighbours, never as the requested model.
- **GET only.** No request in this skill mutates anything, needs a key, or calls a provider's inference API.
- **Smallest endpoint first.** Prefer type filters, `/models.json`, or the v2 index-plus-shard flow over repeated multi-megabyte full-catalog pulls.

Upstream: https://models.dev and https://github.com/anomalyco/models.dev (MIT; see [NOTICE.md](NOTICE.md)). Smoke checklist: [smoke-checklist.md](../../evals/models-dev/smoke-checklist.md).