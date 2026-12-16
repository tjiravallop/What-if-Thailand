"""Check the compiled assets independently of the embedded WebP review."""
from pathlib import Path
import sys,json,hashlib,shutil
import numpy as np
from PIL import Image
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]/'bulk'))
from build import STYLE,ENV
from review import check
out=here/'output/F3_B01_R3'
def alpha(f):
    with Image.open(f) as im:
        return np.array(im.convert('RGBA').getchannel('A'))
def read(f):
    return json.loads(f.read_text())
summary=[]
for row in read(here.parent/'audit/F3_B01_R2.json'):
    t=row['id']
    p=out/'work'/t
    s=read(p/'scene.json')
    prev=read(here/'r2'/t/'scene.json')
    assert s['version']==row['version']+1
    assert s['references']==prev['references'] and s['status']==prev['status']
    assert (p/'far.png').read_bytes()==(here.parent/'work'/t/'far.png').read_bytes()
    style=s['style']
    shutil.copyfile(ENV/STYLE[int(style[6:8])-1],p/'QA'/style)
    for k in ['inputFile','propManifest','referenceUseAudit']:
        assert (p/s[k]).is_file()
    for i,n in enumerate(['far','mid','near']):
        a=alpha(p/(n+'.png'))
        assert a.shape==(1920,1600) and a.max()==255 and a.min()==(255 if not i else 0)
        assert 0<=s['travel'][i]<=260
    m=read(p/'props/manifest.json')
    for v in m.get('props',m).values():
        assert (p/'props'/v['file']).is_file()
    try:
        check(p,dict(id=t,camera=s['camera']))
    except ValueError as exc:
        gate=str(exc)
    else:
        gate='OK'
    assert gate==('requires separate rights review' if t=='T13' else 'check photo date separately')
    if t=='T09':
        assert np.array_equal(alpha(p/'near.png'),np.maximum(alpha(p/'pole_layer.png'),alpha(p/'rail_layer.png')))
    if t=='T10':
        assert not any(m['props'][k]['defaultVisible'] for k in ['queue_sign','roadside_pole'])
        for k in ['scooter_teal','scooter_maroon']:
            v=m['props'][k]
            x=np.where(alpha(p/'props'/v['file'])>128)[1]+v['x']-260
            assert x.max()+s['travel'][1]<1080
    if t=='T11':
        vessel=alpha(p/'boat_optional.png')
        assert vessel.max()==255 and not vessel[:,528:].any()
        assert np.where(vessel>128)[1].max()<=513
    if t=='T12':
        assert (p/s['optionalTraffic']).read_bytes()==(p/s['trafficPresets']['mixed']).read_bytes()
        counts=[]
        for v in m['trafficPresets'].values():
            stage=np.zeros((1920,1600),np.uint8)
            counts.append(len(v['instances']))
            for inst in v['instances'].values():
                x,y=inst['x'],inst['y']
                a=alpha(p/'props'/inst['file'])
                h,w=a.shape
                assert (w,h)==(inst['width'],inst['height']) and inst['view']=='elevated front'
                assert (p/'props'/inst['master']).is_file()
                stage[y:y+h,x:x+w]+=a>128
            assert stage.max()==1 and np.array_equal(stage>0,alpha(p/v['file'])>128)
        assert counts==[16,13,17,17,17]
    if t=='T13':
        assert s['facade']['travel']==s['travel'][0] and not alpha(p/'mid.png')[:500].any()
        assert alpha(p/'facade.png')[:500].max()>0
    summary.append(dict(id=t,version=s['version'],status=s['status'],reference_check=gate,
                        original_zip_sha256=row['sha256'],changes=s['changes']))
    print(t,s['version'],gate,flush=True)
(out/'QA').mkdir(exist_ok=True)
(out/'QA/files.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
