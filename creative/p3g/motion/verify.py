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
assert all(r['support']=='L' for r in rows[93:110])
assert all(r['hipYaw']=='0' for r in rows[93:103])
assert float(rows[97]['shoulderYaw'])<0 and float(rows[103]['hipYaw'])<0
assert [source(i) for i in range(3024,3072)]==[*range(736,746),*([742]*38)]
for shot,start,end in [('S19-21',1032,1224),('S45-46',2892,3024),('S48-49',3072,3240),('S01-05',0,216)]:
    p=root/(shot+'.mp4')
    if shot=='S01-05' and not p.exists(): continue  # unchanged opening kept separately
    video,=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))['streams']
    assert video['avg_frame_rate']=='24/1' and int(video['nb_frames'])==end-start
    print(shot,start,end-1,end-start)
    if shot=='S45-46':
        # Card ROI excludes timecode. Allow codec rounding.
        raw=sp.check_output(['ffmpeg','-v','error','-i',p,'-vf','trim=start_frame=102,crop=72:50:218:204','-pix_fmt','gray','-f','rawvideo','-'])
        assert len(raw)==30*3600
        changes=[sum(abs(a-b) for a,b in zip(raw[:3600],raw[i:i+3600]))/3600 for i in range(3600,len(raw),3600)]
        print('card max mean luma delta',max(changes))
        assert max(changes)<2
    if shot=='S48-49':
        raw=sp.check_output(['ffmpeg','-v','error','-i',p,'-vf','trim=start_frame=166','-pix_fmt','gray','-f','rawvideo','-'])
        assert max(raw[:640*360])>100 and max(raw[640*360:])==0
