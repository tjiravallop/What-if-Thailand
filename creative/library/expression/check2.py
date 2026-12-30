"""Validate the Phase 2 package after preview2.py."""
import json
from pathlib import Path
import subprocess
import jsonschema
from collections import Counter

root = Path(__file__).resolve().parent

def load(name):
    return json.loads((root/name).read_text())

schema = load('adaptive.schema.json')
jsonschema.Draft202012Validator.check_schema(schema)
for source in ['adaptive.example.json','example.json']:
    jsonschema.validate(load(source),schema)
for item in load('catalog.json')['expressions']:
    jsonschema.validate({k:v for k,v in item.items() if k not in ('id','motion')},schema)
video = root/'review/Adaptive.mp4'
streams = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))['streams']
assert len(streams)==1
s=streams[0]
assert (s['codec_name'],s['width'],s['height'],s['r_frame_rate'],int(s['nb_frames']))==('h264',720,1280,'24/1',1080)
rows=load('review/Decisions.json')
assert len(rows)==len({(r['emotion'],r['shot']) for r in rows})==18
assert len(load('review/AdaptiveChecks.json'))==42
for i,row in enumerate(rows):
    a,b,c,d=row['panels']
    assert not a and len(b)==len(c)==1 and len(d)<=1 and row['startSeconds']==2.5*i
    assert all(0<=fx['start']<fx['end']<=60 for fx in b+c+d)
placements=load('review/Placement.json')
assert len(placements)==12
for row in placements:
    for box in row['boxes']:
        assert 0<=box['x']<=360-box['w'] and 0<=box['y']<=360-box['h']
print('720x1280 • 24 fps • 1080 frames • silent',Counter((r['panels'][3] or [{}])[0].get('placement') for r in rows))
