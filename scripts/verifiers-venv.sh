#!/usr/bin/env bash
set -euo pipefail

ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
PACKAGE="$ROOT/env/goldrush-verifiers"
VENV="$PACKAGE/.venv"

in_window() {
  "$1" -c 'import sys; raise SystemExit(not ((3, 11) <= sys.version_info[:2] < (3, 14)))' 2>/dev/null
}

PYTHON=""
for name in python3.13 python3.12 python3.11 python3; do
  if command -v "$name" >/dev/null 2>&1 && in_window "$(command -v "$name")"; then
    PYTHON=$(command -v "$name")
    break
  fi
done

if [[ -z "$PYTHON" ]]; then
  printf 'ERROR: Python >=3.11,<3.14 is required.\n' >&2
  exit 1
fi

if [[ ! -x "$VENV/bin/python" ]] || ! in_window "$VENV/bin/python"; then
  "$PYTHON" -m venv --clear "$VENV"
fi

printf 'Interpreter: %s (%s)\n' "$VENV/bin/python" "$("$VENV/bin/python" --version 2>&1)"
"$VENV/bin/python" -m pip install -q -e "$PACKAGE"
exec "$VENV/bin/python" -m unittest discover -s "$PACKAGE/tests"
