#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "$0")"

if [[ ! -x venv/bin/python ]]; then
    printf '%s\n' 'Create the virtual environment with python3 -m venv venv, then run venv/bin/python -m pip install -r requirements.txt.' >&2
    exit 1
fi

exec venv/bin/python -m uvicorn api:app --host 127.0.0.1 --port 8001 "$@"
