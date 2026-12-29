"""Run after node v4.cjs OUT. No production S14 images required."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import sys

from PIL import Image, ImageDraw
from replay import source

out = Path(sys.argv[1])
def frame(f):
    return out / f'F{f}.png'

keys = json.loads((out/'touch.json').read_text())
assert [k['frame'] for k in keys] == list(range(1117,1137))
assert [k['frame'] for k in keys if k['contact']] == [1126,1127,1128]
assert all(not k['cardVisible'] for k in keys)
assert keys[0]['weight'] == keys[-1]['weight'] == 0
assert frame(1117).read_bytes() == frame(1136).read_bytes()
assert frame(1118).read_bytes() != frame(1117).read_bytes()
assert frame(1129).read_bytes() != frame(1128).read_bytes()

for mode, seq in [('v3',list(range(736,746))+[742]*38),
                  ('v4',list(range(736,743))+[742]*41)]:
    with TemporaryDirectory() as tmp:
        src = Path(tmp)
        dest = src/'copy'
        for n in set(seq):
            Image.new('RGB',(2,2),(n-735,0,0)).save(src/f'F{n}.png')
        args = [] if mode=='v3' else ['--version','v4']
        subprocess.run([sys.executable,str(Path(__file__).with_name('replay.py')),src,dest,*args],
                       stdout=subprocess.DEVNULL,check=True)
        assert len(list(dest.glob('*.png'))) == 48
        for f,n in enumerate(seq,3024):
            assert source(f,mode)==n
            assert (dest/f'F{f}.png').read_bytes()==(src/f'F{n}.png').read_bytes()
        print(mode,'48 identical mock copies')
assert frame(3226).read_bytes()!=frame(3227).read_bytes()
assert len({frame(f).read_bytes() for f in range(3227,3239)})==1
assert Image.open(frame(3239)).convert('RGB').getbbox() is None
assert len({Image.open(frame(f)).crop((337,262,371,309)).tobytes()
            for f in range(3192,3239)})==1
print('S20 touch, S49 stop, card and black verified')
for shot,frames in [('S20',[1118,1125,1126,1128,1129,1136]),('S49',[3226,3227,3238,3239])]:
    sheet=Image.new('RGB',(960,298*(len(frames)//2)),'#162536')
    for i,f in enumerate(frames):
        x,y=i%2*480,i//2*298
        sheet.paste(Image.open(frame(f)).resize((480,270)),(x,y+28))
        ImageDraw.Draw(sheet).text((x+10,y+7),f'{shot}   F{f}    /    V4  ·  PROXY',fill='white')
    sheet.save(out/f'{shot}.jpg',quality=94)
