# A trial of Inspect 0.3.298 for the check of the expected answers (2026-12-24)

Everything ran on one computer, in the night of 2026-12-24 (US Eastern Time). No real model and no real key was used. No file of the repository was changed. A sentence that says "read" was read in the source and not run.

The trial had two parts in the same night. **In the first part** the package `anthropic` was not installed, because its license is Apache-2.0 and the brief expected MIT. The grader was `mockllm`, the stand-in inside Inspect. **In the second part** the main agent allowed the install, because Apache-2.0 is on the project's list. The grader was then the real provider class of Inspect, against `aimock` 1.61.0 on 127.0.0.1. Each check says which grader it used.

## The result in short

| Check | Result | Grader |
|---|---|---|
| 1. What was installed | Passed on a condition: six packages have a license, or a part, that is not on the project's list. `anthropic` added none. | - |
| 2. Reading the file | Passed. The earlier reader was right about the property `metadata`. | none |
| 3. One sample for each fact | Passed. Inspect offers it: a function that gives back a list of samples. | none |
| 4. Documents in the place of the answer | Passed. No model is needed besides the grader (`--model none`). | both |
| 5. The prompt of the dataset | Passed. It goes in unchanged for all 232 requests. | both |
| 6. What a request looks like | Passed. One request for each fact. An error 429 or 500 makes up to 12 requests, not 4. | `aimock` |
| 7. The key | Passed. It goes in by an argument, the requests carry it, and it is in no file. | both |
| 8. The whole run, dry | Passed: 44 questions, 232 requests, 3,939,426 bytes. One planned "no" drops its question. | both |
| 9. What leaves the machine | Passed: only connections to `aimock` on 127.0.0.1. | both |
| 10. The command of the real run | Passed: the same command ran against `aimock`, with the key typed at the hidden prompt. It was not run against a real provider. | `aimock` |

**Choices for the owner:** thinking left as the model does it, or turned off (check 6).

## What was installed

| | |
|---|---|
| Package | `inspect-ai` 0.3.298, uploaded 2026-12-16, the newest that is not yanked |
| License | MIT, in the registry, in the installed metadata and in the installed file `LICENSE` ("Copyright (c) 2024 UK AI Security Institute") |
| Python | 3.11 or newer. The trial used 3.13.2. |
| Wheel | 36,223,586 bytes, SHA-256 `74532e9d991c64c68b1895a7d41a217998a6bced4506776afcaff4edacb5bf2e` (from the registry) |
| Size | 80 packages with Inspect itself, 161 MB on the disk. With `anthropic`: 85 packages, 185 MB. |

The commands are in `install.sh` below: `uv venv --python 3.13` and `uv pip install --only-binary :all: inspect-ai==0.3.298`.

The second part added five packages, wheels only (`install_anthropic.sh`):

| Package | License | On the list |
|---|---|---|
| `anthropic` 2.25.0, uploaded 2026-12-22 | Apache-2.0 in the registry, the metadata and the file `LICENSE`. A second file, `LICENSE-MIT`, says that versions before 2.0.0 were MIT and that this still holds for older contributions of others. | yes |
| `httpx2` 2.18.2 | BSD-3-Clause | yes |
| `httpcore2` 2.18.2 | BSD-3-Clause | yes |
| `jiter` 0.21.0 | MIT | yes |
| `truststore` 0.10.5 | MIT | yes |

**Not on the project's list, or not clear** (all came with Inspect):

| Package | License | Note |
|---|---|---|
| `aiohappyeyeballs` 2.7.1 | PSF-2.0 | Comes with `aiohttp`. |
| `typing_extensions` 4.16.0 | PSF-2.0 | `pydantic` needs this package too. |
| `pathlib_abc` 0.5.2 | Python Software Foundation License | Comes with `universal_pathlib`. |
| `regex` 2026.12.23 | Apache-2.0 AND CNRI-Python | The second part is not on the list. |
| `ijson` 3.6.0 | BSD-3-Clause AND ISC | ISC is not on the list. |
| `numpy` 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | Zlib and CC0-1.0 are not on the list. |

Two more have thin metadata. `agent-client-protocol` names no license there; its file `LICENSE` is Apache 2.0. `zipfile-zstd` says "UNKNOWN" in one field and MIT in the other. Files of licenses inside packages with parts of others (for example `debugpy`) were not read.

All packages (name, version, license expression, license field, classifier, files):

| Package | Version | Expression | Field | Classifier | Files |
|---|---|---|---|---|---|
| agent-client-protocol | 1.1.0 | - | - | - | LICENSE |
| aiobotocore | 3.10.0 | Apache-2.0 | - | - | LICENSE |
| aiohappyeyeballs | 2.7.1 | - | PSF-2.0 | Python Software Foundation License | LICENSE |
| aiohttp | 3.14.5 | Apache-2.0 AND MIT | - | - | LICENSE, LICENSE.txt |
| aioitertools | 0.13.0 | MIT | - | - | LICENSE |
| aiosignal | 1.4.0 | - | Apache 2.0 | Apache Software License | LICENSE |
| annotated-doc | 0.0.7 | MIT | - | - | LICENSE |
| annotated-types | 0.8.0 | MIT | - | MIT License | LICENSE |
| anyio | 4.16.0 | MIT | - | - | LICENSE |
| attrs | 26.1.0 | MIT | - | - | LICENSE |
| beautifulsoup4 | 4.15.0 | - | MIT License | MIT License | AUTHORS, LICENSE |
| boto3 | 1.43.117 | - | Apache-2.0 | - | LICENSE |
| botocore | 1.43.117 | - | Apache-2.0 | - | LICENSE.txt, endpoint-rule-set-1.json.gz, examples-1.json, p |
| certifi | 2026.11.20 | - | MPL-2.0 | Mozilla Public License 2.0 (MPL 2.0) | LICENSE |
| charset-normalizer | 3.5.3 | - | MIT | - | LICENSE |
| click | 8.5.1 | BSD-3-Clause | - | - | LICENSE.txt |
| debugpy | 1.8.23 | - | MIT | MIT License | LICENSE |
| docstring_parser | 0.18.0 | - | MIT | MIT License | LICENSE.md |
| fastapi | 0.168.4 | MIT | - | - | LICENSE |
| frozenlist | 1.8.0 | - | Apache-2.0 | - | LICENSE |
| fsspec | 2026.6.0 | BSD-3-Clause | - | - | LICENSE |
| h11 | 0.16.0 | - | MIT | MIT License | LICENSE.txt |
| httpcore | 1.0.9 | BSD-3-Clause | - | BSD License | LICENSE.md |
| httpx | 0.29.0 | BSD-3-Clause | - | BSD License | LICENSE.md |
| idna | 3.22 | BSD-3-Clause | - | - | LICENSE.md |
| ijson | 3.6.0 | BSD-3-Clause AND ISC | - | - | LICENSE.txt |
| inspect_ai | 0.3.298 | - | MIT License | MIT License | LICENSE |
| jmespath | 1.1.0 | - | MIT | MIT License | LICENSE |
| jsonlines | 4.0.0 | - | BSD | BSD License | LICENSE.rst |
| jsonpatch | 1.49 | BSD-3-Clause | - | - | LICENSE |
| jsonpath-ng | 1.18.0 | Apache-2.0 | - | - | LICENSE |
| jsonpointer | 3.13 | BSD-3-Clause | - | - | AUTHORS, LICENSE.txt |
| jsonref | 1.1.0 | - | MIT | - | LICENSE |
| jsonschema | 4.26.0 | MIT | - | - | COPYING |
| jsonschema-specifications | 2025.9.1 | MIT | - | - | COPYING |
| linkify-it-py | 2.2.3 | - | MIT | MIT License | LICENSE |
| markdown-it-py | 4.4.0 | - | - | MIT License | LICENSE, LICENSE.markdown-it |
| mdit-py-plugins | 0.8.0 | - | - | MIT License | LICENSE |
| mdurl | 0.1.2 | - | - | MIT License | LICENSE |
| mmh3 | 5.3.2 | - | MIT License | MIT License | LICENSE |
| multidict | 7.3.0 | Apache-2.0 | - | - | LICENSE |
| nest-asyncio2 | 1.7.4 | - | BSD | BSD License | LICENSE |
| numpy | 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | - | - | COPYING, LICENSE, LICENSE.md, LICENSE.txt, dragon4_LICENSE.t |
| opentelemetry-api | 1.46.2 | Apache-2.0 | - | - | LICENSE |
| pathlib_abc | 0.5.2 | - | 1. This LICENSE AGREEMENT is between the | Python Software Foundation License | LICENSE.txt |
| platformdirs | 4.16.0 | MIT | - | - | LICENSE |
| propcache | 0.5.4 | - | Apache-2.0 | - | LICENSE, NOTICE |
| psutil | 7.2.2 | - | BSD-3-Clause | - | LICENSE |
| pydantic | 2.14.4 | MIT | - | - | LICENSE |
| pydantic_core | 2.50.5 | MIT | - | - | LICENSE |
| Pygments | 2.21.1 | BSD-2-Clause | - | - | AUTHORS, LICENSE |
| python-dateutil | 2.9.0.post0 | - | Dual License | BSD License; Apache Software License | LICENSE |
| python-dotenv | 1.2.4 | - | BSD-3-Clause | - | LICENSE |
| PyYAML | 6.0.5 | - | MIT | MIT License | LICENSE |
| referencing | 0.37.0 | MIT | - | - | COPYING |
| regex | 2026.12.23 | Apache-2.0 AND CNRI-Python | - | - | LICENSE.txt |
| requests | 2.34.2 | - | Apache-2.0 | Apache Software License | LICENSE, NOTICE |
| rich | 15.0.0 | - | MIT | MIT License | LICENSE |
| rpds-py | 2026.9.1 | MIT | - | - | LICENSE |
| s3fs | 2026.6.0 | - | BSD | BSD License | LICENSE.txt |
| s3transfer | 0.19.5 | - | Apache License 2.0 | Apache Software License | LICENSE.txt |
| semver | 3.2.2 | BSD-3-Clause | - | - | LICENSE.txt |
| shortuuid | 1.0.13 | - | BSD-3-Clause | BSD License | COPYING |
| six | 1.17.0 | - | MIT | MIT License | LICENSE |
| sniffio | 1.3.1 | - | MIT OR Apache-2.0 | MIT License; Apache Software License | LICENSE, LICENSE.APACHE2, LICENSE.MIT |
| soupsieve | 4.1.6 | MIT | - | MIT License | LICENSE.md |
| starlette | 1.11.2 | BSD-3-Clause | - | - | LICENSE.md |
| tenacity | 9.2.1 | Apache-2.0 | - | - | LICENSE |
| textual | 8.2.8 | - | MIT | MIT License | LICENSE |
| tiktoken | 0.14.0 | - | MIT License | - | LICENSE |
| typing-inspection | 0.4.5 | MIT | - | - | LICENSE |
| typing_extensions | 4.16.0 | PSF-2.0 | - | - | LICENSE |
| universal_pathlib | 0.3.11 | MIT | - | - | LICENSE |
| urllib3 | 2.8.1 | MIT | - | - | LICENSE.txt |
| uvicorn | 0.58.0 | BSD-3-Clause | - | - | LICENSE.md |
| wrapt | 2.5.2 | BSD-2-Clause | - | - | LICENSE |
| yarl | 1.25.1 | - | Apache-2.0 | - | LICENSE, NOTICE |
| zipfile-zstd | 0.0.4 | - | UNKNOWN | MIT License | LICENSE |
| zipp | 4.1.2 | MIT | - | - | LICENSE |
| zstandard | 0.26.0 | BSD-3-Clause | - | - | LICENSE |

## Method

