# A trial: the project's own stand-in on `pytest-httpserver` (2026-12-24)

Everything ran on one computer against 127.0.0.1, in the night of 2026-12-24 (US Eastern Time), by an `implementer` on Opus in a scratch folder. No real model and no real key was used. No file of the repository was changed. The check for hand-made parts had marked the HTTP half of the project's own stand-in as hand-made, if it stays on Python's `http.server`: see the end of task 4 in `docs/tasks.md`. The question: can the HTTP half of `backend/tests/model_stand_in.py` move onto `pytest-httpserver` 1.2.1 (MIT), with the tests of the product unchanged?

**Answer: yes, with two pieces of glue that rest on details of Werkzeug.** All 201 tests pass, and the three browser tests pass. The file does not become shorter. The hard part is a client that closes the connection while the stand-in writes. No test of the product checks that case. A first version failed at it, and all tests still passed.

"Run" means that a run showed it. "Read" means that the source of the installed package shows it. "Inferred" means a conclusion from these.

## Method

- `<TRIAL>/backend` is a copy of the tracked files of `<REPOSITORY>/backend`. The runs used the environment of the backend: `pytest-httpserver` 1.2.1, Werkzeug 3.1.9, Python 3.13.2.
- The runs started with an almost empty environment. Every address was 127.0.0.1. No model provider was called.
- Only `tests/model_stand_in.py` was replaced in the copy. No test and no file of `app` was changed.
- A small plugin of pytest printed where `app`, `app.agent`, `model_stand_in` and `conftest` came from. All came from `<TRIAL>/backend`. No module came from `<REPOSITORY>` outside its environment.
- `probe.py` asked the original and the new stand-in the same things over plain sockets.
- Two versions were written. The first used only the closing of the response to notice a failed write. The second is the one at the end of this section.

## 1. Do the tests pass? (run)

Yes.

```text
original, run 1        201 passed, 27 skipped, 3 deselected in 137.79s
original, run 2        201 passed, 27 skipped, 3 deselected in 137.50s
first version          201 passed, 27 skipped, 3 deselected in 137.86s
second version, run 1  201 passed, 27 skipped, 3 deselected in 137.94s
second version, run 2  201 passed, 27 skipped, 3 deselected in 137.60s
second version, run 3  201 passed, 27 skipped, 3 deselected in 137.50s
```

## 2. A held stream (run)

The pieces go out one by one, and the stream goes on after `let_go()`. Werkzeug writes and flushes each piece that the generator gives (read).

Tests that show it: `test_the_pieces_are_delivered_while_the_answer_is_written`, `test_the_reasoning_is_delivered_while_the_model_writes_it`, `test_a_streamed_answer_carries_the_headers_and_is_not_held_back` and `test_the_product_starts_the_api_and_an_answer_streams_through_it`.

```text
held: before let_go ['one'] | finished False
held: after let_go ['two', 'three', 'END'] | finished True | closed early False
```

## 3. A closed connection (run)

**During a hold: yes**, 0.03 to 0.04 seconds after the close in the second version. The original took 0.04 seconds in its one run. The handler reaches the socket through `request.environ["werkzeug.socket"]`. The check of the socket is the code of the original.

**During a write: yes, but only with glue.** The first version waited for Werkzeug to close the generator. That did not happen. After the failed write, Werkzeug reads what is left in the socket. This read raised a second error, and Werkzeug then skipped the step that closes the response. The log of `pytest-httpserver` also keeps the response, so the generator is not cleaned up (inferred). Neither `connection_closed_early` nor `finished` was set.

```text
the first version:
closed in a write (close): noticed False pieces_sent < 400 True, finished False
closed in a write (reset): noticed False pieces_sent < 400 True, finished False

why:
connection_dropped was called with:
   ConnectionResetError raised at serving.py line 359 - data = self.rfile.read(10_000_000)
   BrokenPipeError raised at serving.py line 310 - self.wfile.write(hex(len(data))[2:].encode())

the second version, the same in three runs:
closed in a write (close): noticed True pieces_sent < 400 True, finished True
closed in a write (reset): noticed True pieces_sent < 400 True, finished True
```

In the first version `finished` also stayed unset after a close in a hold, in one of two runs.

The second version uses the method `connection_dropped` of Werkzeug's `WSGIRequestHandler`. Its text says: called if the connection was closed by the client. `HTTPServer` has no argument for a handler class, so the class is set on `HTTPServer.server` just after the start.

Is this documented? In the installed files, `connection_dropped` has a documentation text, and `run_simple` documents a parameter for a handler class. `werkzeug.socket` has no text there. The documentation on the web was not read. Setting the handler class on the running server is not described by `pytest-httpserver`.

## 4. The silent plan (run)

Yes. The client got no byte in one second, not even the status line. The close was noticed. Werkzeug sends the status line with the first piece (read), so a generator that waits first sends nothing.

One difference: after `let_go()` the new stand-in sends an empty answer with status 200. The original closes the connection with no answer. `stop()` also lets silent plans go. No test depends on this.

