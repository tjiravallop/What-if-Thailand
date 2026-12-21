#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export F3_HOME="${F3_HOME:-$HOME/.local/share/f3-factory}"
case "${1:-}" in
  --gpu) test "${F3_ACCEPT_LICENSES:-}" = yes || { echo "Read LICENSES.md and set F3_ACCEPT_LICENSES=yes first"; exit 2; }
         nvidia-smi -L ;;
  --offline) ;;
  *) echo "Usage: bash setup.sh --offline|--gpu"; exit 2 ;;
esac
python3.12 -c 'from common import HOME; print(HOME)'
mkdir -p "$F3_HOME"
python3.12 -m venv "$F3_HOME/venv"
py="$F3_HOME/venv/bin/python"
"$py" -m pip install -r requirements.txt
"$py" -c 'import cairosvg,cv2'
if [[ $1 == --gpu ]]; then
  "$py" provision.py source
  "$py" -m pip install torch torchvision --index-url "https://download.pytorch.org/whl/${F3_TORCH_INDEX:-cu128}"
  "$py" -m pip install -r requirements.txt -r "$F3_HOME/ComfyUI/requirements.txt"
  "$py" -m pip check
  "$py" -c 'import torch; assert torch.cuda.is_available(), "CUDA unavailable"'
  "$py" provision.py weights
  "$py" -m pip freeze > "$F3_HOME/runtime.txt"
fi
"$py" -m unittest -v test_factory
