# Tests of the product of backend/app/product.py: the one object that the
# container starts. It serves the built page at / and passes every call under
# /api on to the API of backend/app/main.py, with /api taken off, and adds
# the security headers to every response. Only two tests start the product,
# because each start stops the runtime of the SDK at its end, which takes one
# second.
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from conftest import SavedUser, bearer
from fastapi import FastAPI
from fastapi.testclient import TestClient
from model_stand_in import ModelStandIn
from secure.middleware import SecureASGIMiddleware
from starlette.applications import Starlette
from starlette.routing import Mount
from starlette.staticfiles import StaticFiles
from starlette.types import Scope

from app.dependencies import get_current_user
from app.main import app as api
from app.product import create_product

PAGE_TEXT = "<!doctype html><title>The page of the test</title>"
SCRIPT_TEXT = "console.log('the script of the test')"


@pytest.fixture
def page_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    # A made-up build of the page, in the shape that the build command of the
    # frontend gives: index.html and a folder of assets.
    folder = tmp_path / "page"
    (folder / "assets").mkdir(parents=True)
    (folder / "index.html").write_text(PAGE_TEXT)
    (folder / "assets" / "app.js").write_text(SCRIPT_TEXT)
    monkeypatch.setenv("POC_BUILT_PAGE_FOLDER", str(folder))
    return folder


def read_messages(lines: Any) -> list[dict[str, Any]]:
    # Each message of the stream is one "data:" line with one JSON object.
    # A line that begins with a colon is a comment.
    return [
        json.loads(line.removeprefix("data: "))
        for line in lines
        if line.startswith("data: ")
    ]


@pytest.mark.usefixtures("page_folder")
def test_the_page_is_served_from_the_folder() -> None:
    # Without "with", the test client does not start the product. Files need
    # no start.
    client = TestClient(create_product())

    page = client.get("/")
    script = client.get("/assets/app.js")

    assert page.status_code == 200
    assert page.text == PAGE_TEXT
    assert page.headers["content-type"].startswith("text/html")
    assert script.status_code == 200
    assert script.text == SCRIPT_TEXT
    assert client.get("/assets/missing.js").status_code == 404


