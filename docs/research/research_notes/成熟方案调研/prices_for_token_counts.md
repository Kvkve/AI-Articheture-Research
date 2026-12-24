# Mature options that turn token counts into a price

Research note. All links were accessed on 2026-12-24.

## How to read the marks

- **READ**: I read it at the source named. The pages were fetched through a tool that hands back an extract made by a small model. It is not the raw page. Long files were cut off. Check any load-bearing line again before it goes into code.
- **SNIPPET**: I saw it only in a search result.
- **INFERENCE**: my own conclusion.
- **unverified**: I could not check it.
- Kind of evidence: prices and library documentation are **vendor claims**. Download counts and star counts are **measured data** (by the named site). Issue reports are **one person's or one team's experience**.

Source numbers like [S1] point to the list at the end.

## Summary

1. Recommended: `genai-prices` 0.4.1 (Pydantic), used with the price data inside the package, with no network update.
2. Its data for `claude-haiku-5-5`, `claude-sonnet-5-6`, `claude-opus-5-6`, `claude-fable-5-2` matched Anthropic's price page today.
3. It expects input tokens with the cached tokens inside, which is what the project records.
4. It handles 5-minute and 1-hour cache writes, batch, and the 100,000-token price step of Haiku 5.5.
5. Price one request at a time. The Haiku 5.5 step applies per request, not per run.
6. Next best: LiteLLM's price map and functions. It is much heavier and had two malicious releases in 2026.
7. Not usable: `tokencost` (prices frozen since September 2025), `llm-prices.com` (no license).
8. Inspect computes cost but ships no prices, and it cannot express the Haiku 5.5 step.
9. No library replaces the invoice. All of them give an estimate.

## Anthropic's own price page (the yardstick)

READ [S1], vendor claim. The page shows no publication date. US dollars per million tokens.

| Model | Input | 5-minute cache write | 1-hour cache write | Cache read | Output | Batch input / output |
|---|---|---|---|---|---|---|
| Claude Haiku 5.5, prompt up to 100,000 tokens | 0.10 | 0.125 | 0.20 | 0.01 | 0.50 | 0.05 / 0.25 |
| Claude Haiku 5.5, prompt over 100,000 tokens | 0.50 | 0.625 | 1 | 0.05 | 2.50 | 0.25 / 1.25 |
| Claude Sonnet 5.6 | 2 | 2.50 | 4 | 0.10 | 10 | 1 / 5 |
| Claude Opus 5.6 | 4 | 5 | 8 | 0.20 | 20 | 2 / 10 |
| Claude Fable 5.2 | 8 | 10 | 16 | 0.20 | 40 | 4 / 20 |

- READ [S1]: the prompt length for the Haiku 5.5 step counts all input tokens, with cache reads and writes. Each request is priced on its own.
- READ [S1]: `inference_geo: "us"` multiplies all token prices by 1.1 on Claude 4.6 and later.
- READ [S1]: no separate price for reasoning tokens is listed. INFERENCE: they are billed as output tokens.
- The page uses display names, not ids. READ [S2]: the release notes give the four ids above, with launch dates: Haiku 5.5 on 2026-10-07, Fable 5.2 on 2026-11-09, Sonnet 5.6 and Opus 5.6 on 2026-12-21.

## Comparison table

### Main candidates

| Point | `genai-prices` | LiteLLM | `tokencost` | Inspect (`inspect-ai`) | Own small table |
|---|---|---|---|---|---|
| 1. License | MIT | MIT, except the `enterprise/` folder | MIT | MIT | Anthropic's page. Reuse terms unverified |
| 2. Maintainer, latest release | Pydantic. 0.4.1, 2026-12-22 | BerriAI. 1.115.0, 2026-12-22 | AgentOps. 0.1.26, date unverified. Last commit 2025-09-05 | UK AI Security Institute. 0.3.298, 2026-12-16 | The project |
| 3. Use | 442 stars. About 42.2 million downloads in 30 days | 65.6k stars. About 128.3 million downloads in 30 days | About 2k stars. About 134 thousand downloads in 30 days | 3.6k stars. About 3.9 million downloads in 30 days | none |
| 4a. Knows the four ids | Yes, all four | Opus 5.6 and Sonnet 5.6 added to `main` on 2026-12-21. Haiku 5.5 and Fable 5.2 unverified | No (INFERENCE) | Knows the ids, ships no prices | Yes, if typed in |
| 4b. Cache read, 5m and 1h write | All three | All three for the 5.6 rows | At most cache read; no 1-hour (partly inference) | Read and write. 1h is the 5m price times 1.6 | If written |
| 4c. Input tokens | With cached tokens | With cached tokens (from an issue report) | Not designed for a cache breakdown (INFERENCE) | Without cached tokens | Free choice |
| 4d. Long context, batch | Both | Batch yes. Tiers unverified | No (unverified) | No tiers. Batch unverified | By hand |
| 5. Network | None unless `UpdatePrices` is started | Fetches the price map from GitHub at import unless turned off | None at import. Token counting calls Anthropic | None for prices (INFERENCE) | None |
| 6. Packages | `httpx2`, `pydantic` | About 30 direct ones | `tiktoken`, `aiohttp`, `anthropic` | Large. Not counted | None |
| 7. Money cost | Free | Free | Free | Free | Free |
| 8. Main criticism | Wrong cache price for Sonnet 5.5 for some days; prefix matching | Double counting of cache tokens; two malicious releases | Price update broken since 2025-09 | Flat rates only | Goes stale with nobody watching |

