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
counts only when it lies in a working tree of this file's own repository. Two
things must agree on that: git lists the working tree, and the ".git" in the
folder leads back to this repository. The list alone is not enough, because
git keeps a path in it after the folder there was deleted or replaced
(https://git-scm.com/docs/gitrepository-layout and
https://git-scm.com/docs/git-worktree, both read 2026-12-25).

In every other case the checks run in the repository root of this file. The
same holds for any error on the way: a crash would let the agent end its turn
with no checks run. docs/sources.md compares this way with others.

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

# How much of a file named ".git" is read. It holds one path, and no path that
# the system can open is this long, so a real one is never cut.
MAX_GIT_FILE_BYTES = 8192

EXIT_ALLOW_STOP = 0
EXIT_SHOW_TO_USER = 1
EXIT_BLOCK_STOP = 2


def read_input() -> str:
    """Return the text on standard input. Input that cannot be read gives ""."""
    try:
        # Read as bytes, because text would raise on bytes that are not UTF-8.
        # The number 0 is standard input. It stays open for the check command.
        with open(0, "rb", closefd=False) as standard_input:
            return standard_input.read().decode(errors="replace")
    except OSError:
        return ""


def read_input_field(input_text: str, name: str) -> object:
    """Return one field of the input. Missing or broken input gives None."""
    try:
        data = json.loads(input_text)
    except (ValueError, RecursionError):
        # Not only text that is not JSON: a number with too many digits is a
        # ValueError, and lists nested too deep are a RecursionError.
        return None
    if not isinstance(data, dict):
        return None
    return data.get(name)


def ask_git(repository_root: Path, arguments: list[str]) -> str | None:
    """Return what git prints in the hook's own root, or None when git fails."""
    git = shutil.which("git")
    if git is None:
        return None
    # The callers fix the arguments, and the folder is never taken from input.
    result = subprocess.run(  # noqa: S603
        [git, *arguments],
        cwd=repository_root,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        return None
    return os.fsdecode(result.stdout).removesuffix("\n")


def leads_back_to(common_git_folder: Path, folder: Path) -> bool:
    """Say whether the ".git" in the folder leads to this repository.

    The folder is not trusted yet, so no program is started in it, and only a
    small part of one file is read.
    """
    git_entry = folder / ".git"
    try:
        if git_entry.is_dir():
            return git_entry.samefile(common_git_folder)
        # Anything but a regular file, such as a pipe, could block the reading.
        if not git_entry.is_file():
            return False
        with git_entry.open("rb") as git_file:
            first_line = os.fsdecode(git_file.read(MAX_GIT_FILE_BYTES)).split("\n")[0]
        if not first_line.startswith("gitdir: "):
            return False
        # A relative path is taken from the folder; an absolute one replaces it.
        target = (folder / first_line.removeprefix("gitdir: ")).resolve(strict=True)
        if not target.is_dir():
            return False
        if target.samefile(common_git_folder):
            return True
        return target.parent.samefile(common_git_folder / "worktrees")
    except (OSError, ValueError):
        # One broken folder must not hide the other working trees.
        return False


def list_working_trees(repository_root: Path) -> list[Path]:
    """Return the root of every working tree that belongs to the repository.

    The list is empty when git is missing, fails, or answers for another
    repository.
    """
    common_git_folder = ask_git(repository_root, ["rev-parse", "--git-common-dir"])
    listing = ask_git(repository_root, ["worktree", "list", "--porcelain"])
    if common_git_folder is None or listing is None:
        return []

    working_trees = []
    # An empty line ends the entry of each working tree. A path with a line
    # break is cut here, and leads_back_to then refuses a foreign folder at the
    # shorter path. The option -z would keep such a path whole, but git has it
    # only from 2.36.0 on.
    for entry in listing.split("\n\n"):
        lines = entry.split("\n")
        # A bare repository is in the list too, but it has no files to check.
        if not lines[0].startswith("worktree ") or "bare" in lines:
            continue
        folder = Path(lines[0].removeprefix("worktree "))
        if leads_back_to(repository_root / common_git_folder, folder):
            working_trees.append(folder)

    # Git looks for a repository in the folders above too, and a variable such
    # as GIT_DIR can name another one. A list without our own root is not ours.
    if not any(repository_root.samefile(tree) for tree in working_trees):
        return []
    return working_trees


def find_folder_to_check(input_text: str, repository_root: Path) -> Path:
    """Return the root of the working tree that the session works in.

    This is repository_root when the input names no folder inside a working
    tree of that repository, and when anything goes wrong on the way.
    """
    cwd = read_input_field(input_text, "cwd")
    if not isinstance(cwd, str):
        return repository_root
    session_folder = Path(cwd)
    try:
        if not session_folder.is_absolute() or not session_folder.is_dir():
            return repository_root
        session_folder = session_folder.resolve()
        working_trees = list_working_trees(repository_root)
        # A worktree of the desktop application lies inside the main checkout,
        # so both can hold the folder. Going upward finds the innermost first.
        for folder in [session_folder, *session_folder.parents]:
            for tree in working_trees:
                # The file system is asked, because one folder can have two
                # names: through a link, or in another letter case.
                if folder.samefile(tree):
                    # The path that git gave is returned, and not the one from
                    # the input, so that no text of the input becomes part of
                    # the command that is started.
                    return tree
    except (OSError, ValueError):
        # For example a name that is too long, a folder that may not be entered,
        # or a git that cannot start.
        return repository_root
    return repository_root


def run_checks(command: list[str], folder: Path) -> tuple[int, str]:
    """Run the check command in the folder and return its exit code and output.

    Standard error goes into the same stream as standard output, so the text
    stays in the order it was written and the failed step stays last.
    """
    try:
        # The command is given by a test, or is scripts/check.sh of a working tree
        # of this repository. The input only chooses which of these it is.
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
    hook_input = read_input()
    folder_to_check = find_folder_to_check(hook_input, REPOSITORY_ROOT)
    check_command = [str(folder_to_check / "scripts" / "check.sh")]
    sys.exit(main(hook_input, check_command, folder_to_check))