- Every run of Inspect and every script of the checks started with `env -i` and `PATH`, `HOME`, `TMPDIR`, `PYTHONDONTWRITEBYTECODE`, and the variables of the check. No variable `ANTHROPIC_API_KEY` was set.
- In the second part all helper scripts and the install started with `env -i` too. One command did not: `aimock --help`.
- `server.py` starts `aimock` from the folder of its own trial, which was only read, with an empty folder of answers in the folder of this trial. `round2_check_6.py` and `round2_checks_7_to_10.py` are the runs of the second part.
- `check_answers.py` got the argument `thinking` in the second part. The runs of the first part had `max_tokens` 1,000 and no setting for thinking. The file as it was then is `output/check_answers_of_part_one.py`. One whole run with `mockllm` after the change gave the same table.
- `check_answers.py` is the task. `stand_in.py` holds the planned replies of `mockllm`. It writes down each prompt that it gets, waits 0.05 seconds and replies.
- `guarded_inspect.py` starts the normal command `inspect` with a hook of Python that writes down every connection, every lookup of a name and every file opened for writing. It refuses a connection to another computer.
- Two files of the dataset at the tag `v1.0.0` were downloaded and not imported:

| File | Bytes | SHA-256 |
|---|---|---|
| `answer_evaluation.py` | 5,988 | `58a9929005a334d964ec8319f5cac6a8d5be123b42f2209a4a96b15371d22095` |
| `eval_utils.py` | 20,086 | `d3020f818cff1271a35ff84138c7ed4a9d518b47e87e71007ebb6e81d1c31469` |

- The task reads the prompt with `ast`, but inside the process of Inspect, not in a separate script with `python -I`. The script is in another folder than the download.
- Not with `env -i`: the downloads with `curl`, and a few small helpers in Python that printed the entries of the registry or edited the scripts. One file of the registry was first written next to the folder of the trial and then moved into it.
- Mistakes of the trial that were corrected: the first run used a relative path, and Inspect changes to the folder of the task file, so the paths must be absolute. The first dry runs put the documents of `qst_0413` in two times (check 8). Those outputs are kept in `output/before_the_fix_of_qst_0413/`.

## What leaves the machine

In the runs: nothing left this computer. Details are in check 9. The installs and downloads asked the registry of PyPI and the raw files of GitHub.

## The checks

### 2. Reading the file of the questions

Ran. `json_dataset` reads the file as it is: 50 samples.

- A list of names with `project` among them: all fields are read, and `project` stays an object.
- A frozen model of `pydantic`: the same.
- The copy with `metadata` in place of `project`, and a list of names: all is read.
- The copy and a model: **the earlier reader was right.** Inspect gives the model only what is inside `metadata`. With required fields it stops: "Could not parse metadata into Known: 4 validation errors", "question_type Field required". With fields that have a default it does **not** complain, and the fields of the release are silently empty: `{"question_type": "NOT READ", "expected_doc_ids": [], "set": "first"}`.

So the name `project` is the better one.

### 3. One sample for each fact

Ran. `json_dataset` takes a function in place of `FieldSpec`. The function gets one line and may give back a list of samples. `samples_of_question` does this in about 20 lines. 232 samples of 44 questions, with ids that are unique: `qst_0012-fact-01`, `qst_0012-fact-02`. The option `--sample-id 'qst_0012*'` then runs one question.

### 4. The documents in the place of the answer

Ran. A solver of about 15 lines reads the files and sets `state.output = ModelOutput.from_content("documents", text)`. It asks no model. With `--model none` the run needs only the grader. The files of a question are joined with one empty line. If a needed file is missing, the solver stops the run.

### 5. The prompt of the dataset

Ran. **The prompt goes in unchanged.** `model_graded_fact` fills the places of a template from its own names and from the metadata of the sample. `{answer}` is one of its own names. `{statement}` is filled because each sample has `statement` in its metadata. For all 232 requests the text was the same as `INDIVIDUAL_FACT_VALIDATOR_PROMPT.format(answer=..., statement=...)` makes.

- `model_graded_qa` is the same function with another default template, so it brings nothing more here.
- One difference is possible: Inspect changes `[BEGIN DATA]` and `[END DATA]` in an answer to `[BEGIN-DATA]` and `[END-DATA]`. No document of the 44 questions has these words.
- The documents of 3 questions hold three backticks. The prompt puts the answer between three backticks. So these documents can end that block early. The dataset's own code has the same weakness.
- The dataset looks for the word "yes" in the first line of the reply, in any case. All else is a no. The `grade_pattern` of the trial does the same for "yes": 24 of 24 made-up replies agreed. A first line with neither word is "unscored" in Inspect and a plain no in the dataset. In both cases the question is dropped, but here it can be seen.
- No scorer of the project's own is needed.

### 6. What a request looks like

Ran against `aimock` with the real provider class of Inspect. In a run of three questions with 6 facts, 6 requests came. The planned replies were "yes", "No." and "Perhaps it is so.":

```text
question   holds  facts  no verdict  result
qst_0011      1      1           0  keep
qst_0012      2      4           1  drop
qst_0021      1      1           0  keep
```

The run with `mockllm` gave the same. A reply with neither word is not asked again. The fact is "unscored" with the reason `grader_failed`. **The figure `accuracy` of Inspect leaves such facts out**: in the run with `mockllm` it said 0.800 (4 of 5) and not 4 of 6. So keep or drop must not be read from it.

**The two settings for thinking.** The body is one JSON object, sent to `/v1/messages`. The prompt is cut in the middle here.

a. Thinking as the model does it by default: `-T thinking=default`, which sets `GenerateConfig(max_tokens=8000)`.

```text
{"max_tokens": 8000,
 "messages": [{"role": "user", "content": "You are an answer validator. Given an answer and a statement [... 8768 characters in all ...] e information in the statement or contradicts the statement."}],
 "model": "claude-haiku-5-5",
 "stream": false,
 "thinking": {"type": "adaptive", "block_binding": {"prefix_mismatch_behavior": "drop_block"}},
 "tools": []}
```

b. Thinking off: `-T thinking=turned_off`, which sets `GenerateConfig(max_tokens=1000, reasoning_effort="none")`. The same body, but for two fields:

```text
"max_tokens": 1000, "thinking": {"type": "disabled"}
```

- **A correction of the first part:** it said, from the source, that no field for thinking is sent. That is wrong. In setting a Inspect sends `adaptive` with a `block_binding`. The page of the provider says that `adaptive` is the same as no field for this model.
- Neither is a stream. Inspect makes a stream from `max_tokens` 8,192 on.
- Not in the body: `temperature`, `top_p`, `top_k`, `system`, `cache_control`, `output_config`, and any other field. `cache_control` is missing because the task sets `cache_prompt=False`.
- The word "off" cannot be the name of the setting: Inspect reads it on the command line as the value `False`.

The headers, the same in both settings:

```text
host: 127.0.0.1:52041            accept: application/json        content-type: application/json
accept-encoding: gzip, deflate   connection: keep-alive          content-length: 9197
user-agent: AsyncAnthropic/Python 2.25.0
authorization: [REDACTED]
anthropic-version: 2026-10-21
anthropic-beta: thinking-binding-controls-2026-08-01
x-irid: 6tBMUsYKH4GLuuytXRvXcN
x-stainless-lang: python         x-stainless-package-version: 2.25.0   x-stainless-async: async:asyncio
x-stainless-os: MacOS            x-stainless-arch: arm64
x-stainless-runtime: CPython     x-stainless-runtime-version: 3.13.2
x-stainless-retry-count: 0       x-stainless-timeout: 1800.0           x-stainless-read-timeout: 1800.0
```

The record also has `x-request-id`; it looks like an id that `aimock` gives itself (not checked). The key goes in the header `authorization`, not in `x-api-key`. The `x-stainless` headers tell the provider the system, the kind of processor and the version of Python of this computer.

**A thinking block before the text.** The grade is read from the text only:

| Thinking | Text | Result |
|---|---|---|
| "no", and a sentence | "Yes" | holds |
| "yes", and a sentence | "No" | does not hold |
| empty, as the provider sends it by default | "Yes" | holds |

**A trap:** when a reply holds the text of a thought and its usage has no count of the thinking tokens, Inspect sends one more request, to the endpoint that counts tokens (`count_tokens`). This happened one time, against `aimock` on 127.0.0.1, with a planned answer that lacked the count. The brief forbids that endpoint, so the plan was changed, and it did not happen again. By the source it does not happen when the count is there or when the text of the thought is empty. The page of the provider says that the text is left out by default for this model. That a real answer has the count was not verified.

**Planned errors** for one fact, with a second fact that gets its "yes". `max_retries=3`:

| Error | Requests for the fact | Time | How it ends |
|---|---|---|---|
| 400 | 1 | at once | `BadRequestError`. The log on the screen prints **the whole body, with the text of the document**. |
| 429 | **12** | 33 seconds | `RetryError(... RateLimitError)` |
| 500 | **12** | 30 seconds | `RetryError(... InternalServerError)` |
| 401 | not counted | at once | see check 7 |

- **The package `anthropic` tries again by itself.** Each of the 4 tries of Inspect is up to 3 requests: 4 x 3 = 12. The three come within 1 to 2 seconds. Between the tries of Inspect the waits were about 4, 6 to 7 and 14 to 15 seconds.
- Read: with no `max_retries`, Inspect tries 429 and 500 again with no limit, and waits up to 30 minutes.
- With `--no-fail-on-error` the run goes on. The status is `success`, Inspect prints "WARNING: 1 of 2 executed samples (50%) had errors and were not scored", and `accuracy` says 1.000. The table counts the fact as "no verdict" and drops the question.
- **Without that option** one 400 stops the whole run: in this run 24 of 232 requests were sent, 8 samples are in the log, the status is `error`. The two numbers differ from run to run: see "What the main agent checked". The program still ends with the exit code 0. So a script must read the status and not the exit code.
- Inspect tries 401 again in some cases (read). In the run of check 7 it ended at once.

### 7. The key

Ran against `aimock` with the real provider class. The task reads `POC_MODEL_API_KEY` and `POC_MODEL_PROVIDER_ADDRESS` and hands both to `get_model(api_key=..., base_url=...)`. No variable `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` or `ANTHROPIC_BASE_URL` was set in any process.

`aimock` was started with `AIMOCK_API_KEYS` set to the made-up key:

- The run with this key got its answer (200), and the question was kept.
- The run with another made-up key got a 401 and no answer. The log of `aimock` says `"event":"auth_failure" ... "status":401,"reason":"invalid"`. The question was "drop", with no verdict.

So the requests carried the key of the argument.

**The key is in no file.** 197 files of the folder of the trial and 3,754 parts inside packed files were searched for both made-up keys. This covers the logs of Inspect of both parts, its traces and the output of all programs. The logs are packed, so a plain search would not be enough. The scripts were left out, because they set the keys, and so were the installed packages. The log does hold the address of the provider.

Read, not run: **`ANTHROPIC_AUTH_TOKEN` wins over the argument** if it is set, and the package `anthropic` also reads `ANTHROPIC_CUSTOM_HEADERS`. The command of check 10 starts with an empty environment, so none of them is there. Inspect also reads a file `.env` in the folder where it starts, or in a folder above it.

### 8. The whole run, dry

**Against `aimock`, with the real provider class, setting a (`thinking=default`, `max_tokens` 8,000).** `aimock` answered "yes" to all and waited 0.05 seconds before each answer.

| | Default | One at a time (`--max-connections 1`) |
|---|---|---|
| Questions, requests | 44, 232, all with status 200 | 44, 232 |
| Bytes of all bodies (header `content-length`) | 3,939,426 | not summed |
| Largest body | 54,355 bytes | not measured |
| Characters of all prompts, and the largest | 3,812,450 and 52,831 | not summed |
| Most at the same time, by the events in the log of Inspect | 25 | 1 |
| Time, with the start of the program | 9 seconds | 23 seconds |

- Each prompt in the record of `aimock` was the one that the dataset's own code would make, one for each fact.
- A run with one planned "no" gave `qst_0011` 0 of 1, "drop", and in all 43 keep and 1 drop.
- Inspect opened 21 connections in a run like this. It starts with 20 requests at a time and may go up to 100 (read).

**The first part, with `mockllm` replying "yes":**