## 5. Several requests at once (run)

Yes. A second request was answered during a hold, and 20 held answers were open together. `test_two_conversations_answer_at_the_same_time` passes. The mode is `HTTPServer(threaded=True)`. The documentation text of the class describes this parameter (read). The default is `False`.

## 6. The record of requests (run)

The log holds the method, path, headers and body, also for requests that get a 404. The status for a request with no handler is 500 by default. The documented attribute `no_handler_status_code` sets it to 404.

```text
GET /v1/models?a=b -> HTTP/1.1 404 NOT FOUND
POST /v1/other -> HTTP/1.1 404 NOT FOUND
   record: GET /v1/models made-up {}
   record: POST /v1/other made-up {'model': 'made-up', 'messages': [...]}
```

Three differences:

- The log gets an entry when the handler returns, not when the request arrives (read). A streamed response returns before its first piece, so held and silent requests are in the log during the hold. `plan.arrived` is set a moment before the entry. No test uses `arrived`.
- Werkzeug writes names of headers as `X-Api-Key`. A test looks for `x-api-key` in a plain `dict`, so the new file makes the names lower case.
- `path` no longer holds the part after `?`. No test looks at it.

## 7. `stop()` during a hold (run)

It ends, as fast as the original. Five stops each. No thread was left.

```text
                 original           second version (three runs)
nothing held     0.501 to 0.502 s   0.501 to 0.502 s
a held stream    0.300 to 0.301 s   0.298 to 0.301 s
a silent plan    0.300 to 0.301 s   0.300 to 0.303 s
```

## 8. The browser tests (run)

They were run in the copy, so nothing was written into `<REPOSITORY>`. `frontend/` and its `node_modules` were copied, and the page was built there. The build called `tsc -b` and `vite build` directly and not through `npm`, because `npm` writes logs into the home folder.

```text
second version  3 passed, 228 deselected in 17.05s
original        3 passed, 228 deselected in 16.31s
```

## 9. The size

The original has 381 lines. The second version has 383. The first version, with no notice of a failed write, has 366. ruff and mypy with the settings of the project find nothing in the second version (run).

- **Gone, about 60 lines (counted by hand):** the server and its thread, `shutdown`, `server_close` and `join`, `do_GET`, `do_POST`, the reading of the body, the record and its lock, the switched-off log, the writing of status, headers and pieces.
- **Added, about 60 lines (counted by hand):** the server object and its one rule, the method that answers a request, the generator around the events, the change of a logged request into `RecordedRequest`, and the handler class that tells a plan about a failed write.
- **Kept:** the events of the provider, the plans, the hold and the check of the socket. The events moved from methods into generator functions. That makes the diff look larger than the change is.

No piece copies something that `pytest-httpserver` or Werkzeug offers, as far as the parts that were read show. (Added by the main agent: the check for hand-made parts later named one such piece, the queue of planned answers, for which `pytest-httpserver` has handlers that serve one time. The trial did not try them. See the end of task 4 in `docs/tasks.md`.) The new server writes a line for each request to the error output. pytest hides it when a test passes.

## 10. What could break at a new version

- `request.environ["werkzeug.socket"]`: no documentation in the installed files. Without it, the notice of a close during a hold is lost.
- Setting `RequestHandlerClass` on `HTTPServer.server` after the start. It depends on how `pytest-httpserver` makes its server.
- `connection_dropped`: it has a documentation text, but which failures reach it is an internal matter.
- The status line goes out with the first piece. The silent plan needs this.
- The log gets its entry before the first piece of a stream. The name of the model in the answer and the tests that read requests during a hold need this.

The tests would show a break in the first, and probably in the last two (inferred). They would not show the loss of the notice of a failed write. A change to the server that fails outright would show at once.

## 11. Verdict

The HTTP half fits on `pytest-httpserver`, and the tests need no change. The server, thread, port, reading, threaded mode, streaming and log fit well. Two things do not fit by themselves: the package gives no way of its own to notice a closed connection, neither in a hold nor in a write. The glue for this reaches through the package into Werkzeug.

The gain is less hand-made HTTP code, not a shorter file. If the notice of a failed write is not needed, the first version is enough and simpler, but then `finished` is not reliable after a client has closed the connection. That is a choice for the owner.

## What was not done or not verified

- The 27 skipped tests need a SQL Server. They were skipped with both stand-ins.
- `./scripts/check.sh` was not run.
- The web documentation of both packages was not read, so "not documented" is only about the installed files.
- Only macOS was tried. The order of errors after a close can differ on Linux, where the automatic checks run.
- The limit of 30 seconds for a hold was not tried.
- No other version of `pytest-httpserver` or Werkzeug was tried.

## What the main agent checked

