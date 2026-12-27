"""P1-C only. Build a locked audio-only Studio plan, optionally render an offline bed."""
import argparse
import csv
import json
from pathlib import Path
from unittest.mock import patch
import shutil
import sys
import tempfile
import wave

import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
V2 = ROOT / 'production/audio/narrative_v2'
sys.path[:0] = [str(V2), str(ROOT)]
import offline_mock as v2
from offline_mock import require, tts
import studio
import sound
import effects
import hospital_fx
from production.lib.audio import _synth_cue

SPF = 2000
TOTAL = 576
REST = (492, 504)
CUTS = [0, 72, 144, 240, 300, 384, 504, TOTAL]
SOURCES = {
    'wit': ('.agents/skills/wit-production/scripts/effects.py', {'impact', 'step', 'ping', 'rush'}),
    'p8': ('production/lib/audio.py', {'tense_drone', 'end_stinger'}),
    'hospital': ('production/pilots/hospital_queue/audio/hospital_fx.py', {'waiting_room', 'ticket_printer', 'chair_slide', 'warm_pad'}),
}


def frame(ms):
    return round(ms * 24 / 1000)


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


def inspect_pcm(path, limit, master=False):
    with wave.open(str(path)) as src:
        require((src.getframerate(), src.getnchannels(), src.getsampwidth()) == (48000, 2, 2),
                f'{path}: expected stereo PCM16 48 kHz')
        n = src.getnframes()
        require(0 < n <= limit, f'{path}: overflow or empty {n}/{limit}')
        data = np.frombuffer(src.readframes(n), dtype='<i2')
        require(data.size == n*2 and data.any(), f'{path}: truncated or silent')
        if master:
            require(n == TOTAL*SPF, 'master length')
            require(not data.reshape(-1, 2)[984000:1008000].any(), 'dramatic silence')
        return n


def convert(plan, board, profile):
    v2.validate(plan)
    voices = plan['voice']
    require(plan['fps'] == 24 and plan['duration_ms'] == 24000, 'format')
    require([frame(v['start']) for v in voices] == CUTS[:-1], 'shot boundaries')
    require([s['id'] for s in board] == [f'HQ{i:02}' for i in range(1, 8)], 'shots')
    require([s['voice'] for s in board] == [v['id'] for v in voices] ==
            [f'H{i:02}' for i in range(1, 8)], 'binding')
    require([(frame(g['start']), frame(g['end'])) for g in plan['silence']] == [REST], 'rest')
    require(voices[1]['left'] == 'ถ้าเกิดว่า', 'signature')
    lines = {q['id']: q for q in v2.shots(plan, profile) if q.get('speech')}
    shots, windows = [], {}
    for i, (row, v) in enumerate(zip(board, voices)):
        start, end = CUTS[i:i+2]
        a, b = frame(v['start']), frame(v['end'])
        reveal = int(row['reveal_frame'])
        stop = reveal - frame(v['pause_ms'])
        require(start <= a < stop <= reveal < b <= end, row['id'])
        require(b <= REST[0] or a >= REST[1], 'voice crosses rest')
        line = lines[v['id']].copy()
        line.pop('frames')
        line['delay'] = a-start
        shots.append(dict(id=row['id'], frames=end-start, lines=[line], captions=[
            [a-start, stop-start, v['left']+'…'], [reveal-start, b-start, v['right']]]))
        windows[v['id']] = dict(shot=row['id'], start=a, end=b, max_samples=(b-a)*SPF)
    return dict(series=dict(width=1080, height=1920, fps=24, font='Noto Sans Thai',
                            burnSubs=False), shots=shots, tracks=[], auto_contacts=True,
                target_lufs=-14, target_tp=-1.5, status='P1C_DRAFT_ONLY'), windows


