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


# Stage 2: the image that runs. A slim Debian image with the Python version
# in backend/.python-version. Not Alpine: the runtime of the SDK needs the C
# library of Debian.
FROM python:3.13-slim-bookworm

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

# The runtime of the SDK, for the CPU of this image, in the version that the
# installed SDK names, as scripts/setup.sh does. It goes into a fixed folder
# and not into the cache folder of a user, because root downloads it here
# and another user runs the container. The SDK reads the same variable at
# start and finds it there.
#
# The SDK unpacks the runtime into a folder that only the user who unpacked
# it can enter. So the second command lets every user read the files and
# enter the folders. Without it the user that runs the container cannot see
# the runtime, and the product fails at start. It is in the same step as the
# download, because a step of its own would store every file a second time.
ENV COPILOT_CLI_EXTRACT_DIR=/product/copilot-runtime
RUN python -m copilot download-runtime --in-process \
    && chmod -R a+rX /product/copilot-runtime

# The license of the runtime, from the vendor's repository, at the tag of the
# runtime version. Its terms ask for a copy wherever the runtime goes. The
# SDK keeps the version in a module of its own; a missing file stops the
# build.
RUN python - <<'EOF'
import urllib.request

from copilot._cli_version import CLI_VERSION

address = (
    "https://raw.githubusercontent.com/github/copilot-cli/"
    f"v{CLI_VERSION}/LICENSE.md"
)
urllib.request.urlretrieve(address, "/product/copilot-runtime/LICENSE.md")
print(f"Saved the license of runtime {CLI_VERSION} from {address}")
EOF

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
