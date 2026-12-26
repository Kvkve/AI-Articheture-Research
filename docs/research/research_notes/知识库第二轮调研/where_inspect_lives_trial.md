# A trial of where Inspect lives: one lock file or two (2026-12-26)

Everything ran on one computer, on 2026-12-26 (US Eastern Time), on copies of the commit `ac5e6fa`. No real model and no real key was used. No file of the repository was changed. "Read" means read and not run. `<HOME>` stands for the home folder.

## The result in short

1. **One lock file: yes.** The setting `conflicts` of uv does it. The image gets the same 41 packages as today, `python-dateutil` 4.0.0 and `tzdata` among them, and the full export for every platform is the same, hashes included. The lock file then holds `python-dateutil` in two versions. A developer types `uv sync --locked --group evaluation` in one form of the setting, and `uv sync --locked --no-dev --group evaluation` in the other. The main trap: a plain `uv run` in an environment with Inspect changes `python-dateutil` without an error.
2. **A project of its own: yes.** `evaluation/pyproject.toml` names the backend as a path dependency with `package = false`. uv reads the backend's list of packages from `backend/pyproject.toml`, so the list is in one place. The backend's files stay byte for byte the same. The *versions* are not shared: a fresh lock file moved 19 packages against the backend's. Begun from a copy of `backend/uv.lock`, it moved only `python-dateutil`. uv does not notice when the two drift apart later.
3. **Inspect and the SDK in one process: yes.** One sample ran to its end, in both environments. The solver, the tool of the agent and the grader ran on the same event loop. The answer and the whole `Answer.report` were read back from the log. The sample took 0.2 to 0.8 seconds, the whole call of `eval` 3.5 to 4.7.
4. **The backend's tests on `python-dateutil` 2.9.0.post0: no difference.** 492 passed, 27 skipped, 4 deselected, the same as on 4.0.0 in the same trial. No test differs.
5. **`genai-prices` 0.4.1: works in each way.** It adds one package. One made-up request was priced at 0.00089 US dollars, the same as by hand.
6. **Licenses: nothing to stop for.** One name is new against the two lists: `genai-prices`, MIT. Two packages have a newer version than in the note of 2026-12-24, with accepted licenses. The environment is 508 MB with the `dev` group, 276 MB without it, and 279 MB as a project of its own.

## The ways side by side

This is a list of facts, not a choice.

| | One lock file with `conflicts` | A project of its own |
|---|---|---|
| The image | The same 41 packages | Not touched at all |
| `backend/pyproject.toml` and `backend/uv.lock` | Both change. The lock file goes from 66 to 126 entries | No change |
| Lock files to keep | 1 | 2 |
| The other packages under the agent (`httpx`, `pydantic` and so on) | The same versions as the product, by the one lock file | The same only if the lock file begins from the backend's and is kept in step by hand or by a check of our own |
| `python-dateutil` under the agent that is measured | 2.9.0.post0 | 2.9.0.post0 |
| Tools for tests (`pytest`, `pytest-httpserver`) | From the group `dev`, in one of the two forms | Listed a second time |
| Trap | A plain `uv run` mixes the environment | Versions drift with no error |

## What was installed

New against the note of 2026-12-24 **and** the backend's lock file (`output/question_6_licenses.log`). The license was read from PyPI before the first install.

| Package | Version | License | |
|---|---|---|---|
| `genai-prices` | 0.4.1, of 2026-12-22 | MIT | new name |
| `regex` | 2026.12.25 | Apache-2.0 AND CNRI-Python | the note had 2026.12.23 |
| `rpds-py` | 2026.12.2 | MIT | the note had 2026.9.1 |

The versions named in the two sources were not read again. Everything else has a name and version that is in one of them.

- `inspect-ai` 0.3.298 of 2026-12-16 is still the newest on PyPI, and is not yanked. So the pin is the newest version.
- **One package of today's product has a license outside the list:** `mssql-python-odbc` says "Other/Proprietary License". It is in the backend's lock file and in `docs/sources.md` already. It was installed at the version of the lock file, 18.6.2.2, because every way includes the backend.
- A fresh lock file of question 2 would take newer versions, among them `mssql-python-odbc` 18.7.2.1 (same license) and `mssql-python` 1.20.0, whose metadata names no license. That lock file was made and **not** installed.

| Environment | Packages | Size (`du`) |
|---|---|---|
| What the image installs, on this Mac | 41 | 107 MB |
| Today's environment with `dev` | 63 | 345 MB |
| One lock file: product, `dev` and Inspect | 121 | 508 MB |
| One lock file: product and Inspect, no `dev` | 104 | 276 MB |
| A project of its own, with `pytest` | 111 | 279 MB |

`du` counts each file in full. uv may share the bytes with its cache on this disk, so the real use can be smaller. In the 508 MB, `playwright` alone is 137 MB.

**Downloads.** At the first install of the environment with Inspect uv said "Prepared 2 packages" and "Installed 121 packages": two were fetched and the rest came from its cache. uv did not say which two or how large. Its cache grew from 666 to 668 MB in that step. Nothing but packages was downloaded: no runtime of the SDK, no browser, no Python.

## Method

- **Every program of others ran with an almost empty environment, from its first run on.** The coordinator added this rule while the trial was still in the reading phase. Nothing had been started with the full environment by then, except `uv --version`, `uv cache dir` and tools of the system.

| Program | Started by | Variables |
|---|---|---|
| `uv lock`, `sync`, `export`, `pip list`, `pip check`, `python find`, and the small scripts that read files | `clean_uv.sh`, `run_plain.sh` | `PATH`, `HOME`, `TMPDIR`, `UV_CACHE_DIR`, `UV_PYTHON_INSTALL_DIR`, `UV_PYTHON_DOWNLOADS=never`, `UV_NO_BUILD=1`, and `UV_PROJECT_ENVIRONMENT` in one call |
| `pytest` of the backend, both runs | `clean_run.sh` | `PATH`, `HOME`, `TMPDIR`, `PYTHONDONTWRITEBYTECODE`, `UV_CACHE_DIR`, `UV_PYTHON_DOWNLOADS`, `UV_PROJECT_ENVIRONMENT`, `COPILOT_SKIP_CLI_DOWNLOAD=1`, `COPILOT_CLI_EXTRACT_DIR` |
| `one_sample.py` (Inspect, the SDK, the stand-in) | `clean_run.sh` | the same, and `PYTHONPATH` |
| `read_log.py`, `price.py`, `dates_of_the_sdk.py`, and short checks of versions and imports | `clean_run.sh` | the same as `pytest` |

