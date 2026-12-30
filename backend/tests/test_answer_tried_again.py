# Tests of an answer that the runtime of the SDK tries again, because the stream
# of the model provider broke off. The model then starts its answer from the
# beginning, so the stream to the browser must say that the pieces before are
# void. The tests run the whole application with the real agent module and the
# real runtime against the stand-in for the model provider.
#
# The runtime waits about one second before each new attempt. The tests cannot
# make that shorter.
from collections.abc import Callable

import pytest
from conftest import SavedUser, bearer, start_conversation
from fastapi.testclient import TestClient
from model_stand_in import ModelStandIn
from test_send_message import END, FAILED, messages_address, reasoning, send, text

RESET_STEP = {"type": "reset-step"}

# How often the runtime 1.0.129 asks the model for one answer before it gives
# up: the first time, and five times again.
ATTEMPTS_OF_THE_RUNTIME = 6


@pytest.mark.usefixtures("model_key")
def test_after_a_stream_that_breaks_off_the_new_attempt_follows_a_reset(
    stand_in: ModelStandIn,
    client: TestClient,
    add_user: Callable[[str], SavedUser],
    sign_in: Callable[[SavedUser], str],
) -> None:
    stand_in.answer_and_break_off("The sky ", "is ", "never sent", break_after=2)
    stand_in.answer("During the day ", "the sky ", "is blue.")
    token = sign_in(add_user("alice"))
    conversation_id = start_conversation(client, token)["id"]

    messages = send(client, token, conversation_id, "What colour is the sky?")

    assert messages == [
        text("The sky "),
        text("is "),
        RESET_STEP,
        text("During the day "),
        text("the sky "),
        text("is blue."),
        END,
    ]
    # The runtime itself asked again, with the same conversation.
    first, second = stand_in.message_requests()
    assert first.message_texts() == second.message_texts()
    # What a reader keeps after the reset is what the history holds.
    history = client.get(messages_address(conversation_id), headers=bearer(token))
    assert history.json()["messages"][1:] == [
        {
            "role": "assistant",
            "text": "During the day the sky is blue.",
            "reasoning": None,
            "source_documents": [],
        }
    ]


@pytest.mark.usefixtures("model_key")
def test_after_a_reset_the_reasoning_comes_again_from_its_beginning(
    stand_in: ModelStandIn,
    client: TestClient,
    add_user: Callable[[str], SavedUser],
    sign_in: Callable[[SavedUser], str],
) -> None:
    # The break comes after both pieces of reasoning and one piece of text.
    stand_in.answer_and_break_off(
        "The sky ",
        "never sent",
        reasoning=["A question ", "about the sky."],
        break_after=3,
    )
    stand_in.answer("It is ", "blue.", reasoning=["The user asks ", "for a colour."])
    token = sign_in(add_user("alice"))
    conversation_id = start_conversation(client, token)["id"]

    messages = send(client, token, conversation_id, "What colour is the sky?")

    assert messages == [
        reasoning("A question "),
        reasoning("about the sky."),
        text("The sky "),
        RESET_STEP,
        reasoning("The user asks "),
        reasoning("for a colour."),
        text("It is "),
        text("blue."),
        END,
    ]
    assert len(stand_in.message_requests()) == 2


@pytest.mark.usefixtures("model_key")
def test_when_every_attempt_breaks_off_the_stream_ends_with_the_error(
    stand_in: ModelStandIn,
    client: TestClient,
    add_user: Callable[[str], SavedUser],
    sign_in: Callable[[SavedUser], str],
) -> None:
    pieces = [f"Attempt {number} " for number in range(1, ATTEMPTS_OF_THE_RUNTIME + 1)]
    for piece in pieces:
        stand_in.answer_and_break_off(piece, "never sent", break_after=1)
    token = sign_in(add_user("alice"))
    conversation_id = start_conversation(client, token)["id"]

    messages = send(client, token, conversation_id, "What colour is the sky?")

    # A reset after every attempt but the last, and then the error as for any
    # other answer that failed.
    expected = []
    for piece in pieces[:-1]:
        expected += [text(piece), RESET_STEP]
    expected += [text(pieces[-1]), FAILED]
    assert messages == expected
    assert len(stand_in.message_requests()) == ATTEMPTS_OF_THE_RUNTIME
