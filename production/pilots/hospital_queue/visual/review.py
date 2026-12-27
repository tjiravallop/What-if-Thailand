"""Join already-rendered pilot frames, rejecting gaps and stale shot assignments."""
import argparse
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('plates', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args()
paths = []
for i,end in enumerate([72,144,240,300,384,504,576],1):
    for f in range(len(paths),end):
        path = args.plates/f'HQ{i:02}-{f:03}.png'
        if not path.is_file():
            raise FileNotFoundError(path)
        with path.open('rb') as fp:
            header=fp.read(24)
        if header[16:24] != (540).to_bytes(4,'big')+(960).to_bytes(4,'big'):
            raise ValueError(f'Expected 540x960 at {path}')
        paths.append(path)
if len({path.read_bytes() for path in paths[-6:]})!=1:
    raise ValueError('Final six frames must hold')
with subprocess.Popen(['ffmpeg','-v','error','-n','-framerate','24','-f','image2pipe',
                       '-c:v','png','-i','pipe:0','-an','-c:v','libx264','-crf','16',
                       '-pix_fmt','yuv420p','-movflags','+faststart',str(args.output)],
                      stdin=subprocess.PIPE) as proc:
    for path in paths:
        proc.stdin.write(path.read_bytes())
if proc.returncode:
    raise SystemExit(proc.returncode)
