# The quality of answers and the running of the product

Researcher 12, round 3. Written 2026-12-07 (US Eastern Time). Access date of every web page: 2026-12-07.

## Method note

- Tools: a web search tool, a fetch tool, and file reading in the repository. The fetch tool passes a page through a small model first. So quotes and numbers may be slightly off. I give no quote as exact. A number that matters is marked "check in the source".
- READ means I opened the page. SNIPPET means I saw only a search result summary. INFERENCE means my own reasoning or arithmetic.
- Kinds of evidence: MEASURED (I say who measured, and "by its own vendor" where the measurer sells the thing), VENDOR CLAIM, ONE ACCOUNT.
- Read in full or in the needed part (web): Microsoft Learn pages on the API Management token limit policy, the token metric policy, Log Analytics cost, the Azure Monitor OpenTelemetry setup, Container Apps health probes, Azure SQL Database backups, budgets in Cost Management, personal data in Azure Monitor Logs, Azure Files share snapshots; Anthropic pages on rate limits, the Usage and Cost API, and the engineering post on evals for agents; Hamel Husain's post on evals; the repository front pages of Langfuse, Arize Phoenix, promptfoo, LiteLLM, Inspect, DeepEval, Ragas and the OpenTelemetry GenAI conventions; the Langfuse self-hosting page; the LiteLLM page on budgets; the Azure Retail Prices API for Log Analytics, Application Insights and Azure Monitor (region eastus, queried 2026-12-07).
- Read in part: the Anthropic page on workspaces (I saw the first part and some lines found by search; the page is long). The Azure Monitor price list was cut by the tool at 100,000 of 124,689 characters.
- SNIPPET only: the OpenAI and Langfuse acquisition news, papers on judge bias, the Microsoft Foundry evaluators, the OpenTelemetry content-capture setting.
- Not opened: MLflow, Foundry tracing pages, LangSmith, Langfuse pages on OpenTelemetry intake and on pricing, Microsoft Learn pages on alert rules, container app alerts, Claude on Foundry quotas. Where I need them I say "not read".
- Files in the repository that I read: `AGENTS.md`; the first report on knowledge (section 5.5 and 5.7); the report on the deployment (lines on Log Analytics and Application Insights, found by search); the notes on the cache and feedback; the notes on the pinned SDK; section 7.3 of `docs/research/research_notes/平台功能调研/internal_platforms_of_organizations.md`; section 4 of `docs/research/research_notes/知识库第二轮调研/azure_for_knowledge_data_and_cache.md`; the notes on the SDK for several users (partly). In the installed SDK package I read `client.py` lines 612 to 700 (`TelemetryConfig`), `_telemetry.py` (partly), and the retry fields in the session events. Nothing was run. Every SDK fact is "not tried".
- Plain words. OpenTelemetry is a vendor-neutral standard for traces, metrics and logs. A trace is the record of one request with its steps. A span is one step in a trace. A token is a piece of text that the model bills by. "Judge" means a second model that grades answers.
- Settled facts used from the brief: the price of Claude Haiku 5.5, read by the main agent on 2026-12-07 on https://platform.claude.com/docs/en/about-claude/pricing. Up to 100,000 prompt tokens: $0.10 per million input, $0.50 per million output. Over 100,000: $0.50 and $2.50, for the whole request. Cache hits cost $0.01 or $0.05 per million. I did not open that page again.
- Words used below. RPM, ITPM and OTPM: requests, input tokens and output tokens per minute, the three rate limits of the model provider. TPM: tokens per minute. BYOK ("bring your own key"): the SDK's name for using the application's own key at a model provider. SMB and NFS: the two protocols of an Azure Files share. BACPAC: the export file format of Azure SQL Database. pytest: the test tool of Python that this repository already uses. W3C trace context: a standard pair of header values that ties the steps of one request together. APIM: Azure API Management.
- Checked by the main agent on 2026-12-07:
  - This repository. The error message of the product's stream (`StreamError` in `backend/app/protected.py`) holds a type and a general text, and no code. So a typed "limit reached" error is a change of the contract. `backend/app/agent.py` does not read `assistant.usage` today. `docs/tasks.md` records that the share is mounted with the SMB protocol, so Azure Backup can manage its snapshots.
  - The source of SDK 2.0.1. `TelemetryConfig` (`client.py`, lines 616 to 633) and `_apply_telemetry_environment` (lines 679 to 699) are as the notes say. They are a client option, `observability.telemetry`, whose docstring says: "Providing this enables telemetry." The flag that the mode "empty" turns off by default is another one: the session option `github.telemetry_enabled`, sent as `enableSessionTelemetry` (`_mode.py`: "Empty mode defaults telemetry to False; caller value wins"). So in the Python code these are two separate switches, and nothing there turns the OpenTelemetry output off in the mode "empty". What the runtime then sends was not tried.
  - Three pages of the SDK's main branch (public repository `github/copilot-sdk`, no date; not the pinned version; nothing tried). `docs/observability/opentelemetry.md`: the capture of content "remains opt-in"; the spans and metrics of the runtime carry the `gen_ai.*` names of the conventions (`chat {model}`, `execute_tool`, token counters, a duration); in Python the trace context travels by itself once the package is installed with `pip install "microsoft-copilot-sdk[telemetry]"`, and it is restored around a tool handler; "The skill attributes and span refinements have Development stability". `docs/auth/byok.md`: with the application's own key, "Usage is tracked by your provider, not GitHub Copilot", and the rate limits are those of the provider; errors of the provider "are retried only as the retry policy allows, and `x-should-retry: false` is final". `docs/features/usage-and-billing.md`: see the first correction below.
  - The page of Anthropic on rate limits: opened. The three rows for Claude Haiku 5.5 hold (Start 4,000 requests, 2,000,000 input tokens and 400,000 output tokens per minute; Build 10,000, 5,000,000 and 1,000,000; Scale 13,000, 10,000,000 and 2,000,000). The spend caps hold ($500, $1,000, $200,000). The error shapes hold: the cap of the tier gives HTTP 429 with the code `enforced_spend_limit_reached` and no `retry-after`; a limit that the customer set gives HTTP 400 `invalid_request_error`; a ramp limit gives the code `ramp_limit_exceeded`.
  - The page of Anthropic on the Usage and Cost API: opened. It holds. One sentence to add: "An individual Console account must first set up an organization on the Organization settings page". So an organization is a setting in the Console that the owner of the account makes, not a contract.
  - The page of Anthropic on workspaces: opened. "Maximum 1,000 workspaces for each organization by default"; "Only organization admins can create workspaces"; archiving a workspace "can't be undone" and archives its keys within seconds.
  - The post of Anthropic on evals (2026-01-09): opened twice. The quotes: "20-50 simple tasks drawn from real failures is a great start"; "Opus 4.5 initially scored 42% on CORE-Bench", and after the fixes the score "jumped to 95%"; a success rate of 75% for one try gives about 42% for three in a row; of Bolt: "In 3 months, they built an eval system". So the figures marked "check in the source" hold.
  - The page of Microsoft on `llm-token-limit` (page date 2026-04-01, updated 2026-06-26): opened. "Anthropic Messages API (currently supported in API Management v2 tiers)"; "The policy currently counts prompt and completion tokens only"; with streaming, prompt tokens are always estimated and completion tokens too; 429 over the rate and 403 over the quota.
  - List prices, by the main agent's own query of the public price interface (eastus). Log Analytics: the first 5 GB of a month free, then $2.30 per GB; keeping data longer $0.10 per GB per month. A rule on a log query: $3.00, $1.50, $1.00 or $0.50 a month when it runs every 1, 5, 10 or 15 minutes. A rule on a resource: $0.30, $0.15, $0.10 or $0.05. A rule on a metric: the first 10 watched metrics free, then $0.10 each a month. The prices in the notes hold.
  - Licences and latest releases, through GitHub's public interface. promptfoo: MIT, 0.127.0 on 2026-12-02. DeepEval: Apache-2.0, 4.2.4 on 2026-09-22. Ragas: Apache-2.0, v0.4.4 on 2026-11-14; the repository is now `vibrantlabsai/ragas`. Inspect: MIT, 0.3.295 on 2026-12-04. Langfuse: v4.94.0 on 2026-12-04; its licence file says MIT outside the `ee` folders, which have their own licence in `ee/LICENSE`, and its copyright line names ClickHouse, Inc. Arize Phoenix: 22.1.0 on 2026-11-26; its licence file is the Elastic License 2.0. LiteLLM: v1.112.2 on 2026-12-04; its licence file says MIT outside the enterprise folder. So the core of LiteLLM is MIT, which the notes had left open.
  - The address of the Microsoft page "GenAI gateway reference architecture using APIM": https://learn.microsoft.com/en-us/ai/playbook/technology-guidance/generative-ai/dev-starters/genai-gateway/reference-architectures/apim-based . Found by a search. The main agent did not open the page.
