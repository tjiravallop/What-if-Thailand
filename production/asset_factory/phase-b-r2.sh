#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
csv=../../creative/environments/f3_reference/smoke.csv
export F3_BATCH=phaseB_02 F3_JOB_LIMIT=8
if [[ ${1:-} == --plan ]]; then
    python3 factory.py plan --input "$csv" --batch "$F3_BATCH"
    exit
fi
[[ $# == 0 ]] || exit 2
export F3_HOME=/mnt/data/f3-factory
mountpoint -q /mnt/data
py="$F3_HOME/venv/bin/python"
export TMPDIR="$F3_HOME/tmp" XDG_CACHE_HOME="$F3_HOME/cache" HF_HOME="$F3_HOME/cache/huggingface"
"$py" factory.py plan --gpu --input "$csv" --batch "$F3_BATCH"
read -rp 'Hourly rate: ' F3_HOURLY
read -rp 'Generation budget: ' F3_BUDGET
export F3_HOURLY F3_BUDGET
status=0
bash run-gpu.sh "$csv" || status=$?
if [[ -f "$F3_HOME/gpu/phaseB_02/queue.sqlite" ]]; then "$py" r2.py; fi
exit "$status"
