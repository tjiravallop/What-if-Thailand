"""Reusable 48 kHz stereo procedural Foley & soundscape synthesizer for One-Scene 2.5D demos.

Uses deterministic numpy RNG and masters via studio's two-pass EBU R128 loudness helper (-14 LUFS / -1 dBTP).
"""
import json
from pathlib import Path
import re
import subprocess as sp
import sys
import numpy as np
from scipy.io.wavfile import write as wav_write
from scipy.signal import butter, sosfilt

SR = 48000


def measure_loudness(wav_path: Path, target_i: float = -14.0, target_tp: float = -1.0, target_lra: float = 11.0) -> dict:
    """Measure integrated LUFS, true peak (dBTP), LRA via ffmpeg loudnorm JSON pass."""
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
        sig = (lo + hi * gust) * gust * env * amp
        self._add_stereo(f0 * self.spf, sig, pan=0.0)

    def add_paper_flutter(self, frame: float, dur_s: float = 0.24, pan: float = 0.0, amp: float = 0.14):
        n = int(dur_s * SR)
        t = np.linspace(0, 1, n)
        env = np.sin(np.pi * t) ** 1.3
        noise = self.rng.standard_normal(n)
        crisp = _bandpass(noise, 1600, 5200) * 2.1
        body = _bandpass(noise, 450, 1200) * 0.8
        self._add_stereo(int(frame * self.spf), (crisp + body) * env * amp, pan=pan)

    def add_whoosh(self, f0: int, dur_frames: int, pan0: float, pan1: float, amp: float = 0.28,
                   with_engine: bool = False):
        n = dur_frames * self.spf
        t = np.linspace(0, 1, n)
        env = np.sin(np.pi * t) ** 1.5
        noise = self.rng.standard_normal(n)
        lo = _lowpass(noise, 300) * 2.0
        mid = _bandpass(noise, 380, 1400) * 1.6
        hi = _bandpass(noise, 1500, 4200) * 0.7 * env
        sig = lo + mid + hi
        if with_engine:
            doppler = np.interp(t, [0, 0.48, 0.52, 1.0], [138, 128, 86, 72])
            sig += np.sin(2 * np.pi * np.cumsum(doppler) / SR) * 0.35
            # Wet tire splash spray
            sig += _highpass(noise, 2600) * env * 0.65
        self._add_panned(f0 * self.spf, sig * env * amp, np.linspace(pan0, pan1, n))

    def add_rain_bed(self, f0: int, f1: int, amp: float = 0.22):
        n = max(0, (f1 - f0) * self.spf)
        if n == 0:
            return
        t = np.arange(n) / SR
        noiseL = self.rng.standard_normal(n)
        noiseR = self.rng.standard_normal(n)
        fade = np.minimum(1.0, t / 0.12) * np.minimum(1.0, (t[-1] - t) / 0.25)
        bodyL = _bandpass(noiseL, 500, 3800) * 1.3 + _lowpass(noiseL, 280) * 0.65
        bodyR = _bandpass(noiseR, 500, 3800) * 1.3 + _lowpass(noiseR, 280) * 0.65
        # Subtle splatter ticks
        s_mask = (self.rng.random(n) < 0.0025).astype(np.float64)
        sizzleL = _highpass(self.rng.standard_normal(n) * np.convolve(s_mask, np.exp(-np.arange(160) / 28), 'same'), 2200) * 0.9
        sizzleR = _highpass(self.rng.standard_normal(n) * np.convolve(s_mask, np.exp(-np.arange(160) / 28), 'same'), 2200) * 0.9
        s0 = f0 * self.spf
        e0 = min(self.n_samples, s0 + n)
        m = e0 - s0
        self.buf[s0:e0, 0] += (bodyL[:m] + sizzleL[:m]) * fade[:m] * amp
        self.buf[s0:e0, 1] += (bodyR[:m] + sizzleR[:m]) * fade[:m] * amp

    def add_puddle_plop(self, frame: int, pan: float = 0.0, amp: float = 0.34):
        n = int(0.38 * SR)
        t = np.arange(n) / SR
        # Wet slap + resonant rising bubble drop + fine spray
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
        tt = np.arange(n) / SR
        fade = np.minimum(1.0, t * 2.2) * np.minimum(1.0, (1 - t) * 4.5)
        f_sub = 42.0 + 24.0 * (t ** 1.6)
        sub = np.sin(2 * np.pi * np.cumsum(f_sub) / SR) * 0.72
        f_eerie = 185.0 + 140.0 * (t ** 1.8)
        eerie = np.sin(2 * np.pi * np.cumsum(f_eerie) / SR) * 0.22 * (t ** 0.9)
        sheen = _bandpass(self.rng.standard_normal(n), 420, 1600) * (t ** 1.5) * 0.35
        self._add_stereo(f0 * self.spf, (sub + eerie + sheen) * fade * amp, pan=0.0)

    def add_zombie_growl(self, frame: int, dur_s: float = 1.25, pan: float = 0.0, amp: float = 0.38):
        n = int(dur_s * SR)
        t = np.arange(n) / SR
        env = np.clip(t / 0.12, 0, 1) * np.exp(-t * 1.85)
        f_th = 88 - 22 * (t / t[-1]) + 8 * np.sin(2 * np.pi * 17 * t)
        ph = 2 * np.pi * np.cumsum(f_th) / SR
        voiced = np.tanh(2.4 * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)))
        rasp = _bandpass(self.rng.standard_normal(n), 210, 920) * 0.65
        self._add_stereo(frame * self.spf, _lowpass(voiced * 0.45 + rasp, 850) * env * amp, pan=pan)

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