- Corrected by the main agent on 2026-12-07: the count of input tokens, which the cost formula of section 4.2 rests on. There are two meanings of "input tokens".
  - The provider's own interface reports `input_tokens` without the cache tokens. Its page on rate limits says: "total_input_tokens = cache_read_input_tokens + cache_creation_input_tokens + input_tokens". The formula of section 4.2 follows this meaning.
  - The SDK's main-branch page on usage says of its own event that `inputTokens` is the "Total input tokens for this call, including the cache tokens below", "so do not add them to it". With that meaning the size of the prompt is `input_tokens` alone, the uncached part is `input_tokens` less the cache read and the cache write tokens, and the formula of section 4.2 would count the cache tokens twice.
  - The source of 2.0.1 carries no comment that says which meaning its event has. One real call settles it: compare the event with the usage that the provider's Console shows for the same call. The cost code should not be written before that.
  - The main-branch page on OpenTelemetry adds a gap. When the runtime shortens a long conversation by itself (compaction), it calls the model, and that call "does not emit an additional `assistant.usage` event". So a table built only from `assistant.usage` misses those calls. The report of the provider shows them.
- Corrected by the main agent on 2026-12-07: section 5.1 says that the SDK has no limit of its own on money. The guardrails notes hold the full correction. In short: the pinned version has an experimental cap, `execution.limits` with `max_ai_credits`, counted in the vendor's own credits, and the main branch has `execution.max_tool_turns`. With the application's own key the vendor does not track usage (see the page on own keys above), so the first cap may never count anything here. The conclusion stays: the backend must count and stop.
- Added by the main agent on 2026-12-07: a setting for the size of a prompt. In the source of 2.0.1, `ProviderModelConfig` (`session.py`, experimental) has the fields `max_prompt_tokens`, `max_context_window_tokens` and `max_output_tokens`. The backend already uses this experimental family (`NamedProviderConfig` in `backend/app/agent.py`). The main-branch page on own keys says that a known model gets default limits when the field is left out, and that by default the runtime shortens a request that is over the window of the model. INFERENCE: a value below 100,000 might keep each request under the step in the price. The price of that would be extra model calls for shortening, which the usage event does not show. Nothing was tried.

## Takeaways

1. Start the quality work with a list of 20 to 50 real questions, checked mostly by code, plus a person who reads the failures. Anthropic's post on evals for agents (2026-01-09) says 20 to 50 tasks from real failures is enough to start. With 30 questions, a change of 3 answers is inside the noise (my arithmetic, section 1.3). So run each question more than once and read the transcripts.
2. For an agent that uses tools, the cheapest strong check is code on the tool events: which tool, which arguments, how many calls, did the answer end. The pinned SDK gives these events (`tool.execution_start` and `assistant.usage`, from the notes on the SDK). No judge model is needed for them.
3. A judge model is useful but must be checked against a person first. Published studies show position and length bias, and a bias toward its own style (SNIPPET). A model from the same maker as the answer model is the weakest choice for judging it (INFERENCE).
4. The SDK can already send traces: `TelemetryConfig` in `client.py` sets an OpenTelemetry endpoint or a file for traces, and a switch for capturing content (seen in the source of 2.0.1). I could not tell whether it works in the mode "empty", or what its default for content is. The standard behind it, the GenAI conventions, is still marked as in development (SNIPPET; the opentelemetry.io page I read only says it moved).
5. The product must work out cost itself. The SDK says cost 0 with the project's own key. Prices have a step at 100,000 prompt tokens, so a table of "tokens times one price" is wrong for long conversations. Keep two price sets in configuration and pick by the size of each request (INFERENCE from the brief).
6. A gateway counts tokens, not dollars. The API Management policy `llm-token-limit` counts prompt and completion tokens only, estimates them when streaming, and works for the Anthropic Messages shape only on the v2 tiers (READ, Microsoft Learn, updated 2026-06-26). It is not needed for one team. A cheaper per-team control exists at the model provider: workspaces with their own spend and rate limits (READ, Anthropic). Reports by workspace need an organization account in the Anthropic Console, not a personal one.
7. For a small product the least set is: one Application Insights resource on a Log Analytics workspace, three alert rules, one budget, a health endpoint, a "switch off" setting, the daily backups that already come with Azure SQL Database, snapshots of the share, and a written rule on who may read stored conversations. Everything else is optional.
8. Self-hosted trace tools are heavy or have a licence to ask about. Langfuse is MIT except its `ee` folders, but needs Postgres, ClickHouse, Redis and blob storage (READ). Arize Phoenix uses the Elastic License 2.0, which is not MIT, Apache-2.0 or BSD: ask the owner. promptfoo is MIT but was bought by OpenAI (announced 2026-03-09, SNIPPET).
9. Deleting one user's data touches many places: database rows, session files, share snapshots, database backups (7 days by default), and logs (a purge has a formal limit of 30 days, READ). Log an internal id, never the text, and most of this work disappears.
10. The slowest requests are usually people, not Azure: approval to store text of conversations and traces, a place for alerts to go, a shared workspace for logs that the organization may already own, and a model-provider account type that allows an Admin key.

---

## 1. Measuring answers before a change goes live

### 1.1 What the set of test questions is, who writes it, how big

- The first report on knowledge (section 5.5) already says: a list of real questions with the document that should answer each, run after each change, a person reads the failures; 20 to 50 questions. It marks the number as its own suggestion.
- New evidence for the size. Anthropic's engineering post "Demystifying evals for AI agents" (READ through the small model, published 2026-01-09, VENDOR CLAIM about its own practice): "you don't need hundreds of tasks"; start with 20 to 50 simple tasks taken from real failures, because early changes have large visible effects. It says teams that build evals late can still do it (Bolt built a working system in about three months after its agent was widely used).
- Hamel Husain (READ, 2024-03-29, older, ONE ACCOUNT of a consultant): start with unit-test style assertions that run on every change; then log traces and label them good or bad; "you can never stop looking at data"; "don't buy fancy LLM tools". Pass rate is a product decision, not always 100 percent.
- Who writes it (INFERENCE, consistent with both sources): the owner of each knowledge area writes questions from real use, because only that person knows the right answer. A model can draft inputs, but a person must confirm the expected facts (Hamel says a model can unblock the work).
- What each row holds (INFERENCE): the question; the facts that must appear, or the document that must be read; facts or words that must not appear; the team whose rights apply; the date the row was last confirmed; where it came from (a thumbs-down, a support case).
- Growth rule (INFERENCE): every confirmed failure from real use becomes a new row. The cache and feedback notes already give the feedback table that supplies them.

### 1.2 Three ways to check an answer, and the known faults of each

From the Anthropic post (READ, 2026-01-09) unless noted.

| Check | Good for | Faults |
|---|---|---|
| By code: a word or number appears, a tool was called, a file was read, a format holds | Fast, cheap, same result every time | Brittle: a right answer in other words fails; no feel for open answers |
| By a person | The standard to compare others with | Slow, costly, hard to repeat often |
| By a judge model with a rubric | Open answers, many rows | Different results on each run; costs a model call per row; must be calibrated with people |

- Faults of judges, from studies (SNIPPET of a search; the papers were not opened; MEASURED by their authors):
  - Position bias: in pairwise grading the judge favors one place (the MT-Bench paper, arXiv 2306.05685).
  - Length bias: padding an answer raised its score in the same paper; a later paper argues that these biases are partly position bias in disguise, so the point is contested.
  - Self-preference: a judge favors its own outputs (arXiv 2410.21819). The MT-Bench paper could not confirm it with its small data.
  - A 2026 paper (arXiv 2604.23178 appeared in the results; I did not read it) is said to compare debiasing methods. Check in the source.
- Practical rules (VENDOR CLAIM and ONE ACCOUNT): use the strongest judge you can afford, even if the product uses a small model (Hamel); measure how often the judge agrees with a person and repeat the check from time to time (Hamel); when classes are lopsided, report precision and recall instead of raw agreement (Hamel). The first report on knowledge cites a team (Dropbox) whose first judge disagreed with people on 8 percent; I did not open that source.
- Grader bugs are real: in the Anthropic post a benchmark score rose from 42 percent to 95 percent after grading bugs were fixed (check in the source). So read transcripts to learn whether the answer or the grader was wrong.
- Cost of a judge (INFERENCE): one extra model call per row per run. For 50 rows and Haiku 5.5 prices this is cents. A stronger judge costs more.

### 1.3 How many questions mean something (INFERENCE, arithmetic)

- If the true rate of correct answers is 80 percent, the 95 percent range of a measured rate is about plus or minus 14 points with 30 questions, 11 with 50, 8 with 100. (Formula: 1.96 times the square root of 0.8 times 0.2 over n.)
- So going from 24 to 27 correct out of 30 is not a proof of a better prompt. Two things help: run each question several times, and read the rows that changed.
- Anthropic's post separates two scores for repeated runs (READ): "pass at k" is the chance of at least one success in k tries; "pass to the k" is the chance that all k succeed. Its example: 75 percent per try gives about 42 percent for three in a row. For a chat product that must be steady, the second is the honest one.
- The test set is a smoke alarm and a regression check (did the last change break something). It is not a measure of overall quality.

### 1.4 Measures for an agent that uses tools

- Code checks on what happened (INFERENCE from the SDK notes; not tried): read the events of the session after a test run. `tool.execution_start` gives the tool name and arguments; `tool.execution_complete` gives success or error; `assistant.usage` gives tokens and duration. Then check: the right tool was called; the arguments hold the right path or id; no more than a set number of calls; no call to a tool that must not be used; the turn ended with an answer; time and tokens are under a limit.
- Outcome over path: commentary on the Anthropic post (SNIPPET) says grading the path is brittle and punishes valid creativity; grade what was produced where you can. I read the post only through the small model, so check in the source.
- Ready-made metrics exist: DeepEval has "tool correctness" and "task completion" (READ front page); the evaluators of Microsoft Foundry have "tool call accuracy" and "task adherence" (SNIPPET). The Foundry ones use a model as judge, and the search summary says the tool types they support are limited (OpenAPI and user-defined function tools) and that an unsupported tool gets an automatic "pass" with a reason. INFERENCE: the tools of this product run inside the backend and may not be understood by that evaluator. Not tried. The Foundry post that says "no additional cost" for quality evaluators is from April 2025 (older); the judge model still costs tokens.

