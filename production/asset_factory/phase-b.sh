#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export F3_HOME=/mnt/data/f3-factory F3_BATCH=phaseB_01
csv=../../creative/environments/f3_reference/smoke.csv
if [[ ${1:-} == --plan ]]; then
  export F3_HOME="$(mktemp -d)"
else
  mountpoint -q /mnt/data || { echo 'Missing /mnt/data mount'; exit 1; }
  nvidia-smi -L
  mkdir -p "$F3_HOME"
  [[ $(stat -c %d "$F3_HOME") == $(stat -c %d /mnt/data) ]]
  export TMPDIR="$F3_HOME/tmp" XDG_CACHE_HOME="$F3_HOME/cache" PIP_CACHE_DIR="$F3_HOME/cache/pip" HF_HOME="$F3_HOME/cache/huggingface"
  mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
fi
python3 - <<'PY'
import json,os,pathlib
p=pathlib.Path(os.environ['F3_HOME'])/'rights.json'
items=json.load(open('rights.smoke.example.json'))
import hashlib
if hashlib.sha256(pathlib.Path('rights.smoke.example.json').read_bytes()).hexdigest() != '52e80cc48e43c9e6594e8c2664338cbbd0091af4a1645a29bc9d76307bf77429': raise SystemExit('Check smoke scope')
for entry in items.values():
    entry.update(holder='SIGNAL STUDIO',source='Owner confirmation for F3 Phase B, base b44d919',license='Internal smoke reference only',allowed=True)
for k,v in (json.loads(p.read_text()) if p.exists() else {}).items():
    items[k]=v
tmp=p.with_suffix('.json.new')
with tmp.open('x') as f: json.dump(items,f,indent=2)
tmp.replace(p)
PY
if [[ ${1:-} == --plan ]]; then
  python3 factory.py plan --gpu --smoke --input "$csv" --batch "$F3_BATCH"
  exit
fi
if [[ ! -f "$F3_HOME/runtime.txt" ]]; then
  test "$(df -Pk /mnt/data | awk 'END{print $4}')" -ge 62914560 || { echo 'Need 60 GiB free'; exit 1; }
  cat LICENSES.md
  read -rp 'Accept model terms and install GPU dependencies? (yes) ' F3_ACCEPT_LICENSES
  export F3_ACCEPT_LICENSES
  bash setup.sh --gpu
fi
read -rp 'Hourly rate: ' F3_HOURLY
read -rp 'Generation budget (same currency): ' F3_BUDGET
export F3_HOURLY F3_BUDGET
bash run-gpu.sh "$csv"