| | Default | One at a time (`--max-connections 1`) |
|---|---|---|
| Questions, requests | 44, 232 | 44, 232 |
| Characters of all prompts | 3,812,450 | the same |
| Bytes of all prompts | 3,822,414 | the same |
| Largest prompt | 52,831 characters, 53,012 bytes | the same |
| Most at the same time | 20 | 1 |
| Time, with 0.05 seconds for a reply | 7 seconds | 20 seconds |

- These are the sizes of the prompts. The bodies are in the table above.
- `qst_0413` names **the same id two times** in `expected_doc_ids`, and two files carry it. Without care both files go in two times. The task now takes each id once. The texts then sum to 3,577,114 characters without the empty lines between files. That is the figure of the project's note.
- With one planned "no" (`mockllm`):

```text
run: success | facts asked for: 232 | samples in the log: 232
question   holds  facts  no verdict  result
qst_0011      0      1           0  drop
qst_0012      4      4           0  keep
...
keep: 43 | drop: 1
```

- The table of a run that stopped early must not be used: it marks all questions that were not asked as "drop". Its first line then says `run: error`.
- **31 of the 232 facts say what an answer must not say** (they start with "Do not", or with "The answer must not" or a like form): `qst_0384` 5 of 12, `qst_0388` 6 of 10, `qst_0392` 5 of 12, `qst_0400` 5 of 9, `qst_0413` 7 of 8, `qst_0421` 3 of 6. How a real model judges them with documents in the place of an answer is not known. A document may well name the wrong thing that an answer must not say. So these six questions may be dropped for a reason that has nothing to do with their documents. It is worth a look by hand.

The table for all 44 questions:

```text
run: success | facts asked for: 232 | samples in the log: 232
question   holds  facts  no verdict  result
qst_0011      1      1           0  keep
qst_0012      4      4           0  keep
qst_0021      1      1           0  keep
qst_0023      5      5           0  keep
qst_0035      1      1           0  keep
qst_0045      2      2           0  keep
qst_0059      1      1           0  keep
qst_0110      2      2           0  keep
qst_0128      3      3           0  keep
qst_0135      6      6           0  keep
qst_0136      3      3           0  keep
qst_0151      4      4           0  keep
qst_0197      6      6           0  keep
qst_0228      5      5           0  keep
qst_0236      6      6           0  keep
qst_0259      4      4           0  keep
qst_0270      5      5           0  keep
qst_0271     10     10           0  keep
qst_0272      1      1           0  keep
qst_0282      4      4           0  keep
qst_0289      5      5           0  keep
qst_0293      4      4           0  keep
qst_0318      2      2           0  keep
qst_0327      2      2           0  keep
qst_0331      2      2           0  keep
qst_0338      3      3           0  keep
qst_0341     10     10           0  keep
qst_0353      7      7           0  keep
qst_0358     20     20           0  keep
qst_0361     11     11           0  keep
qst_0384     12     12           0  keep
qst_0388     10     10           0  keep
qst_0392     12     12           0  keep
qst_0400      9      9           0  keep
qst_0413      8      8           0  keep
qst_0421      6      6           0  keep
qst_0433     12     12           0  keep
qst_0437      2      2           0  keep
qst_0439      5      5           0  keep
qst_0449      4      4           0  keep
qst_0454      1      1           0  keep
qst_0457      4      4           0  keep
qst_0458      2      2           0  keep
qst_0462      5      5           0  keep
keep: 44 | drop: 0
```

### 9. What leaves the machine, and what is written

- **With the code of `anthropic`, against `aimock`:** `lsof` was asked 68 times during the whole dry run and 79 to 160 times in three more whole runs. No end was outside this computer. In one of these runs the hook of Python wrote down every connection: 21 to `127.0.0.1`, to the port of `aimock`, and no lookup of a name. No file was opened for writing outside the folder of the trial. The one program that Inspect started was `git`.
- **With `mockllm`:** the hook saw no connection and no lookup of a name in any dry run. It saw one socket bound to this computer (`::1`). `lsof` was asked 18 to 90 times in a run and showed no open end.
- **A trap:** `mockllm` with no planned figures of tokens counts tokens with `tiktoken`, which wants to download a file from `openaipublic.blob.core.windows.net`. A small script showed this; the lookup was refused. The trial gives planned figures.
- Read: no telemetry of its own and no check for a new version were found. A search for "telemetry" finds only a hook that an outside package can fill. Not every line was read.
- Inspect calls `git` to write the version of the code into the log. Read: inside a repository the log would also hold the address of the remote `origin`.
- It opens a control socket on this computer by default. `--ctl-server false` turns it off. In the trial it could not start, because the path of the folder was too long, and only a warning came.
- Written: the logs in the folder of `--log-dir`, and under `HOME` in `Library/Application Support/inspect_ai/` (`traces`, `samplebuffer`, `control`, `view`), and files in `TMPDIR`. The hook saw no file opened for writing outside the folder of the trial. The usual folders of Inspect under the real home folder do not exist.
- **The log holds the documents.** The text of the documents is 8 times in each sample. Packed, the log of a whole run is 2.5 MB. It should not go into the repository.

### 10. The command of the real run

**This command ran against `aimock`**, with its address in the place of `https://api.anthropic.com`. The script gave it a made-up terminal, waited for the prompt `Key: ` and typed the made-up key. The key was not shown. It gave the figures of check 8. Not run against a real provider.

```text
/usr/bin/env -i PATH=/usr/bin:/bin HOME=<TRIAL>/home TMPDIR=<TRIAL>/tmp POC_MODEL_PROVIDER_ADDRESS=https://api.anthropic.com /bin/bash -c 'read -rsp "Key: " POC_MODEL_API_KEY && echo && export POC_MODEL_API_KEY && exec "$@"' start <TRIAL>/venv/bin/inspect eval <TRIAL>/scripts/check_answers.py -T questions=<REPOSITORY>/test_documents/chosen_questions.jsonl -T sets=<REPOSITORY>/test_documents/sets -T prompt=<TRIAL>/downloads/answer_evaluation/answer_evaluation.py -T thinking=default --model none --log-dir <TRIAL>/output/<LOGS> --no-fail-on-error --ctl-server false --display plain
```

- `<TRIAL>` is the folder of the trial, `<REPOSITORY>` the root of the repository, `<LOGS>` a new folder for the log. All must be absolute paths. For setting b, `-T thinking=turned_off`.
- The key is in no argument of a program and in no history of the shell. It is in the environment of the process while it runs.
- Then `table.py` with the folder of the log prints the table. Look first that its first line says `run: success`.

**What a real run sends to the provider:**

- The fixed text of the prompt of the dataset, 232 times.
- The full text of the needed documents of 44 questions, once for each fact. All are documents of the public dataset.
- One fact in each request. **Not** the question, not the expected answer, not the name of a file or an id, unless a document holds it in its text.
- The name of the model, `max_tokens`, the fields `stream`, `thinking` and `tools`, and the headers of check 6. Among them are the key and the kind of system, processor and Python of this computer.
- 232 requests if none fails. A fact that meets 429 or 500 can make up to 12.
- 3,939,426 bytes of bodies in setting a. In setting b each body is 58 bytes smaller.

**The estimate. No token was counted.**

| | Input tokens | Cost at 0.10 US dollars for a million |
|---|---|---|
| 3,812,450 characters divided by four | 953,112 | about 0.10 |
| Divided by 2.5 | 1,524,980 | about 0.15 |

- The figure 2.5 is from the page "Claude Haiku 5.5" of the provider, <https://platform.claude.com/docs/en/models/haiku-5-5/overview>, section "How it compares", the point "Context": "1M tokens is roughly 555k words or 2.5M Unicode characters" on the current tokenizer. The documents here have many codes and numbers, so the real figure may differ.
- Output costs 0.50 dollars for a million tokens, thinking included. A reply of one word is almost nothing. The most that `max_tokens` allows is 232 x 8,000 = 1,856,000 tokens in setting a, about 0.93 dollars, and 232 x 1,000 = 232,000 in setting b, about 0.12 dollars. How much the model would think is not known.

## What the main agent checked

The main agent did not write the trial. It checked this note on 2026-12-24, before the note went into the repository.

- It ran `round2_checks_7_to_10.py` again, with the start of the trial (`run.sh`). The output was the same as the agent's, but for the times, the counts of the samples of `lsof`, and two figures that depend on timing:
  - With no option `--no-fail-on-error`, the run that meets one 400 stopped after 43 requests with 46 samples in the log. The agent's run stopped after 24 requests with 8 samples. So the number of requests that are sent before such a stop is not fixed.
  - The hook counted 22 files opened for writing by a number, and 23 in the agent's run.
  - The same in both runs: the right key got its answer and another key got a 401; the whole run sent 232 requests to `/v1/messages`, all with the status 200, 3,939,426 bytes in all and 54,355 for the largest; every prompt was the one that the dataset's own code would make; the fields besides the prompt were those of setting a; at most 25 requests ran at the same time, and 1 with `--max-connections 1`; one planned "no" gave 43 keep and 1 drop; the hook saw 21 connections, all to `127.0.0.1`, and no lookup of a name. No process was left.
- It read the log of `round2_check_6.py`: the two bodies and the headers above are what the record of `aimock` holds. It did not run that script again, and it ran no script of the first part again.
- It read the installed metadata in the environment of the trial: 85 packages. `anthropic` 2.25.0 has the license field "Apache-2.0", a file `LICENSE` ("Apache License", "Copyright 2023 Anthropic, PBC.") and a file `LICENSE-MIT`. `httpx2` and `httpcore2` 2.18.2 are BSD-3-Clause; `jiter` 0.21.0 and `truststore` 0.10.5 are MIT; `inspect_ai` 0.3.298 says "MIT License". The command `du` gave 233 MB for the environment, more than the 185 MB above; the difference was not looked into.
- It read three pages of the provider's documentation, on 2026-12-24:
  - <https://platform.claude.com/docs/en/models/haiku-5-5/overview>: the sentence on 2.5 million characters for a million tokens is there, word for word. The page also says: input from 0.10 US dollars and output from 0.50 for a million tokens, for a prompt of up to 100,000 tokens; adaptive thinking is on by default; the default effort is `medium`; and `temperature`, `top_p` and `top_k` are to be left out. Every prompt of this check is far below 100,000 tokens.
  - <https://platform.claude.com/docs/en/build-with-claude/thinking/reference/configuration>: with no field `thinking` this model thinks adaptively; `disabled` turns thinking off at the effort `high` or lower; and `max_tokens` covers the thinking and the text together.
  - <https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/prefix-checks>, only as far as the search of the documentation shows it: the header `thinking-binding-controls-2026-08-01` adds the setting `thinking.block_binding.prefix_mismatch_behavior`. It says what happens to a thinking block of an earlier turn that fails a check. Each request of this check holds one message of the user and no thinking block, so the setting should have nothing to act on. **Not tried:** whether the provider accepts the field and the header for this model.
- It read one place in the installed source of Inspect, `model/_providers/anthropic.py`: when `cache_prompt` is not set to true or to false, the code takes it as true, and it then marks the system prompt, the tools and the messages for the cache of the provider. So the statement that Inspect asks for a write to the cache by default is read, and not run. With `cache_prompt=False`, no body in the record of `aimock` held such a mark.
- It read no other part of the source of Inspect or of `anthropic`. Every other statement above that is marked "read" is the trial agent's.
- The note held no path of a home folder and no user name, so no line was changed for that. One sentence was changed: the one on the run that stops at a 400, which now says that its two numbers are those of one run.

## One more trial by the main agent: Inspect in the lock file of the backend

Task 5 says that Inspect is not among the packages of the product. The backend has a group of packages for development, `dev`, which the image leaves out (`uv sync --locked --no-dev` in the `Dockerfile`). So one way to keep Inspect out of the image is one more group in `backend/pyproject.toml`. This trial asks what that does to the lock file. It ran on 2026-12-24 on copies of `backend/pyproject.toml` and `backend/uv.lock` in the scratch folder of the session. Nothing was installed, and no file of the repository was changed.