### Other price data

| Candidate | License | State | Fit | Verdict |
|---|---|---|---|---|
| models.dev | MIT | 8.1k stars | Data only, no Python function. Has 5m and 1h cache prices | Usable as data, needs own formula |
| `llm-prices.com` | **None** | 202 stars, pushed 2026-12-21 | Has the four models. One wrong value seen | Not allowed |
| Langfuse default prices | MIT outside `ee/` folders | Active | Built for the Langfuse server | Not used alone |
| Helicone `packages/cost` | Apache-2.0 (repository) | Maintenance mode since 2026-03 | TypeScript only | No |
| OpenRouter model list | No open data license found; terms forbid scraping | Active | Other id format; prices of a reseller | No |

## Notes on each candidate

### `genai-prices` (Pydantic)

- READ [S3]: MIT, 442 stars, last push 2026-12-24, 121 open issues and pull requests (GitHub's counter).
- READ [S4]: PyPI 0.4.1, Python 3.11 or newer, so Python 3.13 works. Requires `httpx2>=2.0` and `pydantic>=2.10`. The wheel of 0.4.1 is 195,695 bytes. It was uploaded on 2026-12-22.
- READ [S5]: releases are frequent: 0.2.0 on 2026-10-29, 0.3.0 on 2026-12-04, 0.4.0 on 2026-12-16, 0.4.1 on 2026-12-22. The version is below 1.0. INFERENCE: pin the exact version.
- READ [S6], measured data: about 269.31 million downloads in total, 42.2 million in 2026-11-24 to 2026-12-23. These include automatic test runs. A second site showed about 12 million per month (SNIPPET [S7]); its date range is unverified.
- **Ids and prices.** READ [S8]: the data has exact entries for all four ids, also with a date suffix. All four match Anthropic's page, with 5-minute write, 1-hour write, read, batch, and the Haiku 5.5 step at 100,000 tokens.
- **How fast prices appeared.** READ [S9] and [S2]. Commit date in the price file against launch date:

| Model | Launch | Price committed |
|---|---|---|
| Fable 5.1 | 2026-09-01 | 2026-09-01 |
| Opus 5.5 | 2026-09-22 | 2026-09-22 |
| Sonnet 5.5 | 2026-09-28 | 2026-09-28 |
| Haiku 5.5 | 2026-10-07 | 2026-10-08 |
| Fable 5.2 | 2026-11-09 | 2026-11-09 |
| Opus 5.6, Sonnet 5.6 | 2026-12-21 | 2026-12-21, released in 0.4.1 on 2026-12-22 [S10] |

- **Input count.** READ [S11]: `input_tokens` is the total, with uncached, cache read and cache write tokens. Cache reads and writes are passed apart. The documentation says not to pass only the uncached count.
- READ [S12]: usage keys include `cache_read_tokens`, `cache_write_1h_tokens` and `output_reasoning_tokens`.
- READ [S13]: a part that is larger than its total raises `ValueError`. So a wrong convention can fail loudly, though not in every case.
- INFERENCE: `cache_write_tokens` is the total of all writes, and `cache_write_1h_tokens` is the part of it with the 1-hour lifetime. If the project records no split, all writes are priced as 5-minute writes.
- INFERENCE: reasoning tokens are a part of `output_tokens` and cost the output price. Do not add them again.
- READ [S14]: with a price step, the whole request is billed at the higher price once total input is over the threshold. So call it once per request and add the results. Never add up the tokens of a run first (INFERENCE).
- READ [S11]: batch needs `price_context={'processing': 'batch'}`. There is also a `speed` setting for fast mode. `extract_usage` does not fill these in.
- **Call.** INFERENCE from [S11] and [S15], not run:

```python
from genai_prices import Usage, calc_price

price = calc_price(
    Usage(input_tokens=..., cache_read_tokens=..., cache_write_tokens=..., output_tokens=...),
    model_ref="claude-sonnet-5-6",
    provider_id="anthropic",
)
price.total_price   # Decimal, US dollars
price.model.id      # record it, to see which row matched
```

- **Network.** READ [S11]: `UpdatePrices` is opt-in. READ [S16]: when started, it fetches `https://genai-prices.pydantic.dev/v1/prices` at once and then every hour, with a `User-Agent` that names the library version, and an `If-None-Match` header. READ [S10]: the service logs the client name and version. INFERENCE: no token counts and no text are sent. I did not read the code path that proves `calc_price` opens no connection.
- INFERENCE: leave the updater off. Then a run is priced the same way each time, and a new price arrives by a version bump that shows in the lock file.
- **Packages.** READ in this repository: `backend/uv.lock` already holds `pydantic` 2.14.4 and `httpx2` 2.16.2. INFERENCE: installing adds only `genai-prices` itself. I did not run a dependency resolution.
- READ [S17]: `httpx2` is BSD-3-Clause and maintained by Pydantic.
- **License flag.** READ [S18]: `typing-extensions`, which `pydantic` brings, is PSF-2.0. That license is not on the project's list. It is already in the lock file, so this candidate does not add it. The main agent may want to tell the owner.

### LiteLLM

- READ [S19]: MIT for all but the `enterprise/` folder. READ [S20], [S21]: 1.115.0, 2026-12-22, Python 3.10 to 3.15.
- READ [S22], [S23]: 65.6k stars; about 128.3 million downloads in the last 30 days.
- READ [S24]: the pull request that added Opus 5.6 and Sonnet 5.6 was merged on 2026-12-21, the launch day. Its prices match Anthropic's page, with 5m and 1h writes, batch, and the 1.1 US factor. It says some review checks were open or failed at merge time.
- READ [S25]: on 2026-12-21 LiteLLM wrote that the price map inside 1.114.2 did not hold the two models, and that no stable release did yet. Whether 1.115.0 holds them is unverified.
- Haiku 5.5 and Fable 5.2 rows: unverified. The price file is about 6.6 million characters and was cut off.
- Call: `cost_per_token(model, prompt_tokens, completion_tokens)` and `completion_cost(...)` (READ [S26]).
- Input count: READ [S27]: an issue says the Anthropic path puts cache tokens into `prompt_tokens`. The same issue shows that this convention has caused double counting.
- **Network.** READ [S28]: at import it fetches the price map from GitHub in a background thread. `LITELLM_LOCAL_MODEL_COST_MAP=True` turns this off, and the bundled copy is the fallback. The documentation [S26] names `api.litellm.ai` as the live list instead. The two sources differ. Telemetry: unverified.
- **Packages.** READ [S20]: about 30 direct packages, among them `openai`, `boto3`, `tiktoken`, `tokenizers`, `huggingface-hub`, `aiohttp`. Their licenses were not checked.

### `tokencost` (AgentOps)

- READ [S29]: MIT. READ [S30]: 0.1.26, needs `tiktoken`, `aiohttp`, `anthropic`, Python 3.10 or newer.
- READ [S31]: the newest commit on `main` is from 2025-09-05.
- READ [S32], one person's report, opened 2026-08-06: the daily price update has failed on each run since 2025-09-01.
- INFERENCE: it cannot know any of the four models. The visible part of its price file stops at Claude 3.5 [S33].
- READ [S34]: its functions are built to count tokens from text. For Claude it calls Anthropic's token counting API, so the text leaves the machine.
- READ [S35]: it can refresh prices from LiteLLM's file on request.
- READ [S36]: about 134 thousand downloads in the last 30 days.

### Inspect (`inspect-ai`)

- READ [S37]: it has a cost limit per sample. It needs prices that the user gives, with `set_model_cost()` or `--model-cost-config`: `input`, `output`, `input_cache_write`, `input_cache_read`, per million tokens. It is not a hard cap.
- READ [S38]: its Anthropic model file has release dates and sizes for the Claude 5 models, and no prices.
- READ [S39]: the cost is input, output, cache write and cache read, each times its rate. For a 1-hour lifetime the write price is multiplied by 1.6.
- READ [S40]: its `input_tokens` **excludes** cached tokens. This is the opposite of what the project records.
- READ [S41], one person's report, opened 2026-08-11, still open: flat rates cannot express prices that change with prompt size. One commenter simulated errors of up to about 50 percent. INFERENCE: Haiku 5.5 would be mispriced for prompts over 100,000 tokens.
- READ [S42]: an open issue asks for checks against negative or non-number prices. Its author says it was generated by an AI model and not reviewed.
- READ [S43]: MIT, 3.6k stars. About 3.9 million downloads in 30 days [S44].
- INFERENCE: if the project runs its questions in Inspect, its cost limit is a useful guard, fed with the same prices. It is not a price source.

### Price data of other tools

- **models.dev.** READ [S45]: MIT, 8.1k stars, a JSON file at `https://models.dev/api.json`. READ [S46]: the Opus 5.6 entry has input 4, output 20, read 0.2, writes 5 and 8, batch and US factors. READ [S47]: a Haiku 5.5 entry says prompts over 100,000 tokens cost more.
- **llm-prices.com.** READ [S48]: GitHub reports no license. Under the project's rules it cannot be used. READ [S49], dated 2026-12-21: it lists `claude-sonnet-5.5` with a cache read price of 0.2. Anthropic's page says 0.10. Some ids are written with a dot, not as Anthropic's ids.
- **Langfuse.** READ [S50]: model definitions have a price per usage type and can have tiers. READ [S51]: MIT outside the `ee/` folders. The visible part of its default price file showed no Claude 5 entry [S52]; the file was cut off, so this is unverified.
- **Helicone.** READ [S53]: the cost package is TypeScript. READ [S54]: the repository is Apache-2.0, 6,328 stars. SNIPPET [S55]: Mintlify bought Helicone on 2026-03-03 and put it in maintenance mode, which still includes new models.
- **OpenRouter.** READ [S56]: the model list has `prompt`, `completion`, `input_cache_read`, `input_cache_write`; no 1-hour field is documented; ids look like `author/model`. READ [S57]: the terms forbid scraping and reserve rights to the materials. My fetch of the list itself returned no price fields, so its current Claude prices are unverified.
- **Small Python packages** (SNIPPET only [S58]): `tokonomics` (uses LiteLLM's data), `llm-prices` by another author (data dated 2026-05-09), `llm-rates`, `tokonomix`, `llm-tokencost`. Licenses and upkeep unverified. None showed enough use to count as mature (INFERENCE).

### The plain way: a small table in the configuration

- The values are the table above. It adds no package and sends nothing.
- INFERENCE: it is still own code. It needs the formula, the two cache lifetimes, the Haiku 5.5 step per request, and a check that someone updates it.
- INFERENCE: under the project rule this is allowed only if no mature option fits. One does fit.
- Unverified: the terms for copying numbers from Anthropic's page.

### Checking against the invoice

- READ [S59]: Anthropic has a usage and cost API. It needs an Admin API key or a similar admin credential. An individual Console account cannot create an Admin API key; it must first set up an organization. The Console also has a Cost page.
- INFERENCE: after the first real run, compare the computed total with the Cost page once.

## Criticism and failure reports

### `genai-prices`

- READ [S60], [S61]: Sonnet 5.5 cache reads were priced at double (0.20 instead of 0.10). The values had been copied from Sonnet 5, and the tests did not check cache prices. The fix was merged on 2026-10-12. A later release was needed to get it.
- READ [S61]: a newer id was silently priced as an older model by prefix match, on the Bedrock provider. The maintainer wrote that the wider concern about prefix matching stayed open. INFERENCE: today's Anthropic entries for new models use exact ids [S8], but a test should check the matched model id.
- READ [S62], opened 2026-12-09: the automatic price importers for other providers can keep a stale rate without a note. The list does not name the Anthropic importer.
- READ [S63]: US data residency (1.1 times) was not priced (bot comment of 2026-08-26). The issue was still open. INFERENCE: this matters only if the project sends `inference_geo: "us"`.
- READ [S64], opened 2026-12-21: with OpenRouter and no format setting, cache tokens are dropped silently. This does not touch Anthropic's own API (INFERENCE).
- READ [S65]: a report that the old data file still had a cancelled price rise for Sonnet 5. The reporter closed it: the updater reads a newer file.
- READ [S10]: 0.3.0 changed some model ids and the update address.
- READ [S66]: the authors say the prices are an indicative estimate and cannot be exact.

### LiteLLM

- READ [S27]: cache read tokens billed twice with custom prices; reproduced on `main` on 2026-12-17; open.
- SNIPPET [S67]: other reports of double counting of Anthropic cache tokens, older and in the Bedrock stream path.
- READ [S68], published 2026-10-21: release 1.107.0 and Docker images held a credential stealer and a remote code loader. The attacker got into the release pipeline.
- READ [S69], published 2026-03-24: releases 1.82.7 and 1.82.8 held credential stealing code.

### Others

- `tokencost`: update broken since 2025-09 [S32].
- Inspect: flat rates [S41].
- `llm-prices.com`: wrong Sonnet 5.5 cache read price on the day I read it [S49] against [S1].

## Recommendation

**Use `genai-prices`, pinned to 0.4.1.**

- It is the only candidate that met every fit question for the four ids: cache read, two write lifetimes, the input convention of the project, the Haiku 5.5 step, batch.
- MIT, active, widely used. It adds one package to this repository (inference).
- It can run with no network.
- Own code stays small: map the recorded counts to `Usage`, call it once per request, add the results.
- Conditions: pass `provider_id="anthropic"`; leave `UpdatePrices` off; record the package version with each price; add one test that prices a known usage for each model id and compares with Anthropic's page; bump the version when a new model is used.
- Check first whether the runtime reports the split between 5-minute and 1-hour cache writes.

**Next best: LiteLLM's `cost_per_token`.** It is mature and added the 5.6 models on launch day. It is second because it brings a large set of packages, fetches from the network by default, has a record of cache double counting, and had two malicious releases in 2026. Its stable release may not yet hold the 5.6 prices.

If both are refused, the small table is the fallback. It should then be recorded why.

## What I could not find or verify

- Nothing was installed or run. The call shown for `genai-prices` is untested.
- That `calc_price` opens no network connection: taken from the documentation, not from the code path.
- That 0.4.1's bundled file holds exactly the values in the YAML file on `main`: the release notes name the 5.6 prices; I did not open the package.
- The meaning of `cache_write_1h_tokens` against `cache_write_tokens`, and of reasoning tokens: inference from the unit names and the breakdown code.
- LiteLLM rows for Haiku 5.5 and Fable 5.2; its tier handling; its telemetry; whether 1.115.0 holds the 5.6 prices; its wheel size; the source of its cost function (a path I tried returned "not found").
- Release date of `tokencost` 0.1.26; its full price file.
- Full package lists and sizes for LiteLLM, `tokencost`, Inspect. Licenses of their dependencies.
- Langfuse default prices for Claude 5 (file cut off). OpenRouter's current Claude prices.
- How often any of these matched a real Anthropic invoice. I found no such comparison for `genai-prices`.
- `pypistats.org` could not be reached. Download counts come from `pepy.tech`.
- A note on fetching: for `models.dev/api.json` the fetch tool said the page held an instruction to return certain cost entries. The words match my own question to the tool, so this is most likely the tool mixing up question and page (inference). Nothing was done because of it.

## What the main agent checked, and a small trial

The note above is the work of a research agent, which read and did not run. The main agent checked its load-bearing claims on 2026-12-24.

Read again, through a second fetch of the pages:

- PyPI: `genai-prices` 0.4.1 was uploaded on 2026-12-22. Its license field is "MIT". It needs Python 3.11 or newer, `httpx2` 2.0 or newer and `pydantic` 2.10 or newer.
- Its file `LICENSE` on `main`: "The MIT License (MIT)", "Copyright (c) Pydantic Services Inc. 2025 to present".
- Its documentation: fetching prices at run time is "explicitly opt-in", through `UpdatePrices`. `input_tokens` is the sum of all input tokens, with the tokens read from the cache and written to it inside.
- Its price file for Anthropic on `main`: the entries of `claude-haiku-5-5` (checked by its makers on 2026-11-09) and `claude-fable-5-2` (2026-11-10) hold the figures of the table above, the step of Haiku 5.5 at 100,000 tokens too.
- The price pages of the provider, through its documentation search: the row of Haiku 5.5 on the pricing page, and the row of Fable 5.2 on the page about prompt caching. Both agree with the table above. The rows of Sonnet 5.6 and Opus 5.6 were not read again by the main agent.

Read in this repository:

- `backend/uv.lock` holds every package that `genai-prices` 0.4.1 needs, so it would add one package, itself. The lock file has `httpx2` and `httpcore2` at 2.16.2 and `idna` at 3.20; the trial below resolved 2.18.2 and 3.22 by itself.
- `typing-extensions` 4.16.0 is under PSF-2.0, by its installed metadata. It is in the lock file through `pydantic`. The list of `AGENTS.md` does not name PSF-2.0. The owner accepted PSF-2.0 for an installed package on 2026-11-25, with `greenlet` (the record is in task 7 of the first milestone in `docs/tasks.md`). So this is no new case, and the list of `AGENTS.md` lags behind that choice.

A small trial, outside the product:

- `genai-prices` 0.4.1 was installed with wheels only into an environment of its own in the scratch folder of the session. It brought 11 packages: 7 under MIT, 3 under BSD-3-Clause, and `typing-extensions` under PSF-2.0. 12 MB on the disk, with the 12 packages.
- One script priced made-up counts for the four model ids and compared each result with a sum by hand from the table above: 16 cases with no cache, with a 5-minute write and a read, with a 1-hour write and with both writes, and 4 cases around the step of Haiku 5.5. All 20 were the same.
- The script replaced the function of Python that opens a connection by one that writes the try down and refuses it, and it noted every lookup of a name. The library tried none.
- A model that the data does not hold raises `LookupError`. It is not priced as zero.
- Two things that the product must get right, both seen in the trial:
  - The field `cache_write_tokens` is the sum of the writes of both lifetimes, and `cache_write_1h_tokens` is the 1-hour part of it. With the 1-hour part larger than the sum, the library refuses the usage.
  - In the first run the script gave no 1-hour field, and the library priced a 1-hour write as a 5-minute write, with no warning. That run is why the script names the field now. So a price is right only if the product knows the split, or never asks for the 1-hour lifetime.
- Not tried: `UpdatePrices`, batch prices, the factor for `inference_geo`, and any other provider. No invoice was compared.

The output of the last run:

```text
genai-prices 0.4.1
cache_write_tokens as 'sum': library 0.003375, by hand 0.003375
cache_write_tokens as '5-minute alone': refused: Invalid usage data: cache_write_1h_tokens (11000) cannot exceed cache_write_tokens (7000)
claude-haiku-5-5     plain                        library         0.0016  by hand         0.0016  same
claude-haiku-5-5     5-minute write and a read    library        0.00314  by hand        0.00314  same
claude-haiku-5-5     1-hour write                 library        0.00455  by hand        0.00455  same
claude-haiku-5-5     both writes                  library       0.003375  by hand       0.003375  same
claude-sonnet-5-6    plain                        library          0.032  by hand          0.032  same
claude-sonnet-5-6    5-minute write and a read    library         0.0619  by hand         0.0619  same
claude-sonnet-5-6    1-hour write                 library          0.091  by hand          0.091  same
claude-sonnet-5-6    both writes                  library         0.0670  by hand          0.067  same
claude-opus-5-6      plain                        library          0.064  by hand          0.064  same
claude-opus-5-6      5-minute write and a read    library         0.1238  by hand         0.1238  same
claude-opus-5-6      1-hour write                 library          0.182  by hand          0.182  same
claude-opus-5-6      both writes                  library          0.134  by hand          0.134  same
claude-fable-5-2     plain                        library          0.128  by hand          0.128  same
claude-fable-5-2     5-minute write and a read    library         0.2458  by hand         0.2458  same
claude-fable-5-2     1-hour write                 library          0.364  by hand          0.364  same
claude-fable-5-2     both writes                  library          0.267  by hand          0.267  same
claude-haiku-5-5     exactly 100,000 input        library         0.0105  by hand         0.0105  same
claude-haiku-5-5     100,001 input                library      0.0525005  by hand      0.0525005  same
claude-haiku-5-5     over, with cache parts       library        0.05575  by hand        0.05575  same
claude-haiku-5-5     under only without cache parts library        0.00739  by hand        0.00739  same
what a result holds: ['auto_update_timestamp', 'input_price', 'model', 'model_price', 'output_price', 'provider', 'total_price']
the model and the provider that it matched: claude-haiku-5-5 | anthropic
an unknown model: LookupError Unable to find model with model_ref='claude-no-such-model-9' in anthropic
connections or lookups that the code tried: []
ALL SAME
```

The script:

```python
"""Prices made-up usage with genai-prices and compares with the provider's price page. Throwaway trial."""

import inspect
import socket
import sys
from decimal import Decimal

opened: list[object] = []
_connect = socket.socket.connect


def _noting_connect(self, address):  # type: ignore[no-untyped-def]
    # Every connection that Python code opens is written down, and refused.
    opened.append(address)
    raise OSError("the trial lets no connection out")


socket.socket.connect = _noting_connect  # type: ignore[method-assign]
_getaddrinfo = socket.getaddrinfo


def _noting_getaddrinfo(host, *args, **kwargs):  # type: ignore[no-untyped-def]
    opened.append(("lookup", host))
    return _getaddrinfo(host, *args, **kwargs)


socket.getaddrinfo = _noting_getaddrinfo  # type: ignore[assignment]

import genai_prices  # noqa: E402
from genai_prices import Usage, calc_price  # noqa: E402

print("genai-prices", genai_prices.__version__ if hasattr(genai_prices, "__version__") else "(no __version__)")

# US dollars for a million tokens, from the provider's price page, read on 2026-12-24:
# input, 5-minute cache write, 1-hour cache write, cache read, output.
PAGE = {
    "claude-haiku-5-5": ("0.10", "0.125", "0.20", "0.01", "0.50"),
    "claude-sonnet-5-6": ("2", "2.50", "4", "0.10", "10"),
    "claude-opus-5-6": ("4", "5", "8", "0.20", "20"),
    "claude-fable-5-2": ("8", "10", "16", "0.20", "40"),
}
HAIKU_OVER_100K = ("0.50", "0.625", "1", "0.05", "2.50")
M = Decimal(1_000_000)


def by_hand(prices, uncached, write_5m, write_1h, read, output):  # type: ignore[no-untyped-def]
    p = [Decimal(x) for x in prices]
    return (uncached * p[0] + write_5m * p[1] + write_1h * p[2] + read * p[3] + output * p[4]) / M


def price(model, uncached, write_5m, write_1h, read, output, convention="sum"):  # type: ignore[no-untyped-def]
    fields = {
        # The library wants the sum of all input tokens here, with the cached ones inside.
        "input_tokens": uncached + write_5m + write_1h + read,
        "cache_read_tokens": read,
        "output_tokens": output,
        # Two readings of the field for cache writes were tried: the sum of both lifetimes,
        # or the 5-minute writes alone. The first run of this script passed no 1-hour field,
        # and the library then priced a 1-hour write as a 5-minute write.
        "cache_write_tokens": write_5m + write_1h if convention == "sum" else write_5m,
    }
    if write_1h:
        fields["cache_write_1h_tokens"] = write_1h
    return calc_price(Usage(**fields), model_ref=model, provider_id="anthropic")


for convention in ("sum", "5-minute alone"):
    want = by_hand(PAGE["claude-haiku-5-5"], 1_000, 7_000, 11_000, 5_000, 300)
    try:
        got = price("claude-haiku-5-5", 1_000, 7_000, 11_000, 5_000, 300, convention)
        print(f"cache_write_tokens as {convention!r}: library {got.total_price}, by hand {want}")
    except ValueError as error:
        print(f"cache_write_tokens as {convention!r}: refused: {error}")

ok = True
cases = [
    ("plain", 12_000, 0, 0, 0, 800),
    ("5-minute write and a read", 3_000, 20_000, 0, 9_000, 500),
    ("1-hour write", 3_000, 0, 20_000, 0, 500),
    ("both writes", 1_000, 7_000, 11_000, 5_000, 300),
]
for model, prices in PAGE.items():
    for name, *counts in cases:
        got = price(model, *counts)
        want = by_hand(prices, *counts)
        same = Decimal(str(got.total_price)) == want
        ok &= same
        print(f"{model:20} {name:28} library {got.total_price!s:>14}  by hand {want!s:>14}  {'same' if same else 'DIFFERENT'}")

# The step of Haiku 5.5: a request with more than 100,000 input tokens.
for name, counts, prices in [
    ("exactly 100,000 input", (100_000, 0, 0, 0, 1_000), PAGE["claude-haiku-5-5"]),
    ("100,001 input", (100_001, 0, 0, 0, 1_000), HAIKU_OVER_100K),
    ("over, with cache parts", (60_000, 30_000, 0, 40_000, 2_000), HAIKU_OVER_100K),
    ("under only without cache parts", (60_000, 0, 0, 39_000, 2_000), PAGE["claude-haiku-5-5"]),
]:
    got = price("claude-haiku-5-5", *counts)
    want = by_hand(prices, *counts)
    same = Decimal(str(got.total_price)) == want
    ok &= same
    print(f"claude-haiku-5-5     {name:28} library {got.total_price!s:>14}  by hand {want!s:>14}  {'same' if same else 'DIFFERENT'}")

first = price("claude-haiku-5-5", 12_000, 0, 0, 0, 800)
print("what a result holds:", [n for n in dir(first) if not n.startswith("_")][:14])
print("the model and the provider that it matched:", getattr(first.model, "id", None), "|", getattr(first.provider, "id", None))
try:
    calc_price(Usage(input_tokens=1, output_tokens=1), model_ref="claude-no-such-model-9", provider_id="anthropic")
    print("an unknown model: PRICED, with no error")
    ok = False
except Exception as error:  # noqa: BLE001
    print("an unknown model:", type(error).__name__, str(error)[:120])
print("connections or lookups that the code tried:", opened)
print("ALL SAME" if ok and not opened else "NOT ALL SAME")
sys.exit(0 if ok and not opened else 1)
```

## Sources

Publication date is given where the page shows one. "No date shown" means a living page or file.

- [S1] Anthropic, Pricing. No date shown. https://platform.claude.com/docs/en/about-claude/pricing
- [S2] Anthropic, release notes (entries dated 2026-09 to 2026-12). https://platform.claude.com/docs/en/release-notes/overview
- [S3] GitHub API, genai-prices. State of 2026-12-24. https://api.github.com/repos/pydantic/genai-prices
- [S4] PyPI, genai-prices. 0.4.1, 2026-12-22. https://pypi.org/pypi/genai-prices/json
- [S5] Same page, release list.
- [S6] pepy.tech, genai-prices. Data to 2026-12-23. https://pepy.tech/projects/genai-prices
- [S7] ecosyste.ms (search snippet, date unverified). https://summary.ecosyste.ms/projects/370042
- [S8] genai-prices, Anthropic price file. Newest check date 2026-12-21. https://raw.githubusercontent.com/pydantic/genai-prices/main/prices/providers/anthropic.yml
- [S9] Commit history of that file. https://github.com/pydantic/genai-prices/commits/main/prices/providers/anthropic.yml
- [S10] genai-prices releases. 2026-12-04 to 2026-12-22. https://github.com/pydantic/genai-prices/releases
- [S11] genai-prices Python README. No date shown. https://raw.githubusercontent.com/pydantic/genai-prices/main/packages/python/README.md
- [S12] Unit list. https://raw.githubusercontent.com/pydantic/genai-prices/main/prices/units.yml
- [S13] Breakdown code. https://raw.githubusercontent.com/pydantic/genai-prices/main/packages/python/genai_prices/decompose.py
- [S14] Price code. https://raw.githubusercontent.com/pydantic/genai-prices/main/packages/python/genai_prices/types.py
- [S15] Public functions. https://raw.githubusercontent.com/pydantic/genai-prices/main/packages/python/genai_prices/__init__.py
- [S16] Updater code. https://raw.githubusercontent.com/pydantic/genai-prices/main/packages/python/genai_prices/update_prices.py
- [S17] PyPI, httpx2. Latest 2.18.2, 2026-12-23. https://pypi.org/pypi/httpx2/json
- [S18] PyPI, typing-extensions 4.16.0. https://pypi.org/pypi/typing-extensions/json
- [S19] LiteLLM license. https://raw.githubusercontent.com/BerriAI/litellm/main/LICENSE
- [S20] PyPI JSON, litellm. https://pypi.org/pypi/litellm/json
- [S21] PyPI page, litellm. 2026-12-22. https://pypi.org/project/litellm/
- [S22] LiteLLM repository. https://github.com/BerriAI/litellm
- [S23] pepy.tech, litellm. Data to 2026-12-23. https://pepy.tech/projects/litellm
- [S24] LiteLLM pull request 60229. 2026-12-21. https://github.com/BerriAI/litellm/pull/60229
- [S25] LiteLLM blog, Opus 5.6. 2026-12-21. https://docs.litellm.ai/blog/tags/opus-5-6
- [S26] LiteLLM documentation, token usage and cost. No date shown. https://docs.litellm.ai/docs/completion/token_usage
- [S27] LiteLLM issue 40006. 2026-09-06. https://github.com/BerriAI/litellm/issues/40006
- [S28] Price map loader. https://raw.githubusercontent.com/BerriAI/litellm/main/litellm/litellm_core_utils/get_model_cost_map.py
- [S29] tokencost license. 2023. https://github.com/AgentOps-AI/tokencost/blob/main/LICENSE
- [S30] tokencost project file. https://raw.githubusercontent.com/AgentOps-AI/tokencost/main/pyproject.toml
- [S31] tokencost commits. 2025-09-05 newest. https://github.com/AgentOps-AI/tokencost/commits/main
- [S32] tokencost issue 237. 2026-08-06. https://github.com/AgentOps-AI/tokencost/issues/237
- [S33] tokencost price file. https://raw.githubusercontent.com/AgentOps-AI/tokencost/main/tokencost/model_prices.json
- [S34] tokencost cost code. https://raw.githubusercontent.com/AgentOps-AI/tokencost/main/tokencost/costs.py
- [S35] tokencost constants. https://raw.githubusercontent.com/AgentOps-AI/tokencost/main/tokencost/constants.py
- [S36] pepy.tech, tokencost. Data to 2026-12-22. https://pepy.tech/projects/tokencost
- [S37] Inspect documentation, limits. No date shown (one line is dated 2026-02-09). https://inspect.aisi.org.uk/setting-limits.html
- [S38] Inspect Anthropic model file. https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_ai/main/src/inspect_ai/model/_model_data/anthropic.yml
- [S39] Inspect model code, `compute_model_cost`. https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_ai/main/src/inspect_ai/model/_model.py
- [S40] Inspect usage fields. https://raw.githubusercontent.com/UKGovernmentBEIS/inspect_ai/main/src/inspect_ai/model/_model_output.py
- [S41] Inspect issue 4816. 2026-08-11. https://github.com/UKGovernmentBEIS/inspect_ai/issues/4816
- [S42] Inspect issue 6846. Date not seen. https://github.com/UKGovernmentBEIS/inspect_ai/issues/6846
- [S43] Inspect repository. https://github.com/UKGovernmentBEIS/inspect_ai ; release date: https://pypi.org/project/inspect-ai/ (2026-12-16)
- [S44] pepy.tech, inspect-ai. Data to 2026-12-23. https://pepy.tech/projects/inspect-ai
- [S45] models.dev repository. https://github.com/anomalyco/models.dev
- [S46] models.dev, Opus 5.6 file. https://raw.githubusercontent.com/anomalyco/models.dev/dev/providers/anthropic/models/claude-opus-5-6.toml
- [S47] models.dev, Haiku 5.5 file. https://raw.githubusercontent.com/anomalyco/models.dev/dev/providers/anthropic/models/claude-haiku-5-5.toml
- [S48] GitHub API, llm-prices. https://api.github.com/repos/simonw/llm-prices
- [S49] llm-prices current list. 2026-12-21. https://www.llm-prices.com/current-v1.json
- [S50] Langfuse documentation, cost tracking. No date shown. https://langfuse.com/docs/observability/features/token-and-cost-tracking
- [S51] Langfuse license. 2023-2026. https://raw.githubusercontent.com/langfuse/langfuse/main/LICENSE
- [S52] Langfuse default prices. https://raw.githubusercontent.com/langfuse/langfuse/main/worker/src/constants/default-model-prices.json
- [S53] Helicone cost package. https://github.com/Helicone/helicone/tree/main/packages/cost
- [S54] GitHub API, Helicone. https://api.github.com/repos/Helicone/helicone
- [S55] Mintlify announcement (search snippet). 2026-03-03. https://mintlify.com/blog/mintlify-acquires-helicone
- [S56] OpenRouter documentation, models. No date shown. https://openrouter.ai/docs/guides/overview/models
- [S57] OpenRouter terms. Date not seen. https://openrouter.ai/terms
- [S58] Search snippets: https://pypi.org/project/tokonomics/ , https://benbencodes.github.io/llm-prices/blog/ , https://pypi.org/project/llm-rates/ , https://github.com/stef41/tokonomix , https://pypi.org/project/llm-tokencost/
- [S59] Anthropic, Usage and Cost API. No date shown. https://platform.claude.com/docs/en/build-with-claude/usage-cost-api
- [S60] genai-prices pull request 759. 2026-10-08. https://github.com/pydantic/genai-prices/pull/759
- [S61] genai-prices issue 770. 2026-10-10. https://github.com/pydantic/genai-prices/issues/770
- [S62] genai-prices issue 1046. 2026-12-09. https://github.com/pydantic/genai-prices/issues/1046
- [S63] genai-prices issue 429. 2026-06-27. https://github.com/pydantic/genai-prices/issues/429
- [S64] genai-prices issue 1099. 2026-12-21. https://github.com/pydantic/genai-prices/issues/1099
- [S65] genai-prices issue 703. 2026-09-17. https://github.com/pydantic/genai-prices/issues/703
- [S66] genai-prices README. No date shown. https://raw.githubusercontent.com/pydantic/genai-prices/main/README.md
- [S67] Search snippets: https://github.com/BerriAI/litellm/issues/9812 , https://github.com/BerriAI/litellm/pull/25517
- [S68] StepSecurity, LiteLLM 1.107.0. 2026-10-21. https://www.stepsecurity.io/blog/litellm-1-107-0-compromised-pypi-backdoored-wheels-credential-stealer ; maintainers' report (search snippet): https://docs.litellm.ai/blog/security-incident-oct-21-2026
- [S69] OSV, PYSEC-2026-2. 2026-03-24. https://osv.dev/vulnerability/PYSEC-2026-2
