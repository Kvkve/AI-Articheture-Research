# Tests of the part of the stand-in for the model provider that asks for a tool,
# with no agent and no SDK. Its other parts are tested in
# backend/tests/test_model_stand_in.py.
import json

import httpx2
import pytest
from conftest import STAND_IN_WAIT_SECONDS
from model_stand_in import ModelStandIn, ToolResult
from test_model_stand_in import ask, open_answer, request_body


def tool_input_piece(event: httpx2.ServerSentEvent) -> str:
    delta = json.loads(event.data)["delta"]
    assert delta["type"] == "input_json_delta"
    piece: str = delta["partial_json"]
    return piece


@pytest.mark.parametrize("text", [None, "Let me look."], ids=["no text", "text"])
def test_a_planned_tool_call_has_the_events_of_the_provider(
    stand_in: ModelStandIn, text: str | None
) -> None:
    plan = stand_in.ask_for_tool("read_note", {"name": "trees"}, text=text)
    stand_in.answer("Then this.")
    with open_answer(stand_in) as answer:
        answer.raise_for_status()
        events = list(httpx2.EventSource(answer))

    text_block = ["content_block_start", "content_block_delta", "content_block_stop"]
    assert [event.event for event in events] == [
        "message_start",
        *([] if text is None else text_block),
        "content_block_start",
        "content_block_delta",
        "content_block_delta",
        "content_block_stop",
        "message_delta",
        "message_stop",
    ]
    if text is not None:
        assert json.loads(events[2].data)["delta"]["text"] == text
    assert plan.tool_call is not None
    start, first_piece, second_piece, stop, message_delta = events[-6:-1]
    index = 0 if text is None else 1
    assert json.loads(start.data) == {
        "type": "content_block_start",
        "index": index,
        "content_block": {
            "type": "tool_use",
            "id": plan.tool_call.call_id,
            "name": "read_note",
            "input": {},
        },
    }
    arguments = tool_input_piece(first_piece) + tool_input_piece(second_piece)
    assert json.loads(arguments) == {"name": "trees"}
    assert json.loads(stop.data)["index"] == index
    assert json.loads(message_delta.data)["delta"]["stop_reason"] == "tool_use"
    # The next request gets the next plan.
    assert ask(stand_in) == "Then this."


def test_one_planned_answer_can_ask_for_several_tools(
    stand_in: ModelStandIn,
) -> None:
    plan = stand_in.ask_for_tools(
        ("read_note", {"name": "trees"}), ("read_plan", {"name": "birds"})
    )
    with open_answer(stand_in) as answer:
        answer.raise_for_status()
        events = list(httpx2.EventSource(answer))

    one_call = [
        "content_block_start",
        "content_block_delta",
        "content_block_delta",
        "content_block_stop",
    ]
    assert [event.event for event in events] == [
        "message_start",
        *one_call,
        *one_call,
        "message_delta",
        "message_stop",
    ]
    first_start, second_start = json.loads(events[1].data), json.loads(events[5].data)
    assert (first_start["index"], second_start["index"]) == (0, 1)
    blocks = [first_start["content_block"], second_start["content_block"]]
    assert [block["name"] for block in blocks] == ["read_note", "read_plan"]
    assert [block["id"] for block in blocks] == [
        call.call_id for call in plan.tool_calls
    ]
    assert blocks[0]["id"] != blocks[1]["id"]
    second_arguments = tool_input_piece(events[6]) + tool_input_piece(events[7])
    assert json.loads(second_arguments) == {"name": "birds"}


def test_a_planned_tool_call_can_break_off_in_the_middle(
    stand_in: ModelStandIn,
) -> None:
    plan = stand_in.ask_for_tool_and_break_off(
        "read_note", {"name": "trees"}, text="Let me look.", hold_before_break=True
    )
    with open_answer(stand_in) as answer:
        answer.raise_for_status()
        events = iter(httpx2.EventSource(answer))
        before_the_break = [next(events) for _ in range(6)]
        assert not plan.finished.is_set()
        plan.let_go()
        after_the_break = list(events)

    assert [event.event for event in before_the_break] == [
        "message_start",
        "content_block_start",
        "content_block_delta",
        "content_block_stop",
        "content_block_start",
        "content_block_delta",
    ]
    # Only the first part of the arguments came, and it is not whole JSON.
    with pytest.raises(json.JSONDecodeError):
        json.loads(tool_input_piece(before_the_break[-1]))
    assert after_the_break == []
    assert plan.finished.wait(STAND_IN_WAIT_SECONDS)


def test_the_record_shows_the_offered_tools_and_the_results(
    stand_in: ModelStandIn,
) -> None:
    result = {"type": "tool_result", "tool_use_id": "toolu_1", "content": "Maple."}
    body = request_body("Which word?")
    body["tools"] = [{"name": "read_note"}, {"name": "read_plan"}]
    body["messages"].append({"role": "user", "content": [result]})
    httpx2.post(
        f"{stand_in.address}/v1/messages",
        json=body,
        timeout=STAND_IN_WAIT_SECONDS,
        trust_env=False,
    ).raise_for_status()
    ask(stand_in)

    with_tools, without_tools = stand_in.message_requests()
    assert with_tools.offered_tools() == ["read_note", "read_plan"]
    assert with_tools.tool_results() == [ToolResult("toolu_1", "Maple.")]
    assert without_tools.offered_tools() == []
    assert without_tools.tool_results() == []