- `uv run` adds `UV`, `VIRTUAL_ENV` and `UV_RUN_RECURSION_DEPTH`, and macOS adds `__CF_USER_TEXT_ENCODING`. A run of `env` through `clean_run.sh` showed only these names and the ones above.
- `HOME` and `TMPDIR` are folders of the trial. The SDK looks for its runtime under `HOME`, so `COPILOT_CLI_EXTRACT_DIR` points it to the runtime that this computer has already, and the other variable forbids a download. A list of names, sizes and times of that folder was the same before and after the tests.
- `UV_NO_BUILD=1` means wheels only, so no build code of others ran.
- `one_sample.py` and `price.py` ran inside `sandbox-exec` of macOS, with every connection to another computer refused. So no request can have left in these runs. **The two runs of `pytest` had no such fence and were not watched.** They use the stand-in, as they always do.
- After the runs, two scripts were changed: the path of the home folder became `$HOME`. One lock check and one more run of the sample passed after that. In the outputs the path was replaced by `<HOME>`.
- A mistake: a script that prints what `check_licenses.py` finds showed that its pattern also takes three rows of other tables of the note ("Python", "Size", "Wheel") for packages. So its count for the note is 88 and not 85. No package has such a name, so the result is not touched.

## Question 1: one lock file

**What uv documents.** All groups are resolved together, and must fit together, unless they are declared as conflicting [1][2]. The setting `conflicts` takes sets of extras or groups that exclude each other [2][3]. The price is that two groups in conflict cannot be installed together [3].

**What was tried.** Each line was added to a copy with `make_variant.py`, then `uv lock` ran (`output/question_1_locks.log`). Each has the group:

```toml
[dependency-groups]
evaluation = ["inspect-ai==0.3.298", "anthropic==2.25.0", "genai-prices==0.4.1"]
```

| Mechanism | `uv lock` | The image | The environment with Inspect |
|---|---|---|---|
| None | `python-dateutil` 4.0.0 to 2.9.0.post0, `tzdata` removed | **changes**: these two, and `six` comes in | - |
| `conflicts` between `dev` and `evaluation` | 59 added, 0 removed, `python-dateutil` in both versions | the same | `uv sync --locked --no-dev --group evaluation`. No `pytest`, `mypy` or `ruff` in it |
| `conflicts` between an empty group `product` and `evaluation` | the same | the same | `uv sync --locked --group evaluation`. `dev` is in it |
| `conflicts` between the project itself and `evaluation` | the same, with a warning | the same | **not possible**: "Group `evaluation` and package `backend` are incompatible" |
| `conflicts` with `dev`, and `dev` included in `evaluation` | exit code 0, but the lock file cannot be read again | not measured: error | - |
| `override-dependencies = ["python-dateutil>=4.0.0"]` | 58 added, nothing moved | the same | `uv sync --locked --group evaluation`, with 4.0.0 |

**The exact lines of the two forms that work.** With the documented kind of pair, two real groups:

```toml
[tool.uv]
conflicts = [[{ group = "dev" }, { group = "evaluation" }]]
```

With an empty group. This is a trick of this trial. uv accepts it, and no page that was read shows it:

```toml
[dependency-groups]
product = []

[tool.uv]
conflicts = [[{ group = "product" }, { group = "evaluation" }]]
```

**The lock file.** From 66 entries to 126, 59 new names, none removed, none moved. In the lock file the SDK then asks for 2.9.0.post0 when the group `evaluation` is on, and for 4.0.0 otherwise:

```text
{ name = "python-dateutil", version = "2.9.0.post0", ..., marker = "extra == 'group-7-backend-evaluation'" },
{ name = "python-dateutil", version = "4.0.0", ..., marker = "extra != 'group-7-backend-evaluation' or extra == 'group-7-backend-product'" },
```

`compare_locks.py` of the earlier note keeps one version for each name, so it shows "moved: {}". `compare_all_versions.py` shows both. `who_needs.py` (`output/question_1_who_needs.log`): `aiobotocore`, `botocore` and the SDK need `python-dateutil`. It counts 39 packages in the image, as in the earlier note, because it does not follow extras. The installed set is 41: `argon2-cffi` and `argon2-cffi-bindings` come through the extra of `pwdlib`.

**The image, before and after.** `compare_image_sets.sh` ran `uv sync --locked --no-dev` in both folders and listed what was installed (`output/question_1_image_sets.log`). It also compared `uv export --locked --no-dev`, which names every package for every platform with its hashes, so for Linux too: no difference. The image itself was not built. The table is for the empty group. The other working forms gave the same list.

| Package | Today | With the group and `conflicts` |
|---|---|---|
| annotated-doc | 0.0.7 | 0.0.7 |
| annotated-types | 0.8.0 | 0.8.0 |
| anyio | 4.16.0 | 4.16.0 |
| argon2-cffi-bindings | 26.2.0 | 26.2.0 |
| argon2-cffi | 25.1.0 | 25.1.0 |
| azure-core | 1.41.0 | 1.41.0 |
| azure-identity | 1.27.1 | 1.27.1 |
| certifi | 2026.11.20 | 2026.11.20 |
| cffi | 2.1.1 | 2.1.1 |
| charset-normalizer | 3.5.3 | 3.5.3 |
| click | 8.5.1 | 8.5.1 |
| cryptography | 50.0.2 | 50.0.2 |
| fastapi | 0.165.0 | 0.165.0 |
| h11 | 0.16.0 | 0.16.0 |
| httpcore | 1.0.9 | 1.0.9 |
| httpx | 0.28.1 | 0.28.1 |
| idna | 3.20 | 3.20 |
| microsoft-copilot-sdk | 2.0.16 | 2.0.16 |
| msal-extensions | 1.3.1 | 1.3.1 |
| msal | 1.39.0 | 1.39.0 |
| mssql-python-odbc | 18.6.2.2 | 18.6.2.2 |
| mssql-python-rs | 0.5.0 | 0.5.0 |
| mssql-python | 1.19.0 | 1.19.0 |
| opentelemetry-api | 1.45.2 | 1.45.2 |
| pwdlib | 0.4.2 | 0.4.2 |
| pycparser | 3.12 | 3.12 |
| pydantic-core | 2.50.5 | 2.50.5 |
| pydantic-settings | 2.16.3 | 2.16.3 |
| pydantic | 2.14.4 | 2.14.4 |
| pyjwt | 2.15.1 | 2.15.1 |
| python-dateutil | 4.0.0 | 4.0.0 |
| python-dotenv | 1.2.4 | 1.2.4 |
| python-multipart | 0.0.34 | 0.0.34 |
| requests | 2.34.2 | 2.34.2 |
| secure | 2.0.2 | 2.0.2 |
| starlette | 1.10.0 | 1.10.0 |
| typing-extensions | 4.16.0 | 4.16.0 |
| typing-inspection | 0.4.5 | 0.4.5 |
| tzdata | 2026.6 | 2026.6 |
| urllib3 | 2.8.0 | 2.8.0 |
| uvicorn | 0.54.0 | 0.54.0 |

