# Tests of the two tools in backend/app/knowledge_tools.py, by their functions
# and with no agent. The tests with the agent are in
# backend/tests/test_knowledge_tools_with_the_agent.py.
import asyncio
import json
from pathlib import Path
from typing import Any

import pytest
from index_for_tests import build_index_of

from app import knowledge_tools
from app.agent import RESULT_CUT_TEXT
from app.config import Settings
from app.document_index import DocumentIndexError
from app.knowledge_tools import (
    ERROR_TEXTS,
    NO_PART_FITS,
    NO_RESULT_FITS,
    QUERY_TOO_LONG,
    START_BEHIND_THE_END,
    UNKNOWN_ID,
    product_tools,
)

# A limit that cuts the long texts below into many parts.
SMALL_LIMIT = 300

# What JSON writes with one character, with two and with six, and characters
# that Python counts as one and UTF-16 as two.
LONG_TEXTS = {
    "plain": "The old bridge is long and made of stone. " * 60,
    "two characters in JSON": 'A "quote", a back\\slash,\ta tab\n' * 60,
    "six characters in JSON": "A bell \x07 and an escape \x1b. " * 60,
    "outside the basic plane": "A tree 🌳 and a wave 🌊 of 𝒎𝒂𝒕𝒉. " * 60,
}


def tool_settings(index_file: Path, **others: Any) -> Settings:
    return Settings(document_index_file=index_file, **others)


def run_tool(settings: Settings, name: str, **arguments: Any) -> str:
    [tool] = [tool for tool in product_tools(settings) if tool.name == name]

    async def steps() -> str:
        return await tool.function(tool.arguments(**arguments))

    return asyncio.run(steps())


def search(settings: Settings, query: str) -> dict[str, Any]:
    result: dict[str, Any] = json.loads(run_tool(settings, "search", query=query))
    return result


def read(settings: Settings, **arguments: Any) -> dict[str, Any]:
    result: dict[str, Any] = json.loads(
        run_tool(settings, "read_document", **arguments)
    )
    return result


@pytest.fixture
def index_file(tmp_path: Path) -> Path:
    return build_index_of(
        tmp_path,
        {
            "wiki/both__a.txt": "The bridge\nThe old bridge over the river is long.",
            "tickets/one__b.txt": "A repair\nThe gate near the bridge is shut.",
            "wiki/bare__c.txt": "Only a title",
        },
    )


def test_with_no_index_named_the_product_has_no_tool() -> None:
    assert product_tools(Settings()) == []


def test_the_tools_have_the_names_and_the_arguments_of_the_decision(
    index_file: Path,
) -> None:
    tools = product_tools(tool_settings(index_file))

    schemas = {tool.name: tool.arguments.model_json_schema() for tool in tools}
    assert list(schemas) == ["search", "read_document"]
    assert schemas["search"]["properties"].keys() == {"query"}
    assert schemas["search"]["required"] == ["query"]
    read_schema = schemas["read_document"]
    assert read_schema["properties"].keys() == {"id", "start_index"}
    assert read_schema["required"] == ["id"]
    assert read_schema["properties"]["start_index"]["default"] == 0
    assert read_schema["properties"]["start_index"]["minimum"] == 0
    for schema in schemas.values():
        # The notes of the classes are for a reader of the code only.
        assert "description" not in schema
        for argument in schema["properties"].values():
            assert argument["description"]


def test_a_search_gives_the_fields_of_the_decision_best_first(
    index_file: Path,
) -> None:
    assert search(tool_settings(index_file), "bridge river") == {
        "results": [
            {
                "id": "both",
                "title": "The bridge",
                "source_type": "wiki",
                "excerpt": "The old bridge over the river is long.",
            },
            {
                "id": "one",
                "title": "A repair",
                "source_type": "tickets",
                "excerpt": "The gate near the bridge is shut.",
            },
        ]
    }


@pytest.mark.parametrize("query", ["walnut", "", " ?! ", '"', "\0"], ids=ascii)
def test_a_search_that_finds_nothing_gives_an_empty_list(
    index_file: Path, query: str
) -> None:
    assert search(tool_settings(index_file), query) == {"results": []}