- It ran the tests again in the copy of the trial, with the second version of the stand-in and the plugin that prints where modules come from. Its command gave pytest no folder, so the run took the tests of `scripts/` too, as `./scripts/check.sh` does: 366 passed, 27 skipped, 3 deselected in 138.50 seconds. That is the count of `./scripts/check.sh` on the repository. `app`, `app.agent`, `model_stand_in` and `conftest` came from the copy, and no module came from the repository outside its environment.
- The file `original_model_stand_in.py` of the trial is the same as `backend/tests/model_stand_in.py` of the repository, byte for byte.
- After the runs, `git status` of the repository showed no change, and no process of the trial was left.
- It did not run `probe.py` again, and not the browser tests in the copy. The outputs printed above are the trial agent's.
- It did not read the source of `pytest-httpserver` or of Werkzeug. Every statement marked "read" is the trial agent's.

## Sources

All read or used on 2026-12-24.

- `pytest-httpserver` 1.2.1, MIT, and Werkzeug 3.1.9, BSD-3-Clause, as installed in the environment of the backend by its lock file. Their rows are in `docs/sources.md` and in the lock file of the backend. The trial read their installed source and documentation texts. Their documentation on the web was not read.
- In the project: `backend/tests/model_stand_in.py`, `backend/tests/conftest.py`, the five test files that use the stand-in, `scripts/check.sh`, and the script `product_checks.sh` in `sdk_2_0_16_trial.md`.

## The scripts

`<TRIAL>` is the folder of the trial and `<REPOSITORY>` is the repository. Two more scripts, `make_new_file.py` and `make_second_version.py`, only wrote the two versions of the new file. They are not printed: the second version is printed whole below.

### `run.sh`

```bash
#!/usr/bin/env bash
# Runs a tool of the environment of the backend on the copy in the trial, with an almost empty environment.
#   run.sh <repository> <name of the output> <tool and its arguments>
set -uo pipefail
trial="$(cd "$(dirname "$0")/.." && pwd)"
repository="$1"; output="$2"; shift 2
cd "$trial/backend"
env -i PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin" HOME="$HOME" TMPDIR="$trial/tmp" LANG=en_US.UTF-8 \
  PYTHONDONTWRITEBYTECODE=1 uv run --no-sync --project "$repository/backend" "$@" > "$trial/output/$output.log" 2>&1
echo "exit $?" >> "$trial/output/$output.log"
```

### `probe.py`

```python
"""Asks one stand-in directly over sockets of 127.0.0.1.   probe.py <file of a stand-in>"""

import importlib.util
import json
import socket
import sys
import threading
import time

specification = importlib.util.spec_from_file_location("stand_in_under_test", sys.argv[1])
module = importlib.util.module_from_spec(specification)
sys.modules["stand_in_under_test"] = module
specification.loader.exec_module(module)
BODY = json.dumps({"model": "made-up", "messages": [{"role": "user", "content": "Hi"}]})


def ask(stand_in, path="/v1/messages", method="POST", body=BODY) -> socket.socket:
    port = int(stand_in.address.rsplit(":", 1)[1])
    client = socket.create_connection(("127.0.0.1", port), timeout=5)
    client.sendall(
        f"{method} {path} HTTP/1.1\r\nHost: 127.0.0.1\r\nx-api-key: made-up\r\nContent-Length: {len(body)}\r\n\r\n{body}".encode()
    )
    return client


def read_for(client: socket.socket, seconds: float) -> str:
    # Reads what comes in this time, or until the end of the stream.
    client.settimeout(seconds)
    got = b""
    try:
        while piece := client.recv(65536):
            got += piece
        return got.decode() + "<END>"
    except TimeoutError:
        return got.decode()


def pieces(text: str) -> list[str]:
    return [p for p in ("one", "two", "three") if f'"{p}"' in text] + (["END"] if text.endswith("<END>") else [])


with module.running_stand_in() as s:
    plan = s.answer_and_hold("one", "two", "three", hold_after=1)
    client = ask(s)
    before = read_for(client, 0.4)
    print("held: before let_go", pieces(before), "| finished", plan.finished.is_set())
    s.answer("one")
    print("second request during the hold:", pieces(read_for(ask(s), 2)))
    plan.let_go()
    print("held: after let_go", pieces(read_for(client, 2)), "| finished", plan.finished.wait(1), "| closed early", plan.connection_closed_early.is_set())
    print("head:", before.split("\r\n\r\n")[0].split("\r\n"))

    plan = s.answer_and_hold("one", "two", hold_after=1)
    client = ask(s)
    read_for(client, 0.3)
    started = time.monotonic()
    client.close()
    print("closed in a hold: noticed", plan.connection_closed_early.wait(5), f"after {time.monotonic() - started:.3f} s, pieces_sent {plan.pieces_sent}, finished {plan.finished.wait(5)}")

    for how in ("close", "reset"):
        plan = s.answer(*["x" * 100_000] * 400)
        client = ask(s)
        client.recv(1000)
        if how == "reset":
            client.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b"\x01\0\0\0\0\0\0\0")
        client.close()
        print(f"closed in a write ({how}): noticed", plan.connection_closed_early.wait(5), f"pieces_sent < 400 {plan.pieces_sent < 400}, finished {plan.finished.wait(5)}")

    plan = s.stay_silent()
    client = ask(s)
    print("silent: got in 1 s", repr(read_for(client, 1)), "| recorded meanwhile", len(s.requests), "| arrived", plan.arrived.is_set())
    client.close()
    print("silent: noticed", plan.connection_closed_early.wait(5), "| finished", plan.finished.wait(5))
    plan = s.stay_silent()
    client = ask(s)
    read_for(client, 0.2)
    plan.let_go()
    print("silent, then let_go:", repr(read_for(client, 1))[:60])

    count = len(s.requests)
    for method, path, body in (("GET", "/v1/models?a=b", ""), ("POST", "/v1/other", BODY)):
        print(method, path, "->", read_for(ask(s, path, method, body), 1).split("\r\n")[0])
    time.sleep(0.1)
    for r in s.requests[count:]:
        print("   record:", r.method, r.path, r.headers.get("x-api-key"), r.body)
    s.fail(400, echo_key=True)
    print("fail:", read_for(ask(s), 1).split("\r\n\r\n")[1])

    # Many at once: 20 held answers, all open together.
    plans = [s.answer_and_hold("one", "two", hold_after=1) for _ in range(20)]
    clients = [ask(s) for _ in plans]
    together = [pieces(read_for(c, 0.3)) for c in clients]
    for p in plans:
        p.let_go()
    print("20 held together:", all(t == ["one"] for t in together), "| all ended:", all("END" in pieces(read_for(c, 2)) for c in clients))

for held in (False, True, "silent"):
    times = []
    for _ in range(5):
        s = module.ModelStandIn()
        s.start()
        client = None
        if held:
            plan = s.stay_silent() if held == "silent" else s.answer_and_hold("one", "two", hold_after=1)
            client = ask(s)
            read_for(client, 0.2)
        started = time.monotonic()
        s.stop()
        times.append(time.monotonic() - started)
        if client:
            client.close()
    print(f"stop(), held={held}: {min(times):.3f} to {max(times):.3f} s")
time.sleep(0.3)
print("threads left:", threading.active_count() - 1)
```