**What a developer meets** (`output/question_1_commands_of_a_developer.log`, `output/question_1_uv_run_trap.log`):

- `uv sync --locked` works as today and takes Inspect out again.
- With the pair `dev` and `evaluation`, `uv sync --group evaluation` stops: "Groups `dev` (enabled by default) and `evaluation` are incompatible with the conflicts".
- `uv sync --all-groups` stops in every form of `conflicts`.
- **The trap.** In an environment with Inspect, `uv run python ...` with no `--group evaluation` and no `--no-sync` put `python-dateutil` 4.0.0 in and left Inspect there. uv printed only "Uninstalled 1 package", "Installed 2 packages".
- `UV_PROJECT_ENVIRONMENT` gives the group a folder of its own next to `.venv`. This was used for questions 3 and 4 and worked. With one `.venv` for both, the checks of the backend run on 2.9.0.post0 while the image has 4.0.0.

**Later upgrades.** `uv lock --upgrade` ran on today's project and on the one with the empty group. The image got the same packages in both (`output/questions_1_and_2_later.log`). This shows today's state of PyPI only. A later release can still make the two sides choose apart or together.

**Maturity and limits.**
- For groups and extras no page that was read calls `conflicts` a preview or an experiment. For whole packages it is one. uv says: "Declaring conflicts for packages (`package = ...`) is experimental and may change without warning." The list of preview features has `package-conflicts` [4].
- **uv has a fault here.** With `dev` included in `evaluation` and the two in conflict, `uv lock` ended with 0 and wrote a lock file that uv then refused: "Each set of conflicts must have at least two entries, but found only one".
- The search for known faults was short. It found a corrected fault of 2025 in the markers of conflicts (pull request 11513 of uv), seen in a search summary only: unverified.

**About `override-dependencies`.** The page says that it forces a version whatever a package asks for [2]. The one sample ran on it, and `botocore`, `aiobotocore` and `s3fs` import. But `uv pip check` reports two incompatibilities, because both ask for `python-dateutil` below 3. They are for storage on Amazon S3, which was not used. With this way the agent that is measured runs on 4.0.0, as the product does. It is the only way tried that gives this.

## Question 2: a project of its own

**The files.** `evaluation/` next to `backend/`, with `.python-version`, `uv.lock` and this `pyproject.toml`:

```toml
[project]
name = "evaluation"
version = "0.1.0"
description = "Runs the test questions through the agent of the backend and scores the answers."
requires-python = ">=3.13"
dependencies = [
    # The packages of the backend, from its own pyproject.toml.
    "backend",
    "inspect-ai==0.3.298",
    "anthropic==2.25.0",
    "genai-prices==0.4.1",
]

[tool.uv.sources]
# "package = false": the backend has no build system, so uv installs its
# dependencies and not its code. The code comes in by the import path.
backend = { path = "../backend", package = false }

[dependency-groups]
# For the tests of the solver. uv cannot take a group of another project, so
# these two lines repeat two lines of ../backend/pyproject.toml.
dev = [
    "pytest>=9.2.0",
    "pytest-httpserver==1.2.1",
]
```

**The ways that uv documents:**

| Way | What it needs | What it did |
|---|---|---|
| Path dependency with `package = false` | Nothing in the backend | Works. uv installs the backend's packages and not its code [1]. The code comes in by `PYTHONPATH`, or `pythonpath` for `pytest`, as the backend does it today |
| Path dependency as a package, the default | A build system for the backend, or uv takes an old one of setuptools [2] | `uv lock` works. `uv sync` stops: "marked as `--no-build` but has no binary distribution". A build was not tried, because it would download setuptools |
| Workspace | A `pyproject.toml` at the root, and one lock file there in the place of `backend/uv.lock` | `python-dateutil` goes down to 2.9.0.post0 for the backend too. With the two members in conflict it stays at 4.0.0, with the warning "experimental". uv says that workspaces do not suit members with conflicting needs [5] |

**One list of packages: yes.** The lock file of `evaluation/` holds the backend as `source = { virtual = "../backend" }` with the list from `backend/pyproject.toml`. When a package was added there, `uv lock --check` in `evaluation/` stopped with 1: "Requirements for `backend==0.1.0` differ; added: jsonref>=1.1".

**The versions are another matter.**
- With no lock file to begin from, uv took the newest versions that fit. 19 packages differ from the backend's lock file, among them `fastapi`, `httpx` 0.29.0 for 0.28.1, `starlette` and `uvicorn`. So the measured agent would run on other packages than the product.
- With `cp backend/uv.lock evaluation/uv.lock` before `uv lock`, only `python-dateutil` differs. uv prefers the versions of a lock file that exists [3].
- When only `backend/uv.lock` moved later (`fastapi` 0.165.0 to 0.168.5), `uv lock --check` in `evaluation/` passed. **uv does not notice this.** `compare_all_versions.py` does the comparison in about 25 lines, as an example.

**The rest of what was asked.**
- The backend's lock file: untouched. The SHA-256 of `pyproject.toml` and `uv.lock` is the same before and after.
- The lock file of `evaluation/` holds `python-dateutil` 2.9.0.post0 and the SDK 2.0.16. It has 115 entries.
- uv cannot take a group of another project, as far as the pages say, so the tools for tests are listed again.

