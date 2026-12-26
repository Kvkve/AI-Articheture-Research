# Tests of the counts of tokens that the stand-in for the model provider
# reports, with no agent and no SDK. Its other parts are tested in
# backend/tests/test_model_stand_in.py.
import json
from typing import Any

import httpx2
from model_stand_in import ModelStandIn, Usage
from test_model_stand_in import open_answer


def reported_usage(stand_in: ModelStandIn) -> tuple[dict[str, Any], dict[str, Any]]:
    # What a client sees at the start of the next answer and at its end.
    with open_answer(stand_in) as answer:
        answer.raise_for_status()
        events = {
            event.event: json.loads(event.data) for event in httpx2.EventSource(answer)
        }
    return events["message_start"]["message"]["usage"], events["message_delta"]["usage"]


def test_an_answer_reports_the_usage_of_its_plan(stand_in: ModelStandIn) -> None:
    with_the_cache = Usage(
        input_tokens=100,
        output_tokens=20,
        cache_creation_input_tokens=30,
        cache_read_input_tokens=0,
    )
    stand_in.answer("One ", "two.", usage=with_the_cache)
    stand_in.ask_for_tool("read_note", {"name": "trees"}, usage=Usage(7, 8))

    cache = {"cache_creation_input_tokens": 30, "cache_read_input_tokens": 0}
    assert reported_usage(stand_in) == (
        {"input_tokens": 100, **cache, "output_tokens": 1},
        {"input_tokens": 100, **cache, "output_tokens": 20},
    )
    # A count of the cache that the plan does not name is left out.
    assert reported_usage(stand_in) == (
        {"input_tokens": 7, "output_tokens": 1},
        {"input_tokens": 7, "output_tokens": 8},
    )


def test_a_plan_with_no_usage_reports_fixed_input_tokens_and_its_pieces(
    stand_in: ModelStandIn,
) -> None:
    stand_in.answer("One ", "two ", "three.")
    assert reported_usage(stand_in) == (
        {"input_tokens": 10, "output_tokens": 1},
        {"output_tokens": 3},
    )


def test_the_thinking_tokens_of_a_plan_come_at_the_end_only(
    stand_in: ModelStandIn,
) -> None:
    stand_in.answer("One.", usage=Usage(7, 8, thinking_tokens=5))
    assert reported_usage(stand_in) == (
        {"input_tokens": 7, "output_tokens": 1},
        {
            "input_tokens": 7,
            "output_tokens": 8,
            "output_tokens_details": {"thinking_tokens": 5},
        },
    )
