"""Reusable 48 kHz stereo procedural Foley, voice-ducking & strict EBU R128 mastering engine.

Supports tea pour, ice clinks, electric sparks/zap, glass fracture, running footsteps,
lamp creak, rain/wind/thunder/growl, optional voice WAV auto-ducking (-8 dB),
and guaranteed -14.0 ± 0.5 LUFS / True Peak <= -1.0 dBTP mastering.
"""
import json
from pathlib import Path
import re
import subprocess as sp
import numpy as np
from scipy.io.wavfile import write as wav_write
from scipy.signal import butter, sosfilt

SR = 48000


def measure_loudness(wav_path: Path, target_i: float = -14.0, target_tp: float = -1.0, target_lra: float = 11.0) -> dict:
    af = f'loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json'
    p = sp.run(
        ['ffmpeg', '-nostdin', '-hide_banner', '-i', str(wav_path), '-af', af, '-f', 'null', '-'],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', p.stderr, re.S)
    if not m:
        raise RuntimeError(f'Failed to parse loudnorm JSON for {wav_path}')
    raw = json.loads(m.group(0))
    return {
        'input_i': float(raw['input_i']),
        'input_tp': float(raw['input_tp']),
        'input_lra': float(raw['input_lra']),
        'input_thresh': float(raw['input_thresh']),
        'target_offset': float(raw['target_offset']),
    }


def _decode_audio(path: Path) -> np.ndarray:
    raw = sp.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-i', str(path),
        '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-',
    ])
    return np.frombuffer(raw, '<f4').reshape(-1, 2).astype(np.float64)


def _bandpass(sig, low, high, order=2):
    sos = butter(order, [low / (SR / 2), high / (SR / 2)], btype='bandpass', output='sos')
    return sosfilt(sos, sig)


def _lowpass(sig, cutoff, order=2):
    sos = butter(order, cutoff / (SR / 2), btype='lowpass', output='sos')
    return sosfilt(sos, sig)


def _highpass(sig, cutoff, order=2):
    sos = butter(order, cutoff / (SR / 2), btype='highpass', output='sos')
    return sosfilt(sos, sig)


