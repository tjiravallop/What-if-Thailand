"""Build an 8-panel review from the finished 540p guide and verify the sidecars."""
from pathlib import Path
import json
import shutil
import subprocess as sp

from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
out = root / 'output/540'
src = out / 'guide.mp4'
shots = json.loads((root / 'episode.json').read_text())['shots']
qa = json.loads((out / 'qa.json').read_text())
steps = json.loads((out / 'contacts.json').read_text())
frames = sum(s['frames'] for s in shots)
assert [r['frame'] for r in qa] == list(range(frames))
assert len(steps) == len({(e['actor'], e['frame'], e['leg']) for e in steps})
assert all(e['fx'] == 'step' and e['actor'] == 'visitor' for e in steps)
assert {e['shot'] for e in steps} == {'tracking', 'dolly'}
probe = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v',
    '-show_entries', 'stream=nb_frames,width,height,r_frame_rate', '-of', 'json', src]))['streams'][0]
assert probe == dict(width=540, height=960, r_frame_rate='24/1', nb_frames=str(frames))
assert frames <= 240
sheet = Image.new('RGB', (1536, 1528), '#0B1C29')
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype('DejaVuSans-Bold.ttf', 21)
label = ImageFont.truetype('DejaVuSans.ttf', 17)
draw.text((16, 16), 'SIGNAL STUDIO    /    F3   STAGE   2.5D      +      CORRIDOR  01', font=font, fill='#ffbf60')
draw.text((1518, 20), f'P9     /     24 FPS     /     {frames} FRAMES', anchor='ra', font=label, fill='#ccded7')
offset = 0
for col, shot in enumerate(shots):
    name = shot['id']
    for ev in steps:
        if ev['shot'] == name:
            assert ev['frame'] == offset + ev['localFrame']
    for row, f in enumerate(((11, 20), (11, 44), (0, 20), (4, 30))[col]):
        x, y = 12 + 384*col, 64 + 730*row
        raw = sp.check_output(['ffmpeg', '-v', 'error', '-ss', str((offset+f)/24), '-i', src,
                               '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'])
        img = Image.frombytes('RGB', (540, 960), raw)
        sheet.paste(img.resize((360, 640), Image.Resampling.LANCZOS), (x, y))
        draw.text((x, y+655), f'0{col+1}    {name.upper()}', font=font, fill='#ffbf60')
        draw.text((x+360, y+658), f'F {f:02}', anchor='ra', font=label, fill='#ccded7')
    offset += shot['frames']
sheet.save(root / 'contact_sheet.jpg', quality=94)
shutil.copyfile(src, root / 'preview_540.mp4')
print(frames, 'frames,', len(steps), 'unique steps')