### `why_not_closed.py`

```python
"""Shows what Werkzeug does after the client has closed the connection in a write.   why_not_closed.py <file of a stand-in>"""

import sys
import time
import traceback

sys.argv.append("quiet")
source = open(__file__.replace("why_not_closed", "probe")).read().split("\nwith module.running")[0]
exec(source)

from werkzeug.serving import WSGIRequestHandler


def tell(self, error, environ=None):
    chain = [error, error.__context__]
    print("connection_dropped was called with:")
    for one in chain:
        if one is not None:
            last = traceback.extract_tb(one.__traceback__)
            place = [f for f in last if f.filename.endswith("serving.py")][-1]
            print("  ", type(one).__name__, "raised at serving.py line", place.lineno, "-", place.line)


WSGIRequestHandler.connection_dropped = tell
with module.running_stand_in() as s:
    for what in ("write", "hold"):
        plan = s.answer(*["x" * 100_000] * 400) if what == "write" else s.answer_and_hold("one", "two", hold_after=1)
        client = ask(s)
        client.recv(1000) if what == "write" else read_for(client, 0.3)
        client.close()
        time.sleep(0.5)
        print(what, "| closed early", plan.connection_closed_early.is_set(), "| finished", plan.finished.is_set())
```

### `where_imports_come_from.py`

```python
"""A plugin of pytest: at the end of a run it prints where app and the stand-in were imported from."""

import sys

import pytest


def pytest_terminal_summary(terminalreporter: pytest.TerminalReporter) -> None:
    for name in ("app", "app.agent", "model_stand_in", "conftest"):
        module = sys.modules.get(name)
        terminalreporter.write_line(f"{name}: {getattr(module, '__file__', None) or getattr(module, '__path__', None)}")
    wrong = [n for n, m in list(sys.modules.items()) if "/second-milestone" in (getattr(m, "__file__", "") or "") and "/.venv/" not in m.__file__]
    terminalreporter.write_line(f"modules from the repository outside its environment: {wrong}")
```

