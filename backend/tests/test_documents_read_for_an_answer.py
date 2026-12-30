# Tests that the API names the documents that the agent read for an answer: in
# the stream of the answer, and in the history of the conversation. They run the
# whole application with the real SDK and its runtime against the stand-in for
# the model provider, over an index of a few documents of their own.
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from conftest import (
    STAND_IN_WAIT_SECONDS,
    SavedUser,
    bearer,
    portal_of,
    start_conversation,
    the_agent,
    wait_until_free,
)
from fastapi.testclient import TestClient
from index_for_tests import build_index_of
from model_stand_in import ModelStandIn
from test_send_message import (
    END,
    FAILED,
    messages_address,
    read_messages,
    send,
    text,
)

from app.main import app

START_STEP = {"type": "start-step"}
QUESTION = "How long is the bridge closed?"

# The three values of each document, as the history gives them. One title holds
# marks and characters that JSON or a page could change.
BRIDGE = {"sourceId": "d1", "mediaType": "text/plain", "title": "The bridge"}
RIVER = {
    "sourceId": "d2",
    "mediaType": "text/plain",
    "title": r'The "river" \ <b>树</b>',
}


def in_the_stream(document: dict[str, str]) -> dict[str, str]:
    return {"type": "source-document", **document}


@pytest.fixture(autouse=True)
def index_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, model_key: str) -> None:
    # The start of the application reads the settings, so they are set here,
    # before any test gets its client. Both documents fit the word "bridge".
    index_file = build_index_of(
        tmp_path,
        {
            "wiki/d1__a.txt": f"{BRIDGE['title']}\nThe bridge is closed until May.",
            "tickets/d2__b.txt": f"{RIVER['title']}\nThe river is under the bridge.",
        },
    )
    monkeypatch.setenv("POC_DOCUMENT_INDEX_FILE", str(index_file))


@pytest.fixture
def token(
    add_user: Callable[[str], SavedUser], sign_in: Callable[[SavedUser], str]
) -> str:
    return sign_in(add_user("alice"))


@pytest.fixture
def conversation_id(client: TestClient, token: str) -> str:
    return str(start_conversation(client, token)["id"])


def plan_read(
    stand_in: ModelStandIn, document_id: str, first_text: str | None = None
) -> None:
    stand_in.ask_for_tool("read_document", {"id": document_id}, text=first_text)


def history_of(
    client: TestClient, token: str, conversation_id: str
) -> list[dict[str, Any]]:
    response = client.get(messages_address(conversation_id), headers=bearer(token))
    assert response.status_code == 200, response.text
    messages: list[dict[str, Any]] = response.json()["messages"]
    return messages


def user_message(message_text: str) -> dict[str, Any]:
    return assistant_message(message_text) | {"role": "user"}


def assistant_message(message_text: str, *documents: dict[str, str]) -> dict[str, Any]:
    return {
        "role": "assistant",
        "text": message_text,
        "reasoning": None,
        "source_documents": list(documents),
    }


def send_and_leave_at(
    client: TestClient,
    token: str,
    conversation_id: str,
    last_message: dict[str, Any],
) -> list[dict[str, Any]]:
    # Leaves the stream after this message, which stops the answer. Returns the
    # messages up to it, when the conversation is free again.
    seen: list[dict[str, Any]] = []
    with client.stream(
        "POST",
        messages_address(conversation_id),
        json={"text": QUESTION},
        headers=bearer(token),
    ) as response:
        assert response.status_code == 200
        messages = read_messages(response.iter_lines())
        while not seen or seen[-1] != last_message:
            seen.append(next(messages))
    portal_of(client).call(wait_until_free, the_agent(), conversation_id)
    return seen


def test_each_document_that_was_read_comes_one_time_before_the_end(
    stand_in: ModelStandIn, client: TestClient, token: str, conversation_id: str
) -> None:
    stand_in.ask_for_tool("search", {"query": "bridge"})
    for document_id in ("d2", "d1", "d2"):
        plan_read(stand_in, document_id)
    stand_in.answer("Until ", "May.")

    messages = send(client, token, conversation_id, QUESTION)

    assert messages == [
        *[START_STEP] * 4,
        text("Until "),
        text("May."),
        in_the_stream(RIVER),
        in_the_stream(BRIDGE),
        END,
    ]


