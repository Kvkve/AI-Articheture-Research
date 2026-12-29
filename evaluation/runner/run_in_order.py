"""Start the paid runs of one day in their order, with the search for the keys after each.

Start it from the folder evaluation/, in the shell that holds the two keys. The words
in <> are values that a person chooses:

    PYTHONPATH=../backend uv run --no-sync python -m runner.run_in_order \\
        --first-question <id> --number <questions> --second-judge <provider/model> \\
        --scorings <by each judge> --repeats <runs of each question>

It only starts the other commands of this folder, one at a time. With real keys and the
real addresses they cost money. It stops at the first one that goes wrong. Two times it
waits for a file, so that the figures can be read before more is spent. To go on after a
stop, name the start with --from-start, and the logs of the starts before it. A second
whole day needs --a-new-day, so that a line that is pasted twice is not paid twice.
"""

import argparse
import signal
import subprocess
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from types import FrameType
from typing import TextIO

import pandas as pd
from inspect_ai.log import EvalLog, list_eval_logs

from app.config import Settings, get_settings
from runner.config import EvaluationSettings
from runner.run_controls import CONTROLS_TASK
from runner.run_questions import (
    STOPPED_EXIT_CODE,
    answer_questions,
    name_run_folder,
)
from runner.score_again import WrongLogError, read_log
from runner.verdicts import count_missing, list_scorings, list_verdicts, read_samples

# The numbers of the starts that others need: for their log, or for what follows them.
SMALL_RUN = 1
SMALL_SCORING = 2
RUN_WITH_NO_KNOWLEDGE = 3
CONTROLS = 5
CONTROLS_OF_THE_SECOND_JUDGE = 6

# The starts whose log a later one reads, so an argument can name it.
STARTS_WITH_A_NEEDED_LOG = (SMALL_RUN, RUN_WITH_NO_KNOWLEDGE, CONTROLS)

SEARCH = "search_for_keys"

# What the search ends with when it could not read everything.
NOT_ALL_WAS_READ = 2

WHAT_TO_DO_AFTER_A_STOP = (
    "Tell the main agent. Leave this shell open: a line that goes on needs its keys."
)

WHAT_TO_DO_AFTER_A_FIND = (
    "A key was found in a file. Nothing more starts. Tell the main agent: the line "
    "FOUND in the file of the output names the file and which key, and never the key. "
    "The main agent says what happens with the keys."
)

WHAT_TO_DO_AT_THE_END = f"""
== All is done
The search after the last start was the last search. Now:
1. Type: exit
2. Then delete both keys in the console of the provider. Do not only disable them.
If anything else was started in this shell after that search, search again first:
PYTHONPATH=../backend uv run --no-sync python -m runner.{SEARCH}"""


class DayStoppedError(Exception):
    """Something went wrong, or the main agent said stop. Nothing more may start."""


class StoppedByPersonError(Exception):
    """A person pressed Ctrl-C, or the command got the signal to end."""


@dataclass(frozen=True)
class PaidStart:
    command: str
    arguments: list[str]
    # The number of the start whose log this one scores.
    scores_log_of: int | None = None
    writes_a_log: bool = True


def list_paid_starts(values: argparse.Namespace) -> list[PaidStart]:
    # The place in the list is the number of the start, counted from 1.
    all_questions = ["--number", str(values.number)]
    second_judge = ["--judge", values.second_judge]

    def score_log_of(number: int, judge: list[str]) -> PaidStart:
        return PaidStart("score_again", judge, number, writes_a_log=False)

    starts = [
        PaidStart("run_questions", ["--ids", values.first_question]),
        score_log_of(SMALL_RUN, second_judge),
        PaidStart("run_questions", all_questions),
        score_log_of(RUN_WITH_NO_KNOWLEDGE, second_judge),
        PaidStart("run_controls", []),
        PaidStart("run_controls", second_judge),
    ]
    # Starts 3 and 4 gave the first scoring of each judge.
    for _ in range(values.scorings - 1):
        # With no argument, the judge is the one of the settings.
        starts.append(score_log_of(RUN_WITH_NO_KNOWLEDGE, []))
        starts.append(score_log_of(RUN_WITH_NO_KNOWLEDGE, second_judge))
    repeats = ["--repeats", str(values.repeats)]
    starts.append(PaidStart("run_questions", [*all_questions, *repeats]))
    return starts


def list_logs(folder: Path) -> set[Path]:
    # Inspect names a log by its address, which begins with "file://".
    return {Path.from_uri(log.name) for log in list_eval_logs(str(folder))}


def name_missing_keys(settings: Settings, evaluation: EvaluationSettings) -> list[str]:
    keys = {
        f"{Settings.model_config['env_prefix']}MODEL_API_KEY": settings.model_api_key,
        f"{EvaluationSettings.model_config['env_prefix']}JUDGE_API_KEY": (
            evaluation.judge_api_key
        ),
    }
    return [
        name
        for name, key in keys.items()
        if key is None or not key.get_secret_value().strip()
    ]


