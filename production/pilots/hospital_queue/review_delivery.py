"""P2-G. Review an existing Charon A composition and the selected H02 B copy offline."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import subprocess

import numpy as np

from compose import overlays, p
import check_delivery as delivery
import signature_r03 as sig

HERE = Path(__file__).resolve().parent
POSES = [80, 108, 137, 174, 188, 541]
MANUAL = {
    'HQ02 arm/chair': [72, 143], 'single step': [137], 'HQ03 finger/ticket': [174, 188],
    'HQ07 face cut': [530, 531, 532], 'HQ07 subtitle': [540, 541, 542],
    'H02 splice (listen at 1x)': [72, 99], 'silence (end exclusive)': list(p.REST)
}


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def plan():
    with (HERE/'board.csv').open(encoding='utf-8-sig') as f:
        board = list(csv.DictReader(f))
    return p.convert(p.v2.read('hospital_24s.json'), board,
                     p.tts.load_profiles(p.V2/'voice_profile_v2.json'))[0]


def blocks(ep):
    result = []
    for start, shot in zip(p.CUTS, ep['shots']):
        for a, b, text in shot['captions']:
            times = ' --> '.join(p.studio.stamp(start+f) for f in (a,b))
            result.append(f'{len(result)+1}\n{times}\n{text}')
    return result


def frame_range(block):
    times = re.findall(r'(\d\d):(\d\d):(\d\d),(\d{3})', block)
    return [round(24*(3600*h+60*m+s+ms/1000)) for h,m,s,ms in
            (map(int, time) for time in times)]


def subtitles(base, out, ep, errors):
    expected = plan()
    planned = blocks(expected)
    takes = read(HERE/'charon_sync.json')['takes']
    if len(ep['shots']) != 7 or ep['series']['fps'] != 24:
        raise ValueError('Expected HQ01-HQ07 at 24 fps')
    for start, shot, actual in zip(p.CUTS, expected['shots'], ep['shots']):
        cue = shot['lines'][0]['id']
        t = takes[cue]
        line, = actual['lines']
        if (actual['id'],actual['frames'],line['id'],line['delay']) != (
                shot['id'],shot['frames'],cue,t['delay']):
            errors.append(f'episode.json {cue} binding or timing at f{start}')
        for sub, keys in zip(shot['captions'], [('delay','first_end'),('second','end')]):
            sub[:2] = [t[k] for k in keys]
        if actual['captions'] != shot['captions']:
            errors.append(f"episode.json {cue} from f{start}: expected {shot['captions']}, got {actual['captions']}")
    synced = blocks(expected)
    if (base/'pilot.ass').read_text(encoding='utf8') != overlays(ep):
        errors.append('pilot.ass differs from compose episode.json')
    # Legacy compose wrote only pilot.srt. Never replace that synced file with board timings.
    legacy = not any((base/name).exists() for name in ('pilot-plan.srt','pilot-sync.srt'))
    for name, target in [('pilot-plan.srt', planned), ('pilot-sync.srt', synced), ('pilot.srt', synced)]:
        if legacy and name == 'pilot-sync.srt':
            continue
        if legacy and name == 'pilot-plan.srt':
            text = '\n\n'.join(planned)+'\n\n'
        else:
            text = (base/name).read_text(encoding='utf-8-sig')
        actual = text.rstrip('\n').split('\n\n')
        if name != 'pilot.srt' or legacy:
            (out/('pilot-sync.srt' if name == 'pilot.srt' else name)).write_text(text,encoding='utf8')
        if len(actual) != len(target):
            errors.append(f'{name}: {len(actual)} cues, expected {len(target)}')
        for i,(got,want) in enumerate(zip(actual,target),1):
            if got != want:
                errors.append(f'{name} cue {i}: expected frames {frame_range(want)}, '
                              f'got {frame_range(got)}. Expected {want!r}, got {got!r}')
    return dict(plan_from_board=legacy, cues=len(synced), board_reveal=531, sync_reveal=541)


def silence(label, samples, start, errors):
    a, b = [f*p.SPF for f in p.REST]
    lo, hi = max(a,start), min(b,start+len(samples))
    if hi > lo:
        bad = np.flatnonzero(np.any(samples[lo-start:hi-start] != 0, axis=1))
        if bad.size:
            pos = lo + int(bad[0])
            errors.append(f'{label} audio at sample {pos} (f{pos//p.SPF})')


def layers(base, ep, errors):
    events = read(base/'sources.json')['events']
    steps = [e['at'] for e in events if e['asset']=='step']
    tracks = [q['at'] for q in ep['tracks'] if q.get('file')=='bed/foot.wav' or q.get('fx')=='step']
    if steps != [137] or tracks != [137]:
        errors.append(f'expected one step f137, sources={steps}, tracks={tracks}')
    # compose passes no automatic contacts. Check the actual source layers before summing.
    for tr in ep['tracks']:
        path = p.studio.local(base, tr['file'])
        samples = sig.pcm(path)
        if tr['file']=='bed/foot.wav' and (not samples.any() or not tr['gain']):
            errors.append('muted step f137')
        silence(tr['file'], samples, tr['at']*p.SPF, errors)
    takes = read(HERE/'charon_sync.json')['takes']
    for start,shot in zip(p.CUTS,ep['shots']):
        line, = shot['lines']
        name = line['id']+'.wav'
        path = p.studio.local(base,'voice/'+name)
        sig.locked(path, takes[line['id']]['sha256'])
        samples = sig.pcm(path)
        silence(name, samples, (start+line['delay'])*p.SPF, errors)
    return tracks


def sound(base, alt, movie, errors):
    a, b = sig.pcm(base/'mix.wav'), sig.pcm(alt/'Hospital-P1D-R03.wav')
    if len(a) != p.TOTAL*p.SPF or len(b) != len(a):
        raise ValueError('Expected two 24s stereo PCM masters')
    silence('B PCM', b, 0, errors)
    begin, end = sig.START, sig.START + sig.WINDOW
    changed = np.flatnonzero(np.any(a != b, axis=1))
    if not changed.size or changed[0] < begin or changed[-1] >= end:
        errors.append('PCM must change only within H02 [144000,198000)')
    # Catch a stale A MP4 next to the correct B WAV. AAC is lossy, compare errors at playback gain.
    decoded = np.frombuffer(delivery.decode(movie,['-map','0:a:0','-f','f32le']),'<f4').reshape(-1,2)
    if not len(b) <= len(decoded) < len(b)+1024:
        raise ValueError('AAC length outside one padding block')
    window = slice(begin,end)
    gain = 10**(-.4/20)/32768
    def distance(x):
        return sig.rms(decoded[window]-x[window]*gain)
    if distance(b) >= distance(a) or distance(b) > .25*sig.rms(b[window]*gain):
        errors.append('AAC f72..98 does not match B PCM')
    # Detect missing or replaced audio elsewhere, including an accidentally muted footstep.
    # Allow normal AAC loss and a low-level noise floor at quiet frame boundaries.
    def levels(x):
        return np.sqrt(np.mean(x.reshape(p.TOTAL,-1)**2,axis=1))
    target = b*gain
    residual = levels(decoded[:len(b)]-target)
    suspect = np.flatnonzero(residual > np.maximum(.25*levels(target), .001)).tolist()
    if suspect:
        errors.append(f'AAC differs from B PCM at frames {suspect}')
    return dict(rest_samples=[f*p.SPF for f in p.REST], changed_samples=int(changed.size),
                h02_rmse_a=distance(a), h02_rmse_b=distance(b))


def loudness(movie):
    result = subprocess.run(['ffmpeg','-nostdin','-hide_banner','-nostats','-i',movie,'-vn',
                             '-af','ebur128=peak=true','-f','null','-'],
                            check=True,stderr=subprocess.PIPE,text=True)
    summary = result.stderr.rsplit('Summary:',1)[-1]
    def measure(key):
        match = re.search(key+r':\s+(-?[\d.]+)', summary)
        if not match:
            raise ValueError(f'No EBU R128 {key} measurement')
        return float(match[1])
    return dict(integrated_lufs=measure('I'), true_peak_dbtp=measure('Peak'))


def review(base, alt, out):
    out.mkdir(parents=True,exist_ok=False)
    movie, ref = alt/'Hospital-P1D-R03.mp4', base/'Hospital-VO-review.mp4'
    errors = []
    report = dict(selected='H02 B / R03', manual_review=MANUAL, errors=errors)
    try:
        sig.locked(ref, sig.MOVIE)
        sig.locked(base/'mix.wav', sig.BASE)
        ep = read(base/'episode.json')
        report['subtitles'] = subtitles(base,out,ep,errors)
        report['step_frames'] = layers(base,ep,errors)
        streams = p.studio.probe(movie)
        v, = [s for s in streams if s['codec_type']=='video']
        a, = [s for s in streams if s['codec_type']=='audio']
        if (v['width'],v['height'],a['codec_name'],a['sample_rate'],a['channels']) != (
                540,960,'aac','48000',2):
            raise ValueError('Expected 540x960, AAC 48 kHz stereo')
        checks = delivery.inspect_delivery(movie,ep,out,[531],[p.REST],ref,inspect=POSES)
        errors.extend(checks.pop('errors'))
        report.update(checks)
        report['sha256'] = hashlib.sha256(movie.read_bytes()).hexdigest()
        report['pcm'] = sound(base,alt,movie,errors)
        report['loudness'] = loudness(movie)
    except (OSError, ValueError, TypeError, KeyError, IndexError, subprocess.CalledProcessError) as exc:
        errors.append(str(exc))
    report['status'] = 'FAIL' if errors else 'READY_FOR_HUMAN_REVIEW'
    p.save(out/'delivery.json',report)
    print(report['status'],out/'delivery.json', *errors, sep='\n')
    return int(bool(errors))


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ('base','alt','out'):
        cli.add_argument(key,type=Path)
    args = cli.parse_args()
    raise SystemExit(review(args.base.resolve(),args.alt.resolve(),args.out.resolve()))