**What the scripts would need. Not tried, and no file was changed.**
- `scripts/setup.sh`: one more step, `(cd "$repository_root/evaluation" && uv sync --locked)`. The runtime of the SDK is shared, because the version of the SDK is the same.
- `scripts/check.sh`: `uv lock --check` in `evaluation/`; ruff over `evaluation`, with the settings of the backend; mypy with the Python of `evaluation/`, because the one of the backend does not know Inspect; `pytest` in `evaluation/`; and, if wanted, a comparison of the versions of the two lock files.
- With one lock file the same two scripts need steps too: a second environment by `UV_PROJECT_ENVIRONMENT` for the group, and mypy and `pytest` for the solver there.

## Question 3: one process

`one_sample.py` starts the stand-in, makes a task with one sample, and calls `eval` of Inspect. The solver makes an `Agent` with one small tool, asks the question and reads the answer. The grader is `model_graded_fact` with `mockllm/model` and a planned reply. It ran in both environments, and once more on `override-dependencies`.

```text
the whole eval took 4.38 seconds
requests that the stand-in got: 2
status: success | error: None
asyncio.run is replaced by nest_asyncio2: False
 "the solver: loop asyncio.unix_events._UnixSelectorEventLoop 4707308544, thread MainThread",
 "the tool of the agent: loop asyncio.unix_events._UnixSelectorEventLoop 4707308544, thread MainThread",
 "the grader (mockllm): loop asyncio.unix_events._UnixSelectorEventLoop 4707308544, thread MainThread"
threads left: ['MainThread']
```

- **To its end:** yes, status `success`, no error, exit code 0, no thread left.
- **The event loop:** Inspect runs the solver on an `asyncio` loop in the main thread. The function of the agent's tool and the grader ran on that same loop. The agent module needs nothing special. It uses `asyncio`, which is the default of Inspect; Inspect can also run on Trio [6], and this was not tried with the agent. The runtime of the SDK may call from another thread, and `agent.py` hands each event to the loop with `call_soon_threadsafe` (read).
- `asyncio.run` was not replaced by `nest_asyncio2` in this run. Inspect has code that does so in some cases (read).

**Where the answer and the report are in the log**, read back with `read_eval_log`:

| What | Place |
|---|---|
| The text of the answer | `sample.output.completion`, and as `answer` in the score |
| The report, three places tried, all worked | `sample.metadata["answer_report"]`, `sample.store["answer_report"]`, and an event of the kind `info` with `source="answer_report"` |
| The verdict | `sample.scores["model_graded_fact"].value` |

```text
sample.output.completion: 'The word is maple.'
sample.metadata['answer_report']: {"tool_calls": [{"name": "read_note", "arguments": {"name": "trees"}, "worked": true}], "tokens": {"input": 2140, "read_from_cache": 40, "written_to_cache": 0, "output": 26, "reasoning": 0}, "model_requests": 2}
```

`dataclasses.asdict` was enough to turn the report into JSON. The tokens of the agent are **not** in `sample.model_usage`: this holds the grader's only.

**Time:** the sample took 0.386, 0.367, 0.214 and 0.802 seconds in four runs, with the start and the stop of the agent inside. The stand-in answers at once, so this is the cost of the machinery and not of a model.

## Question 4: the SDK on python-dateutil 2.9.0.post0

| Environment | Result |
|---|---|
| Today's lock file, `python-dateutil` 4.0.0 | 492 passed, 27 skipped, 4 deselected, in 110 seconds |
| With Inspect, `python-dateutil` 2.9.0.post0 | 492 passed, 27 skipped, 4 deselected, in 114 seconds |

`compare_tests.py` compared each test by its name: 519 in both runs, none only in one, **none with another result**. The 27 skipped need a SQL Server, and the 4 deselected are the browser tests.

**Where the SDK uses `dateutil`:** two files only, `_generated/session_events.py` and `_generated/rpc.py`, each with `dateutil.parser` and `dateutil.tz`. The function `from_datetime` turns the time of an event into a date. The usual form of the runtime is read by Python itself, with the time zone object of `dateutil`. Every other form goes to `dateutil.parser.parse`. `dates_of_the_sdk.py` gave both versions the same five made-up texts, and the results were the same.

## Question 5: genai-prices

It resolved in every lock file and imported next to Inspect and `anthropic` in three environments: one lock file, a project of its own, and `override-dependencies`. 10,000 input tokens for `claude-haiku-5-5`, 4,000 of them from the cache, and 500 output tokens:

```text
model: claude-haiku-5-5 | provider: anthropic
input: 0.00064 | output: 0.00025 | total: 0.00089 US dollars
```

By hand: 6,000 at 0.10, 4,000 at 0.01 and 500 at 0.50 for a million. The price for a read from the cache was worked back from the library and not checked with the provider. It ran with the network closed, so it needs no connection.

## What the main agent checked

On 2026-12-26, after the trial, the main agent ran these itself. Its own scripts were in the scratch folder of the session and are not kept.

- The backend's two files in the copy of question 2 have the same SHA-256 as the files of the repository.
- A comparison of its own of the two lock files of question 2, which keeps every version of a name: 55 names are in both, and one differs, `python-dateutil` (4.0.0 against 2.9.0.post0). `uv lock --check` passed in `evaluation/`.
- `one_sample.py` once more, in the project of its own, inside `sandbox-exec`: exit code 0, status `success`, the solver, the tool and the grader on one event loop, 4.23 seconds for the call of `eval`. The versions in that environment: `inspect-ai` 0.3.298, the SDK 2.0.16, `python-dateutil` 2.9.0.post0, `genai-prices` 0.4.1, `anthropic` 2.25.0, `pytest` 9.2.0.
- The documented form of `conflicts`, on a fresh copy, with a change of its own to `pyproject.toml`: `uv lock` gave 126 entries, with `python-dateutil` in both versions. `uv export --locked --no-dev --no-emit-project` gave the same 558 lines as today's lock file, with 41 packages.
- It read the ends of the two outputs of `pytest` (492 passed, 27 skipped, 4 deselected in each), the comparison of the tests by name, and the output of the trap with a plain `uv run`.
- It did not run again: the two runs of `pytest`, the forms with the empty group and with `override-dependencies`, the fresh lock file with 19 moved packages, the workspace, the sizes, the licenses, and the upgrade.
- `git status --short` in the worktree printed nothing after the trial.

The choice that followed is in `docs/tasks.md`, in task 5 of the second milestone, under "The owner's choices of 2026-12-26".

## What was not done or not verified