class Day:
    """One day of paid runs: what was started, the logs, and the output."""

    def __init__(
        self,
        values: argparse.Namespace,
        settings: EvaluationSettings,
        folder: Path,
        output: TextIO,
        start_process: Callable[..., subprocess.Popen[str]],
        sleep: Callable[[float], None],
    ) -> None:
        self._values = values
        self._settings = settings
        self._folder = folder
        self._output = output
        self._start_process = start_process
        self._sleep = sleep
        self._starts = list_paid_starts(values)
        self._logs: dict[int, Path] = dict(values.logs)
        self._process: subprocess.Popen[str] | None = None
        self._why_stopped = ""
        self._found_a_key = False

    def remember_the_stop(self, signal_number: int, frame: FrameType | None) -> None:
        # The process that runs must end by itself, so that Inspect can write its log.
        # So this only takes a note. The terminal sends Ctrl-C to that process too.
        if signal_number == signal.SIGINT:
            self._why_stopped = "Ctrl-C was pressed."
            return
        # "kill" reaches only this command. Inspect ends well after an interrupt.
        self._why_stopped = "The command was told to end."
        if self._process is not None:
            self._process.send_signal(signal.SIGINT)

    def go(self) -> int:
        self._say(f"Everything from here on is also in the file {self._output.name}")
        try:
            for number in range(self._values.from_start, len(self._starts) + 1):
                self._run_paid_start(number)
                if number == SMALL_SCORING:
                    self._look_at_the_small_log()
                elif number == RUN_WITH_NO_KNOWLEDGE:
                    self._run("show_run", str(self._logs[number]))
                    self._wait_for_the_main_agent(number)
                elif number == CONTROLS_OF_THE_SECOND_JUDGE:
                    self._run("show_tables", str(self._logs[CONTROLS]))
                    self._run("show_tables", str(self._logs[number]))
                    self._wait_for_the_main_agent(number)
        except DayStoppedError as error:
            self._say_why_it_stopped(str(error))
            return 1
        except StoppedByPersonError:
            self._search_after_a_signal()
            return STOPPED_EXIT_CODE
        self._say(WHAT_TO_DO_AT_THE_END)
        return 0

    def _say(self, text: str) -> None:
        # Let go at once, so that the main agent can read along in the file, and the
        # search finds everything in it.
        print(text, flush=True)
        print(text, file=self._output, flush=True)

    def _say_why_it_stopped(self, reason: str) -> None:
        advice = (
            WHAT_TO_DO_AFTER_A_FIND if self._found_a_key else WHAT_TO_DO_AFTER_A_STOP
        )
        self._say(f"\nSTOPPED: {reason}\n{advice}")

    def _stop_if_asked(self) -> None:
        if self._why_stopped:
            raise StoppedByPersonError

    def _follow(
        self, command: str, *arguments: str, after_a_signal: bool = False
    ) -> tuple[int, list[str]]:
        """Gives back the exit code of the command, and the lines that it printed."""
        self._say(f"\n== runner.{' '.join([command, *arguments])}")
        lines = []
        # A signal in the moment between this look and the start is seen only later.
        if not after_a_signal:
            self._stop_if_asked()
        with self._start_process(
            [sys.executable, "-m", f"runner.{command}", *arguments],
            # Nobody is there to answer a question.
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            # A paid run must not end because one character cannot be read.
            errors="replace",
        ) as process:
            self._process = process
            for line in process.stdout or []:
                lines.append(line.rstrip("\n"))
                self._say(lines[-1])
            return process.wait(), lines

    def _run(self, command: str, *arguments: str) -> None:
        exit_code, _ = self._follow(command, *arguments)
        self._stop_if_asked()
        if exit_code != 0:
            raise DayStoppedError(
                f"runner.{command} ended with the exit code {exit_code}."
            )

    def _run_paid_start(self, number: int) -> None:
        start = self._starts[number - 1]
        name = f"Start {number} of {len(self._starts)}"
        self._say(f"\n==== {name}")
        arguments = start.arguments
        if start.scores_log_of is not None:
            arguments = [str(self._logs[start.scores_log_of]), *arguments]
        logs_before = list_logs(self._settings.log_directory)
        exit_code, _ = self._follow(start.command, *arguments)
        how_it_ended = f"{name} ended with the exit code {exit_code}."
        self._say(how_it_ended)
        self._stop_if_asked()

        # Also after a start that failed: it has written files too.
        problem = self._search()
        if exit_code != 0:
            problem = f"{how_it_ended} {problem}".rstrip()
        if problem:
            raise DayStoppedError(problem)
        if start.writes_a_log:
            new_logs = list_logs(self._settings.log_directory) - logs_before
            if len(new_logs) != 1:
                raise DayStoppedError(
                    f"{name} left {len(new_logs)} new logs in "
                    f"{self._settings.log_directory}, and not one."
                )
            [self._logs[number]] = new_logs
            self._say(f"The log of start {number}: {self._logs[number]}")

    def _search_once(self, after_a_signal: bool = False) -> int:
        exit_code, lines = self._follow(SEARCH, after_a_signal=after_a_signal)
        if any(line.startswith("FOUND") for line in lines):
            self._found_a_key = True
        return exit_code

    def _search(self) -> str:
        """Gives back why the day must stop, or an empty text."""
        exit_code = self._search_once()
        self._stop_if_asked()
        if exit_code == NOT_ALL_WAS_READ and not self._found_a_key:
            # Another session can have packed or removed a trace just then.
            self._say("Not everything was read. The search starts one more time.")
            exit_code = self._search_once()
            self._stop_if_asked()
        if exit_code == 0:
            return ""
        return f"The search for the keys ended with the exit code {exit_code}."

    def _search_after_a_signal(self) -> None:
        self._say(f"\n{self._why_stopped} Nothing more starts but one last search.")
        exit_code = self._search_once(after_a_signal=True)
        self._say_why_it_stopped(
            f"{self._why_stopped} The search for the keys ended with the exit code "
            f"{exit_code}."
        )

    def _look_at_the_small_log(self) -> None:
        log_file = self._logs[SMALL_RUN]
        self._run("show_tables", str(log_file))
        try:
            log = read_log(log_file)
        except WrongLogError as error:
            raise DayStoppedError(str(error)) from error
        counts: pd.DataFrame = count_missing(
            list_verdicts(read_samples(log), list_scorings(log))
        ).reset_index()
        judges = {self._settings.judge_model_name, self._values.second_judge}
        # A judge that has no row at all would look like one that lacks nothing.
        if counts["with no verdict"].any() or not judges <= set(counts["judge"]):
            self._say(f"\n{counts.to_string(index=False)}")
            raise DayStoppedError(
                f"The small log lacks a verdict that starts {SMALL_RUN} and "
                f"{SMALL_SCORING} wanted. The rows of the count are above."
            )

    def _wait_for_the_main_agent(self, number: int) -> None:
        # The ending is ".txt", because the search takes a name that ends as a log
        # does for a packed log.
        log_name = self._logs[number].name
        go_on = self._folder / f"go_on_after_{log_name}.txt"
        stop = self._folder / f"stop_after_{log_name}.txt"
        self._say(
            f"\n==== The wait after start {number}. Nothing starts until the main "
            "agent makes one of these two files.\n"
            f"To go on: {go_on}\n"
            f"To stop: {stop}\n"
            "The file holds one line that says why. An empty one stops the day, but "
            "it does not let it go on."
        )
        while True:
            self._stop_if_asked()
            if stop.exists():
                reason = stop.read_text(encoding="utf-8", errors="replace").strip()
                raise DayStoppedError(f"The main agent said stop. {reason}".rstrip())
            if go_on.exists():
                # It can be empty for a moment, while it is being written.
                reason = go_on.read_text(encoding="utf-8", errors="replace").strip()
                if reason:
                    self._say(f"The main agent said go on. {reason}")
                    return
            self._sleep(self._settings.wait_look_seconds)


