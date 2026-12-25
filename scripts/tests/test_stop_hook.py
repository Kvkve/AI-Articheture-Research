import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import stop_hook
from stop_hook import MAX_MESSAGE_CHARACTERS, main

# Fake check commands, so the tests do not run the real checks.
PASSING_CHECK = [sys.executable, "-c", "print('all checks passed')"]
FAILING_CHECK = [
    sys.executable,
    "-c",
    "print('step failed: ruff'); raise SystemExit(1)",
]
# The two streams take turns. Joining all of standard output with all of
# standard error afterwards would put "third" before "second".
MIXED_STREAMS_PROGRAM = """
import sys
print("first on stdout", flush=True)
print("second on stderr", file=sys.stderr, flush=True)
print("third on stdout", flush=True)
print("step failed: mypy", file=sys.stderr)
raise SystemExit(1)
"""
MIXED_STREAMS_FAILING_CHECK = [sys.executable, "-c", MIXED_STREAMS_PROGRAM]
MISSING_CHECK = ["/no/such/folder/check.sh"]
LONG_FAILING_CHECK = [
    sys.executable,
    "-c",
    "print('x' * 20000); print('step failed: pytest'); raise SystemExit(1)",
]


def test_passing_checks_allow_stop_and_print_nothing(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main('{"stop_hook_active": false}', PASSING_CHECK)

    captured = capsys.readouterr()
    assert exit_code == 0
    assert captured.out == ""
    assert captured.err == ""


def test_failing_checks_block_stop_on_first_try(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main('{"stop_hook_active": false}', FAILING_CHECK)

    captured = capsys.readouterr()
    assert exit_code == 2
    assert "step failed: ruff" in captured.err


def test_failing_checks_do_not_block_again_when_hook_is_active(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main('{"stop_hook_active": true}', FAILING_CHECK)

    captured = capsys.readouterr()
    assert exit_code == 1
    assert "step failed: ruff" in captured.err


@pytest.mark.parametrize("input_text", ["", "not json", "[1, 2]", '{"other": 1}'])
def test_missing_or_invalid_input_counts_as_first_try(
    input_text: str, capsys: pytest.CaptureFixture[str]
) -> None:
    exit_code = main(input_text, FAILING_CHECK)

    captured = capsys.readouterr()
    assert exit_code == 2
    assert "step failed: ruff" in captured.err


def test_long_output_is_cut_to_its_end(capsys: pytest.CaptureFixture[str]) -> None:
    exit_code = main('{"stop_hook_active": false}', LONG_FAILING_CHECK)

    captured = capsys.readouterr()
    assert exit_code == 2
    assert len(captured.err) <= MAX_MESSAGE_CHARACTERS
    assert captured.err.rstrip().endswith("step failed: pytest")


def test_output_keeps_the_order_it_was_written_in(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main('{"stop_hook_active": false}', MIXED_STREAMS_FAILING_CHECK)

    message = capsys.readouterr().err
    assert exit_code == 2
    first = message.index("first on stdout")
    second = message.index("second on stderr")
    third = message.index("third on stdout")
    assert first < second < third
    assert message.rstrip().endswith("step failed: mypy")


def test_check_command_that_cannot_start_blocks_stop(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main('{"stop_hook_active": false}', MISSING_CHECK)

    message = capsys.readouterr().err
    assert exit_code == 2
    assert "could not be started" in message
    assert "/no/such/folder/check.sh" in message


def test_message_tells_the_agent_what_to_do(
    capsys: pytest.CaptureFixture[str],
) -> None:
    exit_code = main('{"stop_hook_active": false}', FAILING_CHECK)

    message = capsys.readouterr().err
    assert exit_code == 2
    assert "do not edit tests, check settings or the owner's code" in message
    assert "stop and explain" in message


# From here on: which folder the hook checks. The tests use the real git on
# repositories in a temporary folder.


@pytest.fixture
def git(monkeypatch: pytest.MonkeyPatch) -> str:
    """Return the path of git, and hide the settings of this computer from it."""
    program = shutil.which("git")
    if program is None:
        pytest.skip("git is not installed on this computer")
    for name in list(os.environ):
        if name.startswith("GIT_"):
            monkeypatch.delenv(name)
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", os.devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.invalid")
    return program


def run_git(git: str, folder: Path, *arguments: str) -> None:
    # The program is the git of this computer, and the tests fix the arguments.
    subprocess.run(  # noqa: S603
        [git, *arguments], cwd=folder, check=True, capture_output=True
    )


def add_worktree(git: str, repository: Path, worktree: Path) -> None:
    # With no --detach git makes a branch with the name of the folder, and the
    # name of a branch cannot hold a space.
    run_git(git, repository, "worktree", "add", "--detach", str(worktree))


def write_check_script(repository: Path, text: str, exit_code: int) -> None:
    """Write a small scripts/check.sh that prints a text and its working folder."""
    script = repository / "scripts" / "check.sh"
    script.write_text(
        f'#!/bin/sh\necho "{text}"\necho "running in $(pwd -P)"\nexit {exit_code}\n'
    )
    script.chmod(0o755)


def make_repository(git: str, folder: Path) -> Path:
    """Make a repository with one commit, which holds a copy of the hook."""
    (folder / "scripts").mkdir(parents=True)
    shutil.copy(stop_hook.__file__, folder / "scripts" / "stop_hook.py")
    write_check_script(folder, "the first check script", exit_code=0)
    run_git(git, folder, "init")
    run_git(git, folder, "add", ".")
    run_git(git, folder, "commit", "-m", "First commit")
    return folder


@pytest.fixture
def main_checkout(git: str, tmp_path: Path) -> Path:
    return make_repository(git, tmp_path / "main checkout")


@pytest.fixture
def session_worktree(git: str, main_checkout: Path) -> Path:
    """A worktree where the desktop application of Claude Code puts it."""
    worktree = main_checkout / ".claude" / "worktrees" / "some-session"
    add_worktree(git, main_checkout, worktree)
    return worktree


def find_folder(cwd: Path, repository_root: Path) -> Path:
    input_text = json.dumps({"cwd": str(cwd)})
    return stop_hook.find_folder_to_check(input_text, repository_root)


@pytest.mark.parametrize("name", ["linked", "arbre lié"])
def test_worktree_outside_the_main_checkout_is_checked(
    name: str, git: str, main_checkout: Path, tmp_path: Path
) -> None:
    worktree = tmp_path / name
    add_worktree(git, main_checkout, worktree)

    assert find_folder(worktree, main_checkout) == worktree.resolve()


def test_worktree_inside_the_main_checkout_is_checked(
    main_checkout: Path, session_worktree: Path
) -> None:
    folder = find_folder(session_worktree, main_checkout)

    assert folder == session_worktree.resolve()


def test_folder_inside_a_worktree_gives_the_root_of_the_worktree(
    main_checkout: Path, session_worktree: Path
) -> None:
    folder = find_folder(session_worktree / "scripts", main_checkout)

    assert folder == session_worktree.resolve()


@pytest.mark.parametrize("inside", [".", "scripts", ".claude/worktrees"])
def test_main_checkout_is_checked_when_the_session_works_there(
    inside: str, main_checkout: Path, session_worktree: Path
) -> None:
    # The hook of the worktree is asked, so that its own root, which is the
    # answer when nothing is found, is not the right answer here.
    folder = find_folder(main_checkout / inside, session_worktree)

    assert folder == main_checkout.resolve()


def test_folder_outside_every_working_tree_is_not_checked(
    main_checkout: Path, session_worktree: Path, tmp_path: Path
) -> None:
    # The name starts with the name of the main checkout: only whole names of
    # folders count. The hook of the worktree is asked, so that the main checkout
    # is a wrong answer.
    outside = tmp_path / "main checkout of another project"
    outside.mkdir()

    assert find_folder(outside, session_worktree) == session_worktree


def test_another_repository_is_not_checked(
    git: str, main_checkout: Path, tmp_path: Path
) -> None:
    other = make_repository(git, tmp_path / "other")

    assert find_folder(other, main_checkout) == main_checkout


@pytest.mark.parametrize(
    "input_text",
    [
        "",
        "not json",
        "[1, 2]",
        '{"other": 1}',
        '{"cwd": 1}',
        '{"cwd": ""}',
        '{"cwd": "/no/such/folder"}',
        # Texts that JSON allows and that no path can hold.
        '{"cwd": "/\\u0000"}',
        '{"cwd": "/\\ud800"}',
    ],
)
def test_input_that_names_no_folder_gives_the_root_of_the_hook(
    input_text: str, main_checkout: Path
) -> None:
    folder = stop_hook.find_folder_to_check(input_text, main_checkout)

    assert folder == main_checkout


def test_relative_folder_is_not_checked(
    main_checkout: Path, session_worktree: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(session_worktree)

    assert find_folder(Path("scripts"), main_checkout) == main_checkout


def test_hook_outside_every_repository_checks_its_own_root(
    git: str, tmp_path: Path
) -> None:
    no_repository = tmp_path / "no repository"
    (no_repository / "scripts").mkdir(parents=True)

    assert find_folder(no_repository / "scripts", no_repository) == no_repository


def test_repository_around_the_root_of_the_hook_is_not_checked(
    main_checkout: Path,
) -> None:
    # Git finds the repository above this folder, but it is not the hook's own.
    no_repository = main_checkout / "unpacked"
    no_repository.mkdir()

    assert find_folder(main_checkout, no_repository) == no_repository


def test_bare_repository_is_not_checked(
    git: str, main_checkout: Path, tmp_path: Path
) -> None:
    bare = tmp_path / "bare"
    run_git(git, tmp_path, "clone", "--bare", str(main_checkout), str(bare))
    worktree = tmp_path / "worktree of the bare repository"
    add_worktree(git, bare, worktree)

    assert find_folder(bare, worktree) == worktree


def test_missing_git_gives_the_root_of_the_hook(
    main_checkout: Path,
    session_worktree: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    empty_folder = tmp_path / "no programs"
    empty_folder.mkdir()
    monkeypatch.setenv("PATH", str(empty_folder))

    assert find_folder(session_worktree, main_checkout) == main_checkout


def test_failing_git_gives_the_root_of_the_hook(
    main_checkout: Path, session_worktree: Path
) -> None:
    # Without this file git does not take the folder for a repository.
    (main_checkout / ".git" / "HEAD").unlink()

    assert find_folder(session_worktree, main_checkout) == main_checkout


def test_worktree_is_found_through_a_symbolic_link(
    main_checkout: Path, session_worktree: Path, tmp_path: Path
) -> None:
    link = tmp_path / "link"
    link.symlink_to(session_worktree, target_is_directory=True)

    assert find_folder(link, main_checkout) == session_worktree.resolve()


def test_message_with_a_long_folder_name_stays_within_the_limit() -> None:
    folder = Path("/" + "long name/" * 1000 + "the end of the name")

    message = stop_hook.build_message("x" * 20000 + "step failed: pytest", folder)

    assert len(message) <= MAX_MESSAGE_CHARACTERS
    assert "the end of the name" in message
    assert message.endswith("step failed: pytest")


def run_hook(
    repository: Path, input_fields: dict[str, object]
) -> subprocess.CompletedProcess[str]:
    """Start the copy of the hook in the repository, as Claude Code starts it."""
    hook = repository / "scripts" / "stop_hook.py"
    # The program is this Python, and the script is the copy that the test made.
    return subprocess.run(  # noqa: S603
        [sys.executable, str(hook)],
        cwd=repository,
        input=json.dumps(input_fields),
        capture_output=True,
        text=True,
        check=False,
    )


def test_hook_runs_the_failing_check_of_the_worktree(
    main_checkout: Path, session_worktree: Path
) -> None:
    write_check_script(main_checkout, "check of the main checkout", exit_code=0)
    write_check_script(session_worktree, "check of the worktree", exit_code=1)

    result = run_hook(main_checkout, {"cwd": str(session_worktree / "scripts")})

    worktree = session_worktree.resolve()
    assert result.returncode == 2
    assert f"failed in the folder {worktree}." in result.stderr
    assert f"check of the worktree\nrunning in {worktree}\n" in result.stderr


def test_hook_does_not_run_the_failing_check_of_the_main_checkout(
    main_checkout: Path, session_worktree: Path
) -> None:
    write_check_script(main_checkout, "check of the main checkout", exit_code=1)
    write_check_script(session_worktree, "check of the worktree", exit_code=0)

    result = run_hook(main_checkout, {"cwd": str(session_worktree)})

    assert result.returncode == 0
    assert result.stdout == ""
    assert result.stderr == ""


def test_hook_with_no_cwd_runs_the_check_of_its_own_repository(
    main_checkout: Path, session_worktree: Path
) -> None:
    write_check_script(main_checkout, "check of the main checkout", exit_code=1)
    write_check_script(session_worktree, "check of the worktree", exit_code=0)

    result = run_hook(main_checkout, {"stop_hook_active": False})

    root = main_checkout.resolve()
    assert result.returncode == 2
    assert f"check of the main checkout\nrunning in {root}\n" in result.stderr


def test_hook_does_not_block_a_second_time_for_a_worktree(
    main_checkout: Path, session_worktree: Path
) -> None:
    write_check_script(session_worktree, "check of the worktree", exit_code=1)

    result = run_hook(
        main_checkout, {"cwd": str(session_worktree), "stop_hook_active": True}
    )

    assert result.returncode == 1
    assert "check of the worktree" in result.stderr


def test_hook_does_not_start_the_check_of_another_repository(
    git: str, main_checkout: Path, tmp_path: Path
) -> None:
    other = make_repository(git, tmp_path / "other")
    write_check_script(main_checkout, "check of the main checkout", exit_code=1)
    started = other / "started"
    check_script = other / "scripts" / "check.sh"
    check_script.write_text(f'#!/bin/sh\ntouch "{started}"\n')

    result = run_hook(main_checkout, {"cwd": str(other)})

    assert result.returncode == 2
    assert "check of the main checkout" in result.stderr
    assert not started.exists()


# From here on: whatever the input is, a check runs.

TOO_LONG_FOLDER = "/" + "a" * 100_000


def test_folder_name_that_is_too_long_gives_the_root_of_the_hook(
    main_checkout: Path,
) -> None:
    assert find_folder(Path(TOO_LONG_FOLDER), main_checkout) == main_checkout


@pytest.mark.skipif(os.geteuid() == 0, reason="root may enter every folder")
def test_folder_that_may_not_be_entered_gives_the_root_of_the_hook(
    main_checkout: Path, tmp_path: Path
) -> None:
    closed = tmp_path / "closed"
    (closed / "inside").mkdir(parents=True)
    closed.chmod(0)
    try:
        folder = find_folder(closed / "inside", main_checkout)
    finally:
        closed.chmod(0o755)

    assert folder == main_checkout


@pytest.mark.parametrize(
    "value",
    [
        pytest.param("[" * 200_000 + "]" * 200_000, id="nested very deep"),
        pytest.param("1" * 5_000, id="very long number"),
    ],
)
def test_json_that_python_cannot_read_counts_as_no_input(
    value: str, main_checkout: Path
) -> None:
    input_text = f'{{"stop_hook_active": true, "other": {value}}}'

    folder = stop_hook.find_folder_to_check(input_text, main_checkout)

    assert folder == main_checkout
    # Code 1 would mean that "stop_hook_active" was read as true.
    assert main(input_text, FAILING_CHECK) == 2


def test_hook_runs_its_own_check_when_the_folder_name_is_too_long(
    main_checkout: Path,
) -> None:
    write_check_script(main_checkout, "check of the main checkout", exit_code=1)

    result = run_hook(main_checkout, {"cwd": TOO_LONG_FOLDER})

    assert result.returncode == 2
    assert "check of the main checkout" in result.stderr


def test_hook_runs_its_own_check_when_the_input_is_not_valid_text(
    main_checkout: Path,
) -> None:
    write_check_script(main_checkout, "check of the main checkout", exit_code=1)
    hook = main_checkout / "scripts" / "stop_hook.py"
    # In some locales Python reads any byte as text. This makes it strict in all
    # of them, so that a hook that reads its input as text always fails here.
    environment = {**os.environ, "PYTHONIOENCODING": "utf-8:strict"}

    # The program is this Python, and the script is the copy that the test made.
    result = subprocess.run(  # noqa: S603
        [sys.executable, str(hook)],
        input=b"\xff",
        capture_output=True,
        check=False,
        env=environment,
    )

    assert result.returncode == 2
    assert b"check of the main checkout" in result.stderr


# From here on: git still lists a path, but the folder there is not, or is no
# longer, a working tree of the hook's own repository.


def write_foreign_check(folder: Path) -> Path:
    """Write a scripts/check.sh that must not run. Return the file it would make."""
    started = folder / "started"
    script = folder / "scripts" / "check.sh"
    script.parent.mkdir(parents=True, exist_ok=True)
    script.write_text(f'#!/bin/sh\ntouch "{started}"\n')
    script.chmod(0o755)
    return started


def assert_hook_checks_only_its_own_root(
    repository: Path, cwd: Path, started: Path
) -> None:
    write_check_script(repository, "check of the hook's own root", exit_code=1)

    result = run_hook(repository, {"cwd": str(cwd)})

    assert not started.exists()
    assert result.returncode == 2
    assert "check of the hook's own root" in result.stderr


def test_hook_does_not_check_an_ordinary_folder_at_the_path_of_a_worktree(
    main_checkout: Path, session_worktree: Path
) -> None:
    shutil.rmtree(session_worktree)
    started = write_foreign_check(session_worktree)

    assert_hook_checks_only_its_own_root(main_checkout, session_worktree, started)


def test_hook_does_not_check_another_repository_at_the_path_of_a_worktree(
    git: str, main_checkout: Path, session_worktree: Path
) -> None:
    shutil.rmtree(session_worktree)
    make_repository(git, session_worktree)
    started = write_foreign_check(session_worktree)

    assert_hook_checks_only_its_own_root(main_checkout, session_worktree, started)


@pytest.mark.parametrize("cwd_is_the_link", [True, False])
def test_hook_does_not_follow_a_link_at_the_path_of_a_worktree(
    cwd_is_the_link: bool,
    git: str,
    main_checkout: Path,
    session_worktree: Path,
    tmp_path: Path,
) -> None:
    other = make_repository(git, tmp_path / "other")
    started = write_foreign_check(other)
    shutil.rmtree(session_worktree)
    session_worktree.symlink_to(other, target_is_directory=True)
    cwd = session_worktree if cwd_is_the_link else other

    assert_hook_checks_only_its_own_root(main_checkout, cwd, started)


def test_hook_does_not_check_a_repository_at_a_path_cut_at_a_line_break(
    git: str, main_checkout: Path, tmp_path: Path
) -> None:
    add_worktree(git, main_checkout, tmp_path / "victim\nrest")
    victim = make_repository(git, tmp_path / "victim")
    started = write_foreign_check(victim)

    assert_hook_checks_only_its_own_root(main_checkout, victim, started)


def test_hook_of_a_copied_repository_does_not_check_a_worktree_of_the_original(
    git: str, main_checkout: Path, tmp_path: Path
) -> None:
    worktree = tmp_path / "worktree of the original"
    add_worktree(git, main_checkout, worktree)
    started = write_foreign_check(worktree)
    copy = tmp_path / "copy"
    shutil.copytree(main_checkout, copy)

    assert_hook_checks_only_its_own_root(copy, worktree, started)


def test_hook_does_not_check_an_empty_folder_at_the_path_of_a_worktree(
    main_checkout: Path, session_worktree: Path
) -> None:
    shutil.rmtree(session_worktree)
    session_worktree.mkdir()
    write_check_script(main_checkout, "check of the main checkout", exit_code=1)

    result = run_hook(main_checkout, {"cwd": str(session_worktree)})

    assert result.returncode == 2
    assert "check of the main checkout" in result.stderr
    assert "could not be started" not in result.stderr


@pytest.mark.skipif(
    not hasattr(os, "mkfifo"), reason="this system cannot make a pipe with a name"
)
def test_hook_does_not_wait_for_a_pipe_at_the_path_of_a_worktree(
    main_checkout: Path, session_worktree: Path
) -> None:
    shutil.rmtree(session_worktree)
    session_worktree.mkdir()
    try:
        os.mkfifo(session_worktree / ".git")
    except OSError as error:
        pytest.skip(f"this disk cannot hold a pipe with a name: {error}")
    write_check_script(main_checkout, "check of the main checkout", exit_code=1)
    hook = main_checkout / "scripts" / "stop_hook.py"

    # Nobody writes into the pipe, so a program that reads it waits for ever.
    # The program is this Python, and the script is the copy that the test made.
    result = subprocess.run(  # noqa: S603
        [sys.executable, str(hook)],
        input=json.dumps({"cwd": str(session_worktree)}),
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )

    assert result.returncode == 2
    assert "check of the main checkout" in result.stderr


def test_main_checkout_that_is_marked_as_bare_is_not_checked(
    git: str, main_checkout: Path, session_worktree: Path
) -> None:
    # Its ".git" does lead back, so only the label "bare" of git keeps it out.
    run_git(git, main_checkout, "config", "core.bare", "true")

    assert find_folder(main_checkout, session_worktree) == session_worktree


def test_broken_worktree_does_not_hide_the_other_worktrees(
    git: str, main_checkout: Path, session_worktree: Path, tmp_path: Path
) -> None:
    broken = tmp_path / "broken"
    add_worktree(git, main_checkout, broken)
    (broken / ".git").write_text("gitdir: /no/such/folder\n")

    assert find_folder(broken, main_checkout) == main_checkout
    assert find_folder(session_worktree, main_checkout) == session_worktree.resolve()


def test_worktree_with_a_relative_path_to_its_repository_is_checked(
    main_checkout: Path, session_worktree: Path
) -> None:
    # Newer versions of git write such a path when a setting asks for it.
    git_file = session_worktree / ".git"
    target = Path(git_file.read_text().removeprefix("gitdir: ").strip())
    relative = os.path.relpath(target, session_worktree.resolve())
    git_file.write_text(f"gitdir: {relative}\n")

    assert find_folder(session_worktree, main_checkout) == session_worktree.resolve()


# From here on: one folder with two names, and a git that does not work.


def test_worktree_is_found_when_its_name_is_in_another_letter_case(
    main_checkout: Path, session_worktree: Path
) -> None:
    other_case = session_worktree.with_name(session_worktree.name.upper())
    if not other_case.exists():
        pytest.skip("this disk treats upper and lower case as different names")

    folder = find_folder(other_case, main_checkout)

    assert folder.samefile(session_worktree)
    # The name is the one that git has, and not the one of the input.
    assert folder == session_worktree.resolve()


def test_worktree_is_found_when_the_root_of_the_hook_is_a_symbolic_link(
    main_checkout: Path, session_worktree: Path, tmp_path: Path
) -> None:
    link = tmp_path / "link"
    link.symlink_to(main_checkout, target_is_directory=True)

    assert find_folder(session_worktree, link) == session_worktree.resolve()


def put_stand_in_for_git_on_path(
    text: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    programs = tmp_path / "programs"
    programs.mkdir()
    stand_in = programs / "git"
    stand_in.write_text(text)
    stand_in.chmod(0o755)
    monkeypatch.setenv("PATH", str(programs))


def test_answer_of_a_git_that_fails_is_not_used(
    git: str,
    main_checkout: Path,
    session_worktree: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # It prints the right answers of the real git, and then reports a failure.
    text = f'#!/bin/sh\n"{git}" "$@"\nexit 1\n'
    put_stand_in_for_git_on_path(text, tmp_path, monkeypatch)

    assert find_folder(session_worktree, main_checkout) == main_checkout


def test_way_back_from_a_git_that_fails_is_not_used(
    git: str,
    main_checkout: Path,
    session_worktree: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The list is right. Only the look at the way back prints the right answer
    # and then reports a failure.
    text = (
        f'#!/bin/sh\n"{git}" "$@"\ncase "$*" in *--resolve-git-dir*) exit 1 ;; esac\n'
    )
    put_stand_in_for_git_on_path(text, tmp_path, monkeypatch)

    assert find_folder(session_worktree, main_checkout) == main_checkout


def test_git_that_cannot_start_gives_the_root_of_the_hook(
    main_checkout: Path,
    session_worktree: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    put_stand_in_for_git_on_path("#!/no/such/interpreter\n", tmp_path, monkeypatch)

    assert find_folder(session_worktree, main_checkout) == main_checkout