- The image was not built, and nothing ran on Linux. The export says that the packages are the same there.
- Only one sample at a time. Several samples at once, in one agent or in several, were not tried. Task 5 needs this.
- An error of the agent inside a solver, a time limit of Inspect, and a stop by the user were not tried.
- The command `inspect eval`, `inspect view`, and a second scoring of a kept log were not tried here.
- The solver ran in no `pytest`. No step of `setup.sh` or `check.sh` was tried, and neither was mypy or ruff on a solver.
- A build of the backend as a package was not tried.
- Whether the runtime or the tests tried to reach another computer during `pytest` was not watched.
- No search in the issues of uv beyond two short web searches.
- The pages were read through a tool that answers from the page, so sentences in quotation marks come from outputs of uv, and the pages are only paraphrased. The documentation of Inspect on `mockllm` was not found on the pages that were read; its source in the installed package was read instead.

## Seen on the side

- The home folder of the trial got a file `Library/Application Support/Microsoft/DeveloperTools/deviceid` of 36 bytes during the first run of the backend's tests. The notes of the SDK trials know it.
- `make_variant.py` writes the groups on one line. A real change would use one line for each package.

## Assumptions

- "The set that the image installs" was compared on this Mac by an install, and for Linux by the export.
- A second run of the backend's tests, on today's lock file in the same trial, is a fair control. It was not asked for.
- Trying `override-dependencies` is inside "another mechanism of uv".
- Running the tool that lists licenses against PyPI, and `uv lock` for lock files that were never installed, counts as reading metadata and not as a download of packages.

## Sources

All read on 2026-12-26.

1. uv, "Managing dependencies": <https://docs.astral.sh/uv/concepts/projects/dependencies/>
2. uv, "Configuring projects": <https://docs.astral.sh/uv/concepts/projects/config/>, and the list of settings: <https://docs.astral.sh/uv/reference/settings/>
3. uv, "Resolution": <https://docs.astral.sh/uv/concepts/resolution/>, and the same text at the tag of the installed version: <https://raw.githubusercontent.com/astral-sh/uv/0.13.10/docs/concepts/resolution.md>
4. uv, "Preview features": <https://docs.astral.sh/uv/concepts/preview/>
5. uv, "Using workspaces": <https://docs.astral.sh/uv/concepts/projects/workspaces/>
6. Inspect, "Parallelism": <https://inspect.aisi.org.uk/parallelism.html>, and "Solvers": <https://inspect.aisi.org.uk/solvers.html>
7. PyPI, metadata of each package, for example <https://pypi.org/pypi/genai-prices/0.4.1/json>
8. The installed packages `inspect-ai` 0.3.298, `genai-prices` 0.4.1 and `microsoft-copilot-sdk` 2.0.16, read in the environments of the trial

## The scripts

`compare_locks.py` and `who_needs.py` are those of the note of 2026-12-24, unchanged. The outputs are in `output/`.

### `build_note.sh`

