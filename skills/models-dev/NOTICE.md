# NOTICE — models-dev

| Item | Value |
|---|---|
| This skill | `skills/models-dev/SKILL.md` (this directory), with `skills/models-dev/NOTICE.md` |
| Upstream repository | `anomalyco/models.dev` — https://github.com/anomalyco/models.dev |
| Upstream homepage | https://models.dev |
| Upstream description | An open-source database of AI models |
| Upstream version at port time | No package version (public JSON API). `gh repo view anomalyco/models.dev` exit 0: pushedAt 2026-12-13T15:11:15Z, default branch `dev`, stargazerCount 7920 at port time |
| Licence | MIT (SPDX: `MIT`) — verified via `gh repo view anomalyco/models.dev` (`licenseInfo.key: mit`) and `gh api repos/anomalyco/models.dev/license` (`MIT \| MIT License`); full text below, verbatim from the upstream `LICENSE` file |
| Port date | 2026-12-13 |

## Licence (verbatim)

```text
MIT License

Copyright (c) 2025 models.dev

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Porting decisions

- This skill is authored for this repo from a live API smoke of models.dev; it is not a copy of an upstream SKILL.md. The workflow, field glossary, endpoint map, and recipes teach querying the live public API with GET requests and quoting the returned fields.
- No catalog snapshot is bundled. Dated counts, sizes, hashes, and the example model row in [SKILL.md](SKILL.md) are labelled as a 2026-12-13 measured example, because counts and prices move upstream; the skill instructs a fresh fetch per task and a stale-data check via `last_updated`.
- Frontmatter states when to use the skill (query specs, pricing, capabilities, counts, existence — instead of guessing) and when not to (running inference, guaranteeing prices, substituting a nearest model for an absent exact id).
- No scripts are bundled or required: `curl` plus `jq`, with a `python3` fallback for parsing a saved response when jq is absent. No account, API key, or install step is needed for the public endpoints.
- Excluded, deliberately: upstream contribution-side material (model TOML files, validation commands, frontend development) is out of scope for a query skill and was used only as context during the smoke. No model data, logos, or provider files are copied into this repo.
- Verified endpoints only are taught as reliable. Behaviour listed under Unverified below is named as unverified in the skill wherever it touches a recipe, rather than presented as measured fact.

## Verification (2026-12-13, measured by GET requests only)

Evidence: Wave-1 deepdive notes plus a live re-verification at port time on this machine (linux/x86_64; `jq-1.8.2` at /usr/bin/jq; `curl -fsS --max-time 30` throughout, exit 0 unless stated).

- `GET https://models.dev/api.json` — exit 0, HTTP 200, 6950751 bytes, sha256 `2194d027a6d441a6124e4395f38e205d345eea8090cd9a976022d3d9e3e40304`; parsed locally as 330 providers, 10100 models. Re-verified live at port time with identical HTTP 200, size, and sha256.
- `GET https://models.dev/api.json?type=decision` — exit 0, HTTP 200, 64756 bytes; 12 providers, 96 models, every present model `type` was `decision`. Re-verified live at port time: `{"providers":12,"total_models":96}`.
- `GET https://models.dev/api.json?type=all` — exit 0, HTTP 200, 7013343 bytes; 332 providers, 10196 models.
- `GET https://models.dev/models.json` — exit 0, HTTP 200, 579678 bytes; 697 top-level `lab/model` keys. `?type=decision` returned 12 keys.
- `GET https://models.dev/catalog.json` — exit 0, HTTP 200, 7530453 bytes; top-level `models` and `providers`; counts 330 providers, 697 lab models, 10100 provider models. `?type=decision` returned 12 providers, 12 lab models.
- `GET https://models.dev/model-schema.json` — exit 0, HTTP 200, 426759 bytes; with `?type=decision`, 4305 bytes. Existence, size, and the type-filter size change only.
- `GET https://models.dev/experimental/v2.0/api.json` — exit 0, HTTP 200; 334 providers, 11211 models. `?type=chat` returned 328 providers, 9735 models.
- `GET https://models.dev/experimental/v2.0/api.json?include=openai-codex`, `?include=openai-chatgpt`, `?include=google-ai-plan` — each verified separately in its own request: exit 0, HTTP 200, the named provider present, 335 providers.
- `GET https://models.dev/experimental/v2.0/index.json` — exit 0, HTTP 200, 69736 bytes, sha256 `9564cf1ed74bf3f0646c03bd704b5d7f7c62a6efc2ff3213f5c65a4844912d07`; version 1, 334 providers. Anthropic entry: bytes 28008, model_count 16, hash `d98ccc9d66f91a76`, types [chat]. HEAD returned an etag; re-verified live at port time.
- `GET https://models.dev/experimental/v2.0/providers/anthropic.json` — exit 0, HTTP 200, 28008 bytes, sha256 `d98ccc9d66f91a76368e7aa5cdd1fb3838b97493d4d84edd3af3b2227a0d09f4`; the sha256 prefix matched the index hash and the byte length matched index bytes. Conditional GET with the shard etag returned HTTP 304, size 0.
- `GET https://models.dev/experimental/v2.0/providers/__definitely_unknown_provider__.json` — HTTP 404, body `{"error":"Provider not found"}`. Re-verified live at port time.
- `GET https://models.dev/logos/anthropic.svg` — exit 0, HTTP 200, 355 bytes.
- Fresh single-model proof: `curl -fsS --max-time 30 'https://models.dev/api.json' | jq -c '.anthropic.models["claude-sonnet-4-6"] | {id,name,limit,cost,modalities,tool_call,reasoning,structured_output}'` — exit 0, output `{"id":"claude-sonnet-4-6","name":"Claude Sonnet 4.6","limit":{"context":1000000,"output":128000},"cost":{"input":3,"output":15,"cache_read":0.3,"cache_write":3.75},"modalities":{"input":["text","image","pdf"],"output":["text"]},"tool_call":true,"reasoning":true,"structured_output":true}`. Re-run live at port time with the same output.
- Absent-id proof: `.openai.models["gpt-5"]` printed absent/null in the dated snapshot and at port-time re-verification, while neighbours (`gpt-5.1`, `gpt-5.2`, `gpt-5.5`, and others) were present. `status` and `canonical_model_id` were null on the `claude-sonnet-4-6` example entry.

## Unverified (not measured in this port)

- The combined example request with both parameters in one URL (`?include=openai-codex,openai-chatgpt&type=chat`) was not exercised as a single request; `include` for each hidden provider and `type=chat` were each verified separately.
- `include` combining semantics: comma-separated lists, repeated parameters, whitespace and duplicate handling, and unknown include ids being ignored are upstream-documented behaviour, not behaviour measured here.
- Logo fallback: the upstream README states a default logo is served when a provider logo is missing; only `anthropic.svg` (present) was fetched.
- `model-schema.json` field semantics beyond existence, size, and the `?type=decision` size change were not inspected.
- The upstream README claim that v1 endpoints never expose `openai-codex`, `openai-chatgpt`, or `google-ai-plan` (even with `include` or `type=all`) was not asserted by a dedicated absence check on v1 keys.
- Query strings on v2 shard URLs are documented as ignored upstream; this was not separately exercised in this port.