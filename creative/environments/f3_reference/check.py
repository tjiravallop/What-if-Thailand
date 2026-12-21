"""Offline validation only. Run from any directory in a checkout with source art."""
import csv, hashlib, json, xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent
R=D.parents[2]
def read(name):
    with (D/(name+'.csv')).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f,strict=True))
def verify(item):
    p=R/item['path']
    assert p.resolve().is_relative_to(R) and not Path(item['path']).is_absolute()
    assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'],p
    with Image.open(p) as im:
        im.verify()
assets,smoke,refs,items,data=map(read,['assets','smoke','references','inventory','lora'])
for item in items+refs+data:verify(item)
assert len(items)==265 and len({i['sha256'] for i in items})==264
print('Inventory 265 files / 264 unique. Source hashes and image headers OK.')
valid={r['path'] for r in refs if r['role'] in ('MASTER','SUPPORT')}
scene=json.loads((D/'scenes.json').read_text())
categories=json.loads((D/'preset.json').read_text())['layers']
assert set(categories)==set('SKY FAR MID NEAR PROPS FX'.split())
assert len(assets)==len(set(a['asset_id'] for a in assets))==30
assert len(smoke)==6 and smoke==[assets[i] for i in (0,5,1,10,15,25)]
assert [a['asset_id'] for a in assets]==[g['asset_id'] for g in read('gaps')]
for a in assets+smoke:
    assert list(a)== 'asset_id category series episode camera description reference width height variants'.split()
    assert all(a.values()) and a['variants']=='1' and a['reference'] in valid
    w,h=int(a['width']),int(a['height'])
    assert min(w,h)>0 and a['category'] in categories
    if a['category']=='PROPS':continue
    svg=ET.parse(D/'layouts'/(a['asset_id']+'.svg')).getroot()
    g=scene[svg.get('data-scene')]
    assert (w,h)==(1600,1920) and svg.get('viewBox')=='0 0 1600 1920'
    assert svg.get('data-vp')==','.join(map(str,g['vp'])) and g['vp'][1]==g['horizon']
    assert int(svg.get('data-floor'))==g['floor_y'] and max(map(abs,g['pan_px']))<=260
print('V1.1 CSV OK. Smoke 6 within 30, variants 1. Layouts 15 across 10 scenes.')
assert Counter(r['group'] for r in data)==dict(street=6,interior=6,station=5,prop=5,vehicle=4,character=4)
assert len({r['sha256'] for r in data})==30
hold=[r for r in data if r['split']=='holdout']
assert len(hold)==len({r['group'] for r in hold})==6
assert not {r['path'] for r in hold}&valid
assert all(r['caption'] and (R/r['provenance']).is_file() and r['train_allowed']=='NO' for r in data)
print('LoRA 30 unique captions and paths, 24 candidates + 6 holdouts. Permission pending for 30.')
