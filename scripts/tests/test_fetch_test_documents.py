import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile

import pytest
from pytest_httpserver import HTTPServer

from fetch_test_documents import main

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent.parent
WRONG_HASH = "sha256:" + "0" * 64

QUESTIONS = b'{"question": "made up"}\n'
PAGES = {"wiki/first.md": "The first made-up page.", "second.md": "The second one."}
PAGES_BYTES = sum(len(text) for text in PAGES.values())


def make_archive(folder: Path, entries: dict[str, str]) -> bytes:
    archive_path = folder / "made_up_archive.zip"
    with ZipFile(archive_path, "w") as archive:
        for name, text in entries.items():
            archive.writestr(name, text)
    return archive_path.read_bytes()


def serve(server: HTTPServer, file_name: str, content: bytes) -> dict[str, object]:
    """Serve one file, and return its entry for the list, with the right values."""
    server.expect_request(f"/{file_name}").respond_with_data(content)
    return {
        "name": file_name,
        "path": server.url_for(f"/{file_name}"),
        "bytes": len(content),
        "hash": "sha256:" + hashlib.sha256(content).hexdigest(),
    }


def run_command(
    tmp_path: Path, resources: list[dict[str, object]], *more_arguments: str
) -> int:
    list_path = tmp_path / "datapackage.json"
    list_path.write_text(json.dumps({"name": "made-up", "resources": resources}))
    target = tmp_path / "downloaded"
    return main(["--list", str(list_path), "--target", str(target), *more_arguments])


def requested_paths(server: HTTPServer) -> list[str]:
    return [request.path for request, _ in server.log]


def unpacked_texts(folder: Path) -> dict[str, str]:
    return {
        path.relative_to(folder).as_posix(): path.read_text()
        for path in folder.rglob("*")
        if path.is_file()
    }


def test_first_run_downloads_and_unpacks(
    tmp_path: Path, httpserver_ipv4: HTTPServer, capsys: pytest.CaptureFixture[str]
) -> None:
    resources = [
        serve(httpserver_ipv4, "questions.jsonl", QUESTIONS),
        serve(httpserver_ipv4, "pages.zip", make_archive(tmp_path, PAGES)),
    ]

    assert run_command(tmp_path, resources) == 0

    target = tmp_path / "downloaded"
    assert (target / "questions.jsonl").read_bytes() == QUESTIONS
    for name, text in PAGES.items():
        assert (target / "pages.zip.unzip" / name).read_text() == text
    assert capsys.readouterr().out.splitlines() == [
        "questions.jsonl: downloaded",
        f"pages.zip: downloaded, {PAGES_BYTES} bytes unpacked, 2 entries",
    ]


def test_second_run_sends_no_request(
    tmp_path: Path, httpserver_ipv4: HTTPServer, capsys: pytest.CaptureFixture[str]
) -> None:
    resources = [
        serve(httpserver_ipv4, "questions.jsonl", QUESTIONS),
        serve(httpserver_ipv4, "pages.zip", make_archive(tmp_path, PAGES)),
    ]
    assert run_command(tmp_path, resources) == 0
    # Shows that the log records requests, so that an empty log means something.
    assert requested_paths(httpserver_ipv4) == ["/questions.jsonl", "/pages.zip"]
    httpserver_ipv4.clear_log()
    capsys.readouterr()

    assert run_command(tmp_path, resources) == 0

    assert requested_paths(httpserver_ipv4) == []
    assert capsys.readouterr().out.splitlines() == [
        "questions.jsonl: already there",
        f"pages.zip: already there, {PAGES_BYTES} bytes unpacked, 2 entries",
    ]


def test_newer_archive_replaces_everything_from_the_older_one(
    tmp_path: Path, httpserver_ipv4: HTTPServer
) -> None:
    older = serve(httpserver_ipv4, "pages.zip", make_archive(tmp_path, PAGES))
    assert run_command(tmp_path, [older]) == 0
    httpserver_ipv4.clear_all_handlers()
    newer_pages = {"second.md": "The second one, written again."}
    newer = serve(httpserver_ipv4, "pages.zip", make_archive(tmp_path, newer_pages))

    assert run_command(tmp_path, [newer]) == 0

    assert unpacked_texts(tmp_path / "downloaded" / "pages.zip.unzip") == newer_pages