def test_a_document_that_was_read_in_two_parts_comes_one_time(
    stand_in: ModelStandIn, client: TestClient, token: str, conversation_id: str
) -> None:
    for start_index in (0, 10):
        stand_in.ask_for_tool("read_document", {"id": "d1", "start_index": start_index})
    stand_in.answer("Until May.")

    messages = send(client, token, conversation_id, QUESTION)

    assert messages[-3:] == [text("Until May."), in_the_stream(BRIDGE), END]
    assert messages.count(in_the_stream(BRIDGE)) == 1


def test_a_document_that_was_only_found_is_not_named(
    stand_in: ModelStandIn, client: TestClient, token: str, conversation_id: str
) -> None:
    stand_in.ask_for_tool("search", {"query": "bridge"})
    stand_in.answer("I do not know.")

    messages = send(client, token, conversation_id, QUESTION)

    # Without this the test would also pass with a search that finds nothing.
    [found] = stand_in.message_requests()[-1].tool_results()
    assert '"id":"d1"' in found.content
    assert messages == [START_STEP, text("I do not know."), END]
    assert history_of(client, token, conversation_id) == [
        user_message(QUESTION),
        assistant_message("I do not know."),
    ]


def test_an_answer_with_no_tool_call_names_no_document(
    stand_in: ModelStandIn, client: TestClient, token: str, conversation_id: str
) -> None:
    stand_in.answer("Hello", ".")

    messages = send(client, token, conversation_id, "Hello")

    assert messages == [text("Hello"), text("."), END]
    assert history_of(client, token, conversation_id) == [
        user_message("Hello"),
        assistant_message("Hello."),
    ]


def test_a_read_that_gave_an_error_adds_nothing(
    stand_in: ModelStandIn, client: TestClient, token: str, conversation_id: str
) -> None:
    plan_read(stand_in, "no-such-id")
    plan_read(stand_in, "d1")
    stand_in.answer("Until May.")

    messages = send(client, token, conversation_id, QUESTION)

    first_result = stand_in.message_requests()[-1].tool_results()[0]
    assert first_result.content.startswith('{"error":')
    assert messages == [
        START_STEP,
        START_STEP,
        text("Until May."),
        in_the_stream(BRIDGE),
        END,
    ]


def test_the_history_gives_the_documents_of_the_stream_also_after_a_restart(
    stand_in: ModelStandIn,
    add_user: Callable[[str], SavedUser],
) -> None:
    alice = add_user("alice")
    plan_read(stand_in, "d2")
    plan_read(stand_in, "d1")
    stand_in.answer("Until May.")
    expected = [
        user_message(QUESTION),
        assistant_message("Until May.", RIVER, BRIDGE),
    ]

    def sign_in_to(client: TestClient) -> str:
        # The secret key of the tokens is made anew at each start.
        response = client.post(
            "/login/access-token",
            data={"username": alice.username, "password": alice.password},
        )
        return str(response.json()["access_token"])

    # Each "with" block starts the application and stops it again.
    with TestClient(app) as first_client:
        token = sign_in_to(first_client)
        conversation_id = start_conversation(first_client, token)["id"]
        messages = send(first_client, token, conversation_id, QUESTION)
        history = history_of(first_client, token, conversation_id)
    with TestClient(app) as second_client:
        token = sign_in_to(second_client)
        history_after_the_restart = history_of(second_client, token, conversation_id)

    assert messages[-3:] == [in_the_stream(RIVER), in_the_stream(BRIDGE), END]
    assert history == expected
    assert history_after_the_restart == expected


def test_a_complete_answer_with_no_text_names_its_documents_in_the_stream_only(
    stand_in: ModelStandIn, client: TestClient, token: str, conversation_id: str
) -> None:
    plan_read(stand_in, "d1")
    # The model ends its turn and writes nothing.
    stand_in.answer()

    messages = send(client, token, conversation_id, QUESTION)

    assert messages == [START_STEP, in_the_stream(BRIDGE), END]
    assert history_of(client, token, conversation_id) == [user_message(QUESTION)]


def test_the_last_text_of_an_answer_carries_the_documents(
    stand_in: ModelStandIn, client: TestClient, token: str, conversation_id: str
) -> None:
    plan_read(stand_in, "d1", first_text="Let me look.")
    stand_in.answer("Until May.")

    send(client, token, conversation_id, QUESTION)

    assert history_of(client, token, conversation_id) == [
        user_message(QUESTION),
        assistant_message("Let me look."),
        assistant_message("Until May.", BRIDGE),
    ]