def test_a_folder_that_does_not_exist_stops_the_product_from_being_made(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("POC_BUILT_PAGE_FOLDER", str(tmp_path / "missing"))

    with pytest.raises(RuntimeError, match="does not exist"):
        create_product()


@pytest.mark.usefixtures("page_folder")
def test_a_call_under_api_reaches_the_api_and_keeps_its_rule_about_tokens() -> None:
    client = TestClient(create_product())

    assert client.get("/api/health").json() == {"status": "ok"}
    # Endpoints that need a token answer 401 under /api too.
    assert client.get("/api/users/me").status_code == 401
    assert client.get("/api/conversations").status_code == 401
    assert client.post("/api/conversations").status_code == 401
    assert client.get("/api/conversations/abc/messages").status_code == 401
    # The product has no pages of the generated API documentation, also not
    # under /api.
    assert client.get("/api/docs").status_code == 404
    assert client.get("/api/openapi.json").status_code == 404


@pytest.mark.usefixtures("page_folder")
def test_the_product_has_no_open_part_but_the_page_and_the_api() -> None:
    product = create_product()

    # Exactly two parts: the API under /api, and the files of the page. They
    # sit inside the part that adds the security headers. The API is a copy
    # of the one that runs alone, without the documentation pages.
    assert isinstance(product, SecureASGIMiddleware)
    routes = product.app
    assert isinstance(routes, Starlette)
    assert len(routes.routes) == 2
    api_part, page_part = routes.routes
    assert isinstance(api_part, Mount)
    assert api_part.path == "/api"
    assert isinstance(api_part.app, FastAPI)
    assert api_part.app is not api
    assert api_part.app.openapi_url is None
    assert isinstance(page_part, Mount)
    assert page_part.path == ""
    assert isinstance(page_part.app, StaticFiles)

    # The addresses of the API are not reachable without the prefix, and the
    # product adds no documentation of its own.
    client = TestClient(product)
    for address in ("/health", "/users/me", "/conversations", "/docs", "/openapi.json"):
        assert client.get(address).status_code == 404, address


@pytest.mark.usefixtures("page_folder", "model_key")
def test_the_product_starts_the_api_and_an_answer_streams_through_it(
    stand_in: ModelStandIn, add_user: Callable[[str], SavedUser]
) -> None:
    held = stand_in.answer_and_hold("one ", "two ", "three", hold_after=2)
    user = add_user("alice")

    # "with" runs the start of the product. Starting a conversation needs the
    # agent, which only the start of the API makes. So a 201 shows that the
    # product ran the start of the API.
    with TestClient(create_product()) as client:
        signed_in = client.post(
            "/api/login/access-token",
            data={"username": user.username, "password": user.password},
        )
        assert signed_in.status_code == 200, signed_in.text
        token = signed_in.json()["access_token"]
        started = client.post("/api/conversations", headers=bearer(token))
        assert started.status_code == 201, started.text
        conversation_id = started.json()["id"]

        with client.stream(
            "POST",
            f"/api/conversations/{conversation_id}/messages",
            json={"text": "Count to three."},
            headers=bearer(token),
        ) as response:
            assert response.status_code == 200
            assert response.headers["content-type"].startswith("text/event-stream")
            lines = response.iter_lines()
            # The stand-in holds the rest, so the first two pieces can only
            # have come through while the answer is still being written.
            first_two: list[dict[str, Any]] = []
            while len(first_two) < 2:
                first_two += read_messages([next(lines)])
            assert first_two == [
                {"type": "text", "text": "one "},
                {"type": "text", "text": "two "},
            ]
            assert not held.finished.is_set()
            held.let_go()
            assert read_messages(lines) == [
                {"type": "text", "text": "three"},
                {"type": "end"},
            ]


# The headers that every response of the product carries. The policy is
# written out here, and not read from backend/app/product.py, so that a change
# to the policy fails this test.
SECURITY_HEADERS = {
    "content-security-policy": (
        "default-src 'self'; script-src 'self'; style-src 'self'; "
        "img-src 'self'; font-src 'self'; connect-src 'self'; "
        "object-src 'none'; base-uri 'none'; frame-ancestors 'none'; "
        "form-action 'self'"
    ),
    "referrer-policy": "no-referrer",
    # The others that stay from the strict set of the package secure.
    "cross-origin-opener-policy": "same-origin",
    "strict-transport-security": "max-age=63072000; includeSubDomains",
    "permissions-policy": "geolocation=(), microphone=(), camera=()",
    "server": "",
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    # Added to the strict set: see security_headers in backend/app/product.py.
    "x-dns-prefetch-control": "off",
}


def assert_security_headers(response: Any) -> None:
    for name, value in SECURITY_HEADERS.items():
        assert response.headers.get_list(name) == [value], name
    # Taken out of the strict set, because the plan does not ask for them.
    # The set would send "Cache-Control: no-store, max-age=0". A streamed
    # answer keeps the "no-cache" of its own.
    assert "cross-origin-embedder-policy" not in response.headers
    assert "no-store" not in response.headers.get("cache-control", "")


class FailureOfTheTest(Exception):
    pass


def fail_inside_the_server() -> None:
    raise FailureOfTheTest


async def fail_to_read_a_file(self: StaticFiles, path: str, scope: Scope) -> None:
    raise FailureOfTheTest


@pytest.mark.usefixtures("page_folder")
def test_the_page_its_files_and_the_answers_of_the_api_carry_the_headers() -> None:
    client = TestClient(create_product())

    answers = {
        "the page": client.get("/"),
        "a file of the page": client.get("/assets/app.js"),
        "a missing file": client.get("/assets/missing.js"),
        "an answer of the API": client.get("/api/health"),
        "an error answer of the API": client.get("/api/users/me"),
        "an address the API does not know": client.get("/api/nothing"),
    }

    assert [answer.status_code for answer in answers.values()] == [
        200,
        200,
        404,
        200,
        401,
        404,
    ]
    for name, answer in answers.items():
        print(f"Checking {name}")
        assert_security_headers(answer)


@pytest.mark.usefixtures("page_folder")
def test_the_product_has_no_documentation_pages_and_the_answer_carries_the_headers() -> (
    None
):
    client = TestClient(create_product())

    for address in ("/api/docs", "/api/redoc", "/api/openapi.json"):
        answer = client.get(address)
        assert answer.status_code == 404, address
        assert answer.json() == {"detail": "Not Found"}, address
        assert_security_headers(answer)


@pytest.mark.usefixtures("page_folder")
def test_a_request_that_fails_inside_the_api_carries_the_headers() -> None:
    product = create_product()
    assert isinstance(product, SecureASGIMiddleware)
    routes = product.app
    assert isinstance(routes, Starlette)
    api_part = routes.routes[0]
    assert isinstance(api_part, Mount)
    assert isinstance(api_part.app, FastAPI)
    # Makes the next request that needs a signed-in user fail with an error
    # that nothing handles.
    api_part.app.dependency_overrides[get_current_user] = fail_inside_the_server
    # The test client then answers as the server does: with a 500.
    client = TestClient(product, raise_server_exceptions=False)

    answer = client.get("/api/users/me")

    assert answer.status_code == 500
    assert_security_headers(answer)


@pytest.mark.usefixtures("page_folder")
def test_a_request_that_fails_outside_the_api_carries_the_headers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A failure in the part that serves the page is answered by Starlette's
    # own part for errors, which is outside the API. With the headers added
    # through the list of middleware of Starlette, this answer has none. So
    # this test is why the product wraps the whole Starlette object.
    monkeypatch.setattr(StaticFiles, "get_response", fail_to_read_a_file)
    client = TestClient(create_product(), raise_server_exceptions=False)

    answer = client.get("/")

    assert answer.status_code == 500
    assert_security_headers(answer)


@pytest.mark.usefixtures("page_folder", "model_key")
def test_a_streamed_answer_carries_the_headers_and_is_not_held_back(
    stand_in: ModelStandIn, add_user: Callable[[str], SavedUser]
) -> None:
    held = stand_in.answer_and_hold("one ", "two", hold_after=1)
    user = add_user("alice")

    with TestClient(create_product()) as client:
        signed_in = client.post(
            "/api/login/access-token",
            data={"username": user.username, "password": user.password},
        )
        assert signed_in.status_code == 200, signed_in.text
        assert_security_headers(signed_in)
        token = signed_in.json()["access_token"]
        started = client.post("/api/conversations", headers=bearer(token))
        assert started.status_code == 201, started.text
        conversation_id = started.json()["id"]

        with client.stream(
            "POST",
            f"/api/conversations/{conversation_id}/messages",
            json={"text": "Count to two."},
            headers=bearer(token),
        ) as response:
            assert response.status_code == 200
            assert_security_headers(response)
            lines = response.iter_lines()
            first: list[dict[str, Any]] = []
            while not first:
                first = read_messages([next(lines)])
            # The first piece came through while the stand-in still holds the
            # rest, so the headers did not hold the answer back.
            assert first == [{"type": "text", "text": "one "}]
            assert not held.finished.is_set()
            held.let_go()
            assert read_messages(lines) == [
                {"type": "text", "text": "two"},
                {"type": "end"},
            ]
