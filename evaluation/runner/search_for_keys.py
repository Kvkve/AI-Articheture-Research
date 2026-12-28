"""Search the files of the runs for the two keys. No key is ever printed.

Start it from the folder evaluation/, in the shell in which the runs were started:

    PYTHONPATH=../backend uv run --no-sync python -m runner.search_for_keys

It takes each key from the variable that the runs use, and asks for one that is not
set. Never type a key behind the command: a usage error prints it back. The command
calls no model and writes nothing. The exit code is 1 when a key was found, 2 when not
everything could be searched, and 0 when all was read and is clean.
"""

import argparse
import getpass
import gzip
import sys
import warnings
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from zipfile import BadZipFile, ZipFile, is_zipfile

# Inspect packs its logs with zstd, which zipfile cannot read before Python 3.14.
# This import gives zipfile what it lacks. The name is not used.
import inspect_ai.log  # noqa: F401
from platformdirs import user_data_path
from pydantic import SecretStr

from app.config import get_settings
from runner.config import EvaluationSettings

# Inspect writes a log under a name with the second ending first, and a process that
# is killed can leave it. Named here, so that a broken one is no plain file.
ENDINGS_OF_LOGS = (".eval", ".writing")


def take_key(whose: str, from_settings: SecretStr | None) -> bytes:
    if from_settings is not None:
        return from_settings.get_secret_value().strip().encode()
    with warnings.catch_warnings():
        # Without this, getpass warns and then shows what is typed.
        warnings.simplefilter("error", getpass.GetPassWarning)
        return getpass.getpass(f"Type {whose}: ").strip().encode()


def parts_of(file: Path) -> Iterator[tuple[str, Callable[[], bytes]]]:
    if file.suffix in ENDINGS_OF_LOGS or is_zipfile(file):
        with ZipFile(file) as archive:
            if not archive.infolist():
                raise BadZipFile("no member")
            for member in archive.infolist():
                yield f"{file}, member {member.filename}", partial(archive.read, member)
    elif file.suffix == ".gz":
        yield str(file), lambda: gzip.decompress(file.read_bytes())
    else:
        yield str(file), file.read_bytes


@contextmanager
def named_if_unreadable(name: str, unread: list[str]) -> Iterator[None]:
    try:
        yield
    # Every kind of error: one that got through would end the search, with the exit
    # code that says "found". Its text could hold a part of the file.
    except Exception as error:  # noqa: BLE001
        print(f"NOT READ ({type(error).__name__}): {name}")
        unread.append(name)


def search_folder(folder: Path, keys: dict[str, bytes], unread: list[str]) -> bool:
    """Gives back whether a key was found, and adds to unread what was not read."""

    def name_the_folder(error: OSError) -> None:
        with named_if_unreadable(str(error.filename), unread):
            raise error

    found = False
    files = parts = 0
    # Unlike glob, walk tells of a folder that is missing or may not be opened.
    for parent, _, names in folder.walk(on_error=name_the_folder):
        for file in [parent / name for name in names]:
            files += 1
            with named_if_unreadable(str(file), unread):
                for name, read in parts_of(file):
                    with named_if_unreadable(name, unread):
                        content = read()
                        parts += 1
                        for whose in [w for w, key in keys.items() if key in content]:
                            times = content.count(keys[whose])
                            print(f"FOUND {whose}, {times} times: {name}")
                            found = True
    print(f"Files: {files}. Read, with each member of a log: {parts}. In {folder}")
    if files == 0:
        unread.append(str(folder))
    return found


def search(arguments: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="runner.search_for_keys")
    parser.add_argument(
        "--only", choices=["agent", "judge"], help="search for this key only"
    )
    only = parser.parse_args(arguments).only
    settings = EvaluationSettings()
    given = {"agent": get_settings().model_api_key, "judge": settings.judge_api_key}
    keys = {}
    for who, from_settings in given.items():
        whose = f"the key of the {who}"
        if only not in (None, who):
            print(f"NOT searched for: {whose}")
            continue
        try:
            keys[whose] = take_key(whose, from_settings)
        except getpass.GetPassWarning:
            parser.error(f"this terminal would show {whose}, so it is not asked for")
        if not keys[whose]:
            # Python finds an empty text in every file.
            parser.error(f"{whose} is empty")

    # Inspect finds the folder of its data in the same way.
    data_of_inspect = user_data_path("inspect_ai")
    folders = [settings.runs_directory, settings.log_directory]
    folders.append(data_of_inspect / "traces")
    # Holds a file only while a run goes on, or after one that broke off.
    buffer = data_of_inspect / "samplebuffer"
    if buffer.is_dir() and any(buffer.iterdir()):
        print("A text in a database file can be split: a clean samplebuffer says less.")
        folders.append(buffer)
    unread: list[str] = []
    found = [search_folder(folder, keys, unread) for folder in folders]
    print(f"A key was found: {'YES' if any(found) else 'no'}")
    print(f"Not read, or empty: {len(unread)}")
    return 1 if any(found) else 2 if unread else 0


def main(arguments: list[str]) -> int:
    try:
        return search(arguments)
    # Python would end with 1, which says "found" here. The text of the error could
    # hold a value of a setting.
    except Exception as error:  # noqa: BLE001
        print(f"The search did NOT finish: {type(error).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
