"""4-take review only. Reads the verified Batch 01 sources."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright
from batch import HERE, prepare, render, scripts

# Alternating extrema of right knee minus left knee depth, at 24 fps.
CATALOG = HERE.parents[1]/'creative/library/motion/motion_c.json'
APPROVED = {r['id'].split('.')[1]:r for r in json.loads(CATALOG.read_text())['motions']}
TAKES = {name:(r['peaks'],r['phaseStart']) for name,r in APPROVED.items()}

def track(name,poses,landmarks=None,key=None,settle=None):
    peaks,start = TAKES[name] if landmarks is None else landmarks
    if name in APPROVED:
        settle = APPROVED[name]['settle']
        key = APPROVED[name]['masterArms']
    gap = np.array([p['RightLeg'][2]-p['LeftLeg'][2] for p in poses])
    for i,t in enumerate(peaks):
        direction = (-1)**(i+int(start*2))
        if direction*gap[t] < max(direction*gap[t-1:t+2]):
            raise ValueError('Stride landmark changed')
    step = np.median(np.diff(peaks))
    ticks = [peaks[0]-step,*peaks,peaks[-1]+step]
    phases = np.interp(np.arange(len(poses)),ticks,start+.5*np.arange(-1,len(peaks)+1))
    for i,phase in enumerate(phases):
        fade = np.clip((i-settle[0])/(settle[1]-settle[0]),0,1) if settle else 0
        yield dict(key=key,phase=float(phase),
                   weight=float(1-fade*fade*(3-2*fade)))


def main(src,out):
    work = Path(os.environ['WORK'])
    paths = scripts(work/'scratch/f/creative/pose_rig')
    items = {i['id']:i for i in json.loads((HERE/'batch01.json').read_text())}
    out.mkdir(exist_ok=True,parents=True)
    files = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
        page = browser.new_page()
        for path in [*paths,work/'input/creative/library/motion/adapter.js',HERE/'view.js',HERE/'arms.js']:
            page.add_script_tag(path=str(path))
        page.evaluate('async()=>{await Promise.all([F3Rig.ready,F3Wardrobe.ready])}')
        for name in TAKES:
            poses,angles = prepare(src,items[name])
            for angle in (65,0):
                timing = [dict(row,angle=angle) for row in track(name,poses)]
                print(name,angle,len(poses),flush=True)
                render(page,items[name],poses,angles,out,timing)
                dest = out/f'{name}_{angle}.mp4'
                files.append(dest.name)
        browser.close()
    playlist = out/'abc.txt'
    playlist.write_text(''.join(f"file '{f}'\n" for f in files))
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i',playlist,'-c','copy',
                    '-movflags','+faststart',out/'RigF_ABC.mp4'],check=True)


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
