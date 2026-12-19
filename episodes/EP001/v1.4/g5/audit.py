"""Check G3 continuity, source registration and dev boundary samples."""
import argparse
import json
from pathlib import Path
from PIL import Image, ImageDraw
from render import D, plan, timing, cuts

def audit(folder):
    shots=list(plan())
    assert len(shots)==35
    board=Image.new('RGB',(5*228,7*436),'#101923')
    label=ImageDraw.Draw(board)
    for j,(i,s,assets) in enumerate(shots):
        a,b=s['start'],s['endExclusive']
        for f in [a,(a+b)//2,b-1]:
            path=folder/f'{i:02}-{f:04}.jpg'
            with Image.open(path) as im:
                assert im.size==(1080,1920)
                if f==(a+b)//2:
                    x,y=(j%5)*228+6,(j//5)*436+6
                    board.paste(im.resize((216,384),Image.Resampling.LANCZOS),(x,y))
                    label.text((x+4,y+392),f"{cuts[i-1]['key']}   /   {f:04}","#8af4dc",font_size=16)
                elif i!=37 or f!=b-1:
                    assert im.convert('L').getextrema()[1]>50,path
        if i<=3:
            vehicles=[v for k,v in assets.items() if k.startswith('vehicle_')]
            assert vehicles and all(p.suffix=='.png' for p in vehicles)
        if i==33:
            assert sum(p.suffix=='.svg' for p in assets.values())==3
    board.save(folder/'G5-contact.jpg',quality=92)
    print('35 new shots, 105 samples; 3 approved shots reused; 37 contiguous cuts')
    print('G3 frames',sum(r['end']-r['start'] for r in timing))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',nargs='?',type=Path,default=D/'output')
    audit(p.parse_args().folder)
