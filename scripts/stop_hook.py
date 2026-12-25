#!/usr/bin/env python3
"""Claude Code "Stop" hook: run every check before the main agent ends its turn.

Claude Code passes a JSON object on standard input. Exit codes (from
https://code.claude.com/docs/en/hooks, read 2026-11-23):
0 lets the agent end; 2 keeps the agent working and gives it our standard
error text; any other non-zero code is shown to the user and does not block.
Uses the standard library only, so it runs before any dependency is installed.

The checks run in the working tree that the session works in, which need not be
the one that this file is in. The desktop application of Claude Code starts a
session in a git worktree under .claude/worktrees/ of the main checkout, but it
takes this hook from the main checkout and runs it there. A check of the folder
of this file would then test the main checkout, and never the files that the
session changes. The documentation says to read the folder of the session from
the field "cwd" of the input (https://code.claude.com/docs/en/worktrees and
https://code.claude.com/docs/en/hooks, both read 2026-12-24).

The agent can go into any folder, so "cwd" alone does not decide what runs. It
counts only when git lists a working tree of this file's own repository that
holds it. In every other case the checks run in the repository root of this
file. docs/sources.md compares this way with three others.

.claude/settings.json starts this file with uv, from the folder backend/ and
with no project. uv then uses the Python of backend/.venv when that folder
exists, and otherwise the version that backend/.python-version names. It makes
no virtual environment. The machine's own "python3" is not used, because it
can be too old: under Python 3.8 this file stops with an error before it runs
a check, and Claude Code does not block on that error.

The command in .claude/settings.json has a first step that starts Python with
nothing to do. When uv cannot start Python, uv itself ends with code 2, which
Claude Code reads as "keep the agent working". This file would then never run,
so its guard against blocking a second time would never work, and the agent
could not end its turn. The first step turns that failure into code 1.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent

# Claude Code caps the text it gives to the agent at 10,000 characters.
# Staying well under the cap keeps our own heading and the end of the output
# (where the failed step is named) from being cut off.
MAX_MESSAGE_CHARACTERS = 8000

# The longest path that Linux takes in one call; macOS takes less. So the name
# of a real folder is never cut, and there is always room for the output.
MAX_FOLDER_CHARACTERS = 4096

EXIT_ALLOW_STOP = 0
EXIT_SHOW_TO_USER = 1
EXIT_BLOCK_STOP = 2


def read_input_field(input_text: str, name: str) -> object:
    """Return one field of the input. Missing or broken input gives None."""
    try:
        data = json.loads(input_text)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    return data.get(name)


def list_working_trees(repository_root: Path) -> list[Path]:
    """Return the root of every working tree of the repository, as git lists them.

    The list is empty when git is missing, fails, or answers for another
    repository.
    """
    git = shutil.which("git")
    if git is None:
        return []
    try:
        # The arguments are fixed here, and the folder is never taken from input.
        result = subprocess.run(  # noqa: S603
            [git, "worktree", "list", "--porcelain"],
            cwd=repository_root,
            capture_output=True,
            check=False,
        )
    except OSError:
        return []
    if result.returncode != 0:
        return []

    working_trees = []
    # An empty line ends the entry of each working tree. The option -z would
    # also allow a line break in a path, but git has it only from 2.36.0 on.
    for entry in os.fsdecode(result.stdout).split("\n\n"):
        lines = entry.split("\n")
        # A bare repository is in the list too, but it has no files to check.
        if lines[0].startswith("worktree ") and "bare" not in lines:
            working_trees.append(Path(lines[0].removeprefix("worktree ")).resolve())

    # Git looks for a repository in the folders above too, and a variable such
    # as GIT_DIR can name another one. A list without our own root is not ours.
    if repository_root.resolve() not in working_trees:
        return []
    return working_trees


def find_folder_to_check(input_text: str, repository_root: Path) -> Path:
    """Return the root of the working tree that the session works in.

    This is repository_root when the input names no folder inside a working
    tree of that repository.
    """
    cwd = read_input_field(input_text, "cwd")
    if not isinstance(cwd, str):
        return repository_root
    session_folder = Path(cwd)
    if not session_folder.is_absolute() or not session_folder.is_dir():
        return repository_root

    # Both sides are resolved, because one folder can have two names: the
    # temporary folder of macOS is a symbolic link.
    session_folder = session_folder.resolve()
    trees_around_session = [
        tree
        for tree in list_working_trees(repository_root)
        if session_folder.is_relative_to(tree)
    ]
    # A worktree of the desktop application lies inside the main checkout, so
    # both can hold the folder. The innermost one has the longest path.
    return max(
        trees_around_session,
        key=lambda tree: len(tree.parts),
        default=repository_root,
    )


def run_checks(command: list[str], folder: Path) -> tuple[int, str]:
    """Run the check command in the folder and return its exit code and output.

    Standard error goes into the same stream as standard output, so the text
    stays in the order it was written and the failed step stays last.
    """
    try:
        # The command is given by a test, or is scripts/check.sh of a working tree
        # that git lists for this repository. No text of the input is part of it.
        result = subprocess.run(  # noqa: S603
            command,
            cwd=folder,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            # Bytes that are not valid text must not crash the hook:
            # a crash would let the agent stop with no checks run.
            errors="replace",
            check=False,
        )
    except OSError as error:
        # If the checks cannot even start, the gate must stay closed.
        # Letting the agent stop here would mean stopping with no checks run.
        return 1, f"The check command could not be started: {error}\n"
    return result.returncode, result.stdout


def build_message(check_output: str, folder: Path) -> str:
    """Return a heading plus the end of the check output, within the size limit."""
    folder_name = str(folder)[-MAX_FOLDER_CHARACTERS:]
    # The hook runs at the end of every turn, and a failure may be expected.
    # So the heading tells the agent what to do, not only what happened.
    heading = (
        f"scripts/check.sh failed in the folder {folder_name}. "
        "Fix the cause if it is yours to fix. "
        "If the checks cannot pass honestly, or the failure is expected, "
        "do not edit tests, check settings or the owner's code to get a pass: "
        "stop and explain. The end of the output:\n"
    )
    room_for_output = MAX_MESSAGE_CHARACTERS - len(heading)
    return heading + check_output[-room_for_output:]


def main(input_text: str, command: list[str], folder: Path = REPOSITORY_ROOT) -> int:
    exit_code, output = run_checks(command, folder)
    if exit_code == 0:
        return EXIT_ALLOW_STOP

    sys.stderr.write(build_message(output, folder))
    if read_input_field(input_text, "stop_hook_active") is True:
        # The agent has already had one chance to fix the checks.
        # Blocking again could loop forever, and the project rule is to stop
        # and explain when the checks cannot pass honestly. So we only report.
        return EXIT_SHOW_TO_USER
    return EXIT_BLOCK_STOP


if __name__ == "__main__":
    hook_input = sys.stdin.read()
    folder_to_check = find_folder_to_check(hook_input, REPOSITORY_ROOT)
    check_command = [str(folder_to_check / "scripts" / "check.sh")]
    sys.exit(main(hook_input, check_command, folder_to_check))
