"""Offline P3-E.1 probes. Run from repository root after building F3."""
import base64
import hashlib
import json
import shutil
import sys
import time
from copy import deepcopy
from pathlib import Path

import psutil
from PIL import Image, ImageChops, ImageDraw
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/'.agents/skills/wit-production/scripts'))
import stage_25d as stage
import bts_visual as visual
from validate_stage_25d import validate_episode

ep = json.loads((HERE.parent/'bts_visual_demo/episode.json').read_text())
opts = dict(version='P3-E.1', cutout=True, footShadow=True, doorLight=True, post=True)
out = HERE/'output'
out.mkdir(exist_ok=True)
probes = list(zip(ep['shots'], [[0,70],[81,85],[144,160,193,239],[240,311]], [0,72,144,240]))
for name,eye,x,yaw in [('inside',-1.08,2.35,270),('outside',4.1,.48,90)]:
    q = deepcopy(ep['shots'][0])
    q['actors'] = [q['actors'][0]]
    q['actors'][0].update(at=[x,0,.35], yaw=yaw)
    q['frames'] = 2
    q['stage']['camera'] = [dict(f=f,eye=[eye,1.47,.35],target=[x,1.31,.35],fovY=43) for f in [0,1]]
    probes.append((q,[name],0))

libs = [stage.THREE,*stage.PLANNERS,*(ROOT/f'creative/pose_rig/output/f3-{k}.js'
                                     for k in ('rig','wardrobe','scenes'))]
report = {'runtime':stage.runtime_key(),'hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
          for p in [*libs,stage.SCRIPT,*stage.BTS_LIBS,stage.BTS_MAPS,stage.BTS_LIBRARY]},'frames':{}}
def start(q):
    validate_episode(dict(ep,shots=[q]))
    stage.load_bts(page,q)
    page.evaluate(stage.SCRIPT.read_text(),dict(shot=q,series=ep['series'],width=540))

def stop():
    page.evaluate("window.dispatchEvent(new Event('pagehide'))")

with sync_playwright() as pw:
    browser = pw.chromium.launch(args=stage.FLAGS,executable_path=shutil.which('chromium'))
    page = browser.new_page()
    page.route('**/*',lambda route:route.abort())
    for lib in [*libs,HERE/'gates.js']:
        page.add_script_tag(path=str(lib))
    q = deepcopy(ep['shots'][0])
    q['stage']['visual'] = dict(version='P3-E.1',glb=dict(path=visual.KETTLE,sha256=visual.PIN,
                                                        at=[.2,0,.4],yaw=90))
    start(q)
    page.evaluate('frameAt(0)')
    report['glb'] = page.evaluate("""() => {
      const {group,anchors,triCount}=kettleProbe
      const box=new THREE.Box3().setFromObject(group)
      return [triCount,box.min.y,box.max.y,...anchors.spoutTip.getWorldPosition(new THREE.Vector3()).toArray()]
    }""")
    print('GLB',report['glb'],flush=True)
    assert report['glb'][0]>0 and all(abs(a-b)<1e-5 for a,b in zip(report['glb'][1:],[0,.26,.2,.169,.563]))
    stop()
    reverse_only = '--reverse-only' in sys.argv
    if reverse_only:
        prior = json.loads((out/'metrics.json').read_text())
        prior['reverseHashes'] = report['hashes']
        report = prior
    for src,frames,offset in probes:
        if reverse_only and src['id']!='SH04':
            continue
        for variant in ['base','depth','fx']:
            if reverse_only and variant != 'fx':
                continue
            q = deepcopy(src)
            if variant!='base':
                q['stage']['visual'] = opts if variant=='fx' else dict(version='P3-E.1',cutout=True)
            if src['id']=='SH04' and variant=='fx':
                q['stage']['visual'] = dict(opts,extendSky=True)
            start(q)
            report[src['id']+variant] = page.evaluate('btsAudit')
            for n in frames:
                f = n-offset if isinstance(n,int) else 0
                key = f'{n}_{variant}'
                t = time.monotonic()
                r = page.evaluate('f=>frameAt(f)',f)
                secs = time.monotonic()-t
                (out/(key+'.png')).write_bytes(base64.b64decode(r.pop('png')))
                r.update(page.evaluate('audit'),seconds=round(secs,3))
                r['rssMiB'] = sum(p.memory_info().rss for p in psutil.Process().children(recursive=True)
                                  if p.is_running())//2**20
                if variant!='base':
                    a,b = [Image.open(out/f'{n}_{v}.png').convert('RGB') for v in ('base',variant)]
                    diff = ImageChops.difference(a,b)
                    r['pixels'] = sum(bool(max(pixel)) for pixel in diff.get_flattened_data())
                    ref = report['frames'][f'{n}_base']
                    assert r['qa']==ref['qa'] and r['contacts']==ref['contacts']
                print(key,r['calls'],r['floor'],r['gap'],r['portal'],len(r['edges']),r.get('pixels'),flush=True)
                report['frames'][key] = r
            stop()
            (out/'metrics.json').write_text(json.dumps(report,indent=2))
    browser.close()

sheet = Image.new('RGB',(3*270*2,6*510),'#13212d')
for i,n in enumerate(n for _,frames,_ in probes for n in frames):
    for j,v in enumerate(['base','depth','fx']):
        x,y = (i%2*3+j)*270,i//2*510
        sheet.paste(Image.open(out/f'{n}_{v}.png').resize((270,480),Image.Resampling.LANCZOS),(x,y+30))
        ImageDraw.Draw(sheet).text((x+8,y+8),f'{n}   {v}',fill='white')
sheet.save(HERE/'comparison.jpg',quality=94)
