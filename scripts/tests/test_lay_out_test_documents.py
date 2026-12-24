import hashlib
import json
from pathlib import Path
from typing import Any
from zipfile import ZipFile

import pytest

from fetch_test_documents import read_list
from lay_out_test_documents import archives_of_set, main, read_sets

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent.parent

WIKI = {"wiki/first.md": "The first made-up page.", "wiki/second.md": "The second."}
TICKETS = {"tickets/one.md": "A made-up ticket."}
WIKI_BYTES = sum(len(text) for text in WIKI.values())

BASE_SET = {"name": "base", "includes": [], "add": ["wiki.zip"]}
LARGER_SET = {"name": "larger", "includes": ["base"], "add": ["tickets.zip"]}


def add_archive(
    tmp_path: Path, file_name: str, files: dict[str, str]
) -> dict[str, Any]:
    """Write an archive as if it was downloaded, and return its entry for the list."""
    archive_path = tmp_path / "downloaded" / file_name
    archive_path.parent.mkdir(exist_ok=True)
    with ZipFile(archive_path, "w") as archive:
        for name, text in files.items():
            archive.writestr(name, text)
    content = archive_path.read_bytes()
    return {
        "name": file_name,
        "path": f"https://files.example/{file_name}",
        "bytes": len(content),
        "hash": "sha256:" + hashlib.sha256(content).hexdigest(),
    }


def write_list(
    tmp_path: Path, resources: list[dict[str, Any]], sets: list[dict[str, Any]]
) -> None:
    package = {"name": "made-up", "resources": resources, "sets": sets}
    (tmp_path / "datapackage.json").write_text(json.dumps(package))


def write_two_sets(tmp_path: Path) -> None:
    resources = [
        add_archive(tmp_path, "wiki.zip", WIKI),
        add_archive(tmp_path, "tickets.zip", TICKETS),
    ]
    write_list(tmp_path, resources, [BASE_SET, LARGER_SET])


def run_command(tmp_path: Path, set_name: str, *more_arguments: str) -> int:
    return main(
        [
            set_name,
            "--list",
            str(tmp_path / "datapackage.json"),
            "--downloaded",
            str(tmp_path / "downloaded"),
            "--sets",
            str(tmp_path / "sets"),
            *more_arguments,
        ]
    )


def texts_in(folder: Path) -> dict[str, str]:
    return {
        path.relative_to(folder).as_posix(): path.read_text()
        for path in folder.rglob("*")
        if path.is_file()
    }


def make_older_folder(tmp_path: Path, set_name: str) -> dict[str, str]:
    """Put a file into the folder of a set, to see whether a run touches it."""
    folder = tmp_path / "sets" / set_name
    folder.mkdir(parents=True)
    (folder / "older.md").write_text("From an earlier run.")
    return texts_in(folder)


