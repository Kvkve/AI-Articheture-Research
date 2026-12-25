# syntax=docker/dockerfile:1
#
# One image that holds the whole product: the backend, the built page, and
# the runtime of the Copilot SDK. The build context is the repository root,
# because the build needs both frontend/ and backend/.
#
# Build, for the CPU that Azure Container Apps runs, or for the CPU of an
# Apple computer:
#   docker build --platform linux/amd64 -t ai-agent-platform:amd64 .
#   docker build --platform linux/arm64 -t ai-agent-platform:arm64 .
#
# The image holds no key and no data. The keys come from the environment when
# a container starts, and the data lives in the folder /data, which a volume
# can hold:
#   docker run -p 8000:8000 -v ai-agent-platform-data:/data \
#     -e POC_TOKEN_SECRET_KEY -e POC_MODEL_API_KEY ai-agent-platform:arm64


# Stage 1: build the page. The Node version is the one in frontend/.nvmrc.
# The built page is plain files that any CPU can serve, so this stage runs on
# the CPU of the machine that builds. That keeps it fast when the image is
# for another CPU.
FROM --platform=$BUILDPLATFORM node:22-bookworm-slim AS page

WORKDIR /build/frontend
# The lock file first and alone, so that a change to the code reuses the
# installed packages from the cache of an earlier build.
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build


# Stage 2: Python with the packages of the backend. The two stages after it
# start from here. A slim Debian image with the Python version in
# backend/.python-version. Not Alpine: the runtime of the SDK needs the C
# library of Debian.
FROM python:3.13-slim-bookworm AS packages

# The ODBC driver inside the Python package mssql-python, which connects to
# Azure SQL Database, needs three system libraries that the slim image lacks.
# The lists of packages are removed in the same step, so the image does not
# keep them.
RUN apt-get update \
    && apt-get install --yes --no-install-recommends \
        libltdl7 libkrb5-3 libgssapi-krb5-2 \
    && rm -rf /var/lib/apt/lists/*

# The defaults of the settings in this image. Each one can be changed with
# -e when a container starts.
# - The database file and the session files are both under /data, so one
#   volume holds all the data.
# - uvicorn reads its host and port from these two variables. 0.0.0.0 makes
#   it answer calls from outside the container.
# - Python writes the log at once, so that it shows while the product runs.
ENV POC_DATABASE_FILE=/data/app.db \
    POC_SESSION_DIRECTORY=/data/sessions \
    POC_BUILT_PAGE_FOLDER=/product/page \
    UVICORN_HOST=0.0.0.0 \
    UVICORN_PORT=8000 \
    PYTHONUNBUFFERED=1 \
    PATH=/product/backend/.venv/bin:$PATH

WORKDIR /product/backend

# The Python packages, from backend/uv.lock only, without the packages that
# only the tests and the checks need. uv is lent to this one step from its
# official image, so the image that runs does not hold it. It uses the
# Python of this image and downloads none. It keeps no cache of the
# packages, which would put every package into the image a second time.
COPY backend/pyproject.toml backend/uv.lock backend/.python-version ./
RUN --mount=from=ghcr.io/astral-sh/uv:0.13.10,source=/uv,target=/bin/uv \
    UV_PYTHON_DOWNLOADS=never UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 \
    UV_NO_CACHE=1 \
    uv sync --locked --no-dev


# Stage 3: the release package of the SDK's runtime, for the CPU of this image,
# in the version that the installed SDK names, with the list of checksums of
# the release. The package is downloaded one time, and the last stage takes two
# things from it: the runtime, and the license file, which the SDK leaves out
# when it unpacks the runtime. The files lie in folders as the SDK expects
# them below a base address. This stage does not check them. The SDK does, in
# the last stage.
FROM packages AS runtime-package
RUN python - <<'EOF'
import urllib.request
from pathlib import Path

from copilot._cli_version import (
    CLI_VERSION,
    get_checksums_url,
    get_download_url,
    get_release_asset_name,
    get_runtime_platform,
)

package_name = get_release_asset_name(CLI_VERSION, get_runtime_platform())
folder = Path("/release") / f"v{CLI_VERSION}"
folder.mkdir(parents=True)
urllib.request.urlretrieve(get_checksums_url(CLI_VERSION), folder / "SHA256SUMS.txt")
urllib.request.urlretrieve(
    get_download_url(CLI_VERSION, package_name), folder / package_name
)
print(f"Downloaded {package_name}")
EOF


# Stage 4: the image that runs.
FROM packages

# The runtime of the SDK and its license, from the package of stage 3. The
# package is lent to this one step, so the image does not hold it. The runtime
# goes into a fixed folder and not into the cache folder of a user, because
# root unpacks it here and another user runs the container. The SDK reads
# COPILOT_CLI_EXTRACT_DIR at start and finds it there.
#
# The first command is the one of scripts/setup.sh. The base address points it
# to the lent folder. It compares the package with the list of checksums, and
# stops the build when they differ. The address is set for this command only:
# a container must not see it.
#
# The second command takes the license file out of the package that has just
# been checked, and stops the build when the file is missing. The terms of the
# runtime ask for a copy wherever it goes. Two other places were weighed. The
# text in the vendor's repository differs in part 8. The small package of the
# same release holds the same file, but its version and its checksum would
# have to be written here by hand, and moved by hand with the SDK.
#
# The SDK unpacks the runtime into a folder that only the user who unpacked
# it can enter. So the last command lets every user read the files and enter
# the folders. Without it the user that runs the container cannot see the
# runtime, and the product fails at start. It is in the same step, because a
# step of its own would store every file a second time.
ENV COPILOT_CLI_EXTRACT_DIR=/product/copilot-runtime
RUN --mount=from=runtime-package,source=/release,target=/release \
    COPILOT_CLI_DOWNLOAD_BASE_URL=file:///release \
        python -m copilot download-runtime --in-process \
    && tar --extract --gzip --file /release/*/*.tgz \
        --directory /product/copilot-runtime --strip-components=1 \
        package/LICENSE.md \
    && chmod -R a+rX /product/copilot-runtime

# The code of the backend and the built page. They come last, because they
# change most often.
COPY backend/app ./app
COPY --from=page /build/frontend/dist /product/page

# The container runs as a user that is not root. Its home folder is where
# the runtime keeps its own state. It can write to /data and to its home
# folder. It cannot change the code, the packages or the runtime.
RUN useradd --create-home --uid 10001 product \
    && mkdir /data \
    && chown product /data
USER product

# The runtime is in the image, so a container must never download it.
ENV COPILOT_SKIP_CLI_DOWNLOAD=1

EXPOSE 8000
# --no-server-header: uvicorn would put its own "Server: uvicorn" in front of
# the headers of the product, next to the empty Server header that
# backend/app/product.py sends, so the response would name the server.
# backend/tests/test_container_versions.py checks that the flag is here.
CMD ["uvicorn", "--factory", "app.product:create_product", "--no-server-header"]
