"""Opt-in Studio render from locked local takes. No synthesis of speech."""
import hashlib
import json
import math
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from scipy.io.wavfile import write

import sound
from raw_foley import FoleyTimeline

SPF = 2000
BEDS = {'rain', 'wind'}
RANGES = BEDS | {'footsteps_run', 'tea_pour', 'dolly_riser'}
KINDS = RANGES | {'whoosh', 'ice_clink', 'electric_zap', 'lamp_creak',
                  'zombie_growl', 'glass_crack', 'thunder', 'puddle_plop', 'paper_flutter'}


def number(x, low=0, high=8):
    if type(x) not in (float, int) or not math.isfinite(x) or not low <= x <= high:
        raise ValueError(f'invalid level/value {x}')
    return x


def frame(x, length):
    if type(x) is not int or not 0 <= x < length:
        raise ValueError(f'invalid frame {x} for {length}f')
    return x


def events(ep, contacts, total):
    origins = {}
    cursor = 0
    for q in ep['shots']:
        if q['id'] in origins:
            raise ValueError(q['id'])
        origins[q['id']] = cursor, q['frames']
        cursor += q['frames']

    def locate(c):
        if c.get('scope', 'global') == 'global':
            return 0, total
        if c['scope'] != 'local' or c.get('shot') not in origins:
            raise ValueError(c)
        return origins[c['shot']]

    steps = set()
    manual = set()
    for t in ep.get('tracks', []):
        at = frame(t['at'], total)
        number(t.get('gain', 1))
        if 'beep' in t:
            frame(t['beep'], total-at+1)
            if not t['beep']:
                raise ValueError(t)
        if t.get('fx') == 'step':
            manual.add((t.get('actor'), at))

    def covered(key):
        actor, at = key
        return (key in steps or key in manual or (None, at) in steps or (None, at) in manual
                or (actor is None and any(f == at for _, f in steps | manual)))

    for c in contacts if ep.get('auto_contacts', True) else []:
        offset, length = locate(c)
        if "localFrame" in c:
            base, size = origins[c["shot"]]
            at = base + frame(c["localFrame"], size)
            if "frame" in c and frame(c["frame"], total) != at:
                raise ValueError(c)
        else:
            at = offset + frame(c["frame"], length)
        key = (c.get('actor'), at)
        fx = c.get('fx', 'step')
        gain = number(c.get('gain', .45))
        if fx == 'step':
            if covered(key):
                continue
            steps.add(key)
            yield dict(type='footsteps_run', f0=at, f1=at+1, gain=gain)
        elif fx in ('impact', 'rush', 'pulse', 'ping'):
            yield dict(fx=fx, at=at, gain=gain)
        else:
            raise ValueError(c)

    for cue in ep['foley']['cues']:
        c = cue.copy()
        kind = c['type']
        if kind not in KINDS:
            raise ValueError(kind)
        offset, length = locate(c)
        for k in ('pan', 'pan0', 'pan1'):
            number(c.get(k, 0), -1, 1)
        for k in ('amp', 'gain'):
            number(c.get(k, 1))
        if kind in RANGES:
            start = frame(c['f0'], length)
            end = frame(c['f1'], length+1)
            if end <= start:
                raise ValueError(c)
            c.update(f0=start+offset, f1=end+offset)
        elif kind == 'whoosh':
            start = frame(c['f0'], length)
            duration = frame(c.get('dur_frames', 14), length-start+1)
            if duration == 0:
                raise ValueError(c)
            c['f0'] += offset
        else:
            start = frame(c['frame'], length)
            defaults = {'paper_flutter': .24, 'electric_zap': .34, 'lamp_creak': .72,
                        'thunder': 2.4, 'zombie_growl': 1.25, 'ice_clink': .18,
                        'glass_crack': .85, 'puddle_plop': .38}
            duration = defaults[kind]
            if kind not in {'ice_clink', 'glass_crack', 'puddle_plop'}:
                duration = c.get('dur_s', duration)
            elif 'dur_s' in c:
                raise ValueError(c)
            number(duration, 1/48000, (length-start)/24)
            c['frame'] += offset
        if kind == 'footsteps_run':
            stride = c.get('step_frames', 7)
            if type(stride) is not int or stride < 1:
                raise ValueError(c)
            frames = range(c['f0'], c['f1'], stride)
            for i, at in enumerate(frames):
                key = (c.get('actor'), at)
                if covered(key):
                    continue
                steps.add(key)
                yield dict(c, f0=at, f1=at+1, pan0=-.2+.5*i/max(1, len(frames)-1))
        else:
            yield c


