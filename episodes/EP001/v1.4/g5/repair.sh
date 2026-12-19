#!/usr/bin/env bash
# Reuse only completed clips from the known G5 VM build.
set -euo pipefail
cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
D=episodes/EP001/v1.4/g5
PY=.venv/bin/python
BASE=3c2caa4aed6fa5143caafd8a4cb1d04eb519ba5b
OUT="$D/output/$(git rev-parse --short HEAD)"
OLD="$D/output/3c2caa4"
git merge-base --is-ancestor "$BASE" HEAD
[[ "$OUT" != "$OLD" && -d "$OLD" ]] || { echo "Need original $OLD and the repair commit"; exit 1; }
git diff --quiet HEAD -- "$D" creative/pose_rig episodes/EP001/v1.4/g4 || { echo "Uncommitted inputs"; exit 1; }
mkdir -p "$OUT"
exec 9>"$OUT/.repair.lock"
flock -n 9 || { echo "Repair already running"; exit 1; }
node creative/pose_rig/build.mjs
node "$D/check_motion.cjs"
"$PY" "$D/timeline.py" | cmp - "$D/timeline.json"
"$PY" - "$D" "$OLD" "$OUT" <<'PY'
import sys,shutil,subprocess
from pathlib import Path
d,old,out=map(Path,sys.argv[1:])
sys.path.insert(0,str(d))
from render import cuts,check
jobs=[]
for i,r in enumerate(cuts,1):
    if r['p0']:
        continue
    a,b=r['start'],r['endExclusive']
    name=f'{a}-{b}.mp4'
    if i in (1,4,6,12,13,19,20,21,22,23,24,27,28,29,30,31,32,34,35,36,38):
        jobs.append((a,b))
    else:
        check(old/name,b-a)
        shutil.copyfile(old/name,out/name)
assert len(jobs)==21 and sum(b-a for a,b in jobs)==2011
pending=[]
for a,b in jobs:
    clip=out/f'{a}-{b}.mp4'
    if clip.is_file():
        try:
            check(clip,b-a)
            continue
        except (AssertionError, ValueError, subprocess.CalledProcessError):
            pass
    pending.append((a,b))
print(f'{len(pending)} of 21 revision shots pending')
(out/'repair.txt').write_text(''.join(f'{a} {b}\n' for a,b in pending))
PY
xargs -r -P "${WORKERS:-5}" -n 2 sh -c '.venv/bin/python "$1/render.py" --output "$2" --start "$3" --end "$4"' worker "$D" "$OUT" < "$OUT/repair.txt"
"$PY" "$D/render.py" --join --output "$OUT"
ffmpeg -v error -xerror -i "$OUT/EP001-G5.mp4" -f null -
ffmpeg -v error -y -i "$OUT/EP001-G5.mp4" -vf scale=540:960 -c:v libx264 -preset fast -b:v 1100k -maxrate 1300k -bufsize 2600k -an -movflags +faststart "$OUT/Review.mp4"
cp "$OUT/Review.mp4" "$HOME/EP001-Review-R2.mp4"
ls -lh "$OUT/EP001-G5.mp4" "$HOME/EP001-Review-R2.mp4"