````bash
#!/usr/bin/env bash
# Joins the text of the note and the scripts, each printed in full.
trial="$(cd "$(dirname "$0")/.." && pwd)"; cd "$trial"
{ cat note_text.md; for file in scripts/*; do
  case "$file" in *.py) kind=python;; *.sh) kind=bash;; *) kind=text;; esac
  printf '\n### `%s`\n\n````%s\n' "$(basename "$file")" "$kind"; cat "$file"; printf '````\n'; done; } > trial_note.md
````

### `check_licenses.py`

````python
"""Finds the packages of lock files that are neither in the note of 2026-12-24 nor in the backend's lock file, by name
and by version, and reads their license from PyPI's metadata. Installs nothing.

check_licenses.py <the note> <the backend's lock file> <lock files of the trial ...>
"""

import json
import re
import sys
import tomllib
import urllib.request
from pathlib import Path


def plain(name: str) -> str:
    # The registry takes "-", "_" and "." in a name as the same.
    return re.sub(r"[-_.]+", "-", name).lower()


def locked(path: str) -> set[tuple[str, str]]:
    packages = tomllib.loads(Path(path).read_text(encoding="utf-8"))["package"]
    return {(plain(p["name"]), p["version"]) for p in packages if "registry" in p["source"]}


note = Path(sys.argv[1]).read_text(encoding="utf-8").split("## Method")[0]
in_note = {(plain(n), v) for n, v in re.findall(r"^\| `?([\w.-]+)`? \|? ?(\d[\w.]*)[ ,|]", note, re.M)}
backend = locked(sys.argv[2])
checked = in_note | backend
names = {name for name, _ in checked}
print("packages in the note:", len({n for n, _ in in_note}), "| in the backend's lock file:", len(backend))
for path in sys.argv[3:]:
    print("\n##", path)
    packages = locked(path)
    print("packages from the registry:", len(packages))
    for name, version in sorted(packages - checked):
        with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{version}/json") as reply:
            entry = json.load(reply)
        info = entry["info"]
        print(
            "NEW NAME" if name not in names else "other version", "|", name, version,
            "| expression:", info["license_expression"],
            "| field:", (info["license"] or "")[:60],
            "| classifiers:", [c for c in info["classifiers"] if c.startswith("License")],
            "| uploaded:", entry["urls"][0]["upload_time"][:10],
            "| yanked:", info["yanked"],
        )
with urllib.request.urlopen("https://pypi.org/pypi/inspect-ai/json") as reply:
    entry = json.load(reply)
print("\nnewest inspect-ai on PyPI:", entry["info"]["version"], entry["urls"][0]["upload_time"], "yanked:", entry["info"]["yanked"])
print("last five releases:", sorted((f[0]["upload_time"], v, f[0]["yanked"]) for v, f in entry["releases"].items() if f)[-5:])
````

### `clean_run.sh`

````bash
#!/usr/bin/env bash
# Runs one program inside an environment of the trial, with an almost empty set of variables. Installs nothing.
#   clean_run.sh <project folder> <environment folder> <folder to run in> [NAME=value ...] -- <program and its arguments>
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
project="$1"; environment="$2"; folder="$3"; shift 3
variables=()
while [ "$1" != "--" ]; do variables+=("$1"); shift; done
shift
cd "$folder"
# The two COPILOT_ variables: the SDK reads the runtime that is on this computer already, and never downloads one.
exec env -i PATH=/opt/homebrew/bin:/usr/bin:/bin HOME="$trial/home" TMPDIR="$trial/tmp" PYTHONDONTWRITEBYTECODE=1 \
  UV_CACHE_DIR="$HOME/.cache/uv" UV_PYTHON_DOWNLOADS=never UV_PROJECT_ENVIRONMENT="$environment" \
  COPILOT_SKIP_CLI_DOWNLOAD=1 COPILOT_CLI_EXTRACT_DIR="$HOME/Library/Caches/copilot-sdk/cli/1.0.129" \
  ${variables[@]+"${variables[@]}"} uv run --no-sync --project "$project" "$@"
````

### `clean_uv.sh`

````bash
#!/usr/bin/env bash
# Runs uv with an almost empty environment. UV_NO_BUILD: wheels only, so no build code of others runs.
#   clean_uv.sh <arguments for uv>
set -euo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
exec env -i PATH=/opt/homebrew/bin:/usr/bin:/bin HOME="$trial/home" TMPDIR="$trial/tmp" \
  UV_CACHE_DIR="$HOME/.cache/uv" UV_PYTHON_INSTALL_DIR="$HOME/.local/share/uv/python" \
  UV_PYTHON_DOWNLOADS=never UV_NO_BUILD=1 \
  ${TRIAL_ENVIRONMENT:+UV_PROJECT_ENVIRONMENT="$TRIAL_ENVIRONMENT"} uv "$@"
````

### `compare_all_versions.py`

````python
"""Compares two lock files of uv, and keeps every version of a package.

compare_locks.py of the earlier note keeps one version for each name, so it cannot show a lock file
that holds a package in two versions.
"""

import sys
import tomllib
from collections import defaultdict
from pathlib import Path


def read(path: str) -> dict[str, list[str]]:
    versions = defaultdict(list)
    for package in tomllib.loads(Path(path).read_text(encoding="utf-8"))["package"]:
        versions[package["name"]].append(package.get("version", "-"))
    return dict(versions)


before, after = read(sys.argv[1]), read(sys.argv[2])
print("names before:", len(before), "| after:", len(after))
print("entries before:", sum(map(len, before.values())), "| after:", sum(map(len, after.values())))
print("added names:", len(after.keys() - before.keys()))
print("removed names:", sorted(before.keys() - after.keys()))
print("changed:", {n: (before[n], after[n]) for n in before if n in after and before[n] != after[n]})
print("in two versions or more:", {n: v for n, v in after.items() if len(v) > 1})
````

### `compare_image_sets.sh`

````bash
#!/usr/bin/env bash
# Installs what the image installs ("uv sync --locked --no-dev") from two project folders and compares the sets.
#   compare_image_sets.sh <project before> <project after> <folder for the lists>
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
lists="$3"; mkdir -p "$lists"
number=0
for project in "$1" "$2"; do
  number=$((number + 1))
  "$here/clean_uv.sh" sync --quiet --locked --no-dev --project "$project"
  "$here/clean_uv.sh" pip list --quiet --format freeze --python "$project/.venv/bin/python" | sort > "$lists/installed_$number.txt"
  # The export names each package with its hashes for every platform, so also for the Linux of the image.
  "$here/clean_uv.sh" export --quiet --locked --no-dev --no-header --project "$project" > "$lists/export_$number.txt"
done
echo "installed before: $(wc -l < "$lists/installed_1.txt") | after: $(wc -l < "$lists/installed_2.txt")"
diff "$lists/installed_1.txt" "$lists/installed_2.txt" && echo "the installed sets are the same"
diff "$lists/export_1.txt" "$lists/export_2.txt" && echo "the exports for every platform are the same, hashes included"
paste -d '|' "$lists/installed_1.txt" "$lists/installed_2.txt"
````

### `compare_locks.py`

````python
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
````

### `compare_tests.py`

````python
"""Compares the result of each test in two outputs of "pytest -v"."""
import re, sys
from pathlib import Path
def results(path):
    return dict(re.findall(r"^(\S+::.+?) (PASSED|FAILED|SKIPPED|ERROR|XFAIL|XPASS)\b", Path(path).read_text(encoding="utf-8"), re.M))
before, after = results(sys.argv[1]), results(sys.argv[2])
print("tests before:", len(before), "| after:", len(after))
print("only in one run:", sorted(before.keys() ^ after.keys()))
print("other result:", [(n, before[n], after[n]) for n in before if n in after and before[n] != after[n]])
````

### `dates_of_the_sdk.py`

````python
"""The function of the SDK that uses dateutil, with a few made-up dates."""
import importlib.metadata, time
from copilot._generated.session_events import from_datetime
print("python-dateutil", importlib.metadata.version("python-dateutil"), "| time zone:", time.tzname)
for text in ("2026-12-26T06:44:01.123Z", "2026-12-26T06:44:01Z", "2026-12-26T06:44:01.123456+02:00", "2026-12-26T06:44:01", "not a date"):
    try:
        value = from_datetime(text)
        print(text, "->", value.isoformat(), value.tzinfo)
    except Exception as error:  # noqa: BLE001
        print(text, "->", type(error).__name__, error)
````

### `locks_over_time.sh`

````bash
#!/usr/bin/env bash
# What happens to the lock files later, when the packages of the backend move. Only "uv lock", no install.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; trial="$(dirname "$here")"; cd "$trial"
rm -rf later; mkdir later
uv() { "$here/clean_uv.sh" "$@" 2>&1 | /usr/bin/grep -vE "^(Added|Updated|Removed|Using)"; echo "exit code: ${PIPESTATUS[0]}"; }
image() { "$here/clean_uv.sh" export --quiet --locked --no-dev --no-header --project "$1" > "$2"; }

echo "### 1. uv lock --upgrade: today's project, and the one with the group and conflicts"
for name in as_today conflict_with_an_empty_group; do
  mkdir "later/$name"; cp question_1/$name/{pyproject.toml,uv.lock,.python-version} "later/$name/"
  uv lock --upgrade --project "later/$name"; image "later/$name" "later/$name.txt"
done
diff later/as_today.txt later/conflict_with_an_empty_group.txt && echo "after an upgrade of everything, the image gets the same packages with and without the group"
"$here/run_plain.sh" compare_all_versions.py later/as_today/uv.lock later/conflict_with_an_empty_group/uv.lock

echo; echo "### 2. A new package in the list of the backend: does the lock file of evaluation/ notice?"
mkdir later/two; cp -R question_2_repository/backend later/two/; mkdir later/two/evaluation
cp question_2_repository/evaluation/{pyproject.toml,uv.lock,.python-version} later/two/evaluation/
uv lock --check --project later/two/evaluation
/usr/bin/sed -i '' 's|    "secure==2.0.2",|    "secure==2.0.2",\
    "jsonref>=1.1.0",|' later/two/backend/pyproject.toml
echo "- jsonref is in backend/pyproject.toml now"
uv lock --check --project later/two/evaluation

echo; echo "### 3. Only the lock file of the backend moves: does evaluation/ notice?"
cp question_2_repository/backend/pyproject.toml later/two/backend/pyproject.toml
uv lock --upgrade-package fastapi --project later/two/backend
/usr/bin/grep -A1 '^name = "fastapi"' later/two/backend/uv.lock later/two/evaluation/uv.lock | /usr/bin/grep version
uv lock --check --project later/two/evaluation
````

### `make_variant.py`

````python
"""Makes one copy of the backend's two files for question 1, with one mechanism of uv added to pyproject.toml.

make_variant.py <folder with the original files> <new folder> <name of the mechanism>
"""

import shutil
import sys
from pathlib import Path

EVALUATION = '"inspect-ai==0.3.298", "anthropic==2.25.0", "genai-prices==0.4.1"'
GROUP = f"evaluation = [{EVALUATION}]\n"
GROUP_WITH_DEV = f'evaluation = [{{ include-group = "dev" }}, {EVALUATION}]\n'

# For each mechanism: the lines of the dependency groups, and the lines of [tool.uv].
MECHANISMS = {
    "nothing": (GROUP, ""),
    "conflict_with_dev": (GROUP, 'conflicts = [[{ group = "dev" }, { group = "evaluation" }]]\n'),
    "conflict_with_dev_that_is_included": (
        GROUP_WITH_DEV,
        'conflicts = [[{ group = "dev" }, { group = "evaluation" }]]\n',
    ),
    "conflict_with_an_empty_group": (
        GROUP + "product = []\n",
        'conflicts = [[{ group = "product" }, { group = "evaluation" }]]\n',
    ),
    "conflict_with_the_project": (
        GROUP,
        'conflicts = [[{ package = "backend" }, { group = "evaluation" }]]\n',
    ),
    "override": (GROUP, 'override-dependencies = ["python-dateutil>=4.0.0"]\n'),
}

original, new, mechanism = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
group_lines, uv_lines = MECHANISMS[mechanism]
new.mkdir(parents=True)
for name in ("pyproject.toml", "uv.lock", ".python-version"):
    shutil.copy(original / name, new / name)
text = (new / "pyproject.toml").read_text(encoding="utf-8")
heading = "[dependency-groups]\n"
assert text.count(heading) == 1 and "[tool.uv]" not in text
text = text.replace(heading, heading + group_lines)
if uv_lines:
    text += "\n[tool.uv]\n" + uv_lines
(new / "pyproject.toml").write_text(text, encoding="utf-8")
````

### `one_sample.py`

````python
"""One sample of Inspect whose solver calls the agent module of the product, in one process.

No real model: the agent talks to the stand-in of the backend's tests, and the grader is mockllm/model.
one_sample.py <folder for the log and the session files>
"""

import asyncio
import json
import secrets
import sys
import threading
import time
from dataclasses import asdict
from pathlib import Path

from inspect_ai import Task, eval
from inspect_ai.dataset import Sample
from inspect_ai.log import transcript
from inspect_ai.model import ModelOutput, ModelUsage, get_model
from inspect_ai.scorer import model_graded_fact
from inspect_ai.solver import Generate, TaskState, solver
from model_stand_in import Usage, running_stand_in
from pydantic import BaseModel, SecretStr

from app.agent import Agent
from app.agent_tool import AgentTool
from app.config import Settings

folder = Path(sys.argv[1])
seen: list[str] = []


def look(place: str) -> None:
    # Which event loop and which thread this code runs on.
    loop = asyncio.get_running_loop()
    seen.append(f"{place}: loop {type(loop).__module__}.{type(loop).__name__} {id(loop)}, thread {threading.current_thread().name}")


class NoteArguments(BaseModel):
    name: str


async def read_note(arguments: NoteArguments) -> str:
    look("the tool of the agent")
    return f"The note {arguments.name} says: maple."


@solver
def ask_the_agent(settings: Settings):
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        look("the solver")
        agent = Agent(settings, [AgentTool("read_note", "Gives back one note.", NoteArguments, read_note)])
        await agent.start()
        try:
            answer = await agent.begin_answer(await agent.start_conversation(), state.input_text)
            text = ""
            async for piece in answer:
                if piece.kind == "text":
                    text += piece.text
        finally:
            await agent.stop()
        report = asdict(answer.report)
        # The answer is where the graders of Inspect look for it.
        state.output = ModelOutput.from_content(settings.model_name, text)
        # Three places of the log that can take the report, to see each of them.
        state.metadata["answer_report"] = report
        state.store.set("answer_report", report)
        transcript().info(report, source="answer_report")
        return state

    return solve


def grade(messages, tools, tool_choice, config) -> ModelOutput:
    look("the grader (mockllm)")
    # The figures are planned, because mockllm would fetch a file from the network to count tokens.
    output = ModelOutput.from_content("mockllm/model", "GRADE: C")
    output.usage = ModelUsage(input_tokens=1, output_tokens=1, total_tokens=2)
    return output


with running_stand_in() as stand_in:
    stand_in.ask_for_tool("read_note", {"name": "trees"}, usage=Usage(input_tokens=1000, output_tokens=20, cache_read_input_tokens=40))
    stand_in.answer("The word ", "is maple.", usage=Usage(input_tokens=1100, output_tokens=6))
    settings = Settings(
        model_api_key=SecretStr(secrets.token_urlsafe(24)),
        model_provider_address=stand_in.address,
        session_directory=folder / "sessions",
    )
    task = Task(
        dataset=[Sample(id="one", input="Which word is in the note trees?", target="maple")],
        solver=ask_the_agent(settings),
        scorer=model_graded_fact(model=get_model("mockllm/model", custom_outputs=grade)),
    )
    began = time.monotonic()
    log = eval(task, model=None, log_dir=str(folder / "logs"), display="plain", ctl_server=False)[0]
    print(f"\nthe whole eval took {time.monotonic() - began:.2f} seconds")
    print("requests that the stand-in got:", len(stand_in.message_requests()))

print("status:", log.status, "| error:", log.error)
print("asyncio.run is replaced by nest_asyncio2:", asyncio.run.__module__ != "asyncio.runners")
print(json.dumps(seen, indent=1))
print("threads left:", [t.name for t in threading.enumerate()])
print("log file:", Path(log.location).name)
````

### `only_this_computer.sb`

````text
(version 1)
(allow default)
(deny network-outbound)
(allow network-outbound (remote ip "localhost:*"))
(allow network-outbound (remote unix-socket))
````

### `price.py`

````python
"""Prices one made-up request, next to Inspect and the SDK of the provider."""

import importlib.metadata

import anthropic  # noqa: F401
import inspect_ai  # noqa: F401
from genai_prices import Usage, calc_price

for name in ("genai-prices", "inspect-ai", "anthropic", "python-dateutil"):
    print(name, importlib.metadata.version(name))
# 10,000 input tokens, 4,000 of them read from the cache, and 500 output tokens.
price = calc_price(Usage(input_tokens=10_000, cache_read_tokens=4_000, output_tokens=500), "claude-haiku-5-5", provider_id="anthropic")
print("model:", price.model.id, "| provider:", price.provider.id)
print("input:", price.input_price, "| output:", price.output_price, "| total:", price.total_price, "US dollars")
````

### `read_log.py`

````python
"""Reads the log of one_sample.py back with Inspect's own function, and says where the answer and the report are."""

import json
import sys
from pathlib import Path

from inspect_ai.log import read_eval_log

(path,) = Path(sys.argv[1]).glob("*.eval")
log = read_eval_log(str(path))
(sample,) = log.samples
print("log:", path.stat().st_size, "bytes | status:", log.status, "| inspect:", log.eval.packages)
print("log.results.scores[0].metrics:", {n: m.value for n, m in log.results.scores[0].metrics.items()})
print("sample.output.completion:", repr(sample.output.completion))
print("sample.output.model:", sample.output.model)
print("sample.scores:", {name: (score.value, score.answer) for name, score in sample.scores.items()})
print("sample.metadata['answer_report']:", json.dumps(sample.metadata["answer_report"]))
print("sample.store['answer_report']:", json.dumps(sample.store["answer_report"]))
print("events:", [event.event for event in sample.events])
print("info event:", [(e.source, json.dumps(e.data)) for e in sample.events if e.event == "info"])
print("sample.model_usage:", {n: u.total_tokens for n, u in sample.model_usage.items()})
print("sample.total_time:", sample.total_time, "| working_time:", sample.working_time)
print("error:", sample.error)
print("log.eval.revision:", log.eval.revision)
````

### `run_plain.sh`

````bash
#!/usr/bin/env bash
# Runs a small script of the trial with an almost empty environment, with the Python of this computer that uv finds.
#   run_plain.sh <script> <arguments>
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
script="$1"; shift
exec "$here/clean_uv.sh" run --quiet --no-project --python 3.13 python -I "$here/$script" "$@"
````

### `sizes.sh`

````bash
#!/usr/bin/env bash
# The number of packages and the size on disk of each environment.
here="$(cd "$(dirname "$0")" && pwd)"; cd "$here/.."
row() { echo "$1 | packages: $("$here/clean_uv.sh" pip list --quiet --format freeze --python "$2/bin/python" | wc -l | tr -d ' ') | $(du -sm "$2" | cut -f1) MB"; }
"$here/clean_uv.sh" sync --quiet --locked --no-dev --project question_1/as_today
"$here/clean_uv.sh" sync --quiet --locked --no-dev --group evaluation --project question_1/conflict_with_dev
row "what the image installs, on this Mac" question_1/as_today/.venv
row "today's environment with dev" today_repository/backend/.venv
row "one lock file: product + dev + evaluation" question_1/repository/environment_with_inspect
row "one lock file: product + evaluation, no dev" question_1/conflict_with_dev/.venv
row "project of its own, with pytest" question_2_repository/evaluation/.venv
````

### `try_commands_of_a_developer.sh`

````bash
#!/usr/bin/env bash
# What a developer types with one lock file, for two forms of the setting "conflicts".
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; trial="$(dirname "$here")"
try() {
  echo; echo "\$ uv $*   (in $variant)"
  # The list of single packages is left out; the counts stay.
  "$here/clean_uv.sh" "$@" --project "$trial/question_1/$variant" 2>&1 | /usr/bin/grep -vE '^ [+-] |^Using CPython|^Creating' ; echo "exit code: ${PIPESTATUS[0]}"
  "$here/clean_uv.sh" pip list --quiet --format freeze --python "$trial/question_1/$variant/.venv/bin/python" | /usr/bin/grep -E "^(python-dateutil|inspect-ai|pytest)==" | tr '\n' ' '; echo
}
for variant in conflict_with_dev conflict_with_an_empty_group conflict_with_the_project override; do
  echo; echo "######## $variant"
  try sync --locked
  try sync --locked --group evaluation
  try sync --locked --no-dev --group evaluation
  try sync --locked --only-group evaluation
  try sync --locked --all-groups
  try lock --check
done
````

### `try_workspace.sh`

````bash
#!/usr/bin/env bash
# A workspace: one lock file at the root, with backend/ and evaluation/ as members. Only "uv lock".
#   try_workspace.sh <name> <lines for [tool.uv]>
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; trial="$(dirname "$here")"; cd "$trial"
folder="workspace/$1"; mkdir -p "$folder/evaluation"
cp -R original/backend "$folder/"; rm "$folder/backend/uv.lock"; cp original/backend/uv.lock "$folder/uv.lock"
sed '/^\[dependency-groups\]/,$d' question_2_repository/evaluation/pyproject.toml | sed 's/{ path = "..\/backend", package = false }/{ workspace = true }/' > "$folder/evaluation/pyproject.toml"
printf '[tool.uv]\n%s\n[tool.uv.workspace]\nmembers = ["backend", "evaluation"]\n' "$2" > "$folder/pyproject.toml"
"$here/clean_uv.sh" lock --project "$folder" 2>&1 | /usr/bin/grep -v "^Added"; echo "exit code: ${PIPESTATUS[0]}"
"$here/run_plain.sh" compare_all_versions.py original/backend/uv.lock "$folder/uv.lock"
"$here/clean_uv.sh" export --locked --no-dev --no-header --no-hashes --package backend --project "$folder" 2>&1 | /usr/bin/grep -E "dateutil|tzdata|error|warning|incompat"
````

### `who_needs.py`

````python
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
````
