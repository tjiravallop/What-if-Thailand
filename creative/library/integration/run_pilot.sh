#!/usr/bin/env bash
# Single-command entrypoint for Library Integration Pilot 01.
# Resolves Python environment dynamically with zero hardcoded user/worktree paths.
#
# Optional env vars:
#   WIT_PYTHON      Explicit Python binary to use
#   WIT_PIP_ARGS    Extra pip flags (e.g. "--no-index --find-links=/path/to/wheelhouse")
#   WIT_F3_DIR      Override directory containing built f3-{rig,wardrobe,scenes}.js
#   CHROME          Override Chromium/Chrome executable path
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REQ_FILE="$SCRIPT_DIR/requirements.txt"
LOCAL_VENV="$SCRIPT_DIR/output/.venv"

has_deps() {
  local py="$1"
  [[ -x "$py" ]] && "$py" -c "import numpy, scipy, PIL, playwright" >/dev/null 2>&1
}

PY=""
if [[ -n "${WIT_PYTHON:-}" ]]; then
  if has_deps "$WIT_PYTHON"; then
    PY="$WIT_PYTHON"
  else
    echo "ERROR: WIT_PYTHON=$WIT_PYTHON is missing required packages (numpy, scipy, Pillow, playwright)." >&2
    exit 2
  fi
elif [[ -n "${VIRTUAL_ENV:-}" ]] && has_deps "$VIRTUAL_ENV/bin/python"; then
  PY="$VIRTUAL_ENV/bin/python"
elif has_deps "$LOCAL_VENV/bin/python"; then
  PY="$LOCAL_VENV/bin/python"
elif command -v python3 >/dev/null 2>&1 && has_deps "$(command -v python3)"; then
  PY="$(command -v python3)"
else
  if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: python3 not found on PATH." >&2
    exit 2
  fi
  echo "[run_pilot.sh] Bootstrapping isolated venv at $LOCAL_VENV ..." >&2
  mkdir -p "$SCRIPT_DIR/output"
  python3 -m venv "$LOCAL_VENV"
  # shellcheck disable=SC2086
  "$LOCAL_VENV/bin/pip" install --quiet --disable-pip-version-check ${WIT_PIP_ARGS:-} -r "$REQ_FILE"
  PY="$LOCAL_VENV/bin/python"
fi

echo "[run_pilot.sh] Using Python: $PY ($("$PY" --version 2>&1))" >&2
exec "$PY" "$SCRIPT_DIR/run_pilot.py" "$@"