## The new `model_stand_in.py`
```python
# A small local server that stands in for the model provider in the tests.
# It speaks the streaming format of the Anthropic Messages API, because
# "anthropic" is the provider type the product uses, so the tests take the
# same path through the SDK's runtime as a real run.
#
# The server is HTTPServer of the package pytest-httpserver, in its threaded
# mode. It gives the thread, the free port, the reading of requests and the
# log of requests. This file gives what the package does not have: the events
# of the provider, and plans that hold an answer.
#
# Each request takes the next plan from a queue, so a test says beforehand how
# the next answers behave. Plans signal with threading.Event objects, so a
# test waits for "the request arrived" or "the connection was closed" and
# never for a fixed time.
import json
import re
import select
import socket
import threading
from collections.abc import Generator, Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

from pytest_httpserver import HTTPServer
from werkzeug import Request, Response
from werkzeug.serving import WSGIRequestHandler

# How often a held answer looks whether the runtime has closed the
# connection. Short, so a test that waits for the close does not wait long.
CLOSE_CHECK_SECONDS = 0.05

# A held answer gives up after this long, so a test that forgets to let it go
# cannot keep a server thread alive for ever.
LONGEST_HOLD_SECONDS = 30.0

# Where a request carries its plan, for the handler of the connection.
PLAN_KEY = "model_stand_in.plan"


@dataclass
class RecordedRequest:
    method: str
    path: str
    headers: dict[str, str]
    body: dict[str, Any]

    def all_text(self) -> str:
        # The whole body as one text, for tests that look for a word anywhere
        # in what the runtime sent.
        return json.dumps(self.body)

    def system_prompt(self) -> str:
        system = self.body.get("system", "")
        if isinstance(system, str):
            return system
        return "".join(part.get("text", "") for part in system)

    def message_texts(self) -> list[tuple[str, str]]:
        # Each message as (role, text), with the text parts joined.
        texts = []
        for message in self.body.get("messages", []):
            content = message["content"]
            if isinstance(content, str):
                text = content
            else:
                text = "".join(
                    part.get("text", "") for part in content if part["type"] == "text"
                )
            texts.append((message["role"], text))
        return texts


@dataclass
class Plan:
    # The pieces of text to send, in order.
    pieces: list[str] = field(default_factory=list)
    # The pieces of reasoning to send, in order, in a thinking block before
    # the text block, as the provider does. Empty means no thinking block.
    reasoning: list[str] = field(default_factory=list)
    # When set, send this many pieces, then wait until the test calls
    # let_go(), then send the rest. The pieces of reasoning count first and
    # the pieces of text after them. So with three pieces of reasoning, 1
    # holds inside the reasoning, and 3 holds after the reasoning and before
    # the first piece of text.
    hold_after: int | None = None
    # When set, answer with this status and an error body instead.
    error_status: int | None = None
    # When True, the error body repeats the key that the request carried, as
    # a careless provider might.
    echo_key: bool = False
    # When True, accept the request and send nothing at all.
    silent: bool = False

    arrived: threading.Event = field(default_factory=threading.Event)
    finished: threading.Event = field(default_factory=threading.Event)
    connection_closed_early: threading.Event = field(default_factory=threading.Event)
    _go_on: threading.Event = field(default_factory=threading.Event)
    # Counts the pieces of reasoning and of text, as hold_after does.
    pieces_sent: int = 0

    def let_go(self) -> None:
        self._go_on.set()


class HandlerThatTellsThePlan(WSGIRequestHandler):
    def connection_dropped(
        self, error: BaseException, environ: dict[str, Any] | None = None
    ) -> None:
        # Werkzeug calls this when a write fails because the runtime has
        # closed the connection. It does not always close the generator then,
        # so the generator cannot tell the plan itself.
        plan: Plan | None = (environ or {}).get(PLAN_KEY)
        if plan is not None and not plan.finished.is_set():
            plan.connection_closed_early.set()
            plan.finished.set()


class ModelStandIn:
    def __init__(self) -> None:
        self._plans: list[Plan] = []
        self._all_plans: list[Plan] = []
        self._lock = threading.Lock()
        self._server = HTTPServer(host="127.0.0.1", port=0, threaded=True)
        self._server.no_handler_status_code = 404
        self._server.expect_request(
            re.compile(r".*/messages$"), method="POST"
        ).respond_with_handler(self._respond)

    @property
    def address(self) -> str:
        # The port is known only after start().
        return self._server.url_for("/").removesuffix("/")

    @property
    def requests(self) -> list[RecordedRequest]:
        return [recorded(request) for request, _ in self._server.log]

    def start(self) -> None:
        self._server.start()
        # HTTPServer has no argument for the class of the handler, so it is set
        # on the server that it has just made.
        assert self._server.server is not None
        self._server.server.RequestHandlerClass = HandlerThatTellsThePlan

    def stop(self) -> None:
        # Let every held answer go, so no server thread stays blocked.
        for plan in self._all_plans:
            plan.let_go()
        self._server.stop()

    def answer(self, *pieces: str, reasoning: list[str] | None = None) -> Plan:
        return self._add(Plan(pieces=list(pieces), reasoning=list(reasoning or [])))

    def answer_and_hold(
        self, *pieces: str, hold_after: int, reasoning: list[str] | None = None
    ) -> Plan:
        return self._add(
            Plan(
                pieces=list(pieces),
                reasoning=list(reasoning or []),
                hold_after=hold_after,
            )
        )

    def fail(self, status: int, echo_key: bool = False) -> Plan:
        return self._add(Plan(error_status=status, echo_key=echo_key))

    def stay_silent(self) -> Plan:
        return self._add(Plan(silent=True))

    def message_requests(self) -> list[RecordedRequest]:
        return [r for r in self.requests if r.path.endswith("/messages")]

    def _add(self, plan: Plan) -> Plan:
        with self._lock:
            self._plans.append(plan)
            self._all_plans.append(plan)
        return plan

    def _next_plan(self) -> Plan:
        with self._lock:
            if self._plans:
                return self._plans.pop(0)
        # A request that no test planned for still gets a short answer.
        plan = Plan(pieces=["(no plan)"])
        self._all_plans.append(plan)
        return plan

    def _respond(self, request: Request) -> Response:
        plan = self._next_plan()
        request.environ[PLAN_KEY] = plan
        plan.arrived.set()
        if plan.error_status is not None:
            response = error_response(plan, request)
            response.call_on_close(plan.finished.set)
            return response
        # Werkzeug sends each piece at once when the generator gives it.
        connection: socket.socket = request.environ["werkzeug.socket"]
        return Response(
            self._stream(plan, connection), content_type="text/event-stream"
        )

    def _stream(self, plan: Plan, connection: socket.socket) -> Iterator[str]:
        if plan.silent:
            # Werkzeug sends the status line with the first piece, so nothing
            # at all is sent while this waits.
            wait_for_go_on(plan, connection)
        else:
            yield from answer_events(plan, connection, stand_in_model_name(self))
        # Not reached when a write fails: the handler tells the plan then.
        plan.finished.set()


def recorded(request: Request) -> RecordedRequest:
    # Werkzeug writes the names of headers in its own way, as in "X-Api-Key".
    headers = {name.lower(): value for name, value in request.headers.items()}
    body = json.loads(request.get_data() or b"{}")
    return RecordedRequest(request.method, request.path, headers, body)


def error_response(plan: Plan, request: Request) -> Response:
    status = plan.error_status or 500
    message = f"The stand-in answers {status} on purpose."
    if plan.echo_key:
        message += f" The key was {request.headers.get('x-api-key')}."
    body = {"type": "error", "error": {"type": "api_error", "message": message}}
    return Response(json.dumps(body), status, content_type="application/json")


def event(name: str, data: dict[str, Any]) -> str:
    return f"event: {name}\ndata: {json.dumps(data)}\n\n"


def answer_events(
    plan: Plan, connection: socket.socket, model_name: str
) -> Iterator[str]:
    # Ends early when the runtime closed the connection during a hold.
    yield event(
        "message_start",
        {
            "type": "message_start",
            "message": {
                "id": "msg_stand_in",
                "type": "message",
                "role": "assistant",
                "model": model_name,
                "content": [],
                "stop_reason": None,
                "stop_sequence": None,
                "usage": {"input_tokens": 10, "output_tokens": 1},
            },
        },
    )
    text_index = 0
    if plan.reasoning:
        if not (yield from thinking_block(plan, connection)):
            return
        text_index = 1
    yield event(
        "content_block_start",
        {
            "type": "content_block_start",
            "index": text_index,
            "content_block": {"type": "text", "text": ""},
        },
    )
    for piece in plan.pieces:
        if not hold_here(plan, connection):
            return
        yield event(
            "content_block_delta",
            {
                "type": "content_block_delta",
                "index": text_index,
                "delta": {"type": "text_delta", "text": piece},
            },
        )
        plan.pieces_sent += 1
    yield event(
        "content_block_stop",
        {"type": "content_block_stop", "index": text_index},
    )
    yield event(
        "message_delta",
        {
            "type": "message_delta",
            "delta": {"stop_reason": "end_turn", "stop_sequence": None},
            "usage": {"output_tokens": len(plan.reasoning) + len(plan.pieces)},
        },
    )
    yield event("message_stop", {"type": "message_stop"})


def thinking_block(plan: Plan, connection: socket.socket) -> Generator[str, None, bool]:
    # The form the real provider sent in task 8: the pieces as
    # thinking deltas, then one signature delta, then the stop.
    # Returns False when the runtime closed the connection during
    # a hold.
    yield event(
        "content_block_start",
        {
            "type": "content_block_start",
            "index": 0,
            "content_block": {
                "type": "thinking",
                "thinking": "",
                "signature": "",
            },
        },
    )
    for piece in plan.reasoning:
        if not hold_here(plan, connection):
            return False
        yield event(
            "content_block_delta",
            {
                "type": "content_block_delta",
                "index": 0,
                "delta": {"type": "thinking_delta", "thinking": piece},
            },
        )
        plan.pieces_sent += 1
    yield event(
        "content_block_delta",
        {
            "type": "content_block_delta",
            "index": 0,
            "delta": {
                "type": "signature_delta",
                "signature": "stand-in-signature",
            },
        },
    )
    yield event("content_block_stop", {"type": "content_block_stop", "index": 0})
    return True


def hold_here(plan: Plan, connection: socket.socket) -> bool:
    # Holds when the plan says to hold before the next piece.
    # Returns False when the runtime closed the connection first.
    if plan.pieces_sent == plan.hold_after:
        return wait_for_go_on(plan, connection)
    return True


def wait_for_go_on(plan: Plan, connection: socket.socket) -> bool:
    # Returns False when the runtime closed the connection first.
    waited = 0.0
    while not plan._go_on.wait(CLOSE_CHECK_SECONDS):
        waited += CLOSE_CHECK_SECONDS
        if client_has_closed(connection) or waited > LONGEST_HOLD_SECONDS:
            plan.connection_closed_early.set()
            return False
    return True


def client_has_closed(connection: socket.socket) -> bool:
    readable, _, _ = select.select([connection], [], [], 0)
    if not readable:
        return False
    try:
        return connection.recv(1, socket.MSG_PEEK) == b""
    except OSError:
        return True


def stand_in_model_name(stand_in: ModelStandIn) -> str:
    # The answer names the model that the last request asked for.
    requests = stand_in.message_requests()
    if not requests:
        return "stand-in"
    return str(requests[-1].body.get("model", "stand-in"))


@contextmanager
def running_stand_in() -> Iterator[ModelStandIn]:
    stand_in = ModelStandIn()
    stand_in.start()
    try:
        yield stand_in
    finally:
        stand_in.stop()
```

