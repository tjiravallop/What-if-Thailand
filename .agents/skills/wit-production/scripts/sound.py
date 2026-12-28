"""48 kHz stereo timeline. Supports VO, guide music, auto contacts.json SFX, and censor beeps."""
import subprocess as sp
import numpy as np
from scipy.io.wavfile import write
from scipy.ndimage import gaussian_filter1d, maximum_filter1d

R = 48000


def decode(f):
    return np.frombuffer(
        sp.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', f, '-vn', '-ac', '2', '-ar', '48000', '-f', 'f32le', '-']),
        '<f4',
    ).reshape(-1, 2)


def cue(duration):
    # Original short suspense motif for a silent storyboard.
    x = np.arange(duration) / R
    a = np.zeros((duration, 2))
    for j, t in enumerate(np.arange(0, duration / R, .375)):
        pos = round(t * R)
        u = x[:min(R, duration - pos)]
        f = [146.83, 220, 293.66, 311.13, 146.83, 196, 261.63, 220][j % 8]
        pluck = sum(np.sin(2 * np.pi * f * k * u) * np.exp(-(5 + k) * u) / k for k in (1, 2, 3))
        if j % 4 == 0:
            pluck += np.sin(2 * np.pi * 73.415 * u) * np.exp(-3 * u)
        a[pos:pos + len(u)] += .07 * pluck[:, None] * ([1, .8] if j % 2 else [.8, 1])
    a *= np.clip((duration / R - x) * 4, 0, 1)[:, None]
    return a


import json, os, re


def normalize_loudness(src_wav, dest_wav, target_i=-14.0, target_tp=-1.0, target_lra=11.0):
    """Two-pass EBU R128 loudness normalization to mobile short-form target (-14 LUFS / -1.0 dBTP / LRA 11)."""
    base_af = f'loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}'
    p1 = sp.run(
        ['ffmpeg', '-nostdin', '-hide_banner', '-i', str(src_wav), '-af', f'{base_af}:print_format=json', '-f', 'null', '-'],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', p1.stderr, re.S)
    af = base_af
    if m:
        stats = json.loads(m.group(0))
        vals = [stats.get(k, '') for k in ('input_i', 'input_tp', 'input_lra', 'input_thresh', 'target_offset')]
        if all(v not in ('', '-inf', 'inf', 'nan') for v in vals):
            af = (
                f"{base_af}:measured_I={stats['input_i']}:measured_TP={stats['input_tp']}"
                f":measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}"
                f":offset={stats['target_offset']}:linear=true"
            )
    sp.run(
        ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(src_wav), '-af', af, '-ar', str(R), '-ac', '2', '-c:a', 'pcm_s16le', str(dest_wav)],
        check=True,
    )


def _resolve_audio_path(root, local, cue_id, cfg):
    if cfg.get('manual_audio'):
        return local(cfg['manual_audio'])
    manual_convention = root / 'voice' / 'manual' / f'{cue_id}.wav'
    if manual_convention.is_file():
        return manual_convention
    name = cfg.get('audio', 'voice/' + cue_id + '.wav')
    return local(name)


def assemble(root, ep, local, dest, total, draft=False, contacts=None, shots=None):
    voice, bed = buses(root, ep, local, total, draft, contacts, shots)
    finish(ep, dest, voice, bed)


