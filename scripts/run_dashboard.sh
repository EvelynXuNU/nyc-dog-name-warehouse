#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -f .local/runtime.env ]]; then source .local/runtime.env; fi
"${DOG_NAMES_APP_PYTHON:-.venv/bin/python}" -m streamlit run app/streamlit_app.py "$@"