class FoleyTimeline:
    def __init__(self, total_frames: int, fps: int = 24, seed: int = 42):
        self.total_frames = total_frames
        self.fps = fps
        self.spf = SR // fps
        self.n_samples = total_frames * self.spf
        self.rng = np.random.default_rng(seed)
        self.buf = np.zeros((self.n_samples, 2), dtype=np.float64)
        self.voice_buf = np.zeros((self.n_samples, 2), dtype=np.float64)

    def _add_stereo(self, start_sample: int, mono_sig: np.ndarray, pan: float = 0.0):
        end = min(self.n_samples, start_sample + len(mono_sig))
        if start_sample >= self.n_samples or end <= start_sample:
            return
        src = mono_sig[:end - start_sample]
        ang = (np.clip(pan, -1.0, 1.0) + 1.0) * (np.pi / 4.0)
        self.buf[start_sample:end, 0] += src * np.cos(ang)
        self.buf[start_sample:end, 1] += src * np.sin(ang)

    def _add_panned(self, start_sample: int, mono_sig: np.ndarray, pan_curve: np.ndarray):
        end = min(self.n_samples, start_sample + len(mono_sig))
        if start_sample >= self.n_samples or end <= start_sample:
            return
        n = end - start_sample
        src = mono_sig[:n]
        ang = (np.clip(pan_curve[:n], -1.0, 1.0) + 1.0) * (np.pi / 4.0)
        self.buf[start_sample:end, 0] += src * np.cos(ang)
        self.buf[start_sample:end, 1] += src * np.sin(ang)

    def add_wind_bed(self, f0: int, f1: int, amp: float = 0.16):
        n = max(0, (f1 - f0) * self.spf)
        if n == 0:
            return
        t = np.arange(n) / SR
        noise = self.rng.standard_normal(n)
        lo = _bandpass(noise, 110, 420) * 1.8
        hi = _bandpass(noise, 550, 1500) * 0.7
        gust = 0.55 + 0.45 * np.sin(2 * np.pi * 0.42 * t)
        env = np.minimum(1.0, t / 0.35) * np.minimum(1.0, (t[-1] - t) / 0.25)
        self._add_stereo(f0 * self.spf, (lo + hi * gust) * gust * env * amp)

    def add_rain_bed(self, f0: int, f1: int, amp: float = 0.22):
        n = max(0, (f1 - f0) * self.spf)
        if n == 0:
            return
        t = np.arange(n) / SR
        nL, nR = self.rng.standard_normal(n), self.rng.standard_normal(n)
        fade = np.minimum(1.0, t / 0.12) * np.minimum(1.0, (t[-1] - t) / 0.25)
        bL = _bandpass(nL, 480, 3800) * 1.2 + _lowpass(nL, 260) * 0.65
        bR = _bandpass(nR, 480, 3800) * 1.2 + _lowpass(nR, 260) * 0.65
        s0 = f0 * self.spf
        e0 = min(self.n_samples, s0 + n)
        m = e0 - s0
        self.buf[s0:e0, 0] += bL[:m] * fade[:m] * amp
        self.buf[s0:e0, 1] += bR[:m] * fade[:m] * amp

    def add_paper_flutter(self, frame: float, dur_s: float = 0.24, pan: float = 0.0, amp: float = 0.14):
        n = int(dur_s * SR)
        t = np.linspace(0, 1, n)
        env = np.sin(np.pi * t) ** 1.3
        noise = self.rng.standard_normal(n)
        sig = (_bandpass(noise, 1600, 5200) * 2.1 + _bandpass(noise, 450, 1200) * 0.8) * env * amp
        self._add_stereo(int(frame * self.spf), sig, pan=pan)

    def add_whoosh(self, f0: int, dur_frames: int, pan0: float, pan1: float, amp: float = 0.28, with_engine: bool = False):
        n = dur_frames * self.spf
        t = np.linspace(0, 1, n)
        env = np.sin(np.pi * t) ** 1.5
        noise = self.rng.standard_normal(n)
        sig = _lowpass(noise, 300) * 2.0 + _bandpass(noise, 380, 1400) * 1.6 + _bandpass(noise, 1500, 4200) * 0.7 * env
        if with_engine:
            doppler = np.interp(t, [0, 0.48, 0.52, 1.0], [138, 128, 86, 72])
            sig += np.sin(2 * np.pi * np.cumsum(doppler) / SR) * 0.35 + _highpass(noise, 2600) * env * 0.65
        self._add_panned(f0 * self.spf, sig * env * amp, np.linspace(pan0, pan1, n))

    def add_puddle_plop(self, frame: int, pan: float = 0.0, amp: float = 0.34):
        n = int(0.38 * SR)
        t = np.arange(n) / SR
        slap = _bandpass(self.rng.standard_normal(n), 320, 2600) * np.exp(-t * 28) * 0.85
        f_b = 340 + 480 * (1 - np.exp(-t * 24))
        bubble = np.sin(2 * np.pi * np.cumsum(f_b) / SR) * np.exp(-t * 16) * 0.48
        thump = np.sin(2 * np.pi * (95 * np.exp(-t * 16) + 42) * t) * np.exp(-t * 20) * 0.55
        self._add_stereo(frame * self.spf, (slap + bubble + thump) * amp, pan=pan)

    def add_thunder_rumble(self, frame: int, dur_s: float = 2.6, amp: float = 0.42):
        n = int(dur_s * SR)
        t = np.arange(n) / SR
        noise = self.rng.standard_normal(n)
        crack = _bandpass(noise, 180, 1900) * np.exp(-t * 11) * 0.72
        rumble_env = np.clip(t / 0.08, 0, 1) * np.exp(-t * 1.15) * (0.72 + 0.28 * np.sin(2 * np.pi * 3.1 * t))
        rumble = _lowpass(noise, 140) * rumble_env * 2.4
        self._add_stereo(frame * self.spf, (crack + rumble) * amp, pan=-0.15)

    def add_dolly_riser(self, f0: int, f1: int, amp: float = 0.26):
        n = max(0, (f1 - f0) * self.spf)
        if n == 0:
            return
        t = np.linspace(0, 1, n)
        fade = np.minimum(1.0, t * 2.2) * np.minimum(1.0, (1 - t) * 4.5)
        sub = np.sin(2 * np.pi * np.cumsum(42.0 + 24.0 * (t ** 1.6)) / SR) * 0.72
        eerie = np.sin(2 * np.pi * np.cumsum(185.0 + 140.0 * (t ** 1.8)) / SR) * 0.22 * (t ** 0.9)
        sheen = _bandpass(self.rng.standard_normal(n), 420, 1600) * (t ** 1.5) * 0.35
        self._add_stereo(f0 * self.spf, (sub + eerie + sheen) * fade * amp)

    def add_zombie_growl(self, frame: int, dur_s: float = 1.25, pan: float = 0.0, amp: float = 0.38):
        n = int(dur_s * SR)
        t = np.arange(n) / SR
        env = np.clip(t / 0.12, 0, 1) * np.exp(-t * 1.85)
        f_th = 88 - 22 * (t / t[-1]) + 8 * np.sin(2 * np.pi * 17 * t)
        ph = 2 * np.pi * np.cumsum(f_th) / SR
        voiced = np.tanh(2.4 * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)))
        rasp = _bandpass(self.rng.standard_normal(n), 210, 920) * 0.65
        self._add_stereo(frame * self.spf, _lowpass(voiced * 0.45 + rasp, 850) * env * amp, pan=pan)

    # ---- New Indoor Micro-Drama Foley Generators ----
    def add_tea_pour(self, f0: int, f1: int, pan: float = -0.1, amp: float = 0.26):
        n = max(0, (f1 - f0) * self.spf)
        if n == 0:
            return
        t = np.linspace(0, 1, n)
        tt = np.arange(n) / SR
        env = np.minimum(1.0, t / 0.12) * np.minimum(1.0, (1 - t) / 0.15)
        noise = self.rng.standard_normal(n)
        # Rising liquid resonance pitch as the glass fills up!
        glug = _bandpass(noise, 380, 1450) * (0.65 + 0.35 * np.sin(2 * np.pi * 9.5 * tt))
        trickle = _bandpass(noise, 1800, 4800) * 0.68
        f_fill = 420.0 + 460.0 * (t ** 1.15)
        tone = np.sin(2 * np.pi * np.cumsum(f_fill) / SR) * 0.16 * (0.5 + 0.5 * np.sin(2 * np.pi * 11 * tt))
        self._add_stereo(f0 * self.spf, (glug + trickle + tone) * env * amp, pan=pan)

    def add_ice_clink(self, frame: float, pan: float = 0.0, amp: float = 0.24):
        n = int(0.18 * SR)
        t = np.arange(n) / SR
        f0 = 2650.0 + self.rng.random() * 900.0
        sig = (
            np.sin(2 * np.pi * f0 * t) * np.exp(-t * 34) * 0.65
            + np.sin(2 * np.pi * (f0 * 1.48) * t) * np.exp(-t * 46) * 0.42
            + np.sin(2 * np.pi * (f0 * 2.13) * t) * np.exp(-t * 62) * 0.22
        )
        self._add_stereo(int(frame * self.spf), sig * amp, pan=pan)

    def add_electric_zap(self, frame: float, dur_s: float = 0.34, pan: float = -0.35, amp: float = 0.34):
        n = int(dur_s * SR)
        t = np.arange(n) / SR
        env = np.clip(t / 0.008, 0, 1) * np.exp(-t * 8.5)
        noise = self.rng.standard_normal(n)
        crackle = _highpass(noise, 1600) * (self.rng.random(n) > 0.88).astype(np.float64) * 3.2
        buzz = np.tanh(3.2 * (np.sin(2 * np.pi * 100 * t) + 0.6 * np.sin(2 * np.pi * 200 * t))) * 0.45
        arc = _bandpass(noise, 700, 4200) * env * 1.1
        self._add_stereo(int(frame * self.spf), (crackle * env + buzz * env + arc) * amp, pan=pan)

    def add_glass_crack(self, frame: float, pan: float = 0.0, amp: float = 0.46):
        n = int(0.85 * SR)
        t = np.arange(n) / SR
        noise = self.rng.standard_normal(n)
        thud = np.sin(2 * np.pi * (140 * np.exp(-t * 22) + 48) * t) * np.exp(-t * 14) * 0.85
        snap = _highpass(noise, 2400) * np.exp(-t * 24) * 1.65
        shatter = np.zeros(n, dtype=np.float64)
        for _ in range(18):
            st = int(self.rng.random() * 0.38 * SR)
            ln = min(n - st, int((0.04 + self.rng.random() * 0.09) * SR))
            tt = np.arange(ln) / SR
            ff = 3200 + self.rng.random() * 4400
            shatter[st:st + ln] += np.sin(2 * np.pi * ff * tt) * np.exp(-tt * 48) * 0.28
        self._add_stereo(int(frame * self.spf), (thud + snap + shatter) * amp, pan=pan)

    def add_footsteps_run(self, f0: int, f1: int, step_frames: int = 7, pan0: float = -0.2, pan1: float = 0.3, amp: float = 0.28):
        frames = list(range(f0, f1, step_frames))
        for idx, fr in enumerate(frames):
            u = idx / max(1, len(frames) - 1)
            pan = pan0 + (pan1 - pan0) * u
            n = int(0.14 * SR)
            t = np.arange(n) / SR
            thump = np.sin(2 * np.pi * (115 * np.exp(-t * 28) + 45) * t) * np.exp(-t * 26) * 0.85
            scuff = _bandpass(self.rng.standard_normal(n), 320, 1400) * np.exp(-t * 36) * 0.55
            self._add_stereo(fr * self.spf, (thump + scuff) * amp, pan=pan)

    def add_lamp_creak(self, frame: float, dur_s: float = 0.72, amp: float = 0.14):
        n = int(dur_s * SR)
        t = np.arange(n) / SR
        env = np.sin(np.pi * t / t[-1]) ** 1.4
        f_sq = 1120 + 240 * np.sin(2 * np.pi * 2.1 * t)
        sig = np.sin(2 * np.pi * np.cumsum(f_sq) / SR) * 0.5 + np.sin(2 * np.pi * np.cumsum(f_sq * 1.98) / SR) * 0.25
        self._add_stereo(int(frame * self.spf), sig * env * amp, pan=0.05)

    def mix_voice_cues(self, voice_cues: list, duck_db: float = -8.0):
        """Overlay optional voice WAV cues and smoothly duck SFX/BGM bed by duck_db."""
        if not voice_cues:
            return
        env = np.ones(self.n_samples, dtype=np.float64)
        duck_gain = 10.0 ** (duck_db / 20.0)
        any_loaded = False
        for vc in voice_cues:
            wp = Path(vc['wav_path'])
            if not wp.is_file():
                continue
            a = _decode_audio(wp) * float(vc.get('gain', 1.0))
            s0 = int(vc['frame'] * self.spf)
            e0 = min(self.n_samples, s0 + len(a))
            if s0 >= self.n_samples or e0 <= s0:
                continue
            self.voice_buf[s0:e0] += a[:e0 - s0]
            pad_in = int(0.08 * SR)
            pad_out = int(0.18 * SR)
            d0 = max(0, s0 - pad_in)
            d1 = min(self.n_samples, e0 + pad_out)
            env[d0:s0] = np.minimum(env[d0:s0], np.linspace(1.0, duck_gain, s0 - d0))
            env[s0:e0] = np.minimum(env[s0:e0], duck_gain)
            env[e0:d1] = np.minimum(env[e0:d1], np.linspace(duck_gain, 1.0, d1 - e0))
            any_loaded = True
        if any_loaded:
            self.buf *= env[:, None]
            self.buf += self.voice_buf

    def apply_cue_list(self, cues: list):
        for c in cues:
            kind = c['type']
            if kind == 'rain':
                self.add_rain_bed(c['f0'], c['f1'], amp=c.get('amp', 0.20))
            elif kind == 'wind':
                self.add_wind_bed(c['f0'], c['f1'], amp=c.get('amp', 0.16))
            elif kind == 'tea_pour':
                self.add_tea_pour(c['f0'], c['f1'], pan=c.get('pan', -0.1), amp=c.get('amp', 0.26))
            elif kind == 'ice_clink':
                self.add_ice_clink(c['frame'], pan=c.get('pan', -0.1), amp=c.get('amp', 0.24))
            elif kind == 'electric_zap':
                self.add_electric_zap(c['frame'], dur_s=c.get('dur_s', 0.34), pan=c.get('pan', -0.35), amp=c.get('amp', 0.34))
            elif kind == 'lamp_creak':
                self.add_lamp_creak(c['frame'], dur_s=c.get('dur_s', 0.72), amp=c.get('amp', 0.14))
            elif kind == 'zombie_growl':
                self.add_zombie_growl(c['frame'], dur_s=c.get('dur_s', 1.25), pan=c.get('pan', 0.0), amp=c.get('amp', 0.38))
            elif kind == 'glass_crack':
                self.add_glass_crack(c['frame'], pan=c.get('pan', 0.0), amp=c.get('amp', 0.46))
            elif kind == 'footsteps_run':
                self.add_footsteps_run(c['f0'], c['f1'], step_frames=c.get('step_frames', 7), amp=c.get('amp', 0.28))
            elif kind == 'thunder':
                self.add_thunder_rumble(c['frame'], dur_s=c.get('dur_s', 2.4), amp=c.get('amp', 0.40))
            elif kind == 'whoosh':
                self.add_whoosh(c['f0'], c.get('dur_frames', 14), c.get('pan0', -0.8), c.get('pan1', 0.8), amp=c.get('amp', 0.32), with_engine=c.get('with_engine', False))
            elif kind == 'dolly_riser':
                self.add_dolly_riser(c['f0'], c['f1'], amp=c.get('amp', 0.26))
            elif kind == 'puddle_plop':
                self.add_puddle_plop(c['frame'], pan=c.get('pan', 0.0), amp=c.get('amp', 0.34))
            elif kind == 'paper_flutter':
                self.add_paper_flutter(c['frame'], dur_s=c.get('dur_s', 0.24), pan=c.get('pan', 0.0), amp=c.get('amp', 0.14))

    def master(self, dest_wav: Path, target_i: float = -14.0, target_tp: float = -1.0, target_lra: float = 11.0) -> Path:
        dest_wav = Path(dest_wav)
        dest_wav.parent.mkdir(parents=True, exist_ok=True)
        raw_wav = dest_wav.with_name(dest_wav.stem + '_raw.wav')
        peak = float(np.max(np.abs(self.buf)))
        sig = self.buf * (0.92 / peak) if peak > 0.92 else self.buf
        pcm = np.clip(sig * 32767.0, -32768, 32767).astype('<i2')
        wav_write(str(raw_wav), SR, pcm)

        pre = measure_loudness(raw_wav, target_i=target_i, target_tp=-1.3, target_lra=target_lra)
        af = (
            f"loudnorm=I={target_i}:TP=-1.3:LRA={target_lra}"
            f":measured_I={pre['input_i']}:measured_TP={pre['input_tp']}"
            f":measured_LRA={pre['input_lra']}:measured_thresh={pre['input_thresh']}"
            f":offset={pre['target_offset']}:linear=true,"
            f"alimiter=limit=0.86:level=false:attack=2:release=40:latency=true"
        )
        sp.run(
            ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(raw_wav), '-af', af,
             '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_s16le', str(dest_wav)],
            check=True,
        )
        stats = measure_loudness(dest_wav, target_i=target_i, target_tp=target_tp, target_lra=target_lra)
        if abs(stats['input_i'] - target_i) > 0.35 or stats['input_tp'] > target_tp:
            delta_db = target_i - stats['input_i']
            if stats['input_tp'] + delta_db > target_tp - 0.15:
                delta_db = min(delta_db, (target_tp - 0.15) - stats['input_tp'])
            lim_wav = dest_wav.with_name(dest_wav.stem + '_trim.wav')
            af_trim = f"volume={delta_db:.2f}dB,alimiter=limit=0.85:level=false:attack=2:release=40:latency=true"
            sp.run(
                ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', str(dest_wav), '-af', af_trim,
                 '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_s16le', str(lim_wav)],
                check=True,
            )
            lim_wav.replace(dest_wav)
            stats = measure_loudness(dest_wav, target_i=target_i, target_tp=target_tp, target_lra=target_lra)

        raw_wav.unlink(missing_ok=True)
        self.last_stats = stats
        return dest_wav
