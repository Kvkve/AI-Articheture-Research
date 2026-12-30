# Tests of the stand-in for the model provider itself. The tests of the product
# rely on it, and most of them would not notice if it broke in the cases below.
#
# Most of them read whole answers with httpx2. The tests of a closed connection
# use the socket under http.client, because they must read only a little, choose
# how the connection closes, and close it. The test of the record uses it too,
# to send a request without waiting for an answer.
import json
import socket
import struct
import sys
import threading
import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import AbstractContextManager
from http.client import HTTPConnection
from typing import Any
from urllib.parse import urlsplit

import httpx2
import pytest
from conftest import STAND_IN_WAIT_SECONDS, pieces_sent_after_a_wait
from model_stand_in import ModelStandIn, Plan

# Far more than the buffers of a connection take, so the stand-in is still
# writing when the client closes.
LONG_ANSWER = ["x" * 100_000] * 400

REQUESTS_TOGETHER = 8
ROUNDS = 25

ARRIVALS = 300


def request_body(message: str) -> dict[str, Any]:
    return {"model": "made-up", "messages": [{"role": "user", "content": message}]}


def open_answer(
    stand_in: ModelStandIn, message: str = "Hi"
) -> AbstractContextManager[httpx2.Response]:
    # Gives the answer as soon as it starts, before it ends.
    return httpx2.stream(
        "POST",
        f"{stand_in.address}/v1/messages",
        json=request_body(message),
        timeout=STAND_IN_WAIT_SECONDS,
        trust_env=False,
    )


def text_of(answer: httpx2.Response) -> str:
    # Reads the answer to its end and joins the pieces of its text.
    answer.raise_for_status()
    text = ""
    for event in httpx2.EventSource(answer):
        if event.event == "content_block_delta":
            text += json.loads(event.data)["delta"]["text"]
    return text


def ask(stand_in: ModelStandIn, message: str = "Hi") -> str:
    with open_answer(stand_in, message) as answer:
        return text_of(answer)


def send_only(stand_in: ModelStandIn, message: str = "Hi") -> HTTPConnection:
    # Sends a request and reads nothing of the answer.
    connection = HTTPConnection(
        urlsplit(stand_in.address).netloc, timeout=STAND_IN_WAIT_SECONDS
    )
    connection.request("POST", "/v1/messages", json.dumps(request_body(message)))
    return connection


def answers_to_requests_together(stand_in: ModelStandIn, count: int) -> list[str]:
    start_together = threading.Barrier(count)

    def ask_with_the_others(_: int) -> str:
        start_together.wait(STAND_IN_WAIT_SECONDS)
        return ask(stand_in)

    with ThreadPoolExecutor(count) as clients:
        return list(clients.map(ask_with_the_others, range(count)))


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
    connection = send_only(stand_in)
    assert connection.sock.recv(1000)
    if reset:
        # To linger for 0 seconds makes close() reset the connection.
        connection.sock.setsockopt(
            socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0)
        )
    connection.close()

    assert plan.connection_closed_early.wait(STAND_IN_WAIT_SECONDS)
    assert plan.finished.wait(STAND_IN_WAIT_SECONDS)
    assert plan.pieces_sent < len(LONG_ANSWER)


def test_an_answer_that_is_added_later_goes_to_the_next_request(
    stand_in: ModelStandIn,
) -> None:
    assert ask(stand_in) == "(no plan)"
    stand_in.answer("Added ", "later.")
    assert ask(stand_in) == "Added later."

    held = stand_in.answer_and_hold("Held ", "answer.", hold_after=1)
    with open_answer(stand_in) as held_answer:
        stand_in.answer("Added during the hold.")
        assert ask(stand_in) == "Added during the hold."
        assert not held.finished.is_set()
        held.let_go()
        assert text_of(held_answer) == "Held answer."


def test_answers_are_given_in_the_order_in_which_they_were_added(
    stand_in: ModelStandIn,
) -> None:
    texts = ["one", "two", "three", "four"]
    for text in texts:
        stand_in.answer(text)
    assert [ask(stand_in) for _ in texts] == texts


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
    assert ask(stand_in) == "(no plan)"