def test_run_after_a_stop_unpacks_the_newer_archive(
    tmp_path: Path, httpserver_ipv4: HTTPServer
) -> None:
    older = serve(httpserver_ipv4, "pages.zip", make_archive(tmp_path, PAGES))
    assert run_command(tmp_path, [older]) == 0
    httpserver_ipv4.clear_all_handlers()
    # The same names as before, so that only the texts tell the two apart.
    newer_pages = {name: text + " Written again." for name, text in PAGES.items()}
    newer = serve(httpserver_ipv4, "pages.zip", make_archive(tmp_path, newer_pages))
    assert run_command(tmp_path, [newer], "--max-unpacked-bytes", "1") != 0

    assert run_command(tmp_path, [newer]) == 0

    assert unpacked_texts(tmp_path / "downloaded" / "pages.zip.unzip") == newer_pages


def test_next_run_restores_a_damaged_unpacked_file(
    tmp_path: Path, httpserver_ipv4: HTTPServer
) -> None:
    resource = serve(httpserver_ipv4, "pages.zip", make_archive(tmp_path, PAGES))
    assert run_command(tmp_path, [resource]) == 0
    unpacked_folder = tmp_path / "downloaded" / "pages.zip.unzip"
    (unpacked_folder / "second.md").write_text("")

    assert run_command(tmp_path, [resource]) == 0

    assert unpacked_texts(unpacked_folder) == PAGES


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("hash", None),
        # The right MD5 checksum, so that only the kind of the hash is wrong.
        ("hash", "md5:" + hashlib.md5(QUESTIONS, usedforsecurity=False).hexdigest()),
        ("bytes", str(len(QUESTIONS))),
    ],
)
def test_entry_without_a_usable_hash_or_size_stops_before_any_request(
    tmp_path: Path,
    httpserver_ipv4: HTTPServer,
    capsys: pytest.CaptureFixture[str],
    field: str,
    value: str | None,
) -> None:
    resource = serve(httpserver_ipv4, "questions.jsonl", QUESTIONS)
    resource[field] = value

    assert run_command(tmp_path, [resource]) != 0

    assert "Stopped at questions.jsonl: the list gives no" in capsys.readouterr().err
    assert requested_paths(httpserver_ipv4) == []


def test_wrong_checksum_stops_the_command(
    tmp_path: Path, httpserver_ipv4: HTTPServer, capsys: pytest.CaptureFixture[str]
) -> None:
    wrong = serve(httpserver_ipv4, "pages.zip", make_archive(tmp_path, PAGES))
    wrong["hash"] = WRONG_HASH
    later = serve(httpserver_ipv4, "questions.jsonl", QUESTIONS)

    assert run_command(tmp_path, [wrong, later]) != 0

    assert "pages.zip" in capsys.readouterr().err
    assert list((tmp_path / "downloaded").iterdir()) == []
    assert requested_paths(httpserver_ipv4) == ["/pages.zip"]


@pytest.mark.parametrize("file_name", ["questions.jsonl", "pages.zip"])
def test_wrong_size_stops_the_command_and_nothing_is_unpacked(
    tmp_path: Path,
    httpserver_ipv4: HTTPServer,
    capsys: pytest.CaptureFixture[str],
    file_name: str,
) -> None:
    content = make_archive(tmp_path, PAGES)
    wrong = serve(httpserver_ipv4, file_name, content)
    wrong["bytes"] = len(content) + 1
    later = serve(httpserver_ipv4, "later.jsonl", QUESTIONS)

    assert run_command(tmp_path, [wrong, later]) != 0

    assert f"Stopped at {file_name}: the size is" in capsys.readouterr().err
    assert not (tmp_path / "downloaded" / f"{file_name}.unzip").exists()
    assert requested_paths(httpserver_ipv4) == [f"/{file_name}"]