def test_the_settings_limit_a_search(index_file: Path) -> None:
    one_result = tool_settings(index_file, most_search_results=1)
    assert [r["id"] for r in search(one_result, "bridge river")["results"]] == ["both"]

    one_word = tool_settings(index_file, most_search_words=1)
    assert search(one_word, "walnut bridge") == {"results": []}

    short_excerpt = tool_settings(index_file, search_excerpt_words=2)
    [first] = search(short_excerpt, "river")["results"]
    assert len(first["excerpt"]) < len("The old bridge over the river is long.")


def test_a_query_may_be_as_long_as_the_setting_and_not_longer(
    index_file: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = tool_settings(index_file, longest_search_query_characters=6)
    assert search(settings, "bridge")["results"] != []

    def fail(*arguments: object, **named: object) -> None:
        raise AssertionError("The search ran.")

    monkeypatch.setattr(knowledge_tools, "search_index", fail)
    assert search(settings, "bridges") == {"error": QUERY_TOO_LONG}


@pytest.fixture
def many_documents(tmp_path: Path) -> Path:
    # Twelve results of different lengths, with characters that grow in JSON.
    return build_index_of(
        tmp_path,
        {
            f"wiki/d{number}__a.txt": f'Title "{number}"\n'
            + 'A "bridge" \\ here ' * number
            for number in range(1, 13)
        },
    )


def test_results_are_left_out_from_the_end_until_the_json_fits(
    many_documents: Path,
) -> None:
    everything = tool_settings(many_documents, most_search_results=50)
    all_results = search(everything, "bridge")["results"]
    assert len(all_results) == 12

    numbers_of_results = set()
    for limit in range(1_500, 6_000, 100):
        settings = tool_settings(
            many_documents,
            most_search_results=50,
            longest_tool_result_characters=limit,
        )
        written = run_tool(settings, "search", query="bridge")
        assert len(written) <= limit
        results = json.loads(written)["results"]
        # The best ones stay, and one more would not have fitted.
        assert results == all_results[: len(results)]
        one_more = {"results": all_results[: len(results) + 1]}
        if len(results) < len(all_results):
            as_json = json.dumps(one_more, ensure_ascii=False, separators=(",", ":"))
            assert len(as_json) > limit
        numbers_of_results.add(len(results))
    assert len(numbers_of_results) > 3


def test_when_not_one_result_fits_the_search_says_so(tmp_path: Path) -> None:
    index_file = build_index_of(
        tmp_path, {"wiki/d1__a.txt": "Long title " * 40 + "\nA bridge"}
    )
    settings = tool_settings(index_file, longest_tool_result_characters=SMALL_LIMIT)

    assert search(settings, "bridge") == {"error": NO_RESULT_FITS}


def test_a_short_document_is_read_in_one_part(index_file: Path) -> None:
    assert read(tool_settings(index_file), id="one") == {
        "id": "one",
        "title": "A repair",
        "source_type": "tickets",
        "text": "The gate near the bridge is shut.",
        "next_start_index": None,
    }


def test_a_document_with_no_text_is_a_normal_result(index_file: Path) -> None:
    result = read(tool_settings(index_file), id="bare")

    assert result["title"] == "Only a title"
    assert result["text"] == ""
    assert result["next_start_index"] is None
    assert read(tool_settings(index_file), id="bare", start_index=1) == {
        "error": START_BEHIND_THE_END
    }


@pytest.mark.parametrize("text", LONG_TEXTS.values(), ids=LONG_TEXTS.keys())
@pytest.mark.parametrize("limit", [SMALL_LIMIT, SMALL_LIMIT + 1, 1_000])
def test_the_parts_of_a_long_document_are_the_whole_text(
    tmp_path: Path, text: str, limit: int
) -> None:
    index_file = build_index_of(tmp_path, {"wiki/long__a.txt": f"Long\n{text}"})
    settings = tool_settings(index_file, longest_tool_result_characters=limit)
    mark_of_a_cut = RESULT_CUT_TEXT.format(limit=limit).strip()

    parts = []
    start_index: int | None = 0
    while start_index is not None:
        written = run_tool(
            settings, "read_document", id="long", start_index=start_index
        )
        assert len(written) <= limit
        assert mark_of_a_cut not in written
        part = json.loads(written)
        assert part["text"]
        parts.append(part["text"])
        next_start_index = part["next_start_index"]
        if next_start_index is not None:
            assert next_start_index == start_index + len(part["text"])
            # One more character would not have fitted.
            longer = {
                **part,
                "text": text[start_index : next_start_index + 1],
                "next_start_index": next_start_index + 1,
            }
            as_json = json.dumps(longer, ensure_ascii=False, separators=(",", ":"))
            assert len(as_json) > limit
        start_index = next_start_index

    assert len(parts) > 2
    assert "".join(parts) == text.strip()


def test_every_start_of_a_long_document_gives_a_part_that_fits(
    tmp_path: Path,
) -> None:
    text = LONG_TEXTS["two characters in JSON"].strip()
    index_file = build_index_of(tmp_path, {"wiki/long__a.txt": f"Long\n{text}"})
    settings = tool_settings(index_file, longest_tool_result_characters=SMALL_LIMIT)

    for start_index in range(0, len(text), 7):
        written = run_tool(
            settings, "read_document", id="long", start_index=start_index
        )
        assert len(written) <= SMALL_LIMIT
        part = json.loads(written)
        assert part["text"] == text[start_index : part["next_start_index"]]


@pytest.mark.parametrize("document_id", ["none", "both\0", "both\ud800"], ids=ascii)
def test_an_id_that_no_document_has_gives_an_error_that_does_not_repeat_it(
    index_file: Path, document_id: str
) -> None:
    assert read(tool_settings(index_file), id=document_id) == {"error": UNKNOWN_ID}


def test_a_start_at_or_behind_the_end_gives_an_error(index_file: Path) -> None:
    settings = tool_settings(index_file)
    length = len("The gate near the bridge is shut.")

    assert read(settings, id="one", start_index=length - 1)["text"] == "."
    for start_index in (length, length + 1, 10**30):
        assert read(settings, id="one", start_index=start_index) == {
            "error": START_BEHIND_THE_END
        }


def test_when_no_part_of_the_text_fits_the_result_says_so(tmp_path: Path) -> None:
    index_file = build_index_of(
        tmp_path, {"wiki/d1__a.txt": "Long title " * 40 + "\nA bridge"}
    )
    settings = tool_settings(index_file, longest_tool_result_characters=SMALL_LIMIT)

    assert read(settings, id="d1") == {"error": NO_PART_FITS}


def test_a_limit_that_an_error_does_not_fit_into_is_refused(index_file: Path) -> None:
    longest_error = max(len(json.dumps({"error": text})) - 1 for text in ERROR_TEXTS)

    assert product_tools(
        tool_settings(index_file, longest_tool_result_characters=longest_error)
    )
    with pytest.raises(DocumentIndexError) as refused:
        product_tools(
            tool_settings(index_file, longest_tool_result_characters=longest_error - 1)
        )
    assert "POC_LONGEST_TOOL_RESULT_CHARACTERS" in str(refused.value)
    assert str(longest_error) in str(refused.value)


def test_with_no_index_the_limit_of_a_result_may_be_small() -> None:
    assert product_tools(Settings(longest_tool_result_characters=1)) == []


def test_the_errors_hold_no_path_no_sql_and_no_words_of_sqlite() -> None:
    for text in ERROR_TEXTS:
        for inner in ("/", "SELECT", "sqlite", "fts5", ".db", "POC_"):
            assert inner.lower() not in text.lower()


def test_the_longest_query_has_a_default_and_must_be_above_0(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert Settings().longest_search_query_characters == 1_000
    monkeypatch.setenv("POC_LONGEST_SEARCH_QUERY_CHARACTERS", "0")
    with pytest.raises(ValueError, match="longest_search_query_characters"):
        Settings()
