"""Inspect all three MP4 files and collect every subtitle at its midpoint."""
import subprocess,json
from pathlib import Path
import numpy as np
from PIL import Image
out=Path('output/v2')
t=[float(s.split()[0]) for s in Path('captions.txt').read_text().splitlines()]+[135]
assert len(t)==50 and all(b-a>=1 for a,b in zip(t,t[1:]))
for name,w in [('F3',1080),('Mobile',540)]:
    f=out/f'EP001_V2_{name}_TH.mp4'
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',f]))
    v,a=info['streams']
    assert v['width']==w and v['height']==w*16//9 and int(v['nb_frames'])==3240 and v['avg_frame_rate']=='24/1'
    assert all(float(i['duration'])==135 for i in (v,a))
    print(f,v['codec_name'],a['codec_name'],v['duration'],v['nb_frames'],flush=True)
    if name=='F3':continue
    shots=[round((x+y)*12) for x,y in zip(t,t[1:])]
    sheet=Image.new('RGB',(7*171,7*304))
    with subprocess.Popen(['ffmpeg','-v','error','-xerror','-i',f,'-vf','scale=171:304','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE) as pipe:
        for i in range(3240):
            frame=pipe.stdout.read(171*304*3)
            assert len(frame)==171*304*3
            if i in shots:
                j=shots.index(i)
                im=Image.frombytes('RGB',(171,304),frame)
                assert np.max(np.asarray(im)[202:234])>200
                sheet.paste(im,(j%7*171,j//7*304))
        assert pipe.wait()==0
    sheet.save(out/'review.jpg',quality=94)
lite=out/'EP001_V2_Lite.mp4'
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',lite]))
v,a=info['streams']
assert (v['width'],v['height'],int(v['nb_frames']))==(360,640,3240)
assert abs(float(a['duration'])-135)<.05
for name in ['EP001_V2_F3_TH.mp4','EP001_V2_Lite.mp4']:
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',out/name,'-f','null','-'],check=True)