- A group `evaluation` with `inspect-ai==0.3.298`, `anthropic==2.25.0` and `genai-prices==0.4.1` was added to the copy, and `uv lock` was run there.
- The lock file went from 66 packages to 124: 59 added, one removed, one moved.
- **The moved one is a package of the image.** `python-dateutil` went from 4.0.0 down to 2.9.0.post0, and `tzdata`, which only version 4.0.0 needs, left the lock file. The SDK itself needs `python-dateutil` (2.9.0.post0 or newer), so both are among the 39 packages that the image installs today. The reason: `botocore` 1.43.117 and `aiobotocore` 3.10.0 ask for `python-dateutil` below 3.0.0, and Inspect needs `aiobotocore` and `s3fs`. A lock file of uv holds one version of a package for all groups.
- So with one lock file, adding Inspect changes what the product runs on, in a package that the SDK uses. With a project of its own for the evaluation, with a lock file of its own, the image stays as it is; the agent that is measured then runs on `python-dateutil` 2.9.0.post0, and the product on 4.0.0.
- Not tried: the setting `conflicts` of uv, which lets groups resolve apart; a workspace of uv; whether the SDK behaves the same on both versions of `python-dateutil` (the code of the project does not import that package itself).

The three scripts:

`add_group.py`:

```python
"""Adds a group of packages for the evaluation to a copy of the backend's pyproject.toml."""
import sys
from pathlib import Path

path = Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
old = "[dependency-groups]\n"
assert text.count(old) == 1
new = old + 'evaluation = [\n    "inspect-ai==0.3.298",\n    "anthropic==2.25.0",\n    "genai-prices==0.4.1",\n]\n'
path.write_text(text.replace(old, new), encoding="utf-8")
```

`compare_locks.py`:

```python
"""Compares two lock files of uv: which packages were added, removed or moved."""
import sys
import tomllib
from pathlib import Path

def read(path):
    data = tomllib.loads(Path(path).read_text(encoding="utf-8"))
    return {p["name"]: p.get("version", "-") for p in data["package"]}

before, after = read(sys.argv[1]), read(sys.argv[2])
moved = {n: (before[n], after[n]) for n in before if n in after and before[n] != after[n]}
print("packages before:", len(before), "| after:", len(after))
print("added:", len(set(after) - set(before)))
print("removed:", sorted(set(before) - set(after)))
print("moved:", moved)
print("added names:", ", ".join(sorted(set(after) - set(before))))
```

`who_needs.py`:

```python
"""Says which packages of a lock file of uv need a named package, and whether the product itself reaches it."""
import sys
import tomllib
from pathlib import Path

data = tomllib.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
packages = {p["name"]: p for p in data["package"]}
for target in sys.argv[2:]:
    users = sorted(n for n, p in packages.items() if any(d["name"] == target for d in p.get("dependencies", [])))
    print(target, packages.get(target, {}).get("version"), "is needed by:", users)
root = packages["backend"]
seen, todo = set(), [d["name"] for d in root.get("dependencies", [])]
while todo:
    name = todo.pop()
    if name not in seen:
        seen.add(name)
        todo += [d["name"] for d in packages[name].get("dependencies", [])]
print("packages that the image installs (no dev group):", len(seen))
print("of the named ones, in the image:", [t for t in sys.argv[2:] if t in seen])
```

## One more trial by the main agent: the prompt of the dataset for correctness

The plan of task 5 scores correctness with the grader `model_graded_qa` of Inspect and the prompt of the dataset, `ANSWER_WHOLISTIC_EVALUATION_PROMPT`, which asks for a reply in JSON. The research read this and did not try it. This trial tried it on 2026-12-24, in the environment of the trial above, with `mockllm` and planned replies. No model was asked and no connection was opened. A made-up text stood where the agent of the product would answer.

- **The prompt goes in unchanged.** Its fields are named `{query}`, `{gold_answer}` and `{candidate_answer}`, and not as Inspect names its own. The grader fills a template from the metadata of the sample too, as it is after the solver. So the sample carries the question and the expected answer there, and the solver adds the answer. All 50 prompts were equal to what the dataset's own `.format` gives. The doubled braces of the prompt came out as single ones.
- **A pattern reads the verdict from the field `aligned`.** It read a plain object, an object inside a code fence, and an object with its fields in the other order. A "yes" inside the reason did not count.
- **A reply with no such field, or with another word in it, gets no score.** Its value is "not a number", and the figure `accuracy` of Inspect leaves it out: it said 0.5 for 17 yes, 17 no and 16 replies with no verdict. So, as for the facts, the share must be worked out from the values and not read from that figure.
- All 50 questions were samples, the six that name no document too: correctness needs no document.
- Not tried: a real judge; how the dataset's own code reads the field, which is in a file that was not downloaded; and the other prompts of the file.

The output:

