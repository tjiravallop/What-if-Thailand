"""Verify a full pilot and phone insert from render.py without regenerating art."""
import argparse
from fractions import Fraction
import hashlib
import json
from math import dist
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(directory, stem, start, end):
    path = directory / (stem + '.mp4')
    meta = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-show_frames',
        '-show_entries', 'stream=codec_name,width,height,pix_fmt,avg_frame_rate,time_base,duration_ts:frame=pts',
        '-of', 'json', str(path)]))
    stream, = meta['streams']
    require((stream['width'],stream['height'],stream['codec_name'],stream['pix_fmt']) ==
            (1080,1920,'h264','yuv420p'), 'unexpected video format')
    base = Fraction(stream['time_base'])
    require(Fraction(stream['avg_frame_rate']) == 24 and
            stream['duration_ts'] * base == Fraction(end-start,24), 'duration or fps')
    require([f['pts']*base for f in meta['frames']] ==
            [Fraction(i,24) for i in range(end-start)], 'missing or retimed frame')
    rows = json.loads(path.with_suffix('.json').read_text())
    require([q['frame'] for q in rows] == list(range(start,end)), 'wrong G3 frame order')
    anchors = {}
    for q in rows:
        f = q['frame']
        if f in (1224,1320,1371):
            anchors = q['feet'].copy()
        require(q['boneError'] < .01, f'bone length at {f}')
        require(anchors.keys() == q['feet'].keys(), f'cast change at {f}')
        for key, value in q['feet'].items():
            if key == 'TON0' and 1375 < f <= 1393:
                # Single backstep. Foot lifts between the two planted positions.
                require(510 <= value[0] < anchors[key][0] and
                        (f == 1393 or value[1] < q['feet']['TON1'][1]), f'step at {f}')
                anchors[key] = value
            require(dist(value,anchors[key]) < .01, f'foot drift {key} at {f}')
        if f < 1320:
            require(q['legOverlap'] == 0, f'leg overlap at {f}')
            if f >= 1288:
                require(q['support'] > 200, f'hand misses Z01 at {f}')
            if f == 1319:
                require(q['capture'] <= 20, 'missed grasp before cut')
        elif f < 1371:
            require(q['cover'] > 240 and q['eyeCover'] == q['eyeOther'] == 0
                    and q['eyeOnHead'] > 240, f'face occlusion at {f}')
            if f < 1347:
                require(q['biteError'] < .01 and q['jawOnSleeve'] > 240, f'jaw at {f}')
            if f < 1350:
                require(q['grabError'] < .01 and q['grip'] > 200, f'grip at {f}')
            if f >= 1355:
                require(q['grip'] == 0, f'grip not released at {f}')
        else:
            require((q['bag'] > 200) == (f >= 1384), f'bag contact at {f}')
            if f >= 1398:
                require(q['claspError'] < .01 and q['clasp'] > 200, f'clasp at {f}')
    print(stem, len(rows), 'frames OK', hashlib.sha256(path.read_bytes()).hexdigest())
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('directory', nargs='?', type=Path, default=HERE/'review')
    folder = parser.parse_args().directory
    main = verify(folder,'EP001-G5-P0-1224-1464',1224,1464)
    pov = verify(folder,'FAH-POV-1320-1371',1320,1371)
    for a,b in zip(main[96:147],pov,strict=True):
        require(all(a[k] == b[k] for k in ('frame','feet','eye','mouth')), 'POV sync')
    print('Matched camera timing and actor landmarks for all 51 frames')