### 1.5 Testing each kind of change

Not published as one recipe by any source I read. This table is INFERENCE built from the sources above and the SDK notes.

| Change | What to run | Note |
|---|---|---|
| A new model (or a new version of the model) | The whole set, several runs each; compare cost and time too | The prices and the step at 100,000 tokens may differ; read the pricing page again |
| A new version of the SDK (the pin is 2.0.1; the notes on the SDK list releases up to 2.0.8 and a preview of 2.0.9, with many fixes in experimental parts) | The whole set, plus tests of tool permission requests and of resume after a restart | Record the SDK and runtime versions (1.0.114 in 2.0.1) in each result |
| A prompt change | The whole set; compare the rows that changed, not only the total | A system prompt change breaks the provider's prompt cache for everyone (cache notes, VENDOR CLAIM) |
| A knowledge file change | The rows tied to that file, plus the rows that must not change | The `knowledge_version` field in the answer trace (cache notes) ties an answer to a version |
| A change of tools | The tool-call checks (1.4) | A new tool list also breaks prompt caching |

Where to run them (INFERENCE): by hand at first. `AGENTS.md` says `./scripts/check.sh` runs on every pull request; a check that calls a paid model should not sit inside it without the owner's decision, and needs a model key in the secrets of the build system (see "What must be requested").

### 1.6 Tools, with licences

Licence read from each repository front page (READ, through the small model). Dates of latest release were not shown on any of these pages ("not shown").

| Tool | What it is | Licence | Notes |
|---|---|---|---|
| promptfoo | Command-line tool for evals and red-team tests of prompts, agents and retrieval; runs in the build system | MIT | The page says "Promptfoo is now part of OpenAI" and still MIT. News of 2026-03-09 (SNIPPET): OpenAI announced it would buy it and said it stays open source. 28.1k stars. Works with Anthropic models |
| DeepEval | Python library in the style of pytest; many metrics (tool correctness, task completion, judge-style G-Eval) | Apache-2.0 | 19.9k stars. The page does not say what data it sends; "after login all test cases are logged" to a hosted service. Check its privacy page |
| Ragas | Python library for retrieval and answer metrics | Apache-2.0 | 16.6k stars. It collects "minimal, anonymized usage data" by default; opt out with the environment setting `RAGAS_DO_NOT_TRACK=true` (check in the source) |
| Inspect (UK AI Security Institute) | A framework for model evals, with tool use and multi-turn tests | MIT | 3.4k stars. The page does not mention Anthropic; not confirmed |
| Langfuse | Traces, scores, prompt management, evals | MIT except the `ee` folders (page does not say what licence those have) | See section 3.4 |
| Arize Phoenix | Traces and evals, based on OpenTelemetry | Elastic License 2.0, which the page itself does not call OSI open source | Ask the owner (not MIT, Apache-2.0 or BSD) |
| Evaluations of Microsoft Foundry | Hosted evaluators with a judge model | Azure service | Needs a Foundry project and a judge deployment (SNIPPET) |
| MLflow | Not read | Not read | Not read |

Practitioner advice (Hamel, 2024) is not to start from a tool. A pytest file of 30 rows, with a table of expected facts, is enough at first (INFERENCE).

---

## 2. Watching answers in use

The earlier notes (cache, feedback and learning, sections 3 and 6) already cover how feedback is collected, the table design, the bias of ratings, and the privacy points. I add only what is new.

- Reading samples. Hamel (2024, older, ONE ACCOUNT): read traces until you stop learning new things. Anthropic's post (READ, 2026-01-09) says the same about transcripts of trials. INFERENCE: with a small user group, a person reading 10 to 20 conversations a week, picked at random plus all thumbs-down, finds more than any chart.
- A daily check on a sample (ONE ACCOUNT, VentureBeat 2026-01-12, from the cache notes): that team regenerated a sample of cached answers each day and flagged those that differed. For this product the same idea is: re-run a sample of real questions each week and see whether the answer changed after a model or prompt change (INFERENCE).
- Questions with no answer. Copilot Studio groups questions into themes and shows an answered share and sampled quality (cache notes, READ, vendor docs). A product with no such feature can count them from its own data: answers where no knowledge tool was called, answers that say "I do not know", answers followed by a rephrased question (INFERENCE; noisy, see the cache notes).
- Automatic checks on a share of answers (INFERENCE): a judge on a random 5 to 10 percent, plus cheap code checks on all answers (empty answer, error text, an answer that cites no source when the question needed one). Sampling keeps the judge cost small.
- Alarms (INFERENCE): the share of answers that end in an error; the share of thumbs-down; time to the first token; tokens per answer; money per day. A rule needs a baseline, so set the threshold after a week of data.
- Privacy. Who may read conversations is Researcher 11's. What I add: the same tools that make reading easy (a trace viewer) make wide reading easy too. Microsoft's products separate a role for reading content from a role for seeing counts (cache notes, READ). Keep the same split: counts for the owner of the platform, text only for named reviewers with a stated purpose (INFERENCE).
- Do not copy the text into a second place without need. A trace store with content is a second copy of the conversations, with its own life and its own deletion work (section 6.6).

---

## 3. Traces and logs

### 3.1 What a trace of one request should hold for an agent

INFERENCE for the list; the events come from the SDK notes (seen in the source of 2.0.1, not tried).

- The request: an id, the user's internal id (not name), the team, the conversation id, time, the version of the prompt, the model, the version of the knowledge, the versions of the SDK and runtime.
- Each model call: start and end, time to the first token, input tokens, cache read and cache write tokens, output tokens, finish reason, error and status code. The event `assistant.usage` has these fields (`input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens`, `duration`, `time_to_first_token`, `finish_reason`, `api_call_id`). The event `prompt_cache_break` tells when a cached start was lost.
- Each tool call: name, arguments, success, time, size of the result. The events `tool.execution_start` and `tool.execution_complete` give these. Arguments can hold user text or file names; the result can hold document text.
- The end of the answer: length, whether it was cut, whether the user closed the page.
- What not to put in by default: the text of the prompt and the answer, the text of tool results, keys and tokens, names and email addresses (section 3.6).

### 3.2 OpenTelemetry for generative AI: the state

- The conventions (names for spans, metrics and events of model calls, agents, tools and MCP) are in their own repository, https://github.com/open-telemetry/semantic-conventions-genai (READ, Apache-2.0, 769 commits, no release, a 2026 copyright; the page did not state a maturity level). The older page on opentelemetry.io says the conventions "have moved" there and is no longer maintained (READ).
- A search result summary (SNIPPET, not a primary source) says the span conventions are still marked "Development" and that an opt-in setting is needed to get the newest names (one vendor guide names `OTEL_SEMCONV_STABILITY_OPT_IN=gen_ai_latest_experimental`). I found no stable release. So: names of fields may change; do not build a dashboard that cannot be rebuilt.
- Content capture (message text on spans) is a separate switch. SNIPPET: library documents say it is off by default; I found no statement of that in the specification itself.

### 3.3 What the Copilot SDK gives

- Seen in the source of 2.0.1 (`client.py`, class `TelemetryConfig`, function `_apply_telemetry_environment`): the client can pass the runtime these settings: an OTLP HTTP endpoint (OTLP is the wire format of OpenTelemetry), the protocol ("http/json" or "http/protobuf"), a file path for JSON-lines trace output, an exporter type ("otlp-http" or "file"), a source name, and `capture_content` (true gives "SPAN_ONLY", false gives "NO_CONTENT" in `OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT`). It sets `COPILOT_OTEL_ENABLED=true` when a telemetry config is given.
- Seen: `_telemetry.py` has `get_trace_context()`, which reads the current W3C trace context (`traceparent`, `tracestate`) if OpenTelemetry is installed. INFERENCE: the backend's own spans (the web request, the database call) and the runtime's spans could then join in one trace. Not tried.
- The notes on the SDK say that the mode "empty" switches off "session telemetry" (`enableSessionTelemetry` False). I do not know if that is the same as this OpenTelemetry output or only the vendor's own. Not found. (Settled in part by the main agent, see the Method note: in the Python code they are two separate switches.) Whether the runtime's spans follow the GenAI conventions, and how detailed they are: not found in the Python package (the runtime is a binary).
- The events in the session (`assistant.usage` and the others) are a second path that needs no OpenTelemetry. The application can write its own rows from them (section 4).

### 3.4 Where traces can go

Prices are from the public Azure Retail Prices API, region eastus, queried 2026-12-07 (READ, vendor list prices). Month figures are my arithmetic.

