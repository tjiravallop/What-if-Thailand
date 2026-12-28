"""Summarize real check.py samples, never infer QA from output file names."""
import json
from pathlib import Path
from statistics import median

here = Path(__file__).resolve().parent
data = json.loads((here/'output/metrics.json').read_text())
frames = data.pop('frames')
fixture = json.loads((here.parent/'bts_visual_demo/episode.json').read_text())
demo = json.loads((here/'episode.json').read_text())
for q in demo['shots']:
    if q['id']=='SH04':
        assert q['stage']['visual'].pop('extendSky') is True
    assert q['stage'].pop('visual') == dict(version='P3-E.1',cutout=True,footShadow=True,post=True,doorLight=True)
assert demo == fixture
assert len(frames)==36
rows = []
for f in [0,70,81,85,144,160,193,239,240,311,'inside','outside']:
    a,b,c = [frames[f'{f}_{mode}'] for mode in ('base','depth','fx')]
    for r in [a,b,c]:
        assert r['contacts']==a['contacts'] and r['qa']==a['qa']
        assert all(d is not None and abs(d-.3)<.003 for d in r['floor'])
        if r is c:
            assert r['edges']==[], (f,r['edges'])
        else:
            assert r['edges']==a['edges']
        if f in (160,193,239):
            assert r['gap'] is None and r['portal'] is None
        if f in (144,'inside','outside'):
            assert r['portal'] is not None
    rows.append([str(f),b['pixels'],c['pixels'],a['calls'],c['calls'],len(c['qa']['heads']),len(c['contacts'])])
print('frame | depth Δpx | fx Δpx | calls base | calls fx | heads | contacts')
print('---|---:|---:|---:|---:|---:|---:')
for row in rows:
    print(' | '.join(map(str,row)))
for mode in ['base','depth','fx']:
    group=[r for k,r in frames.items() if k.endswith('_'+mode)]
    print(mode, 'median seconds',round(median(r['seconds'] for r in group),3),
          'max sampled children RSS MiB',max(r['rssMiB'] for r in group))
print(a['backend'])
print('GLB',data['glb'])
print('bindings',[(k,v['assets']) for k,v in data.items() if k.endswith('fx')])
