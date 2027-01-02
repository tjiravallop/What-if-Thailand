"""Render an isolated CMU review set with native Motion Adapter references."""
import argparse
import base64
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from playwright.sync_api import sync_playwright
from pilot import HERE, FPS, read_bvh, sample, scripts


def prepare(src, item):
    path = src / (item['id']+'.bvh')
    data = path.read_bytes()
    if hashlib.sha1(b'blob %d\0' % len(data)+data).hexdigest() != item['blob']:
        raise ValueError(f'Unexpected source {path}')
    dt, pos = read_bvh(path)
    if np.linalg.norm(np.diff(pos['Hips'][1:],axis=0),axis=1).max() > 1:
        raise ValueError(f'Hip discontinuity {path}')
    frames = sample(dt,pos)
    belt = np.array([f['LeftUpLeg'] for f in frames])-np.array([f['RightUpLeg'] for f in frames])
    belt_angle = np.unwrap(np.arctan2(-belt[:,2],belt[:,0]))
    if item['group'] == 'turn':
        yaw = gaussian_filter1d(belt_angle,min(5,len(frames)/16),mode='nearest')
    else:
        yaw = gaussian_filter1d(belt_angle,5)
        yaw[:] = np.median(yaw)
    for f,a in zip(frames,yaw):
        c,s = np.cos(a),np.sin(a)
        origin = np.array(f['Hips'])
        for k,v in f.items():
            x,y,z = v-origin
            f[k] = [c*x-s*z,y,s*x+c*z]
    return frames,np.degrees(yaw-yaw[0]).tolist()


def render(page, item, poses, angles, out, comparison=None, hybrid=None):
    name = item['id']
    if comparison is not None:
        name += '_'+str(comparison[0]['angle'])
    tmp = out/(name+'.tmp.mp4')
    cmd = ['ffmpeg','-v','error','-y','-framerate',str(FPS),'-f','image2pipe','-i','-',
           '-c:v','libx264','-threads','3','-preset','veryfast','-crf','16',
           '-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)]
    running = any(k in item['title'].lower() for k in ('run','jog'))
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for i,(pose,a) in enumerate(zip(poses,angles)):
            meta = dict(item,yaw=a,running=running)
            if comparison is not None:
                meta["compare"] = comparison[i]
            if hybrid is not None:
                meta["hybrid"] = hybrid[i]
            image = page.evaluate('args=>drawPilot(...args)',[pose,i,len(poses),0,meta])
            enc.stdin.write(base64.b64decode(image))
    if enc.returncode:
        raise RuntimeError(name+' encode failed')
    n = subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_entries',
                                 'stream=nb_read_frames','-of','json',str(tmp)])
    if int(json.loads(n)['streams'][0]['nb_read_frames'])!=len(poses):
        raise ValueError(name+' dropped frames')
    tmp.replace(out/(name+'.mp4'))


def main(src,out,group=None,hybrid=False):
    items = json.loads((HERE/'batch01.json').read_text())
    if any(len({i[k] for i in items})!=30 for k in ('id','blob')) or len(items)!=30:
        raise ValueError('Expected 30 distinct takes')
    out.mkdir(parents=True,exist_ok=True)
    work = Path(os.environ['WORK'])
    paths = scripts(work/'scratch/f/creative/pose_rig')
    if group:
        items = [i for i in items if i['group']==group]
    prepared = [prepare(src,item) for item in items]
    tracks = [None]*len(items)
    if hybrid:
        from strides import sync
        out = out/'hybrid-c'
        out.mkdir(exist_ok=True)
        tracks = [sync(item,frames) for item,(frames,_) in zip(items,prepared)]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
        page = browser.new_page()
        for path in [*paths,work/'input/creative/library/motion/adapter.js',HERE/'view.js',HERE/'arms.js']:
            page.add_script_tag(path=str(path))
        page.evaluate('async()=>{await Promise.all([F3Rig.ready,F3Wardrobe.ready])}')
        for item,(poses,angles),timing in zip(items,prepared,tracks):
            print(item['id'],len(poses),round(angles[-1]),flush=True)
            render(page,item,poses,angles,out,hybrid=timing)
        browser.close()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('src',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--group',choices=['walk','run','brake','turn'])
    parser.add_argument('--hybrid-c',action='store_true')
    args = parser.parse_args()
    main(args.src,args.out,args.group,args.hybrid_c)
