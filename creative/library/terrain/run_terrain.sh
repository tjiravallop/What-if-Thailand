#!/usr/bin/env bash
# Single-command portable runner for WIT Terrain Motion Phase 1 & Phase 2.
# Zero hardcoded personal/worktree paths.
#
# Usage:
#   bash creative/library/terrain/run_terrain.sh [--phase 1|2|all] [flags...]
#
# Optional env vars:
#   WIT_PYTHON      Explicit Python binary
#   WIT_PIP_ARGS    Extra pip flags (e.g. "--no-index --find-links=/path/to/wheels")
#   WIT_F3_DIR      Override directory containing built f3-{rig,wardrobe,scenes}.js
#   CHROME          Override Chromium/Chrome executable path
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REQ_FILE="$SCRIPT_DIR/requirements.txt"
LOCAL_VENV="$SCRIPT_DIR/output/.venv"

PHASE="2"
FWD_ARGS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --phase)
      PHASE="${2:-}"
      shift 2
      ;;
    --phase=*)
      PHASE="${1#*=}"
      shift
      ;;
    *)
      FWD_ARGS+=("$1")
      shift
      ;;
  esac
done

case "$PHASE" in
  1|2|all) ;;
  *) echo "ERROR: Invalid --phase '$PHASE' (expected 1, 2, or all)." >&2; exit 2 ;;
esac

has_deps() {
  local py="$1"
  [[ -x "$py" ]] && "$py" -c "import numpy, scipy, PIL, playwright" >/dev/null 2>&1
}

PY=""
if [[ -n "${WIT_PYTHON:-}" ]]; then
  if has_deps "$WIT_PYTHON"; then
    PY="$WIT_PYTHON"
  else
    echo "ERROR: WIT_PYTHON=$WIT_PYTHON missing required packages." >&2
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
  echo "[run_terrain.sh] Bootstrapping isolated venv at $LOCAL_VENV ..." >&2
  mkdir -p "$SCRIPT_DIR/output"
  python3 -m venv "$LOCAL_VENV"
  # shellcheck disable=SC2086
  "$LOCAL_VENV/bin/pip" install --quiet --disable-pip-version-check ${WIT_PIP_ARGS:-} -r "$REQ_FILE"
  PY="$LOCAL_VENV/bin/python"
fi

echo "[run_terrain.sh] Using Python: $PY ($("$PY" --version 2>&1)) | phase=$PHASE" >&2
if [[ "$PHASE" == "1" ]]; then
  exec "$PY" "$SCRIPT_DIR/run_terrain.py" "${FWD_ARGS[@]}"
elif [[ "$PHASE" == "2" ]]; then
  exec "$PY" "$SCRIPT_DIR/run_terrain_p2.py" "${FWD_ARGS[@]}"
else
  "$PY" "$SCRIPT_DIR/run_terrain.py" "${FWD_ARGS[@]}"
  exec "$PY" "$SCRIPT_DIR/run_terrain_p2.py" "${FWD_ARGS[@]}"
fi