## The build (2026-12-24)

Step 1 of task 4 in `docs/tasks.md`, built in the repository by an `implementer` on Opus in the evening of 2026-12-24 (US Eastern Time). `backend/tests/model_stand_in.py` now runs on `pytest-httpserver` 1.2.1. No existing test and no file of `app` was changed. The words "run", "read" and "inferred" mean the same as above.

### The try of the queue

**Result: the handlers of the package fit, with a small class that takes a lock. The project's queue is gone.**

The question: can `expect_oneshot_request`, one handler for each plan, with one handler of `expect_request` that stays, replace the project's list of plans?

What the source shows (read): `dispatch` takes the first one-time handler that matches, and then removes it from the list, with no lock around the two steps. It calls the function of the handler, which returns the response, and returns that response. Werkzeug asks for the pieces of the response after that. So a lock around `dispatch` is not held during a hold. Case 1 below shows this too: a request is answered while another is held.

Method:

- A script asked the version with the handlers over plain sockets. The server with no lock is the same file with a lock that does nothing.
- Each was run two times. "Usual" is Python's own setting for how often it changes between threads, 5 milliseconds. "Often" is `sys.setswitchinterval(1e-6)`, which makes a gap easier to hit.
- Case 1: an answer that is added later, also during a hold. Case 2: 500 rounds, each with 8 plans and 8 requests that start together. Case 3: a request with no plan.
- One more run, which was not asked for: answers are added while four clients keep asking.