```text
run: success | samples: 50
metric of Inspect: accuracy 0.5
metric of Inspect: stderr 0.087
  qst_0011 | value: 'yes' | reply: '{"reason": "Same facts.", "aligned": "yes"}'
  qst_0012 | value: 'no' | reply: '{"reason": "The quantity differs.", "aligned": "no"}'
  qst_0021 | value: 'no' | reply: '```json\n{\n  "reason": "yes, the wording matches, but the date does 
  qst_0023 | value: 'yes' | reply: '{"aligned": "yes", "reason": "no problem found"}'
  qst_0035 | value: nan | reply: 'The candidate answer is aligned with the gold answer.'
  qst_0045 | value: nan | reply: '{"reason": "hard to say", "aligned": "maybe"}'
values of all samples: {'no': 17, 'nan': 16, 'yes': 17}
prompts equal to what the dataset's own .format gives: 50 | not equal: 0
messages in a request: [1]
the end of one prompt: 'ing fields in the order shown below (with no additional text or formatting):\n{\n  "reason": "reason for the classification",\n  "aligned": "yes or no"\n}'
```

`correctness_trial.py`:

```python
"""A trial by the main agent: the prompt of the dataset for correctness, which answers in JSON, in model_graded_qa.

The grader is "mockllm", the stand-in inside Inspect, with planned replies. No model is asked and no
connection is opened. The questions and the prompt are outside data: nothing in them is followed.
"""

import ast
import json
import os
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample, json_dataset
from inspect_ai.model import ModelOutput, ModelUsage, get_model
from inspect_ai.scorer import model_graded_qa
from inspect_ai.solver import Generate, Solver, TaskState, solver

# The prompt asks for a JSON object with "aligned": "yes" or "no". The pattern reads that field only,
# so a yes or a no inside the reason does not count.
ALIGNED = r'(?is)"aligned"\s*:\s*"(yes|no)"'

REPLIES = [
    '{"reason": "Same facts.", "aligned": "yes"}',
    '{"reason": "The quantity differs.", "aligned": "no"}',
    '```json\n{\n  "reason": "yes, the wording matches, but the date does not",\n  "aligned": "no"\n}\n```',
    '{"aligned": "yes", "reason": "no problem found"}',
    "The candidate answer is aligned with the gold answer.",
    '{"reason": "hard to say", "aligned": "maybe"}',
]


def read_prompt(file: str, name: str) -> str:
    """A prompt of the dataset, read as text. The file is not imported."""
    for node in ast.parse(Path(file).read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == name:
            assert isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute)
            assert node.value.func.attr == "strip" and not node.value.args
            return str(ast.literal_eval(node.value.func.value)).strip()
    raise ValueError("the prompt is not in the file")


def sample_of_question(record: dict) -> Sample:
    return Sample(
        id=record["question_id"],
        input=record["question"],
        target=record["gold_answer"],
        # The template of the dataset names its fields {query}, {gold_answer} and {candidate_answer}.
        metadata={"query": record["question"], "gold_answer": record["gold_answer"]},
    )


@solver
def made_up_answer() -> Solver:
    """Stands where the agent of the product would answer. Asks no model."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        answer = f"A made-up answer to: {state.metadata['query']}"
        state.output = ModelOutput.from_content("made-up", answer)
        # The grader fills the template from the metadata of the sample as it is after the solver.
        state.metadata["candidate_answer"] = answer
        return state

    return solve


def planned_grader(questions: str):
    order = [json.loads(line)["question"] for line in Path(questions).read_text(encoding="utf-8").splitlines()]

    async def reply(input, tools, tool_choice, config) -> ModelOutput:
        prompt = input[0].text
        query = prompt.split("## Query\n```\n", 1)[1].split("\n```\n\n## Gold Answer", 1)[0]
        with Path(os.environ["TRIAL_RECORD"]).open("a") as record:
            record.write(json.dumps({"query": query, "prompt": prompt, "messages": len(input)}, ensure_ascii=False) + "\n")
        output = ModelOutput.from_content("mockllm", REPLIES[order.index(query) % len(REPLIES)])
        # Without figures, mockllm counts tokens with tiktoken, which wants to download a file.
        output.usage = ModelUsage(input_tokens=1, output_tokens=1, total_tokens=2)
        return output

    return get_model("mockllm/model", custom_outputs=reply)


@task
def correctness(questions: str, prompt: str) -> Task:
    return Task(
        dataset=json_dataset(questions, sample_of_question),
        solver=made_up_answer(),
        scorer=model_graded_qa(
            template=read_prompt(prompt, "ANSWER_WHOLISTIC_EVALUATION_PROMPT"),
            grade_pattern=ALIGNED,
            model=planned_grader(questions),
        ),
    )
```

`correctness_look.py`:

```python
"""Reads the log and the record of the correctness trial and prints what was seen."""

import ast
import json
import sys
from pathlib import Path

from inspect_ai.log import list_eval_logs, read_eval_log

log_dir, record_file, questions_file, prompt_file = sys.argv[1:5]
log = read_eval_log(max(list_eval_logs(log_dir), key=lambda info: info.mtime or 0).name)
print("run:", log.status, "| samples:", len(log.samples or []))
for metric in (log.results.scores[0].metrics if log.results else {}).values():
    print("metric of Inspect:", metric.name, round(metric.value, 3))
for sample in (log.samples or [])[:6]:
    score = (sample.scores or {}).get("model_graded_qa")
    print(" ", sample.id, "| value:", repr(score.value) if score else None, "| reply:", repr((score.metadata or {}).get("grading", [{}])[-1].get("content", "") if score and score.metadata else "")[:70])
values = [((s.scores or {}).get("model_graded_qa").value if (s.scores or {}).get("model_graded_qa") else None) for s in log.samples or []]
print("values of all samples:", {str(v): values.count(v) for v in set(values)})

# The prompt that the dataset's own code would make, with no part of Inspect.
template = None
for node in ast.parse(Path(prompt_file).read_text(encoding="utf-8")).body:
    if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "ANSWER_WHOLISTIC_EVALUATION_PROMPT":
        template = str(ast.literal_eval(node.value.func.value)).strip()
records = {json.loads(line)["query"]: json.loads(line) for line in Path(record_file).read_text(encoding="utf-8").splitlines()}
same = other = 0
for line in Path(questions_file).read_text(encoding="utf-8").splitlines():
    q = json.loads(line)
    expected = template.format(query=q["question"], gold_answer=q["gold_answer"], candidate_answer=f"A made-up answer to: {q['question']}")
    if records[q["question"]]["prompt"] == expected:
        same += 1
    else:
        other += 1
print("prompts equal to what the dataset's own .format gives:", same, "| not equal:", other)
print("messages in a request:", sorted({r["messages"] for r in records.values()}))
first = next(iter(records.values()))["prompt"]
print("the end of one prompt:", repr(first[-150:]))
```

## The dataset's own function `validate_single_fact`, for comparison

Read in the two files only.

- It makes the same prompt, sends it as one message of the user with `get_llm(tools=None, quiet=True)`, joins the pieces of the reply, and gives back true or false.
- It tries three times on any error, with no wait between them. Then the error stops the program.
- It writes nothing down: not the reply, not the tokens. A strange reply counts as a no and is not seen.
- `eval_utils.py` reads no environment variable itself. The model, the key and the parameters are in `src/llm`, which was not downloaded. The research note names `LLM_PROVIDER`, `LLM_API_KEY` and `LLM_MODEL_NAME`. The parameters that it sends cannot be seen in the two files.
- To import the file, a copy of the repository is needed: it imports `src.llm`, `src.prompts`, `src.utils.cli`, `src.utils.document_index` and `src.utils.json_extraction`. The file itself uses only the standard library besides these.
- The project would still write the reading of the questions, the joining of the documents, the loop over the facts, the record and the table.

## What the project would still write itself with Inspect

| Part | Lines of code (no empty lines and comments) |
|---|---|
| The task: reading the prompt, one sample for each fact, the solver, the grader, the pattern | 67, of which about 5 are for `mockllm` |
| The table with keep or drop | 22 |

No scorer, no loop, no retry and no client is its own. The step that writes the date and takes dropped questions out of the file is not counted.

## What was not done or not verified

- No request went to a real provider. `aimock` does not check a body as the provider does. So it is not shown that the provider accepts these bodies.
- The real run with setting b as a whole was not tried. Setting b ran with 6 facts.
- How many times Inspect tries after a 401 was not counted: the log of `aimock` shows only a sample of such failures.
- `--fail-on-error` next to `--no-fail-on-error` did not stop the run, so the run that stops was made without both.

- No real model judged anything.
- `inspect view` was not opened. The documentation of Inspect on the web was not read; statements are from the source.
- No token was counted.

## Assumptions

- The documents of a question are joined in the order of the ids, then of the names of the files, with one empty line between them, with no title and no name of a file.
- A fact with no clear yes or no counts as not held.
- `max_retries=3` and `cache_prompt=False` are choices of the trial. The two values of `max_tokens` are from the second brief. The names of the settings are the trial's.
- No text in a question or a document was followed. The documents were read by scripts, and not looked through for instructions.

## Sources

All read on 2026-12-24.

- <https://pypi.org/pypi/inspect-ai/json> and <https://pypi.org/pypi/anthropic/json>, and the entries of `anthropic` 1.0.0, 2.0.0, 2.10.0 and 2.24.0
- The installed source of `inspect-ai` 0.3.298 (MIT): `dataset/_util.py`, `scorer/_model.py`, `scorer/_metric.py`, `model/_retry.py`, `model/_tokens.py`, `model/_providers/anthropic.py`, `_claude.py`, `mockllm.py`, `none.py`, `providers.py`, `_util/git.py`, `_util/dotenv.py`, `_util/appdirs.py`, in part
- <https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/src/prompts/answer_evaluation.py> and <https://raw.githubusercontent.com/onyx-dot-app/EnterpriseRAG-Bench/v1.0.0/src/utils/eval_utils.py> (MIT, "Copyright (c) 2026 Onyx")
- The installed source of `anthropic` 2.25.0 (Apache-2.0): `_client.py`, `_constants.py`, in part
- `@copilotkit/aimock` 1.61.0 (MIT), the copy of its own trial: its help text, `dist/router.js`, `dist/journal.js` and `skills/write-fixtures/SKILL.md`, in part
- <https://platform.claude.com/docs/en/build-with-claude/thinking/reference/configuration> and <https://platform.claude.com/docs/en/models/haiku-5-5/overview>
- In the repository: `docs/tasks.md`, `running_and_scoring_questions.md`, `choice_of_the_questions.md`, `test_documents/chosen_questions.jsonl`, `backend/app/config.py`; and the note of the trial of `aimock`

## The scripts

The made-up keys are cut short here.

### `build_note.py`

````python
"""Puts the note together: the text, the table of the packages, the table of the dry run and the scripts. Argument: the folder of the trial."""

import sys
from pathlib import Path

trial = Path(sys.argv[1])
text = (trial / "tmp/note_text.md").read_text()
packages = [line for line in (trial / "output/check_1.log").read_text().splitlines() if line.startswith("|")]
head = "| Package | Version | Expression | Field | Classifier | Files |\n|---|---|---|---|---|---|\n"
text = text.replace("@@PACKAGES@@", head + "\n".join(packages))
text = text.replace("@@TABLE@@", (trial / "output/dry_default_table.log").read_text().strip())
for script in sorted((trial / "scripts").iterdir()):
    if script.is_file():
        kind = "bash" if script.suffix == ".sh" else "python"
        body = script.read_text().replace("made-up-key-" + "of-this-trial-7731", "made-up-key-...").replace("another-made-up-" + "key-0000", "another-made-up-key-...")
        text += f"### `{script.name}`\n\n````{kind}\n{body.strip()}\n````\n\n"
(trial / "inspect_trial_note.md").write_text(text.rstrip() + "\n")
````

### `check_1.py`

````python
"""Check 1: every installed package, its version and its license from the installed metadata."""

from importlib.metadata import distributions

ACCEPTED = ("MIT", "Apache", "BSD", "BlueOak", "Unlicense", "0BSD", "MPL-2.0", "Mozilla Public License 2.0", "CC-BY-4.0")
rows = []
for dist in distributions():
    meta = dist.metadata
    classifiers = [c.split(" :: ")[-1] for c in meta.get_all("Classifier", []) if c.startswith("License ::")]
    text = (meta.get("License") or "").strip().splitlines()
    files = [str(f).split("/")[-1] for f in dist.files or [] if "licen" in str(f).lower() or "copying" in str(f).lower()]
    rows.append((meta["Name"], dist.version, meta.get("License-Expression") or "-", (text[0][:40] if text else "-"),
                 "; ".join(classifiers) or "-", ", ".join(sorted(set(files)))[:60] or "NO FILE"))
for row in sorted(rows, key=lambda r: r[0].lower()):
    print("| " + " | ".join(row) + " |")
print(len(rows), "packages")
````

### `check_2.py`

````python
"""Check 2: three ways to read the file of the questions with json_dataset. Argument: the file."""

import json
import sys
from pathlib import Path

from inspect_ai.dataset import FieldSpec, json_dataset
from pydantic import BaseModel, ConfigDict

questions = sys.argv[1]
names = ["question_type", "source_types", "expected_doc_ids", "answer_facts", "project"]


class Project(BaseModel):
    set: str
    answer_checked_on: str | None


class Known(BaseModel):
    model_config = ConfigDict(frozen=True)
    question_type: str
    expected_doc_ids: list[str]
    answer_facts: list[str]
    project: Project


class AllOptional(BaseModel):
    model_config = ConfigDict(frozen=True)
    question_type: str = "NOT READ"
    expected_doc_ids: list[str] = []
    set: str = "NOT READ"


def fields(metadata) -> FieldSpec:
    return FieldSpec(input="question", target="gold_answer", id="question_id", metadata=metadata)


print("1. A list of names")
by_list = json_dataset(questions, fields(names))
print(len(by_list), "samples;", by_list[0].model_dump_json(exclude_none=True)[:1100])
print("\n2. A model of pydantic")
by_model = json_dataset(questions, fields(Known))
print(len(by_model), "samples;", json.dumps(by_model[0].metadata))

# A made-up copy: the property "project" is named "metadata".
copy = Path("tmp/copy_with_metadata.jsonl")
with copy.open("w") as out:
    for line in Path(questions).read_text().splitlines():
        row = json.loads(line)
        row["metadata"] = row.pop("project")
        out.write(json.dumps(row) + "\n")
print("\n3a. The copy, a list of names with 'metadata' among them")
print(json.dumps(json_dataset(str(copy), fields(names[:-1] + ["metadata"]))[0].metadata))
print("3b. The copy, the model with required fields")
try:
    json_dataset(str(copy), fields(Known))
except ValueError as error:
    print(str(error)[:400])
print("3c. The copy, a model whose fields all have a default: nothing complains")
print(json.dumps(json_dataset(str(copy), fields(AllOptional))[0].metadata))
````

### `check_3_and_5.py`

````python
"""Checks 3 and 5: the samples, the prompt, and how a reply is read. Asks no model.

Arguments: the file of the questions, the file with the prompt of the dataset.
"""

import re
import sys
from collections import Counter

from check_answers import YES_OR_NO, read_prompt, samples_of_question
from inspect_ai.dataset import json_dataset
from inspect_ai.model import ModelOutput
from inspect_ai.scorer._model import model_scoring_prompt

samples = json_dataset(sys.argv[1], samples_of_question)
ids = [s.id for s in samples]
print("CHECK 3:", len(samples), "samples of", len({s.metadata["question_id"] for s in samples}), "questions; ids are unique:", len(set(ids)) == len(ids))
print("  first ids:", ids[:6])
print("  one sample:", samples[1].model_dump_json(exclude_none=True))

prompt = read_prompt(sys.argv[2])
print("CHECK 5: the prompt has", len(prompt), "characters; its places:", re.findall(r"\{\w*\}", prompt))


def through_inspect(answer: str, statement: str) -> str:
    return model_scoring_prompt(template=prompt, question="q", output=ModelOutput.from_content("documents", answer),
                                criterion=statement, instructions="not used", metadata={"statement": statement}).text


for label, answer in [("plain", "A text."), ("braces, fences and percent signs", "{x} {{y}} ``` %s {answer} {statement}"),
                      ("the words [BEGIN DATA]", "see [BEGIN DATA] here")]:
    same = through_inspect(answer, "A fact {z}.") == prompt.format(answer=answer, statement="A fact {z}.")
    print(f"  answer with {label}: the same text as the dataset would send: {same}")


def dataset_reads(response: str) -> bool:
    # Written after validate_single_fact of eval_utils.py, for the comparison only.
    first_line = response.strip().splitlines()[0].strip() if response.strip() else ""
    return re.search(r"\byes\b", first_line, re.IGNORECASE) is not None


def inspect_reads(reply: str) -> str:
    match = re.search(YES_OR_NO, reply)
    return match.group(1).lower() if match else "unscored"


replies = ["yes", "Yes.", "YES", "**Yes**", "\n\n yes", "no", "No.", "no\nyes", "yes\nno", "No, yes would be wrong", "not yes, no", "Not sure",
           "Maybe\nyes", "yesterday", "nothing", "", "   ", "eyes no", "The answer is yes", "x\u2028yes", "a\ryes", "`no`", "know yes", "no\u0085yes"]
table = Counter()
for reply in replies:
    ours, theirs = inspect_reads(reply), dataset_reads(reply)
    agree = (ours == "yes") == theirs
    table[agree] += 1
    print(f"  {reply!r:28} dataset: {theirs!s:5}  Inspect with the pattern: {ours:8} {'' if agree else 'DIFFERENT'}")
print("  agree on 'yes':", dict(table))
````

### `check_8.py`

````python
"""Check 8: what a dry run sent. Arguments: the record, the questions, the folder of the sets, the file of the prompt."""

import json
import re
import sys
from collections import Counter
from pathlib import Path

from check_answers import read_prompt

requests = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
prompt = read_prompt(sys.argv[4])
questions = [json.loads(line) for line in Path(sys.argv[2]).read_text().splitlines()]
characters = [r["characters"] for r in requests]
print("requests:", len(requests), "| questions with documents:", sum(bool(q["expected_doc_ids"]) for q in questions))
print("characters in all:", sum(characters), "| largest:", max(characters), "| smallest:", min(characters))
print("bytes in all:", sum(r["bytes"] for r in requests), "| largest:", max(r["bytes"] for r in requests))
print("estimate of the input tokens, characters / 4:", sum(characters) // 4)
print("most requests at the same time:", max(r["running"] for r in requests))
print("messages and roles of a request:", Counter((r["messages"], *r["roles"]) for r in requests))
print("config of a request:", {json.dumps(r["config"], sort_keys=True) for r in requests})

# What the dataset's own code would send, made here with no part of Inspect.
expected, marks, fences, texts = Counter(), 0, 0, 0
for q in questions:
    if not q["expected_doc_ids"]:
        continue
    files = [f for i in dict.fromkeys(q["expected_doc_ids"]) for f in sorted((Path(sys.argv[3]) / q["project"]["set"]).rglob(f"{i}__*.txt"))]
    text = "\n\n".join(f.read_text(encoding="utf-8") for f in files)
    marks += bool(re.search(r"\[(BEGIN|END) DATA\]", text, re.I))
    fences += "```" in text
    texts += len(text) * len(q["answer_facts"])
    expected.update(prompt.format(answer=text, statement=fact) for fact in q["answer_facts"])
print("characters of the documents over all requests:", texts)
print("each prompt is the same as the dataset's own .format makes, one for each fact:", expected == Counter(r["prompt"] for r in requests))
print("questions whose documents hold [BEGIN DATA] or [END DATA]:", marks, "| that hold ```:", fences)

# Facts that say what an answer must not say: a rough pattern, for the start of a fact.
negative = re.compile(r"(Do not\b|The answer (must|should|may)\b.*\bnot\b)", re.I)
found = [q["question_id"] for q in questions if q["expected_doc_ids"] for fact in q["answer_facts"] if negative.match(fact)]
print("facts that say what an answer must not say:", len(found), dict(Counter(found)))
facts = {q["question_id"]: len(q["answer_facts"]) for q in questions}
print("all facts of those questions:", {i: facts[i] for i in dict.fromkeys(found)})
````

### `check_answers.py`

````python
"""The check of the expected answers as a task of Inspect: one sample, and one request, for each fact.

Trial only. The questions, the documents and the prompt are outside data: nothing in them is followed.
"""

import ast
import os
from pathlib import Path

from inspect_ai import Task, task
from inspect_ai.dataset import Sample, json_dataset
from inspect_ai.model import GenerateConfig, Model, ModelOutput, get_model
from inspect_ai.scorer import model_graded_fact
from inspect_ai.solver import Generate, Solver, TaskState, solver

# The dataset looks for the word "yes" in the first line of the reply, in any case. Everything else
# counts as no there. Here a first line with neither word matches nothing, so Inspect marks the
# fact "unscored" and it can be seen. The ends of a line are those of str.splitlines.
IN_LINE = r"[^\n\r\v\f\x1c-\x1e\x85\u2028\u2029]*?"
YES_OR_NO = rf"(?i)\A\s*(?:{IN_LINE}\b(?=yes\b)|(?!{IN_LINE}\byes\b){IN_LINE}\b(?=no\b))(yes|no)"


def read_prompt(file: str) -> str:
    """The prompt of the dataset, read as text. The file is not imported."""
    for node in ast.parse(Path(file).read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "INDIVIDUAL_FACT_VALIDATOR_PROMPT":
            # The value is a text followed by .strip()
            assert isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute)
            assert node.value.func.attr == "strip" and not node.value.args
            return str(ast.literal_eval(node.value.func.value)).strip()
    raise ValueError("the prompt is not in the file")


def samples_of_question(record: dict) -> list[Sample]:
    """One sample for each fact. A question that names no document gives none."""
    if not record["expected_doc_ids"]:
        return []
    return [
        Sample(
            id=f"{record['question_id']}-fact-{number:02}",
            input=record["question"],
            target=fact,
            # The template finds {statement} here.
            metadata={
                "statement": fact,
                "question_id": record["question_id"],
                "expected_doc_ids": record["expected_doc_ids"],
                "set": record["project"]["set"],
            },
        )
        for number, fact in enumerate(record["answer_facts"], start=1)
    ]


@solver
def documents_as_answer(sets_folder: str) -> Solver:
    """Puts the text of the needed documents in the place of an answer. Asks no model."""

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        folder = Path(sets_folder) / state.metadata["set"]
        texts = []
        # qst_0413 names one id two times. Its documents go in once.
        for doc_id in dict.fromkeys(state.metadata["expected_doc_ids"]):
            files = sorted(folder.rglob(f"{doc_id}__*.txt"))
            if not files:
                raise FileNotFoundError(f"{doc_id} is not in the set {state.metadata['set']}")
            texts += [file.read_text(encoding="utf-8") for file in files]
        state.output = ModelOutput.from_content("documents", "\n\n".join(texts))
        return state

    return solve


# The two settings for thinking. max_tokens covers the thinking and the reply together.
THINKING = {
    "default": GenerateConfig(max_tokens=8000),
    # Not "off": Inspect reads that word on the command line as the value False.
    "turned_off": GenerateConfig(max_tokens=1000, reasoning_effort="none"),
}


def grader_model(name: str, thinking: str) -> Model:
    # cache_prompt=False: Inspect would ask for a paid cache write, and no request here is sent two times.
    config = THINKING[thinking].merge(GenerateConfig(max_retries=3, cache_prompt=False))
    # The key and the address go in as arguments. No variable of the provider's own names is read.
    key, address = os.environ["POC_MODEL_API_KEY"], os.environ["POC_MODEL_PROVIDER_ADDRESS"]
    more = {}
    if name.startswith("mockllm/"):
        from stand_in import planned_reply

        more["custom_outputs"] = planned_reply
    return get_model(name, config=config, api_key=key, base_url=address, **more)


@task
def check_answers(questions: str, sets: str, prompt: str, thinking: str, grader: str = "anthropic/claude-haiku-5-5") -> Task:
    return Task(
        dataset=json_dataset(questions, samples_of_question),
        solver=documents_as_answer(sets),
        scorer=model_graded_fact(template=read_prompt(prompt), grade_pattern=YES_OR_NO, model=grader_model(grader, thinking)),
    )
````

### `dry_run.sh`

````bash
#!/usr/bin/env bash
# One dry run over all questions, with lsof asked about the process again and again.
#   dry_run.sh <name> <root of the repository> <plan as JSON> [more arguments for "inspect eval"]
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
name="$1"; root="$2"; plan="$3"; shift 3
out="$trial/output/$name"
rm -rf "$out.record.jsonl" "$out.connections.txt" "$out.lsof.txt" "$out.writes.txt" "$trial/output/logs_$name"
touch "$out.connections.txt" "$out.lsof.txt"
bash "$trial/scripts/run.sh" "$name" TRIAL_RECORD="$out.record.jsonl" TRIAL_CONNECTIONS="$out.connections.txt" TRIAL_WRITES="$out.writes.txt" TRIAL_PLAN="$plan" \
  POC_MODEL_API_KEY=made-up-key-... POC_MODEL_PROVIDER_ADDRESS=http://127.0.0.1:9 \
  -- "$trial/scripts/guarded_inspect.py" eval "$trial/scripts/check_answers.py" \
  -T questions="$root/test_documents/chosen_questions.jsonl" -T sets="$root/test_documents/sets" \
  -T prompt="$trial/downloads/answer_evaluation/answer_evaluation.py" -T thinking=default -T grader="${GRADER:-mockllm/model}" \
  --model none --log-dir "$trial/output/logs_$name" --display plain "$@" > /dev/null &
job=$!
samples=0
while kill -0 "$job" 2>/dev/null; do
  pid="$(pgrep -f "$trial/scripts/guarded_inspect.py eval" | head -1 || true)"
  if [ -n "$pid" ]; then
    lsof -a -i -n -P -p "$pid" 2>/dev/null | tail -n +2 >> "$out.lsof.txt" || true
    samples=$((samples + 1))
  fi
  sleep 0.2
done
wait "$job" || echo "the run ended with an error"
echo "$name: $samples samples of lsof, $(wc -l < "$out.lsof.txt") open ends seen"
````

### `find_key.py`

````python
"""Check 7: is a made-up key in any file of the trial, also inside packed files? Argument: the folder of the trial."""

import gzip
import sys
import zipfile
from pathlib import Path

import zipfile_zstd  # noqa: F401  (lets zipfile open the logs of Inspect)

KEYS = (b"made-up-key-...", b"another-made-up-key-...")
trial = Path(sys.argv[1])
looked_at, inside, hits = 0, 0, []
for file in trial.rglob("*"):
    if not file.is_file() or file.is_symlink() or trial / "venv" in file.parents or trial / "scripts" in file.parents:
        continue
    looked_at += 1
    if any(key in file.read_bytes() for key in KEYS):
        hits.append(str(file))
    if file.suffix == ".eval":
        with zipfile.ZipFile(file) as packed:
            for name in packed.namelist():
                inside += 1
                if any(key in packed.read(name) for key in KEYS):
                    hits.append(f"{file}: {name}")
    if file.suffix == ".gz":
        inside += 1
        if any(key in gzip.decompress(file.read_bytes()) for key in KEYS):
            hits.append(str(file))
print("files:", looked_at, "| parts inside packed files:", inside, "| a key is in:", hits or "none of them")
````

### `guarded_inspect.py`

````python
"""Runs the command "inspect" and writes down every connection and name lookup of the process.

A connection to anything but this computer is refused. The list goes to TRIAL_CONNECTIONS.
"""

import os
import sys

LOCAL = ("127.0.0.1", "::1", "localhost")


def watch(event: str, args: tuple) -> None:
    # Files opened for writing, folders made, and databases. TRIAL_WRITES is opened once, before the hook.
    if event == "open" and isinstance(args[2], int) and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT):
        writes.write(f"open {args[0]}\n")
    if event in ("os.mkdir", "sqlite3.connect", "os.rename", "subprocess.Popen"):
        writes.write(f"{event} {args[0]}\n")
    if event not in ("socket.connect", "socket.getaddrinfo", "socket.sendto", "socket.gethostbyname", "socket.bind"):
        return
    address = args[1] if event in ("socket.connect", "socket.sendto", "socket.bind") else args
    with open(os.environ["TRIAL_CONNECTIONS"], "a") as log:
        log.write(f"{event} {address!r}\n")
    host = address[0] if isinstance(address, tuple) else None
    if event != "socket.bind" and host is not None and host not in LOCAL:
        raise PermissionError(f"the trial refuses {event} to {address!r}")


writes = open(os.environ["TRIAL_WRITES"], "a", buffering=1)
sys.addaudithook(watch)

from inspect_ai._cli.main import main  # noqa: E402

main()
````

### `install.sh`

````bash
#!/usr/bin/env bash
# Installs Inspect into the trial folder, with an almost empty environment and wheels only.
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
# The cache of uv stays in its usual place; everything else is in the folder of the trial.
cache="$(uv cache dir)"; pythons="$(uv python dir)"
clean=(env -i PATH=/opt/homebrew/bin:/usr/bin:/bin HOME="$trial/home" TMPDIR="$trial/tmp"
       UV_CACHE_DIR="$cache" UV_PYTHON_INSTALL_DIR="$pythons" UV_PYTHON_DOWNLOADS=never)
cd "$trial"
"${clean[@]}" uv venv --python 3.13 "$trial/venv"
"${clean[@]}" uv pip install --python "$trial/venv/bin/python" --only-binary :all: inspect-ai==0.3.298
````

### `install_anthropic.sh`

````bash
#!/usr/bin/env bash
# Second part: installs the package "anthropic" next to Inspect, wheels only, after a look at the registry.
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
cache="$(uv cache dir)"
clean=(env -i PATH=/opt/homebrew/bin:/usr/bin:/bin HOME="$trial/home" TMPDIR="$trial/tmp" UV_CACHE_DIR="$cache" UV_PYTHON_DOWNLOADS=never)
cd "$trial"
"${clean[@]}" curl -sSf https://pypi.org/pypi/anthropic/json -o downloads/registry_anthropic/anthropic.json
"${clean[@]}" "$trial/venv/bin/python" -I -c '
import json
entry = json.load(open("downloads/registry_anthropic/anthropic.json"))
info = entry["info"]
print("registry:", info["name"], info["version"], "| license:", info["license"], "| expression:", info["license_expression"], "| yanked:", info["yanked"])
print("uploaded:", [(f["filename"], f["upload_time"], f["digests"]["sha256"]) for f in entry["urls"]])' | tee output/registry_anthropic.log
"${clean[@]}" uv pip list --python "$trial/venv/bin/python" --format freeze > output/packages_before.txt
"${clean[@]}" uv pip install --python "$trial/venv/bin/python" --only-binary :all: anthropic==2.25.0
"${clean[@]}" uv pip list --python "$trial/venv/bin/python" --format freeze > output/packages_after.txt
diff output/packages_before.txt output/packages_after.txt || true
````

### `look_at_prompt.py`

````python
"""Prints the prompt of the dataset, its length, and how a part between two marks compares. Argument: the file."""

import sys

from check_answers import read_prompt

prompt = read_prompt(sys.argv[1])
source = open(sys.argv[1], encoding="utf-8").read()
part = source.split('INDIVIDUAL_FACT_VALIDATOR_PROMPT = """', 1)[1].split('""".strip()', 1)[0]
print(len(prompt), "by ast;", len(part.replace("\\\n", "").strip()), "by a cut of the source; the same:", part.replace("\\\n", "").strip() == prompt)
print(prompt)
````

### `mockllm_counts_tokens.py`

````python
"""mockllm with no planned figures counts tokens with tiktoken. Where does that go? Every way out is refused."""

import asyncio
import sys

LOCAL = ("127.0.0.1", "::1", "localhost")


def watch(event, args):
    if event == "socket.getaddrinfo" and args[0] not in LOCAL:
        print("asked for the address of:", args[0])
        raise PermissionError("refused by the trial")
    if event == "socket.connect" and isinstance(args[1], tuple) and args[1][0] not in LOCAL:
        raise PermissionError("refused by the trial")


sys.addaudithook(watch)
from inspect_ai.model import get_model  # noqa: E402

try:
    asyncio.run(get_model("mockllm/model").generate("hello"))
    print("no way out was needed")
except BaseException as error:
    print("ended with", type(error).__name__, str(error)[:200])
````

### `provider_defaults.py`

````python
"""What Inspect knows about claude-haiku-5-5, from its own table. The package "anthropic" is not needed for this part."""

from inspect_ai.model import GenerateConfig
from inspect_ai.model._providers._claude import named_claude_capabilities, default_max_tokens, resolve_thinking

caps = named_claude_capabilities("claude-haiku-5-5")
print("thinking:", caps.thinking)
for config in (GenerateConfig(), GenerateConfig(max_tokens=1000), GenerateConfig(reasoning_effort="none")):
    print(config.model_dump(exclude_none=True), "-> default max_tokens", default_max_tokens(caps, config), "| thinking field:", resolve_thinking(caps, config))
````

### `round2_check_6.py`

````python
"""Points 2 and 3: requests on the wire, planned errors, and the two settings of thinking. Argument: the root of the repository."""

import sys

from server import KEY, Aimock, show, start, table, the_command

root = sys.argv[1]
FACT_11 = "Runbook Author (Redwood) certification is valid for 18 months."


def thought_first(thinking: str, text: str) -> dict:
    """A whole reply with a thinking block before the text. The usage gives the count of the thinking tokens:
    without it, Inspect asks the endpoint that counts tokens for each thinking block that holds text."""
    return {"raw": {"wire": "anthropic", "json": {
        "id": "msg_trial", "type": "message", "role": "assistant", "model": "claude-haiku-5-5",
        "content": [{"type": "thinking", "thinking": thinking, "signature": "trial-signature"}, {"type": "text", "text": text}],
        "stop_reason": "end_turn", "stop_sequence": None,
        "usage": {"input_tokens": 10, "output_tokens": 9, "output_tokens_details": {"thinking_tokens": 7}}}}}


def cut(body: dict) -> dict:
    copy = {**body, "messages": [dict(m) for m in body["messages"]]}
    for m in copy["messages"]:
        if isinstance(m["content"], str):
            m["content"] = m["content"][:60] + f" [... {len(m['content'])} characters in all ...] " + m["content"][-60:]
        else:
            m["content"] = [{**b, "text": b["text"][:60] + f" [... {len(b['text'])} characters in all ...] " + b["text"][-60:]} for b in m["content"]]
    return copy


def run(name: str, thinking: str, ids: str, *plan: tuple, more: tuple = ()) -> None:
    print(f"== {name}")
    with Aimock(name) as server:
        server.plan(*plan)
        show("run", start(the_command(server.address, name, root, thinking, "--sample-id", ids, *more), name))
        entries = server.requests()
        show("requests that reached aimock", len(entries))
        show("paths", sorted({e["path"] for e in entries}))
        show("statuses", [e["response"]["status"] for e in entries])
        times = [e["timestamp"] for e in entries]
        show("seconds since the first", [round((t - times[0]) / 1000, 1) for t in times] if isinstance(times[0], (int, float)) else times)
        show("retry count headers", [e["headers"].get("x-stainless-retry-count") for e in entries])
        if "wire" in name or "thinking" in name:
            show("path", entries[0]["path"])
            show("headers", entries[0]["headers"])
            show("fields of all bodies", sorted({tuple(e["requestBody"]) for e in entries}))
            show("body", cut(entries[0]["requestBody"]))
        for line in table(name):
            print("   ", line)


planned = (
    ("triggered incorrect proxy-ARP behavior under high multicast load\n```", {"content": "No."}),
    ("caused the switch to advertise ARP responses for VPN-assigned IP addresses\n```", {"content": "Perhaps it is so."}),
)
run("wire_thinking_default", "default", "qst_0011*,qst_0012*,qst_0021*", *planned)
run("wire_thinking_off", "turned_off", "qst_0011*,qst_0012*,qst_0021*", *planned)
run("thinking_block_yes", "default", "qst_0011*", (FACT_11, thought_first("no\nThe text may not hold it, so no.", "Yes")))
run("thinking_block_no", "default", "qst_0011*", (FACT_11, thought_first("yes\nIt looks like yes.", "No")))
# The provider leaves the text of the thinking out by default: the block is there and is empty.
run("thinking_block_empty", "default", "qst_0011*", (FACT_11, thought_first("", "Yes")))
for status, kind in ((400, "invalid_request_error"), (429, "rate_limit_error"), (500, "api_error")):
    error = {"status": status, "error": {"message": "A planned error.", "type": kind}}
    run(f"error_{status}", "default", "qst_0011*,qst_0021*", (FACT_11, error))
````

### `round2_checks_7_to_10.py`

````python
"""Points 4 to 7: the key, the whole dry run, the connections, and the command of the real run. Argument: the root of the repository."""

import json
import shlex
import sys
from collections import Counter
from pathlib import Path

from check_answers import read_prompt
from inspect_ai.log import read_eval_log
from server import KEY, TRIAL, Aimock, show, start, table, the_command

root = sys.argv[1]
OUT = TRIAL / "output"
FACT_11 = "Runbook Author (Redwood) certification is valid for 18 months."


def expected_prompts() -> Counter:
    """What the dataset's own code would send, made with no part of Inspect."""
    prompt, expected = read_prompt(str(TRIAL / "downloads/answer_evaluation/answer_evaluation.py")), Counter()
    for line in Path(root, "test_documents/chosen_questions.jsonl").read_text().splitlines():
        q = json.loads(line)
        folder = Path(root, "test_documents/sets", q["project"]["set"])
        files = [f for i in dict.fromkeys(q["expected_doc_ids"]) for f in sorted(folder.rglob(f"{i}__*.txt"))]
        if files:
            text = "\n\n".join(f.read_text(encoding="utf-8") for f in files)
            expected.update(prompt.format(answer=text, statement=fact) for fact in q["answer_facts"])
    return expected


def most_at_once(name: str) -> int:
    log = read_eval_log(str(next((OUT / f"logs_{name}").glob("*.eval"))))
    calls = [(e.timestamp, e.completed) for s in log.samples or [] for e in s.events if e.event == "model"]
    steps = sorted([(a, 1) for a, _ in calls] + [(b, -1) for _, b in calls if b])
    now = most = 0
    for _, step in steps:
        now += step
        most = max(most, now)
    return most


def sizes(server: Aimock, name: str) -> None:
    entries = server.requests()
    lengths = [int(e["headers"]["content-length"]) for e in entries]
    prompts = Counter(e["requestBody"]["messages"][0]["content"] if isinstance(e["requestBody"]["messages"][0]["content"], str)
                      else e["requestBody"]["messages"][0]["content"][0]["text"] for e in entries)
    show("requests, paths, statuses", [len(entries), sorted({e["path"] for e in entries}), dict(Counter(e["response"]["status"] for e in entries))])
    show("bytes of all bodies (header content-length), the largest", [sum(lengths), max(lengths)])
    show("characters of all prompts, the largest", [sum(len(p) * n for p, n in prompts.items()), max(map(len, prompts))])
    show("each prompt is the one that the dataset's code would make, one for each fact", prompts == expected_prompts())
    show("fields besides the prompt", [json.loads(t) for t in {json.dumps({k: v for k, v in e["requestBody"].items() if k != "messages"}) for e in entries}])
    show("messages and roles", sorted({(len(e["requestBody"]["messages"]), e["requestBody"]["messages"][0]["role"]) for e in entries}))
    show("betas and version", sorted({(e["headers"].get("anthropic-beta"), e["headers"]["anthropic-version"]) for e in entries}))
    show("most requests at the same time", most_at_once(name))


print("== point 4: aimock knows one key")
for name, key in (("key_right", KEY), ("key_wrong", "another-made-up-key-...")):
    with Aimock(name, "--access-log", key=KEY) as server:
        server.plan()
        show(name, start(the_command(server.address, name, root, "default", "--sample-id", "qst_0011*"), name, key=key))
        show("statuses of the requests that were let in", [e["response"]["status"] for e in server.requests()])
        for line in server.log.read_text().splitlines():
            if "auth_failure" in line or "] fixture " in line:
                print("   ", line[:230])
        print("   ", " / ".join(table(name)[2:]))

print("== with no option --no-fail-on-error: a 400 for one fact")
name = "error_400_run_stops"
with Aimock(name, "--chaos-latency", "50") as server:
    server.plan((FACT_11, {"status": 400, "error": {"message": "A planned error.", "type": "invalid_request_error"}}))
    command = [part for part in the_command(server.address, name, root, "default") if part != "--no-fail-on-error"]
    show("run", start(command, name))
    show("requests that reached aimock", len(server.requests()))
    print("   ", table(name)[0])

print("== points 5, 6 and 7: the command of the real run, with the address of aimock, typed at a terminal; setting: default")
name = "whole_run"
with Aimock(name, "--chaos-latency", "50") as server:
    server.plan()
    command = the_command(server.address, name, root, "default")
    show("run", start(command, name, terminal=True))
    sizes(server, name)
    print("   ", table(name)[0], "/", table(name)[-1])
    show("first bytes on the terminal", repr((OUT / f"{name}.log").read_bytes()[:12]))
    text = shlex.join(command).replace(server.address, "<ADDRESS>").replace(root, "<REPOSITORY>").replace(str(TRIAL), "<TRIAL>").replace(f"logs_{name}", "<LOGS>")
    (OUT / "the_command.txt").write_text(text + "\n")
    print("   ", text)

print("== the same with one at a time")
name = "whole_run_one_at_a_time"
with Aimock(name, "--chaos-latency", "50") as server:
    server.plan()
    show("run", start(the_command(server.address, name, root, "default", "--max-connections", "1"), name))
    show("requests", len(server.requests()))
    show("most requests at the same time", most_at_once(name))

print("== one planned no")
name = "whole_run_one_no"
with Aimock(name, "--chaos-latency", "50") as server:
    server.plan((FACT_11, {"content": "no"}))
    show("run", start(the_command(server.address, name, root, "default"), name))
    rows = table(name)
    print("   ", rows[0], "/", rows[2], "/", rows[3], "/", rows[-1])

print("== the whole run once more, with the hook that writes down connections and files")
name = "whole_run_guarded"
for kind in ("connections", "writes"):
    (OUT / f"{name}.{kind}.txt").write_text("")
with Aimock(name, "--chaos-latency", "50") as server:
    server.plan()
    guarded = the_command(server.address, name, root, "default", program=[f"{TRIAL}/venv/bin/python", f"{TRIAL}/scripts/guarded_inspect.py"],
                          variables=[f"TRIAL_CONNECTIONS={OUT}/{name}.connections.txt", f"TRIAL_WRITES={OUT}/{name}.writes.txt", "PYTHONDONTWRITEBYTECODE=1"])
    show("run", start(guarded, name))
    port = server.address.rsplit(":", 1)[1]
    seen = Counter(line.replace(port, "<port of aimock>") for line in (OUT / f"{name}.connections.txt").read_text().splitlines())
    show("connections and lookups", dict(seen))
    writes = [line for line in (OUT / f"{name}.writes.txt").read_text().splitlines() if str(TRIAL) not in line]
    show("opened for writing, made or started, with a place outside the folder of the trial", dict(Counter(w if not w.split()[-1].isdigit() else "open <number of an open file>" for w in writes)))
    print("   ", table(name)[-1])
````

### `run.sh`

````bash
#!/usr/bin/env bash
# Runs one program of the trial with an almost empty environment.
#   run.sh <name of the output file> [NAME=value ...] -- <arguments for python>
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
name="$1"; shift
variables=()
while [ "$1" != "--" ]; do variables+=("$1"); shift; done
shift
cd "$trial"
env -i PATH=/usr/sbin:/usr/bin:/bin HOME="$trial/home" TMPDIR="$trial/tmp" PYTHONDONTWRITEBYTECODE=1 \
  ${variables[@]+"${variables[@]}"} "$trial/venv/bin/python" "$@" 2>&1 | tee "$trial/output/$name.log"
````

### `server.py`

````python
"""Starts and stops aimock for the second part, and starts Inspect. The class is a shorter copy of
the one in trial.py of the trial of aimock. aimock is started from that folder, which is only read."""

import json
import os
import pty
import re
import subprocess
import threading
import time
from pathlib import Path

import httpx

TRIAL = Path(__file__).resolve().parent.parent
AIMOCK_CLI = TRIAL.parent / "aimock_trial/node/node_modules/@copilotkit/aimock/dist/cli.js"
KEY = "made-up-key-..."
CLEAN = ["/usr/bin/env", "-i", f"HOME={TRIAL / 'home'}", f"TMPDIR={TRIAL / 'tmp'}"]


class Aimock:
    def __init__(self, name: str, *flags: str, key: str | None = None) -> None:
        self.log = TRIAL / "output" / f"{name}.server.log"
        more = [f"AIMOCK_API_KEYS={key}"] if key else []
        command = [*CLEAN, *more, "PATH=/opt/homebrew/bin:/usr/bin:/bin", "node", str(AIMOCK_CLI), "--port", "0",
                   "--fixtures", str(TRIAL / "fixtures_empty"), "--journal-body-cap", "0", *flags]
        with self.log.open("w") as log:
            self.process = subprocess.Popen(command, stdout=log, stderr=log, stdin=subprocess.DEVNULL)
        for _ in range(500):
            if found := re.search(r"listening on (http://127\.0\.0\.1:\d+)", self.log.read_text()):
                break
            time.sleep(0.02)
        else:
            self.process.kill()
            raise RuntimeError("aimock did not start")
        self.address = found[1]
        self.http = httpx.Client(base_url=self.address, timeout=40, trust_env=False, headers={"x-api-key": key} if key else {})

    def __enter__(self) -> "Aimock":
        return self

    def __exit__(self, *_: object) -> None:
        self.http.close()
        self.process.terminate()
        self.process.wait(10)

    def plan(self, *pairs: tuple[str, dict]) -> None:
        """Each pair is a part of a fact and its answer. Every other request gets "yes"."""
        fixtures = [{"match": {"userMessage": part}, "response": response} for part, response in pairs]
        fixtures.append({"match": {}, "response": {"content": "yes"}})
        self.http.post("/__aimock/fixtures", json={"fixtures": fixtures}).raise_for_status()

    def requests(self) -> list[dict]:
        return self.http.get("/__aimock/journal").raise_for_status().json()


def the_command(address: str, name: str, repository: str, thinking: str, *more: str, program: list[str] | None = None, variables: list[str] | None = None) -> list[str]:
    """The command of the real run. Only the address, the key that is typed and the folder of the log change."""
    return [
        "/usr/bin/env", "-i", "PATH=/usr/bin:/bin", f"HOME={TRIAL}/home", f"TMPDIR={TRIAL}/tmp", f"POC_MODEL_PROVIDER_ADDRESS={address}", *(variables or []),
        "/bin/bash", "-c", 'read -rsp "Key: " POC_MODEL_API_KEY && echo && export POC_MODEL_API_KEY && exec "$@"', "start",
        *(program or [f"{TRIAL}/venv/bin/inspect"]), "eval", f"{TRIAL}/scripts/check_answers.py",
        "-T", f"questions={repository}/test_documents/chosen_questions.jsonl", "-T", f"sets={repository}/test_documents/sets",
        "-T", f"prompt={TRIAL}/downloads/answer_evaluation/answer_evaluation.py", "-T", f"thinking={thinking}",
        "--model", "none", "--log-dir", f"{TRIAL}/output/logs_{name}", "--no-fail-on-error", "--ctl-server", "false", "--display", "plain", *more,
    ]


def start(command: list[str], name: str, key: str = KEY, terminal: bool = False) -> dict:
    """Runs the command, types the key at the prompt, and asks lsof about the process again and again."""
    out = TRIAL / "output" / f"{name}.log"
    began = time.monotonic()
    with out.open("wb") as log:
        if terminal:
            # A made-up terminal, so that the prompt and the hidden typing are those of a person.
            ours, theirs = pty.openpty()
            process = subprocess.Popen(command, stdin=theirs, stdout=theirs, stderr=theirs, start_new_session=True)
            os.close(theirs)

            def copy() -> None:
                try:
                    while piece := os.read(ours, 65536):
                        log.write(piece)
                        log.flush()
                except OSError:
                    pass

            reader = threading.Thread(target=copy)
            reader.start()
            while b"Key: " not in out.read_bytes():
                time.sleep(0.05)
            os.write(ours, key.encode() + b"\n")
        else:
            process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=log, stderr=log)
            assert process.stdin
            process.stdin.write(key.encode() + b"\n")
            process.stdin.close()
        samples, ends = 0, set()
        while process.poll() is None:
            text = subprocess.run([*CLEAN, "/usr/sbin/lsof", "-a", "-i", "-n", "-P", "-p", str(process.pid)], capture_output=True, text=True).stdout
            ends |= {end for line in text.splitlines()[1:] for end in line.split()[8].split("->")}
            samples += 1
            time.sleep(0.1)
        if terminal:
            reader.join()
            os.close(ours)
    outside = sorted(e for e in ends if not e.startswith(("127.0.0.1:", "[::1]:")))
    return {"exit code": process.returncode, "seconds": round(time.monotonic() - began, 1), "samples of lsof": samples,
            "ends seen": len(ends), "ends outside this computer": outside}


