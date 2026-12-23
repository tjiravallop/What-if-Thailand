#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export F3_HOME="${F3_HOME:-/mnt/data/f3-factory}"
if [[ $F3_HOME == /mnt/data/* ]]; then mountpoint -q /mnt/data; fi
export HF_HOME="$F3_HOME/cache/huggingface" TMPDIR="$F3_HOME/tmp"
mkdir -p "$TMPDIR"
py="$F3_HOME/venv/bin/python"
case "${1:-}" in
  benchmark-props)
    [[ -n ${F3_HOURLY:-} ]] || read -rp "VM USD/hour: " F3_HOURLY
    [[ -n ${F3_BUDGET:-} ]] || read -rp "Budget USD for this invocation: " F3_BUDGET
    export F3_HOURLY F3_BUDGET
    exec "$py" props.py ;;
  benchmark-props-r2)
    [[ -n ${F3_HOURLY:-} ]] || read -rp "VM USD/hour: " F3_HOURLY
    [[ -n ${F3_BUDGET:-} ]] || read -rp "Budget USD for this invocation: " F3_BUDGET
    export F3_HOURLY F3_BUDGET
    exec "$py" props_r2.py ;;
  production-batch)
    shift
    [[ -n ${F3_HOURLY:-} ]] || read -rp "VM USD/hour: " F3_HOURLY
    [[ -n ${F3_BUDGET:-} ]] || read -rp "Budget USD for this invocation: " F3_BUDGET
    export F3_HOURLY F3_BUDGET
    exec "$py" production_batch.py "$@" ;;
  benchmark-color)
    shift
    [[ -n ${F3_HOURLY:-} ]] || read -rp "VM USD/hour: " F3_HOURLY
    [[ -n ${F3_BUDGET:-} ]] || read -rp "Budget USD for this invocation: " F3_BUDGET
    export F3_HOURLY F3_BUDGET
    exec "$py" color_benchmark.py "$@" ;;
  prepare|check|benchmark|benchmark-r2|benchmark-r3|benchmark-r4) exec "$py" lora.py "$1" ;;
  train|resume) "$py" lora.py check ;;
  *) echo 'Usage: bash lora.sh prepare|check|train|resume|benchmark|benchmark-r2|benchmark-r3|benchmark-r4|benchmark-props|benchmark-props-r2|production-batch|benchmark-color'; exit 2 ;;
esac
dir="$F3_HOME/style-lora"
exec 9>"$dir/setup.lock"
flock -n 9
sd="$dir/sd-scripts"
tp="$dir/venv/bin/python"
if [[ ! -d "$sd" ]]; then
    git clone --depth 1 --branch v0.9.1 https://github.com/kohya-ss/sd-scripts.git "$sd"
fi
test "$(git -C "$sd" rev-parse HEAD)" = 8f4ee8fc343b047965cd8976fca65c3a35b7593a
git -C "$sd" diff --quiet HEAD --
if [[ ! -f "$dir/venv/.ready" ]]; then
    python3.12 -m venv "$dir/venv"
    "$tp" -m pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cu124
    (cd "$sd" && "$tp" -m pip install -r requirements.txt numpy==1.26.4 timm==1.0.11 torchmetrics==1.4.3 'setuptools<81' 'pandas<3')
    "$tp" -m pip check
    "$tp" "$sd/sdxl_train_network.py" --help >/dev/null
    touch "$dir/venv/.ready"
fi
export CUDA_VISIBLE_DEVICES="${CUDA_VISIBLE_DEVICES:-0}"
"$tp" -c 'import torch; assert torch.cuda.is_bf16_supported(), "BF16 GPU required"'
exec "$py" lora.py "$1"
