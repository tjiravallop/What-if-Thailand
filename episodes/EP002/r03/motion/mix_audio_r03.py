#!/usr/bin/env python3
"""EP002 R03 Audio Mixer & Procedural SFX/Ambient/BGM Synthesizer (48 kHz Stereo, -14 LUFS).

Pure Python 3.12 stdlib (array/math/random/wave) + FFmpeg — zero numpy/scipy required,
works identically on Dev and Ubuntu 24.04 Render Node!

Reads locked G3 specs (never modifies G3):
  - episodes/EP002/r03/audio/EP002_R03_timing_locked.csv (39 shots, 36 voice cues, 3,360 frames)
  - episodes/EP002/r03/audio/sfx_plan.json (-14 LUFS, -1.5 dBTP, f2288 8-frame beep, SH36 chime)
  - Real 36 WAV files from episodes/EP002/r03/audio/voice/<cue_id>.wav (or --guide on Dev)

Supports full 3,360-frame mix OR any frame slice [start_frame, end_frame) for short Dev tests.
"""
import argparse
import array
import csv
import json
import math
import random
import re
import subprocess as sp
import tempfile
import wave
from pathlib import Path

MOTION_DIR = Path(__file__).resolve().parent
R03_DIR = MOTION_DIR.parent
AUDIO_DIR = R03_DIR / 'audio'
LOCKED_CSV = AUDIO_DIR / 'EP002_R03_timing_locked.csv'
SFX_PLAN_JSON = AUDIO_DIR / 'sfx_plan.json'
DEFAULT_VOICE_DIR = AUDIO_DIR / 'voice'

SR = 48000
FPS = 24
SPF = SR // FPS  # 2000 stereo frames per video frame
TOTAL_FRAMES = 3360
SILENT_SHOTS = frozenset({'R03_SC03_SH18', 'R03_SC05_SH27', 'R03_SC06_SH36', 'R03_SC06_SH38', 'R03_SC06_SH39'})


def decode_wav_mono_or_stereo(path: Path) -> array.array:
    """Decode any WAV to interleaved 48 kHz stereo float32 array."""
    raw = sp.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-i', str(path),
        '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-',
    ])
    arr = array.array('f')
    arr.frombytes(raw)
    return arr


def _make_buf(n_frames_audio: int) -> array.array:
    return array.array('f', [0.0]) * (n_frames_audio * 2)


def _add_mono(buf: array.array, total_samps: int, start_samp: int, fn, n_samps: int, gain: float = 1.0):
    """Mix a procedural mono sample generator fn(i, n_samps) into stereo interleaved buf."""
    i0 = max(0, -start_samp)
    i1 = min(n_samps, total_samps - start_samp)
    if i1 <= i0:
        return
    base = start_samp * 2
    for i in range(i0, i1):
        v = fn(i, n_samps) * gain
        idx = base + i * 2
        buf[idx] += v
        buf[idx + 1] += v


def _mix_interleaved(buf: array.array, total_samps: int, sig: array.array, start_samp: int, gain: float = 1.0):
    sig_samps = len(sig) // 2
    i0 = max(0, -start_samp)
    i1 = min(sig_samps, total_samps - start_samp)
    if i1 <= i0:
        return
    for i in range(i0, i1):
        d = (start_samp + i) * 2
        s = i * 2
        buf[d] += sig[s] * gain
        buf[d + 1] += sig[s + 1] * gain


def _env_val(i: int, n: int, att: int, rel: int) -> float:
    e = 1.0
    if i < att:
        e *= i / max(1, att)
    rem = n - 1 - i
    if rem < rel:
        e *= rem / max(1, rel)
    return e


def _add_sine(buf, tot, start, dur_s, freq, amp=0.24, fade_s=0.006):
    n = max(1, int(round(dur_s * SR)))
    att = max(1, int(fade_s * SR))
    w = 2.0 * math.pi * freq / SR
    _add_mono(buf, tot, start, lambda i, m: math.sin(w * i) * _env_val(i, m, att, att), n, amp)


