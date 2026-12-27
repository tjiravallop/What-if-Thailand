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
"$py" - <<'PYRIGHTS'
import hashlib,json,os
from pathlib import Path
p=Path(os.environ['F3_HOME'])/'rights.json'
rights=json.loads(p.read_text())
refs=json.loads(Path('rights.r2.example.json').read_text())
if refs != {'creative/environments/handoff/props_library/T19_HighAngle_Side/t19_side_sedan_maroon.png': 'f9407b61554bbbd90d8062b54a690dcdae83794353766827187aae0618794c6a', 'creative/environments/handoff/T25/near.png': 'ef6a0769a18bbb835c4ebc215089fcf471b0fab166941050eefb576b9511612a'}: raise SystemExit("Unexpected R2 references")
for name,h in refs.items():
    if hashlib.sha256((Path('../..')/name).read_bytes()).hexdigest()!=h:
        raise SystemExit("Reference mismatch: "+name)
    if name in rights and (rights[name].get("allowed") is not True or rights[name].get("sha256")!=h):
        raise SystemExit("Check existing rights: "+name)
if refs.keys()-rights.keys():
    print(*refs,sep="\n")
    with open('/dev/tty','r') as tty:
        print('Confirm rights for these two internal R2 inputs only (yes): ')

        if tty.readline().strip()!='yes': raise SystemExit(2)
    for name,h in refs.items():
        rights.setdefault(name,dict(holder='SIGNAL STUDIO',source='Owner confirmation Phase B R2',license='Internal smoke reference only',sha256=h,allowed=True))
    tmp=p.with_suffix('.r2.tmp')
    with tmp.open('x') as f: json.dump(rights,f,indent=2)
    tmp.replace(p)
PYRIGHTS
"$py" factory.py plan --gpu --input "$csv" --batch "$F3_BATCH"
read -rp 'Hourly rate: ' F3_HOURLY
read -rp 'Generation budget: ' F3_BUDGET
export F3_HOURLY F3_BUDGET
status=0
bash run-gpu.sh "$csv" || status=$?
if [[ -f "$F3_HOME/gpu/phaseB_02/queue.sqlite" ]]; then "$py" r2.py; fi
exit "$status"
