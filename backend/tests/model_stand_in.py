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
# Each plan is a handler of the package that serves one request, and the
# handlers serve in the order in which a test adds them. So a test says
# beforehand how the next answers behave. Plans signal with threading.Event
# objects, so a test waits for "the request arrived" or "the connection was
# closed" and never for a fixed time.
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

# The requests that ask the model for an answer.
MESSAGES_PATH = re.compile(r".*/messages$")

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

    def offered_tools(self) -> list[str]:
        # The names of the tools that the model may ask for.
        return [tool["name"] for tool in self.body.get("tools", [])]

    def tool_results(self) -> list["ToolResult"]:
        # Every result of a tool in the conversation that the request carries,
        # so also those of earlier messages.
        results = []
        for message in self.body.get("messages", []):
            if isinstance(message["content"], str):
                continue
            for part in message["content"]:
                if part["type"] == "tool_result":
                    results.append(ToolResult(part["tool_use_id"], part["content"]))
        return results


@dataclass(frozen=True)
class ToolResult:
    # The id of the tool call that this result answers.
    call_id: str
    content: Any


@dataclass(frozen=True)
class ToolCall:
    call_id: str
    name: str
    arguments: dict[str, Any]

    def argument_pieces(self) -> list[str]:
        # The provider sends the arguments as pieces of one JSON text, and a
        # piece alone need not be valid JSON. Two pieces are enough for a
        # break in the middle.
        text = json.dumps(self.arguments)
        middle = len(text) // 2
        return [text[:middle], text[middle:]]


@dataclass(frozen=True)
class Usage:
    # The counts of tokens that an answer reports, under the names of the
    # provider. None leaves a count out of the answer.
    input_tokens: int
    output_tokens: int
    cache_creation_input_tokens: int | None = None
    cache_read_input_tokens: int | None = None
    # The part of the output tokens that went to thinking.
    thinking_tokens: int | None = None

    def figures(self, output_tokens: int) -> dict[str, int]:
        figures = {"input_tokens": self.input_tokens}
        if self.cache_creation_input_tokens is not None:
            figures["cache_creation_input_tokens"] = self.cache_creation_input_tokens
        if self.cache_read_input_tokens is not None:
            figures["cache_read_input_tokens"] = self.cache_read_input_tokens
        figures["output_tokens"] = output_tokens
        return figures

    def at_the_start(self) -> dict[str, int]:
        # The provider has written almost nothing yet when an answer starts.
        return self.figures(output_tokens=1)

    def at_the_end(self) -> dict[str, Any]:
        # The counts at the end are those of the whole answer, and not what
        # is added to the counts at the start.
        figures: dict[str, Any] = self.figures(self.output_tokens)
        if self.thinking_tokens is not None:
            # The provider sends this count at the end only.
            figures["output_tokens_details"] = {"thinking_tokens": self.thinking_tokens}
        return figures


@dataclass
class Plan:
    # The pieces of text to send, in order.
    pieces: list[str] = field(default_factory=list)
    # The pieces of reasoning to send, in order, in a thinking block before
    # the text block, as the provider does. Empty means no thinking block.
    reasoning: list[str] = field(default_factory=list)
    # The tools that the answer asks for, after the pieces of text. The
    # arguments of each go out in two pieces, which count after the pieces of
    # text. Empty means a plain answer.
    tool_calls: list[ToolCall] = field(default_factory=list)
    # The counts of tokens that the answer reports. When None, the answer
    # reports a fixed count of input tokens and its pieces as output tokens.
    usage: Usage | None = None
    # When True, the answer ends as one that was cut at the limit of output
    # tokens. The runtime then asks the model to go on by itself.
    cut_at_the_token_limit: bool = False
    # When set, send this many pieces, then wait until the test calls
    # let_go(), then send the rest. The pieces of reasoning count first and
    # the pieces of text after them. So with three pieces of reasoning, 1
    # holds inside the reasoning, and 3 holds after the reasoning and before
    # the first piece of text.
    hold_after: int | None = None
    # When set, send this many pieces, counted as for hold_after, and then end
    # the stream with none of the events that close an answer. With the same
    # number in hold_after, the break comes only after let_go().
    break_after: int | None = None
    # When set, answer with this status and an error body instead.
    error_status: int | None = None
    # When True, the error body repeats the key that the request carried, as
    # a careless provider might.
    echo_key: bool = False
    # When True, accept the request and send nothing at all.
    silent: bool = False

    # Set when the request of this plan has arrived. The request is in the
    # record then, so a test that waited for this can read it.
    arrived: threading.Event = field(default_factory=threading.Event)
    finished: threading.Event = field(default_factory=threading.Event)
    connection_closed_early: threading.Event = field(default_factory=threading.Event)
    _go_on: threading.Event = field(default_factory=threading.Event)
    # Counts the pieces of reasoning, of text and of the arguments of a tool
    # call, as hold_after does.
    pieces_sent: int = 0

    @property
    def tool_call(self) -> ToolCall | None:
        # For the many plans that ask for one tool.
        return self.tool_calls[0] if self.tool_calls else None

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