def test_archive_above_the_limit_is_not_unpacked(
    tmp_path: Path, httpserver_ipv4: HTTPServer, capsys: pytest.CaptureFixture[str]
) -> None:
    archive = serve(httpserver_ipv4, "pages.zip", make_archive(tmp_path, PAGES))
    later = serve(httpserver_ipv4, "later.jsonl", QUESTIONS)
    unpacked_folder = tmp_path / "downloaded" / "pages.zip.unzip"
    limit_below = ["--max-unpacked-bytes", str(PAGES_BYTES - 1)]

    assert run_command(tmp_path, [archive, later], *limit_below) != 0

    message = capsys.readouterr().err
    assert f"Stopped at pages.zip: the unpacked size is {PAGES_BYTES}" in message
    assert not unpacked_folder.exists()
    assert requested_paths(httpserver_ipv4) == ["/pages.zip"]

    assert run_command(tmp_path, [archive, later]) == 0
    assert unpacked_folder.is_dir()


def test_archive_at_the_limit_is_unpacked(
    tmp_path: Path, httpserver_ipv4: HTTPServer
) -> None:
    archive = serve(httpserver_ipv4, "pages.zip", make_archive(tmp_path, PAGES))

    limit = ["--max-unpacked-bytes", str(PAGES_BYTES)]
    assert run_command(tmp_path, [archive], *limit) == 0

    assert (tmp_path / "downloaded" / "pages.zip.unzip" / "second.md").is_file()


def test_entries_that_point_outside_stay_inside(
    tmp_path: Path, httpserver_ipv4: HTTPServer
) -> None:
    # Without protection, both entries would land in tmp_path, next to the
    # target folder: the first by two steps up, the second by its full path.
    entries = {
        "../../by_steps.md": "steps",
        str(tmp_path / "by_full_path.md"): "full path",
    }
    content = make_archive(tmp_path, entries)
    with ZipFile(tmp_path / "made_up_archive.zip") as archive:
        assert archive.namelist() == list(entries)
    resource = serve(httpserver_ipv4, "pages.zip", content)

    assert run_command(tmp_path, [resource]) == 0

    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "datapackage.json",
        "downloaded",
        "made_up_archive.zip",
    ]
    target = tmp_path / "downloaded"
    assert sorted(path.name for path in target.iterdir()) == [
        "pages.zip",
        "pages.zip.unzip",
    ]
    unpacked = [path for path in target.rglob("*.md") if path.is_file()]
    assert sorted(path.read_text() for path in unpacked) == ["full path", "steps"]


def test_failed_download_stops_the_command_and_names_the_file(
    tmp_path: Path, httpserver_ipv4: HTTPServer, capsys: pytest.CaptureFixture[str]
) -> None:
    resource = serve(httpserver_ipv4, "questions.jsonl", QUESTIONS)
    httpserver_ipv4.clear_all_handlers()
    httpserver_ipv4.expect_request("/questions.jsonl").respond_with_data(status=404)

    assert run_command(tmp_path, [resource]) != 0

    assert "Stopped at questions.jsonl: 404" in capsys.readouterr().err


def test_archive_that_cannot_be_read_stops_the_command_and_names_the_file(
    tmp_path: Path, httpserver_ipv4: HTTPServer, capsys: pytest.CaptureFixture[str]
) -> None:
    resource = serve(httpserver_ipv4, "pages.zip", b"not an archive")

    assert run_command(tmp_path, [resource]) != 0

    assert "Stopped at pages.zip: " in capsys.readouterr().err


def test_list_in_the_repository_is_well_formed() -> None:
    list_path = REPOSITORY_ROOT / "test_documents" / "datapackage.json"
    resources = json.loads(list_path.read_text(encoding="utf-8"))["resources"]

    assert resources
    for resource in resources:
        assert resource["name"]
        assert resource["bytes"] > 0
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", resource["hash"])
        assert resource["path"].startswith("https://")
        assert resource["path"].rsplit("/", 1)[-1] == resource["name"]
    names = [resource["name"] for resource in resources]
    assert len(set(names)) == len(names)
