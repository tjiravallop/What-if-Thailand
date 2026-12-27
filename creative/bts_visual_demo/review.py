"""Build the review sheet from exact shot-local frames in the silent Studio MP4."""
import json
from pathlib import Path
import shutil
import subprocess as sp

from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
out = root / 'output/540'
src = max(out.glob('silent-*.mp4'), key=lambda p:p.stat().st_mtime_ns)
shots = json.loads((root/'episode.json').read_text())['shots']
total = sum(s['frames'] for s in shots)
probe = json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries',
    'stream=width,height,r_frame_rate,nb_frames','-of','json',src]))['streams'][0]
assert probe == dict(width=540,height=960,r_frame_rate='24/1',nb_frames=str(total))
qa = json.loads((out/'qa.json').read_text())
assert [f['frame'] for f in qa] == list(range(total))
events = json.loads((out/'contacts.json').read_text())
assert len(events) == len({(e['frame'],e['actor'],e['leg']) for e in events})
print('steps',len(events),'frames',total)
sheet = Image.new('RGB',(2240,3130),'#0B1C29')
draw = ImageDraw.Draw(sheet)
title = ImageFont.truetype('DejaVuSans-Bold.ttf',26)
small = ImageFont.truetype('DejaVuSans.ttf',18)
draw.text((20,14),'SIGNAL STUDIO     /     P3-D     +     BTS',font=title,fill='#F9F2DF')
draw.text((2220,20),'P9     /     E5     /     540 × 960     /     24 FPS',font=small,anchor='ra',fill='#FFB75E')
offset=0
for col, (shot,label,frames) in enumerate(zip(shots,['WIDE DOLLY','TRACKING','EXIT','REVERSE'],
        [(0,36,71),(9,13,17),(0,16,49),(0,23,50)])):
    x=10+560*col
    draw.text((x,62),shot['id']+'    '+label,font=title,fill='#FFB75E')
    for row, f in enumerate(frames):
        y=108+row*1005
        raw=sp.check_output(['ffmpeg','-v','error','-ss',str((offset+f)/24),'-i',src,
            '-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
        img=Image.frombytes('RGB',(540,960),raw)
        sheet.paste(img,(x,y))
        draw.text((x,y+968),f'F {f:02}',font=small,fill='#E1DFD2')
    for e in events:
        if e['shot']==shot['id']:
            assert offset+e['localFrame']==e['frame']
    offset+=shot['frames']
sheet.save(root/'contact_sheet.jpg',quality=94)
shutil.copyfile(src,root/'preview_540.mp4')

# Pair the two real Studio movies at identical frame indices, no rescaling.
base = root.parent/'bts_25d_demo/preview_540.mp4'
pairs = [('Wide interior',0), ('Dolly',70), ('Tracking',81), ('Pole occlusion',85),
         ('Door closed',144), ('Door opening',160), ('Platform exit',193), ('Reverse platform',240)]
comparison = Image.new('RGB',(2160,4*1024),'#0B1C29')
d = ImageDraw.Draw(comparison)
for n,(label,f) in enumerate(pairs):
    x,y = n%2*1080,n//2*1024
    d.text((x+16,y+16),f'{n+1:02}   {label}    /    F {f:03}',font=title,fill='#F9F2DF')
    d.text((x+1050,y+20),'P3-B     /     P3-D',font=small,anchor='ra',fill='#FFB75E')
    for i,path in enumerate((base,src)):
        raw = sp.check_output(['ffmpeg','-v','error','-i',path,'-vf',f'select=eq(n\\,{f})',
            '-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
        comparison.paste(Image.frombytes('RGB',(540,960),raw),(x+i*540,y+64))
comparison.save(root/'before_after.jpg',quality=95,subsampling=0)
