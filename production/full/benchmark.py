"""P8 node benchmark. Only generated test inputs, never an episode."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
from pathlib import Path
from statistics import median
import subprocess
import tempfile

from production.lib.manifest import load_and_validate_manifest
from production.lib.node_metrics import sample_node
from production.lib.safety import publish_bytes
from production.lib.utils import EXPORTS_DIR, REPO_ROOT, sha256_file
from production.p8 import build_episode

NAME = 'P8_NODE_BENCH_10S_R01'


def fixture(frames):
    source = REPO_ROOT / 'episodes/integration_12s/manifest/integration_12s.json'
    m = json.loads(source.read_text())
    m['episode_id'] = NAME if frames == 30 else 'P8_NODE_SMOKE'
    m['title'] = 'P8 render node test'
    actors, html, video = m['shots']
    shots = []
    for i, template in enumerate([actors]*4 + [html, html, video, actors], 1):
        shots.append(dict(deepcopy(template), shot_id=f'B{i:02}', seed=100+i, duration_frames=frames))
    shots[0]['params']['actors'].pop()
    shots[2]['params']['camera'].update(x_to=90, zoom_to=1.12)
    shots[3]['params']['crowd'] = dict(count=6)
    shots[5]['params']['accent_color'] = '#ffaa00'
    m['shots'] = shots
    m['overlays'] = dict(show_shot_stamp=True, draft_banner='P8 NODE TEST')
    m['subtitles'] = [dict(shot_id='B08', offset_frames=0, duration_frames=frames, text='ทดสอบระบบ')]
    bed = next(c for c in m['audio']['cues'] if c.get('synth') == 'crowd_rumble')
    m['audio'] = dict(cues=[dict(bed, duration_frames=frames*8)])
    m['qc'] = {}
    return m


def decoded(path, stream):
    return subprocess.check_output([
        'ffmpeg', '-v', 'error', '-i', path, '-map', '0:'+stream,
        '-f', 'hash', '-hash', 'sha256', '-'], text=True).strip()


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def save(path, data):
    publish_bytes(path, (json.dumps(data, indent=2, ensure_ascii=False)+'\n').encode())


def measure(root, label, jobs, cache, manifest, hits=None):
    out = root/label
    path = out/'manifest.json'
    save(path, manifest)
    with sample_node() as node:
        report = build_episode(path, out_dir=out, cache_dir=cache, jobs=jobs, make_mobile=False)
    require(report['qc']['passed'], report['qc']['defects'])
    require(report['audio']['total_samples_per_channel'] == report['total_frames']*2000, 'audio length')
    require([s['shot_id'] for s in report['shots']] == [s['shot_id'] for s in manifest['shots']], 'order')
    if hits is not None:
        require(report['cache']['hits'] == hits, (label, report['cache']))
    mp4 = report['outputs']['master_mp4']
    row = dict(label=label, node=node, jobs=jobs, hits=report['cache']['hits'],
               wall_ms=report['timings']['total_wall_ms'], assembly_ms=report['assembly']['assembly_ms'],
               fps=report['total_frames']*1000/report['timings']['total_wall_ms'],
               video=decoded(mp4, 'v'), audio=decoded(mp4, 'a'),
               wav=sha256_file(Path(report['outputs']['master_wav'])))
    print(json.dumps(row), flush=True)
    save(out/'measurement.json', row)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers', nargs='+', type=int, default=[1, 2, 4, 6, 8])
    parser.add_argument('--repeat', type=int, default=3)
    parser.add_argument('--smoke', action='store_true', help='3 frames per shot, not a speed result')
    parser.add_argument('--plan-only', action='store_true')
    args = parser.parse_args()
    if args.repeat < 1 or args.workers[0] != 1 or any(j < 1 for j in args.workers) or len(set(args.workers)) != len(args.workers):
        parser.error('Use positive repeat and distinct positive workers starting with 1')
    m = fixture(3 if args.smoke else 30)
    EXPORTS_DIR.mkdir(exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix=m['episode_id']+'-', dir=EXPORTS_DIR))
    print(root, flush=True)
    save(root/'manifest.json', m)
    plan = load_and_validate_manifest(root/'manifest.json')
    require(plan.ok, plan.errors)
    require(plan.total_frames == (24 if args.smoke else 240), 'wrong duration')
    if args.plan_only:
        return
    rows = []

    def record(row, same=True):
        if rows:
            for field in ('audio', 'wav', 'video') if same else ('audio', 'wav'):
                require(row[field] == rows[0][field], (row['label'], field, 'differs from serial'))
        rows.append(row)
        save(root/'results.json', rows)

    for run in range(args.repeat):
        for n in args.workers:
            label = f'cold-{n}-{run}'
            cache = root/label/'cache'
            record(measure(root, label, n, cache, m, 0))
    n = min(4, max(args.workers))
    record(measure(root, 'warm', n, cache, m, 8))
    sub = deepcopy(m)
    sub['subtitles'][0]['text'] = 'ทดสอบซับ'
    record(measure(root, 'subtitle', n, cache, sub, 8), same=False)
    shot = deepcopy(m)
    shot['shots'][6]['params']['trim_in_frames'] = 2
    record(measure(root, 'edit', n, cache, shot, 7), same=False)
    shot['shots'][6]['params']['trim_in_frames'] = 999999
    try:
        measure(root, 'failure', n, cache, shot)
    except ValueError as exc:
        require('fewer than required' in str(exc), str(exc))
        require(not list((root/'failure').glob('*master.mp4')), 'assembled failed job')
        save(root/'failure'/'expected.json', dict(error=str(exc)))
    else:
        raise RuntimeError('worker failure not propagated')
    record(measure(root, 'recovery', n, cache, m, 8))
    with ThreadPoolExecutor(2) as pool:
        futures = [pool.submit(measure, root, 'race-'+name, n, root/'shared', m) for name in 'ab']
        race = [f.result() for f in futures]
    require(sum(r['hits'] for r in race) == 8, 'duplicate rendering')
    for row in race:
        record(row)
    summary = dict(passed=True, smoke=args.smoke, frames=plan.total_frames, repeat=args.repeat)
    if not args.smoke:
        times = {j: median(r['wall_ms'] for r in rows if r['jobs'] == j and r['label'].startswith('cold-'))
                 for j in args.workers}
        summary.update(median_ms=times, speedup={j: times[1]/t for j, t in times.items()})
    save(root/'summary.json', summary)
    print(summary, root)


if __name__ == '__main__':
    main()
