# Running a fixed set of questions and scoring the answers: mature options

Researcher note. Written 2026-12-21 (US Eastern Time). Access date of every web page and API answer: 2026-12-21, unless a row says otherwise.

## Method note

- Tools: a fetch tool, a web search tool, and file reading in this repository. Nothing was run. No dataset file (zip, jsonl, parquet) was downloaded. No code was installed.
- The fetch tool passes each page through a small summarising model. So wording and numbers can be slightly off. I give no quote as exact. A number that matters is marked "check in the source".
- READ = I fetched the page or file (through the summariser). SNIPPET = I saw only a search result summary. INFERENCE = my own reasoning or arithmetic. API = a reply from the public GitHub, Hugging Face or PyPI interface.
- Kind of evidence: MEASURED (a paper's or a person's own numbers), VENDOR CLAIM, ONE ACCOUNT.
- Plain words. A "judge" is a second model that grades answers. A "gold answer" is the expected answer of a question. A "fact" is one short statement that a right answer must hold. "Document recall" is the share of the needed documents that the system found. A "solver" (Inspect's word) is the part that produces the answer. A "scorer" grades it.
- I could not read the text of the paper PDFs. I used the HTML versions of arXiv papers where they exist.
- Text on pages that speaks to an AI model: none seen. Nothing was followed.

## Summary

1. The dataset's own scoring (Part 1) is a set of two scripts. They need the dataset authors' repository cloned at the tag, an LLM key, and a file of answers. They work with Anthropic (`LLM_PROVIDER=anthropic`). One question costs about 1 + F paid calls, where F is the number of "answer facts" (F is not known yet). The calls use the "main" model, `claude-sonnet-4-6` by default, not the cheap one. A "correction" flow can rewrite the gold answer and gold documents. No switch turns it off. Avoid it by sending no document ids in the answers file (INFERENCE, not tried).
2. No source measured how well the dataset's judge agrees with people. The paper, the benchmark page and the dataset card say nothing on it. A later paper (BM25 Wins at Scale) measured judge-to-judge agreement: 96.2%.
3. Of the general frameworks, Inspect (MIT, UK AI Security Institute) fits best. It runs a custom Python function as the system under test, keeps logs with tokens and time, has a viewer, can re-score a saved log, and can use an Anthropic model as judge. Next best: promptfoo (MIT, now owned by OpenAI).
4. Published work (CRAG, FRAMES, TREC nuggets) scores with a gold answer and a judge model, and checks the judge against people on a sample. The dataset here has no such check. With no person in the loop, the project can only measure judge-to-judge agreement and known-answer controls (INFERENCE).
5. To fetch data: the GitHub release assets already carry a SHA-256 digest each (API). `pooch` (BSD-3-Clause) checks a hash and raises an error on a mismatch. Python's standard `zipfile` strips `..` and absolute paths, and has no size limit. The Hugging Face copy is one 1.41 GB parquet file with no per-source slices, so the release zips fit a partial download better.
6. Recommended: Inspect for the run and the log, the dataset's questions read by Inspect's loader, Inspect's built-in graders for correctness and per-fact coverage, a few lines of code for document recall, and `pooch` for the download. Cost of one scoring run of 40 questions with Claude Haiku 5.5 as judge: about 3 cents (estimate).

---

## Part 1. The dataset's own scoring

Sources, all at tag `v1.0.0` of `onyx-dot-app/EnterpriseRAG-Bench` (release of 2026-03-29, API) unless noted. READ through raw.githubusercontent.com: `methodology.md`, `quickstart.md`, `answer_evaluation/README.md`, `src/scripts/answer_evaluation/metrics_based_eval.py`, `comparative_eval.py`, `src/utils/eval_utils.py`, `src/utils/questions.py`, `src/llm/factory.py`, `src/llm/anthropic_llm.py`, `src/llm/tracing.py`, `src/prompts/answer_evaluation.py`, `requirements.txt`, `pyproject.toml`, `src/scripts/answer_generation/README.md`, `README.md`. Not read: `document_index.py`, `file_io.py`, `json_extraction.py`, and the bodies of `extract_answer_facts` and `extract_anti_hallucination_facts` (they are in `questions.py`; I saw their return types only). The `src/scripts/answer_evaluation/README.md` named in the brief returned 404. The README that exists is `answer_evaluation/README.md` at the repository root. Kind of evidence: code and documentation of the dataset's authors (VENDOR CLAIM about their own tool; the code itself is what it is).

### 1.1 The metrics (READ, `methodology.md`)

- Correctness: a judge decides yes or no whether the candidate answer agrees with the gold answer. It forgives style and extra detail. Numbers in both answers must match. The judge does not see the facts.
- Completeness: the share of gold `answer_facts` that the answer supports. One judge call per fact.
- Document recall: the share of expected documents in the answer's document list. Invalid extra documents: a count of the other documents. Both only for questions that have expected documents.
- The headline score on the Hugging Face card: the mean over questions of correctness times completeness (READ, dataset card). The judge named there: GPT-5.4 with medium reasoning (READ, dataset card; and arXiv 2605.05253 v2, section 6.1: "All systems use GPT-5.4 ... for answer generation and answer evaluation").

### 1.2 Paid model calls for one question (READ, `metrics_based_eval.py`, `eval_utils.py`)

| Step | Calls | Whole documents sent? | When |
|---|---|---|---|
| Strip citations from the answer | 1 (up to 3 tries on an exception) | No, the answer only | Always, unless `--skip-citation-stripping` |
| Correctness against the gold answer (`evaluate_answer_correctness`) | 1 (up to 3 tries on an exception or bad JSON) | No: question, gold answer, candidate answer | When the question has a gold answer |
| One fact check per gold fact (`validate_single_fact`) | F | No: answer and one statement | Always |
| Document consensus (`evaluate_documents_with_consensus`) | Up to 3 runs; stops early if a run confirms the gold set | Yes. Gold and candidate documents go in as indented JSON, no truncation in the code | Only if the answer has document ids, the question has expected ids, and the two sets differ |
| Regenerate the gold answer (`update_gold_answer`) | 1 | Yes. Title and full content of every valid document | Only if the document consensus changed the set |
| Re-extract facts and the "anti-hallucination" facts | 2 (INFERENCE: both use a model, by the return types in `questions.py`) | The new gold answer | Same condition |

- Model: every call goes through `get_llm(tools=None, quiet=True)`. No call in the files I read asks for the "cheap" model. So the scoring uses the main model, set by `LLM_MODEL_NAME`. (`get_cheap_llm` exists in `factory.py`; I saw no use of it in the evaluation path. Not verified for the helper functions I did not read.)
- With no correction, one question costs 1 (correctness) + F (facts) + 1 (citations, skippable) calls. Prompts are small: about 1,000 tokens in for the correctness call and about 800 for a fact call (INFERENCE, from the prompt text and typical answer length).
- With a correction, one question can cost 3 consensus calls with the full text of the gold and candidate documents, plus up to 3 more calls. The average document is about 1,175 tokens (the BM25 paper's figure used in the earlier report). So a question with 10 documents can send 15,000 or more tokens in each of 4 calls (INFERENCE).
- The prompts (READ, `src/prompts/answer_evaluation.py`): the correctness prompt asks for a JSON with `aligned` (`yes` or `no`) and a one-sentence `reason`. It says a number in both answers must match, and missing something critical makes the answer misaligned. The fact prompt asks for `yes` or `no`. The document prompt says to be strict and that gold documents are rarely invalid.

### 1.3 Environment variables and the Anthropic provider (READ, `quickstart.md`, `factory.py`, `anthropic_llm.py`)

| Variable | Default | Note |
|---|---|---|
| `LLM_PROVIDER` | `openai` | `openai` or `anthropic`. Anthropic works for the scripts. |
| `LLM_API_KEY` | none | Required. |
| `LLM_MODEL_NAME` | `gpt-5.2` (OpenAI), `claude-sonnet-4-6` (Anthropic) | The main model. The evaluation uses this one. |
| `CHEAP_LLM_MODEL_NAME` | `gpt-5-mini`, `claude-haiku-4-5` | Read in the Anthropic module and not used there. |
| `BRAINTRUST_API_KEY`, `BRAINTRUST_PROJECT` | none | Optional tracing to a hosted service. It starts only if both are set, and only after the code calls `init_tracing()`. Off by default. |

- The default `reasoning_level` is "medium". For an Anthropic model whose name contains `claude-sonnet-4`, `claude-haiku-4`, `claude-opus-4` or `claude-3-7`, that turns on thinking with a 5,000-token budget, sets `max_tokens` to 64,000, and forces `temperature` to 1. For other names it sets none of these (INFERENCE from the code summary). So the default judge `claude-sonnet-4-6` may think on every call, and a name like `claude-haiku-5-5` would not.
- Risk, not verified: the code is from March 2026. Inspect's provider page says the Anthropic API now rejects `temperature`, `top_p` and `top_k` "as of version 2026-10-21" (READ, inspect.aisi.org.uk/providers.html; I could not tell for which models). If `anthropic_llm.py` sends `temperature` in the no-thinking path, a call to a new model may fail. This needs one cheap trial call before any run.
- The `answer_evaluation/README.md` says only "export the env variables for your chosen LLM". The names are in `quickstart.md`.

### 1.4 The "correction" flow (READ, `methodology.md`, `metrics_based_eval.py`)

- What it does: three judges label each gold and candidate document valid or invalid. A majority decides. If the set changes, the script regenerates the gold answer and the facts, and keeps the old anti-hallucination facts.
- Can it be switched off? The command line has no such flag. Its options are: `--answers-file`, `--questions-file`, `--updated-questions-file`, `--results-file`, `--uuid-index-cache-file`, `--parallelism`, `--question-id`, `--skip-citation-stripping`.
- It does not run if the answer has no document ids, or the ids equal the gold set exactly (READ, the script summary: "runs only when the answer has document ids, the question has expected doc ids, and the sets differ"). INFERENCE: an answers file with `answer` only avoids it. Then the script gives no document recall, and recall must come from other code. Not tried.
- What it writes: a new file `--updated-questions-file` (default `answer_evaluation/questions_updated.jsonl`) with the changed `expected_doc_ids`, `gold_answer` and `answer_facts`, and a `corrected` flag. The input questions file is not named as an output. The results file records which questions were corrected.
- Two traps for a repeatable run (READ): (1) an earlier updated questions file is loaded on the next run, so one run's corrections reach the next run unless the path is new each time; (2) the script resumes from an existing results file and asks "yes or no" on the keyboard when everything is done or when a document id is missing from its index, which blocks a run with no person.
- The paper (arXiv 2605.05253 v2, section 5.3) describes three labels (required, valid, invalid), while the code at `v1.0.0` has two. So paper and code differ (READ both; check in the source).

### 1.5 A chosen subset, and a system that holds part of the documents

- Subset: `--questions-file` takes any questions file, so a file of 30 to 50 lines works (INFERENCE from the option; not tried). Rows of the answers file whose id is not in the questions file are dropped (READ). `--question-id` runs one question.
- Document recall is `|answer ∩ expected| / |expected| × 100` over the ids the answers file lists (READ). The script does not know what the system under test holds. If the system holds only part of the documents, any gold document outside that part counts as missed. So the chosen questions must have all their gold documents in the held part (INFERENCE). The average skips questions with no expected documents.
- If the script must load a document that is not in its local copy, it raises `MissingDocumentIdsError` and offers to rebuild its index with a keyboard question (READ, `eval_utils.py`). This only matters when the correction runs.

### 1.6 Fields of a question (READ, `questions.py`, `methodology.md`, dataset card)

| Field | Meaning |
|---|---|
| `question_id` | `qst_N` |
| `question_type` | One of ten categories |
| `source_types` | Kinds of source involved (not used in scoring) |
| `question` | The text |
| `expected_doc_ids` | Gold document ids, prefixed `dsid_` |
| `gold_answer` | The expected answer |
| `answer_facts` | A list of short statements. Negative "guard" facts are mixed in or kept apart: not clear from the code |

- The Hugging Face card lists the same fields for 500 question rows. Answer file format for a system under test: one JSON line with `question_id`, `answer`, `document_ids` (READ, `answer_evaluation/README.md`).
- Count mismatch to resolve: the GitHub README gives Basic 200 and Semantic 100. The Hugging Face card gives Basic 175 and Semantic 125 (READ, dataset card). Cause unknown.
- The release also has `extra_questions.jsonl` (57,726 bytes, API), probably the 100 questions that need metadata (INFERENCE from the README; schema not read).

### 1.7 Dependencies (READ, `requirements.txt`, `pyproject.toml`)

- Core: `pydantic[email]`, `openai`, `qdrant-client`, `tiktoken`, `anthropic`, `pyyaml`, `python-dotenv`. Optional: `braintrust`. Dev: black, mypy, pre-commit. Python 3.10 target.
- The repository is not a package. There is no installable release on PyPI that I found. The scripts run as `python -m src.scripts...` inside a clone. So the project would clone it at the tag into a folder git ignores, or copy files (MIT allows it with the notice; `docs/sources.md` must record it).
- Weight: moderate. The vector-search client and the OpenAI client come along although scoring does not need them (INFERENCE).

### 1.8 Did the authors check the judge against people?

| Source | What it says | Status |
|---|---|---|
| Paper, arXiv 2605.05253 v2, 2026-05-19 (HTML) | No agreement figure, no kappa, no sample size. "Individual LLM judgments exhibit variance." Labels are "revisable hypotheses". The number of corrected gold labels is not given. Human work is called "ongoing human curation". Table 6: BM25 correctness 68.8, vector 51.4, bash agent 60.6 | READ, MEASURED by the authors |
| Benchmark page onyx.app/enterpriserag-bench | No judge named. No agreement check. Leaderboard of averages (OpenClaw 68.2, OpenAI File Search 61.0 and so on). MIT | READ, VENDOR CLAIM |
| Dataset card on Hugging Face | Judge GPT-5.4 medium. No agreement check | READ |
| BM25 Wins at Scale, arXiv 2607.26497 v3, 2026-07-31 | Uses the official protocol (aligned answer gives the completeness score, else 0). Does not name its judge. Reports no agreement with people. A second "official" judge agreed with the first on 96.2% of the alignment verdicts (94.4 to 98.0% per cell). A simpler binary protocol gave correctness 2.60 points lower on average | READ (HTML), MEASURED by academic authors |

So: no judge-to-people figure exists for this dataset's scoring in any source I read.

---

## Part 2. General frameworks

Facts read on 2026-12-21. Stars and dates are from the GitHub API (API). "Python function" means the system under test can be our agent function in one process. Evidence for tool and token recording comes from the pages named.

### 2.1 Comparison table

| | Inspect | promptfoo | DeepEval | Ragas | Pydantic Evals | MLflow GenAI | autoevals | Phoenix evals |
|---|---|---|---|---|---|---|---|---|
| License | MIT | MIT | Apache-2.0 | Apache-2.0 | MIT | Apache-2.0 | MIT | Elastic License 2.0 (not on the owner's list) |
| Latest release (API) | 0.3.298, 2026-12-16 | 0.128.0, 2026-12-13 | GitHub tag 4.2.4, 2026-09-22; PyPI shows 4.3.7 | v0.4.4, 2026-11-14 | `pydantic-evals` 2.83.0 on PyPI (date not seen); repo pushed 2026-12-21 | v3.19.0, 2026-12-21 | py-0.6.2, 2026-12-13 | `arize-phoenix-evals` 5.1.2 on PyPI |
| Stars | 3,601 | 28,700 | 20,380 | 16,657 | 21,856 (whole pydantic-ai repo) | 29,322 | 1,102 | 12,754 (Phoenix repo) |
| Maintainer | UK AI Security Institute (UKGovernmentBEIS) | promptfoo; OpenAI announced it would buy it on 2026-03-09 (SNIPPET) | Confident AI | Vibrant Labs (repo moved from explodinggradients) | Pydantic | Databricks and the MLflow community | Braintrust | Arize AI |
| Our agent as a Python function | Yes: a custom solver is "arbitrary Python code" (READ). Setting the output from external code is not shown on the page I read | Yes: a Python provider, `call_api(prompt, options, context)`, in worker processes (READ) | Yes, by hand: you call the function, build an `LLMTestCase`, then evaluate (INFERENCE) | Yes, by hand, same as DeepEval (INFERENCE) | Yes: the task is any function; examples are `async` (READ) | Yes: `predict_fn` is a plain function (READ) | Not a harness. A scorer library | Not read |
| HTTP endpoint | Not read for a plain endpoint (the bridge routes model calls of OpenAI, Anthropic, Google SDKs) | Yes: an HTTP provider (INFERENCE, known feature; page not read) | By hand | By hand | By hand | By hand | n/a | n/a |
| Records tool calls, tokens, time per question | Time and tokens: yes for model calls that go through Inspect. Our SDK's calls do not, so we would write tool calls, tokens and documents into the sample's metadata (INFERENCE). Tool events and `total_tokens`, `working_time` columns exist for its own tools (READ) | Return value can hold `tokenUsage`, `cost`, `latencyMs`, `metadata`. No structured tool-call field (READ). The `trajectory:*` assertions need trace spans | `LLMTestCase` can carry `tools_called`. `ToolCorrectnessMetric` core score is deterministic (READ) | `ToolCallAccuracy` metric exists (READ, name only) | `increment_eval_metric`, `set_eval_attribute` inside the task. Token counts are automatic only with Pydantic AI and Logfire (READ). `HasMatchingSpan` needs OpenTelemetry (READ) | Traces optional; scorers read them (READ, short) | No | No |
| Exact or contains | `includes`, `match`, `exact`, `pattern`, `f1` (READ) | `equals`, `contains`, `contains-all`, `regex`, many more (READ) | Not read in detail | `ExactMatch`, `StringPresence`, string similarity (READ) | `Equals`, `Contains` (READ) | Not read | `ExactMatch`, `Levenshtein` (READ) | Not read |
| Model-graded against a gold answer | `model_graded_qa` (gold answer as `target`), one request per grader, grader role selectable (READ) | `factuality` (five classes A to E, pass for A, B, C, E), `llm-rubric`, `model-graded-closedqa` (READ) | `GEval` and others (names only) | `FactualCorrectness`: splits both texts into claims, then precision, recall, F1 (READ) | `LLMJudge` with a rubric, default model `openai:gpt-5.2`, setting changes it (READ) | `Correctness` built-in judge (READ, one line) | `Factuality`, `ClosedQA`, `AnswerCorrectness` (READ) | Not read |
| Coverage of a list of facts | `model_graded_fact` once per fact in a small custom scorer (INFERENCE) | `contains-all` for exact strings; `llm-rubric` per fact (INFERENCE) | `ContextualRecall` is the other direction (answer facts vs context) | `FactualCorrectness` recall mode is close (READ) | `StructuredJudge` takes several yes/no questions in one request (READ) | `Correctness` with expected facts (INFERENCE from name; not read) | `ListContains` (semantic) (READ) | Not read |
| Retrieval recall by document id | Custom scorer, set arithmetic (INFERENCE) | `python` assertion (INFERENCE) | Every retrieval metric is model-based (READ) | `ContextRecall` is model-based (READ) | Custom evaluator | Custom scorer | `ContextRecall`, model-based | n/a |
| Anthropic model as judge, our key | Yes: `anthropic/<model>`, `ANTHROPIC_API_KEY`, `--model-role grader=...` (READ) | Yes: set `provider` under `defaultTest.options` (READ, example `anthropic:claude-sonnet-5`) | Yes: `AnthropicModel`, `ANTHROPIC_API_KEY` (READ) | Listed as direct provider; no Anthropic example on the page I read (READ) | Probably (pydantic-ai supports it); not shown on the page (INFERENCE) | Not read (page returned 403) | Default route is Braintrust's gateway with a Braintrust key. Direct Anthropic not documented (READ) | Not read |
| How a run is stored | `.eval` log files in `./logs` (about 1/8 of JSON size), local. S3, Azure Blob and Hugging Face storage are options (READ) | Not read in detail | Not stored locally by default unless you log in to Confident AI (INFERENCE from README text in the earlier note) | Not stored | In memory; a report can be serialised (READ) | MLflow server and UI, each run a "run" (READ) | Not stored | Sent to the Phoenix server (READ) |
| Compare two runs | `inspect view`; `evals_df`/`samples_df`; no built-in compare function, join on dataset id and epoch (READ page; the join is INFERENCE) | Web UI side by side (INFERENCE; page not read) | Needs the hosted service (INFERENCE) | No | `report.experiment_metadata`; comparison in Logfire (hosted) (READ) | UI "Comparing evaluation runs" (page linked, not read) | No | UI |
| Re-score without re-running the agent | Yes: `--no-score`, then `inspect score` (READ) | Not read | No | No | Not read | Not read | n/a | n/a |
| Resume a failed run | Yes: `inspect eval-retry` reuses finished samples (READ) | Not read | Not read | No | No | No | n/a | n/a |
| Own command, outside the test suite | Yes: `inspect eval file.py` (READ) | Yes: `promptfoo eval` (READ) | Yes, `deepeval test run`, or a script (INFERENCE) | A script | A script | A script plus a server | A script | A script |
| What leaves the machine by default | No telemetry setting found in the options page; a search found none (absence not proven). Model calls go to the provider. Logs stay local | Telemetry on: an event for each command and each assertion type, package version, CI flag. Not prompts, outputs, test cases or keys (READ). Off with `PROMPTFOO_DISABLE_TELEMETRY=1`. Update check off with `PROMPTFOO_DISABLE_UPDATE=1` | PostHog: event names, metric names, notebook flag, storage backend name, anonymous id, public IP (READ). Off with `DEEPEVAL_TELEMETRY_OPT_OUT=1` | Anonymous usage data (SNIPPET). Off with `RAGAS_DO_NOT_TRACK=true` | Nothing by default; Logfire is optional (READ) | Anonymous usage metadata; off with `MLFLOW_DISABLE_TELEMETRY=true` or `DO_NOT_TRACK=true` (SNIPPET; the start version differs between sources: 3.2.0 or 3.7.0) | Not stated. Default judge route goes through Braintrust's gateway | Results go to the Phoenix server |
| Weight | 40 core dependencies (boto3, fastapi, textual, s3fs and others). Python 3.11 or later (READ, PyPI) | A Node.js tool. The repository already has a Node frontend | 36 dependencies (posthog, grpcio, pytest plugins and others) (READ, PyPI) | 21 core dependencies, including langchain and openai (READ, PyPI) | 9 dependencies, plus `pydantic-ai-slim` (READ, PyPI) | Large | Small | 9 core dependencies (READ, PyPI) |

Evidence kind for the whole table: VENDOR CLAIM (the documentation of each tool) except the star counts, dates and licenses (API, MEASURED facts about the repositories). The PyPI dependency counts are from the package data (API).

### 2.2 Not fit, with the reason

- Azure `azure-ai-evaluation` 1.18.12, MIT (READ, PyPI): AI-assisted evaluators need Azure OpenAI or a Foundry project. No Anthropic judge is named. Not fit.
- LangSmith: SDK MIT (1,089 stars, last push 2026-10-16, API). The quickstart needs `LANGSMITH_API_KEY`, stores data and results in LangSmith (READ). Our questions and answers would leave the machine. Not fit for a run with nothing hosted.
- Langfuse: SDK MIT (531 stars for `langfuse-python`, API). `run_experiment` sends data to a Langfuse server and compares in its UI (READ). A self-hosted server has six parts (earlier note). Not fit for a minimal setup.
- Arize Phoenix: the repository `LICENSE` is Elastic License 2.0 (READ), and the evals package on PyPI says `Elastic-2.0` (API). The owner's rule says to ask. I did not read how the evals package runs, so I do not recommend it. The question to the owner is only needed if it becomes a candidate.
- OpenAI Evals: `LICENSE.md` is MIT with listed datasets under their own licenses (READ). The GitHub API says no license (NOASSERTION). Last push 2026-04-14. The README sends users to the OpenAI dashboard, takes no custom code evals, and shows only OpenAI setup (READ). Not fit.
- TruLens: MIT (API), 3,730 stars, last push 2026-12-18, maintained by Snowflake. Feedback functions, an `@instrument` decorator, Anthropic listed as a judge, traces to SQLite or other stores (READ, front page only). I did not read how a fixed question set is run or compared. Possible, not compared in depth.

### 2.3 Criticism and failure reports found

- Judges are noisy: "Rating Roulette" (arXiv 2510.27106) reports low consistency of judge scores across runs (SNIPPET, MEASURED by its authors). Another search summary says lower temperature helped GPT-4o and Gemini and had limited effect for Anthropic models (SNIPPET). Inspect's `model_graded_qa` gives `NaN` ("unscored") when no grade can be read, and it does not retry (READ).
- Inspect falls back to the model under test as grader when no grader is set (READ). `ModelRole("grader", required=True)` stops that.
- A blog test (ONE ACCOUNT, SNIPPET) gave the same fabricated answer to Ragas and DeepEval. Ragas faithfulness caught 5 of 6 cases and DeepEval's caught 0, because the two ask different questions ("every claim supported" or "no claim contradicts"). So the metric definition matters more than the framework name.
- promptfoo: analysts say a tool owned by a model maker may look less neutral (SNIPPET, opinion). I found no bug or licence report after the OpenAI deal.
- DeepEval: the GitHub "latest release" tag (4.2.4, 2026-09-22) is behind PyPI (4.3.7). Check which one counts before pinning.
- I found no failure report for Inspect's use as a harness with a non-Inspect agent. The page on the bridge says tools that the external agent runs itself "appear only in the model calls" (READ). It does not mention the Copilot SDK.

---

## Part 3. How published work scores answers

| Work (date) | What the answer is graded against | Judge | Judge checked against people? (MEASURED by the authors) | Status |
|---|---|---|---|---|
| EnterpriseRAG-Bench, arXiv 2605.05253 (2026-05-19) | Gold answer and a list of facts; document recall | GPT-5.4, medium reasoning, which also generated the answers | No figure | READ |
| BM25 Wins at Scale, arXiv 2607.26497 (2026-07-31) | Same protocol; reader is Qwen3.6-27B | Not named; second judge agreed 96.2% | No figure with people | READ |
| CRAG, arXiv 2406.04744 (June 2024, from the id) | Gold answer; exact match first, then a model labels accurate, incorrect or missing | Two judges from two vendors: gpt-3.5-turbo-0125 and llama-3-70B-instruct, "to reduce self-preference bias" | Average F1 against people 94.7% (ChatGPT) and 98.9% (Llama 3); two people agreed with each other on 94%. Sample size not seen | READ (HTML) |
| FRAMES, arXiv 2409.12941 (September 2024) | 824 questions; a model checks whether the answer contains the gold answer | Gemini-Pro-1.5-0514 | Accuracy 0.96, Cohen's kappa 0.889. Sample size not seen | READ (HTML) |
| Ragas paper, arXiv 2309.15217 (v2 2025-04-28) | Reference-free; no gold answer | GPT-based | On WikiEval (50 Wikipedia pages), pairwise agreement with people: faithfulness 0.95, answer relevance 0.78, context relevance 0.70 | READ (HTML) |
| TREC 2024 RAG, nugget evaluation, "The Great Nugget Recall", arXiv 2504.15068 (April 2025) | A list of "nuggets" (facts); a model marks support for each | GPT-4o for making and assigning nuggets | Run-level Kendall tau 0.887 and 0.901 against semi-manual labels, 0.727 and 0.758 against fully manual. Per topic and run pair, tau only 0.297 to 0.438. The authors say it does not suit diagnosing single answers. The LLM was "a bit stricter" than assessors on partial support | READ (HTML) |
| MT-Bench and Chatbot Arena, arXiv 2306.05685 (2023) | Pairwise preference | GPT-4 | Over 80% agreement with people, "the same level of agreement between humans". Names position, verbosity and self-enhancement bias | READ (abstract) |

What this means (INFERENCE):
- Every published scheme grades against a gold answer or a fact list. None of the well-known ones has no check at all against people, except the two papers on this dataset.
- The fact-list method (the one this dataset uses) agrees well with people when many answers are averaged, and badly per question. Our 30 to 50 questions are used to compare runs in total, which is the use that held up best in the TREC study.

### What sources say about a judge from the same vendor as the answering model

- GPT-4 shows self-preference, and the authors tie it to the judge liking low-perplexity (familiar) text (arXiv 2410.21819, Wataoka and others; READ, abstract; no numbers in the abstract).
- Other 2025 and 2026 studies, SNIPPET only: positive self-bias for GPT models and Claude 3.5 Sonnet, and higher scores for other models of the same family (arXiv 2508.06709); self and family preference in medical grading, where hiding model names cut the effect by about 8% (arXiv 2611.18616); stronger models often show more self-preference, and a multi-part prompt cut it by 31.5% on average (arXiv 2604.22891). One study found Claude Haiku 4.5 near zero self-bias, with an earlier study finding the opposite on programming answers. Results differ by model and field.
- CRAG used two judges from different vendors for this reason (READ). The dataset's own authors used one model for both answers and judging (READ).
- No source I found tested Claude Haiku 5.5 as judge of Claude Haiku 5.5 answers.
- INFERENCE: a gold answer in the prompt limits the freedom to prefer the judge's own style. A judge of another tier of the same vendor (Sonnet-class) is the cheapest step away from the answering model. A judge of another vendor needs a second paid key.

---

## Part 4. Fetching the data

Facts read 2026-12-21.

| | What it gives | Checksum | Subset | Safe unpack | License / maintenance |
|---|---|---|---|---|---|
| GitHub release assets, with `gh release download` or `pooch` | 60 or more assets at `v1.0.0` (published 2026-03-29). Each document zip has a size and a `sha256` "digest" in the API (API). Example: `confluence_slice_0001.zip`, 22,553,881 bytes, digest `a79320d9...`; `confluence_slice_0002.zip`, 883,322 bytes; `questions.jsonl`, 764,927 bytes; `all_documents.zip`, 1,256,181,062 bytes | The digest comes from the API and is a ready checksum list (the list I saw was cut after `slack_slice_0009.zip`; more assets may exist) | By file: one zip per source slice (READ, API) | None in the download tool | Repository MIT (earlier check, `docs/sources.md`) |
| `pooch` | Fetch a URL once, store in a cache folder, check a SHA-256 (or other) hash, raise an exception on a mismatch, skip the download when the file is there and right (READ). Processors `Unzip`, `Untar`, `Decompress` (READ) | `known_hash` or a registry file; `pooch.file_hash` and `pooch.make_registry` make them (READ) | By file | The docs page I read does not say if `Unzip` guards against path tricks or bombs (READ). Not verified | BSD-3-Clause (API, PyPI `license_expression`). 1.9.0, 2026-01-30. 752 stars. 3 core dependencies: `platformdirs`, `packaging`, `requests`. Maintained by the Fatiando a Terra project |
| `gh release download` | `--pattern` picks assets, `--dir` the folder, `--skip-existing` skips files already there (READ) | None documented on the page I read | By pattern | No | The GitHub CLI. License not checked here |
| `huggingface_hub` | `hf_hub_download` and `snapshot_download`; pin a full commit hash; `allow_patterns`; `--dry-run`; a cache or `local_dir` (READ) | Checks files against the hub's own hashes (INFERENCE; the page did not say it) | The dataset has one `data/documents/test.parquet` of 1,409,893,131 bytes and one `data/questions/test.parquet` of 408,737 bytes (API). No per-source slice. A partial read means reading parts of the parquet (INFERENCE) | n/a (parquet, not an archive) | Apache-2.0, 4,159 stars, pushed 2026-12-21 (API) |
| DVC | Data versioning with remote storage | Yes | Yes | n/a | Apache-2.0, 16,063 stars (API). Needs a DVC remote that holds the data; this dataset is not on one (INFERENCE). Too much for one download |

- Python's standard `zipfile` (READ, docs.python.org): `extract` and `extractall` remove `..` parts and leading slashes from member names. The docs still say "never extract archives from untrusted sources without prior inspection". The docs name decompression bombs as a risk and set no size limit. `zipfile.Path` does not sanitise.
- INFERENCE: if the archive matches a pinned SHA-256 from the release digest, it is the same file that was sized and listed once, so the bomb risk is small. The stdlib already refuses `..` and absolute paths. The rule in the plan, "refuse an entry that would be written outside the folder", is then met by the standard library behaviour, but a test with a made-up archive is still needed to show it.
- Hugging Face: the dataset `onyx-dot-app/EnterpriseRAG-Bench` exists. License `mit` in the tags and the card data (API, READ). Commit `69916e31c68aa5963c00248fd7f0bc12d04fd235`, last modified 2026-05-08, 4,497 downloads in the last month (card page). 512,462 document rows (the GitHub README says "just over 500,000"). The card says the split is `test` only.

---

## Recommended combination, and the next best

### Recommended: Inspect as the harness, its own graders for the meaning, a few lines of code for documents

Parts and their source (all outside work, to record in `docs/sources.md` at first use):

| Need | Part | Source |
|---|---|---|
| Download, check, unpack | `pooch.retrieve` with the `sha256` from the release API as `known_hash`; unpack with the standard library | `pooch` (BSD-3-Clause); GitHub release digests |
| Read the questions file | Inspect's `json_dataset` and `FieldSpec` (maps `question` to input, `gold_answer` to target, the rest to metadata) | Inspect (MIT) |
| Run each question through the agent, record answer, time, tokens | A custom Inspect solver that calls the agent module; `inspect eval` as the command; `--sample-id` or a questions file for the subset; `--epochs` for repeats; `eval-retry` for a failed run | Inspect |
| Store a run and read it | `.eval` log, `inspect view`, `evals_df` and `samples_df` | Inspect |
| Correctness against the gold answer | `model_graded_qa` with the gold answer as `target`; grader set by `--model-role grader=anthropic/...` | Inspect |
| Facts a right answer must hold | `model_graded_fact`, one request for each fact, fraction of facts passed | Inspect (a small wrapper is project code) |
| Which documents were found and read | Set arithmetic on the ids: found, read, expected | Project code, about 10 lines |
| Re-score after changing the judge | `--no-score`, then `inspect score` on the saved log (no new agent calls) | Inspect |
| The benchmark's metric definitions | Completeness and correctness as in `methodology.md`; document recall as in `metrics_based_eval.py` | The dataset's authors (MIT); cited, not copied |

Why this one (INFERENCE from the sources above): it is the only candidate that satisfies all of: our function in one process, a local log with tokens and time, re-scoring without re-running, a judge of our choosing with our own key, no account, no hosted storage, its own command, and MIT.

Cost of choosing it:
- Heavy install: 40 core dependencies and Python 3.11 or later (READ, PyPI). It should sit in its own dependency group or environment, apart from the product's dependencies. `./scripts/check.sh` runs ruff, mypy and pytest on `scripts/`. That is a choice for the owner.
- Our agent's tool calls and tokens do not become Inspect events. They go into sample metadata (INFERENCE). The agent module must report them anyway (task 4).
- No built-in compare of two runs. Reading both logs with `samples_df` is a short script (INFERENCE).
- Judge scores are not checked against people (see Part 3). Section "Checks without a person" below says what can be done.
- 0.x version, a new release about every four days (INFERENCE: 0.3.295 on 2026-12-04 per the earlier note, 0.3.298 on 2026-12-16). Pin the version.

What it replaces in tasks 3 and 5:
- Task 3, the download command: replaced by `pooch.retrieve` with a list of file names, sizes and digests. The list is data. Still the project's own: the list of which documents are in the first set and which arrive later, the command that lays out a named set, the check of questions against documents, and the choice and checking of the 30 to 50 questions. No outside tool does these, because they depend on this project's sets (INFERENCE).
- Task 5, the run command: replaced by `inspect eval` and a solver. The recording (tool calls, documents, tokens, seconds, errors): replaced by the Inspect log plus metadata that the solver fills. The score command and the table: replaced by Inspect's scorers, its metrics, `inspect view` and the dataframes. The "marks of a reader" file (right, partly right, wrong, made up): dropped, because the owner reads nothing. It is replaced by judge scores and the checks below. The compare command: replaced by a short script over `samples_df`.
- Still the project's own: the solver (about 30 lines), the document-recall scorer (about 10 lines), the per-fact wrapper (about 20 lines), the compare script, and the documents of the "needed documents" fields. These are glue. They contain no judge prompt of our own.

### Checks without a person (INFERENCE, with the sources as support)

1. Known-answer controls. Score each gold answer as if it were an answer (should pass), a gold answer of another question (should fail), and "I do not know" (should fail, except for the 20 questions with no answer in the documents). Cost: two or three more judge passes of the same size. This gives a false-pass and a false-fail rate without a person.
2. A second judge for agreement, as BM25 Wins at Scale did (96.2%) and CRAG did with two vendors. Use a different tier, or run the dataset's own script once on the same answers file as a cross-check (see next best).
3. Report the share of `NaN` ("unscored") results.
4. Run each question more than once. Report all-pass and any-pass separately, as the earlier note says.
5. Say in every record that the judge was not checked against people.

### Next best: the dataset's own scripts on an answers file

- How: the run (also with Inspect, or a small own script) writes `answers.jsonl` with `question_id` and `answer` only. Then `python -m src.scripts.answer_evaluation.metrics_based_eval --questions-file <our 40-line file> --answers-file ... --skip-citation-stripping`, with `LLM_PROVIDER=anthropic`, `LLM_API_KEY`, `LLM_MODEL_NAME`.
- Gain: it is the authors' own published method, so no judge prompt or protocol of ours. Correctness and completeness are exactly their definitions.
- Cost: a clone of a repository that is not a package; heavy dependencies for scoring (vector client, OpenAI client); no switch for the correction flow (so no document ids in the file, and document recall by other code); an updated-questions file that carries state to the next run; keyboard questions that block a run with no person; a main model that is `claude-sonnet-4-6` by default and may think on every call; a possible failure on the newest models (the `temperature` risk). One cheap trial run is needed before use. It does not record tool calls or tokens, so a run recorder is still needed.

### Third: promptfoo

- Gain: one YAML file for questions, Python provider, assertions (`contains-all`, `factuality` with a gold answer, `llm-rubric`), a local web view, a command of its own. MIT.
- Cost: a Node tool with its own large dependency tree; telemetry on unless switched off; no structured tool-call field from a Python provider; document recall needs a `python` assertion; owned by OpenAI since the 2026-03-09 announcement (SNIPPET), which an owner who wants neutrality may weigh.

### Pydantic Evals

- Lightest (9 dependencies), MIT, and `LLMJudge`, `StructuredJudge`, custom evaluators. But no local run storage or compare outside the hosted Logfire (READ), and the default judge is an OpenAI model. It would need the most glue for task 5's table and compare. Not recommended unless Inspect's weight is a problem.

---

## Cost of one scored question, and of a run of 40 (ESTIMATE)

### What is paid and where

- Two kinds of paid model use exist here, and they are different bills (INFERENCE from the plan and the repository rules; the owner's plan for Claude Code was not found):
  1. Calls by the product's agent and by the judge. They use the model key that the owner types into the terminal. They are billed per token by Anthropic's API (prices below).
  2. The work of Claude Code agents (the main agent, researchers, the reviewer). That is Claude Code use, not these API calls. How it is billed depends on the owner's account, which I do not know.
- In the plan, only kind 1 is "calls to a real model" in a run.

### Count of paid calls for one scored question, recommended way (INFERENCE)

- The agent: 2 to 6 model requests (search, one or more reads, the final answer) at Claude Haiku 5.5. The number is a guess until task 2 measures it.
- The judge: 1 (correctness) + F (one per fact) = 1 + F requests. `model_graded_*` makes one request per grader (READ). With F = 4 (a guess; the real count needs `questions.jsonl`) that is 5 requests.
- Document recall: 0 calls (code).
- Total: about 7 to 11 requests per question. With 3 repeats of each question, about 21 to 33.

### Price list (READ, platform.claude.com pricing, 2026-12-21)

| Model | Input, per million tokens | Output, per million tokens |
|---|---|---|
| Claude Haiku 5.5 (prompt up to 100,000 tokens) | $0.10 | $0.50 |
| Claude Sonnet 5.5 | $2 | $10 |
| Claude Sonnet 4.6 (default of the dataset's scripts) | $3 | $15 |
| Batch API | 50% off both | |

### Calculation for the judge, 40 questions, no correction (ESTIMATE)

Assumptions (all guesses, not measured): F = 4 facts; the correctness call is 1,000 tokens in and 150 out; each fact call is 800 in and 150 out.

- Per question: input 1,000 + 4 × 800 = 4,200 tokens; output 150 + 4 × 150 = 750 tokens.
- 40 questions: input 168,000 tokens; output 30,000 tokens.
- Haiku 5.5 as judge: 0.168 × $0.10 = $0.0168 and 0.030 × $0.50 = $0.0150, total about **$0.03** (range $0.02 to $0.10 if F is 2 to 8 and prompts are twice as long).
- Sonnet 5.5 as judge: 0.168 × $2 = $0.336 and 0.030 × $10 = $0.30, total about **$0.64**.
- Both judges, for the agreement check: the sum, about $0.67.
- Controls (two or three extra passes of the same size): add 2 to 3 times the judge figure, so about 6 to 9 cents with Haiku.
- The agent's own part of the run is not in these figures. It belongs to the estimates of tasks 6 to 8. The earlier note puts a keyword-search agent at about 5,800 tokens a question and a file-walking agent at about 226,000 on 1,144 documents (from the BM25 paper, with another reader model).

### The next best, for comparison (ESTIMATE)

- The dataset's script with its defaults (`claude-sonnet-4-6`, citation stripping on): about 5 + 1 = 6 requests a question, about 4,800 tokens in and 1,350 out. For 40: 192,000 in at $3/M is $0.58, and 54,000 out at $15/M is $0.81. Total about **$1.4**. If thinking uses its full 5,000 tokens on every call: 6 × 5,000 × 40 = 1.2 million more output tokens, $18 more, so up to about **$19**.
- If the correction runs on many questions: 3 to 4 calls with about 15,000 tokens in each, so about 60,000 in per question, 2.4 million for 40, about $7 at $3/M. Avoid it.

---

## What I could not find or verify

Most important first.

1. No measured agreement between the judge of this dataset and people, in any source. Checked: the paper (HTML v2), the benchmark page, the dataset card, the BM25 paper. The paper PDF text could not be read (compressed binary); the HTML version was used.
2. The real number of `answer_facts` per question, and their length. I was told not to download `questions.jsonl`. The cost estimate rests on F = 4, a guess.
3. Whether `extract_answer_facts`, `extract_anti_hallucination_facts` and `strip_answer_citations` use the main or the cheap model. `eval_utils.py` showed no model argument for the calls it holds. The first two live in `questions.py`, where I saw only their return types.
4. Whether an answers file with no `document_ids` really skips the correction, and whether it then runs without a keyboard question. Not tried (nothing was run).
5. Whether `anthropic_llm.py` at `v1.0.0` works with Claude Haiku 5.5 and other new models (the `temperature` risk). Not tried.
6. Whether the Hugging Face copy has the same 500 questions as the GitHub release (the category counts differ: Basic 175 and Semantic 125 against 200 and 100), and what `extra_questions.jsonl` holds.
7. Whether Inspect sets `state.output` from an outside function as expected, and whether our Copilot SDK runtime can be pointed at Inspect's model bridge. The bridge page names OpenAI, Anthropic and Google SDK formats only. I did not test either.
8. Inspect telemetry: a search and the options page showed none. That is not proof of none. A read of the source would settle it.
9. How Inspect's `model_graded_fact` behaves when called once for each fact inside our own scorer (INFERENCE). I did not read the source of the scorer.
10. Not read or only partly read: MLflow's judge setup for Anthropic (the page returned 403), promptfoo's storage and compare, DeepEval's run storage, Ragas with Anthropic (no example on the page), TruLens (front page only; no release date seen), Phoenix evals, Pydantic Evals with an Anthropic judge, `autoevals` direct Anthropic use, and the exact release date of `pydantic-evals`, `deepeval` 4.3.7 and `arize-phoenix-evals` 5.1.2 (the PyPI page was cut before the release entries).
11. Whether `pooch.Unzip` guards against path tricks and bombs. The page I read did not say. Whether `gh release download` is usable without a login for a public repository. I did not check the license of the GitHub CLI.
12. The GitHub release list was cut after `slack_slice_0009.zip`, so the digests of any later assets, and any other release, were not seen. The earlier plan counted Slack at 58 files.
13. Sample sizes behind the human-agreement numbers of CRAG (94.7% and 98.9% F1) and FRAMES (kappa 0.889). The summariser did not show them. Check in the source.
14. The judge-bias studies from 2025 and 2026 (arXiv 2508.06709, 2611.18616, 2604.22891, 2604.06996, and the Haiku 4.5 result) were seen as search summaries only. The numbers there are not checked.
15. No source tested Claude Haiku 5.5 grading Claude Haiku 5.5 answers.
16. Little criticism or failure report was found for the frameworks as such. The evidence is one blog test of Ragas against DeepEval, one paper on judge self-inconsistency (SNIPPET), and general opinion on the promptfoo sale. I did not search the issue trackers of the repositories.
17. How the owner's Claude Code usage is billed. Not in the repository, and not researched.
18. The paper and the code at `v1.0.0` differ on the document labels (three or two). I did not find which one the leaderboard used.

---

## Sources

All accessed 2026-12-21.

| Page | Date shown | Status |
|---|---|---|
| https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/methodology.md, `quickstart.md`, `README.md`, `answer_evaluation/README.md`, `src/scripts/answer_evaluation/metrics_based_eval.py`, `comparative_eval.py`, `src/utils/eval_utils.py`, `src/utils/questions.py`, `src/llm/factory.py`, `src/llm/anthropic_llm.py`, `src/llm/tracing.py`, `src/prompts/answer_evaluation.py`, `src/scripts/answer_generation/README.md`, `requirements.txt`, `pyproject.toml` | tag v1.0.0 | READ (summariser) |
| https://api.github.com/repos/onyx-dot-app/EnterpriseRAG-Bench/releases | v1.0.0, 2026-03-29 | API (list cut) |
| https://arxiv.org/html/2605.05253v2 and https://arxiv.org/abs/2605.05253 | 2026-05-05, v2 2026-05-19 | READ |
| https://onyx.app/enterpriserag-bench | no date | READ |
| https://huggingface.co/datasets/onyx-dot-app/EnterpriseRAG-Bench ; https://huggingface.co/api/datasets/onyx-dot-app/EnterpriseRAG-Bench ; .../tree/main?recursive=true | last modified 2026-05-08 | READ / API |
| https://arxiv.org/html/2607.26497 and https://arxiv.org/abs/2607.26497 | 2026-07-29, v3 2026-07-31 | READ |
| https://arxiv.org/html/2406.04744 (CRAG) ; https://arxiv.org/html/2409.12941 (FRAMES) ; https://arxiv.org/html/2309.15217v2 (Ragas) ; https://arxiv.org/html/2504.15068v1 (nuggets) ; https://arxiv.org/abs/2306.05685 ; https://arxiv.org/abs/2410.21819 | as in the table | READ |
| Search summaries on judge self-preference (arXiv 2508.06709, 2611.18616, 2604.22891, 2604.06996), on nuggets (2504.15205), on judge inconsistency (2510.27106), on Ragas and DeepEval, on promptfoo neutrality, on MLflow and Ragas telemetry | not shown | SNIPPET |
| https://inspect.aisi.org.uk/ pages: scorers, model-graded, agent-custom, agent-bridge, solvers, eval-logs, datasets, dataframe, options, scoring, providers | no date; providers page refers to API version 2026-10-21 | READ (summariser) |
| https://www.promptfoo.dev/docs/configuration/telemetry/ ; .../providers/python/ ; .../expected-outputs/ ; .../expected-outputs/model-graded/factuality/ | no date | READ |
| https://deepeval.com/docs/data-privacy ; /docs/miscellaneous ; /integrations/models/anthropic ; /docs/metrics-tool-correctness ; /docs/metrics-contextual-recall | no date | READ |
| https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/ ; .../factual_correctness/ ; .../howtos/customizations/customize_models/ | no date | READ |
| https://pydantic.dev/docs/ai/evals/evals/ ; .../evaluators/built-in/ ; .../how-to/metrics-attributes/ | no date | READ |
| https://mlflow.org/docs/latest/genai/eval-monitor/ | no date | READ; the LLM-judge page returned 403 |
| https://raw.githubusercontent.com/braintrustdata/autoevals/main/README.md ; https://www.trulens.org/ ; https://arize.com/docs/phoenix/evaluation/evals ; https://raw.githubusercontent.com/Arize-ai/phoenix/main/LICENSE ; https://raw.githubusercontent.com/openai/evals/main/README.md and `LICENSE.md` ; https://docs.langchain.com/langsmith/evaluation-quickstart ; https://langfuse.com/docs/evaluation/experiments/experiments-via-sdk | no date | READ |
| PyPI JSON for inspect-ai, deepeval, ragas, pydantic-evals, arize-phoenix-evals, azure-ai-evaluation, pooch | read 2026-12-21 | API (long pages; the release entries were cut) |
| GitHub API for repositories: UKGovernmentBEIS/inspect_ai, promptfoo/promptfoo, confident-ai/deepeval, vibrantlabsai/ragas, braintrustdata/autoevals, openai/evals, Arize-ai/phoenix, truera/trulens, mlflow/mlflow, pydantic/pydantic-ai, langfuse/langfuse-python, langchain-ai/langsmith-sdk, fatiando/pooch, iterative/dvc, huggingface/huggingface_hub; and `releases/latest` for several | read 2026-12-21 | API |
| https://www.fatiando.org/pooch/latest/ ; .../hashes.html ; .../processors.html | no date | READ |
| https://cli.github.com/manual/gh_release_download ; https://huggingface.co/docs/huggingface_hub/guides/download ; https://docs.python.org/3/library/zipfile.html | no date | READ |
| https://platform.claude.com/docs/en/about-claude/pricing | no date | READ |
| `docs/tasks.md` (second milestone), `docs/sources.md`, `docs/research/reports/护栏权限与质量调研.md` section 11, `docs/research/reports/知识库第二轮调研.md` section 3.2, `docs/research/research_notes/护栏权限与质量调研/quality_and_operations.md` | in repository | READ |
