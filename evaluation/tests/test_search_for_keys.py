# Tests of the search for the two keys. The files are made up, and no run of Inspect
# starts here. The logs are written by Inspect itself, because it packs them with
# zstd: an archive that zipfile makes would not show whether that can be read.
import getpass
import gzip
import os
import secrets
import subprocess
import warnings
from datetime import UTC, datetime
from pathlib import Path
from zipfile import ZipFile

import pytest
from conftest import PREFIXES_OF_SETTINGS
from inspect_ai.log import (
    EvalConfig,
    EvalDataset,
    EvalLog,
    EvalSample,
    EvalSpec,
    write_eval_log,
)

from runner.config import EVALUATION_FOLDER
from runner.search_for_keys import main

AGENT_VARIABLE = "POC_MODEL_API_KEY"
JUDGE_VARIABLE = "EVALUATION_JUDGE_API_KEY"

# No other number on the screen is this one.
LENGTH_OF_A_LONG_KEY = 1234

# No part of a key that is as long as this may be on the screen.
SHORTEST_PART = 6

# The number of trace files that Inspect leaves when a run of it starts.
TRACES_THAT_INSPECT_KEEPS = 10

# The command takes about two seconds. Only reached when it hangs.
COMMAND_WAIT_SECONDS = 60

COMMAND = "uv run --no-sync python -m runner.search_for_keys"