def events(plan, ep, out, preview):
    report = []
    # Same seed as effects.py even when building twice in a single process.
    effects.rng = np.random.default_rng(34)
    for e in plan['events']:
        src, asset = e['source'], e['asset']
        path, allowed = SOURCES[src]
        require(asset in allowed, asset)
        a, b = frame(e['start']), frame(e['end'])
        require(0 <= a < b <= TOTAL, e['id'])
        item = dict(e, at=a, end_exclusive=b, origin=path,
                    rights='NO_FILE_NO_LICENSE' if not path else 'IN_REPO_PROCEDURAL_REVIEW_ONLY')
        report.append(item)
        if not path:
            continue
        name = 'bed/' + e['id'] + '.wav'
        require(e['id'].isascii() and e['id'].isidentifier(), 'unsafe event id')
        ep['tracks'].append(dict(at=a, file=name, gain=10**(e['gain_db']/20)))
        if not preview:
            continue
        # Keep native WIT tails. A rounded end is a marker, never trim PCM to fit it.
        if src == 'hospital':
            x = hospital_fx.render(asset, (b-a)*SPF)
        elif src == 'wit':
            x = effects.effect(asset)
        else:
            x = _synth_cue(asset, (b-a)*SPF, {})
        if x.shape[1] == 1:
            x = np.repeat(x, 2, axis=1)
        limit = max((b-a)*SPF, (e['end']-e['start'])*48)
        # WIT rush returns a 900 ms buffer including 10 ms of trailing zeros.
        require(not x[limit:].any(), 'asset overflow: '+asset)
        item['padding_removed'] = max(0, len(x)-limit)
        x = x[:limit]
        n = len(x)
        require(a*SPF+n <= TOTAL*SPF, 'episode overflow')
        t = np.arange(n)
        for distance, ms in ((t, e['fade_in']), (n-1-t, e['fade_out'])):
            if ms:
                x *= np.minimum(1, distance[:, None]/(ms*48))
        for gap in plan['silence']:
            offset = t + a*SPF
            outside = np.maximum(gap['start']*48-offset, offset-gap['end']*48+1)
            x *= np.clip(outside/max(1,gap['ramp_ms']*48),0,1)[:,None]
        require(np.max(np.abs(x)) <= 1, 'source clipping')
        wavfile.write(out/name, 48000, np.rint(x*32767).astype('<i2'))
        item['samples'] = inspect_pcm(out/name, n)
        item['actual_end_sample'] = a*SPF+n
    require([e['at'] for e in report if e['asset']=='step'] == [137], 'foot')
    require({e['id']: e['at'] for e in report if e['id'] in ('ticket','display')} ==
            {'ticket': 188, 'display': 240}, 'sync')
    return report


def build(out, preview=False, takes=None):
    out.mkdir(parents=True, exist_ok=True)
    require(not any(out.iterdir()), 'use an empty output folder')
    plan = v2.read('hospital_24s.json')
    with (HERE.parent/'board.csv').open(encoding='utf-8-sig') as f:
        board = list(csv.DictReader(f))
    profiles = V2/'voice_profile_v2.json'
    profile = tts.load_profiles(profiles)
    ep, windows = convert(plan, board, profile)
    shutil.copyfile(profiles, out/'voice_profiles.json')
    if preview:
        (out/'bed').mkdir()
    sources = events(plan, ep, out, preview)
    series, shots = ep['series'], ep['shots']
    cues = tts.extract_cues(out, ep, series, shots, profile)
    require([c['id'] for c in cues] == list(windows), 'cue count')
    for c in cues:
        w = windows[c['id']]
        require(c['voice']=='Charon' and c['shot_id']==w['shot'] and
                c['shot_start']+c['delay']==w['start'], 'placement or casting')
    ep['tts_lock'] = dict(allow_generate=[], cues={
        c['id']: {k:c[k] for k in ('character','voice','cache_key')} for c in cues})
    with tempfile.TemporaryDirectory() as tmp:
        result, rc = tts.run_tts(Path(tmp), ep, series, shots, profile, execute=False,
                                 dry_run=True, max_requests=0, cache_dir=Path(tmp)/'cache')
        run = result['run']
        require(rc == run['requests_made'] == run['generated'] == 0 and
                len(run['blocked_api_cues']) == 7, 'TTS guard')
    for cid, w in windows.items():
        src = takes / (cid+'.wav') if takes else None
        w['samples'] = inspect_pcm(src, w['max_samples']) if src and src.is_file() else None
    # Audio-only shots never use actors, rig assets or Stage. Validate Studio's
    # real timing/SRT code with an empty visual catalog, without building rigs.
    with patch.object(studio, 'catalog', return_value='{}'):
        total, srt, *_ = studio.validate(out, ep, series, shots)
    require(total == TOTAL and len(srt.strip().split('\n\n')) == 14, 'studio plan')
    (out/'pilot.srt').write_text(srt, encoding='utf8')
    save(out/'episode.json', ep)
    report = dict(voice=windows, events=sources, duck_owner='studio.sound.assemble',
                  tts_requests=0, missing=[e['asset'] for e in sources if not e['origin']],
                  missing_vo=[k for k,w in windows.items() if not w['samples']],
                  preview='NOT_RENDERED', release=False)
    if preview:
        dest = out/'bed_only.wav'
        sound.assemble(out, ep, lambda name: studio.local(out, name), dest, TOTAL, draft=True)
        report['samples'] = inspect_pcm(dest, TOTAL*SPF, master=True)
        report['preview'] = 'NO_VOICE_COMPLETE_BED'
    save(out/'sources.json', report)
    print('PASS 576f | locked 7 Charon | requests 0 |', report['preview'],
          '| missing:', report['missing'], report['missing_vo'])
    return ep, report


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--out', required=True, type=Path)
    cli.add_argument('--preview', action='store_true', help='local effects only, no TTS')
    cli.add_argument('--check-pcm', type=Path, help='also check a supplied full-mix PCM WAV')
    cli.add_argument('--takes', type=Path, help='inspect H01.wav through H07.wav without mixing')
    args = cli.parse_args()
    if args.check_pcm:
        inspect_pcm(args.check_pcm, TOTAL*SPF, master=True)
        print('PASS external PCM length and digital silence')
    build(args.out, args.preview, args.takes)