def test_first_set_holds_only_the_files_of_its_own_archives(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_two_sets(tmp_path)

    assert run_command(tmp_path, "base") == 0

    folder = tmp_path / "sets" / "base"
    assert texts_in(folder) == WIKI
    assert capsys.readouterr().out.splitlines() == [
        f"wiki.zip: 2 files, {WIKI_BYTES} bytes unpacked",
        f"Set base: 2 files in {folder}",
    ]


def test_set_that_includes_another_holds_the_files_of_both(tmp_path: Path) -> None:
    write_two_sets(tmp_path)

    assert run_command(tmp_path, "larger") == 0

    assert texts_in(tmp_path / "sets" / "larger") == WIKI | TICKETS


def test_second_run_gives_the_same_files(tmp_path: Path) -> None:
    write_two_sets(tmp_path)
    folder = tmp_path / "sets" / "larger"
    assert run_command(tmp_path, "larger") == 0
    after_first_run = texts_in(folder)

    assert run_command(tmp_path, "larger") == 0

    assert texts_in(folder) == after_first_run


def test_file_that_is_too_many_is_gone_after_a_run(tmp_path: Path) -> None:
    write_two_sets(tmp_path)
    make_older_folder(tmp_path, "base")
    other_folder = make_older_folder(tmp_path, "larger")

    assert run_command(tmp_path, "base") == 0

    assert texts_in(tmp_path / "sets" / "base") == WIKI
    assert texts_in(tmp_path / "sets" / "larger") == other_folder


def test_changed_archive_stops_before_the_folder_is_touched(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_two_sets(tmp_path)
    before = make_older_folder(tmp_path, "larger")
    # The last archive of the set, and one that keeps its size, so that only the
    # checksum tells the difference.
    archive_path = tmp_path / "downloaded" / "tickets.zip"
    content = archive_path.read_bytes()
    archive_path.write_bytes(content.replace(b"made-up", b"changed"))
    assert archive_path.stat().st_size == len(content)
    assert archive_path.read_bytes() != content

    assert run_command(tmp_path, "larger") == 1

    message = capsys.readouterr().err
    assert "Stopped at tickets.zip: the SHA-256 checksum is not" in message
    assert "scripts/fetch_test_documents.py" in message
    assert texts_in(tmp_path / "sets" / "larger") == before


def test_archive_of_another_size_stops_before_the_folder_is_touched(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_two_sets(tmp_path)
    before = make_older_folder(tmp_path, "base")
    archive_path = tmp_path / "downloaded" / "wiki.zip"
    archive_path.write_bytes(archive_path.read_bytes()[:-1])

    assert run_command(tmp_path, "base") == 1

    message = capsys.readouterr().err
    assert "Stopped at wiki.zip: the size is" in message
    assert "scripts/fetch_test_documents.py" in message
    assert texts_in(tmp_path / "sets" / "base") == before


@pytest.mark.parametrize("field", ["hash", "bytes"])
def test_archive_with_no_hash_or_size_in_the_list_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], field: str
) -> None:
    resource = add_archive(tmp_path, "wiki.zip", WIKI)
    del resource[field]
    write_list(tmp_path, [resource], [BASE_SET])

    assert run_command(tmp_path, "base") == 1

    assert "Stopped at wiki.zip: the list gives no" in capsys.readouterr().err
    assert not (tmp_path / "sets").exists()


def test_missing_archive_names_the_download_command(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_two_sets(tmp_path)
    before = make_older_folder(tmp_path, "larger")
    (tmp_path / "downloaded" / "tickets.zip").unlink()

    assert run_command(tmp_path, "larger") == 1

    message = capsys.readouterr().err
    assert "Stopped at tickets.zip" in message
    assert "scripts/fetch_test_documents.py" in message
    assert texts_in(tmp_path / "sets" / "larger") == before


def test_unknown_set_names_the_sets_that_exist(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_two_sets(tmp_path)

    assert run_command(tmp_path, "smaller") == 1

    message = capsys.readouterr().err
    assert 'no set "smaller"' in message
    assert "base, larger" in message
    assert not (tmp_path / "sets").exists()


def test_set_that_includes_itself_through_another_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    resource = add_archive(tmp_path, "wiki.zip", WIKI)
    sets = [
        {"name": "one", "includes": ["two"], "add": ["wiki.zip"]},
        {"name": "two", "includes": ["one"], "add": []},
    ]
    write_list(tmp_path, [resource], sets)

    assert run_command(tmp_path, "one") == 1

    assert "a set includes itself: one -> two -> one" in capsys.readouterr().err
    assert not (tmp_path / "sets").exists()


@pytest.mark.parametrize(
    ("key", "reason"), [("includes", "is no set"), ("add", "is no resource")]
)
def test_name_that_the_list_does_not_hold_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], key: str, reason: str
) -> None:
    resource = add_archive(tmp_path, "wiki.zip", WIKI)
    write_list(tmp_path, [resource], [BASE_SET | {key: ["missing"]}])

    assert run_command(tmp_path, "base") == 1

    message = capsys.readouterr().err
    assert '"missing"' in message
    assert reason in message
    assert not (tmp_path / "sets").exists()


@pytest.mark.parametrize("name", ["../outside", "..", ".", "", "Base", "a/b", "base\n"])
def test_unsafe_name_of_a_set_stops_and_touches_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    resource = add_archive(tmp_path, "wiki.zip", WIKI)
    write_list(tmp_path, [resource], [BASE_SET | {"name": name}])
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "kept.md").write_text("Not a part of any set.")
    make_older_folder(tmp_path, "older")
    before = sorted(tmp_path.rglob("*"))

    assert run_command(tmp_path, name) == 1

    assert "sets.0.name: String should match pattern" in capsys.readouterr().err
    assert sorted(tmp_path.rglob("*")) == before


@pytest.mark.parametrize("more", [{}, {"sets": []}, {"sets": {"base": BASE_SET}}])
def test_list_with_no_sets_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], more: dict[str, object]
) -> None:
    package = {"resources": [add_archive(tmp_path, "wiki.zip", WIKI)]} | more
    (tmp_path / "datapackage.json").write_text(json.dumps(package))

    assert run_command(tmp_path, "base") == 1

    assert "datapackage.json: sets: " in capsys.readouterr().err


