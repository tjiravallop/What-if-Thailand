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
sheet = Image.new('RGB',(1520,2162),'#0B1C29')
draw = ImageDraw.Draw(sheet)
title = ImageFont.truetype('DejaVuSans-Bold.ttf',26)
small = ImageFont.truetype('DejaVuSans.ttf',18)
draw.text((20,14),'SIGNAL STUDIO     /     P3-B     +     BTS',font=title,fill='#F9F2DF')
draw.text((1500,20),'P9     /     E5     /     540 × 960     /     24 FPS',font=small,anchor='ra',fill='#FFB75E')
offset=0
for col, (shot,label,frames) in enumerate(zip(shots,['WIDE DOLLY','TRACKING','EXIT','REVERSE'],
        [(0,36,71),(9,13,17),(0,16,49),(0,23,50)])):
    x=10+380*col
    draw.text((x,62),shot['id']+'    '+label,font=title,fill='#FFB75E')
    for row, f in enumerate(frames):
        y=108+row*683
        raw=sp.check_output(['ffmpeg','-v','error','-ss',str((offset+f)/24),'-i',src,
            '-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
        img=Image.frombytes('RGB',(540,960),raw)
        sheet.paste(img.resize((360,640),Image.Resampling.LANCZOS),(x,y))
        draw.text((x,y+648),f'F {f:02}',font=small,fill='#E1DFD2')
    for e in events:
        if e['shot']==shot['id']:
            assert offset+e['localFrame']==e['frame']
    offset+=shot['frames']
sheet.save(root/'contact_sheet.jpg',quality=94)
shutil.copyfile(src,root/'preview_540.mp4')
