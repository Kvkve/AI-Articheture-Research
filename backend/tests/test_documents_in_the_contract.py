# Tests that the generated API documentation, which is the contract for every
# frontend, describes how the backend names the documents that an answer read:
# the message "source-document" of the stream, and the field "source_documents"
# of a message of the history.
from typing import Any

import pytest
from fastapi.testclient import TestClient

FIELDS_OF_A_DOCUMENT = {"sourceId", "mediaType", "title"}


@pytest.fixture
def schema(client: TestClient) -> dict[str, Any]:
    schema: dict[str, Any] = client.get("/openapi.json").json()
    return schema


def model_at(schema: dict[str, Any], reference: str) -> dict[str, Any]:
    model: dict[str, Any] = schema["components"]["schemas"][reference.split("/")[-1]]
    return model


def send_operation(schema: dict[str, Any]) -> dict[str, Any]:
    path = schema["paths"]["/conversations/{conversation_id}/messages"]
    operation: dict[str, Any] = path["post"]
    return operation


def test_the_stream_has_seven_kinds_and_the_new_one_is_described(
    schema: dict[str, Any],
) -> None:
    stream = send_operation(schema)["responses"]["200"]["content"]["text/event-stream"]
    content_schema = stream["itemSchema"]["properties"]["data"]["contentSchema"]
    kinds = content_schema["discriminator"]["mapping"]

    assert len(kinds) == 7
    assert "source-document" in kinds
    model = model_at(schema, kinds["source-document"])
    assert model["description"]
    # No field may be missing from a message, and none is there besides these.
    assert model["properties"].keys() == {"type"} | FIELDS_OF_A_DOCUMENT
    assert set(model["required"]) == {"type"} | FIELDS_OF_A_DOCUMENT
    assert model["properties"]["type"]["const"] == "source-document"
    for name, field in model["properties"].items():
        assert field["description"], name


def test_the_new_kind_says_what_it_means_and_who_may_skip_it(
    schema: dict[str, Any],
) -> None:
    model = schema["components"]["schemas"]["StreamSourceDocument"]
    # The text has line breaks, which can fall between any two words.
    description = " ".join(model["description"].split())

    assert "The agent read this document" in description
    assert "does not say that the answer rests on it" in description
    assert "does not know this kind skips it" in description


def test_the_text_of_the_operation_names_the_new_kind_and_the_number_of_kinds(
    schema: dict[str, Any],
) -> None:
    operation = send_operation(schema)

    assert '"source-document"' in operation["description"]
    assert "seven kinds" in operation["responses"]["200"]["description"]


def test_a_message_of_the_history_has_the_described_list_of_documents(
    schema: dict[str, Any],
) -> None:
    message = schema["components"]["schemas"]["Message"]

    assert "source_documents" in message["required"]
    documents = message["properties"]["source_documents"]
    assert documents["description"]
    assert documents["type"] == "array"
    item = model_at(schema, documents["items"]["$ref"])
    assert item["properties"].keys() == FIELDS_OF_A_DOCUMENT
    assert set(item["required"]) == FIELDS_OF_A_DOCUMENT
    for name, field in item["properties"].items():
        assert field["description"], name
