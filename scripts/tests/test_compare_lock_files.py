from compare_lock_files import find_problems


def make_lock_text(*packages: tuple[str, str]) -> str:
    entries = [
        f'[[package]]\nname = "{name}"\nversion = "{version}"\n'
        for name, version in packages
    ]
    return "version = 1\n\n" + "\n".join(entries)


def test_the_same_versions_pass() -> None:
    text = make_lock_text(("fastapi", "0.165.0"), ("pydantic", "2.14.4"))

    assert find_problems(text, text) == []


def test_another_version_fails_and_names_both() -> None:
    backend = make_lock_text(("fastapi", "0.168.5"), ("pydantic", "2.14.4"))
    evaluation = make_lock_text(("fastapi", "0.165.0"), ("pydantic", "2.14.4"))

    [problem] = find_problems(backend, evaluation)

    assert problem == (
        "fastapi: 0.168.5 in backend/uv.lock, 0.165.0 in evaluation/uv.lock"
    )


def test_a_package_of_one_file_only_passes() -> None:
    backend = make_lock_text(("playwright", "1.63.0"))
    evaluation = make_lock_text(("inspect-ai", "0.3.298"))

    assert find_problems(backend, evaluation) == []


def test_the_named_exception_may_differ() -> None:
    backend = make_lock_text(("python-dateutil", "4.0.0"))
    evaluation = make_lock_text(("python-dateutil", "2.9.0.post0"))

    assert find_problems(backend, evaluation) == []


def test_a_second_version_in_one_file_fails() -> None:
    backend = make_lock_text(("httpx", "0.28.1"))
    evaluation = make_lock_text(("httpx", "0.28.1"), ("httpx", "0.29.0"))

    [problem] = find_problems(backend, evaluation)

    assert "0.28.1, 0.29.0 in evaluation/uv.lock" in problem
