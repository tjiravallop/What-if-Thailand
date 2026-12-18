"""Check the exported stills and screen-space contacts."""
from pathlib import Path
import json
from PIL import Image
import numpy as np

D = Path(__file__).resolve().parent
cuts = json.loads((D.parents[1]/'boards/timing.json').read_text())[14:17]
count = 0
for row in cuts:
    name = row['shot'][-9:]
    d = D/name
    data = json.loads((d/'stack.json').read_text())
    assert [data['start'],data['endExclusive']] == [row['start'],row['end']]
    assert data['actors']['G01']['flip'] is False
    assert sorted(p.stem for p in d.glob('*.png')) == sorted(data['layers'])
    masks = {}
    for layer in data['layers']:
        with Image.open(d/(layer+'.png')) as im:
            assert im.size == (1080,1920) and im.getbbox()
            masks[layer] = np.array(im.getchannel('A')) > 127
        count += 1
    def overlap(a,b):
        n = np.count_nonzero(masks[a] & masks[b])
        print(name,a,b,n)
        assert n > 200
    if name=='SC06_SH01':
        for label,(x,y) in data['probes'].items():
            assert masks['foreground_shoulder'][y,x] == (label=='mouth')
        overlap('G01_front','Z01_grip')
    if name=='SC06_SH02':
        overlap('TON','DAN_bag')
        overlap('G01_right_grip','G01_front')
    if name=='SC05_SH03':
        masks['Z01'] = masks['Z01_back'] | masks['Z01_front']
        overlap('G01_front','Z01')
for preview in [r['shot'][-9:] for r in cuts]+['FAH-POV']:
    with Image.open(D/(preview+'.jpg')) as im:
        assert im.size==(1080,1920)
        im.verify()
print('OK',count,'layers')

# R02: test projected POV coverage and separation below the orange wrist.
def mask(path):
    with Image.open(D/path) as im:
        assert im.size==(1080,1920)
        return np.array(im.getchannel('A')) > 127

orange = mask('SC05_SH03/G01_front.png') | mask('SC05_SH03/G01_back.png')
blue = mask('SC05_SH03/G03.png')
assert not (orange & blue)[1540:].any()
ys, xs = np.indices((1920,1080))
px = ((xs+90)/1.15).astype(int)
py = ((ys+96)/1.15).astype(int)
old = mask('SC06_SH01/foreground_shoulder.png')[py,px]
new = mask('FAH-POV-shoulder.png')[py,px]
assert new.mean() < old.mean()
# Main lens probes are in actor space (offset -48,-96 in phone view).
for point, covered in [((581,1029),True),((593,940),False)]:
    x,y = point
    assert new[round(y*1.15-96),round(x*1.15-48)] == covered
print(f'POV shoulder coverage {old.mean():.2%} -> {new.mean():.2%}')