class ServerForPlans(HTTPServer):
    # The package finds a handler that serves one time and then removes it,
    # with no lock around the two steps. Without this lock, two requests at
    # the same moment can find the same one, and one of them fails.
    # The lock is not held while an answer is held: Werkzeug asks for the
    # pieces of an answer after dispatch() has returned.
    def __init__(self) -> None:
        super().__init__(host="127.0.0.1", port=0, threaded=True)
        self.handler_lock = threading.Lock()

    def dispatch(self, request: Request) -> Response:
        with self.handler_lock:
            return super().dispatch(request)

    def application(self, request: Request) -> Response:
        # The package puts the request into its log here, after dispatch() and
        # before the first piece of the answer. A plan that said "arrived" in
        # dispatch() would say it before the request is in the record.
        response = super().application(request)
        plan: Plan | None = request.environ.get(PLAN_KEY)
        if plan is not None:
            plan.arrived.set()
        return response


class ModelStandIn:
    def __init__(self) -> None:
        self._plans: list[Plan] = []
        self._server = ServerForPlans()
        self._server.no_handler_status_code = 404
        # A request that no test planned for still gets a short answer.
        self._server.expect_request(MESSAGES_PATH, method="POST").respond_with_handler(
            lambda request: self._respond(Plan(pieces=["(no plan)"]), request)
        )

    @property
    def address(self) -> str:
        # The port is known only after start().
        return self._server.url_for("/").removesuffix("/")

    @property
    def requests(self) -> list[RecordedRequest]:
        return [recorded(request) for request, _ in self._server.log]

    def start(self) -> None:
        self._server.start()
        # HTTPServer has no argument for the class that handles a connection,
        # so the class is set on the server that it has just made. Without it
        # no plan would learn that a write has failed.
        assert self._server.server is not None
        self._server.server.RequestHandlerClass = HandlerThatTellsThePlan

    def stop(self) -> None:
        # Let every held answer go, so no server thread stays blocked.
        for plan in self._plans:
            plan.let_go()
        self._server.stop()

    def answer(
        self,
        *pieces: str,
        reasoning: list[str] | None = None,
        usage: Usage | None = None,
    ) -> Plan:
        return self._add(
            Plan(pieces=list(pieces), reasoning=list(reasoning or []), usage=usage)
        )

    def answer_cut_at_the_token_limit(self, *pieces: str) -> Plan:
        # A plan for the request after it says how the model goes on.
        return self._add(Plan(pieces=list(pieces), cut_at_the_token_limit=True))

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

    def answer_and_break_off(
        self,
        *pieces: str,
        break_after: int,
        hold_before_break: bool = False,
        reasoning: list[str] | None = None,
        usage: Usage | None = None,
    ) -> Plan:
        reasoning = list(reasoning or [])
        # The break takes the place of a piece. With no piece left for it, the
        # stand-in would send a whole answer, and a test would not notice.
        if not 0 <= break_after < len(reasoning) + len(pieces):
            raise ValueError("break_after must leave at least one piece unsent.")
        return self._add(
            Plan(
                pieces=list(pieces),
                reasoning=reasoning,
                usage=usage,
                hold_after=break_after if hold_before_break else None,
                break_after=break_after,
            )
        )

    def ask_for_tool(
        self,
        name: str,
        arguments: dict[str, Any],
        *,
        text: str | None = None,
        usage: Usage | None = None,
    ) -> Plan:
        # A plan for the request after it says what the model does with the
        # result of the tool.
        return self._add(
            Plan(
                pieces=[] if text is None else [text],
                tool_calls=[self._new_tool_call(name, arguments)],
                usage=usage,
            )
        )

    def ask_for_tools(self, *calls: tuple[str, dict[str, Any]]) -> Plan:
        # Asks for several tools in one answer. Each call is a name and its
        # arguments.
        return self._add(
            Plan(
                tool_calls=[
                    self._new_tool_call(name, arguments, number)
                    for number, (name, arguments) in enumerate(calls, start=1)
                ]
            )
        )

    def ask_for_tool_and_break_off(
        self,
        name: str,
        arguments: dict[str, Any],
        *,
        text: str | None = None,
        hold_before_break: bool = False,
    ) -> Plan:
        # Breaks off between the two pieces of the arguments.
        pieces = [] if text is None else [text]
        break_after = len(pieces) + 1
        return self._add(
            Plan(
                pieces=pieces,
                tool_calls=[self._new_tool_call(name, arguments)],
                hold_after=break_after if hold_before_break else None,
                break_after=break_after,
            )
        )

    def fail(self, status: int, echo_key: bool = False) -> Plan:
        return self._add(Plan(error_status=status, echo_key=echo_key))

    def stay_silent(self) -> Plan:
        return self._add(Plan(silent=True))

    def message_requests(self) -> list[RecordedRequest]:
        return [r for r in self.requests if r.path.endswith("/messages")]

    def _new_tool_call(
        self, name: str, arguments: dict[str, Any], number_in_the_answer: int = 1
    ) -> ToolCall:
        # Each call has an id of its own, as with the real provider.
        call_id = f"toolu_stand_in_{len(self._plans) + 1}"
        if number_in_the_answer > 1:
            call_id += f"_{number_in_the_answer}"
        return ToolCall(call_id, name, arguments)

    def _add(self, plan: Plan) -> Plan:
        self._plans.append(plan)
        # The package adds the handler first and its answer second. The lock
        # keeps a request from finding a handler that has no answer yet.
        with self._server.handler_lock:
            self._server.expect_oneshot_request(
                MESSAGES_PATH, method="POST"
            ).respond_with_handler(lambda request: self._respond(plan, request))
        return plan

    def _respond(self, plan: Plan, request: Request) -> Response:
        request.environ[PLAN_KEY] = plan
        if plan.error_status is not None:
            # When the runtime closes the connection while this answer is
            # written, the plan always finishes. Whether it also reports the
            # connection as closed early depends on the order of the errors in
            # Werkzeug, so a test must not rely on that.
            response = error_response(plan, request)
            response.call_on_close(plan.finished.set)
            return response
        # The package has no way to say that the runtime has closed the
        # connection during a hold, so the hold looks at the socket itself.
        # Werkzeug gives it under this name. Its installed files do not
        # document the name, so a new version may change it.
        connection: socket.socket = request.environ["werkzeug.socket"]
        # Werkzeug sends each piece at once when the generator gives it.
        return Response(
            self._stream(plan, connection), content_type="text/event-stream"
        )

    def _stream(self, plan: Plan, connection: socket.socket) -> Iterator[str]:
        if plan.silent:
            # Werkzeug sends the status line with the first piece, so nothing
            # at all is sent while this waits. After let_go() the runtime gets
            # an empty answer with status 200, because Werkzeug always ends a
            # request with an answer.
            wait_for_go_on(plan, connection)
        else:
            yield from answer_events(plan, connection, stand_in_model_name(self))
        # Not reached when a write fails: the handler tells the plan then.
        plan.finished.set()


