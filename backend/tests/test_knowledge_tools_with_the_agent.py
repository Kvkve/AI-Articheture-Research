# Tests of the two tools for documents through the agent, and through the whole
# API. They run the real SDK and its runtime against the stand-in for the model
# provider, over an index of a few documents of their own.
import asyncio
import json
import logging
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import pytest
from conftest import (
    STAND_IN_WAIT_SECONDS,
    SavedUser,
    bearer,
    start_conversation,
)
from fastapi.testclient import TestClient
from index_for_tests import build_index_of
from model_stand_in import ModelStandIn
from test_agent_tools import started_agent
from test_answer_report import report_of
from test_knowledge_tools import run_tool
from test_send_message import END, send, text

from app import knowledge_tools
from app.agent import TOOL_FAILED_TEXT, AnswerReport
from app.config import Settings
from app.document_index import DocumentIndexError, SearchResult
from app.knowledge_tools import QUERY_TOO_LONG, product_tools
from app.main import app

BRIDGE_TEXT = "The old bridge is closed until May."


@pytest.fixture
def index_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    # A good index, named in the settings before the application starts.
    index_file = build_index_of(
        tmp_path,
        {
            "wiki/d1__a.txt": f"The bridge\n{BRIDGE_TEXT}",
            "tickets/d2__b.txt": "The river\nThe river is high.",
        },
    )
    monkeypatch.setenv("POC_DOCUMENT_INDEX_FILE", str(index_file))
    return index_file


@pytest.fixture
def signed_in(
    add_user: Callable[[str], SavedUser], sign_in: Callable[[SavedUser], str]
) -> str:
    # The start of the application reads the settings. So a test asks for the
    # fixtures that change them with usefixtures, which comes first.
    return sign_in(add_user("alice"))


def results_of_the_last_request(stand_in: ModelStandIn) -> list[str]:
    return [r.content for r in stand_in.message_requests()[-1].tool_results()]


def report_of_the_product() -> AnswerReport:
    async def steps() -> AnswerReport:
        async with started_agent(product_tools(Settings())) as agent:
            return await report_of(agent, await agent.start_conversation())

    return asyncio.run(steps())


@pytest.mark.usefixtures("index_file", "model_key")
def test_the_model_searches_and_reads_through_the_whole_api(
    stand_in: ModelStandIn, client: TestClient, signed_in: str
) -> None:
    conversation_id = start_conversation(client, signed_in)["id"]
    stand_in.ask_for_tool("search", {"query": "bridge closed"})
    stand_in.ask_for_tool("read_document", {"id": "d1"})
    stand_in.answer("Until ", "May.")

    messages = send(client, signed_in, conversation_id, "How long is it closed?")

    first, second, third = stand_in.message_requests()
    [found] = second.tool_results()
    assert json.loads(found.content) == {
        "results": [
            {
                "id": "d1",
                "title": "The bridge",
                "source_type": "wiki",
                "excerpt": BRIDGE_TEXT,
            }
        ]
    }
    assert json.loads(third.tool_results()[1].content) == {
        "id": "d1",
        "title": "The bridge",
        "source_type": "wiki",
        "text": BRIDGE_TEXT,
        "next_start_index": None,
    }
    assert messages == [
        {"type": "start-step"},
        {"type": "start-step"},
        text("Until "),
        text("May."),
        {
            "type": "source-document",
            "sourceId": "d1",
            "mediaType": "text/plain",
            "title": "The bridge",
        },
        END,
    ]
    # The two tools are offered, and the prompt speaks of them.
    assert first.offered_tools() == ["search", "read_document"]
    offered = {tool["name"]: tool["input_schema"] for tool in first.body["tools"]}
    assert offered["search"]["properties"].keys() == {"query"}
    assert offered["read_document"]["properties"].keys() == {"id", "start_index"}
    assert "with the tool `search`" in first.system_prompt()


def test_with_no_index_named_the_product_offers_no_tool(
    stand_in: ModelStandIn,
    model_key: str,
    client: TestClient,
    add_user: Callable[[str], SavedUser],
    sign_in: Callable[[SavedUser], str],
) -> None:
    token = sign_in(add_user("alice"))
    stand_in.answer("Hello.")

    messages = send(client, token, start_conversation(client, token)["id"], "Hello")

    assert messages == [text("Hello."), END]
    [request] = stand_in.message_requests()
    assert request.offered_tools() == []
    assert "You have no tools" in request.system_prompt()


@pytest.mark.usefixtures("index_file", "model_key")
@pytest.mark.parametrize(
    ("tool", "arguments", "reader", "nothing"),
    [
        ("search", {"query": "bridge"}, "search_index", []),
        ("read_document", {"id": "d1"}, "read_document", None),
    ],
    ids=["search", "read_document"],
)
def test_another_request_is_answered_while_a_tool_reads_the_index(
    monkeypatch: pytest.MonkeyPatch,
    stand_in: ModelStandIn,
    client: TestClient,
    signed_in: str,
    tool: str,
    arguments: dict[str, str],
    reader: str,
    nothing: list[SearchResult] | None,
) -> None:
    reading_began = threading.Event()
    let_go = threading.Event()
    let_go_in_time: list[bool] = []

    # Takes the place of the function that reads the index, and finds nothing.
    def held_reader(*places: Any, **named: Any) -> list[SearchResult] | None:
        reading_began.set()
        # On the event loop of the backend this would hold every other request
        # until the wait runs out, and the wait would give False.
        let_go_in_time.append(let_go.wait(STAND_IN_WAIT_SECONDS))
        return nothing

    monkeypatch.setattr(knowledge_tools, reader, held_reader)
    conversation_id = start_conversation(client, signed_in)["id"]
    stand_in.ask_for_tool(tool, arguments)
    stand_in.answer("Nothing.")

    with ThreadPoolExecutor(max_workers=1) as threads:
        answering = threads.submit(
            send, client, signed_in, conversation_id, "The bridge?"
        )
        assert reading_began.wait(STAND_IN_WAIT_SECONDS)
        other = client.get("/users/me", headers=bearer(signed_in))
        let_go.set()
        messages = answering.result(STAND_IN_WAIT_SECONDS)

    assert other.status_code == 200
    assert let_go_in_time == [True]
    assert messages[-2:] == [text("Nothing."), END]