def buses(root, ep, local, total, draft=False, contacts=None, shots=None):
    from effects import effect
    from tts import prepare_speech_text
    voice = np.zeros((total * 2000, 2), 'f')
    bed = np.zeros_like(voice)
    f = 0
    for q in (shots if shots is not None else ep['shots']):
        if not draft:
            lines = q.get('lines')
            if isinstance(lines, list) and len(lines) > 0:
                cursor_frame = q.get('delay', 0)
                if type(cursor_frame) != int or cursor_frame < 0:
                    raise ValueError(f"{q['id']}: invalid shot delay {cursor_frame}")
                for idx, ln in enumerate(lines, 1):
                    cid = ln.get('id') or f"{q['id']}_L{idx:02d}"
                    raw_sp = ln.get('speech') if ln.get('speech') is not None else (
                        ln.get('tts_text') if ln.get('tts_text') is not None else ln.get('text', '')
                    )
                    has_explicit_audio = bool(ln.get('manual_audio') or ln.get('audio'))
                    has_manual_conv = (root / 'voice' / 'manual' / f'{cid}.wav').is_file()
                    if not has_explicit_audio and not has_manual_conv:
                        cleaned, _ = prepare_speech_text(raw_sp)
                        if not cleaned:
                            continue
                    wav_path = _resolve_audio_path(root, local, cid, ln)
                    a = decode(wav_path)
                    if ln.get('delay') is not None:
                        offset = ln['delay']
                    elif idx == 1:
                        offset = cursor_frame
                    else:
                        offset = cursor_frame + int(ln.get('gap', 4) or 0)
                    if type(offset) != int or offset < 0 or len(a) + offset * 2000 > q['frames'] * 2000:
                        raise ValueError(f"{cid} ({wav_path}) duration {len(a)/R:.3f}s plus delay {offset}f exceeds shot {q['frames']/24:.3f}s")
                    start = (f + offset) * 2000
                    voice[start:start + len(a)] += a * ln.get('gain', q.get('gain', 1))
                    cursor_frame = max(cursor_frame, offset + (len(a) + 1999) // 2000)
            elif any(q.get(k) for k in ('speech', 'tts_text', 'text', 'audio', 'manual_audio')):
                wav_path = _resolve_audio_path(root, local, q['id'], q)
                a = decode(wav_path)
                offset = q.get('delay', 0)
                if type(offset) != int or offset < 0 or len(a) + offset * 2000 > q['frames'] * 2000:
                    raise ValueError(f"{wav_path} duration {len(a)/R:.3f}s plus delay exceeds shot")
                start = (f + offset) * 2000
                voice[start:start + len(a)] += a * q.get('gain', 1)
        f += q['frames']
    if ep.get('guide_music'):
        bed += cue(len(bed))
    manual_at = [tr['at'] for tr in ep.get('tracks', []) if 'at' in tr]
    for tr in ep.get('tracks', []):
        start = tr['at'] * 2000
        if 'beep' in tr:
            x = np.arange(tr['beep'] * 2000) / R
            a = (.16 * np.sin(2 * np.pi * 1010 * x) * np.clip(np.minimum(x, x[-1] - x) * 180, 0, 1))[:, None]
            target = voice
            if np.max(np.abs(voice[start:start + len(a)])) > .02:
                print('Check speech under censor tone', tr['at'])
        else:
            a = effect(tr['file'] if 'file' in tr and tr['file'] in ('step', 'impact', 'rush', 'pulse', 'ping', 'siren') else tr['fx']) if 'fx' in tr else decode(local(tr['file']))
            target = bed
        if start + len(a) > len(target):
            raise ValueError(f'Audio outside episode {tr}')
        target[start:start + len(a)] += a * tr.get('gain', 1)
    # Optional auto-contacts SFX from contacts.json (footsteps / impacts)
    if contacts and ep.get('auto_contacts', True):
        for ev in contacts:
            at = ev.get('frame', -1)
            fx = ev.get('fx', 'step')
            if not (0 <= at < total) or fx not in ('step', 'impact', 'rush', 'pulse', 'ping'):
                continue
            if any(abs(m - at) < 4 for m in manual_at):
                continue
            a = effect(fx)
            start = at * 2000
            end = min(len(bed), start + len(a))
            if end > start:
                bed[start:end] += a[:end - start] * ev.get('gain', 0.45)
    return voice, bed


def finish(ep, dest, voice, bed):
    rms = np.sqrt(np.mean(voice.reshape(-1, 80, 2) ** 2, axis=(1, 2)))
    duck = gaussian_filter1d(maximum_filter1d(np.clip(rms / .05, 0, 1), 131), 46)
    mix = voice + bed * (1 - .55 * np.repeat(duck, 80)[:, None])
    peak = np.max(np.abs(mix))
    if not np.isfinite(peak) or peak == 0:
        raise ValueError('No usable audio')
    raw_wav = str(dest) + '.raw.wav'
    try:
        write(raw_wav, R, (mix * (32767 * min(1, .86 / peak))).astype('<i2'))
        normalize_loudness(
            raw_wav, dest,
            target_i=float(ep.get('target_lufs', -14.0)),
            target_tp=float(ep.get('target_tp', -1.0)),
            target_lra=float(ep.get('target_lra', 11.0)),
        )
    finally:
        if os.path.exists(raw_wav):
            os.unlink(raw_wav)
    return 1 - .55 * duck
