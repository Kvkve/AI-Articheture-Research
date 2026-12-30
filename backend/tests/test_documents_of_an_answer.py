# Tests of documents_of in backend/app/knowledge_tools.py: which documents the
# reported tool calls of an answer found and read.
import json
from typing import Any

import pytest

from app.agent import ReportedToolCall
from app.knowledge_tools import DocumentsOfAnAnswer, NamedDocument, documents_of

NOTHING = DocumentsOfAnAnswer(found=[], read=[])


def call(name: str, result: Any, worked: bool | None = True) -> ReportedToolCall:
    text = result if isinstance(result, str | None) else json.dumps(result)
    return ReportedToolCall(name, {}, worked=worked, result=text)


def entry(document_id: str) -> dict[str, str]:
    return {
        "id": document_id,
        "title": f"Title {document_id}",
        "source_type": "wiki",
        "excerpt": "A bridge",
    }


def part(document_id: str, **others: Any) -> dict[str, Any]:
    return {
        "id": document_id,
        "title": f"Title {document_id}",
        "source_type": "wiki",
        "text": "The bridge",
        "next_start_index": None,
        **others,
    }


def named(*ids: str) -> list[NamedDocument]:
    return [NamedDocument(i, f"Title {i}") for i in ids]


def test_each_document_comes_one_time_in_the_order_of_its_first_place() -> None:
    documents = documents_of(
        [
            call("search", {"results": [entry("b"), entry("a")]}),
            call("read_document", part("c", next_start_index=10)),
            call("search", {"results": [entry("a"), entry("d"), entry("b")]}),
            call("read_document", part("a")),
            call("read_document", part("c")),
        ]
    )

    assert documents == DocumentsOfAnAnswer(
        found=named("b", "a", "d"), read=named("c", "a")
    )


def test_a_field_that_nobody_knows_is_passed_over() -> None:
    documents = documents_of(
        [
            call("search", {"results": [{**entry("a"), "status": "old"}], "more": 1}),
            call("read_document", part("b", status="new")),
        ]
    )

    assert documents == DocumentsOfAnAnswer(found=named("a"), read=named("b"))


def test_a_document_with_no_text_counts_as_read() -> None:
    assert documents_of([call("read_document", part("a", text=""))]).read == named("a")


@pytest.mark.parametrize(
    "one_call",
    [
        call("search", {"results": [entry("a")]}, worked=False),
        call("search", {"results": [entry("a")]}, worked=None),
        call("read_document", part("a"), worked=False),
        call("search", None),
        call("read_document", None, worked=None),
        call("search", {"results": []}),
        call("search", {"error": "Too long."}),
        call("read_document", {"error": "No document has this id."}),
        call("search", "no JSON"),
        call("read_document", ""),
        call("search", [entry("a")]),
        call("search", {"results": {"id": "a"}}),
        call("search", {"results": [{"title": "No id"}]}),
        call("read_document", {"id": "a", "title": "No text"}),
        call("read_document", {"results": [entry("a")]}),
        call("search", part("a")),
        call("read_note", part("a")),
        call("read_note", {"results": [entry("a")]}),
    ],
)
def test_a_call_that_gave_no_document_adds_nothing(one_call: ReportedToolCall) -> None:
    good = call("read_document", part("z"))

    assert documents_of([one_call]) == NOTHING
    # The calls after it still count.
    assert documents_of([one_call, good]).read == named("z")


def test_an_answer_with_no_call_has_no_documents() -> None:
    assert documents_of([]) == NOTHING