def raw(ep, contacts, total):
    from effects import effect
    config = ep['foley']
    gains = config.get('gains', {})
    if gains.keys() - KINDS:
        raise ValueError(gains)
    for gain in gains.values():
        number(gain)
    synth = FoleyTimeline(total, seed=config.get('seed', 42))
    ambience = np.zeros_like(synth.buf)
    effects = np.zeros_like(synth.buf)
    for c in events(ep, contacts, total):
        if 'fx' in c:
            a = effect(c['fx'])
            start = c['at']*SPF
            dst = effects[start:start+len(a)]
            dst += a[:len(dst)] * c['gain']
            continue
        kind = c['type']
        synth.buf.fill(0)
        synth.apply_cue_list([c])
        dst = ambience if kind in BEDS else effects
        dst += synth.buf * gains.get(kind, 1) * c.get('gain', 1)
    return ambience, effects


def meter(path, mono=False):
    chain = 'pan=mono|c0=0.5*c0+0.5*c1,' if mono else ''
    result = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-xerror', '-i', path,
                             '-vn', '-af', chain+'loudnorm=I=-14:TP=-1:print_format=json',
                             '-f', 'null', '-'], capture_output=True, text=True, check=True)
    data = json.loads(result.stderr[result.stderr.rindex('{'):result.stderr.rindex('}')+1])
    i, peak = float(data['input_i']), float(data['input_tp'])
    return dict(lufs=i, dbtp=peak, within=abs(i+14) <= .5 and peak <= -1)


def locked(root, ep, total):
    def local(name):
        path = (root / name).resolve()
        if not path.is_relative_to(root):
            raise ValueError(name)
        return path

    def verify(path, item, cid):
        if not path.is_file():
            raise FileNotFoundError(cid, str(path))
        if hashlib.sha256(path.read_bytes()).hexdigest() != item.get('sha256'):
            raise ValueError(f'{cid} SHA256 mismatch')

    for shot in ep['shots']:
        number(shot.get('gain', 1))
        frame(shot.get('delay', 0), shot['frames'])
        for i, line in enumerate(shot.get('lines') or [shot], 1):
            cid = line.get('id') or f"{shot['id']}_L{i:02d}"
            frame(line.get('delay', 0), shot['frames'])
            frame(line.get('gap', 0), total+1)
            number(line.get('gain', 1))
            if line is shot and not any(line.get(k) for k in
                                        ('speech','tts_text','text','audio','manual_audio')):
                continue
            path = sound._resolve_audio_path(root, local, cid, line).resolve()
            if not path.is_relative_to(root):
                raise ValueError(cid)
            verify(path, line, cid)
    for t in ep.get('tracks', []):
        if 'file' in t and 'fx' not in t:
            verify(local(t['file']), t, t['file'])
    return local


def render(root, ep, dest, contacts=None, *, review=False):
    """Build a fresh directory. Failed loudness is retained only for explicit QC review."""
    root, dest = Path(root).resolve(), Path(dest)
    if (ep.get('series', {}).get('fps', 24) != 24 or ep.get('fps', 24) != 24
            or ep.get('sample_rate', 48000) != 48000):
        raise ValueError('requires 24 fps and 48 kHz')
    total = 0
    for shot in ep['shots']:
        if type(shot['frames']) is not int or shot['frames'] <= 0:
            raise ValueError(shot['id'])
        total += shot['frames']
    local = locked(root, ep, total)
    if dest.exists() or dest.is_symlink():
        raise FileExistsError(dest)
    data = [] if contacts is None else json.loads(Path(contacts).read_text())
    ambience, effects = raw(ep, data, total)
    voice, tracks = sound.buses(root, ep, local, total)
    effects += tracks
    for start, stop in ep['foley'].get('silence', []):
        region = slice(frame(start, total)*SPF, frame(stop, total+1)*SPF)
        if stop <= start or voice[region].any():
            raise ValueError(f'silence overlaps speech/censor or invalid {start}:{stop}')
        ambience[region] = effects[region] = 0
    with TemporaryDirectory(dir=dest.parent) as tmp:
        out = Path(tmp)/'mix'
        out.mkdir()
        for name, samples in [('voice', voice), ('ambience', ambience), ('effects', effects)]:
            if not np.isfinite(samples).all() or np.max(np.abs(samples)) >= 1:
                raise ValueError(f'{name} peak')
            write(out/(name+'.wav'), 48000, samples.astype('f'))
        wav, aac = out/'master.wav', out/'master.m4a'
        envelope = sound.finish(ep, wav, voice, (ambience+effects).astype('f'))
        np.save(out/'duck.npy', envelope)
        if len(sound.decode(wav)) != total*SPF:
            raise ValueError('master length')
        subprocess.run(['ffmpeg','-nostdin','-v','error','-i',wav,'-c:a','aac',
                        '-b:a','192k',aac], check=True)
        report = dict(wav=meter(wav), aac=meter(aac), mono=meter(aac, True))
        report['mono'].pop('within')  # raw mono fold is diagnostic only
        if not review and not (report['wav']['within'] and report['aac']['within']):
            raise ValueError(report)
        (out/'qc.json').write_text(json.dumps(report, indent=2))
        out.rename(dest)
        return report