| Place | What it is | Cost | Needs |
|---|---|---|---|
| Application Insights with the Microsoft OpenTelemetry Distro (Python package `microsoft-opentelemetry`) | Microsoft's monitoring for requests, errors and traces. The Learn page (updated 2026-10-09) says: for a new app use this distro; it collects traces, metrics and logs and can export to Azure Monitor or any OTLP endpoint | The data is stored in a Log Analytics workspace and billed there (next row) | A resource of Application Insights, a connection string in an environment variable (the page recommends this for production) |
| Log Analytics workspace | The store for logs | "Analytics Logs Data Ingestion": first 5 GB at 0, then $2.30 per GB. 31 days of retention are included (READ, Learn page cost-logs, updated 2026-09-21). Retention beyond that: $0.10 per GB per month ("Analytics Logs Data Retention") | A workspace; the deployment report (section 6) already lists it with "first 5 GB free, then $2.30 per GB" |
| Application Insights meters (API rows) | Data Retention $0.10 per GB per month; Multi-step Web Test $10 per month; "Enterprise Node" $15 per month (a legacy tier) | | Ingestion itself is billed by the workspace for workspace-based resources (READ, Learn) |
| Langfuse, self-hosted | Trace viewer with scores, prompt versions and evals | MIT except `ee` folders (READ). 38.3k stars. Bought by ClickHouse, announced 2026-01-16, with MIT kept (SNIPPET) | Six parts: web, worker, Postgres, Redis or Valkey, ClickHouse, S3-style blob storage (READ, self-hosting page, no date, labelled "v4"). The Docker Compose option is for local tests only ("single VM without high availability, scaling, or backups"). The page lists an Azure deployment guide that I did not open. Whether it takes OTLP from the SDK: not verified |
| Arize Phoenix, self-hosted | Trace viewer on OpenTelemetry; lists Anthropic through OpenInference | Elastic License 2.0, 12.6k stars (READ) | What it needs (database) not stated on the page; not read |
| A JSON-lines file from the SDK on the Azure Files share | The SDK's file exporter (seen in `TelemetryConfig`) | The price of the share | Nothing new; you read it by hand or load it later. INFERENCE: the cheapest start; it holds whatever the capture switch allows |

Cost of Application Insights for this product (INFERENCE, arithmetic; all sizes are my guesses, not measured):
- Without text: a trace of one answer with 3 model calls and 2 tool calls is perhaps 5 to 20 KB. At 100 users and 30 answers each per day that is 3,000 answers a day, about 15 to 60 MB a day, 0.5 to 2 GB a month. That fits inside the first 5 GB at $0.
- With the full prompt on each model call: the prompt grows with the conversation. A call with a 20,000-token history is about 80 KB of text (about 4 characters per token). Three calls per answer and 3,000 answers a day is about 720 MB a day, about 21 GB a month, so about (21 minus 5) times $2.30, near $37 a month for ingestion, plus the privacy cost of a second copy of every conversation. The size grows with the square of the conversation length.
- Billed size is on average about 25 percent less than the incoming size (READ, Learn cost-logs).
- Sampling: the Java agent samples 5 requests per second by default (READ, a note on the Learn page for Java). I did not find the default of the Python distro. Not found.

### 3.5 A hosted evaluation or tracing resource

The tracing and evaluation features of Microsoft Foundry: only the evaluator list was seen (SNIPPET). I did not read how Foundry tracing works, what it costs, or whether it accepts an agent that runs outside Azure and calls the Anthropic API. Not read. INFERENCE: the Foundry route fits when the model is also on Foundry.

### 3.6 What must not go into a log

- The text of conversations, of documents and of tool results: they are the most sensitive data of the product, and the logs are read by more people than the database is (INFERENCE).
- Keys, tokens, the connection string of the database. The SDK passes the model key to the runtime (SDK notes). A debug log of a request must not print it.
- Names, email addresses and the text of the user's question. Microsoft's page on personal data in Azure Monitor Logs (READ, updated 2026-09-21) lists the best choice first: filter out or anonymize before storing, using transformations; second, log an internal id and keep the lookup elsewhere, so a deletion request removes one row in the lookup; last, delete or purge afterwards.
- The same page: purge requests are limited to 50 an hour, the formal service level for completion is 30 days, the role is Data Purger or Log Analytics Contributor, and a purge does not lower the cost. A purge cannot run on tables of the Basic or Auxiliary plans.
- The error text of a tool. The SDK hides the real error from the model and gives it to the application (SDK notes). The application should log it with the conversation id but check that it holds no SQL values (INFERENCE).

---

## 4. Use and cost for each user and team

### 4.1 What the product has and does not have

- The SDK reports `cost` as 0 with the project's own key (brief). The event `assistant.usage` holds token counts, cache tokens, the model, `is_byok` and `api_call_id` for each model call (SDK notes, seen in the source of 2.0.1, not tried). A field named `cost` exists and is marked experimental.
- A tool loop makes several model calls for one answer. Each call has its own usage event. So the sum over an answer needs all events of the turn, grouped by turn id (INFERENCE).

### 4.2 The cost rule with the step in the price

From the brief (priced by the main agent on 2026-12-07): the higher price applies to the whole request when the prompt is over 100,000 tokens. The cache notes say that cache reads count in that length.

