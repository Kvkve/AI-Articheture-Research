# A small local server that stands in for the provider of the judge.
#
# The stand-in of the backend's tests cannot take this place. It answers with a
# stream of events, as the runtime of the agent asks for it, and Inspect asks a
# judge for one whole answer. The key also comes in another header here.
#
# The server is HTTPServer of the package pytest-httpserver, as there.
import json
from collections.abc import Iterator
from contextlib import contextmanager

from model_stand_in import RecordedRequest, recorded
from pytest_httpserver import HTTPServer
from werkzeug import Request, Response

from runner.scorers import read_prompt

MESSAGES_PATH = "/v1/messages"

# The grader of SimpleQA says with it: not attempted.
CLASS_LETTER = "C"

# None of the patterns for a verdict finds one in this text.
REPLY_WITH_NO_VERDICT = "The stand-in gives nothing that counts."


def whole_answer(request: Request) -> Response:
    # Says yes in the form that the prompt of the request asks for, or gives the
    # letter of a class.
    body = json.loads(request.get_data())
    prompt = body["messages"][0]["content"]
    if '"aligned"' in prompt:
        text = '{"reason": "Same facts.", "aligned": "yes"}'
    elif read_prompt("simpleqa_instructions.txt") in prompt:
        text = CLASS_LETTER
    else:
        text = "yes"
    return answer_with(text, body["model"])


def answer_with(text: str, model: str) -> Response:
    answer = {
        "id": "msg_judge_stand_in",
        "type": "message",
        "role": "assistant",
        "model": model,
        "content": [{"type": "text", "text": text}],
        "stop_reason": "end_turn",
        "stop_sequence": None,
        "usage": {"input_tokens": 10, "output_tokens": 5},
    }
    return Response(json.dumps(answer), content_type="application/json")


def error_that_repeats_the_key(request: Request, status: int) -> Response:
    # The whole value of the header, so "Bearer" and the key.
    given = request.headers["authorization"]
    message = f"The stand-in answers {status} on purpose. It got {given} as the key."
    error = {"type": "error", "error": {"type": "api_error", "message": message}}
    response = Response(json.dumps(error), status, content_type="application/json")
    # The package of the provider would try a 500 again by itself. This header
    # tells it not to.
    response.headers["x-should-retry"] = "false"
    return response


def error_with_the_key_in_a_header(request: Request) -> Response:
    key = request.headers["authorization"].removeprefix("Bearer ")
    message = "The stand-in answers 400 on purpose."
    error = {"type": "error", "error": {"type": "api_error", "message": message}}
    response = Response(json.dumps(error), 400, content_type="application/json")
    response.headers["request-id"] = f"req_{key}"
    return response


class JudgeStandIn:
    def __init__(self, server: HTTPServer) -> None:
        self._server = server
        self._server.expect_request(MESSAGES_PATH, method="POST").respond_with_handler(
            whole_answer
        )

    def fail_and_repeat_the_key(self, status: int) -> None:
        # Covers one request. Several calls cover the next requests in order.
        self._server.expect_oneshot_request(
            MESSAGES_PATH, method="POST"
        ).respond_with_handler(
            lambda request: error_that_repeats_the_key(request, status)
        )

    def fail_when_the_prompt_holds(self, text: str) -> None:
        # An empty text covers every request.
        def fail_or_answer(request: Request) -> Response:
            prompt = json.loads(request.get_data())["messages"][0]["content"]
            if text in prompt:
                return error_that_repeats_the_key(request, 400)
            return whole_answer(request)

        self._server.clear_all_handlers()
        self._server.expect_request(MESSAGES_PATH, method="POST").respond_with_handler(
            fail_or_answer
        )

    def give_no_verdict_when_the_prompt_holds(self, text: str) -> None:
        # An empty text covers every request.
        def give_no_verdict_or_answer(request: Request) -> Response:
            body = json.loads(request.get_data())
            if text in body["messages"][0]["content"]:
                return answer_with(REPLY_WITH_NO_VERDICT, body["model"])
            return whole_answer(request)

        self._server.clear_all_handlers()
        self._server.expect_request(MESSAGES_PATH, method="POST").respond_with_handler(
            give_no_verdict_or_answer
        )

    def answer_and_then_fail(self, status: int) -> None:
        # Covers two requests: a good answer, and then the error with the key.
        self._server.expect_oneshot_request(
            MESSAGES_PATH, method="POST"
        ).respond_with_handler(whole_answer)
        self.fail_and_repeat_the_key(status)

    def fail_with_the_key_in_a_header(self) -> None:
        self._server.expect_oneshot_request(
            MESSAGES_PATH, method="POST"
        ).respond_with_handler(error_with_the_key_in_a_header)

    @property
    def address(self) -> str:
        return self._server.url_for("/").removesuffix("/")

    @property
    def requests(self) -> list[RecordedRequest]:
        return [recorded(request) for request, _ in self._server.log]


@contextmanager
def running_judge() -> Iterator[JudgeStandIn]:
    with HTTPServer(host="127.0.0.1", port=0, threaded=True) as server:
        yield JudgeStandIn(server)
