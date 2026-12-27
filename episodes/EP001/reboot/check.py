"""Review-only consistency checks. Not the production delivery gate."""
import csv
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
from preview import CAST, ROOT, shot
from cuts import LIVE, REELS, spans

script, board, frames = map(Path, sys.argv[1:])
rows = list(csv.DictReader((script/'EP001-shots.csv').open(encoding='utf-8-sig')))
cast = dict(line.split()[:2] for line in (ROOT/'episodes/S01-story/cast.txt').read_text().splitlines() if line.strip())
assert all(cast[who]==pair for who,(pair,_) in CAST.items())
assert len(rows)==40 and rows[-1]['end']=='3552'
live = 0
for n,row in enumerate(rows,1):
    cue = f'Q{n:02}'
    assert row['cue']==cue and int(row['start'])==(int(rows[n-2]['end']) if n>1 else 0)
    length = int(row['end'])-int(row['start'])
    image = (board/f'{cue}.jpg').read_bytes()
    if n==40:
        continue
    plan = shot(n,length)
    actors = plan['actors']
    assert len({a['id'] for a in actors})==len(actors)
    if n==32:
        assert {a['id'] for a in actors if a['bandage']}=={'G01','G02','G03'}
    if n==25:
        assert actors[0]['yaw']==180 and actors[0]['waypoints'][0]['at'][2]<actors[0]['at'][2]
    if n==29:
        moving=[a for a in actors if 'waypoints' in a]
        assert {a['id'] for a in moving}=={'TON','G02'}
        for a in moving:
            hold,exit_point=a['waypoints']
            assert hold['f']>=22 and hold['at']==a['at']
            assert hold['at'][2]<-2.57<exit_point['at'][2]
    if n in LIVE:
        assert all((frames/f'{cue}-{f:03}.jpg').stat().st_size>0 for f in range(length))
        assert (frames/f'{cue}-{length//2:03}.jpg').read_bytes()==image
        live += length
# Q25 has a locked lens. Both outer windows must move independently of TON.
with Image.open(frames/'Q25-000.jpg') as first, Image.open(frames/'Q25-032.jpg') as later:
    w,h=first.size
    delta=ImageChops.difference(first,later)
    for x in [0,w-w//8]:
        window=delta.crop((x,h*34//100,x+w//8,h*54//100))
        assert sum(ImageStat.Stat(window).mean)>3, 'frozen window'
assert live==780
counts={name:sum(b-a for a,b in spans(rows,name)) for name in REELS}
assert counts=={'motion':live,'transport':984}
report = list(csv.DictReader((board/'voice-audit.csv').open(encoding='utf-8-sig')))
gaps = [r['cue'] for r in report if int(r['guide_samples'])==0]
assert len(report)==37 and set(gaps)<={'Q03','Q08','Q09','Q18'}
assert all(0<=int(r['guide_samples'])<=int(r['end_exclusive'])-int(r['start_sample']) for r in report)
subs = (board/'review.ass').read_text()
assert subs.count(',Main,,')==67 and subs.count('[ติ๊ด!]')==4
for name,count in {'G1':3552,**counts}.items():
    path=board/f'EP001-Reboot-{name}.mp4'
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))
    v,a=info['streams']
    assert (v['codec_name'],v['width'],v['height'],v['r_frame_rate'])==('h264',540,960,'24/1')
    assert int(v['nb_frames'])==count and a['codec_name']=='aac'
    assert abs(float(a['duration'])-count/24)<1/24
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',path,'-f','null','-'],check=True)
    print(name,count,'frames • audio',a['duration'])
print('40 cues • 67 captions • 4 censor marks • missing speech',gaps)
