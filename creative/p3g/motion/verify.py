"""Offline checks against rendered files, no claim about final lens or assets."""
import csv
import json
import subprocess as sp
import sys
from pathlib import Path
from replay import source

root=Path(sys.argv[1])
rows=list(csv.DictReader(Path(__file__).with_name('G03.csv').open()))
assert [int(r['frame']) for r in rows]==list(range(1032,1224))
assert all(r['support']=='L' for r in rows[93:107])
assert all(r['hipYaw']=='0' for r in rows[93:103])
assert float(rows[97]['shoulderYaw'])<0 and float(rows[103]['hipYaw'])<0
assert [source(i) for i in range(3024,3072)]==[*range(736,746),*([742]*38)]
# Measured from projected joint coordinates after solving, not a 3D collision test.
import math
trace=json.loads((root/'soles.json').read_text())
assert len(trace)==132*2
contacts=[1026,1040,1055,1070,1084,1097,1106,1114,1120,1125,1139,1146,1153,1160]
for f in range(1032,1164):
    pair=trace[2*(f-1032):2*(f-1032)+2]
    assert {r[2] for r in pair}=={-1,1} and sum(r[3] for r in pair)==1
    for frame,i,side,stance,x,y,length,kx,ky in pair:
        assert frame==f and all(math.isfinite(v) for v in (x,y,length,kx,ky))
        assert i==max(j for j,t in enumerate(contacts) if t<=f)
        assert 0<length<=120.001
        if stance:
            assert rows[f-1032]['support']==('L' if side==1 else 'R')
            assert abs(y-(217.2+14.4*min(i,7)))<.001
            if i<7: assert abs(x-(480-25.2*i))<.001
            if i>=7: assert abs(x-(480-90*([10.24,10.58,10.95,11.23,11.12,10.75,10.38][i-7]-8.24)))<.001
        if i<=7:
            for j in range(-1,7):
                if x+9>480-25.2*j-12.6:
                    assert y<=217.2+14.4*j+.05,(f,i,j,x,y)
            assert y<=318.05
for f,xyz in [(1032,[5.6,-.48,8.24]),(1103,[5.6,-1.28,9.64]),(1142,[5.15,-1.6,11.2]),(1164,[2.35,0,.345]),(1200,[.85,0,.345])]:
    assert [float(rows[f-1032][k]) for k in 'xyz']==xyz
print('264 projected sole samples, 5 world anchors verified')
board=json.loads((root/'board.json').read_text())
assert len(board)==120
assert [r[4:6] for r in board[-4:-2]] == [r[4:6] for r in board[-2:]], 'feet must settle by F1222'
for i,(start,end,side,x,offset) in enumerate([
    (1164,1176,-1,2.15,-10),(1176,1190,1,1.62,10),
    (1190,1200,-1,1.18,-10),(1200,1208,1,.82,11),
    (1208,1216,-1,.74,1),(1216,1222,1,.90,-13),(1222,1224,-1,.80,13)]):
    assert not 1.4<=x<=1.48
    for f in range(start,end):
        pair=board[(f-1164)*2:(f-1164)*2+2]
        assert all(r[0]==f and r[1]==i and 0<r[6]<=120.001 for r in pair)
        stance,=[r for r in pair if r[3]]
        assert stance[2]==side and abs(stance[4]-351.05-offset)<.001
        assert abs(stance[5]-(327-47*(x-.72)))<.001
print('120 projected boarding samples, max leg reach',max(r[6] for r in trace+board))
for shot,start,end in [('S19-21',1032,1224),('S45-46',2892,3024),('S48-49',3072,3240),('S01-05',0,216)]:
    p=root/(shot+'.mp4')

    if shot=='S01-05' and '--polish' in sys.argv[2:]:
        continue
    video,=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))['streams']
    assert video['avg_frame_rate']=='24/1' and int(video['nb_frames'])==end-start
    print(shot,start,end-1,end-start)
    if shot=='S45-46':
        # Card ROI excludes timecode. Allow codec rounding.
        raw=sp.check_output(['ffmpeg','-v','error','-i',p,'-vf','trim=start_frame=102,crop=42:62:232:270','-pix_fmt','gray','-f','rawvideo','-'])
        assert len(raw)==30*2604
        changes=[sum(abs(a-b) for a,b in zip(raw[:2604],raw[i:i+2604]))/2604 for i in range(2604,len(raw),2604)]
        print('card max mean luma delta',max(changes))
        assert max(changes)<2
    if shot=='S48-49':
        raw=sp.check_output(['ffmpeg','-v','error','-i',p,'-vf','trim=start_frame=166','-pix_fmt','gray','-f','rawvideo','-'])
        crop=sp.check_output(['ffmpeg','-v','error','-i',p,'-vf','trim=start_frame=92:end_frame=113,crop=170:144:236:76','-pix_fmt','gray','-f','rawvideo','-'])
        n=170*144
        peak=max(sum(abs(a-b) for a,b in zip(crop[i-n:i],crop[i:i+n]))/n for i in range(n,len(crop),n))
        print('head max mean luma delta',peak)
        assert peak<5
        assert max(raw[:640*360])>100 and max(raw[640*360:])==0