def test_resource_with_no_name_stops_with_one_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    resource = add_archive(tmp_path, "wiki.zip", WIKI)
    del resource["name"]
    write_list(tmp_path, [resource], [BASE_SET])

    assert run_command(tmp_path, "base") == 1

    message = capsys.readouterr().err
    assert "datapackage.json: resources.0.name: " in message
    assert len(message.splitlines()) == 1
    assert not (tmp_path / "sets").exists()


def test_list_file_that_holds_no_object_stops_with_one_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "datapackage.json").write_text("[]")

    assert run_command(tmp_path, "base") == 1

    message = capsys.readouterr().err
    assert "datapackage.json: the top level: " in message
    assert len(message.splitlines()) == 1
    assert not (tmp_path / "sets").exists()


def test_two_resources_with_one_name_stop(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    resource = add_archive(tmp_path, "wiki.zip", WIKI)
    other_resource = add_archive(tmp_path, "tickets.zip", TICKETS)
    other_resource["name"] = "wiki.zip"
    write_list(tmp_path, [resource, other_resource], [BASE_SET])

    assert run_command(tmp_path, "base") == 1

    assert 'two resources have the name "wiki.zip"' in capsys.readouterr().err
    assert not (tmp_path / "sets").exists()


def test_two_sets_with_one_name_stop(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    resource = add_archive(tmp_path, "wiki.zip", WIKI)
    write_list(tmp_path, [resource], [BASE_SET, BASE_SET])

    assert run_command(tmp_path, "base") == 1

    assert 'two sets have the name "base"' in capsys.readouterr().err


@pytest.mark.parametrize("key", ["includes", "add"])
@pytest.mark.parametrize("value", [None, "wiki.zip", [1]])
def test_set_without_a_list_of_names_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], key: str, value: object
) -> None:
    resource = add_archive(tmp_path, "wiki.zip", WIKI)
    write_list(tmp_path, [resource], [BASE_SET | {key: value}])

    assert run_command(tmp_path, "base") == 1

    assert f"datapackage.json: sets.0.{key}" in capsys.readouterr().err


def test_entries_that_point_outside_stay_inside(tmp_path: Path) -> None:
    # Without protection, both entries would land in tmp_path: the first by two
    # steps up from the folder of the set, the second by its full path.
    entries = {
        "../../by_steps.md": "steps",
        str(tmp_path / "by_full_path.md"): "full path",
    }
    resource = add_archive(tmp_path, "wiki.zip", entries)
    with ZipFile(tmp_path / "downloaded" / "wiki.zip") as archive:
        assert archive.namelist() == list(entries)
    write_list(tmp_path, [resource], [BASE_SET])

    assert run_command(tmp_path, "base") == 0

    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "datapackage.json",
        "downloaded",
        "sets",
    ]
    assert [path.name for path in (tmp_path / "sets").iterdir()] == ["base"]
    texts = texts_in(tmp_path / "sets" / "base")
    assert sorted(texts.values()) == ["full path", "steps"]


def test_one_file_name_in_two_archives_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    resources = [
        add_archive(tmp_path, "wiki.zip", WIKI),
        add_archive(tmp_path, "tickets.zip", {"wiki/first.md": "Another text."}),
    ]
    write_list(tmp_path, resources, [BASE_SET, LARGER_SET])
    before = make_older_folder(tmp_path, "larger")

    assert run_command(tmp_path, "larger") == 1

    message = capsys.readouterr().err
    assert "Stopped at tickets.zip: the file 'wiki/first.md'" in message
    assert "wiki.zip" in message
    assert texts_in(tmp_path / "sets" / "larger") == before


