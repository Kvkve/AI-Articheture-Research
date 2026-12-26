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

MESSAGES_PATH = "/v1/messages"


def whole_answer(request: Request) -> Response:
    # Says yes in the form that the prompt of the request asks for.
    body = json.loads(request.get_data())
    asks_for_json = '"aligned"' in body["messages"][0]["content"]
    text = '{"reason": "Same facts.", "aligned": "yes"}' if asks_for_json else "yes"
    answer = {
        "id": "msg_judge_stand_in",
        "type": "message",
        "role": "assistant",
        "model": body["model"],
        "content": [{"type": "text", "text": text}],
        "stop_reason": "end_turn",
        "stop_sequence": None,
        "usage": {"input_tokens": 10, "output_tokens": 5},
    }
    return Response(json.dumps(answer), content_type="application/json")


class JudgeStandIn:
    def __init__(self, server: HTTPServer) -> None:
        self._server = server
        self._server.expect_request(MESSAGES_PATH, method="POST").respond_with_handler(
            whole_answer
        )

    @property
    def address(self) -> str:
        return self._server.url_for("/").removesuffix("/")

    @property
    def requests(self) -> list[RecordedRequest]:
        return [recorded(request) for request, _ in self._server.log]

    def fail_and_repeat_the_key(self, status: int) -> None:
        # Every request from now on gets this answer, as from a careless
        # provider.
        def error(request: Request) -> Response:
            message = f"The key was {request.headers.get('Authorization')}."
            body = {"type": "error", "error": {"type": "api_error", "message": message}}
            return Response(json.dumps(body), status, content_type="application/json")

        self._server.clear_all_handlers()
        self._server.expect_request(MESSAGES_PATH, method="POST").respond_with_handler(
            error
        )


@contextmanager
def running_judge() -> Iterator[JudgeStandIn]:
    with HTTPServer(host="127.0.0.1", port=0, threaded=True) as server:
        yield JudgeStandIn(server)