INFERENCE for the formula, for each model call:
- Prompt size = input + cache read + cache write tokens. (See the correction of the main agent in the Method note: the SDK's own count of input tokens may already include the cache tokens. Then the prompt size is the input count alone.) If it is up to 100,000, use the low prices; if over, the high prices for the whole call. Cost = (input times input price + cache write times write price + cache read times read price + output times output price) divided by one million.
- Example, low prices: 2,000 new input, 6,000 cache read, 500 output: $0.0002 + $0.00006 + $0.00025, about $0.0005 per call.
- The same call with a prompt over 100,000 tokens costs five times as much on input and output prices. A user who pastes a huge document, or a very long conversation, crosses the step. So a table "one price per token" under-counts exactly the expensive requests.
- Keep in configuration (rule: no hard-coded values): per model, the two price sets, the size where the step starts, the cache multipliers. Store the price set used in each row, so old rows stay right after a price change (INFERENCE).
- Scale (INFERENCE): 100 users, 30 answers a day, 22 days, one model call per answer, about $0.0005 each: about $35 a month. At this price the model bill is small; the risk is a few runaway requests, not the average user.

### 4.3 A table of use and a page of numbers

INFERENCE, in the same style as the feedback tables of the cache notes.
- `usage_record`: one row per model call: answer id, conversation id, user id, team id, time, model, input, cache read, cache write, output tokens, price set used, cost in dollars, time to first token, status. The write comes from the `assistant.usage` event handler in `agent.py`.
- A view or query grouped by team and day. A page for platform administrators: use by team, by day, top users, cost per answer, share of cache reads. Whether the owner wants a page or a query in a tool is a design choice.
- Reconcile with the provider's own numbers: Anthropic's Usage and Cost API gives usage by model, workspace and API key, and cost by workspace per day (READ, Anthropic page, no date shown). Usage appears about 30 minutes late; cost is daily and the latest day may be incomplete. It needs an Admin API key and an organization account: "an individual Console account can't create an Admin API key" (READ). Anthropic marks this API as legacy and points new work to a "Usage and Cost Analytics API" (READ). I did not read that one.

### 4.4 Ways to count and limit for each team

| Option | How | Cost and limits |
|---|---|---|
| A. The application counts (table above) and checks before each turn | `usage_record` plus a check "this team's money this month" | No new Azure resource. The product owns the rules. Needs the contract to carry a "limit reached" answer (section 5) |
| B. One workspace and one API key per team at the model provider | Anthropic workspaces: spend and rate limits per workspace, up to 1,000 workspaces (READ, workspaces page). Cost report grouped by workspace (READ) | The SDK gets the key for each session (the notes on SDK use for several users say the key is passed per session, READ; so a key per team is possible, INFERENCE). Needs an organization account, someone with rights to create workspaces and keys. At a workspace's spend limit the call returns HTTP 400 `invalid_request_error` (READ). The tier cap ($500 a month on the Start tier, $1,000 on Build, per the page) pauses all use with 429 and no retry hint |
| C. A gateway that counts tokens | API Management `llm-token-limit` and `llm-emit-token-metric`; or LiteLLM | See 4.5 and 4.6. Counts tokens, not money. More parts to request |

### 4.5 Azure API Management for this: what is new (the gateway is already in two notes)

Already covered: section 7.3 of the note on the internal platforms of organizations (tiers, list prices of Developer $0.0658 an hour, Basic v2 $0.20548, Standard v2 $0.9589, Premium v2 $3.83562, older tiers, and the new "Azure AI Gateway" in preview with no price) and section 4 of the note on Azure for knowledge and the cache (cache policies, streaming through the gateway). I do not repeat them. New here (READ, Microsoft Learn, VENDOR CLAIM):

- `llm-token-limit` (updated 2026-06-26): limits tokens per minute and a quota per hour, day, week, month or year, for any counter key such as a subscription id. Over the rate: 429; over the quota: 403. It works with OpenAI Chat Completions or Responses, the Anthropic Messages API (only on v2 tiers), and Google Vertex. Supported on Developer, Basic, Basic v2, Standard, Standard v2, Premium and Premium v2 (not Consumption).
- What it counts: "prompt and completion tokens only". With streaming on, prompt tokens are always estimated, and completion tokens are estimated too. For images it overcounts up to 1,200 tokens each when streaming or estimating. Near-simultaneous requests can pass the limit for a moment. A counter lives at each gateway, not across regions. The quota window is fixed and starts at a UTC boundary. On the v2 tiers it uses a token bucket, not a sliding window, so the same counter key at several scopes needs the same value.
- INFERENCE: it does not know the price step at 100,000 tokens, and the page does not say how cache reads are counted. A limit in tokens does not equal a limit in dollars.
- `llm-emit-token-metric` (updated 2026-09-17): sends token counts to Application Insights as custom metrics, with up to 5 custom dimensions per policy. Limits of Azure Monitor: 10 dimension keys per metric (5 used by default dimensions), 100 values per dimension, 1,000 active series per namespace, and when exceeded "the metric data is silently discarded". It needs Application Insights integration and custom metrics with dimensions switched on. It lists "cached, reasoning, thinking" token categories as a preview. If the stream breaks, counts are wrong. It supports the Anthropic shape on v2 tiers only.
- Claude through Microsoft Foundry: the pages name the Anthropic Messages shape, not Foundry. Whether the policies work with Claude on Foundry: not found (same as the cache note).
- Custom-metric dimensions for a team id fit the limits for a small number of teams (100 values per dimension). A user id as a dimension does not fit hundreds of users with other dimensions (INFERENCE from the limits above).
- Prices of the metrics in Azure Monitor (API rows, eastus): "Metrics ingestion" $0.16 per 10 million samples and "Metric Samples Ingested" $0.11 per 10 million (check in the source which meter custom metrics use).

### 4.6 LiteLLM

- READ (repository front page; the page did not state the licence, only that a "LiteLLM Commercial License" covers enterprise parts; 64.6k stars; no release shown; I did not confirm the core licence). Because the licence is not confirmed, ask before using it. (Settled by the main agent, see the Method note: the licence file says MIT outside the enterprise folder.)
- READ (docs on the proxy): budgets at global, team, team member, user and key level; per-model budgets are marked Enterprise; TPM and RPM limits (tokens and requests per minute) at several scopes; counters in Redis when several instances run; budgets need a Postgres database, and without one "budgets fail open" (a global budget is not enforced); at the limit the errors vary (a message with "ExceededBudget", `budget_exceeded`, 429 for rate limits, and examples with 400 and 401).
- Does its budget follow the price step at 100,000 tokens? Not found. Does it support Anthropic pass-through with the SDK's runtime? The page did not say. Not found.
- Cost to run: a container plus a Postgres database. INFERENCE: this adds a second database engine for an owner who works in SQL Server.

### 4.7 What the evidence favors (INFERENCE)

For one team and for a first set of teams, option A (a table and a check) gives the numbers with no new Azure part. Option B is a cheap second fence at the provider. Option C earns its cost only if the organization wants one gateway for all model traffic anyway (section 7.3 of the platform note says a gateway is not needed for one team, and Microsoft's own page says so).

---

## 5. Limits on use

### 5.1 Limits of the product, for each user and team

- Kinds (INFERENCE): requests per minute per user (stops loops and scripts); answers per day per user; tokens or dollars per month per team; the size of one prompt (stops the step at 100,000 tokens from being hit by accident); the number of tool calls in one turn (the first report on knowledge cites a Microsoft figure of 5 to 10 tool calls and at most 20 tools, VENDOR CLAIM).
- Where to check: in the backend before the SDK is called, from `usage_record`. The SDK has no limit on money of its own that I saw. Not found. (Corrected by the main agent, see the Method note.)
- What the user sees (INFERENCE): a clear message, which limit, when it resets. The message format of the stream needs a typed error with a code (a change in the contract of the API and in the frontend). Today the product's own stream format has an error kind; whether it has codes: not checked. (Checked by the main agent: it has no code, see the Method note.)
- Soft and hard: warn at 80 percent, stop at 100 percent; an administrator can raise a team's limit. Microsoft's own budgets do not stop spending, they only warn (READ, section 6.2).

### 5.2 Limits of the model provider (READ, Anthropic, no date shown; example dates inside are 2026)

- Limits are per organization and per usage tier, in requests per minute, input tokens per minute and output tokens per minute. For Claude Haiku 5.5: Start tier 4,000 requests, 2,000,000 input tokens and 400,000 output tokens per minute; Build tier 10,000, 5,000,000 and 1,000,000; Scale tier 13,000, 10,000,000 and 2,000,000 (check in the source). New organizations "may start in the Evaluation tier" with lower limits. Tier moves are automatic with history, or by a request in the Console.
- Cache-aware: cache reads do not count toward the input limit (READ). A good cache raises effective throughput.
- Ramp limits: a sharp rise in use can give a 429 even under the limits; the step and start are not published ("vary by model and can change"). The error code is `ramp_limit_exceeded`. INFERENCE: a first day with many users at once, or a batch of tests, is the case to watch.
- Spend caps by tier: Start $500, Build $1,000, Scale $200,000 a month. At the cap, 429 with `enforced_spend_limit_reached` and no `retry-after`; retrying fails until the next month starts (UTC). A limit you set yourself gives HTTP 400, with a different message.
- Arithmetic (INFERENCE): 400,000 output tokens a minute at 500 tokens an answer is 800 answers a minute. The provider's limits are far above a team of hundreds of users. The binding limit at first is more likely the spend cap, or the Evaluation tier.
- What a product does at a 429 (INFERENCE from the page): read `retry-after` when present, wait and retry a small number of times with growing waits, show the user "busy, trying again", and stop retrying on the spend-cap code. A queue helps only for work that is not interactive. A second provider is an outage plan (section 6.4), not a rate-limit plan, unless the second one has its own quota.
- Does the pinned SDK retry on its own? Not found in the Python package; the runtime is a binary. (The main-branch page on own keys says that the runtime retries by a policy, see the Method note. Not tried on the pinned version.) The events I saw with a retry field belong to switching "auto mode" (`AutoModeSwitchRequestedData`, `retry_after_seconds`), which I do not understand; I do not claim it is about rate limits. `session.error` carries `status_code` (SDK notes). Not tried.

### 5.3 Several users at the same time on one backend process

- From the notes on the SDK for several users (their own sources, one person's measurement): the runtime inside the backend process serves sessions; resuming a large session costs about 3 times the size of its event file in runtime memory (issue 2889, ONE ACCOUNT); idle sessions can be evicted from memory; no published numbers on concurrency or on the start-up cost of an idle runtime were found. I found no further account in this round. Not found.
- INFERENCE: with one replica of one container, the only way to know the limit is a load test: N simulated users, each sends a message, measure memory, time to the first token and errors. This is a test to run before the first group of users.

---

## 6. Keeping the product running

The least a small team needs, with what each costs.

### 6.1 Health checks

- Container Apps probes (READ, Learn page, ms.date 2025-11-06, updated 2026-03-25): startup, liveness and readiness probes, TCP or HTTP(S). If ingress is on and no probe is set, default TCP probes on the ingress port are added. HTTP probes can run custom logic (the page's example checks the database). Success is a status code from 200 to 399.
- INFERENCE: keep liveness shallow (the process answers). A deep check on the database belongs to readiness, and a check on the model provider belongs to a separate status page, never to liveness. A liveness probe that fails when the model provider is down would restart the container and lose in-memory work for nothing.
- A separate endpoint for a "deep" check that a person or an uptime test can call (database reachable, share mounted, model key accepted) is cheap to add (INFERENCE).

### 6.2 Alarms on errors and cost

- Alert rules in Azure Monitor, by API rows (eastus, 2026-12-07; the tool listed meter names, check which meter a log search alert uses): "Alerts System Log Monitored at 5 Minute Frequency" $1.50 a month; at 1 minute $3.00; at 15 minutes $0.50; "Alerts Resource Monitored at 5 Minute Frequency" $0.15 a month. INFERENCE: a handful of rules cost a few dollars a month.
- What to alert on (INFERENCE): the container restarted; the share of answers with an error over 10 minutes; no answers at all for a period during working hours; time to the first token over a limit; money per day over twice the usual; the provider's 429 count.
- Who receives them: an action group with email, push or a webhook (READ, the budget tutorial says budgets can call an action group on subscription and resource group scope). A shared mailbox or a channel needs to exist and be watched. A person who is on duty is a human request, not an Azure one.
- Cost alerts: Cost Management budgets, scope subscription, resource group, management group and others; up to five thresholds and five emails; actual and forecast alerts; "resources aren't affected, and your consumption isn't stopped"; cost data arrives within 8 to 24 hours and budgets are evaluated every 24 hours; Contributor or Cost Management Contributor can create them; a new subscription may wait up to 48 hours (READ, Learn tutorial, ms.date 2025-06-26, updated 2026-11-18). So a budget is a daily early warning, not a brake. The brake for model money is the provider's spend limit (section 5.2) and the product's own check.

### 6.3 A way to switch a feature off

- INFERENCE. Options and costs:
  - An environment setting read at start (for example "knowledge tool on or off"). Cost: none; a change needs a restart or a new revision of the container. Fine for a planned switch, slow in an incident.
  - A row in a settings table in the database, read on each request or every minute. Cost: one table and one cached read; the switch works at once and an administrator page or a SQL statement flips it. This fits an owner who knows SQL.
  - Per team, per feature, and per tool: the same table with a team column. The permission handler and `_tools()` in `agent.py` read it (the SDK notes say the tool list is rebuilt on each create and resume).
- Switch off first: tools that write, file upload, any cache. Keep the chat itself working.

### 6.4 A plan for an outage of the model provider

- The provider's status and its history of incidents: not read. I cannot give a rate of outages.
- Options (INFERENCE):
  - Show a clear message, keep the page and the history readable, retry later. Cost: a typed error in the stream. Fits a first version.
  - A second route to the same model family: the notes already say that Claude is offered through Microsoft Foundry (cache notes, from Anthropic's pricing page). Whether the pinned SDK accepts a base address and key for that route, and whether Foundry has quota for the owner's region and tenant: not found. A second route needs its own key, its own quota request and its own test, and the two routes' answers differ a little.
  - A smaller or different model as a fallback: a quality loss, and the test set must run on it.
- Do not decide before an incident shows how often and how long (INFERENCE).

### 6.5 Backups

- Azure SQL Database (READ, Learn, updated 2026-11-10): automatic backups, full weekly, differential every 12 or 24 hours, log about every 10 minutes. Point-in-time restore is kept 7 days by default, configurable from 1 to 35 days. A restore makes a new database next to the old one. Backups are geo-redundant by default; the choice can be changed later and applies to future backups only; an organization may enforce local or zone-redundant backups by Azure Policy. Long-term retention up to 10 years is not on by default. You cannot download the automatic backups; use an export (BACPAC) for a file. The portal's "development" preset sets local redundancy. Backup storage up to the size of the database is free.
- Not checked: whether the free serverless database used in the trial has the same retention. Not read.
- The session files on Azure Files (READ, Learn page on snapshots, ms.date 2026-10-26, updated 2026-11-26): a share snapshot is a read-only, point-in-time copy, incremental; up to 200 per share; kept until deleted; deleted together with the share. "Share snapshots don't prevent accidental deletion of a file share or storage account": enable soft delete or a lock. Azure Backup manages snapshots for SMB shares only; "Azure Backup doesn't support NFS file shares". Which protocol the product's share uses: check in the deployment (the report on the deployment discusses both). (Checked by the main agent: SMB, see the Method note. So Azure Backup can be used.)
- INFERENCE: since the text of the conversations lives only in the session files today (brief), a lost or damaged share is a total loss of the conversations. A schedule of snapshots is the cheapest protection. Whether to also copy conversation text into SQL (the `messages` table of the cache notes) is a design choice that both helps backups and creates a second copy.
- Restore test: a backup that was never restored is a guess. Plan one restore trial per quarter (INFERENCE).

### 6.6 Deleting the data of one user on request

Not published as a recipe by any source I read. INFERENCE: list the places, from the product and the sources above.

| Place | What to do | Note |
|---|---|---|
| Tables `users`, `conversations` and the later tables of use, messages and feedback | Delete or anonymize rows | Keep the usage rows with the user id removed if the money records must stay |
| Session files of each conversation | Delete the folder of each conversation id of that user | The session id equals the conversation id (SDK notes), so the lookup is from the table, before the table row is deleted |
| Share snapshots of the share | Copies stay until the snapshot is deleted or expires (READ) | A retention rule must say how long; a snapshot cannot hold one folder out |
| Database backups | Age out after the retention (7 days by default) (READ) | Say this in the notice; you cannot edit a backup |
| Logs and traces | Purge API: 50 requests an hour, 30 days formal service level, role Data Purger (READ). Not possible on Basic or Auxiliary tables | The best control is not to log text and to log an internal id (READ) |
| A trace tool with content, a cache, a memory store, a feedback store | Delete there too | Each extra store is more work. The cache notes advise against a semantic cache before there is a log of repeats |
| The model provider | Prompts are not kept by default except where a model needs 30 days; zero data retention is a contract (cache notes, READ, vendor claim) | Not a place you can delete from |

---

## What others do

| Who | What they built | What they chose | What went wrong or what they changed | Kind of evidence | Link and date |
|---|---|---|---|---|---|
| Anthropic engineering | Evals for its agents (Claude Code, Claude.ai web search), and notes from Bolt and Descript | Start with 20 to 50 tasks from real failures; code, model and human graders; repeated trials; read transcripts | A benchmark score of 42 percent was really 95 percent after grader bugs were fixed; misconfigured tasks hurt models for following instructions; a model got an unfair edge by reading leftover git history. Descript moved from manual grading to model graders with human calibration | VENDOR CLAIM, ONE ACCOUNT of its own work; READ through the small model | https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents , 2026-01-09 |
| Hamel Husain (consultant) | A three-level eval approach: unit tests, human and model eval with logged traces, then A/B tests | Binary good/bad labels; read traces; simple tools; check the judge against people | Says unsuccessful AI products share a lack of robust evaluation | ONE ACCOUNT; READ; older | https://hamel.dev/blog/posts/evals/ , 2024-03-29 |
| A lead engineer (one team), from the cache notes | A semantic cache with a daily sample check of regenerated answers | A daily check on a sample whose regenerated answer differs | A single threshold gave wrong hits | ONE ACCOUNT; second hand from the cache notes | https://venturebeat.com/orchestration/why-your-llm-bill-is-exploding-and-how-semantic-caching-can-cut-it-by-73 , 2026-01-12 |
| Vercel (data agent) and Dropbox (judge), from the first report on knowledge | A set of 5 test questions; a judge checked against people | 5 questions only; the first judge disagreed with people on 8 percent | Authors warn that 5 questions is little. I did not open the Dropbox source | ONE ACCOUNT, vendor self-test; second hand from the first report | `docs/research/reports/知识库调研.md` section 5.5 and table |
| Microsoft, page "GenAI gateway reference architecture using APIM" | Token limit and token metric per subscription, to Application Insights, for charge-back; masking of personal data; logs of prompts limited by size and lag | One gateway for many teams | Logs lag 30 seconds to 15 minutes; full prompt logging is limited by log size | VENDOR CLAIM; second hand from the platform note, section 7.3 (that note gives the title and the date, no address; I did not open it) | https://learn.microsoft.com/en-us/ai/playbook/technology-guidance/generative-ai/dev-starters/genai-gateway/reference-architectures/apim-based (address found by the main agent through a search, page not opened), date field 2026-01-14 as given in the platform note |
| Microsoft solution accelerator "AI hub gateway" | API Management, Foundry, Event Hubs, Cosmos DB, Log Analytics, Application Insights, Power BI dashboards for cost allocation | A full gateway with usage dashboards | Needs Owner, or Contributor plus User Access Administrator, on the subscription | VENDOR CLAIM; MIT; second hand from the platform note | https://github.com/Azure-Samples/ai-hub-gateway-solution-accelerator , no date seen |
| LiteLLM | A proxy with budgets for global, team, member, user and key; TPM and RPM limits | Postgres for spend; Redis across instances | Without a database, budgets fail open; per-model budgets are Enterprise; error codes differ by case | VENDOR CLAIM; READ docs | https://docs.litellm.ai/docs/proxy/users , no date |
| Anthropic Console | Workspaces with their own spend and rate limits, and cost grouped by workspace | A key per workspace | The tier spend cap pauses the whole organization with a 429 and no retry hint | VENDOR CLAIM; READ | https://platform.claude.com/docs/en/manage-claude/workspaces ; https://platform.claude.com/docs/en/api/rate-limits , no date |
| Microsoft Copilot Studio, from the cache notes | Themes of questions with answered share and sampled quality; a button that makes a test set of up to 100 questions from a theme | Needs 50 questions in 7 days | Preview; "triggered an answer" is not "answered" | VENDOR CLAIM; second hand | https://learn.microsoft.com/en-us/microsoft-copilot-studio/analytics-themes , 2026-08-25 |
| Langfuse (ClickHouse) | Open-source trace and eval platform | MIT except `ee`; six parts to self-host | Bought by ClickHouse in January 2026; the pages say MIT stays | VENDOR CLAIM; READ repo and SNIPPET news | https://github.com/langfuse/langfuse ; https://langfuse.com/blog/announcing-acquisition , 2026-01-16 |
| promptfoo (OpenAI) | Eval and red-team tool, MIT | Command line and build-system use | Bought by OpenAI, announced 2026-03-09; promises MIT stays. A tool owned by one model maker may become less neutral (INFERENCE) | VENDOR CLAIM; SNIPPET for the news | https://github.com/promptfoo/promptfoo ; https://openai.com/index/openai-to-acquire-promptfoo/ , 2026-03-09 |

I found no published account by a small team about running an internal assistant for hundreds of users that lists what they regret about traces, limits or backups. That is a gap (section "Not found").

---

## What must be requested

"Listed" names the earlier report and its section. "New" means not listed in the two earlier reports as far as I read. The deployment report (`docs/research/reports/Azure 部署调研.md`) lists a Log Analytics workspace in its section 6 (a line with "first 5 GB free, then $2.30 per GB", Contributor, "the organization may require a shared workspace") and Application Insights (in a later list, "same price as Log Analytics, not read"). I found those lines by search, not by reading the whole report. Who approves is INFERENCE for every row unless a page says it.

| Item | What it is, in plain words | Which approach needs it | When | Rough cost | Who usually approves (INFERENCE) | What cannot be changed after it is created | Listed or new |
|---|---|---|---|---|---|---|---|
| Log Analytics workspace | A store for logs that Container Apps and Application Insights write to | Every approach in these notes | First build | First 5 GB a month free, then $2.30 per GB ingested; 31 days of retention included, then $0.10 per GB per month (API rows and READ Learn, eastus, 2026-12-07) | Cloud platform team; the organization may want a shared workspace | Its region; the table plan can change per table | Listed (deployment report, section 6). New: the retention price, the table plans, the purge limits |
| Application Insights resource (workspace-based) | Tool that collects requests, errors and traces from code | Traces, alarms | First build or soon after | No charge of its own for ingestion; data is billed by the workspace (READ Learn). Data retention meter $0.10 per GB per month | Contributor on the resource group (deployment report) | The link to its workspace (check in the source) | Listed (deployment report, later list). New: price rows, the Microsoft OpenTelemetry Distro package |
| Connection string as a secret in the container app | The address and key for sending telemetry | Same | First build | 0 | App owner | Nothing | New |
| Permission to keep traces that may hold conversation text | A written yes from privacy or legal, with a stated life and readers | Any trace with content, any viewer with text | Before content capture is switched on | 0 | Privacy, legal, security | A promise to users is hard to take back | The cache notes list "approval to keep conversation text" for feedback; this one is for traces and is new in scope |
| Role to read content in logs, apart from the role to see counts | Two levels of access to the same logs | Reviewing answers | With the first viewer | 0 | Security; product owner | Nothing | New (the cache notes list a role to read transcripts; table-level read access in logs is the Azure form, named on the Learn page on personal data) |
| Data Purger role (or Log Analytics Contributor) | The right to purge personal data from logs | Deletion on request | Before the first deletion request | 0; a purge does not lower the bill | Security; cloud team | A purge is final and slow (30 days formal) | New |
| Alert rules and an action group | Rules that watch metrics or log queries and send mail, push or a webhook | Section 6.2 | Soon after first users | A few dollars a month: $0.50 to $3.00 per log-search rule by frequency, $0.05 to $0.30 per resource metric rule (API rows, check which meter applies) | Cloud team; someone must own the receiving mailbox or channel | Nothing | New |
| A named person or shared mailbox to receive alerts | A real receiver | Same | Before alerts are switched on | People's time | Product owner; team lead | Nothing | New |
| A budget in Cost Management | A monthly money limit with email alerts (does not stop spend) | Section 6.2 | First build | 0 | Contributor or Cost Management Contributor on the scope (READ Learn); finance may set the amount; new subscriptions may wait up to 48 hours | Alerts are evaluated daily; data is 8 to 24 hours late | New |
| Organization account in the Anthropic Console (not a personal account) | The account type that can create workspaces, set spend limits and make an Admin key | Cost per team at the provider; reports | First build or later | 0 for the account; usage billed | Procurement; the owner of the model contract | Depends on how the organization buys the model; not found. An individual account can set up an organization itself on the Organization settings page of the Console (added by the main agent from the page on the Usage and Cost API) | New (the cache notes list the key and a data retention contract) |
| Anthropic workspace for each team, with a key and limits | A fence at the provider for a team's money and rate | A workspace and a key for each team at the provider (section 4.4) | Later | 0 | An organization admin of the Console: only that role may create workspaces (checked by the main agent) | A key's value; workspaces can be archived, and archiving cannot be undone | New |
| Admin API key | Lets the application read usage and cost reports | Reconciling cost | Later | 0 | Console admin | Keep it as a secret; it has broad rights | New |
| Higher tier or limits at the provider | A request in the Console for more requests, tokens or spend | A large launch | Before a large launch | 0 | Console admin; the provider decides | Tiers move up with history | New |
| Zero data retention or data processing agreement with the provider | A contract that the provider keeps no chats | Any approach that sends chats to the model | If the organization asks | Not read | Privacy; legal; procurement | A new organization needs its own agreement (cache notes) | Listed in the cache notes (not the two earlier reports) |
| Azure API Management, v2 tier, with `llm-token-limit` and `llm-emit-token-metric` | A gateway that counts and limits tokens per key | A gateway that counts tokens (section 4.4) | Later; only if the organization wants one gateway | Basic v2 about $150 and Standard v2 about $700 a month (platform note, section 7.3, API rows) | Cloud and network admins; cost approval | The Anthropic shape needs a v2 tier; Basic v2 cannot reach a backend in a private network (azure note, section 4.1) | Listed in two notes. New: what the token policies count, their limits (5 dimensions, 100 values, silent discard), and that they need Application Insights integration |
| A test or staging environment | A second container app and database, or a revision, to run live tests of the model against | Section 1.5 | When tests need the whole product | A second small database and container; same model prices | Cloud team | Nothing | New |
| A model key and a budget for tests in the build system | A secret for the test run, and a spend limit for it | Tests that call the model, a judge | When live tests are added | Cents per run for 50 rows at Haiku 5.5 prices (INFERENCE); a stronger judge costs more | Repository admin; budget owner | Nothing | New |
| A model for the judge | Either the same provider with a second key, or a deployment on Foundry | Judge model | Later | Tokens only | Same as the model contract | Nothing | New |
| Foundry resource for hosted evaluations | The Azure resource where hosted evaluators run | Foundry evaluations (optional) | Later, only if chosen | Not read | Cloud team | Region and deployment type (INFERENCE) | New; related to the Foundry resource of the first report on knowledge |
| Compute and databases for a trace tool you host | Container apps or a cluster; Postgres; ClickHouse; Redis; blob storage | Langfuse (optional) | Later, only if chosen | Not read | Cloud team; security review for a new service | Choices of storage | New |
| Licence decision for Elastic License 2.0 | An answer from the owner on whether a source-available licence is acceptable | Arize Phoenix (optional) | Before use | 0 | The owner (`AGENTS.md`: ask about any licence other than MIT, Apache-2.0 or BSD) | Nothing | New |
| Azure SQL Database backup settings: retention 1 to 35 days, redundancy, optional long-term retention | The choices for restoring the database | Section 6.5 | At creation, review later | Backup up to the database size is free; extra is billed (READ) | Database owner; Azure Policy may force local or zone redundancy | Hyperscale: redundancy only at creation. Other tiers: changeable, future backups only | New (the deployment report notes "backup retention details" as not found) |
| Snapshots of the Azure Files share, or a backup vault for SMB shares | Point-in-time copies of the session files | Section 6.5 | Before users hold real conversations | Billed by changed data (READ); the price not read | Storage and cloud team | Snapshots go when the share is deleted; soft delete or a lock protects the share | New |
| Soft delete or a lock on the storage account | Protection against deleting the share | Same | First build | 0 | Cloud team | Nothing | New |
| A process for deletion on request | Who accepts a request, who runs which steps, how long | Section 6.6 | Before the first users | People's time | Privacy; product owner | Nothing | New |
| A load test | A planned test with simulated users against the one replica | Section 5.3 | Before the first group | A few dollars of model tokens | Product owner; may need warning to the cloud team | Nothing | New |
| Security review or red-team test before launch | A review some organizations demand | Not mine | Before launch | Not read | Security | | Researcher 10's part |

---

## What this means for this product

Options, cost of each, and what would change. I do not choose. Every item is INFERENCE built on the sources above.

### Quality

- Option 1: a file of 30 questions in the repository, run by hand, a person reads the failures. Cost: the owner's time to write rows. Backend: none for the file; a small script that sends the question through the same code as the chat and reads the session events. Frontend: none. Contract of the API: none. Database: none.
- Option 2: Option 1 plus a pytest-style run with a library (DeepEval or promptfoo, both open licences) and a judge. Cost: a library, a test key, cents per run; the judge must be checked against the owner's labels. `./scripts/check.sh` should not call a paid model, so this is a separate command (an `AGENTS.md` matter: the owner decides).
- Option 3: a hosted route (Foundry evaluations). Cost: a Foundry resource, a judge deployment, a tool-type limit (SNIPPET). Not suited to a product that runs tools in its own process.
- The evidence favors Option 1, then adding code checks on tool events, then a judge only when the number of rows grows (Anthropic and Hamel agree on starting small and reading transcripts).

### Traces, logs and cost

- Least set: Application Insights on the Log Analytics workspace that the deployment already creates, logs without text, the application's own `usage_record` table filled from `assistant.usage`, and the SDK's file exporter or OpenTelemetry endpoint tried once to see what it gives. Backend: an event handler in `agent.py`, a table, a connection string setting. Contract: a message id in the stream (the cache notes already need it). Database: `usage_record`. Frontend: none for traces; a usage page only if wanted.
- Option with a trace viewer (Langfuse): adds six parts to host, or a hosted service. Cost: time and a new service to approve. Gain: a place to read traces and score them. For one small team the cache notes and Hamel say reading is the point; a table plus SQL queries may be enough for an owner who knows SQL well.
- Do not switch on content capture before the written approval exists.

### Limits and money

- Option A (own table and check): the backend checks before each turn; the contract needs a typed "limit reached" error; the frontend shows it; the database holds limits per team and per user. Option B adds workspaces and keys per team at the provider. Option C adds a gateway.
- The price step at 100,000 tokens must be in the cost code from day one, with two price sets in configuration.
- Set a monthly spend limit at the provider below the tier cap, so that a bug cannot reach the cap (the cap pauses everything, the own limit returns a different error).

### Running

- Add a shallow liveness and a deeper readiness endpoint; three alert rules (restarts, error share, daily money); one budget; a settings table for switching features off; snapshots of the share on a schedule; keep the default 7 days of database restore or raise it; a written deletion procedure.
- What would change in `docs/architecture.md`: a monitoring part (Application Insights), a usage table, a settings table, and the backup of the share.

---

## What can only be learned by trying

- Added by the main agent: whether `input_tokens` in the `assistant.usage` event of the pinned SDK already includes the cache read and cache write tokens. The cost formula depends on it. One real call answers it.
- Added by the main agent: whether the runtime shortens a long conversation by itself with the product's settings, and what those extra model calls cost, since the usage event does not show them.
- Whether the SDK's telemetry output works in the mode "empty", what its default for content is, and whether the spans carry token counts, tool names and times.
- Whether `assistant.usage` gives cache read and write tokens with the product's provider, and whether a tool loop gives one event per model call.
- How big a trace really is, with and without content, so that the cost of Application Insights is a number and not a guess.
- Whether API Management on a v2 tier counts a streamed answer from the SDK's runtime close enough to the real usage, and whether the SDK accepts a gateway address (the earlier notes also flag this).
- Where the product breaks when many users send messages at once on one replica: memory, first-token time, errors.
- How the runtime reacts to a 429 from the provider and to a spend-cap 429, and what the user sees.
- Whether a restore of the share from a snapshot gives back a working conversation.
- How often a judge model disagrees with the owner on this product's questions.
- How much time the owner spends reading failures each week.

---

## Not found or not verified

Most important first.

1. No account by a small team that runs an internal assistant for hundreds of users and says what it regrets about evals, traces, limits or backups. The accounts I found are from vendors (Anthropic), a consultant (Hamel, 2024) and one team on caches (VentureBeat).
2. Whether the Copilot SDK's OpenTelemetry output works in the mode "empty", what it holds, and its default for content capture. The runtime is a binary; I read only the Python option types. (Settled in part by the main agent, see the Method note: the Python code does not turn it off in that mode, and the main-branch page says that content is opt-in. What the runtime sends still needs a trial.)
3. The maturity of the OpenTelemetry GenAI conventions: the repository page gave no level and no release; "Development" comes from a search summary, not from the specification.
4. Whether Langfuse or Phoenix take the OTLP output of the SDK; what Phoenix needs to run; Langfuse's Azure guide; Langfuse prices. Not read.
5. The licence of the LiteLLM core (settled by the main agent: MIT outside the enterprise folder), whether its budget follows the price step at 100,000 tokens, and whether it passes through the Anthropic shape for this SDK.
6. Whether API Management's token policies work with Claude on Foundry; how they count cache reads; how they behave on a streamed answer in practice (the page says they estimate).
7. Prices not read: Azure Files snapshots and backup vault, API Management on the exact tier for the owner, Foundry resources and evaluations, Langfuse hosting, Anthropic's Usage and Cost Analytics API (not opened). The price list of Azure Monitor was cut at 100,000 of 124,689 characters; I did not read the rest.
8. MLflow, Foundry tracing, LangSmith: not read. The Foundry evaluator facts are from a search summary and an April 2025 post (older).
9. Judge-bias numbers: I did not open any of the papers; the summaries are from a search result. The 2026 paper arXiv 2604.23178 was in the results; I did not read it.
10. How the provider's spend caps and tiers apply to an organization that buys through another route (Foundry, a reseller). The rate-limits page covers the Claude Console, with notes on Claude Platform on AWS and Google Cloud.
11. The free serverless Azure SQL Database: whether its backup retention is the same as the page's default of 7 days.
12. Whether the product's Azure Files share is SMB or NFS (decides whether Azure Backup can be used). Settled by the main agent: SMB.
13. The default sampling of the Python Application Insights distro; the sizes of a trace per answer (all my sizes are guesses).
14. Dates: the Anthropic rate-limits, workspaces and usage pages show no date; several GitHub pages show no release date.
15. The legal side of keeping and deleting conversations (notice, basis, period). Not researched here; the cache notes (section 6) say the same and ask the organization's privacy people.
16. The Anthropic engineering post and every Learn page were passed through a small model, so details such as the exact tier numbers and the figures "42 to 95 percent" should be checked in the source.
17. The address of the Microsoft page "GenAI gateway reference architecture using APIM": the platform note gives its title and date but no address, and I did not search for it. Found by the main agent, see the Method note.

---

## Sources

All accessed 2026-12-07. "Date" is the date the page itself shows; "no date" means none was visible to my tool. READ pages were passed through a small model.

| Page | Date | Status |
|---|---|---|
| https://prices.azure.com/api/retail/prices?$filter=serviceName eq 'Log Analytics' and armRegionName eq 'eastus' | queried 2026-12-07, region eastus | READ |
| https://prices.azure.com/api/retail/prices?$filter=serviceName eq 'Application Insights' and armRegionName eq 'eastus' | queried 2026-12-07, region eastus | READ |
| https://prices.azure.com/api/retail/prices?$filter=serviceName eq 'Azure Monitor' and armRegionName eq 'eastus' | queried 2026-12-07, region eastus; first 100,000 of 124,689 characters | READ (part) |
| https://learn.microsoft.com/en-us/azure/api-management/llm-token-limit-policy | updated 2026-06-26 | READ |
| https://learn.microsoft.com/en-us/azure/api-management/llm-emit-token-metric-policy | ms.date 2026-09-15, updated 2026-09-17 | READ |
| https://learn.microsoft.com/en-us/azure/azure-monitor/logs/cost-logs | ms.date 2026-09-02, updated 2026-09-21 | READ |
| https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-enable?tabs=python | updated 2026-10-09 | READ |
| https://learn.microsoft.com/en-us/azure/azure-monitor/logs/personal-data-mgmt | updated 2026-09-21 | READ |
| https://learn.microsoft.com/en-us/azure/container-apps/health-probes | ms.date 2025-11-06, updated 2026-03-25 | READ |
| https://learn.microsoft.com/en-us/azure/azure-sql/database/automated-backups-overview?view=azuresql | updated 2026-11-10 | READ |
| https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets | ms.date 2025-06-26, updated 2026-11-18 | READ |
| https://learn.microsoft.com/en-us/azure/storage/files/storage-snapshots-files | ms.date 2026-10-26, updated 2026-11-26 | READ |
| https://platform.claude.com/docs/en/api/rate-limits | no date (examples inside show 2026 dates) | READ |
| https://platform.claude.com/docs/en/manage-claude/workspaces | no date | READ (part) |
| https://platform.claude.com/docs/en/manage-claude/usage-cost-api | no date | READ |
| https://platform.claude.com/docs/en/about-claude/pricing | read by the main agent 2026-12-07; given in the brief | Not opened by me |
| https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents | 2026-01-09 (as given by the tool) | READ (small-model summary) |
| https://hamel.dev/blog/posts/evals/ | 2024-03-29 (older) | READ |
| https://opentelemetry.io/docs/specs/semconv/gen-ai/ and .../gen-ai-spans/ | no date; pages say the conventions moved | READ (notice only) |
| https://github.com/open-telemetry/semantic-conventions-genai | 2026 copyright; no release | READ |
| https://github.com/langfuse/langfuse | no date; no release shown | READ |
| https://langfuse.com/self-hosting | no date; labelled version v4 | READ |
| https://langfuse.com/blog/announcing-acquisition (and the ClickHouse and Orrick pages in the same search) | 2026-01-16 | SNIPPET |
| https://github.com/Arize-ai/phoenix | no date; no release shown | READ |
| https://github.com/promptfoo/promptfoo | no date; no release shown | READ |
| https://openai.com/index/openai-to-acquire-promptfoo/ | 2026-03-09 | SNIPPET |
| https://github.com/BerriAI/litellm | no date; v1.105.0 only in a link | READ |
| https://docs.litellm.ai/docs/proxy/users | no date | READ |
| https://github.com/UKGovernmentBEIS/inspect_ai | no date; no release shown | READ |
| https://github.com/confident-ai/deepeval | no date; no release shown | READ |
| https://github.com/explodinggradients/ragas | no date; no release shown | READ |
| https://arxiv.org/pdf/2306.05685 ; https://arxiv.org/pdf/2410.21819 ; https://arxiv.org/pdf/2406.07791v3 ; https://arxiv.org/pdf/2604.23178 | not shown in the search result | SNIPPET |
| https://learn.microsoft.com/azure/foundry/concepts/evaluation-evaluators/agent-evaluators ; https://devblogs.microsoft.com/foundry/evaluation-metrics-azure-ai-foundry/ | no date; April 2025 for the second (older) | SNIPPET |
| Results on content capture of OpenTelemetry (docs.nvidia.com NeMo Guardrails content-capture page; a dev.to guide; opentelemetry-python-contrib util page) | not shown | SNIPPET |
| Pages used second hand through earlier notes (APIM gateway pages, semantic cache pages, Copilot Studio themes, VentureBeat 2026-01-12, issue 2889 of the SDK) | as in those notes | Not opened by me |

Files of the repository used: `AGENTS.md`; `docs/research/reports/知识库调研.md`; `docs/research/reports/Azure 部署调研.md`; `docs/research/research_notes/知识库第二轮调研/cache_feedback_and_learning.md`; `.../sdk_2_0_1_from_its_source.md`; `.../azure_for_knowledge_data_and_cache.md`; `docs/research/research_notes/平台功能调研/internal_platforms_of_organizations.md`; `docs/research/research_notes/第一版 PoC 技术调研/copilot_sdk_multi_user.md`; the installed package `backend/.venv/lib/python3.13/site-packages/copilot/` (`client.py` lines 612 to 700, `_telemetry.py`, `_generated/session_events.py` retry fields).
