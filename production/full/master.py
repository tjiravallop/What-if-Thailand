"""Checkpoint 2. Reuse the approved CP1 stage. Only change sound and timed text."""
import argparse
import json
import math
import re
import shutil
import wave

from production.lib.safety import exclusive
from production.post_qc import review
from production.lib.manifest import load_and_validate_manifest
from production.p8 import build_episode
from .director import OUT, read, save
from .effects import sound_design

CP2 = OUT/'cp2'
MANIFEST = OUT/'cp2.json'


def prepare(root=OUT):
    cp2 = root/'cp2'
    manifest = root/'cp2.json'
    m = read(OUT/'manifest.json')
    cues = []
    for i, (s, sub) in enumerate(zip(m['shots'], m['subtitles'], strict=True)):
        sid = s['shot_id']
        start = (22, 14, 15, 10, 16, 15, 13, 25)[i]
        filename = 'cp2/voice/'+sid+'.wav'
        with wave.open(str(root/filename)) as wav:
            frames = math.ceil(wav.getnframes()*24/wav.getframerate())
        if start+frames > s['duration_frames']-4:
            raise ValueError(f'{sid} narration too long')
        sub.update(offset_frames=start-3, duration_frames=min(frames+14, s['duration_frames']-start))
        cues.append(dict(id=sid+'_guide', shot_id=sid, offset_frames=start,
                         path=filename, stem='narration', gain_db=0,
                         provenance=dict(status='DRAFT_ONLY',source='PyThaiTTS 1.0.0 / MakHam Paradee scratch')))
    cues.extend(sound_design(cp2))
    m['audio'] = dict(cues=cues, bed_duck_db=-8, fade_out_frames=16)
    m['overlays'] = dict(show_shot_stamp=False, draft_banner='P8   /   DRAFT   02',
                         safe_bottom_px=235, brand_watermark='WHAT IF THAILAND')
    save(manifest, m)
    result = load_and_validate_manifest(manifest)
    if not result.ok:
        raise ValueError(result.errors)
    release = load_and_validate_manifest(manifest, mode_override='release')
    if release.ok:
        raise ValueError('Draft incorrectly cleared')
    save(cp2/'preflight.json', dict(frames=result.total_frames, release_blockers=release.errors,
                                   draft_warnings=result.warnings))
    return result.normalized_manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--post-qc', '--content', action='store_true', help='Review master with content checks')
    parser.add_argument('--jobs', type=int, default=1)
    parser.add_argument('--build-id', help='Fresh directory under output/builds/')
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error('jobs must be positive')
    root = OUT
    if args.build_id is not None:
        if not re.fullmatch(r'[A-Za-z0-9_-]+', args.build_id):
            parser.error('invalid build ID')
        root = OUT/'builds'/args.build_id
        root.mkdir(parents=True, exist_ok=False)
        shutil.copy2(OUT/'stage.html', root/'stage.html')
        shutil.copytree(CP2/'voice', root/'cp2'/'voice')
    with exclusive(root/'cp2.json', wait=False):
        prepare(root)
        report = build_episode(root/'cp2.json', out_dir=root/'cp2',
                               cache_dir=OUT/'cache', jobs=args.jobs, build_id=args.build_id)
        print(report['report_path'], report['cache'], report['qc']['defects'], report['timings'])
        if not report['qc']['passed']:
            return 1
        if args.post_qc:
            post = review(report['outputs']['master_mp4'], report['total_frames'], report['fps'],
                          content=True, shots=report['shots'])
            print(json.dumps(post, ensure_ascii=False))
            if post['status'] == 'error':
                return 3
            if post['failures'] or post['mismatches']:
                return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
