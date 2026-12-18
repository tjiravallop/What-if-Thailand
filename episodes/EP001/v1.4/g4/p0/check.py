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