def at_least_one(text: str) -> int:
    number = int(text)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def is_a_run_of(log: EvalLog, questions: int) -> bool:
    # Inspect counts each run of a question as a sample, so a log of repeated runs is
    # told by its number of runs too.
    return (
        log.eval.task == answer_questions.__name__
        and log.eval.config.epochs == 1
        and log.results is not None
        and log.results.total_samples == questions
    )


def check_what_a_log_holds(
    parser: argparse.ArgumentParser,
    argument: str,
    number: int,
    log_file: Path,
    questions: int,
) -> None:
    # The log of the last start in the place of that of start 3 would make each
    # further scoring cost as many times more as there are repeats.
    if not log_file.is_file():
        parser.error(f"there is no file {log_file}")
    try:
        log = read_log(log_file)
    except WrongLogError as error:
        parser.error(f"{argument}: {error}")
    if log.status != "success":
        # A scoring refuses such a log itself, but only after the controls were paid.
        parser.error(
            f"{argument}: the run of this log did not finish: {log.status}: {log_file}"
        )
    if number == CONTROLS:
        fits = log.eval.task == CONTROLS_TASK
        expected = "the controls"
    else:
        expected_questions = 1 if number == SMALL_RUN else questions
        fits = is_a_run_of(log, expected_questions)
        expected = f"a run of {expected_questions} question(s), one time each"
    if not fits:
        parser.error(
            f"{argument} must be the log of start {number}, {expected}: {log_file}"
        )