def _add_sweep(buf, tot, start, dur_s, f0, f1, amp=0.20):
    n = max(1, int(round(dur_s * SR)))
    att = max(1, int(0.01 * SR))
    rel = max(1, int(0.04 * SR))
    df = (f1 - f0) / max(1e-4, dur_s)
    def fn(i, m):
        t = i / SR
        return math.sin(2.0 * math.pi * (f0 * t + 0.5 * df * t * t)) * _env_val(i, m, att, rel)
    _add_mono(buf, tot, start, fn, n, amp)


def _add_impact(buf, tot, start, dur_s=0.40, f0=110.0, amp=0.46, seed=11):
    n = max(1, int(round(dur_s * SR)))
    rng = random.Random(seed)
    # Pre-generate short noise burst via 1-pole low-pass for crisp thump
    lp = 0.0
    def fn(i, m):
        nonlocal lp
        t = i / SR
        lp = lp * 0.72 + (rng.random() * 2.0 - 1.0) * 0.28
        body = math.sin(2.0 * math.pi * (f0 * math.exp(-5.0 * t)) * t) * math.exp(-7.2 * t)
        return body * 0.82 + lp * math.exp(-20.0 * t) * 0.35
    _add_mono(buf, tot, start, fn, n, amp)


def _add_horn(buf, tot, start, dur_s=0.50, f_base=415.0, amp=0.17):
    n = max(1, int(round(dur_s * SR)))
    att = max(1, int(0.02 * SR))
    rel = max(1, int(0.06 * SR))
    w1 = 2.0 * math.pi * f_base / SR
    w2 = 2.0 * math.pi * (f_base * 1.25) / SR
    w3 = 2.0 * math.pi * (f_base * 2.0) / SR
    def fn(i, m):
        return (0.55 * math.sin(w1 * i) + 0.45 * math.sin(w2 * i) + 0.16 * math.sin(w3 * i)) * _env_val(i, m, att, rel)
    _add_mono(buf, tot, start, fn, n, amp)


def _add_siren(buf, tot, start, dur_s=2.0, amp=0.18):
    n = max(1, int(round(dur_s * SR)))
    att = max(1, int(0.08 * SR))
    rel = max(1, int(0.12 * SR))
    phase = 0.0
    def fn(i, m):
        nonlocal phase
        t = i / SR
        freq = 680.0 + 260.0 * math.sin(2.0 * math.pi * 1.45 * t)
        phase += 2.0 * math.pi * freq / SR
        return (0.75 * math.sin(phase) + 0.22 * math.sin(2.0 * phase)) * _env_val(i, m, att, rel)
    _add_mono(buf, tot, start, fn, n, amp)


def _add_noise(buf, tot, start, dur_s, amp=0.06, alpha_lp=0.12, seed=42):
    n = max(1, int(round(dur_s * SR)))
    att = max(1, int(0.02 * SR))
    rel = max(1, int(0.05 * SR))
    rng = random.Random(seed)
    lp = 0.0
    one_m = 1.0 - alpha_lp
    def fn(i, m):
        nonlocal lp
        lp = lp * one_m + (rng.random() * 2.0 - 1.0) * alpha_lp
        return lp * 3.2 * _env_val(i, m, att, rel)
    _add_mono(buf, tot, start, fn, n, amp)


def _add_guide_voice(buf, tot, start, dur_s, char_name):
    """Gentle vocal-cadence pulse for Dev --guide tests (never used on real VM Master!)."""
    pitch_map = {
        'NARRATOR': 196.0, 'TAXI': 164.8, 'FASAI': 329.6, 'AUNTIE_JIM': 261.6,
        'SIDE_DRIVER': 185.0, 'NURSE': 311.1, 'G03_WORKER': 293.7, 'HOSPITAL_PA': 349.2,
    }
    f0 = pitch_map.get(char_name, 220.0)
    n = max(1, int(round(dur_s * SR)))
    att = max(1, int(0.02 * SR))
    rel = max(1, int(0.04 * SR))
    w1 = 2.0 * math.pi * f0 / SR
    w2 = 2.0 * math.pi * f0 * 2.0 / SR
    wm = 2.0 * math.pi * 4.5 / SR
    def fn(i, m):
        mod = 0.55 + 0.45 * max(0.0, math.sin(wm * i))
        return (0.65 * math.sin(w1 * i) + 0.25 * math.sin(w2 * i)) * mod * _env_val(i, m, att, rel)
    _add_mono(buf, tot, start, fn, n, 0.14)