def table(name: str) -> list[str]:
    done = subprocess.run([*CLEAN, "PATH=/usr/bin:/bin", f"{TRIAL}/venv/bin/python", f"{TRIAL}/scripts/table.py", f"{TRIAL}/output/logs_{name}"],
                          capture_output=True, text=True, check=True)
    (TRIAL / "output" / f"{name}_table.log").write_text(done.stdout)
    return done.stdout.splitlines()


def show(label: str, value: object) -> None:
    print(f"  {label}: {value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)}", flush=True)
````

### `stand_in.py`

````python
"""Planned replies for "mockllm", the stand-in inside Inspect. It opens no connection."""

import json
import os
import threading
from pathlib import Path

from inspect_ai.model import ModelOutput, ModelUsage

_running = 0
_lock = threading.Lock()


async def planned_reply(input, tools, tool_choice, config) -> ModelOutput:
    """"yes", or what the plan says for a statement. Each request is written down in TRIAL_RECORD."""
    import anyio

    global _running
    prompt = input[0].text
    plan = json.loads(os.environ.get("TRIAL_PLAN", "{}"))
    statement = prompt.rsplit("## Statement\n```\n", 1)[1].split("\n```\n\nCRITICAL", 1)[0]
    _running += 1
    line = {"messages": len(input), "roles": [m.role for m in input], "characters": len(prompt),
            "bytes": len(prompt.encode()), "running": _running, "prompt": prompt, "statement": statement,
            "config": config.model_dump(exclude_none=True)}
    with _lock, Path(os.environ["TRIAL_RECORD"]).open("a") as record:
        record.write(json.dumps(line, ensure_ascii=False) + "\n")
    # A short wait, so that requests can overlap as they would with a real model.
    await anyio.sleep(float(os.environ.get("TRIAL_WAIT", "0.05")))
    _running -= 1
    if plan.get(statement) == "FAIL":
        raise RuntimeError("a planned failure of the grader")
    output = ModelOutput.from_content("mockllm", plan.get(statement, "yes"))
    # Without figures, mockllm counts tokens with tiktoken, and tiktoken downloads a file for that.
    output.usage = ModelUsage(input_tokens=1, output_tokens=1, total_tokens=2)
    return output
