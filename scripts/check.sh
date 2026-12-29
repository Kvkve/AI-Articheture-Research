#!/usr/bin/env bash
# Run every automatic check of the project. This is the one command to run.
# It stops at the first failure. It installs nothing: run scripts/setup.sh first.
set -euo pipefail

repository_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
backend="$repository_root/backend"
frontend="$repository_root/frontend"
evaluation="$repository_root/evaluation"

if [[ ! -d "$backend/.venv" || ! -d "$frontend/node_modules" || ! -d "$evaluation/.venv" ]]; then
  echo "check.sh: dependencies are not installed. Run scripts/setup.sh first." >&2
  exit 1
fi

current_step=""
report_failure() {
  echo "check.sh: FAILED at step: $current_step" >&2
}
trap report_failure ERR

step() {
  current_step="$1"
  echo
  echo "== $current_step"
}

# Everything in Python runs with the Python of the backend's environment, not
# with the machine's own "python3". That one can be older than the scripts
# need: on 2026-12-01 a Python 3.8 stopped the first step.
# "--no-sync" stops uv from installing anything here.
python_tool=(uv run --no-sync --project "$backend")

# How many worker processes "-n auto" starts in the two long pytest steps. The
# variable belongs to the plugin pytest-xdist. Without it, the plugin counts the
# processors, and in another way in each of the two projects: with psutil where
# that is installed, which is only in evaluation/. On the owner's computer,
# more than 6 gave no gain on 2026-12-29. A value that is already set is kept,
# and 0 runs the tests one after another, with no worker.
export PYTEST_XDIST_AUTO_NUM_WORKERS="${PYTEST_XDIST_AUTO_NUM_WORKERS:-6}"

step "Document map"
"${python_tool[@]}" python "$repository_root/scripts/check_document_map.py"

step "Architecture file paths"
"${python_tool[@]}" python "$repository_root/scripts/check_architecture.py"

# The Python tools run from the repository root and read their settings from
# backend/pyproject.toml, so backend/ and scripts/ follow one set of rules.
cd "$repository_root"
python_config="$backend/pyproject.toml"

step "Python: ruff lint (backend and scripts)"
"${python_tool[@]}" ruff check --config "$python_config" backend scripts

step "Python: ruff format check (backend and scripts)"
"${python_tool[@]}" ruff format --check --config "$python_config" backend scripts

step "Python: mypy (backend and scripts)"
"${python_tool[@]}" mypy --config-file "$python_config" backend scripts

step "Python: pytest (backend and scripts)"
(cd "$backend" && uv run --no-sync pytest -n auto)

# The project evaluation/ has an environment of its own, because the product
# does not hold Inspect. So its tools run from its folder, with its Python. Its
# tests call no real model.
cd "$evaluation"

step "Evaluation: the lock file fits pyproject.toml"
uv lock --check

step "Evaluation: same package versions as the backend"
"${python_tool[@]}" python "$repository_root/scripts/compare_lock_files.py"

step "Evaluation: ruff lint"
uv run --no-sync ruff check .

step "Evaluation: ruff format check"
uv run --no-sync ruff format --check .

step "Evaluation: mypy"
uv run --no-sync mypy .

step "Evaluation: pytest"
uv run --no-sync pytest -n auto

cd "$frontend"

step "Frontend: ESLint"
npm run --silent lint

step "Frontend: type check"
npm run --silent typecheck

step "Frontend: Vitest"
npm run --silent test

# The browser test of the product as the container serves it reads the page
# from frontend/dist, as the container does, so the page is built first.
step "Frontend: build the page"
npm run --silent build

# Last, because it runs the whole product and a browser: once as in
# development, with the backend and the development server of the frontend,
# and once as the container serves it, with the built page. A "-m" given
# here replaces the one in addopts of backend/pyproject.toml, so only the
# browser tests run.
# It gets no "-n": a test here picks a port before its server starts, so two
# tests side by side could pick the same one. Without "-n" the plugin does not
# read its variable.
step "Browser test of the whole product"
(cd "$backend" && uv run --no-sync pytest -m browser)

trap - ERR
echo
echo "All checks passed."