@pytest.mark.usefixtures("model_key", "index_file")
def test_a_query_that_is_too_long_is_not_searched(
    monkeypatch: pytest.MonkeyPatch, stand_in: ModelStandIn
) -> None:
    searches = []
    monkeypatch.setattr(
        knowledge_tools, "search_index", lambda *a, **named: searches.append(a)
    )
    longest = Settings().longest_search_query_characters
    stand_in.ask_for_tool("search", {"query": "w" * (longest + 1)})
    stand_in.answer("I search again.")

    [call] = report_of_the_product().tool_calls

    assert call.worked is True
    assert results_of_the_last_request(stand_in) == [
        json.dumps({"error": QUERY_TOO_LONG}, separators=(",", ":"))
    ]
    assert searches == []


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize("start_index", [-1, "abc", 1.5, None], ids=repr)
def test_a_start_index_that_breaks_the_rule_tells_nothing_of_the_inside(
    stand_in: ModelStandIn, index_file: Path, start_index: object
) -> None:
    stand_in.ask_for_tool("read_document", {"id": "d1", "start_index": start_index})
    stand_in.answer("I try again.")

    [call] = report_of_the_product().tool_calls

    [result] = results_of_the_last_request(stand_in)
    assert call.worked is False
    assert call.result == result
    assert "start_index" in result
    assert BRIDGE_TEXT not in result
    for inner in (str(index_file.parent), "/", "SELECT", "sqlite", "Traceback"):
        assert inner.lower() not in result.lower()


@pytest.mark.usefixtures("model_key")
@pytest.mark.parametrize(
    ("tool", "arguments"),
    [("search", {"query": "bridge"}), ("read_document", {"id": "d1"})],
)
def test_an_index_that_is_gone_gives_the_model_the_fixed_text(
    stand_in: ModelStandIn,
    index_file: Path,
    caplog: pytest.LogCaptureFixture,
    tool: str,
    arguments: dict[str, str],
) -> None:
    stand_in.ask_for_tool(tool, arguments)
    stand_in.answer("I could not look.")

    async def steps() -> AnswerReport:
        async with started_agent(product_tools(Settings())) as agent:
            index_file.unlink()
            return await report_of(agent, await agent.start_conversation())

    with caplog.at_level(logging.ERROR, logger="app.agent"):
        [call] = asyncio.run(steps()).tool_calls

    assert call.worked is False
    assert results_of_the_last_request(stand_in) == [TOOL_FAILED_TEXT]
    [record] = [r for r in caplog.records if r.name == "app.agent"]
    assert record.exc_info is not None
    assert "unable to open database file" in str(record.exc_info[1])


def test_the_agent_never_cuts_a_part_of_a_long_document(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    stand_in: ModelStandIn,
    model_key: str,
) -> None:
    limit = 500
    long_text = ('A "quote" and a back\\slash 🌳\n' * 30).strip()
    index_file = build_index_of(tmp_path, {"wiki/long__a.txt": f"Long\n{long_text}"})
    monkeypatch.setenv("POC_DOCUMENT_INDEX_FILE", str(index_file))
    monkeypatch.setenv("POC_LONGEST_TOOL_RESULT_CHARACTERS", str(limit))
    # The starts are worked out beforehand, because the stand-in must know them.
    start_index: int | None = 0
    while start_index is not None:
        arguments = {"id": "long", "start_index": start_index}
        stand_in.ask_for_tool("read_document", arguments)
        written = run_tool(Settings(), "read_document", **arguments)
        start_index = json.loads(written)["next_start_index"]
    stand_in.answer("Read.")

    calls = report_of_the_product().tool_calls

    results = results_of_the_last_request(stand_in)
    assert [call.result for call in calls] == results
    assert len(results) > 2
    assert all(len(result) <= limit for result in results)
    # A mark behind a result would break its JSON.
    assert "".join(json.loads(result)["text"] for result in results) == long_text


@pytest.mark.usefixtures("index_file")
def test_the_start_stops_when_no_error_would_fit_into_a_result(
    monkeypatch: pytest.MonkeyPatch, database_file: Path
) -> None:
    monkeypatch.setenv("POC_LONGEST_TOOL_RESULT_CHARACTERS", "20")

    with (
        pytest.raises(DocumentIndexError, match="POC_LONGEST_TOOL_RESULT_CHARACTERS"),
        TestClient(app),
    ):
        pass
    # The tools are made before anything is written.
    assert not database_file.exists()
