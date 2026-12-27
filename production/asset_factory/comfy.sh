#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export F3_HOME="${F3_HOME:-$HOME/.local/share/f3-factory}"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
py="$F3_HOME/venv/bin/python"
"$py" -c 'from provision import verify_code; verify_code()'
exec "$py" "$F3_HOME/ComfyUI/main.py" --listen 127.0.0.1 --port "${F3_PORT:-8188}" --disable-auto-launch --offline --disable-all-custom-nodes --whitelist-custom-nodes ComfyUI_IPAdapter_plus
