#!/usr/bin/env bash
# Run as the render user. Only the OS packages need elevated privileges.
set -euo pipefail
cd "$(dirname "$0")"
deps=requirements.txt
case "${1:-}" in
    --voice) deps=requirements-voice.txt ;;
    "") ;;
    *) echo 'Usage: bash setup.sh [--voice]' >&2; exit 2 ;;
esac
as_root=()
if (( EUID != 0 )); then
    as_root=(sudo)
fi
"${as_root[@]}" apt-get update
"${as_root[@]}" apt-get install -y --no-remove python3.12-venv ffmpeg fonts-noto-core libsndfile1
python3.12 -m venv .venv
py=.venv/bin/python
"$py" -m pip install -r "$deps"
"$py" -m pip check
"$py" -m playwright install --with-deps chromium
"$py" -c 'from PIL import Image; import numpy, scipy, playwright.sync_api'
ffprobe -version | sed -n '1p'
