#!/usr/bin/env python3
"""Check that evaluation/uv.lock holds the package versions of backend/uv.lock.

The evaluation measures the agent of the product, so the agent must run on the
same packages there. uv does not notice when the two files drift apart: after a
change to the backend's file alone, "uv lock --check" still passes in evaluation/.
Uses the standard library only, so it runs before any dependency is installed.
"""

import sys
import tomllib
from pathlib import Path

BACKEND_LOCK_FILE = "backend/uv.lock"
EVALUATION_LOCK_FILE = "evaluation/uv.lock"

# The packages that may differ, each with the reason.
ALLOWED_DIFFERENCES = {
    "python-dateutil": "aiobotocore and botocore, which Inspect brings, need a "
    "version below 3, and the product runs on a newer one.",
}


def read_versions(lock_text: str) -> dict[str, set[str]]:
    """Return the versions of each package. A lock file can hold more than one."""
    versions: dict[str, set[str]] = {}
    for package in tomllib.loads(lock_text)["package"]:
        # uv leaves the version out for a package whose version is not fixed.
        version = package.get("version", "no version")
        versions.setdefault(package["name"], set()).add(version)
    return versions


def find_problems(backend_text: str, evaluation_text: str) -> list[str]:
    """Return one message per package whose versions differ."""
    backend = read_versions(backend_text)
    evaluation = read_versions(evaluation_text)
    problems: list[str] = []
    for name in sorted(backend.keys() & evaluation.keys()):
        if name in ALLOWED_DIFFERENCES or backend[name] == evaluation[name]:
            continue
        problems.append(
            f"{name}: {', '.join(sorted(backend[name]))} in {BACKEND_LOCK_FILE}, "
            f"{', '.join(sorted(evaluation[name]))} in {EVALUATION_LOCK_FILE}"
        )
    return problems


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    problems = find_problems(
        (root / BACKEND_LOCK_FILE).read_text(encoding="utf-8"),
        (root / EVALUATION_LOCK_FILE).read_text(encoding="utf-8"),
    )
    for problem in problems:
        print(problem)
    if problems:
        return 1
    print("The two lock files have the same versions, except for:")
    for name, reason in ALLOWED_DIFFERENCES.items():
        print(f"- {name}: {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
