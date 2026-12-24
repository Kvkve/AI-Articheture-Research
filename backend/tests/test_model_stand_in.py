# Tests of the stand-in for the model provider itself. The tests of the product
# rely on it, and most of them would not notice if it broke in the cases below.
#
# They talk to it over plain sockets, because a client library would hide when
# the connection closes and how much of the answer was read.
import json
import socket
import struct
import sys
import threading
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

import pytest
from conftest import STAND_IN_WAIT_SECONDS
from model_stand_in import ModelStandIn

# Far more than the buffers of a connection take, so the stand-in is still
# writing when the client closes.
LONG_ANSWER = ["x" * 100_000] * 400

REQUESTS_TOGETHER = 8
ROUNDS = 25


def send_request(stand_in: ModelStandIn, message: str = "Hi") -> socket.socket:
    address = urlsplit(stand_in.address)
    assert address.hostname is not None and address.port is not None
    client = socket.create_connection(
        (address.hostname, address.port), timeout=STAND_IN_WAIT_SECONDS
    )
    body = json.dumps(
        {"model": "made-up", "messages": [{"role": "user", "content": message}]}
    )
    client.sendall(
        (
            "POST /v1/messages HTTP/1.1\r\n"
            "Host: 127.0.0.1\r\n"
            f"Content-Length: {len(body)}\r\n"
            "\r\n"
            f"{body}"
        ).encode()
    )
    return client


def read_answer(client: socket.socket) -> str:
    # Reads until the stand-in closes the connection, and returns the text of
    # the answer. It fails when the stand-in reports an error.
    received = b""
    with client:
        while part := client.recv(65536):
            received += part
    reply = received.decode()
    assert reply.startswith("HTTP/1.1 200 "), reply
    text = ""
    for line in reply.splitlines():
        if line.startswith("data: "):
            event = json.loads(line.removeprefix("data: "))
            if event["type"] == "content_block_delta":
                text += event["delta"]["text"]
    return text


def answers_to_requests_together(stand_in: ModelStandIn, count: int) -> list[str]:
    start_together = threading.Barrier(count)

    def ask(_: int) -> str:
        start_together.wait(STAND_IN_WAIT_SECONDS)
        return read_answer(send_request(stand_in))

    with ThreadPoolExecutor(count) as clients:
        return list(clients.map(ask, range(count)))


@pytest.fixture
def threads_change_often() -> Iterator[None]:
    # Python changes between threads about every 5 milliseconds. That is so
    # seldom that two requests almost never meet inside the stand-in.
    usual = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    yield
    sys.setswitchinterval(usual)


@pytest.mark.parametrize("reset", [False, True], ids=["close", "reset"])
def test_a_connection_that_is_closed_during_a_write_is_noticed(
    stand_in: ModelStandIn, reset: bool
) -> None:
    plan = stand_in.answer(*LONG_ANSWER)
    client = send_request(stand_in)
    assert client.recv(1000)
    if reset:
        # To linger for 0 seconds makes close() reset the connection.
        client.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))
    client.close()

    assert plan.connection_closed_early.wait(STAND_IN_WAIT_SECONDS)
    assert plan.finished.wait(STAND_IN_WAIT_SECONDS)
    assert plan.pieces_sent < len(LONG_ANSWER)


def test_an_answer_that_is_added_later_goes_to_the_next_request(
    stand_in: ModelStandIn,
) -> None:
    assert read_answer(send_request(stand_in)) == "(no plan)"
    stand_in.answer("Added ", "later.")
    assert read_answer(send_request(stand_in)) == "Added later."

    held = stand_in.answer_and_hold("Held ", "answer.", hold_after=1)
    held_client = send_request(stand_in)
    assert held.arrived.wait(STAND_IN_WAIT_SECONDS)
    stand_in.answer("Added during the hold.")
    assert read_answer(send_request(stand_in)) == "Added during the hold."
    assert not held.finished.is_set()
    held.let_go()
    assert read_answer(held_client) == "Held answer."


def test_answers_are_given_in_the_order_in_which_they_were_added(
    stand_in: ModelStandIn,
) -> None:
    texts = ["one", "two", "three", "four"]
    for text in texts:
        stand_in.answer(text)
    assert [read_answer(send_request(stand_in)) for _ in texts] == texts


@pytest.mark.usefixtures("threads_change_often")
def test_each_plan_serves_one_of_the_requests_that_come_together(
    stand_in: ModelStandIn,
) -> None:
    for round_number in range(ROUNDS):
        planned = [f"{round_number}-{n}" for n in range(REQUESTS_TOGETHER)]
        for text in planned:
            stand_in.answer(text)
        answers = answers_to_requests_together(stand_in, REQUESTS_TOGETHER)
        assert sorted(answers) == sorted(planned)
    # No plan is left over.
    assert read_answer(send_request(stand_in)) == "(no plan)"


def test_a_request_with_no_plan_gets_a_short_answer_and_is_recorded(
    stand_in: ModelStandIn,
) -> None:
    assert read_answer(send_request(stand_in, "Nobody planned this")) == "(no plan)"
    [request] = stand_in.message_requests()
    assert request.message_texts() == [("user", "Nobody planned this")]