def normalize_loudness(src_wav: Path, dest_wav: Path, target_i: float = -14.0, target_tp: float = -1.5, target_lra: float = 11.0):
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
    sp.run([
        'ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(src_wav),
        '-af', af, '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_s16le', str(dest_wav),
    ], check=True)


def assemble_r03_audio(
    dest_wav: Path,
    voice_dir: Path = DEFAULT_VOICE_DIR,
    start_frame: int = 0,
    end_frame: int = TOTAL_FRAMES,
    guide: bool = False,
    contacts: list | None = None,
) -> dict:
    """Mix locked voice cues + f2288 8-frame beep + SFX/Ambient/BGM -> 48kHz stereo -14 LUFS WAV."""
    if not (0 <= start_frame < end_frame <= TOTAL_FRAMES):
        raise ValueError(f'Invalid audio slice [{start_frame}, {end_frame}) for {TOTAL_FRAMES}f')

    sfx_plan = json.loads(SFX_PLAN_JSON.read_text(encoding='utf-8'))
    with LOCKED_CSV.open('r', encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))

    n_frames = end_frame - start_frame
    tot = n_frames * SPF
    voice_bus = _make_buf(tot)
    bed_bus = _make_buf(tot)

    loaded_cues = 0
    missing_cues = []
    prev_end_samp = 0
    for row in rows:
        shot_id = row['shot'].strip()
        cid = row['cue_id'].strip()
        if not cid:
            if shot_id not in SILENT_SHOTS:
                raise ValueError(f'Unexpected empty cue_id for non-silent shot {shot_id}')
            continue
        vs = int(row['voice_start_frame'])
        ve = int(row['voice_end_frame'])
        sh_end = int(row['shot_end_frame_exclusive'])
        if ve <= start_frame or vs >= end_frame:
            continue
        pos = (vs - start_frame) * SPF
        if guide:
            dur_s = max(0.15, float(row['voice_duration_sec']))
            _add_guide_voice(voice_bus, tot, pos, dur_s, row['character'].strip())
            prev_end_samp = max(prev_end_samp, pos + int(dur_s * SR))
        else:
            p_man = voice_dir / 'manual' / f'{cid}.wav'
            p_std = voice_dir / f'{cid}.wav'
            src = p_man if p_man.is_file() else p_std
            if not src.is_file():
                missing_cues.append(cid)
                continue
            sig = decode_wav_mono_or_stereo(src)
            # Trim trailing near-silence (< -42 dB) leaving 25ms natural pad so padded TTS tails don't trigger overlaps
            sig_n = len(sig) // 2
            last_nz = sig_n
            while last_nz > 0 and max(abs(sig[(last_nz - 1) * 2]), abs(sig[(last_nz - 1) * 2 + 1])) < 0.008:
                last_nz -= 1
            if 0 < last_nz < sig_n:
                trim_n = min(sig_n, last_nz + int(0.025 * SR))
                sig = sig[: trim_n * 2]
            sig_samps = len(sig) // 2
            # If the previous cue ran slightly past its shot cut (e.g. slower retake on SH02),
            # shift this cue forward by a clean 3-frame (125ms) breath gap so voices never overlap or clip.
            min_pos = prev_end_samp + 3 * SPF
            if pos < min_pos and cid != 'R03_SC05_SH28_L02':
                # Only shift as far as still fits inside this shot's end boundary
                latest_pos = max(pos, (sh_end - start_frame) * SPF - sig_samps)
                pos = min(min_pos, latest_pos)
            # Never hard-chop a spoken word mid-syllable at sh_end; let natural tail play cleanly.
            _mix_interleaved(voice_bus, tot, sig, pos, 1.0)
            prev_end_samp = max(prev_end_samp, pos + sig_samps)
            # Optional SH28_L03: taxi driver panicked yell while bursting out the door & running away (f2338..f2376)
            if cid == 'R03_SC05_SH28_L02':
                l03_man = voice_dir / 'manual' / 'R03_SC05_SH28_L03.wav'
                l03_std = voice_dir / 'R03_SC05_SH28_L03.wav'
                l03_src = l03_man if l03_man.is_file() else l03_std
                if l03_src.is_file():
                    s3 = decode_wav_mono_or_stereo(l03_src)
                    s3_n = len(s3) // 2
                    # Trim leading and trailing silence for crisp panic attack right on door burst
                    first_nz = 0
                    while first_nz < s3_n and max(abs(s3[first_nz * 2]), abs(s3[first_nz * 2 + 1])) < 0.008:
                        first_nz += 1
                    last_nz3 = s3_n
                    while last_nz3 > first_nz and max(abs(s3[(last_nz3 - 1) * 2]), abs(s3[(last_nz3 - 1) * 2 + 1])) < 0.008:
                        last_nz3 -= 1
                    if last_nz3 > first_nz:
                        f0 = max(0, first_nz - int(0.010 * SR))
                        f1 = min(s3_n, last_nz3 + int(0.025 * SR))
                        s3 = s3[f0 * 2 : f1 * 2]
                    s3_samps = len(s3) // 2
                    pos3 = max((2338 - start_frame) * SPF, prev_end_samp + 2 * SPF)
                    _mix_interleaved(voice_bus, tot, s3, pos3, 1.08)
                    prev_end_samp = max(prev_end_samp, pos3 + s3_samps)
        loaded_cues += 1

    if missing_cues:
        raise FileNotFoundError(
            f'Missing {len(missing_cues)} real voice WAVs in {voice_dir}: {missing_cues[:8]} '
            '(ensure episodes/EP002/r03/audio/voice/*.wav exist on VM, or pass --guide on Dev)'
        )

    # Locked CENSOR_BEEP_SH28: exact 8 frames at global frame 2288 (1000 Hz)
    beep_at, beep_frames, beep_hz = 2288, 8, 1000.0
    if start_frame < beep_at + beep_frames and end_frame > beep_at:
        beep_pos = (beep_at - start_frame) * SPF
        # Check zero speech overlap under censor beep
        chk_s = max(0, beep_pos) * 2
        chk_e = min(tot, beep_pos + beep_frames * SPF) * 2
        if chk_e > chk_s:
            max_v = max(abs(voice_bus[i]) for i in range(chk_s, chk_e, 16))
            if max_v > 0.04:
                print(f'[WARN] Speech energy ({max_v:.3f}) detected under censor beep at f{beep_at}', flush=True)
        _add_sine(voice_bus, tot, beep_pos, beep_frames / FPS, beep_hz, amp=0.24, fade_s=0.005)

    # Clean mix: constant synthetic white-noise rain bed and 8-bit sine bass BGM removed
    # (keep voice + punctual SFX crisp until a real licensed BGM track is provided).

    # Helper to place SFX at global frame
    def at_f(gf: float) -> int:
        return int(round((gf - start_frame) * SPF))

    def has_win(gf0: float, gf1: float) -> bool:
        return gf1 > start_frame and gf0 < end_frame

    # Shot-by-shot SFX choreography matching sfx_plan.json
    if has_win(0, 72):
        _add_sweep(bed_bus, tot, at_f(48), 0.55, 1380, 620, 0.12)
        _add_impact(bed_bus, tot, at_f(56), 0.30, 85, 0.20, seed=1)
    if has_win(72, 144):
        _add_horn(bed_bus, tot, at_f(92), 0.65, 392, 0.13)
    if has_win(144, 240):
        pass  # Clean SH03 (no synthetic white-noise static hiss)
    if has_win(240, 336):
        for k in range(3):
            _add_sine(bed_bus, tot, at_f(246 + k * 7), 0.16, 1318.5, 0.16)
    if has_win(336, 408):
        _add_impact(bed_bus, tot, at_f(338), 0.32, 110, 0.38, seed=5)
        _add_impact(bed_bus, tot, at_f(358), 0.32, 125, 0.40, seed=6)
        _add_impact(bed_bus, tot, at_f(380), 0.36, 95, 0.44, seed=7)
    if has_win(408, 480):
        _add_sine(bed_bus, tot, at_f(442), 0.06, 880, 0.20)
    if has_win(480, 552):
        _add_sine(bed_bus, tot, at_f(494), 0.09, 1046.5, 0.20)
        _add_sine(bed_bus, tot, at_f(516), 0.09, 1174.7, 0.20)
    if has_win(552, 624):
        _add_sweep(bed_bus, tot, at_f(598), 0.52, 220, 310, 0.15)
    if has_win(624, 720):
        for k in range(6):
            _add_sine(bed_bus, tot, at_f(632 + k * 14), 0.035, 1600, 0.15)
    if has_win(720, 816):
        _add_sine(bed_bus, tot, at_f(754), 0.14, 1568, 0.18)
        _add_impact(bed_bus, tot, at_f(776), 0.14, 240, 0.34, seed=10)
        _add_impact(bed_bus, tot, at_f(792), 0.14, 250, 0.36, seed=11)
    if has_win(816, 888):
        _add_impact(bed_bus, tot, at_f(862), 0.12, 320, 0.32, seed=12)
        _add_sine(bed_bus, tot, at_f(865), 0.05, 1400, 0.16)
    if has_win(888, 984):
        for k in range(5):
            _add_impact(bed_bus, tot, at_f(896 + k * 11), 0.09, 140, 0.18, seed=20 + k)
        _add_impact(bed_bus, tot, at_f(956), 0.32, 78, 0.42, seed=29)
    if has_win(984, 1104):
        _add_sweep(bed_bus, tot, at_f(1056), 0.14, 720, 1280, 0.22)
    if has_win(1104, 1176):
        for k in range(4):
            _add_sine(bed_bus, tot, at_f(1138 + k * 7), 0.08, 1396 + k * 90, 0.18)
    if has_win(1176, 1272):
        for k in range(7):
            _add_sine(bed_bus, tot, at_f(1186 + k * 11), 0.035, 1650, 0.16)
    if has_win(1272, 1344):
        _add_horn(bed_bus, tot, at_f(1300), 0.42, 440, 0.20)
        _add_horn(bed_bus, tot, at_f(1322), 0.35, 370, 0.18)
    if has_win(1344, 1392):
        _add_siren(bed_bus, tot, at_f(1344), 2.0, 0.20)
    if has_win(1392, 1440):
        _add_noise(bed_bus, tot, at_f(1414), 0.16, 0.12, alpha_lp=0.14, seed=18)
    if has_win(1440, 1536):
        _add_sweep(bed_bus, tot, at_f(1450), 0.65, 180, 260, 0.12)
    if has_win(1536, 1632):
        _add_sine(bed_bus, tot, at_f(1542), 0.20, 880, 0.12)
        _add_sine(bed_bus, tot, at_f(1548), 0.24, 659.3, 0.12)
    if has_win(1632, 1728):
        _add_sweep(bed_bus, tot, at_f(1648), 0.42, 420, 280, 0.16)
    if has_win(1728, 1848):
        _add_sweep(bed_bus, tot, at_f(1810), 0.55, 210, 160, 0.12)
    if has_win(1848, 1944):
        _add_noise(bed_bus, tot, at_f(1890), 0.35, 0.12, alpha_lp=0.25, seed=23)
    if has_win(1944, 2016):
        _add_noise(bed_bus, tot, at_f(1966), 0.14, 0.10, alpha_lp=0.22, seed=24)
        _add_horn(bed_bus, tot, at_f(1992), 0.55, 415, 0.16)
    if has_win(2016, 2136):
        _add_horn(bed_bus, tot, at_f(2042), 0.28, 415, 0.16)
    if has_win(2136, 2208):
        _add_sweep(bed_bus, tot, at_f(2162), 0.48, 165, 120, 0.18)
    if has_win(2208, 2280):
        # SH27 white-eye reveal (f42 = global 2250): low horror sub hit + real zombie growl WAV (no sci-fi whistle)
        _add_impact(bed_bus, tot, at_f(2248), 0.55, 55, 0.36, seed=27)
        if not guide:
            z_man = voice_dir / 'manual' / 'R03_SC05_SH27_ZOMBIE.wav'
            z_std = voice_dir / 'R03_SC05_SH27_ZOMBIE.wav'
            z_src = z_man if z_man.is_file() else z_std
            if z_src.is_file():
                zs = decode_wav_mono_or_stereo(z_src)
                zn = len(zs) // 2
                zf0 = 0
                while zf0 < zn and max(abs(zs[zf0 * 2]), abs(zs[zf0 * 2 + 1])) < 0.008:
                    zf0 += 1
                zf1 = zn
                while zf1 > zf0 and max(abs(zs[(zf1 - 1) * 2]), abs(zs[(zf1 - 1) * 2 + 1])) < 0.008:
                    zf1 -= 1
                if zf1 > zf0:
                    zs = zs[max(0, zf0 - int(0.01 * SR)) * 2 : min(zn, zf1 + int(0.02 * SR)) * 2]
                # Cap cleanly to <= 1.30s (finishes strictly before SH28 at f2280) with 40ms soft fade-out
                max_z = int(1.30 * SR)
                if len(zs) // 2 > max_z:
                    zs = zs[: max_z * 2]
                    fade_n = min(int(0.04 * SR), max_z)
                    for k in range(fade_n):
                        g = 1.0 - (k / float(fade_n))
                        idx = (max_z - fade_n + k) * 2
                        zs[idx] *= g
                        zs[idx + 1] *= g
                _mix_interleaved(bed_bus, tot, zs, at_f(2246), 1.20)
    if has_win(2280, 2376):
        _add_impact(bed_bus, tot, at_f(2338), 0.28, 95, 0.38, seed=28)
        for k in range(4):
            _add_impact(bed_bus, tot, at_f(2346 + k * 7), 0.08, 155, 0.22, seed=30 + k)
    if has_win(2376, 2472):
        _add_horn(bed_bus, tot, at_f(2410), 0.45, 392, 0.20)
        _add_horn(bed_bus, tot, at_f(2438), 0.55, 440, 0.22)
    if has_win(2472, 2568):
        _add_horn(bed_bus, tot, at_f(2490), 0.40, 415, 0.18)
        for k in range(7):
            _add_impact(bed_bus, tot, at_f(2482 + k * 10), 0.08, 150, 0.20, seed=40 + k)
    if has_win(2568, 2664):
        _add_sine(bed_bus, tot, at_f(2568), 0.18, 987.8, 0.16)
        _add_sine(bed_bus, tot, at_f(2574), 0.24, 784.0, 0.16)
    if has_win(2664, 2760):
        _add_sweep(bed_bus, tot, at_f(2692), 0.14, 900, 480, 0.18)
        _add_sweep(bed_bus, tot, at_f(2720), 0.14, 900, 480, 0.18)
    if has_win(2760, 2856):
        _add_impact(bed_bus, tot, at_f(2804), 0.32, 82, 0.34, seed=33)
    if has_win(2856, 2952):
        pass  # Clean factory entry (no synthetic white-noise static hiss)
    if has_win(2952, 3048):
        pass  # Clean factory walk (no synthetic white-noise static hiss)
    if has_win(3048, 3120):
        # CARD_READER_SH36: low fail buzz (f20=3068) + distinct high dual-tone green chime (f48=3096)
        _add_sine(bed_bus, tot, at_f(3068), 0.18, 220.0, 0.26)
        _add_sine(bed_bus, tot, at_f(3068), 0.18, 232.0, 0.16)
        _add_sine(bed_bus, tot, at_f(3096), 0.14, 1760.0, 0.26)
        _add_sine(bed_bus, tot, at_f(3100), 0.24, 2349.3, 0.28)
    if has_win(3120, 3216):
        pass  # Clean factory shift queue (no synthetic white-noise static hiss)
    if has_win(3216, 3312):
        _add_sine(bed_bus, tot, at_f(3222), 0.18, 145.0, 0.22)
        _add_sine(bed_bus, tot, at_f(3228), 0.14, 145.0, 0.18)

    # Optional subtle footstep contacts
    if contacts:
        for ev in contacts:
            gf = ev.get('frame', -1)
            if start_frame <= gf < min(end_frame, 3312):
                _add_impact(bed_bus, tot, at_f(gf), 0.07, 145, 0.14 * ev.get('gain', 0.35), seed=(gf % 97) + 1)

    # Smooth -8 dB ducking of bed under voice (block size 400 stereo frames = 8.3ms)
    blk = 400
    n_blk = (tot + blk - 1) // blk
    env = [0.0] * n_blk
    for b in range(n_blk):
        s0 = b * blk * 2
        s1 = min(tot * 2, s0 + blk * 2)
        acc = 0.0
        for i in range(s0, s1, 4):
            v = voice_bus[i]
            acc += v * v
        rms = math.sqrt(acc / max(1, (s1 - s0) // 4))
        env[b] = min(1.0, rms / 0.035)
    # Smooth envelope with simple attack/release filter
    sm = [0.0] * n_blk
    cur = 0.0
    for b in range(n_blk):
        cur = max(env[b], cur * 0.90)
        sm[b] = cur
    for b in range(n_blk - 2, -1, -1):
        sm[b] = max(sm[b], sm[b + 1] * 0.85)

    mix = _make_buf(tot)
    peak = 0.0
    s39_samp = max(0, (3312 - start_frame) * SPF) if end_frame > 3312 else tot
    for b in range(n_blk):
        g_bed = 1.0 - 0.60 * sm[b]  # -8 dB when voice active
        i0 = b * blk
        i1 = min(tot, i0 + blk)
        if i0 >= s39_samp:
            continue
        i1 = min(i1, s39_samp)
        for s in range(i0 * 2, i1 * 2):
            v = voice_bus[s] + bed_bus[s] * g_bed
            mix[s] = v
            av = abs(v)
            if av > peak:
                peak = av

    dest_wav.parent.mkdir(parents=True, exist_ok=True)
    if peak <= 1e-6 or not math.isfinite(peak):
        with wave.open(str(dest_wav), 'wb') as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(bytes(tot * 4))
        return {'cues': loaded_cues, 'frames': n_frames, 'guide': guide}

    scale = 32767.0 * min(1.0, 0.88 / peak)
    pcm = array.array('h', (max(-32767, min(32767, int(v * scale))) for v in mix))

    with tempfile.TemporaryDirectory(dir=dest_wav.parent, prefix='.mix_') as td:
        raw_wav = Path(td) / 'raw.wav'
        norm_wav = Path(td) / 'norm.wav'
        with wave.open(str(raw_wav), 'wb') as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        target_i = float(sfx_plan.get('mix_target', {}).get('loudness_lufs', -14.0))
        target_tp = float(sfx_plan.get('mix_target', {}).get('true_peak_dbtp', -1.5))
        normalize_loudness(raw_wav, norm_wav, target_i=target_i, target_tp=target_tp)
        norm_wav.replace(dest_wav)

    return {'cues': loaded_cues, 'frames': n_frames, 'guide': guide, 'start_frame': start_frame, 'end_frame': end_frame}


def main():
    p = argparse.ArgumentParser(description='EP002 R03 Audio Mixer (-14 LUFS, 48kHz Stereo, stdlib+FFmpeg)')
    p.add_argument('output', help='Output WAV path')
    p.add_argument('--voice-dir', default=str(DEFAULT_VOICE_DIR))
    p.add_argument('--start', type=int, default=0)
    p.add_argument('--end', type=int, default=TOTAL_FRAMES)
    p.add_argument('--guide', action='store_true', help='Use guide cadence markers when real WAVs are absent on Dev')
    args = p.parse_args()
    info = assemble_r03_audio(Path(args.output), Path(args.voice_dir), args.start, args.end, guide=args.guide)
    print(f'[audio] Mixed {info["frames"]}f ({info["frames"]/FPS:.2f}s) | cues={info["cues"]} | guide={info["guide"]} -> {args.output}')


if __name__ == '__main__':
    main()