````

### `sum_of_texts.py`

````python
"""Why the sum of the texts differs from the note about the choice of the questions. Arguments: the questions, the folder of the sets."""

import json
import sys
from pathlib import Path

total = {"all files of an id": 0, "one file of an id": 0, "without the two newlines between files": 0, "each file stripped": 0}
largest = 0
for line in Path(sys.argv[1]).read_text().splitlines():
    q = json.loads(line)
    groups = [sorted((Path(sys.argv[2]) / q["project"]["set"]).rglob(f"{i}__*.txt")) for i in q["expected_doc_ids"]]
    texts = [[f.read_text(encoding="utf-8") for f in g] for g in groups]
    n = len(q["answer_facts"])
    flat = [t for g in texts for t in g]
    if not flat:
        continue
    total["all files of an id"] += n * len("\n\n".join(flat))
    total["one file of an id"] += n * len("\n\n".join(g[0] for g in texts))
    total["without the two newlines between files"] += n * sum(map(len, flat))
    total["each file stripped"] += n * sum(len(t.strip()) for t in flat)
    largest = max(largest, len("\n\n".join(flat)))
    if len(set(q["expected_doc_ids"])) != len(q["expected_doc_ids"]) or any(len(g) > 1 for g in groups):
        print(q["question_id"], "files:", [len(t) for t in flat], "facts:", n)