def test_a_request_with_no_plan_gets_a_short_answer_and_is_recorded(
    stand_in: ModelStandIn,
) -> None:
    assert ask(stand_in, "Nobody planned this") == "(no plan)"
    [request] = stand_in.message_requests()
    assert request.message_texts() == [("user", "Nobody planned this")]


@pytest.mark.usefixtures("threads_change_often")
def test_a_request_is_in_the_record_when_its_plan_has_arrived(
    stand_in: ModelStandIn,
) -> None:
    # The package records a request a few lines after it has found the plan.
    # One try would seldom fall into that gap, so there are many, with threads
    # that change often.
    for arrival in range(ARRIVALS):
        # A silent plan, so the record cannot be explained by an answer that
        # came.
        silent = stand_in.stay_silent()
        message = f"Is number {arrival} recorded?"
        connection = send_only(stand_in, message)
        assert silent.arrived.wait(STAND_IN_WAIT_SECONDS)
        last_request = stand_in.message_requests()[-1]
        assert last_request.message_texts() == [("user", message)]
        connection.close()


def test_a_stream_that_breaks_off_ends_with_no_closing_events(
    stand_in: ModelStandIn,
) -> None:
    plan = stand_in.answer_and_break_off(
        "One ", "two ", "never sent", break_after=2, hold_before_break=True
    )
    with open_answer(stand_in) as answer:
        answer.raise_for_status()
        events = iter(httpx2.EventSource(answer))
        before_the_break = [next(events) for _ in range(4)]
        # The plan holds, so a test can look at the attempt before the break.
        assert not plan.finished.is_set()
        plan.let_go()
        after_the_break = list(events)

    assert [event.event for event in before_the_break] == [
        "message_start",
        "content_block_start",
        "content_block_delta",
        "content_block_delta",
    ]
    assert [json.loads(event.data)["delta"] for event in before_the_break[2:]] == [
        {"type": "text_delta", "text": "One "},
        {"type": "text_delta", "text": "two "},
    ]
    # The stream ends, but no event says that the answer is complete.
    assert after_the_break == []
    assert plan.finished.wait(STAND_IN_WAIT_SECONDS)
    assert plan.pieces_sent == 2


def test_a_stream_can_break_off_inside_the_reasoning(stand_in: ModelStandIn) -> None:
    stand_in.answer_and_break_off(
        "Never sent.", break_after=1, reasoning=["Think. ", "never sent"]
    )
    with open_answer(stand_in) as answer:
        answer.raise_for_status()
        events = list(httpx2.EventSource(answer))

    assert [event.event for event in events] == [
        "message_start",
        "content_block_start",
        "content_block_delta",
    ]
    assert json.loads(events[-1].data)["delta"] == {
        "type": "thinking_delta",
        "thinking": "Think. ",
    }


def test_a_break_must_leave_a_piece_unsent(stand_in: ModelStandIn) -> None:
    with pytest.raises(ValueError, match="at least one piece"):
        stand_in.answer_and_break_off("One ", "two.", break_after=2)


def test_a_count_that_comes_late_is_waited_for() -> None:
    plan = Plan()

    def count_two_pieces() -> None:
        plan.pieces_sent = 2

    late_count = threading.Timer(0.1, count_two_pieces)
    late_count.start()

    assert pieces_sent_after_a_wait(plan, 2) == 2
    late_count.join()


def test_a_count_that_never_comes_is_given_back_as_it_is() -> None:
    plan = Plan(pieces_sent=1)
    start = time.monotonic()

    assert pieces_sent_after_a_wait(plan, 2, longest_wait_seconds=0.1) == 1
    # Far below the default, so this fails when the given wait is ignored.
    assert 0.1 <= time.monotonic() - start < STAND_IN_WAIT_SECONDS / 2


def test_a_count_over_the_number_is_given_back_at_once() -> None:
    plan = Plan(pieces_sent=3)
    start = time.monotonic()

    assert pieces_sent_after_a_wait(plan, 2) == 3
    # Far below the longest wait, and wide enough for a slow computer.
    assert time.monotonic() - start < STAND_IN_WAIT_SECONDS / 2