def check_the_logs(
    parser: argparse.ArgumentParser, starts: list[PaidStart], values: argparse.Namespace
) -> None:
    first = values.from_start
    needed = {start.scores_log_of for start in starts[first - 1 :]}
    if first <= CONTROLS_OF_THE_SECOND_JUDGE:
        # For the tables before the second wait.
        needed.add(CONTROLS)
    for number in STARTS_WITH_A_NEEDED_LOG:
        argument = f"--log-of-start-{number}"
        log = values.logs.get(number)
        if log is not None and number >= first:
            # Most likely --from-start was forgotten. The finished starts would
            # then be paid a second time.
            parser.error(
                f"{argument} names a log, but start {number} would run again. "
                "Name a later start with --from-start"
            )
        if log is None and number < first and number in needed:
            parser.error(f"--from-start {first} needs {argument}")
        if log is not None:
            check_what_a_log_holds(parser, argument, number, log, values.number)


def read_arguments(arguments: list[str], first_judge: str) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="runner.run_in_order",
        description="Start the paid runs of one day in their order.",
    )
    parser.add_argument(
        "--first-question", required=True, help="the id of the question of start 1"
    )
    parser.add_argument(
        "--number",
        type=at_least_one,
        required=True,
        help="how many questions the full runs have",
    )
    parser.add_argument(
        "--second-judge",
        required=True,
        help="the second model that scores, with its provider in front",
    )
    parser.add_argument(
        "--scorings",
        type=at_least_one,
        required=True,
        help="how often each judge scores the run with no knowledge, in all",
    )
    parser.add_argument(
        "--repeats",
        type=at_least_one,
        required=True,
        help="how often the last start runs each question",
    )
    parser.add_argument(
        "--from-start",
        type=at_least_one,
        default=1,
        help="begin at the start with this number, after a stop",
    )
    parser.add_argument(
        "--a-new-day",
        action="store_true",
        help="begin a whole new day, which is paid again, after an earlier one",
    )
    for number in STARTS_WITH_A_NEEDED_LOG:
        parser.add_argument(
            f"--log-of-start-{number}",
            type=Path,
            help=f"the log that start {number} wrote before the stop",
        )
    values = parser.parse_args(arguments)
    given = {n: getattr(values, f"log_of_start_{n}") for n in STARTS_WITH_A_NEEDED_LOG}
    values.logs = {number: log for number, log in given.items() if log is not None}
    starts = list_paid_starts(values)
    if values.from_start > len(starts):
        parser.error(f"--from-start is too high: there are {len(starts)} starts")
    if values.a_new_day and values.from_start > 1:
        parser.error("--a-new-day and a later --from-start do not go together")
    if values.second_judge == first_judge:
        # It would be paid two times, and the look at the small log could not tell
        # that one of two judges is missing.
        parser.error(f"--second-judge {first_judge} is the first judge too")
    check_the_logs(parser, starts, values)
    return values


def has_an_earlier_day(days: Path) -> bool:
    return days.is_dir() and any(folder.is_dir() for folder in days.iterdir())


def main(
    arguments: list[str],
    start_process: Callable[..., subprocess.Popen[str]] = subprocess.Popen,
    sleep: Callable[[float], None] = time.sleep,
) -> int:
    settings = EvaluationSettings()
    values = read_arguments(arguments, settings.judge_model_name)
    missing = name_missing_keys(get_settings(), settings)
    if missing:
        # The search would ask for the key at a prompt, with nobody there.
        print(
            f"Not set, or empty: {', '.join(missing)}. Nothing was started.",
            file=sys.stderr,
        )
        return 1
    # Inside the folder of the runs, so that the search for the keys reads it.
    days = settings.runs_directory / settings.run_in_order_folder
    if values.from_start == 1 and not values.a_new_day and has_an_earlier_day(days):
        # A line that is pasted twice would pay a second day after the first.
        print(
            f"An earlier day is in {days}. Nothing was started, because a whole day "
            "would be paid again.\n"
            "To go on after a stop: --from-start, with the logs of the starts before "
            "it.\n"
            "To pay a whole new day: --a-new-day.",
            file=sys.stderr,
        )
        return 1
    folder = name_run_folder(days)
    folder.mkdir(parents=True)
    output_file = folder / "output.txt"
    with output_file.open("w", encoding="utf-8") as output:
        day = Day(values, settings, folder, output, start_process, sleep)
        handlers_before = {
            number: signal.signal(number, day.remember_the_stop)
            for number in (signal.SIGINT, signal.SIGTERM)
        }
        try:
            return day.go()
        finally:
            for number, handler in handlers_before.items():
                signal.signal(number, handler)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
