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
packages=(python3.12-venv ffmpeg fonts-noto-core libsndfile1)
command -v npm >/dev/null || packages+=(npm)
"${as_root[@]}" apt-get install -y --no-remove "${packages[@]}"
python3.12 -m venv .venv
py=.venv/bin/python
export PATH="$PWD/.venv/bin:$PATH"
# Ubuntu 24.04 may ship Node 18. Keep the newer runtime local to this venv.
if ! node -e 'process.exit(Number(process.versions.node.split(".")[0]) < 20 ? 1 : 0)'; then
    npm install --prefix .venv/node-runtime --no-audit --no-fund node@22
    ln -sfn ../node-runtime/node_modules/node/bin/node .venv/bin/node
    hash -r
fi
node -e 'if (parseInt(process.versions.node) < 20) throw Error("Node 20+ required")'
(
    cd creative/environments/handoff/b01/revision3
    npm ci --no-audit --no-fund
    node -e 'require("@napi-rs/canvas").createCanvas(2,2)'
)
encoders=$(ffmpeg -hide_banner -encoders)
for codec in ffv1 libx264 aac; do
    grep -qw "$codec" <<<"$encoders" || { echo "Missing encoder $codec" >&2; exit 1; }
done
"$py" -m pip install -r "$deps"
"$py" -m pip check
"$py" -m playwright install --with-deps chromium
"$py" -c 'from PIL import Image; import cv2, numpy, scipy, playwright.sync_api'
ffprobe -version | sed -n '1p'
