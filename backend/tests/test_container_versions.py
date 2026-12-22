# The Dockerfile names the Node and Python versions by hand, in its FROM
# lines. Development and the checks on GitHub read them from frontend/.nvmrc
# and backend/.python-version. These tests fail when the two places differ,
# so that the image is never built with other versions than the ones that
# were tested. They read the files only: they need no Docker.
#
# The Dockerfile also names a version of uv. No other file of the repository
# names one, so there is nothing to compare it with.
#
# The last test checks one flag of the command that starts the container,
# for the same reason: the image must run as the browser test ran.
import re
from pathlib import Path

import pytest

REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
DOCKERFILE = REPOSITORY_ROOT / "Dockerfile"
NODE_VERSION_FILE = REPOSITORY_ROOT / "frontend" / ".nvmrc"
PYTHON_VERSION_FILE = REPOSITORY_ROOT / "backend" / ".python-version"


def version_in_dockerfile(image: str) -> str:
    # A FROM line such as "FROM --platform=$BUILDPLATFORM node:22-bookworm-slim
    # AS page". The version is the part of the tag before the first "-".
    pattern = rf"^FROM\s+(?:--\S+\s+)*{image}:([^-\s]+)"
    found = re.search(pattern, DOCKERFILE.read_text(), flags=re.MULTILINE)
    if found is None:
        # Without this, a Dockerfile of another shape would let the test pass
        # with nothing compared.
        pytest.fail(f"Found no 'FROM {image}:<version>' line in {DOCKERFILE}.")
    return found.group(1)


def test_node_version_matches_nvmrc() -> None:
    in_dockerfile = version_in_dockerfile("node")
    in_file = NODE_VERSION_FILE.read_text().strip()

    assert in_dockerfile == in_file, (
        f"The Dockerfile names Node {in_dockerfile}, but {NODE_VERSION_FILE} "
        f"names {in_file}. Make {DOCKERFILE} and {NODE_VERSION_FILE} the same."
    )


def test_python_version_matches_python_version_file() -> None:
    in_dockerfile = version_in_dockerfile("python")
    in_file = PYTHON_VERSION_FILE.read_text().strip()

    assert in_dockerfile == in_file, (
        f"The Dockerfile names Python {in_dockerfile}, but {PYTHON_VERSION_FILE} "
        f"names {in_file}. Make {DOCKERFILE} and {PYTHON_VERSION_FILE} the same."
    )


def test_the_container_starts_uvicorn_without_its_server_header() -> None:
    # The browser test of the product starts uvicorn with this flag, and shows
    # that the page then carries one Server header, the empty one of the
    # product. This keeps the container the same as that test.
    #
    # Docker runs the last CMD of a file. With exactly one CMD line, the line
    # that this test reads is the line that starts the container.
    commands = re.findall(r"^CMD\s+(.+)$", DOCKERFILE.read_text(), flags=re.MULTILINE)
    if len(commands) != 1:
        pytest.fail(f"Found {len(commands)} CMD lines in {DOCKERFILE}, not one.")

    assert "app.product:create_product" in commands[0]
    assert '"--no-server-header"' in commands[0]
