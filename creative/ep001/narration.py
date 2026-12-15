"""Recreate the EP001 V3 timing take with Phase 0.5 voice dependencies."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,'../phase_05/voice_bc')
import demo
from pythaitts.pretrained.makham import MakHamTTSParadee

demo.v2=True
out=Path('output')
out.mkdir(exist_ok=True)
voice=MakHamTTSParadee(intra_op_threads=3)
hz=demo.hz
track=np.zeros(135*hz)
previous=0
for row in Path('../g1/EP001_v3.md').read_text().splitlines():
    if not row.startswith('| ') or not row[2].isdigit():
        continue
    _,times,tone,line,_=row.split('|')
    start,end=map(int,times.split('–'))
    assert start==previous
    previous=end
    clips=[]
    for i,text in enumerate(line.strip().split(' / ')):
        path=out/f'voice-{start}-{i}.wav'
        voice.synthesize(text,path)
        target=demo.pm.Sound(str(path)).duration*(.94 if start==123 else 1.05)
        clips.append(demo.delivery(path,target,104 if tone.strip().startswith('C') else 113))
    free=end-start-sum(map(len,clips))/hz
    gap=min(.32 if start==57 else .95,max(.22,(free-.25)/max(1,len(clips)-1)))
    pos=start*hz+round(hz*max(0,min(.85,(free-gap*(len(clips)-1))*.4)))
    for clip in clips:
        if pos+len(clip)>end*hz:
            raise ValueError(f'Voice overrun at {start}')
        track[pos:pos+len(clip)]=clip
        pos+=len(clip)+round(gap*hz)
assert previous==135
demo.wavfile.write(out/'narration.wav',hz,(track*32767).astype('int16'))
