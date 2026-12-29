# Tools that run the tests side by side

Research before a trial of `pytest-xdist`. All web pages were accessed on 2026-12-29 (US Eastern Time). No code was run.

**How to read the labels.** READ: I opened the page or file. My page reader sums a page up, so quoted words may be close and not exact, and "READ" means I read that summary, not every byte. SNIPPET: seen only in a search result. INFERENCE: my own reasoning. Kind of evidence: DOC (official documentation or package metadata), VENDOR (a maker's claim about its own tool), MEASURED (someone's numbers), ONE (one person's experience). "Undated" means I saw no publication date.

## Main points

1. `pytest-xdist` 3.9.0 is MIT, kept under `pytest-dev`, and very widely used. It brings one new package, `execnet` 2.1.2 (MIT, needs nothing). It fits pytest 9.2.0 and Python 3.13.
2. Of the candidates, it is the only maintained one made to run the tests of one run side by side for speed.
3. The tests here look well isolated by their source (own temp folders, own environment, port 0). The risks are time limits under load, and ports picked before a server starts. Only runs can show this. (INFERENCE)
4. Pass `-n` in `scripts/check.sh`, not in `addopts`. `addopts` would also start workers for the browser step and for single-test runs. (INFERENCE)
5. `evaluation/uv.lock` already holds `psutil`, `backend/uv.lock` does not. So `-n auto` counts CPUs in two different ways in the two runs. Use a number.
6. A free rival exists: start the two pytest runs at the same time from the shell. The best case cuts about 232 s of tests to about 122 s (INFERENCE). Bash background jobs ignore Ctrl-C, and the outputs mix.
7. Small suites can get slower with workers, because each worker imports and collects again. Measure several worker counts.
8. 3.9.0 is about three weeks old.

## The candidates

| Candidate | License | Who keeps it | Latest release | Use (PyPI, 30 days to 2026-12-28) | Fit |
|---|---|---|---|---|---|
| `pytest-xdist` | MIT, file READ | `pytest-dev` | 3.9.0, 2026-12-11 (PyPI); changelog says 12-08 | 266 M | Good |
| `pytest-split` | MIT, file READ | Jerry Pussinen | 0.11.0, 2026-02-03 | 39.8 M | Only splits; does not start runs side by side |
| `pytest-run-parallel` | MIT, file READ | Quansight Labs | 0.10.0, 2026-08-04 | 244 k | Wrong job: thread-safety stress tests |
| `pytest-parallel` | MIT, file READ | archived 2024-05-29 | 0.1.1, 2021-10-10 | 426 k | Not mature: no upkeep |
| `pytest-forked` | MIT, file READ (no copyright line in my view) | `pytest-dev`, minimal upkeep | 1.7.5, 2026-08-08 | 5.1 M | Wrong job: crash isolation |
| pytest itself | already used | `pytest-dev` | 9.2.0 in the lock files | n/a | Has no parallel run |
| Shell `&` and `wait` (Bash) | already on the machine, nothing to install (license not read) | GNU | n/a | n/a | Runs the two projects side by side |
| `just` with `[parallel]` | CC0-1.0 (PyPI classifier of `rust-just`; license file not read) | casey/just | 1.60.0, 2026-12-20 | not looked up | A new tool only to start two commands |

**What data leaves the machine.** For every candidate: none is expected while the tests run (INFERENCE: these are local process tools; I did not audit their code). Installing downloads from PyPI. `xdist` can also send work to remote hosts (`--tx`), which we would not use.

**Cost.** All are free. The cost is setup and upkeep: `xdist` adds two packages to two lock files. `pytest-split` adds a committed timing file. The shell way adds script lines that we own.

**Criticism, per candidate**
- `pytest-xdist`: see question 3.
- `pytest-split`: needs a `.test_durations` file that can go stale; its default algorithm can skip or repeat tests with random-order plugins. DOC, READ, undated: https://jerry-git.github.io/pytest-split/ . Metadata (2026-02-03): https://pypi.org/pypi/pytest-split/json . License: https://raw.githubusercontent.com/jerry-git/pytest-split/master/LICENSE
- `pytest-run-parallel`: its own page says it is not a way to speed up a suite and not a replacement for `xdist`. It calls `monkeypatch` thread-unsafe, and these tests use it widely. VENDOR, READ, 2026-08-04: https://pypi.org/pypi/pytest-run-parallel/json . License: https://raw.githubusercontent.com/Quansight-Labs/pytest-run-parallel/main/LICENSE
- `pytest-parallel`: archived; open reports of crashes on macOS when tests fork (issue 109, 2022-01-21) and of breakage with newer pytest. READ (titles only): https://github.com/kevlened/pytest-parallel/issues . Metadata (2021-10-10): https://pypi.org/pypi/pytest-parallel/json . License: https://raw.githubusercontent.com/kevlened/pytest-parallel/master/LICENSE
- `pytest-forked`: marked "Inactive"; no maintenance beyond the minimum is planned; no Windows. It runs each test in a forked process for crash safety. VENDOR, READ, 2026-08-08: https://pypi.org/pypi/pytest-forked/json . License: https://raw.githubusercontent.com/pytest-dev/pytest-forked/master/LICENSE
- pytest itself: "single-threaded"; parallel runs come from plugins. DOC, READ, undated: https://docs.pytest.org/en/stable/explanation/flaky.html
- `uv run`: takes one command; I saw no parallel option in the part of the CLI page I read (first 100,000 of 729,000 characters). DOC, undated: https://docs.astral.sh/uv/reference/cli/#uv-run . A request for a task runner is open (SNIPPET, undated): https://github.com/astral-sh/uv/issues/5903
- `just`: parallel recipes exist; its page does not say how output is kept apart. DOC, READ, undated: https://just.systems/man/en/parallelism.html . Release, 2026-12-20: https://github.com/casey/just/releases
- Download counts: MEASURED (they include CI), READ, 2026-12-28: https://pepy.tech/projects/pytest-xdist , and the same address with `pytest-split`, `pytest-run-parallel`, `pytest-parallel`, `pytest-forked`, `execnet`.

## 1. `pytest-xdist` and what it brings

- Version 3.9.0. Needs Python >= 3.10, `pytest >= 7.0.0`, `execnet >= 2.1`, `pluggy >= 1.2`. Extras, not installed by default: `psutil`, `setproctitle`, `filelock` (testing). DOC, READ, 2026-12-11: https://pypi.org/pypi/pytest-xdist/json
- License file: MIT, "Copyright (c) 2010 Holger Krekel and contributors". READ, undated: https://raw.githubusercontent.com/pytest-dev/pytest-xdist/master/LICENSE (the `master` branch, not the 3.9.0 tag).
- Maintainers: the `pytest-dev` organization; PyPI shows 6 maintainers. DOC, READ, 2026-12-11: https://pypi.org/project/pytest-xdist/
- Use: 266 M downloads in 30 days, 3.03 B in all. About 1.9 k stars, 249 open issues. MEASURED, READ, undated: https://pepy.tech/projects/pytest-xdist , https://github.com/pytest-dev/pytest-xdist
- `execnet` 2.1.2, Python >= 3.8, no dependencies apart from test extras. 261 M downloads in 30 days. DOC, READ, 2025-11-12: https://pypi.org/pypi/execnet/json . License file: MIT text; my view of it showed no copyright line: https://raw.githubusercontent.com/pytest-dev/execnet/master/LICENSE
- `execnet` states no maintenance status in its README (READ, undated): https://raw.githubusercontent.com/pytest-dev/execnet/master/README.rst
- `pluggy` 1.7.0 and `pytest` 9.2.0 are already in both lock files. So the only new names are `pytest-xdist` and `execnet`.

## 2. How it is used

Modes (DOC, READ, undated): https://pytest-xdist.readthedocs.io/en/stable/distribution.html
- `-n auto`: one worker per physical CPU core. `-n logical`: per logical core. `-n <number>`: that many. `-n 0`: off. `--maxprocesses` caps.
- `--dist load` (default): any free worker, no fixed order. `loadscope`: by module (functions) or class. `loadfile`: by file. `loadgroup`: by the mark `xdist_group`; same name, same worker. `worksteal`: split evenly, then idle workers take from others; good for uneven test times. `no`: one by one.
- How `auto` counts, in this order: `PYTEST_XDIST_AUTO_NUM_WORKERS`; `-X cpu_count` or `PYTHON_CPU_COUNT`; `psutil` if installed; `sched_getaffinity`; `os.cpu_count`. Code, READ, undated, `master` branch: https://raw.githubusercontent.com/pytest-dev/pytest-xdist/master/src/xdist/plugin.py

Sharing (DOC, READ, undated): https://pytest-xdist.readthedocs.io/en/stable/how-to.html
- A `session` fixture runs once in EACH worker. To run it once, the docs use a lock file (`filelock`) in `tmp_path_factory.getbasetemp().parent`.
- The fixture `worker_id` is `gw0`, `gw1`, ... and `master` without workers. The variable `PYTEST_XDIST_WORKER` holds the same name; `PYTEST_XDIST_WORKER_COUNT` the number.
- For shared accounts or databases: one per worker. For log files: one per worker.
- The page gives no advice on ports.

## 3. Known problems and criticism

- **Order and count of tests must match in all workers.** Parametrizing from a `set` breaks it. DOC, READ, undated: https://pytest-xdist.readthedocs.io/en/stable/known-limitations.html . Here the `parametrize` sources I checked are lists, ranges or dicts.
- **`-s` does not work**: worker output is not streamed. **`--pdb` does not work.** **Terminal width** is the default one, so width-dependent output can change. Same page.
- **Pass alone, fail together.** Parallel runs expose order dependence and shared state. DOC, READ, undated: https://docs.pytest.org/en/stable/explanation/flaky.html
- **`-x` / `--maxfail`**: the limit is global, so another worker may already be running a test; more than one failure can show. Issue 1024, opened 2024-02-15, closed, with a linked fix (PR 1026). ONE plus maintainers, READ: https://github.com/pytest-dev/pytest-xdist/issues/1024 . `check.sh` does not use `-x`.
- **A crashed worker** is replaced and its test fails. `--max-worker-restart=0` turns that off. DOC, READ, undated: https://pytest-xdist.readthedocs.io/en/stable/crash.html
- **Threads**: since 3.6.0 (2024-04-19) workers run tests in the main thread. 3.9.0 fixes several `loadgroup` errors, among them a hang, and adds `--ramp` to stagger the start. DOC, READ: https://pytest-xdist.readthedocs.io/en/stable/changelog.html
- **Slow start.** Each worker is a new process that imports and collects again. SNIPPET, ONE, undated: one synthetic 500-test suite was slower with `-n 4` (0.87 s against 0.63 s) https://rpytest.neullabs.com/blog/pytest-collection-phase-cost/ ; one person reports that on two of four real suites `auto` was slower than serial https://github.com/nazmul284/pytest-xdist-crossover . Inspect is a heavy import, so this matters for `evaluation/` (INFERENCE).
- **A success report.** PyPI's test suite went from 191 s to 63 s on 32 cores; they needed one database per worker, a coverage fix, and `pytest-sugar` for readable output. MEASURED (they say not a formal benchmark), READ, 2025-05-01: https://blog.trailofbits.com/2025/05/01/making-pypis-test-suite-81-faster/
- **Coverage**: `pytest-cov` joins the workers' data. DOC, READ, undated: https://pytest-cov.readthedocs.io/en/latest/xdist.html . The project's checks do not measure coverage.
- **`pytest-httpserver`**: by default each server takes a random free port. A fixed port, or `PYTEST_HTTPSERVER_PORT`, would collide. DOC, READ, undated: https://pytest-httpserver.readthedocs.io/en/latest/howto.html . The page does not mention `xdist`.
- **Playwright**: its docs recommend `pytest-xdist` for speed and warn that too many processes can cause "unexpected behavior". VENDOR, READ, undated: https://playwright.dev/python/docs/test-runners . That page speaks of the `pytest-playwright` plugin; this project uses `sync_playwright` directly.
- **Child processes**: I found no documented `xdist` problem that fits these tests. Not finding one proves nothing.

## 4. The other ways, and a plain start of two processes

- The two runs are already separate (`scripts/check.sh:55`, `:78`). Starting them together saves at most about the shorter one: tests would take about 122 s in place of 232 s. The real gain is less, as they share the CPUs. INFERENCE.
- Traps of the shell way:
  - Without job control, Bash makes background jobs ignore SIGINT and SIGQUIT. DOC, READ (Linux man page, undated): https://man7.org/linux/man-pages/man1/bash.1.html . Python raises `KeyboardInterrupt` only "if the parent process has not changed it" (DOC, undated): https://docs.python.org/3/library/signal.html . The Ctrl-C tests here call `main`, which sets its own handler (`evaluation/runner/run_in_order.py:525`), so they should pass (INFERENCE). The owner's Ctrl-C may not stop a background run.
  - `set -e` and the `ERR` trap (`scripts/check.sh:4`, `:20`) do not see a background failure until the script waits for that job by its ID. Each job's status must be read, or a failed check could pass. INFERENCE.
  - The two outputs mix unless each goes to a file. INFERENCE.
  - These lines would be our own code. It only connects outside parts, which `AGENTS.md` allows.
- Both ways can be combined (two runs at once, each with a few workers). Then the worker count must be shared out. INFERENCE.
- `pytest-split` could also run groups side by side from the shell, with the same traps plus a timing file. INFERENCE.

## 5. How to measure the gain honestly

- I found **no published guide made for test suites** in my searches.
- `hyperfine` is a general tool: warm-up runs (`--warmup`), a command before each run (`--prepare`), a set number of runs (`--runs`, at least 10 by default), and a note on outliers from other programs. MIT or Apache-2.0. Latest v2.0.0, 2026-10-07. DOC, READ: https://github.com/sharkdp/hyperfine , https://github.com/sharkdp/hyperfine/releases . It would be a new install; a shell loop with `time` may be enough (INFERENCE).
- Minimum times can mislead. ONE, SNIPPET, 2019: https://tratt.net/laurie/blog/2019/minimum_times_tend_to_mislead_when_benchmarking.html
- A plan (INFERENCE): same commit, machine on power and idle. Compare serial, `-n 2`, `-n 4`, `-n 8`, `-n 10`, and two-runs-at-once. One warm-up, then 5 runs each, turns mixed. Report median and worst, not the best. Time one cold run apart (after removing `__pycache__`, `.pytest_cache`). Check that the counts stay 502 passed, 27 skipped, and 289. Before trusting it, run the chosen setting 20 or more times to catch flaky tests. Time the whole `check.sh` against the 300 s hook (`.claude/settings.json:13`).

## What in this project's tests could collide

Looks safe (INFERENCE from the source):
- Own database and session folder per test: `backend/tests/conftest.py:36-52`. Settings are cleared per test: `:55-89`. Environment variables are per process, so workers do not share them.
- Own log and run folders: `evaluation/tests/conftest.py:36-38`.
- Stand-in servers use port 0: `backend/tests/model_stand_in.py:224`, `evaluation/tests/judge_stand_in.py:140`.
- No `session` fixture of the project's own was found by search. The `httpserver_ipv4` server used at `backend/tests/test_browser.py:591` would be one per worker.
- `test_stop_hook.py` works in `tmp_path` repositories: `scripts/tests/test_stop_hook.py:169-182`.

To watch:
- **Port picked, then used later**: `backend/tests/test_browser.py:84-91`, used at `:155`, `:184`, `:494`. The comment there names the risk. Keep the browser step without workers.
- **Time limits under load**: `evaluation/tests/test_run_questions.py:28` and `test_run_with_judge.py:29` (120 s), `test_score_again.py:44` and `test_search_for_keys.py:41` (60 s), `backend/tests/conftest.py:21` (10 s), `evaluation/tests/test_agent_solver.py:21`, `:25` (10 s), `backend/tests/test_agent.py:560` (answer wait of 1 s), `backend/tests/model_stand_in.py:36` (30 s).
- **Child processes**: `uv run` from the shared folder `evaluation/`: `evaluation/tests/test_run_questions.py:335-346`, `:384-396`. They share `HOME`, the uv cache and the runtime cache of the SDK (`:321-325`). Likely safe if the runtime is already unpacked (not checked).
- **Inspect's trace folder**: a child that gets `HOME` and no `XDG_DATA_HOME` probably writes to the user's real folder. Inspect names a trace by process ID, keeps about 10, deletes older ones and ignores errors there: `evaluation/.venv/lib/python3.13/site-packages/inspect_ai/_util/trace.py:29-31`, `:317-327`. Low risk for results (INFERENCE).
- **Module fixture** `small_log`: `evaluation/tests/test_run_in_order.py:202-208`. With `--dist load`, each worker that gets such a test builds it again. Cost, not failure. `loadfile` avoids it but may leave one worker with a long file.
- **SIGINT to own process**: `evaluation/tests/test_run_in_order.py:743`, `:1004`. It reaches only that worker; `main` handles it (`evaluation/runner/run_in_order.py:525`).
- **Terminal width**: table tests set `COLUMNS` in places (`evaluation/tests/test_compare_runs.py:43`, `:150`). Others might see another width under workers.
- **Fixed folder in the repository**: the browser test reads `frontend/dist` (`backend/tests/test_browser.py:445`); the page is built first.
- **The Azure SQL tests** (`backend/tests/sql_server_for_tests.py:74-81` drops and makes tables) are skipped without a test server (`backend/tests/test_storage.py:61`). If they are ever run with workers, they are likely to collide. Put them in one `xdist_group` with `--dist loadgroup`, or run them without `-n`.

## Suggestion (INFERENCE)

Try `pytest-xdist` on its branch. Pass `-n <number>` in `check.sh` to the two main pytest steps only; not in the browser step and not in `addopts`. Start with `--dist load`, compare `worksteal`. Measure the two-runs-at-once way as the zero-install rival.

## What I could not find or verify

- The wheel files of `pytest-xdist` and `execnet` were not downloaded or opened. What parts they hold, and under which terms, must be checked before install. License files were read on `master`, not on the release tags.
- The copyright line of the `execnet` license file.
- Why the changelog (2026-12-08) and PyPI (2026-12-11) give different dates for 3.9.0.
- Any known problem of 3.9.0 itself, or with pytest 9.2.0. I did not search the issue tracker fully.
- Exact Bash rules for the status that `wait` returns (the GNU page gave HTTP 429). The SIGINT rule is from a Linux man page; the Bash version on macOS was not checked.
- The version of `make` and `just` on the machine; `make -j` was not compared (its manual page gave HTTP 429).
- Whether the `[parallel]` output of `just` is grouped.
- That the owner's 10 processors are 10 physical cores.
- How long collection and imports take here. No code was run.
- Whether any test fails side by side. Only the trial can tell.
- A published guide on measuring test-suite speed.
- `psutil`'s license was not read: it is already in `evaluation/uv.lock` (7.2.2) and `xdist` does not bring it.

---

## Added on 2026-12-29 by the check of the plan for hand-made parts

`reuse-checker` read the plan of the trial before the build and searched too. The main agent wrote its points down here and did not open the pages itself.

- Newer tools that run tests side by side. None is mature, so the choice of `pytest-xdist` stands:
  - `rstest` (https://github.com/KovantAI/rstest): 0.17.0 of 2026-12-28, MIT or Apache-2.0, 6 stars, calls itself alpha.
  - `karva` (https://github.com/MatthewMckee4/karva): 0.0.1a14 of 2026-11-25, MIT, 53 stars.
  - `rtest` (https://github.com/hughhan1/rtest): 0.0.47 of 2026-10-15, MIT, 29 stars.
  - `pytest-threadpool` (https://pypi.org/project/pytest-threadpool/): 0.4.0 of 2026-03-19, Apache-2.0, supports pytest only up to 9.0.2.
  - Their licenses were taken from the data of the package or of the repository, not from the license files.
- For starting two commands at once, one more ready-made way next to `just` and `make -j`: `concurrently` (https://github.com/open-cli-tools/concurrently), 10.1.0 of 2026-12-02, MIT, 7,879 stars. It is compared before any lines of the shell for this are merged.
- `hyperfine` 2.0.0 of 2026-10-07: no option for mixed turns was found in it.
- The plugin's own variable `PYTEST_XDIST_AUTO_NUM_WORKERS`: in the source of 3.9.0 it is read before any count of processors, 0 switches the workers off, and a value that is no number is ignored with a warning.
- A closed report of the plugin tells of tests that were dropped with no message after workers crashed and the limit of restarts was used up: https://github.com/pytest-dev/pytest-xdist/issues/1461 .
- The license files at the tags of the releases: `pytest-xdist` v3.9.0 is MIT, "Copyright (c) 2010 Holger Krekel and contributors". `execnet` v2.1.2 has the text of MIT; its file starts with the permission text and has no copyright line.
- Not checked by it: the wheels, the issue tracker beyond the titles of issues opened since 2026-12-08, and whether 3.9.0 works with the tests of this project.

---

## The trial of 2026-12-29

By `implementer`, on the branch `claude/trial-of-pytest-xdist`.

### What the two wheels hold, read before the install

The two wheels were downloaded from PyPI at about 17:08 (US Eastern Time), each into an empty folder outside the repository. The SHA-256 of each file is the one that PyPI names. They were unpacked as zip files, and nothing in them was run. The addresses: https://pypi.org/project/pytest-xdist/3.9.0/ and https://pypi.org/project/execnet/2.1.2/ .

| Wheel | SHA-256 | What it holds | Terms |
|---|---|---|---|
| `pytest_xdist-3.9.0-py3-none-any.whl`, 48,406 bytes | `e382b84c0dbd00d6183b03ca2e10a1f39778e0fadc9f36a50096417bbb577186` | 24 files: 18 Python files under `xdist/`, and 6 files about the package | MIT: `License-Expression: MIT` in `METADATA`, and the text in `licenses/LICENSE`, "Copyright (c) 2010 Holger Krekel and contributors." |
| `execnet-2.1.2-py3-none-any.whl`, 40,708 bytes | `67fba928dd5a544b783f6056f449e5e3931a5c378b128bc18501f7ea79e296ec` | 22 files: 17 Python files and the empty file `py.typed` under `execnet/`, and 4 files about the package | MIT: `License-Expression: MIT` in `METADATA`, and the text of MIT in `licenses/LICENSE`, with no copyright line |

- No compiled file, no font, no picture, no data set, no list of parts (`sboms`) and no copy of another package is in either wheel.
- No Python file names a license of its own. Seven files of `execnet` have a copyright line in their first lines: `__init__.py`, `gateway.py`, `gateway_base.py`, `multi.py`, `rsync.py`, `rsync_remote.py` and `xspec.py`. They name Holger Krekel, Armin Rigo, Maciej Fijalkowski, Benjamin Peterson, Ronny Pfannschmidt and "others". These are read as authors of the package itself, so the files are under its MIT license. No file in the `xdist/` folder has a notice.
- No file says that its content comes from another source. The nearest: `xdist/_path.py` says that its one function follows the interface of `py.path.local.visit()`, to make it easier to move code away from that library. It does not say that code was copied. Two files `_version.py` say that a tool made them: `vcs-versioning` and `setuptools-scm`.
- Named and not held: the optional packages `psutil`, `setproctitle` and `filelock` of `pytest-xdist`, and `eventlet` and `gevent`, which `execnet` can use when they are installed. None of them is needed.
- `execnet/script/` holds small programs that listen on a network port for work from another computer, and one for Windows. The project starts none of them.
- How it was searched: the list of files, the type of each file, both `METADATA` and both license files in full, and all Python files for words such as "license", "copyright", "copied", "adapted", "based on" and for web addresses. The code was not read line by line, but for `xdist/plugin.py` in part, where the number of workers is chosen, and the programs in `execnet/script/`.

By this read both packages fit the list of `AGENTS.md`, no part has terms of its own, and nothing has to be asked before the install.

### How it was measured

On the owner's computer: an Apple chip with 10 processors, 6 fast and 4 slow, 16 GB of memory, macOS, Bash 3.2.57. The commit was `bde5ee3` with the uncommitted change of the trial. Times are from `time` of the shell, in seconds. No other check ran next to a timed run: `pgrep` printed nothing before each whole run. "Load" is the first number of `uptime` just before the run. During some runs documents of the repository were edited, which is light work.

The run as today, before any change, at 17:08: 315 seconds, load 2.5. 502 tests passed and 27 were skipped in the backend, with those of `scripts/`; 289 passed in the evaluation; 4 browser tests passed. The two wheels were downloaded and unpacked during that run. It is longer than the 300 seconds of the hook, and longer than the three later runs in the same way. The reason was not looked for.

### Single runs by number of workers

Both steps ran with `-n auto`, and the number came from `PYTEST_XDIST_AUTO_NUM_WORKERS`.

| Workers | Backend and scripts | Load | Evaluation | Load | Both together |
|---|---|---|---|---|---|
| 0 | 115.7 | 2.7 | 126.9 | 2.8 | 242.6 |
| 2 | 69.2 | 4.0 | 81.9 | 3.2 | 151.1 |
| 4 | 36.8 | 3.1 | 44.3 | 3.5 | 81.2 |
| 6 | 33.2 | 4.2 | 30.7 | 5.0 | 63.9 |
| 8 | 34.1 | 6.0 | 30.8 | 5.6 | 64.9 |

The two modes at 6 workers, two more runs of each in turns:

| Mode | Backend and scripts | Evaluation | Both together |
|---|---|---|---|
| `worksteal` | 32.4 and 31.4 | 33.9 and 34.0 | 66.3 and 65.4 |
| `load` | 32.7 and 33.1 | 30.4 and 31.0 | 63.1 and 64.0 |

**Chosen: 6 workers, in the mode `load`.** More than 6 gave no gain for both steps together: 63.9 seconds with 6 and 64.9 with 8, one run each, which is too close to call one the fastest. 4 costs about 17 seconds. The two modes differ by about 2 seconds, which is too little to claim. `load` is what the plugin does with `-n` alone, so it needs no option.

### What the variable does

- The plugin takes the number from it: the output says `created: 2/2 workers` with 2, and so on for 4, 6 and 8, in both projects.
- With 0, no line `created:` is in the output, and the numbers are those of the run as today: 502 passed and 27 skipped, and 289 passed. The source of 3.9.0 agrees: with 0 it empties its list of processes to start.
- The browser step gets no workers, also when the variable is 6: the output of that step has no line `created:` in the whole runs of way B. The plugin reads the variable only when `-n auto` or `-n logical` is given.

### Whole runs

Nine runs in mixed turns, from 17:28 to 17:55. A: `./scripts/check.sh` with 0 workers. B: with 6 workers, the default. C: a changed copy of the script, not committed, with 0 workers and the two long pytest steps started at the same time. All nine ended with status 0 and with the numbers of tests of the run as today.

| Way | Run 1 | Load | Run 2 | Load | Run 3 | Load | Middle | Longest |
|---|---|---|---|---|---|---|---|---|
| A, as today | 274.9 | 6.2 | 276.2 | 3.8 | 276.5 | 3.7 | 276.2 | 276.5 |
| B, the plugin | 99.5 | 3.5 | 98.5 | 3.3 | 100.4 | 2.9 | 99.5 | 100.4 |
| C, two runs at once | 161.5 | 6.3 | 163.0 | 5.2 | 159.2 | 4.2 | 161.5 | 163.0 |

By the middle runs, the plugin saves about 177 seconds and way C about 115. With the plugin about 200 of the 300 seconds of the hook are left.

### Tests that fail only side by side

None was found. The two steps ran ten more times with 6 workers, from 17:55 to 18:06, with a load of 3.2 to 5.9. Each of the ten had 502 passed and 27 skipped in the backend, and 289 passed in the evaluation, all with exit status 0. No output tells of a worker that crashed.

| Repeat | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Backend and scripts | 33.5 | 31.3 | 32.8 | 31.4 | 31.9 | 32.0 | 31.2 | 32.0 | 31.5 | 32.5 |
| Evaluation | 30.1 | 30.1 | 30.5 | 31.4 | 30.6 | 30.4 | 30.6 | 30.1 | 30.4 | 30.2 |

The runs with workers before them, 2, 4, 6 and 8 workers and both modes, had the same numbers too.

### A failure still stops the script

One test that must fail was put into a new file in `backend/tests/`, and `./scripts/check.sh` ran with 6 workers. It stopped at the step "Python: pytest (backend and scripts)" with status 1, after 34 seconds: 1 failed, 502 passed, 27 skipped. No later step ran. The file was deleted, and `git status` does not show it. The log of that run holds the failed test and no later step, and not the status. So the main agent did it again on the same day: status 1 after 33 seconds, the step of the backend's tests was the last one, and the file was deleted.

Seen there, and older than this trial: the line "check.sh: FAILED at step" was not printed. With the Bash 3.2 of macOS, the trap of the script does not run for a step in parentheses, and the two pytest steps in `backend/` are written that way. A script of six lines showed the same with no pytest: `implementer` saw it, and no log of it was kept. In the run that the main agent repeated, the line was not printed either. The script still stops. It was not changed.

### GitHub

- `.github/workflows/checks.yml` is not changed, so its first job gets the default of 6 workers. The runner `ubuntu-latest` has 4 processors and 16 GB of memory for a public repository, which this one is (https://docs.github.com/en/actions/reference/runners/github-hosted-runners, read on 2026-12-29 through a tool that sums up).
- Why 6 should fit there (INFERENCE): the tests wait more than they compute. With 6 workers the backend step used about 84 seconds of processor time in about 32 seconds, which is 2.6 processors, and the evaluation about 99 in about 30, which is 3.2. Both are below 4, though the processors of the runner may be slower.
- **The run on GitHub**, added by the main agent after the reads of the change: pull request #71 ran on GitHub at commit `0e2f070`, and both jobs passed. The job `checks` took 3 minutes 36 seconds, against 5 minutes 23 seconds in #70, and `storage-on-sql-server` 48 seconds, against 54: the main agent read the start and the end of each job on GitHub. By the logs of the two jobs, as `reviewer` and `reuse-checker` each read them: `./scripts/check.sh` took about 172 seconds, against about 284; the tests of the backend 36, against 106; those of the evaluation 65, against 127. The numbers of tests are the same in both pull requests: 499 passed and 30 skipped in the backend, 289 in the evaluation, 4 browser tests. This is one run. If a test ever fails there only for lack of time, the variable can be set to a smaller number for that job.
- The times to compare with, from pull request #70: the job `checks` took 5 minutes 23 seconds, of which `./scripts/check.sh` took 284 seconds, with 106 seconds for the tests of the backend and 127 for those of the evaluation. The job `storage-on-sql-server` took 54 seconds; it starts pytest without `-n` and is not changed.

### What was not checked

- A run with workers on a busy computer, where the time limits of the tests are nearest.
- Ctrl-C during a run with workers.
- The storage tests against a SQL Server with workers. They must not run that way. `reviewer` saw in the code that `./scripts/check.sh` would run them in 6 workers when the variables of the test database are set in the shell: `docs/status.md` warns of it now.
- A value of the variable that is no number: by a run of `reviewer`, with `abc` the plugin warned, did not take it and started 10 workers, one for each processor. The tests still ran.
- A cloud session, and a computer with fewer than 6 processors.
- The code of the two packages line by line.
