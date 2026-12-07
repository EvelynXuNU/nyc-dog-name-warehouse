#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -f .local/runtime.env ]]; then source .local/runtime.env; fi
# No interactive debugger is needed; avoids a broken readline extension in some macOS Conda runtimes.
"${DOG_NAMES_APP_PYTHON:-.venv/bin/python}" -m pytest -p no:debugging -q tests "$@"
