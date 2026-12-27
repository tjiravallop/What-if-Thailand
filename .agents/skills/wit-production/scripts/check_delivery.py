"""Opt-in spot checks on decoded CFR delivery. Runs independently of the renderer."""
import argparse
from collections import deque
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess as sp

import numpy as np
from PIL import Image, ImageDraw


def decode(path, args):
    return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),*args,'-'])


def check_clock(path, fps, audio=False):
    # framehash alone rounds timestamps to the encoder time base.
    streams = json.loads(sp.check_output([
        'ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,start_time',
        '-of', 'json', str(path)]))['streams']
    for kind in (['video', 'audio'] if audio else ['video']):
        stream = next((s for s in streams if s['codec_type'] == kind), None)
        if not stream or stream.get('start_time') is None or float(stream['start_time']) != 0:
            raise ValueError(f'Expected {kind} starting at zero')
    timing = json.loads(sp.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'stream=time_base:packet=pts', '-of', 'json', str(path)]))
    tick = Fraction(timing['streams'][0]['time_base'])
    for i, pts in enumerate(sorted(p['pts'] for p in timing['packets'])):
        if abs(pts - i / (fps * tick)) > Fraction(1, 2):
            raise ValueError(f'Unexpected video timestamp at frame {i}')


def picture(path):
    # Include dimensions and presentation times, not container metadata.
    lines = decode(path,['-map','0:v:0','-fps_mode','passthrough','-f','framehash']).decode().splitlines()
    fmt = [line for line in lines if line.startswith(('#dimensions','#sar','#tb'))]
    frames = [line.split(',')[2:] for line in lines if not line.startswith('#')]
    return fmt, frames


def compare(a,b):
    fmt,x = a
    fmt2,y = b
    return dict(same_format=fmt==fmt2, changed_frames=[
        i for i in range(max(len(x),len(y))) if x[i:i+1]!=y[i:i+1]])


def flash(a,b,c):
    # Large excursion in a small area followed by immediate return, on reduced luma.
    def patches(v):
        return np.abs(v).reshape(16,10,9,10).mean(axis=(1,3))
    return bool(np.any((np.minimum(patches(a-b),patches(c-b))>45) & (patches(a-c)<9)))


def scan(path,cuts,picks):
    images, flags = {}, []
    history = deque(maxlen=3)
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-map','0:v:0',
         '-fps_mode','passthrough','-vf','scale=180:320:flags=area','-pix_fmt','rgb24','-f','rawvideo','-']
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        count = 0
        while raw:=proc.stdout.read(180*320*3):
            img = Image.frombytes('RGB',(180,320),raw)
            if count in picks:
                images[count]=img
            if count in cuts:
                history.clear()
            history.append(np.asarray(img.convert('L').resize((90,160)),dtype=np.int16))
            if len(history)==3 and flash(*history):
                flags.append(count-1)
            count+=1
    if proc.returncode or not count:
        raise ValueError('Video decode failed')
    return images, flags, count


def sheet(path, centers, images):
    board = Image.new('RGB',(558,350*len(centers)),'#112931')
    pen = ImageDraw.Draw(board)
    for row,f in enumerate(sorted(centers)):
        for col,j in enumerate((f-1,f,f+1)):
            if j in images:
                x,y=col*186+3,row*350+3
                board.paste(images[j],(x,y))
                pen.text((x+8,y+325),f'f{j}',fill='#ffbf58' if j==f else 'white')
    board.save(path,quality=92)


def inspect_delivery(path, episode, out, extra=(), quiet=(), reference=None, *, inspect=()):
    fps = episode.get('series', {}).get('fps', episode.get('fps', 24))
    if fps != 24 or not episode['shots']:
        raise ValueError('Expected 24 fps, non-empty Studio shots')
    lengths = [q['frames'] for q in episode['shots']]
    n = sum(lengths)
    if not all(isinstance(f, int) and f > 0 for f in lengths):
        raise ValueError('Invalid shot length')
    cuts = set(np.cumsum(lengths)[:-1].tolist()) | set(extra)
    if not all(0<f<n for f in cuts):
        raise ValueError('Invalid cut')
    picks = {j for f in cuts | set(inspect) for j in (f-1,f,f+1) if j<n}
    check_clock(path, fps, bool(quiet))
    images, flags, count = scan(path,cuts,picks)
    if count!=n:
        raise ValueError(f'Decoded {count}, expected {n}')
    fmt, rows = picture(path)
    if f'#tb 0: 1/{fps}' not in fmt or len(rows)!=n or any(
            int(row[0])!=i or int(row[1])!=1 for i,row in enumerate(rows)):
        raise ValueError('Expected matching CFR timeline starting at frame zero')
    report = dict(frames=n,fps=fps,cuts=sorted(cuts),inspect_flash=flags,
                  picture_sha256=hashlib.sha256(json.dumps([fmt,rows]).encode()).hexdigest())
    errors = []
    if reference:
        check_clock(reference, fps)
        diff = compare(picture(reference),(fmt,rows))
        report['reference']=diff
        if not diff['same_format'] or diff['changed_frames']:
            errors.append('picture mismatch')
    if quiet:
        data = decode(path,['-map','0:a:0','-ar','48000','-ac','2','-f','f32le'])
        pcm = np.frombuffer(data,dtype='<f4').reshape(-1,2)
        report['quiet']=[]
        for a,b in quiet:
            start,end=[round(f*48000/fps) for f in (a,b)]
            if not 0<=a<b<=n or end>len(pcm):
                raise ValueError('Invalid or incomplete rest')
            peak=float(np.max(np.abs(pcm[start:end])))
            if not np.isfinite(peak) or peak>0.001:
                errors.append(f'audio in [{a},{b})')
            levels = np.abs(pcm[start:end]).reshape(b-a,-1).max(axis=1)
            bad = np.flatnonzero(~np.isfinite(levels) | (levels > .001)) + a
            report['quiet'].append(dict(start=a,end=b,peak=peak,bad_frames=bad.tolist(),
                                        peak_dbfs=float(20*np.log10(peak)) if peak else None))
    out.mkdir(parents=True,exist_ok=True)
    if cuts:
        sheet(out/'joins.jpg', cuts, images)
    if inspect:
        sheet(out/'poses.jpg', inspect, images)
    report['errors']=errors
    return report


def check(path, episode, out, extra=(), quiet=(), reference=None):
    report = inspect_delivery(path, episode, out, extra, quiet, reference)
    (out/'delivery.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report))
    return int(bool(report['errors']))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('movie',type=Path)
    cli.add_argument('episode',type=Path)
    cli.add_argument('out',type=Path)
    cli.add_argument('--cut',action='append',type=int,default=[])
    cli.add_argument('--quiet',action='append',nargs=2,type=int,default=[])
    cli.add_argument('--same-picture',type=Path)
    args=cli.parse_args()
    raise SystemExit(check(args.movie,json.loads(args.episode.read_text()),args.out,
                           args.cut,args.quiet,args.same_picture))