@pytest.fixture
def keys(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    keys = {name: secrets.token_urlsafe(24) for name in ("agent", "judge")}
    monkeypatch.setenv(AGENT_VARIABLE, keys["agent"])
    monkeypatch.setenv(JUDGE_VARIABLE, keys["judge"])
    return keys


@pytest.fixture
def folders(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> dict[str, Path]:
    # The settings of conftest.py name the first two. The variable moves the data
    # of Inspect, so that no test reads the traces of this computer.
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    data = tmp_path / "data" / "inspect_ai"
    folders = {
        "runs": tmp_path / "runs",
        "logs": tmp_path / "logs",
        "traces": data / "traces",
        "buffer": data / "samplebuffer",
    }
    for folder in folders.values():
        folder.mkdir(parents=True)
    return folders


def write_log(file: Path, text: str) -> None:
    log = EvalLog(
        eval=EvalSpec(
            created=datetime.now(UTC).isoformat(),
            task="made_up",
            dataset=EvalDataset(),
            model="none",
            config=EvalConfig(),
        ),
        samples=[
            EvalSample(id=name, epoch=1, input=content, target="")
            for name, content in (("first", "Nothing."), ("second", text))
        ],
    )
    write_eval_log(log, str(file))


def fill(folders: dict[str, Path], in_run: str, in_log: str, in_trace: str) -> None:
    session = folders["runs"] / "one-run" / "sessions"
    session.mkdir(parents=True)
    (session / "events.jsonl").write_text(f'{{"error": "{in_run}"}}')
    (session / ".lock").write_text("")
    write_log(folders["logs"] / "run.eval", f"The provider said {in_log}.")
    trace = gzip.compress(f"The provider said {in_trace}.".encode())
    (folders["traces"] / "trace-1.log.gz").write_bytes(trace)


def lines_with(word: str, printed: str) -> list[str]:
    return [line for line in printed.splitlines() if word in line]


def assert_shows_no_key(printed: str, keys: dict[str, str]) -> None:
    for key in keys.values():
        for start in range(len(key) - SHORTEST_PART + 1):
            assert key[start : start + SHORTEST_PART] not in printed


def test_each_kind_of_file_is_searched_for_both_keys(
    keys: dict[str, str], folders: dict[str, Path], capfd: pytest.CaptureFixture[str]
) -> None:
    agent, judge = keys["agent"], keys["judge"]
    fill(folders, f"{agent} and {agent}", judge, f"{agent} {judge}")

    assert main([]) == 1

    captured = capfd.readouterr()
    events = folders["runs"] / "one-run" / "sessions" / "events.jsonl"
    trace = folders["traces"] / "trace-1.log.gz"
    log = folders["logs"] / "run.eval"
    assert lines_with("FOUND", captured.out) == [
        f"FOUND the key of the agent, 2 times: {events}",
        # Inspect keeps the text of a question a second time, in a summary.
        *(
            f"FOUND the key of the judge, 1 times: {log}, member {member}"
            for member in (
                "samples/second_epoch_1.json",
                "_journal/summaries/1.json",
                "summaries.json",
            )
        ),
        f"FOUND the key of the agent, 1 times: {trace}",
        f"FOUND the key of the judge, 1 times: {trace}",
    ]
    assert "A key was found: YES\n" in captured.out
    assert_shows_no_key(captured.out + captured.err, keys)


@pytest.mark.usefixtures("keys")
def test_clean_files_are_all_counted_and_none_is_removed(
    folders: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    fill(folders, "no", "no", "no")
    for number in range(TRACES_THAT_INSPECT_KEEPS):
        (folders["traces"] / f"trace-more-{number}.log").write_text("no")

    assert main([]) == 0

    printed = capsys.readouterr().out
    with ZipFile(folders["logs"] / "run.eval") as archive:
        members = len(archive.infolist())
    assert members > 1
    traces = TRACES_THAT_INSPECT_KEEPS + 1
    assert lines_with("Files:", printed) == [
        f"Files: {files}. Read, with each member of a log: {parts}. In {folders[place]}"
        for place, files, parts in (
            ("runs", 2, 2),
            ("logs", 1, members),
            ("traces", traces, traces),
        )
    ]
    assert "A key was found: no\nNot read, or empty: 0\n" in printed
    assert len(list(folders["traces"].iterdir())) == traces


def test_the_command_reads_a_log_and_leaves_the_traces_alone(
    keys: dict[str, str], folders: dict[str, Path]
) -> None:
    # A process of its own, started as a person does, for two reasons. This process
    # has loaded Inspect, and with it the reader for zstd. And a process of Inspect
    # that logs anything removes old traces at its start and adds one at its end.
    fill(folders, "no", keys["judge"], "no")
    for number in range(TRACES_THAT_INSPECT_KEEPS):
        (folders["traces"] / f"trace-more-{number}.log").write_text("no")
    before = sorted(folders["traces"].iterdir())
    names = ("PATH", "HOME", "XDG_DATA_HOME")
    environment = {
        name: value
        for name, value in os.environ.items()
        if name in names or name.startswith(PREFIXES_OF_SETTINGS)
    }

    # The command is fixed in this file, never taken from input.
    finished = subprocess.run(  # noqa: S603
        COMMAND.split(),
        cwd=EVALUATION_FOLDER,
        check=False,
        env={**environment, "PYTHONPATH": "../backend"},
        capture_output=True,
        text=True,
        timeout=COMMAND_WAIT_SECONDS,
    )

    assert finished.returncode == 1, finished.stderr
    assert "member samples/second_epoch_1.json" in finished.stdout
    assert "Not read, or empty: 0\n" in finished.stdout
    assert_shows_no_key(finished.stdout + finished.stderr, keys)
    assert sorted(folders["traces"].iterdir()) == before


def damage_the_first_member(log: Path) -> str:
    with ZipFile(log) as archive:
        first = archive.infolist()[0]
    content = bytearray(log.read_bytes())
    # The packed bytes come after a head of 30 bytes and the name.
    begin = first.header_offset + 30 + len(first.filename)
    content[begin : begin + first.compress_size] = bytes(first.compress_size)
    log.write_bytes(content)
    return first.filename


def test_what_cannot_be_read_is_named_and_the_search_goes_on(
    keys: dict[str, str], folders: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    fill(folders, "no", "no", "no")
    log = folders["logs"] / "run.eval"
    member = damage_the_first_member(log)
    broken = [
        folders["logs"] / "broken.eval",
        folders["runs"] / "broken.gz",
        folders["runs"] / "link_to_nothing",
    ]
    broken[0].write_text(f"This is no archive. {keys['judge']}")
    broken[1].write_text("This is not packed.")
    broken[2].symlink_to("nothing")

    assert main([]) == 2

    printed = capsys.readouterr().out
    named = {line.split(": ", 1)[1] for line in lines_with("NOT READ", printed)}
    assert named == {*map(str, broken), f"{log}, member {member}"}
    assert "Not read, or empty: 4\n" in printed
    # The text of this error holds the first bytes of the file.
    assert "BadGzipFile" in printed
    assert "gzipped file" not in printed

    # A key in another file is still found, and that says more than the 2.
    (folders["traces"] / "trace-2.log").write_text(keys["agent"])
    assert main([]) == 1


@pytest.mark.usefixtures("keys")
@pytest.mark.parametrize("place", ["runs", "logs", "traces"])
def test_a_place_with_no_file_or_no_folder_is_not_clean(
    place: str, folders: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    fill(folders, "no", "no", "no")
    folders[place].rename(folders[place].with_name("moved"))

    assert main([]) == 2
    assert f"NOT READ (FileNotFoundError): {folders[place]}" in capsys.readouterr().out

    folders[place].mkdir()
    assert main([]) == 2
    assert (
        f"Files: 0. Read, with each member of a log: 0. In {folders[place]}"
    ) in capsys.readouterr().out


def test_a_file_in_the_buffer_of_inspect_is_searched_too(
    keys: dict[str, str], folders: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    fill(folders, "no", "no", "no")
    database = folders["buffer"] / "run.db"
    database.write_bytes(b"\x00" + keys["judge"].encode())

    assert main([]) == 1

    printed = capsys.readouterr().out
    assert "A text in a database file can be split" in printed
    assert f"FOUND the key of the judge, 1 times: {database}" in printed


@pytest.mark.usefixtures("keys", "folders")
@pytest.mark.parametrize("empty", ["", " \n"])
def test_an_empty_key_is_refused(
    empty: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv(JUDGE_VARIABLE, empty)

    with pytest.raises(SystemExit) as stop:
        main([])

    assert stop.value.code == 2
    captured = capsys.readouterr()
    assert "the key of the judge is empty" in captured.err
    assert "Files:" not in captured.out


def test_a_key_that_is_not_set_is_asked_for(
    keys: dict[str, str],
    folders: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    fill(folders, "no", keys["judge"], "no")
    monkeypatch.delenv(JUDGE_VARIABLE)
    asked = []

    def typed(prompt: str) -> str:
        asked.append(prompt)
        # A paste can bring a space and the end of a line.
        return f" {keys['judge']}\r\n"

    monkeypatch.setattr(getpass, "getpass", typed)

    assert main([]) == 1

    assert asked == ["Type the key of the judge: "]
    printed = capsys.readouterr().out
    assert "FOUND the key of the judge, 1 times" in printed
    assert_shows_no_key(printed, keys)


@pytest.mark.usefixtures("keys", "folders")
def test_a_key_is_not_asked_for_where_the_screen_would_show_it(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv(JUDGE_VARIABLE)

    def cannot_hide(prompt: str) -> str:
        # What getpass does when it cannot stop the screen from showing the text.
        warnings.warn("Can not control echo.", getpass.GetPassWarning, stacklevel=2)
        return "typed for all to see"

    monkeypatch.setattr(getpass, "getpass", cannot_hide)

    with pytest.raises(SystemExit) as stop:
        main([])

    assert stop.value.code == 2
    assert "would show the key of the judge" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("only", "left_out", "variable"),
    [("judge", "agent", AGENT_VARIABLE), ("agent", "judge", JUDGE_VARIABLE)],
)
def test_a_search_for_one_key_says_which_one_it_leaves_out(
    only: str,
    left_out: str,
    variable: str,
    keys: dict[str, str],
    folders: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    fill(folders, keys[left_out], "no", "no")
    monkeypatch.delenv(variable)

    assert main(["--only", only]) == 0

    assert f"NOT searched for: the key of the {left_out}\n" in capsys.readouterr().out


@pytest.mark.parametrize("name", [".inspect_tmp_ab12.writing", "copy.of_a_log"])
def test_a_log_with_another_ending_is_opened_too(
    name: str,
    keys: dict[str, str],
    folders: dict[str, Path],
    capsys: pytest.CaptureFixture[str],
) -> None:
    fill(folders, "no", keys["judge"], "no")
    log = folders["logs"] / name
    (folders["logs"] / "run.eval").rename(log)

    assert main([]) == 1

    assert f"times: {log}, member samples/second" in capsys.readouterr().out


@pytest.mark.usefixtures("keys")
def test_a_log_that_was_written_by_half_or_is_empty_is_not_clean(
    folders: dict[str, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    fill(folders, "no", "no", "no")
    half = folders["logs"] / ".inspect_tmp_ab12.writing"
    whole = (folders["logs"] / "run.eval").read_bytes()
    half.write_bytes(whole[: len(whole) // 2])
    empty = folders["logs"] / "empty.eval"
    ZipFile(empty, "w").close()

    assert main([]) == 2

    assert set(lines_with("NOT READ", capsys.readouterr().out)) == {
        f"NOT READ (BadZipFile): {half}",
        f"NOT READ (BadZipFile): {empty}",
    }


@pytest.mark.usefixtures("keys", "folders")
def test_a_search_that_breaks_off_does_not_end_as_found(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("EVALUATION_JUDGE_MAX_RETRIES", "a wrong value")

    assert main([]) == 2

    captured = capsys.readouterr()
    assert captured.err == "The search did NOT finish: ValidationError\n"
    assert captured.out == ""


def test_the_length_of_a_key_is_not_on_the_screen(
    folders: dict[str, Path],
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    key = secrets.token_hex(LENGTH_OF_A_LONG_KEY // 2)
    monkeypatch.setenv(AGENT_VARIABLE, key)
    monkeypatch.setenv(JUDGE_VARIABLE, key)
    fill(folders, key, key, key)

    assert main([]) == 1

    # pytest puts a number of its own into the name of the folder.
    printed = capsys.readouterr().out.replace(str(tmp_path), "")
    assert str(LENGTH_OF_A_LONG_KEY) not in printed
