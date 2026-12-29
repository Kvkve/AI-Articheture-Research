# Tests of the command that starts the paid runs in their order. No command of the
# project starts here: the tests give it a stand-in for "start a process", and one
# for the time of the waits. Only the small log is a real one. Inspect writes it,
# with two judges that are "mockllm".
import os
import re
import secrets
import signal
import subprocess
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal, Self

import pytest
from inspect_ai.log import (
    EvalConfig,
    EvalDataset,
    EvalLog,
    EvalResults,
    EvalSpec,
    write_eval_log,
)
from test_scorers import ALIGNED, NO_VERDICT, PlannedJudge, question, score_all

from runner import run_in_order, search_for_keys
from runner.config import EvaluationSettings
from runner.run_in_order import main
from runner.scorers import completeness, correctness, not_attempted

AGENT_VARIABLE = "POC_MODEL_API_KEY"
JUDGE_VARIABLE = "EVALUATION_JUDGE_API_KEY"

FIRST_JUDGE = "mockllm/first"
SECOND_JUDGE = "mockllm/second"

VALUES = [
    *("--first-question", "qst_7", "--number", "5"),
    *("--second-judge", SECOND_JUDGE, "--scorings", "3", "--repeats", "4"),
]
NUMBER_OF_STARTS = 11

SEARCH = "search_for_keys"
PAID = ("run_questions", "score_again", "run_controls")

SMALL_LOG = "2026-01-01T00-00-01-00-00_answer-questions_log1.eval"
RUN_LOG = "2026-01-01T00-00-03-00-00_answer-questions_log3.eval"
CONTROLS_LOG = "2026-01-01T00-00-05-00-00_controls_log5.eval"
SECOND_CONTROLS_LOG = "2026-01-01T00-00-06-00-00_controls_log6.eval"
REPEATED_LOG = "2026-01-01T00-00-11-00-00_answer-questions_log11.eval"
LOGS = {
    1: SMALL_LOG,
    3: RUN_LOG,
    5: CONTROLS_LOG,
    6: SECOND_CONTROLS_LOG,
    11: REPEATED_LOG,
}

# The task and the number of questions, by VALUES.
WHAT_A_LOG_HOLDS = {
    1: ("answer_questions", 1),
    3: ("answer_questions", 5),
    5: ("controls", 207),
}


@dataclass
class Planned:
    """What a process of the stand-in does."""

    exit_code: int = 0
    lines: list[str] = field(default_factory=lambda: ["A line of the process."])
    logs: list[str] | None = None
    # The signal that comes while the process runs.
    stop_signal: signal.Signals | None = None


class PlannedProcess:
    # It has no way to be killed, so a command that tries it fails.
    def __init__(self, planned: Planned, ended: list[bool]) -> None:
        self._planned = planned
        self._ended = ended
        self.signals: list[int] = []
        self.stdout = self._print()

    def _print(self) -> Iterator[str]:
        for number, line in enumerate(self._planned.lines):
            if number == 0 and self._planned.stop_signal is not None:
                # To this command. The terminal sends Ctrl-C to both.
                signal.raise_signal(self._planned.stop_signal)
            yield f"{line}\n"

    def send_signal(self, number: int) -> None:
        self.signals.append(number)

    def wait(self) -> int:
        self._ended.append(True)
        return self._planned.exit_code

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *error: object) -> None:
        return None


class Processes:
    """The stand-in for "start a process". It writes the logs that a run writes."""

    def __init__(self, folder: Path, small_log: Path, first_start: int = 1) -> None:
        self.folder = folder
        self._small_log = small_log
        self._paid_start = first_start - 1
        self.lines: list[list[str]] = []
        self.options: list[dict[str, Any]] = []
        self.ended: list[bool] = []
        self.made: list[PlannedProcess] = []
        self.paid: dict[int, Planned] = {}
        self.searches: list[Planned] = []
        self.others: dict[str, Planned] = {}

    def __call__(self, line: list[str], **options: Any) -> Any:
        # One at a time: the process before this one has ended.
        assert len(self.ended) == len(self.lines)
        self.lines.append(line)
        self.options.append(options)
        command = line[2].removeprefix("runner.")
        if command == SEARCH:
            planned = self.searches.pop(0) if self.searches else Planned()
        elif command in PAID:
            self._paid_start += 1
            planned = self.paid.get(self._paid_start, Planned())
            self._write_logs(planned)
        else:
            planned = self.others.get(command, Planned())
        self.made.append(PlannedProcess(planned, self.ended))
        return self.made[-1]

    def _write_logs(self, planned: Planned) -> None:
        names = planned.logs
        if names is None:
            names = [LOGS[self._paid_start]] if self._paid_start in LOGS else []
        self.folder.mkdir(exist_ok=True)
        for name in names:
            content = self._small_log.read_bytes() if name == SMALL_LOG else b""
            (self.folder / name).write_bytes(content)

    def started(self) -> list[list[str]]:
        # Without the path of Python and "-m", and without "runner.".
        return [[line[2].removeprefix("runner."), *line[3:]] for line in self.lines]

    def started_paid(self) -> list[list[str]]:
        return [line for line in self.started() if line[0] in PAID]