def test_two_names_that_end_as_one_file_stop(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    entries = {"page.md": "One text.", "../page.md": "Another text."}
    resource = add_archive(tmp_path, "wiki.zip", entries)
    write_list(tmp_path, [resource], [BASE_SET])

    assert run_command(tmp_path, "base") == 1

    output = capsys.readouterr()
    assert "the folder holds 1 files, but the archives hold 2" in output.err
    assert output.out == ""


def test_archive_above_the_limit_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_two_sets(tmp_path)
    before = make_older_folder(tmp_path, "base")
    limit_below = ["--max-unpacked-bytes", str(WIKI_BYTES - 1)]

    assert run_command(tmp_path, "base", *limit_below) == 1

    message = capsys.readouterr().err
    assert f"Stopped at wiki.zip: the unpacked size is {WIKI_BYTES}" in message
    assert texts_in(tmp_path / "sets" / "base") == before


def test_archive_at_the_limit_passes(tmp_path: Path) -> None:
    write_two_sets(tmp_path)

    assert run_command(tmp_path, "base", "--max-unpacked-bytes", str(WIKI_BYTES)) == 0

    assert texts_in(tmp_path / "sets" / "base") == WIKI


def test_two_sets_that_include_a_third_give_its_archives_once(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    resources = [
        add_archive(tmp_path, "wiki.zip", WIKI),
        add_archive(tmp_path, "tickets.zip", TICKETS),
        add_archive(tmp_path, "mail.zip", {"mail/one.md": "A made-up mail."}),
    ]
    with_mail = {"name": "with-mail", "includes": ["base"], "add": ["mail.zip"]}
    everything = {"name": "all", "includes": ["larger", "with-mail"], "add": []}
    write_list(tmp_path, resources, [everything, LARGER_SET, with_mail, BASE_SET])

    assert run_command(tmp_path, "all") == 0

    lines = capsys.readouterr().out.splitlines()
    assert [line.split(":")[0] for line in lines] == [
        "wiki.zip",
        "tickets.zip",
        "mail.zip",
        "Set all",
    ]


@pytest.mark.parametrize("downloaded", ["sets/base", "sets/base/inside", "sets"])
def test_set_folder_that_overlaps_the_downloaded_files_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], downloaded: str
) -> None:
    write_two_sets(tmp_path)
    overlapping = tmp_path / downloaded
    overlapping.parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / "downloaded").rename(overlapping)
    before = sorted(tmp_path.rglob("*"))

    assert run_command(tmp_path, "base", "--downloaded", str(overlapping)) == 1

    assert "one inside the other" in capsys.readouterr().err
    assert sorted(tmp_path.rglob("*")) == before


def ignores_case(folder: Path) -> bool:
    """Say whether the file system takes a name in another case as the same one."""
    (folder / "case").mkdir()
    return (folder / "CASE").exists()


@pytest.mark.parametrize("other_spelling", ["sets/Base", "Sets/base"])
def test_downloaded_files_in_the_set_folder_in_another_case_stop(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], other_spelling: str
) -> None:
    if not ignores_case(tmp_path):
        pytest.skip("this file system does not ignore upper and lower case")
    write_two_sets(tmp_path)
    # One folder on the disk, which the two options name in two spellings.
    (tmp_path / "sets").mkdir()
    (tmp_path / "downloaded").rename(tmp_path / "sets" / "base")
    downloaded = tmp_path / other_spelling
    archive_content = (downloaded / "wiki.zip").read_bytes()
    before = sorted(tmp_path.rglob("*"))

    assert run_command(tmp_path, "base", "--downloaded", str(downloaded)) == 1

    assert "one inside the other" in capsys.readouterr().err
    assert (downloaded / "wiki.zip").read_bytes() == archive_content
    assert sorted(tmp_path.rglob("*")) == before


def test_link_in_the_place_of_the_set_folder_stops(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    write_two_sets(tmp_path)
    linked_folder = tmp_path / "elsewhere"
    linked_folder.mkdir()
    (linked_folder / "kept.md").write_text("Not a part of any set.")
    set_folder = tmp_path / "sets" / "base"
    set_folder.parent.mkdir()
    set_folder.symlink_to(linked_folder, target_is_directory=True)

    assert run_command(tmp_path, "base") == 1

    assert "the folder of the set is a link" in capsys.readouterr().err
    assert set_folder.is_symlink()
    assert texts_in(linked_folder) == {"kept.md": "Not a part of any set."}


def test_sets_of_the_list_in_the_repository() -> None:
    package = read_list(REPOSITORY_ROOT / "test_documents" / "datapackage.json")

    sets = read_sets(package)

    first = ["confluence_slice_0001.zip", "confluence_slice_0002.zip"]
    addition = ["jira_slice_0001.zip", "jira_slice_0002.zip"]
    assert list(sets) == ["first", "with-jira"]
    assert archives_of_set("first", sets) == first
    assert archives_of_set("with-jira", sets) == first + addition
    resource_names = {resource["name"] for resource in package["resources"]}
    for entry in sets.values():
        for archive_name in entry["add"]:
            assert archive_name in resource_names
            assert archive_name.endswith(".zip")