With the lock, usual:

```text
case 1, a request with no plan, then an answer is added: ['(no plan)', 'later']
case 1, added while another is held: added during a hold | the held one finished False
case 1, the held one after let_go: onetwo
case 3, no plan: (no plan) | in the record: [('POST', '/v1/messages')]
order: True
case 2, 500 rounds of 8: bad rounds 0 | {'requests': 4000, 'got a plan': 4000, 'got (no plan)': 0, 'got 500': 0, 'plans served twice': 0, 'plans that served nobody': 0, 'handlers left': 0} | 9.0 s
1000 answers added while 4 clients keep asking: {'(no plan)': 3, 'added answer': 811}
handler errors the server reports: 0 | assertions: 0
errors in the output of the server: Counter()
```

Without the lock, usual:

```text
case 1, a request with no plan, then an answer is added: ['(no plan)', 'later']
case 1, added while another is held: added during a hold | the held one finished False
case 1, the held one after let_go: onetwo
case 3, no plan: (no plan) | in the record: [('POST', '/v1/messages')]
order: True
case 2, 500 rounds of 8: bad rounds 0 | {'requests': 4000, 'got a plan': 4000, 'got (no plan)': 0, 'got 500': 0, 'plans served twice': 0, 'plans that served nobody': 0, 'handlers left': 0} | 9.0 s
1000 answers added while 4 clients keep asking: {'added answer': 769, '(no plan)': 3}
handler errors the server reports: 0 | assertions: 0
errors in the output of the server: Counter()
```

With the lock, often:

```text
case 1, a request with no plan, then an answer is added: ['(no plan)', 'later']
case 1, added while another is held: added during a hold | the held one finished False
case 1, the held one after let_go: onetwo
case 3, no plan: (no plan) | in the record: [('POST', '/v1/messages')]
order: True
case 2, 500 rounds of 8: bad rounds 0 | {'requests': 4000, 'got a plan': 4000, 'got (no plan)': 0, 'got 500': 0, 'plans served twice': 0, 'plans that served nobody': 0, 'handlers left': 0} | 18.4 s
1000 answers added while 4 clients keep asking: {'added answer': 611, '(no plan)': 2}
handler errors the server reports: 0 | assertions: 0
errors in the output of the server: Counter()
```

Without the lock, often:

```text
case 1, a request with no plan, then an answer is added: ['(no plan)', 'later']
case 1, added while another is held: added during a hold | the held one finished False
case 1, the held one after let_go: onetwo
case 3, no plan: (no plan) | in the record: [('POST', '/v1/messages')]
order: True
case 2, 500 rounds of 8: bad rounds 376 | {'requests': 4000, 'got a plan': 3404, 'got (no plan)': 0, 'got 500': 596, 'plans served twice': 0, 'plans that served nobody': 596, 'handlers left': 596} | 17.7 s
1000 answers added while 4 clients keep asking: {'added answer': 589, '(no plan)': 2, 'HTTP/1.1 500 INTERNAL SERVER ERROR': 26}
handler errors the server reports: 0 | assertions: 0
errors in the output of the server: Counter({'ValueError: list.remove(x): x not in list': 622})
```

- **The gap is real.** Without the lock, and with threads that change often, 376 of 500 rounds went wrong: 596 of 4,000 requests got an error 500, and as many handlers were left. The package raised the error when it removed a handler that another request had removed. No plan served two requests. At the usual setting no round went wrong. With the lock none went wrong at either setting.
- `handler_errors` and `assertions` of the server stayed empty also in the runs that failed. The errors showed only as status 500 and in the error output.
- Plans are served in the order in which the test added them (run, and read: the list is searched from its start).

**A second gap, which the lock must cover too.** `expect_oneshot_request` puts the handler into the list, and `respond_with_handler` gives it its answer after that (read). A request between the two finds a handler with no answer. It was seen one time, when 1,500 answers were added slowly while four clients kept asking, with threads that change often:

```text
with the lock:
1500 answers, one in 20 ms, added while 4 clients keep asking: {'(no plan)': 4448, 'added answer': 1500}
handler errors the server reports: 0 | assertions: 0
errors in the output of the server: Counter()

without the lock:
1500 answers, one in 20 ms, added while 4 clients keep asking: {'(no plan)': 4477, 'added answer': 1499, 'HTTP/1.1 500 INTERNAL SERVER ERROR': 103}
handler errors the server reports: 0 | assertions: 0
errors in the output of the server: Counter({'ValueError: list.remove(x): x not in list': 102, 'pytest_httpserver.httpserver.NoHandlerError: Matching request handler found but no response defined: POST /v1/messages': 1})
```

So the stand-in takes the same lock when it adds a plan.

The size: the second version above, with the project's queue, has 383 lines, 276 of them code. The version with the handlers, before the rework below, has 404 lines, 276 of them code. What the queue needed and what the handlers need is the same amount of code; the rest is comments.

### How the file differs from the second version above

- The list `_plans` from which requests took plans, `_next_plan` and the lock of `ModelStandIn` are gone. The list of all plans stays, now under the name `_plans`, only so that `stop()` can let every held plan go.
- `ServerForPlans` is new: `HTTPServer` with a lock around `dispatch`, and with a step after `application` that sets `arrived`. Both are public methods of the package.
- Comments say where the file differs from the stand-in on `http.server`: the empty answer with status 200 after `let_go()` of a silent plan, the path without the part after `?`, and the names of headers in lower case. Comments at the two details of Werkzeug say why they are needed.

### The connection that is closed during a write

- `probe.py` gave the same results for the new file as for the second version (run).
- 600 closes during a write, half with a plain close and half with a reset, with 400 large pieces and with 200,000 small ones: each was noticed, each plan finished, and each had sent fewer pieces than planned (run).
- The order of the errors: on macOS Werkzeug's read after the failed write fails too, and the generator is not closed. A run with Werkzeug made to find nothing left to read gave the other order, in which the generator is closed first and `connection_dropped` comes second. The plan learned of it in the same way (run).
- The new tests are in `backend/tests/test_model_stand_in.py`. With the lock taken away, the test of requests that come together fails. With `connection_dropped` taken away, both tests of the closed connection fail (run).

### The rework after the two reads

- The check for hand-made parts marked the HTTP client that the new tests wrote by hand. The tests that read whole answers now use `httpx2`, with its public reader for server-sent events, `EventSource`. The tests of a closed connection send with `http.client` of the standard library and use its socket. The test of the record sends with it too, because it must not wait for an answer.
- The reviewer found that `arrived` was set before the package put the request into its log. It is now set after that, in `application`. With threads that change often, a test that read the record at once missed the request 99 times in 2,000 before the change, and never after it (run). A new test covers this. The implementer wrote it with one try. The main agent put the fault back in memory, and the test then passed in 5 of 5 runs. So the main agent changed it to 300 tries with threads that change often: with the fault it fails in 8 of 10 runs, and as the file is it passes in 10 of 10 (run by the main agent).
- A comment says that an error answer whose write fails may or may not set `connection_closed_early` (read, not run).

### What was not verified

- Linux was not tried here. The second order above was made by hand on macOS, and is no proof of what Linux does. The checks on GitHub run there.
- The runs with threads that change often are not how the tests of the product run.
- The limit of 30 seconds for a hold was not tried.
- No other version of `pytest-httpserver` or Werkzeug was tried, and their documentation on the web was not read.
