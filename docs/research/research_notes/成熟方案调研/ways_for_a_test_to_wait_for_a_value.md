# Ready ways for a test to wait for a value

Research for the repair of two tests in `backend/tests/test_send_message.py`. The note recommends and does not decide.

All links were accessed on 2026-12-30. Nothing was installed or run.

How each source was read:

- **[read]** The page was opened and read. The web tool sums a page up, so quotes are in close words. Long files may be cut.
- **[snippet]** Only a search result was seen.
- **[own]** My own inference.

Kinds of evidence: **measured** (counts, studies), **vendor** (a maker's documents), **one person** (an issue, a post), **code** (source code that was read). A page without a date is a living page, and is marked "no date".

## The problem in one paragraph

The stand-in sends a piece and only then runs `plan.pieces_sent += 1` (`backend/tests/model_stand_in.py`, lines 536 to 544 and 577 to 585). The test reads the counter in another thread as soon as the piece arrives. So it can read the old number. The writer gives no signal, by the owner's choice of 2026-12-29. The stand-in then holds at `hold_after`, so the counter cannot pass the expected number [own, from lines 626 to 642]. A test can wait for "at least N" and then assert "exactly N".

## 1. The standard library and the packages the backend already has

| Checked | Fits? | Why |
|---|---|---|
| Loop with `time.monotonic` and `time.sleep` | Works | But the loop is the project's own code. `backend/tests/test_browser.py` (line 102) already has one. |
| `test.support.sleeping_retry`, `busy_retry` | Works, with a warning | A ready loop with a deadline. See the table and question 4. |
| `threading.Condition.wait_for(predicate, timeout)` | No | It checks the predicate, then sleeps in `wait()` until a notify or the timeout. Nobody notifies, so it would sleep the whole time. code [read, no date]: https://raw.githubusercontent.com/python/cpython/3.13/Lib/threading.py |
| `threading.Event.wait(t)` | Only as a sleep | It waits for a signal. There is none [own]. |
| `asyncio.wait_for`, `anyio.fail_after` | No | They put a deadline on async work. The loop that reads the value stays own code, and these tests are not async [own]. |
| `queue.get`, `concurrent.futures`, `Thread.join`, `signal`, `sched` | No | Each needs a signal or a finished thread, or does not test a value [own]. |
| `pytest`, `pytest-xdist` | No | I found no public wait helper [own; the whole API was not read]. pytest's page on unstable tests names none: https://docs.pytest.org/en/stable/explanation/flaky.html (vendor, [read], no date) |
| `pytest-httpserver` 1.2.1 `HTTPServer.wait` | No | It waits until the expected requests were handled. Here the request is held open. No general predicate helper. code [read], tag 1.2.1, date of the tag not checked: https://raw.githubusercontent.com/csernazs/pytest-httpserver/1.2.1/pytest_httpserver/httpserver.py |
| `playwright` 1.63.0 (Python) | No | `expect.toPass` belongs to the JavaScript test runner. A maintainer told Python users to ask pytest. vendor [read], 2024-11-13: https://github.com/microsoft/playwright/issues/33571. `expect.poll` in Python: I saw no sign of it, unverified. |
| `starlette`, `werkzeug`, `httpx2`, `urllib3`, `azure-core` | No | Web and HTTP parts. Their retries are for requests, not for a value in the test [own; their APIs were not all read]. |

## 2. Outside packages

| Candidate | License (read at) | Maintainer | Latest release | Use: stars; downloads last month (measured) | Fit | Data that leaves | Cost | Criticism and limits |
|---|---|---|---|---|---|---|---|---|
| `test.support.sleeping_retry` (in Python) | PSF-2.0 [own: part of CPython; file not read for this] | CPython core team | with each Python | used in CPython's tests; no count | Good. Fails with `AssertionError`. Waits 10 ms, doubles, at most 1 s | none [own] | no install. Present in the local Homebrew Python 3.13.2 (file seen). CI: unverified | The docs say the `test` package is for Python's own use, "discouraged" outside, may change without notice. typeshed lists no `test` module, so strict mypy would likely need an override [own] |
| `tenacity` | Apache-2.0 (LICENSE) | Julien Danjou | 9.2.1, 2026-10-07 | 8.9k; 443 million | Good. `retry_if_result`, `stop_after_delay`, `wait_fixed`. Has `py.typed`. Clock is `time.monotonic` | none [own: no dependency needed at run time] | new in the backend: wheel 32 KB, about 1 hour to read. Same version is already in `evaluation/uv.lock` | A retry library, not a test helper. Raises `RetryError` by default. The time limit is checked between tries and does not cut a running one [snippet]. 27 open issues |
| `busypie` | Apache-2.0 (LICENSE) | Eli Segal (rockem) | 0.6.1, 2026-02-07 | 23; 96 thousand | Good words: `wait().at_most(2, SECOND).until(lambda: ...)` | none [own] | new: wheel 43 KB, about 1 hour | Small use. No `py.typed`, so a mypy override. 3 open issues (2020 to 2024). Default interval unverified |
| `waiting` | BSD-3-Clause (LICENSE) | Rotem Yaari (vmalloc) | 1.5.0, 2024-08-28 | 55; 708 thousand | Fits: `wait(predicate, timeout_seconds=, sleep_seconds=)` | none [own] | new: wheel 6 KB, about 1 hour | Default sleep is 1 s. Uses `time.time`, not a monotonic clock. No `py.typed`. Classifiers stop at Python 3.12 |
| `polling2` | MIT (LICENSE.md) | Donal Mee | 0.5.0, 2021-07-19 | 61; 1.25 million | Fits: `poll(target, step=, timeout=)` | none [own] | new: wheel 6 KB, about 1 hour | No release in 5 years. Uses `time.time`. A timeout of 0 means no limit. Open issue "Signs of life?" (2024-06-24, one person). No `py.typed` |
| `backoff` | MIT (LICENSE) | litl (Bob Green) | 2.2.1, 2022-10-05 | 2.7k; 136 million | `on_predicate` would work | none [own] | new: wheel 15 KB | **Archived on 2025-08-08.** Fails the upkeep test. Random jitter by default |
| `stamina` | MIT (PyPI) | Hynek Schlawack [own, from the site address] | 26.2.0, 2026-11-15 | not checked | Poor: retries on exceptions, not on a return value | not checked | 2 new packages (needs `tenacity`) | Made for production retries |

Sources, all [read]. Release data and size (vendor, dated by the release): `https://pypi.org/pypi/<name>/json` for tenacity, busypie, waiting, polling2, backoff, stamina. Downloads (measured, 2026-12-30): `https://pypistats.org/api/packages/<name>/recent`. Stars, issues, archive note (measured, no date): https://github.com/jd/tenacity , https://github.com/rockem/busypie/issues , https://github.com/vmalloc/waiting , https://github.com/ddmee/polling2/issues , https://github.com/litl/backoff . License files (code): `LICENSE` or `LICENSE.md` in those repositories. Clocks and `py.typed` (code): https://raw.githubusercontent.com/jd/tenacity/9.2.1/tenacity/__init__.py , https://raw.githubusercontent.com/vmalloc/waiting/master/waiting/deadlines.py (uses `flux` if installed, else `time.time`), https://raw.githubusercontent.com/ddmee/polling2/master/polling2.py , and the file lists under `https://api.github.com/repos/<owner>/<name>/git/trees/`. stamina's `on`: https://stamina.hynek.me/en/stable/api.html (vendor, no date).

Seen in search results and not compared [snippet]: `w8ing`, `assertion`, `polling`, `waiter`. `wait-for2` is a replacement for `asyncio.wait_for`, not for this.

## 3. Plugins that run a failed test again

| Plugin | License | Latest | Use (measured) | Note |
|---|---|---|---|---|
| `pytest-rerunfailures` (pytest-dev) | MPL-2.0 | 16.7, 2026-09-17 | 489 stars, 28 open issues; 48 million a month | By default only the last try shows a traceback. Earlier failures are thrown away |
| `flaky` (box) | Apache-2.0 | 3.8.1, 2024-03-12 | 3.4 million a month | 32 open issues, one asks "is this project dead?" (2023-07-12, one person) |

Sources [read]: https://pypi.org/pypi/pytest-rerunfailures/json , https://pypi.org/pypi/flaky/json , https://raw.githubusercontent.com/pytest-dev/pytest-rerunfailures/master/README.rst (vendor, no date), https://github.com/box/flaky/issues , the two `LICENSE` files and pypistats.

**They hide this fault. They do not repair it** [own]. The test still reads too early. A second try usually wins the race, so the run turns green. pytest's page says reruns "mitigate" the effect by giving more chances (vendor, [read]). Martin Fowler treats a test that passes on a rerun as the problem itself (one person, [read], 2011-04-14: https://martinfowler.com/articles/nonDeterminism.html). The plugin would also rerun real faults that fail only sometimes [own].

## 4. How mature projects wait in their own tests (code, [read], no date)

| Project | What it does | Deadline | Interval | Link |
|---|---|---|---|---|
| CPython | `for _ in support.sleeping_retry(SHORT_TIMEOUT)`. `_TestCondition.assertReachesEventually(func, value)` waits until a count of woken waiters reaches a value. **This is our case.** | 30 s | 10 ms, doubles to 1 s | https://raw.githubusercontent.com/python/cpython/3.13/Lib/test/support/__init__.py , https://raw.githubusercontent.com/python/cpython/3.13/Lib/test/_test_multiprocessing.py |
| Django | `AdminSeleniumTestCase.wait_until(callback)` hands to Selenium's `WebDriverWait` | 10 s | 0.5 s | https://raw.githubusercontent.com/django/django/stable/5.2.x/django/contrib/admin/tests.py , https://raw.githubusercontent.com/SeleniumHQ/selenium/trunk/py/selenium/webdriver/support/wait.py |
| Trio | own loops: `while register[0] != "finished": time.sleep(0.01)` | none | 10 ms | https://raw.githubusercontent.com/python-trio/trio/main/src/trio/_tests/test_threads.py |
| Werkzeug | own loops in `wait_ready`, `wait_for_log` | none | 0.1 s | https://raw.githubusercontent.com/pallets/werkzeug/main/tests/conftest.py |
| uvicorn | own loops: `while not server.started` | none | 10 to 50 ms | https://raw.githubusercontent.com/encode/uvicorn/master/tests/utils.py |
| Playwright (JavaScript) | `expect.poll`, `expect.toPass` | 5 s; `toPass` none | 100, 250, 500, 1000 ms | https://playwright.dev/docs/test-assertions (vendor) |
| Awaitility (Java) | `await().until(...)` | 10 s | 100 ms, first delay 100 ms | https://www.awaitility.org/docs/usage/defaults/ (vendor) |
| testify (Go) | `assert.Eventually(cond, waitFor, tick)` | given by caller | given by caller | https://raw.githubusercontent.com/stretchr/testify/master/assert/assertions.go |

Starlette's `tests/middleware/test_base.py` and anyio's `tests/test_from_thread.py` showed fixed sleeps and blocking waits, and no poll for a value (only these files were read; anyio's file list of waits is from the summing tool). Criticism of `Eventually`: issue 1418 reports overlapping condition calls in its sibling `EventuallyWithT` (one person, [snippet], 2023): https://github.com/stretchr/testify/issues/1418

In the projects read, a hand-written loop is common. Some have no deadline. Our rule does not allow that way when a mature option fits [own].

## 5. Published advice

- Never use a bare sleep. Use a callback, else poll. Keep the interval short and the total limit generous. Keep both as named, adjustable values. A callback is better than a poll. Fowler, 2011-04-14 (one person, [read]).
- In a study of 201 fixes in 51 Apache projects, async waiting was a leading cause of unstable tests. 54% of those were fixed with a `waitFor` call. 34% of async-wait tests used a simple time delay to order events. Luo and others, 2014 (measured, **[snippet]**; the PDF could not be opened as text): https://huang.isis.vanderbilt.edu/cs8395/paper/flakytest.pdf
- Criticism of polling [own]: it wastes up to one interval; a deadline that is too short fails again on a loaded runner; it hides that the code gives no signal. None of these is serious here: the value only goes up, then stays, and a passing run ends as soon as it is there.
- For this project [own]: deadline `STAND_IN_WAIT_SECONDS` (10 s, `backend/tests/conftest.py`), interval 10 ms, both as named values. A long deadline costs nothing when the test passes.

## What the choice left out

The stand-in could set a `threading.Event` or notify a `Condition` after it counts, and the tests could wait with no poll. The owner chose on 2026-12-29 not to change the stand-in.

## Recommendation

**Use `tenacity` 9.2.1 as a development package of the backend.** It is mature by every point of `AGENTS.md`, is typed, needs no other package, and the same version is already locked in `evaluation/`. It costs one wheel read (about 1 hour) and a few lines in `docs/sources.md`.

A sketch, not run [own]:

```python
Retrying(
    retry=retry_if_result(lambda sent: sent < 2),
    stop=stop_after_delay(STAND_IN_WAIT_SECONDS),
    wait=wait_fixed(COUNTER_POLL_SECONDS),
    retry_error_callback=lambda state: state.outcome.result(),
)(lambda: held.pieces_sent)
assert held.pieces_sent == 2
```

`retry_error_callback` is there so that a timeout ends in the plain `assert` with the last number, not in `RetryError` [own; mypy was not run on it]. One small shared function in `conftest.py` can hold it, as code that only connects [own].

**Second choice, with no install:** `test.support.sleeping_retry`. CPython uses it for this same job. Against it: its own documents discourage outside use (https://docs.python.org/3.13/library/test.html, vendor, [read]).

**Not advised:** an own loop (`tenacity` fits, so the rule asks for it), `backoff` (archived), `polling2` (no release since 2021), rerun plugins (they hide the fault).

A related record: `docs/sources.md` (row of `run_in_order.py`, 2026-12-29) kept an own wait loop and noted that `tenacity` could take its place. The owner may want both cases handled the same way [own].

## Not found or not verified

- Whether the Python on the CI runner holds the `test` package.
- Whether the 2026-12 reads of the `tenacity` 9.2.1 wheel for `evaluation/` meet the rule for a new tool of the backend. It is listed in `docs/research/research_notes/成熟方案调研/license_files_outside_dist_info.md` (line 324).
- The content of the `tenacity`, `busypie`, `waiting` and `polling2` wheels. None was downloaded.
- Run time of any candidate. No source gives it.
- Default poll interval of `busypie`.
- `expect.poll` in Playwright for Python: the generated file was too long to read whole.
- The study of Luo and others was not read.
- pytest's own tests were not searched. Django's main branch path gave "not found", so the 5.2 branch was read.
- The sketch above was not run, and nothing shows that the two tests then pass.

## After the research, on 2026-12-30

Written when the repair was built. Unlike the part above, things were installed and run here.

**The choice.** The main agent chose `tenacity` 9.2.1 on 2026-12-30, under the owner's standing words for choices that are not major. The owner can change it. It is a package of the group `dev` of the backend, pinned to the version that `evaluation/uv.lock` has.

**The read of the wheel.** The main agent read it on 2026-12-30, from the installed files in `evaluation/.venv`, with `grep` and by eye, with no download.

- The wheel is `tenacity-9.2.1-py3-none-any.whl`, 32,310 bytes, SHA-256 `9e56f17539296baab7beabb08b92f6ee3d7be92d8be72d763360677c2ad6580e` by the lock file. It is one wheel for every system.
- `RECORD` names 13 files `.py`, the marker `py.typed`, and in `tenacity-9.2.1.dist-info` the files `METADATA`, `WHEEL`, `RECORD`, `INSTALLER`, `REQUESTED` and `licenses/LICENSE`. There is no compiled file, no archive, no font and no data file. The check of the plan found that all 19 files with a hash in `RECORD` match it.
- `METADATA` says `License-Expression: Apache-2.0`. It names no package that it needs to run. `reno`, `sphinx`, `pytest` and `tornado` are only for the extras `doc` and `test`.
- `LICENSE` is the text of the Apache License 2.0. Its line "Copyright [yyyy] [name of copyright owner]" is not filled in. The names are in the files `.py` only: Ray Holder (2013-2014), Joshua Harlow, Julien Danjou, Étienne Bersac (2016) and Elisey Zanko (2017). No file names other terms.
- What the files say about other sources. `_utils.py`, line 35, calls one function a "Backport of `typing.override`". That comes from Python (PSF-2.0, on the list of `AGENTS.md`). It has no notice of its own, and whether code was copied is not stated. `_version.py` says that `vcs-versioning` generated it. `wait.py` links a post of AWS and a page of Google Cloud as descriptions of the algorithms, and `_utils.py` links Wikipedia, with no sign of copied text. `tornadoweb.py` imports `tornado`, which is optional and is not installed. None of these needs the owner first.
- ScanCode Toolkit (`scancode-toolkit-mini` 33.0.0) then read a copy of the same files without `__pycache__`, with every network connection refused. It read 20 files with no error, and the scan took 8.5 seconds by the timings of the tool. A first start had failed and read nothing, because its temporary folder was outside the folder that the sandbox of the trial allows to write. It found Apache-2.0 in 13 files: 12 files `.py` with a notice, and `LICENSE`, the whole text with a score of 100. For `METADATA` it gave "Apache-2.0 AND LicenseRef-scancode-unknown-license-reference": the unknown reference is the line `License-File: LICENSE`, which only names the license file. `_version.py`, `py.typed`, `RECORD`, `WHEEL`, `INSTALLER` and `REQUESTED` have no notice. It found no other terms.

**The trial.** The main agent ran the wait with the environment of `evaluation/`, before the build. A count that came 0.2 s late was given back after 0.20 s. A count that never came was given back as 0 after 0.31 s, with a longest wait of 0.3 s. A count over the number was given back at once.

**What was built.** The function `pieces_sent_after_a_wait` in `backend/tests/conftest.py`. It differs from the sketch above in one place: when the wait runs out, it reads the counter once more, and does not take the last result from the state of `tenacity`. The strict rules of mypy accept it with no exception.

**The runs with faults.** They were run in copies of `backend/` outside the repository.

| Fault | Result |
|---|---|
| `time.sleep(0.2)` between the send and the count, tests as they were | Both failed: "assert 1 == 2" and "assert 0 == 1" |
| The same sleep, repaired tests | Both passed |
| No sleep, the number 3 in the wait and in the assert of the first test | Failed by its own assert after 10.13 s: "assert 2 == 3" |
| No sleep, the wait for 2 kept and the number 1 in the assert | Failed after 0.12 s: "assert 2 == 1" |

The limit of the runs with the sleep: they show that the wait repairs this order of events. They do not show that this order caused the failures on GitHub.

What the runs follow. The check of the plan named the published methods, all seen on 2026-12-30.

- A sleep between two steps that forces the rare order. FlakeRake (Rahman and others, 2024) puts sleep calls into code to bring out tests that fail by timing. It is for Java, so it is a method that is followed, and no tool that is installed: https://par.nsf.gov/servlets/purl/10611239 (**[snippet]**). Mark Seemann, "Testing races with a slow Decorator", 2025-06-02, calls the way "only near-deterministic": https://blog.ploeh.dk/2025/06/02/testing-races-with-a-slow-decorator/ (one person, **[read]**).
- A wrong number on purpose. This is mutation testing by hand. `mutmut` 3.10.0 (BSD-3-Clause, 2026-12-02) is the mature tool for it. It was not tried, and it is not installed for two edits.

**Also compared by the check of the plan, and not better than `tenacity`.**

- `w8ing` 1.0.2 (MIT): its last release is of 2020-04-12.
- `qtbot.waitUntil` of `pytest-qt`: for programs of Qt.
- PyHamcrest and `brunns-matchers` 3.6.0: no matcher that polls was found.
- Playwright for Python has no `poll` and no `to_pass` in its assertions. This settles the line on `expect.poll` that is marked "unverified" above.