def test_the_last_part_of_an_answer_that_was_cut_carries_the_documents(
    stand_in: ModelStandIn, client: TestClient, token: str, conversation_id: str
) -> None:
    # After a cut at the limit of output tokens the runtime asks the model to go
    # on by itself. The history holds each part, and no message of the user
    # between them.
    plan_read(stand_in, "d1")
    stand_in.answer_cut_at_the_token_limit("Until ")
    stand_in.answer("May.")

    messages = send(client, token, conversation_id, QUESTION)

    assert messages == [
        START_STEP,
        text("Until "),
        START_STEP,
        text("May."),
        in_the_stream(BRIDGE),
        END,
    ]
    assert history_of(client, token, conversation_id) == [
        user_message(QUESTION),
        assistant_message("Until "),
        assistant_message("May.", BRIDGE),
    ]


# A text that the model wrote before it asked for the tool is stored, also when
# the answer does not come to its end.
FIRST_TEXTS = pytest.mark.parametrize(
    "first_text", ["Let me look.", None], ids=["a text stored", "no text stored"]
)


def history_of_an_unfinished_answer(first_text: str | None) -> list[dict[str, Any]]:
    if first_text is None:
        return [user_message(QUESTION)]
    return [user_message(QUESTION), assistant_message(first_text, BRIDGE)]


@FIRST_TEXTS
def test_an_answer_that_ends_with_an_error_names_its_documents_in_the_history_only(
    stand_in: ModelStandIn,
    client: TestClient,
    token: str,
    conversation_id: str,
    first_text: str | None,
) -> None:
    plan_read(stand_in, "d1", first_text)
    stand_in.fail(400)

    messages = send(client, token, conversation_id, QUESTION)

    first_pieces = [] if first_text is None else [text(first_text)]
    assert messages == [*first_pieces, START_STEP, FAILED]
    assert history_of(
        client, token, conversation_id
    ) == history_of_an_unfinished_answer(first_text)


@FIRST_TEXTS
def test_an_answer_that_the_user_stopped_names_its_documents_in_the_history_only(
    stand_in: ModelStandIn,
    client: TestClient,
    token: str,
    conversation_id: str,
    first_text: str | None,
) -> None:
    plan_read(stand_in, "d1", first_text)
    held = stand_in.answer_and_hold("Until May.", hold_after=0)

    # This start-step comes after the tool has ended.
    messages = send_and_leave_at(client, token, conversation_id, START_STEP)

    assert held.pieces_sent == 0
    first_pieces = [] if first_text is None else [text(first_text)]
    assert messages == [*first_pieces, START_STEP]
    assert history_of(
        client, token, conversation_id
    ) == history_of_an_unfinished_answer(first_text)


def test_an_answer_that_was_stopped_before_a_text_was_stored_leaves_no_list(
    stand_in: ModelStandIn, client: TestClient, token: str, conversation_id: str
) -> None:
    plan_read(stand_in, "d1")
    held = stand_in.answer_and_hold("Until ", "May.", hold_after=1)
    stand_in.answer("Hello.")

    send_and_leave_at(client, token, conversation_id, text("Until "))
    assert held.connection_closed_early.wait(STAND_IN_WAIT_SECONDS)
    after_the_stop = history_of(client, token, conversation_id)
    next_messages = send(client, token, conversation_id, "Hello")

    # The piece that the user saw is not stored.
    assert after_the_stop == [user_message(QUESTION)]
    # The document does not go over to the next answer.
    assert next_messages == [text("Hello."), END]
    assert history_of(client, token, conversation_id) == [
        user_message(QUESTION),
        user_message("Hello"),
        assistant_message("Hello."),
    ]


def test_each_answer_names_only_its_own_documents(
    stand_in: ModelStandIn, client: TestClient, token: str, conversation_id: str
) -> None:
    plan_read(stand_in, "d1")
    stand_in.answer("Until May.")
    plan_read(stand_in, "d2")
    stand_in.answer("Under the bridge.")

    first = send(client, token, conversation_id, QUESTION)
    second = send(client, token, conversation_id, "Where is the river?")

    assert first[-2:] == [in_the_stream(BRIDGE), END]
    assert second == [
        START_STEP,
        text("Under the bridge."),
        in_the_stream(RIVER),
        END,
    ]
    assert history_of(client, token, conversation_id) == [
        user_message(QUESTION),
        assistant_message("Until May.", BRIDGE),
        user_message("Where is the river?"),
        assistant_message("Under the bridge.", RIVER),
    ]