def recorded(request: Request) -> RecordedRequest:
    # Werkzeug writes the names of headers in its own way, as in "X-Api-Key",
    # and the tests look for "x-api-key", so the names are in lower case here.
    headers = {name.lower(): value for name, value in request.headers.items()}
    body = json.loads(request.get_data() or b"{}")
    # Werkzeug's path is without the part after "?".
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
    # Ends early when the runtime closed the connection during a hold, and
    # when the plan says that the stream breaks off.
    if plan.usage is None:
        usage_at_the_start = {"input_tokens": 10, "output_tokens": 1}
    else:
        usage_at_the_start = plan.usage.at_the_start()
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
                "usage": usage_at_the_start,
            },
        },
    )
    next_index = 0
    if plan.reasoning:
        if not (yield from thinking_block(plan, connection)):
            return
        next_index += 1
    # An answer that is only a request for a tool has no text block.
    if plan.pieces or not plan.tool_calls:
        if not (yield from text_block(plan, connection, next_index)):
            return
        next_index += 1
    for tool_call in plan.tool_calls:
        if not (yield from tool_use_block(plan, tool_call, connection, next_index)):
            return
        next_index += 1
    if plan.cut_at_the_token_limit:
        stop_reason = "max_tokens"
    else:
        stop_reason = "tool_use" if plan.tool_calls else "end_turn"
    if plan.usage is None:
        usage_at_the_end: dict[str, Any] = {"output_tokens": plan.pieces_sent}
    else:
        usage_at_the_end = plan.usage.at_the_end()
    yield event(
        "message_delta",
        {
            "type": "message_delta",
            "delta": {"stop_reason": stop_reason, "stop_sequence": None},
            "usage": usage_at_the_end,
        },
    )
    yield event("message_stop", {"type": "message_stop"})


