"""Owner only. Ubuntu 24.04 with systemd user services and unified cgroups."""
import copy
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STUDIO = ROOT / '.agents/skills/wit-production/scripts/studio.py'


def fixture(mode):
    ep = json.loads((HERE / 'episode.json').read_text())
    original = ep['shots'][0]
    ep['shots'] = []
    for i in range(12):
        shot = copy.deepcopy(original)
        shot.update(id=f'ER{i:02}', frames=48)
        shot.pop('captions')
        shot['stage']['camera'][-1]['f'] = 47
        shot['actors'][0]['phase0'] = i / 12
        if mode == '2d':
            # Matched cast and approximate corridor framing on a real 2D plate.
            shot.pop('mode')
            shot.pop('stage')
            shot.update(bg='T37', zoom=[1, 1.38], pan=[0, -35], colorPreset='clean_neutral')
            for j, a in enumerate(shot['actors']):
                a.update(x=[350, 745][j], y=[1550, 1520][j], scale=[3.1, 2.8][j],
                         phase=a.pop('phase0'), angle=[45, 315][j])
                for key in ('at', 'height', 'yaw'):
                    a.pop(key)
        ep['shots'].append(shot)
    return ep


def measure(directory, workers):
    # A new service per trial keeps memory.peak independent of previous runs.
    group = Path('/sys/fs/cgroup') / Path('/proc/self/cgroup').read_text().strip().split('::')[1].lstrip('/')
    start = time.monotonic()
    subprocess.run([sys.executable, STUDIO, 'video', directory, '--full', '--workers', workers], check=True)
    print(json.dumps({'seconds': time.monotonic() - start,
                      'peakGiB': int((group / 'memory.peak').read_text()) / 2**30,
                      'swap': int((group / 'memory.swap.peak').read_text())}))


def trial(directory, workers, hits):
    cmd = ['systemd-run', '--user', '--pipe', '--wait', '--collect', '--quiet',
           '--property=MemoryAccounting=yes', '--property=MemoryMax=52G',
           '--setenv=PATH=' + os.environ['PATH']]
    if os.getenv('CHROME'):
        cmd.append('--setenv=CHROME=' + os.environ['CHROME'])
    cmd.extend([sys.executable, str(Path(__file__).resolve()), '--measure', str(directory), str(workers)])
    out = subprocess.check_output(cmd, text=True)
    actual = sum(line.startswith('reuse ') for line in out.splitlines())
    if actual != hits:
        raise RuntimeError(f'Expected {hits} cache hits, got {actual}')
    data = json.loads(out.splitlines()[-1])
    print(directory.name, workers, hits, data, flush=True)
    return data


def run():
    subprocess.run(['node', 'creative/pose_rig/build.mjs'], cwd=ROOT, check=True)
    for workers in (1, 12):
        medians = {}
        for mode in ('2d', 'stage'):
            runs = []
            for i in range(3):
                with tempfile.TemporaryDirectory(prefix=mode) as directory:
                    path = Path(directory) / 'episode.json'
                    ep = fixture(mode)
                    path.write_text(json.dumps(ep))
                    data = trial(path.parent, workers, 0)
                    if data['swap'] or data['peakGiB'] > (4 if workers == 1 else 48):
                        sys.exit('No-Go: memory')
                    runs.append(data['seconds'])
                    if mode == 'stage' and i == 2:
                        trial(path.parent, workers, 12)
                        ep['shots'][3]['stage']['camera'][1]['fovY'] += 1
                        path.write_text(json.dumps(ep))
                        trial(path.parent, workers, 11)
            medians[mode] = statistics.median(runs)
        ratio = medians['stage'] / medians['2d']
        print(workers, medians, 'ratio', ratio)
        if ratio > 2.5:
            sys.exit('No-Go: time')
    print('Time, memory and reuse passed. Visual and deterministic checks remain separate.')


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--measure':
        measure(*sys.argv[2:])
    elif sys.argv[1:] == ['--owner-run']:
        run()
    else:
        sys.exit('Explicit --owner-run required')
