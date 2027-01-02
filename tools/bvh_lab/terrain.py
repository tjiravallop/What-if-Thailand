"""Motion C on the pinned Terrain Phase 2 stage, isolated from production."""
import argparse
import base64
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright
from batch import HERE, prepare, scripts
from compare import APPROVED, TAKES, track

ROOT = HERE.parents[1]


def profiles(src):
    items = json.loads((HERE/'batch01.json').read_text())
    result = {}
    for item in items:
        name = item['id']
        if name not in TAKES:
            continue
        frames,_ = prepare(src,item)
        phases = np.array([r['phase'] for r in track(name,frames)])
        # Right stance => left swing. Measure clearance relative to support
        # so the centred BVH hip does not inject a second vertical motion.
        diff = np.array([p['LeftFoot'][1]-p['RightFoot'][1] for p in frames])
        clearance = np.maximum(0,np.where(phases%1<.5,diff,-diff))
        start = TAKES[name][1]
        grid = np.arange(64)/64
        curve = np.interp(start+(grid-start)%1,phases,clearance)
        result[name] = (curve/max(curve.max(),1e-6)*(.065 if name=='09_01' else .024)).tolist()
    return result


def render(src,terrain,out,paths):
    out.mkdir(exist_ok=True,parents=True)
    work = Path(os.environ['WORK'])
    lib = terrain/'creative/library/terrain'
    files = [*scripts(work/'scratch/f/creative/pose_rig'),work/'input/creative/library/motion/adapter.js',
             ROOT/'.agents/skills/wit-production/scripts/vendor/three.min.js',
             terrain/'.agents/skills/wit-stage-onescene/engine/camera_rig.js',
             lib/'terrain_adapter.js',lib/'terrain_path.js',lib/'terrain_path_stage.js',
             HERE/'view.js',HERE/'arms.js',HERE/'terrain.js']
    curves = {name:r['liftM'] for name,r in APPROVED.items()}
    if src is not None and profiles(src)!=curves:
        raise ValueError('BVH profiles differ from reviewed Motion C registry')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'),
                                     args=['--enable-unsafe-swiftshader'])
        page = browser.new_page()
        for file in files:
            page.add_script_tag(path=str(file))
        page.evaluate('async curves=>{await Promise.all([F3Rig.ready,F3Wardrobe.ready]);connectMotionC(curves)}',curves)
        for key in paths:
            cfg = json.loads(next((lib/'examples/paths').glob(key+'_*.json')).read_text())
            cfg.update(pair='02/02A',actor='02',heightM=1.76)
            meta = page.evaluate("cfg=>initTerrainPathStage({cfg,width:432,height:768})",cfg)
            print(key,meta['totalFrames'],flush=True)
            rows = []
            cmd = ['ffmpeg','-v','error','-y','-framerate','24','-f','image2pipe','-i','-',
                   '-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-pix_fmt',
                   'yuv420p','-movflags','+faststart',str(out/(key+'.mp4'))]
            with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
                for f in range(meta['totalFrames']):
                    data = page.evaluate('f=>renderPathFrame(f,{showHud:false})',f)
                    rows.append(data['telemetry'])
                    enc.stdin.write(base64.b64decode(data['png']))
                    if f%50==0:
                        print(key,f,rows[-1].get('palms'),flush=True)
            if enc.returncode:
                raise RuntimeError(key)
            events = page.evaluate('()=>extractPathEvents()')
            (out/(key+'.json')).write_text(json.dumps(dict(meta=meta,rows=rows,events=events)))
        browser.close()


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--src',type=Path,help='Optional source verification')
    for name in ('terrain','out'):
        cli.add_argument(name,type=Path)
    cli.add_argument('paths',nargs='+',
                     choices=['p01','p02','p03','p04','p05'])
    args = cli.parse_args()
    render(args.src,args.terrain,args.out,args.paths)
