"""Isolated CMU 2010 walk pilot. No production timeline or clip writes."""
import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/'episodes/EP001/onescene_v1/boards'))
from rig_guard import scripts

FPS = 24
PARTS = ['Arm','ForeArm','Hand','HandIndex1','UpLeg','Leg','Foot','ToeBase']


def read_bvh(path):
    header, motion = path.read_text().split('MOTION')
    stack, nodes = [], {}
    count = 0
    for line in header.splitlines():
        words = line.split()
        if not words:
            continue
        tag = words[0]
        if tag in ('ROOT', 'JOINT'):
            name = words[1]
            if name in nodes:
                raise ValueError(name)
            nodes[name] = dict(parent=stack[-1] if stack else None)
        elif tag == 'End':
            name = None
        elif tag == '{':
            stack.append(name)
        elif tag == '}':
            stack.pop()
        elif tag == 'OFFSET' and stack[-1]:
            nodes[stack[-1]]['offset'] = np.array(words[1:], float)
        elif tag == 'CHANNELS':
            channels = words[2:]
            if len(channels) != int(words[1]):
                raise ValueError(line)
            nodes[stack[-1]]['channels'] = list(enumerate(channels, count))
            count += len(channels)
    lines = motion.strip().splitlines()
    dt = float(lines[1].split(':')[1])
    values = np.loadtxt(lines[2:])
    if stack or dt<=0 or not np.isfinite(values).all() or values.shape != (int(lines[0].split(':')[1]),count):
        raise ValueError('Invalid motion samples')
    pos, rot = {}, {}
    for name, node in nodes.items():
        parent = node['parent']
        offset = np.tile(node['offset'],(len(values),1))
        axes, angles = '', []
        for j, channel in node['channels']:
            if channel.endswith('position'):
                offset[:, 'XYZ'.index(channel[0])] += values[:,j]
            elif channel.endswith('rotation'):
                axes += channel[0]
                angles.append(values[:,j])
            else:
                raise ValueError(channel)
        local = Rotation.from_euler(axes,np.array(angles).T,degrees=True)
        pos[name] = pos[parent]+rot[parent].apply(offset) if parent else offset
        rot[name] = rot[parent]*local if parent else local
    return dt,pos


def sample(dt,pos):
    # CMU 2010 frame zero is a calibration pose. Interpolate world positions,
    # then normalize segment directions on the target to preserve its proportions.
    times = np.arange(1,len(pos['Hips']))*dt
    ticks = np.arange(times[0],times[-1]+1e-8,1/FPS)
    names = ['Hips','Neck','Head']+[s+p for s in ('Right','Left') for p in PARTS]
    data = {n:np.stack([np.interp(ticks,times,x) for x in pos[n][1:].T],axis=1)
            for n in names}
    return [{k:v[i].tolist() for k,v in data.items()} for i in range(len(ticks))]


def render(samples, out):
    paths = scripts(Path(os.environ['WORK'])/'scratch/f/creative/pose_rig')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
        page = browser.new_page()
        for path in paths:
            page.add_script_tag(path=str(path))
        page.add_script_tag(path=str(HERE/'view.js'))
        page.evaluate('async()=>{await Promise.all([F3Rig.ready,F3Wardrobe.ready])}')
        cmd = ['ffmpeg','-v','error','-y','-framerate',str(FPS),'-f','image2pipe','-i','-',
               '-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(out)]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
            for i, pose in enumerate(samples):
                image = page.evaluate('args=>drawPilot(...args)',[pose,i,len(samples),samples[0]["Hips"][0]])
                enc.stdin.write(base64.b64decode(image))
        if enc.returncode:
            raise RuntimeError('encoder failed')
        browser.close()


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',type=Path)
    cli.add_argument('output',type=Path)
    args=cli.parse_args()
    dt,pos=read_bvh(args.source)
    poses=sample(dt,pos)
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'samples.json').write_text(json.dumps(poses,allow_nan=False))
    print(len(pos['Hips']),1/dt,len(poses),flush=True)
    render(poses,args.output/'walk.mp4')
