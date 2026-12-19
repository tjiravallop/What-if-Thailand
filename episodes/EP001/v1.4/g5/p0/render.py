"""Sample a half-open range of absolute G3 frames. Build the P5 bundle once first."""
import argparse
import base64
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ART = HERE.parents[1] / 'g4/p0'
RIG = HERE.parents[4] / 'creative/pose_rig/output'
NAMES = ['SC05_SH03', 'SC06_SH01', 'SC06_SH02']


def sources():
    shots = [json.loads((ART / name / 'stack.json').read_text()) for name in NAMES]
    timing = json.loads((HERE.parents[1] / 'boards/timing.json').read_text())
    cuts = [(r['shot'][-9:], r['start'], r['end']) for r in timing if r['shot'][-9:] in NAMES]
    assert cuts == list(zip(NAMES, [1224, 1320, 1371], [1320, 1371, 1464]))
    assets = {}
    for i, (name, start, end) in enumerate(cuts):
        shot = shots[i]
        assert (shot['start'], shot['endExclusive'], shot['fps']) == (start, end, 24)
        for layer in shot['layers']:
            if layer.removesuffix('_front').removesuffix('_back') in shot['actors']:
                continue
            assets[f'{i}/{layer}'] = ART / name / (layer + '.png')
    assets['pov'] = ART / 'FAH-POV-shoulder.png'
    return dict(stacks=shots, assets={k: base64.b64encode(v.read_bytes()).decode() for k,v in assets.items()})


def frames(numbers, pov, preview):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=True, args=['--disable-gpu'],
                                     executable_path=os.getenv('CHROME') or shutil.which('chromium'))
        page = browser.new_page()
        for src in (RIG/'f3-rig.js', RIG/'f3-wardrobe.js', HERE/'motion.js', HERE/'stage.js'):
            page.add_script_tag(path=str(src))
        page.evaluate('async data=>{window.paint=await pilotStage(data)}', sources())
        for frame in numbers:
            item = page.evaluate('opts=>paint(opts)', dict(frame=frame,pov=pov,preview=preview))
            yield item['qc'], base64.b64decode(item['data'])
        browser.close()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--start', type=int)
    p.add_argument('--end', type=int)
    p.add_argument('--pov', action='store_true')
    p.add_argument('--stills', type=int, nargs='+')
    p.add_argument('--output', type=Path, default=HERE/'output')
    args = p.parse_args()
    lo, hi = (1320, 1371) if args.pov else (1224, 1464)
    a = lo if args.start is None else args.start
    b = hi if args.end is None else args.end
    numbers = args.stills or range(a,b)
    if not numbers or not all(lo <= f < hi for f in numbers):
        p.error(f'frames must lie within [{lo},{hi})')
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    name = 'FAH-POV' if args.pov else 'EP001-G5-P0'
    name += '-stills' if args.stills else f'-{a}-{b}'
    rows = []
    with tempfile.TemporaryDirectory(dir=out, prefix=name+'-') as td:
        tmp = Path(td)
        movie = name+'.mp4'
        if args.stills:
            for qc, data in frames(numbers,args.pov,True):
                rows.append(qc)
                jpg = f"{name}-{qc['frame']}.jpg"
                (tmp/jpg).write_bytes(data)
                os.replace(tmp/jpg,out/jpg)
        else:
            command = ['ffmpeg','-v','error','-f','image2pipe','-framerate','24','-c:v','png',
                       '-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                       '-c:v','libx264','-crf','16','-preset','fast','-threads','2','-colorspace','bt709',
                       '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(tmp/movie)]
            with subprocess.Popen(command, stdin=subprocess.PIPE) as enc:
                for qc, data in frames(numbers,args.pov,False):
                    rows.append(qc)
                    enc.stdin.write(data)
                enc.stdin.close()
                if enc.wait():
                    raise RuntimeError('encoding failed')
            os.replace(tmp/movie,out/movie)
        audit = name+'.json'
        lines = (json.dumps(row, separators=(',', ':')) for row in rows)
        (tmp/audit).write_text('[\n' + ',\n'.join(lines) + '\n]\n')
        os.replace(tmp/audit,out/audit)
        print(name,len(rows),'frames')


if __name__ == '__main__':
    main()