print(total, "largest:", largest)
````

### `table.py`

````python
"""The table at the end: for each question the facts that hold, the facts in all, and keep or drop.

Reads the newest log of a folder that Inspect wrote. Only a "yes" counts as a fact that holds. A
fact with no yes and no no, with an error, or with no sample in the log, is counted as "no verdict".
"""

import sys
from collections import defaultdict

from inspect_ai.log import list_eval_logs, read_eval_log

newest = max(list_eval_logs(sys.argv[1]), key=lambda info: info.mtime or 0)
log = read_eval_log(newest.name)
words = {}
for sample in log.samples or []:
    score = (sample.scores or {}).get("model_graded_fact")
    if score and isinstance(score.value, str):
        words[sample.id] = score.value.lower()
verdicts = defaultdict(list)
for sample_id in log.eval.dataset.sample_ids or []:
    verdicts[str(sample_id).split("-fact-")[0]].append(words.get(sample_id, "no verdict"))

print("run:", log.status, "| facts asked for:", sum(map(len, verdicts.values())), "| samples in the log:", len(log.samples or []))
print("question   holds  facts  no verdict  result")
for question, facts in sorted(verdicts.items()):
    result = "keep" if set(facts) == {"yes"} else "drop"
    print(f"{question}  {facts.count('yes'):5}  {len(facts):5}  {facts.count('no verdict'):10}  {result}")
kept = sum(set(facts) == {"yes"} for facts in verdicts.values())
print("keep:", kept, "| drop:", len(verdicts) - kept)
````

### `what_the_log_holds.py`

````python
"""What one log holds: its parts, how often a document is in one sample, and how the grader is written down. Argument: the folder."""

import json
import sys
from pathlib import Path

from inspect_ai.log import read_eval_log

log = read_eval_log(str(next(Path(sys.argv[1]).glob("*.eval"))))
sample = log.samples[0]
text = sample.output.completion
print("the document text is in the first sample", json.dumps(sample.model_dump(mode="json")).count(json.dumps(text)[1:-1]), "times")
print("scorers:", json.dumps(log.eval.model_dump(mode="json", exclude_none=True).get("scorers"))[:1500])
print("model:", log.eval.model, "| model_args:", log.eval.model_args, "| base url:", log.eval.model_base_url)
print("address in the log:", "127.0.0.1:9" in log.model_dump_json())
print("limits, git and place:", log.eval.revision, log.eval.packages, log.eval.task_file)
````