class MainAgent:
    """The stand-in for the time of a wait. It makes the planned file in it."""

    def __init__(self, runs: Path) -> None:
        self._runs = runs
        self.answers: list[Callable[[Path, str], None]] = []
        self.waited: list[float] = []

    def __call__(self, seconds: float) -> None:
        self.waited.append(seconds)
        assert len(self.waited) < 100, "The command waits for ever."
        [output] = self._runs.rglob("output.txt")
        text = output.read_text(encoding="utf-8")
        answer = self.answers.pop(0) if self.answers else go_on
        answer(output, text)


def file_of(word: str, text: str) -> Path:
    # The path of the last wait, as the command printed it.
    return Path(re.findall(rf"^To {word}: (.*)$", text, re.MULTILINE)[-1])


def go_on(output: Path, text: str) -> None:
    file_of("go on", text).write_text("The cost is as expected.\n", encoding="utf-8")


def stop(output: Path, text: str) -> None:
    file_of("stop", text).write_text("The cost is too high.\n", encoding="utf-8")


def do_nothing(output: Path, text: str) -> None:
    return None


@pytest.fixture
def keys(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    keys = {
        name: secrets.token_urlsafe(24) for name in (AGENT_VARIABLE, JUDGE_VARIABLE)
    }
    for name, key in keys.items():
        monkeypatch.setenv(name, key)
    monkeypatch.setenv("EVALUATION_JUDGE_MODEL_NAME", FIRST_JUDGE)
    return keys


@pytest.fixture(scope="module")
def small_log(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Path]:
    # Written once, because each one takes a moment. This runs before the fixture of
    # conftest.py that keeps Inspect from loading a file ".env".
    with pytest.MonkeyPatch.context() as environment:
        environment.setenv("PYTHON_DOTENV_DISABLED", "1")
        yield write_small_log(tmp_path_factory.mktemp("small_log"))


def write_small_log(tmp_path: Path, second_reply: str | None = ALIGNED) -> Path:
    replies = {"first": ALIGNED}
    if second_reply is not None:
        replies["second"] = second_reply
    judges = [
        PlannedJudge({'"aligned"': reply, "": "yes"}, name).model
        for name, reply in replies.items()
    ]
    log = score_all(
        tmp_path / "made_up_logs",
        [
            scorer(judge)
            for judge in judges
            for scorer in (correctness, completeness, not_attempted)
        ],
        question("a", answer_facts=["Maple is a tree."]),
    )
    # As a run names its task. The arguments that name a log are checked for it.
    log.eval.task = "answer_questions"
    write_eval_log(log)
    return Path(log.location)


def write_header(
    file: Path,
    task: str,
    samples: int,
    repeats: int = 1,
    status: Literal["success", "cancelled", "error"] = "success",
) -> None:
    # A log with no questions in it, only with what it says about them.
    log = EvalLog(
        status=status,
        eval=EvalSpec(
            created=datetime.now(UTC).isoformat(),
            task=task,
            dataset=EvalDataset(),
            model="none",
            config=EvalConfig(epochs=repeats),
        ),
        results=EvalResults(
            total_samples=samples * repeats, completed_samples=samples * repeats
        ),
    )
    write_eval_log(log, str(file))


@pytest.fixture
def logs(tmp_path: Path) -> Path:
    # As the settings of conftest.py name it.
    return tmp_path / "logs"


@pytest.fixture
def runs(tmp_path: Path) -> Path:
    return tmp_path / "runs"


@pytest.fixture
def processes(keys: dict[str, str], logs: Path, small_log: Path) -> Processes:
    return Processes(logs, small_log)


@pytest.fixture
def main_agent(runs: Path) -> MainAgent:
    return MainAgent(runs)


def paid_lines(logs: Path) -> list[list[str]]:
    second = ["--judge", SECOND_JUDGE]
    run_log = str(logs / RUN_LOG)
    return [
        ["run_questions", "--ids", "qst_7"],
        ["score_again", str(logs / SMALL_LOG), *second],
        ["run_questions", "--number", "5"],
        ["score_again", run_log, *second],
        ["run_controls"],
        ["run_controls", *second],
        ["score_again", run_log],
        ["score_again", run_log, *second],
        ["score_again", run_log],
        ["score_again", run_log, *second],
        ["run_questions", "--number", "5", "--repeats", "4"],
    ]


def lines_after(logs: Path) -> dict[int, list[list[str]]]:
    # What follows a paid start and its search.
    return {
        2: [["show_tables", str(logs / SMALL_LOG)]],
        3: [["show_run", str(logs / RUN_LOG)]],
        6: [
            ["show_tables", str(logs / CONTROLS_LOG)],
            ["show_tables", str(logs / SECOND_CONTROLS_LOG)],
        ],
    }


def lines_from(first_start: int, logs: Path) -> list[list[str]]:
    lines = []
    for number, paid in enumerate(paid_lines(logs), start=1):
        if number >= first_start:
            lines += [paid, [SEARCH], *lines_after(logs).get(number, [])]
    return lines


def logs_before(first_start: int, logs: Path) -> list[str]:
    logs.mkdir(exist_ok=True)
    arguments = []
    for number in (1, 3, 5):
        if number < first_start:
            log = logs / LOGS[number]
            write_header(log, *WHAT_A_LOG_HOLDS[number])
            arguments += [f"--log-of-start-{number}", str(log)]
    return arguments


def output_of(runs: Path) -> str:
    [file] = runs.rglob("output.txt")
    return file.read_text(encoding="utf-8")


def test_a_day_with_no_stop_starts_everything_once_and_in_order(
    processes: Processes, main_agent: MainAgent, logs: Path
) -> None:
    assert main(VALUES, processes, main_agent) == 0

    assert processes.started() == lines_from(1, logs)
    assert len(processes.started_paid()) == NUMBER_OF_STARTS
    assert len(main_agent.waited) == 2


def test_the_number_of_scorings_says_how_many_starts_there_are(
    processes: Processes, main_agent: MainAgent, logs: Path
) -> None:
    values = [*VALUES]
    values[values.index("--scorings") + 1] = "1"
    processes.paid[7] = Planned(logs=[REPEATED_LOG])

    assert main(values, processes, main_agent) == 0

    paid = paid_lines(logs)
    assert processes.started_paid() == [*paid[:6], paid[-1]]


def test_each_process_gets_the_environment_of_the_shell_and_no_key_in_its_line(
    processes: Processes,
    main_agent: MainAgent,
    keys: dict[str, str],
    runs: Path,
    capfd: pytest.CaptureFixture[str],
) -> None:
    assert main(VALUES, processes, main_agent) == 0

    printed = capfd.readouterr()
    for options in processes.options:
        # With no "env", a process inherits all variables of this one.
        assert "env" not in options
        assert options["stdout"] == subprocess.PIPE
        assert options["stderr"] == subprocess.STDOUT
        # Nobody is there to answer a question.
        assert options["stdin"] == subprocess.DEVNULL
        # One strange character must not end a paid run.
        assert (options["encoding"], options["errors"]) == ("utf-8", "replace")
    everything = [printed.out, printed.err, *map(str, processes.lines)]
    everything += [f.read_text(encoding="utf-8") for f in runs.rglob("*.txt")]
    for key in keys.values():
        assert not [text for text in everything if key in text]


@pytest.mark.parametrize("value", [None, "", "  "])
@pytest.mark.parametrize("name", [AGENT_VARIABLE, JUDGE_VARIABLE])
def test_a_missing_key_is_named_and_nothing_starts(
    name: str,
    value: str | None,
    processes: Processes,
    main_agent: MainAgent,
    keys: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    if value is None:
        monkeypatch.delenv(name)
    else:
        monkeypatch.setenv(name, value)

    assert main(VALUES, processes, main_agent) == 1

    assert processes.lines == []
    [other] = {AGENT_VARIABLE, JUDGE_VARIABLE} - {name}
    printed = capsys.readouterr().err
    assert name in printed
    assert other not in printed
    assert keys[other] not in printed


@pytest.mark.parametrize("number", range(1, NUMBER_OF_STARTS + 1))
def test_a_start_that_fails_is_searched_and_nothing_starts_after_it(
    number: int,
    processes: Processes,
    main_agent: MainAgent,
    logs: Path,
    runs: Path,
) -> None:
    processes.paid[number] = Planned(exit_code=3)

    assert main(VALUES, processes, main_agent) == 1

    assert processes.started_paid() == paid_lines(logs)[:number]
    assert processes.started()[-2:] == [paid_lines(logs)[number - 1], [SEARCH]]
    [stopped] = re.findall("^STOPPED: .*$", output_of(runs), re.MULTILINE)
    assert f"Start {number} of 11 ended with the exit code 3." in stopped


@pytest.mark.parametrize("command", ["show_tables", "show_run"])
def test_a_table_that_fails_stops_the_day(
    command: str, processes: Processes, main_agent: MainAgent, runs: Path
) -> None:
    processes.others[command] = Planned(exit_code=1)

    assert main(VALUES, processes, main_agent) == 1

    assert processes.started()[-1][0] == command
    assert f"STOPPED: runner.{command} ended with the exit code 1" in output_of(runs)


CLEAN = Planned(0, ["A key was found: no"])
FOUND = "FOUND the key of the agent, 1 times: a file"


@pytest.mark.parametrize(
    ("searches", "goes_on"),
    [
        ([Planned(1, [FOUND])], False),
        ([Planned(2, ["Files: 1.", FOUND, "Not read, or empty: 1"])], False),
        ([Planned(2, ["NOT READ (OSError): FOUND"]), CLEAN], True),
        ([Planned(2, ["Not read"]), Planned(2, ["Not read"])], False),
        ([Planned(2, ["Not read"]), Planned(1, [FOUND])], False),
        ([Planned(-9, [])], False),
    ],
    ids=["found", "2 and found", "2 then 0", "2 then 2", "2 then 1", "killed"],
)
def test_the_rule_of_the_search(
    searches: list[Planned],
    goes_on: bool,
    processes: Processes,
    main_agent: MainAgent,
    runs: Path,
) -> None:
    planned = len(searches)
    processes.searches = [*searches]

    assert main(VALUES, processes, main_agent) == (0 if goes_on else 1)

    commands = [line[0] for line in processes.started()]
    assert commands[: planned + 1] == ["run_questions", *[SEARCH] * planned]
    if goes_on:
        assert commands[planned + 1] == "score_again"
        assert commands.count(SEARCH) == NUMBER_OF_STARTS + 1
    else:
        assert len(commands) == planned + 1
        assert "STOPPED: The search for the keys" in output_of(runs)


def test_a_failed_start_and_a_found_key_are_both_named(
    processes: Processes, main_agent: MainAgent, runs: Path
) -> None:
    processes.paid[1] = Planned(exit_code=1)
    processes.searches = [Planned(1, [FOUND])]

    assert main(VALUES, processes, main_agent) == 1

    [stopped] = re.findall("^STOPPED: .*$", output_of(runs), re.MULTILINE)
    assert "Start 1 of 11 ended with the exit code 1." in stopped
    assert "The search for the keys" in stopped


@pytest.mark.parametrize("number", LOGS)
@pytest.mark.parametrize("how_many", [0, 2])
def test_a_run_must_leave_one_new_log(
    number: int, how_many: int, processes: Processes, main_agent: MainAgent, runs: Path
) -> None:
    names = [LOGS[number], LOGS[number].replace("log", "other")]
    processes.paid[number] = Planned(logs=names[:how_many])

    assert main(VALUES, processes, main_agent) == 1

    assert len(processes.started_paid()) == number
    assert f"Start {number} of 11 left {how_many} new logs" in output_of(runs)


def test_a_log_of_an_earlier_day_is_not_taken(
    processes: Processes, main_agent: MainAgent, logs: Path
) -> None:
    logs.mkdir()
    (logs / "2027-01-01T00-00-00-00-00_answer-questions_newer.eval").touch()

    assert main(VALUES, processes, main_agent) == 0

    assert processes.started() == lines_from(1, logs)


@pytest.mark.parametrize("second_reply", [NO_VERDICT, None])
def test_a_missing_verdict_in_the_small_log_stops_the_day(
    second_reply: str | None,
    tmp_path: Path,
    keys: dict[str, str],
    logs: Path,
    main_agent: MainAgent,
    runs: Path,
) -> None:
    # With None, the log has no scoring by the second judge at all.
    processes = Processes(logs, write_small_log(tmp_path, second_reply))

    assert main(VALUES, processes, main_agent) == 1

    assert processes.started()[-1] == ["show_tables", str(logs / SMALL_LOG)]
    assert len(processes.started_paid()) == 2
    text = output_of(runs)
    assert "STOPPED: The small log lacks a verdict" in text
    assert "with no verdict" in text
    assert re.search(rf"correctness +{FIRST_JUDGE} +1 +1 +0", text)
    if second_reply is not None:
        assert re.search(rf"correctness +{SECOND_JUDGE} +1 +0 +1", text)


def test_a_wait_starts_nothing_until_the_file_is_there(
    processes: Processes,
    main_agent: MainAgent,
    logs: Path,
    runs: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("EVALUATION_WAIT_LOOK_SECONDS", "7.5")
    seen = []

    def look(output: Path, text: str) -> None:
        seen.append(len(processes.lines))
        assert file_of("go on", text).parent == file_of("stop", text).parent

    main_agent.answers = [look, look, go_on, look, go_on]

    assert main(VALUES, processes, main_agent) == 0

    # Three paid starts and what follows them, then the next three.
    assert seen == [8, 8, 16]
    assert main_agent.waited == [7.5] * 5
    text = output_of(runs)
    names = [Path(p).name for p in re.findall("^To .*?: (.*)$", text, re.MULTILINE)]
    assert [RUN_LOG in name for name in names] == [True, True, False, False]
    assert [SECOND_CONTROLS_LOG in name for name in names] == [False, False, True, True]
    assert len(set(names)) == 4
    assert text.count("The cost is as expected.") == 2


@pytest.mark.parametrize("wait", [1, 2])
def test_the_second_file_of_a_wait_stops_the_day(
    wait: int, processes: Processes, main_agent: MainAgent, runs: Path
) -> None:
    main_agent.answers = [stop] if wait == 1 else [go_on, stop]

    assert main(VALUES, processes, main_agent) == 1

    assert len(processes.started_paid()) == wait * 3
    [stopped] = re.findall("^STOPPED: .*$", output_of(runs), re.MULTILINE)
    assert "The cost is too high." in stopped


def test_an_empty_file_does_not_go_on_but_it_stops(
    processes: Processes, main_agent: MainAgent
) -> None:
    def go_on_with_no_text(output: Path, text: str) -> None:
        file_of("go on", text).write_text(" \n", encoding="utf-8")

    def stop_with_no_text(output: Path, text: str) -> None:
        file_of("stop", text).touch()

    main_agent.answers = [go_on_with_no_text, do_nothing, stop_with_no_text]

    assert main(VALUES, processes, main_agent) == 1

    assert len(main_agent.waited) == 3
    assert len(processes.started_paid()) == 3


def test_the_file_that_stops_wins_when_both_are_there(
    processes: Processes, main_agent: MainAgent
) -> None:
    def make_both(output: Path, text: str) -> None:
        go_on(output, text)
        stop(output, text)

    main_agent.answers = [make_both]

    assert main(VALUES, processes, main_agent) == 1

    assert len(processes.started_paid()) == 3


@pytest.mark.parametrize("first_start", range(1, NUMBER_OF_STARTS + 1))
def test_a_later_start_runs_none_of_those_before_it(
    first_start: int,
    keys: dict[str, str],
    small_log: Path,
    main_agent: MainAgent,
    logs: Path,
) -> None:
    processes = Processes(logs, small_log, first_start)
    arguments = logs_before(first_start, logs)
    if first_start == 2:
        (logs / SMALL_LOG).write_bytes(small_log.read_bytes())

    from_start = ["--from-start", str(first_start)]
    assert main([*VALUES, *from_start, *arguments], processes, main_agent) == 0

    assert processes.started() == lines_from(first_start, logs)
    assert len(processes.started_paid()) == NUMBER_OF_STARTS + 1 - first_start
    waits = [start for start in (3, 6) if start >= first_start]
    assert len(main_agent.waited) == len(waits)


@pytest.mark.parametrize(
    ("first_start", "needed"),
    [(2, 1), (4, 3), (5, 3), (6, 3), (6, 5), (7, 3), (10, 3)],
)
def test_a_later_start_asks_for_each_log_that_it_needs(
    first_start: int,
    needed: int,
    processes: Processes,
    main_agent: MainAgent,
    logs: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    arguments = logs_before(first_start, logs)
    place = arguments.index(f"--log-of-start-{needed}")
    del arguments[place : place + 2]

    with pytest.raises(SystemExit) as stopped:
        main(
            [*VALUES, "--from-start", str(first_start), *arguments],
            processes,
            main_agent,
        )

    assert stopped.value.code == 2
    assert f"--log-of-start-{needed}" in capsys.readouterr().err.splitlines()[-1]
    assert processes.lines == []


@pytest.mark.parametrize(
    ("changed", "message"),
    [
        (["--from-start", "0"], "at least 1"),
        (["--from-start", "12"], "there are 11 starts"),
        (["--repeats", "0"], "at least 1"),
        (["--number", "0"], "at least 1"),
        (["--scorings", "0"], "at least 1"),
        # Without --from-start, the finished starts would be paid a second time.
        (["--log-of-start-3", __file__], "would run again"),
        (["--from-start", "2", "--log-of-start-1", "no_file.eval"], "there is no file"),
        (["--from-start", "11", "--a-new-day"], "do not go together"),
        # One judge would be paid two times.
        (["--second-judge", FIRST_JUDGE], "is the first judge too"),
    ],
)
def test_wrong_arguments_start_nothing(
    changed: list[str],
    message: str,
    processes: Processes,
    main_agent: MainAgent,
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit) as stopped:
        main([*VALUES, *changed], processes, main_agent)

    assert stopped.value.code == 2
    assert message in capsys.readouterr().err
    assert processes.lines == []


@pytest.mark.parametrize(
    "name",
    ["--first-question", "--number", "--second-judge", "--scorings", "--repeats"],
)
def test_the_values_of_the_day_have_no_default(
    name: str, processes: Processes, main_agent: MainAgent
) -> None:
    place = VALUES.index(name)

    with pytest.raises(SystemExit):
        main([*VALUES[:place], *VALUES[place + 2 :]], processes, main_agent)

    assert processes.lines == []


@pytest.mark.parametrize("exit_code", [130, 0])
def test_ctrl_c_waits_for_the_process_then_searches_once(
    exit_code: int, processes: Processes, main_agent: MainAgent, logs: Path, runs: Path
) -> None:
    # The process can also have come to its end just before the signal.
    last_words = ["The run was stopped.", "The log is written."]
    processes.paid[3] = Planned(exit_code, last_words, stop_signal=signal.SIGINT)
    before = signal.getsignal(signal.SIGINT)

    assert main(VALUES, processes, main_agent) == 130

    assert processes.started()[-2:] == [paid_lines(logs)[2], [SEARCH]]
    assert len(processes.ended) == len(processes.lines)
    text = output_of(runs)
    assert "\n".join(last_words) in text
    assert f"Start 3 of 11 ended with the exit code {exit_code}." in text
    assert signal.getsignal(signal.SIGINT) == before


def test_ctrl_c_in_a_search_starts_one_new_search(
    processes: Processes, main_agent: MainAgent
) -> None:
    processes.searches = [Planned(-2, ["Broken off."], stop_signal=signal.SIGINT)]

    assert main(VALUES, processes, main_agent) == 130

    assert [line[0] for line in processes.started()] == [
        "run_questions",
        SEARCH,
        SEARCH,
    ]


def test_ctrl_c_in_a_wait_ends_it(processes: Processes, main_agent: MainAgent) -> None:
    def press_ctrl_c(output: Path, text: str) -> None:
        # A file that came at the same time does not go on.
        go_on(output, text)
        os.kill(os.getpid(), signal.SIGINT)

    main_agent.answers = [press_ctrl_c]

    assert main(VALUES, processes, main_agent) == 130

    assert len(processes.started_paid()) == 3
    assert [line[0] for line in processes.started()[-2:]] == ["show_run", SEARCH]


def test_the_search_after_ctrl_c_runs_once_also_when_it_finds_a_key(
    processes: Processes, main_agent: MainAgent, runs: Path
) -> None:
    processes.paid[1] = Planned(130, ["Stopped."], stop_signal=signal.SIGINT)
    processes.searches = [Planned(2, [FOUND])]

    assert main(VALUES, processes, main_agent) == 130

    assert [line[0] for line in processes.started()] == ["run_questions", SEARCH]
    assert "The search for the keys ended with the exit code 2" in output_of(runs)


def test_the_file_holds_what_the_terminal_shows_line_by_line(
    processes: Processes,
    main_agent: MainAgent,
    runs: Path,
    capfd: pytest.CaptureFixture[str],
) -> None:
    class Lines(list[str]):
        def __iter__(self) -> Iterator[str]:
            yield "The first line, with an ü."
            # The file has it before the process prints the next one.
            assert output_of(runs).endswith("The first line, with an ü.\n")
            yield "The second line."

    processes.paid[1] = Planned(lines=Lines())

    assert main(VALUES, processes, main_agent) == 0

    printed = capfd.readouterr()
    assert printed.out == output_of(runs)
    assert printed.err == ""
    assert "The first line, with an ü.\nThe second line.\n" in printed.out
    # So that a person can find the file, also after an early stop.
    [file] = runs.rglob("output.txt")
    assert str(file) in printed.out.splitlines()[0]


def test_the_search_reads_the_files_of_the_command(
    processes: Processes,
    main_agent: MainAgent,
    keys: dict[str, str],
    tmp_path: Path,
    logs: Path,
    runs: Path,
    monkeypatch: pytest.MonkeyPatch,
    capfd: pytest.CaptureFixture[str],
) -> None:
    # Inspect's own folder, so that no test reads the traces of this computer.
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    traces = tmp_path / "data" / "inspect_ai" / "traces"
    traces.mkdir(parents=True)
    (traces / "trace.log").touch()
    assert main(VALUES, processes, main_agent) == 0
    # The logs of the stand-in are empty, so the search could not read them.
    for log in logs.iterdir():
        log.write_bytes((logs / SMALL_LOG).read_bytes())

    # The files of the two waits are there too.
    assert len(list(runs.rglob("*.txt"))) == 3
    assert search_for_keys.main([]) == 0

    for file in runs.rglob("output.txt"):
        file.write_text(f"The provider said {keys[JUDGE_VARIABLE]}.\n")
        assert search_for_keys.main([]) == 1
        found = f"FOUND the key of the judge, 1 times: {file}\n"
        assert found in capfd.readouterr().out


def test_the_end_of_a_good_day_says_what_the_owner_does_next(
    processes: Processes, main_agent: MainAgent, runs: Path
) -> None:
    assert main(VALUES, processes, main_agent) == 0

    end = output_of(runs).split("== ")[-1]
    assert "was the last search" in end
    assert "python -m runner.search_for_keys" in end
    assert "exit" in end
    assert "delete both keys" in end


def test_the_folder_of_the_command_stays_inside_the_folder_of_the_runs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The search for the keys reads only what is in there.
    for name in ("../elsewhere", "/elsewhere", ""):
        monkeypatch.setenv("EVALUATION_RUN_IN_ORDER_FOLDER", name)
        with pytest.raises(ValueError, match="run_in_order_folder"):
            EvaluationSettings()


def test_a_second_day_starts_nothing_unless_it_is_asked_for(
    processes: Processes,
    main_agent: MainAgent,
    keys: dict[str, str],
    runs: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # A try that a missing key stopped does not count as a day.
    monkeypatch.delenv(JUDGE_VARIABLE)
    assert main(VALUES, processes, main_agent) == 1
    monkeypatch.setenv(JUDGE_VARIABLE, keys[JUDGE_VARIABLE])
    processes.paid[1] = Planned(exit_code=1)
    assert main(VALUES, processes, main_agent) == 1
    started = len(processes.lines)
    assert started == 2
    capsys.readouterr()

    # The same line, pasted a second time.
    assert main(VALUES, processes, main_agent) == 1

    assert len(processes.lines) == started
    assert len(list(runs.rglob("output.txt"))) == 1
    printed = capsys.readouterr().err
    assert "Nothing was started" in printed
    assert "--from-start" in printed
    assert "--a-new-day" in printed

    # It gets as far as the first process again.
    processes.paid[2] = Planned(exit_code=1)
    assert main([*VALUES, "--a-new-day"], processes, main_agent) == 1
    assert processes.started()[started][0] == "run_questions"
    assert len(list(runs.rglob("output.txt"))) == 2


def test_a_plain_file_in_the_folder_of_the_days_is_no_earlier_day(
    processes: Processes, main_agent: MainAgent, runs: Path, logs: Path
) -> None:
    days = runs / "run_in_order"
    days.mkdir(parents=True)
    (days / "a note.txt").write_text("No day.", encoding="utf-8")

    assert main(VALUES, processes, main_agent) == 0

    assert processes.started() == lines_from(1, logs)


def test_a_later_start_goes_on_after_an_earlier_day(
    keys: dict[str, str],
    small_log: Path,
    main_agent: MainAgent,
    logs: Path,
    runs: Path,
) -> None:
    (runs / "run_in_order" / "an-earlier-day").mkdir(parents=True)
    processes = Processes(logs, small_log, first_start=11)

    assert main([*VALUES, "--from-start", "11"], processes, main_agent) == 0

    assert processes.started() == lines_from(11, logs)


@pytest.mark.parametrize(
    ("number", "task", "samples", "repeats"),
    [
        (1, "answer_questions", 5, 1),
        (1, "controls", 1, 1),
        (3, "answer_questions", 1, 1),
        # The log of the last start. Each scoring would cost four times as much.
        (3, "answer_questions", 5, 4),
        # As many samples as start 3 has, but of one question.
        (3, "answer_questions", 1, 5),
        (3, "controls", 5, 1),
        (5, "answer_questions", 5, 1),
    ],
)
def test_a_log_of_another_start_is_refused(
    number: int,
    task: str,
    samples: int,
    repeats: int,
    processes: Processes,
    main_agent: MainAgent,
    logs: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    arguments = logs_before(6, logs)
    write_header(logs / LOGS[number], task, samples, repeats)

    with pytest.raises(SystemExit) as stopped:
        main([*VALUES, "--from-start", "6", *arguments], processes, main_agent)

    assert stopped.value.code == 2
    message = capsys.readouterr().err.splitlines()[-1]
    assert f"--log-of-start-{number} must be the log of" in message
    assert processes.lines == []


@pytest.mark.parametrize("number", [1, 3, 5])
def test_the_log_of_a_run_that_did_not_finish_is_refused(
    number: int,
    processes: Processes,
    main_agent: MainAgent,
    logs: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # A scoring refuses such a log itself, but only after the controls were paid.
    arguments = logs_before(6, logs)
    write_header(logs / LOGS[number], *WHAT_A_LOG_HOLDS[number], status="cancelled")

    with pytest.raises(SystemExit) as stopped:
        main([*VALUES, "--from-start", "6", *arguments], processes, main_agent)

    assert stopped.value.code == 2
    message = capsys.readouterr().err.splitlines()[-1]
    assert f"--log-of-start-{number}: the run of this log did not finish" in message
    assert "cancelled" in message
    assert processes.lines == []


def test_a_file_that_is_no_log_is_refused(
    processes: Processes, main_agent: MainAgent, capsys: pytest.CaptureFixture[str]
) -> None:
    named = ["--from-start", "4", "--log-of-start-3", __file__]

    with pytest.raises(SystemExit) as stopped:
        main([*VALUES, *named], processes, main_agent)

    assert stopped.value.code == 2
    assert "--log-of-start-3: Inspect cannot read" in capsys.readouterr().err
    assert processes.lines == []


def test_a_small_log_that_cannot_be_read_stops_the_day(
    keys: dict[str, str],
    tmp_path: Path,
    logs: Path,
    main_agent: MainAgent,
    runs: Path,
) -> None:
    broken = tmp_path / "broken.eval"
    broken.write_text("This is no log.")
    processes = Processes(logs, broken)

    assert main(VALUES, processes, main_agent) == 1

    assert len(processes.started_paid()) == 2
    assert "STOPPED: Inspect cannot read this file as a log" in output_of(runs)


def test_ctrl_c_just_before_a_paid_start_starts_only_the_search(
    processes: Processes, main_agent: MainAgent, monkeypatch: pytest.MonkeyPatch
) -> None:
    list_logs = run_in_order.list_logs
    calls = []

    def list_logs_and_press_ctrl_c(folder: Path) -> set[Path]:
        # Before and after start 1, and then before start 2.
        calls.append(folder)
        if len(calls) == 3:
            signal.raise_signal(signal.SIGINT)
        return list_logs(folder)

    monkeypatch.setattr(run_in_order, "list_logs", list_logs_and_press_ctrl_c)

    assert main(VALUES, processes, main_agent) == 130

    assert [line[0] for line in processes.started()] == [
        "run_questions",
        SEARCH,
        SEARCH,
    ]


@pytest.mark.parametrize("command", ["show_tables", "show_run"])
def test_ctrl_c_in_a_table_ends_with_a_search(
    command: str, processes: Processes, main_agent: MainAgent
) -> None:
    processes.others[command] = Planned(1, ["Broken."], stop_signal=signal.SIGINT)

    assert main(VALUES, processes, main_agent) == 130

    assert [line[0] for line in processes.started()[-2:]] == [command, SEARCH]


def test_a_signal_to_the_command_alone_is_passed_on(
    processes: Processes, main_agent: MainAgent, runs: Path
) -> None:
    # "kill" reaches only this command, and not the process that runs.
    processes.paid[3] = Planned(130, ["Written."], stop_signal=signal.SIGTERM)
    before = signal.getsignal(signal.SIGTERM)

    assert main(VALUES, processes, main_agent) == 130

    assert [line[0] for line in processes.started()[-2:]] == ["run_questions", SEARCH]
    assert processes.made[-2].signals == [signal.SIGINT]
    assert "Written." in output_of(runs)
    assert "STOPPED: The command was told to end." in output_of(runs)
    assert signal.getsignal(signal.SIGTERM) == before


def test_ctrl_c_is_not_passed_on(processes: Processes, main_agent: MainAgent) -> None:
    # The terminal has sent it to the process already. A second one would break off
    # the writing of the log.
    processes.paid[3] = Planned(130, ["Written."], stop_signal=signal.SIGINT)

    assert main(VALUES, processes, main_agent) == 130

    assert processes.made[-2].signals == []


@pytest.mark.parametrize(
    ("searches", "stop_signal"),
    [
        ([Planned(1, [FOUND])], None),
        ([Planned(2, ["Not read"]), Planned(1, [FOUND])], None),
        ([Planned(1, [FOUND])], signal.SIGINT),
    ],
)
def test_a_found_key_has_last_words_of_its_own(
    searches: list[Planned],
    stop_signal: signal.Signals | None,
    processes: Processes,
    main_agent: MainAgent,
    runs: Path,
) -> None:
    processes.paid[1] = Planned(stop_signal=stop_signal)
    processes.searches = searches

    assert main(VALUES, processes, main_agent) == (130 if stop_signal else 1)

    end = output_of(runs).split("STOPPED:")[-1]
    assert "A key was found" in end
    assert "the line FOUND" in end
    assert "Leave this shell open" not in end


def test_a_stop_with_no_found_key_keeps_the_shell(
    processes: Processes, main_agent: MainAgent, runs: Path
) -> None:
    processes.paid[1] = Planned(exit_code=1)

    assert main(VALUES, processes, main_agent) == 1

    end = output_of(runs).split("STOPPED:")[-1]
    assert "Leave this shell open" in end
    assert "A key was found" not in end