def thinking_block(plan: Plan, connection: socket.socket) -> Generator[str, None, bool]:
    # The form the real provider sent in task 8: the pieces as
    # thinking deltas, then one signature delta, then the stop.
    # Returns False when the runtime closed the connection during
    # a hold, and when the plan says that the stream breaks off here.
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
        if plan.pieces_sent == plan.break_after:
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


def text_block(
    plan: Plan, connection: socket.socket, index: int
) -> Generator[str, None, bool]:
    # Returns False in the same two cases as thinking_block.
    yield event(
        "content_block_start",
        {
            "type": "content_block_start",
            "index": index,
            "content_block": {"type": "text", "text": ""},
        },
    )
    for piece in plan.pieces:
        if not hold_here(plan, connection):
            return False
        if plan.pieces_sent == plan.break_after:
            return False
        yield event(
            "content_block_delta",
            {
                "type": "content_block_delta",
                "index": index,
                "delta": {"type": "text_delta", "text": piece},
            },
        )
        plan.pieces_sent += 1
    yield event("content_block_stop", {"type": "content_block_stop", "index": index})
    return True


def tool_use_block(
    plan: Plan, tool_call: ToolCall, connection: socket.socket, index: int
) -> Generator[str, None, bool]:
    # The block starts with an empty input, and the arguments follow as pieces
    # of one JSON text. Returns False in the same two cases as thinking_block.
    yield event(
        "content_block_start",
        {
            "type": "content_block_start",
            "index": index,
            "content_block": {
                "type": "tool_use",
                "id": tool_call.call_id,
                "name": tool_call.name,
                "input": {},
            },
        },
    )
    for piece in tool_call.argument_pieces():
        if not hold_here(plan, connection):
            return False
        if plan.pieces_sent == plan.break_after:
            return False
        yield event(
            "content_block_delta",
            {
                "type": "content_block_delta",
                "index": index,
                "delta": {"type": "input_json_delta", "partial_json": piece},
            },
        )
        plan.pieces_sent += 1
    yield event("content_block_stop", {"type": "content_block_stop", "index": index})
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
