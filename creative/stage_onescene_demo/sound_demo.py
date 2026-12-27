"""Procedural synchronized Foley & soundscape for the 1-Scene 2.5D convenience store demo (v2).

48 kHz stereo, 336 frames (14.000s = 672,000 samples), deterministic seeded synthesis.
Normalizes output via studio's two-pass EBU R128 loudness helper to -14.0 LUFS / -1.0 dBTP.
"""
from pathlib import Path
import sys
import numpy as np
from scipy.io.wavfile import write as wav_write
from scipy.signal import butter, sosfilt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / '.agents/skills/wit-production/scripts'))
from sound import normalize_loudness  # noqa: E402

SR = 48000
FPS = 24
SPF = SR // FPS  # 2000 samples/frame
TOTAL_FRAMES = 336
N = TOTAL_FRAMES * SPF  # 672,000 samples = 14.000s


def _add_stereo(buf, start_sample, mono_sig, pan=0.0):
    """Mix mono signal into stereo buf with equal-power pan in [-1, +1]."""
    end = min(len(buf), start_sample + len(mono_sig))
    if start_sample >= len(buf) or end <= start_sample:
        return
    src = mono_sig[:end - start_sample]
    ang = (np.clip(pan, -1.0, 1.0) + 1.0) * (np.pi / 4.0)
    buf[start_sample:end, 0] += src * np.cos(ang)
    buf[start_sample:end, 1] += src * np.sin(ang)


def _add_panned(buf, start_sample, mono_sig, pan_curve):
    """Mix mono signal with per-sample pan array in [-1, +1]."""
    end = min(len(buf), start_sample + len(mono_sig))
    if start_sample >= len(buf) or end <= start_sample:
        return
    n = end - start_sample
    src = mono_sig[:n]
    ang = (np.clip(pan_curve[:n], -1.0, 1.0) + 1.0) * (np.pi / 4.0)
    buf[start_sample:end, 0] += src * np.cos(ang)
    buf[start_sample:end, 1] += src * np.sin(ang)


def _bandpass(sig, low, high, order=2):
    sos = butter(order, [low / (SR / 2), high / (SR / 2)], btype='bandpass', output='sos')
    return sosfilt(sos, sig)


def _lowpass(sig, cutoff, order=2):
    sos = butter(order, cutoff / (SR / 2), btype='lowpass', output='sos')
    return sosfilt(sos, sig)


def _highpass(sig, cutoff, order=2):
    sos = butter(order, cutoff / (SR / 2), btype='highpass', output='sos')
    return sosfilt(sos, sig)


def build_audio(dest_wav: Path):
    dest_wav = Path(dest_wav)
    dest_wav.parent.mkdir(parents=True, exist_ok=True)
    raw_wav = dest_wav.with_name(dest_wav.stem + '_raw.wav')
    rng = np.random.default_rng(42)
    mix = np.zeros((N, 2), dtype=np.float64)

    # 1. Soft indoor AC / beverage cooler hum bed (f000..220), cuts dead on blackout
    hum_len = 220 * SPF
    t_h = np.arange(hum_len) / SR
    hum_tone = (
        0.020 * np.sin(2 * np.pi * 50.0 * t_h)
        + 0.011 * np.sin(2 * np.pi * 100.0 * t_h)
        + 0.004 * np.sin(2 * np.pi * 150.0 * t_h)
    )
    hum_air = _bandpass(rng.standard_normal(hum_len), 180, 750) * 0.010
    hum = hum_tone + hum_air
    fade_in = int(0.15 * SR)
    hum[:fade_in] *= np.linspace(0, 1, fade_in)
    hum[-400:] *= np.linspace(1, 0, 400)
    mix[:hum_len, 0] += hum
    mix[:hum_len, 1] += hum

    # 2. f006: Thai convenience-store dual-bell door chime ("ติ๊ง-ต่อง" E5 -> C5)
    def bell_note(freq, dur, amp):
        t = np.arange(int(dur * SR)) / SR
        env = (1 - np.exp(-t * 280)) * np.exp(-t * 4.4)
        return amp * env * (
            np.sin(2 * np.pi * freq * t)
            + 0.32 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-t * 3.0)
            + 0.12 * np.sin(2 * np.pi * freq * 3.01 * t) * np.exp(-t * 6.0)
        )
    _add_stereo(mix, 6 * SPF, bell_note(659.25, 0.72, 0.24), pan=-0.12)  # E5
    _add_stereo(mix, 6 * SPF + int(0.28 * SR), bell_note(523.25, 0.95, 0.26), pan=0.12)  # C5

    # 3. Whip-pan whooshes synced to f095, f135, f175, f217
    for f0, dur_f, pan0, pan1, amp in (
        (95, 11, -0.3, -0.7, 0.22),
        (135, 10, -0.5, 0.0, 0.20),
        (175, 12, -0.6, 0.7, 0.24),
        (217, 11, 0.65, 0.0, 0.23),
    ):
        n = dur_f * SPF
        t = np.linspace(0, 1, n)
        env = np.sin(np.pi * t) ** 1.7
        noise = rng.standard_normal(n)
        lo_band = _bandpass(noise, 180, 700)
        hi_band = _bandpass(noise, 900, 3200)
        whoosh = (lo_band * (1 - env * 0.45) + hi_band * env * 0.85) * env * amp * 2.4
        _add_panned(mix, f0 * SPF, whoosh, np.linspace(pan0, pan1, n))

    # 4. f102..134: Mechanical clock ticks accelerating during time-lapse spin
    t_tick_cur = 102 / FPS
    t_tick_end = 134 / FPS
    step_idx = 0
    while t_tick_cur <= t_tick_end:
        prog = (t_tick_cur - 102 / FPS) / max(1e-6, t_tick_end - 102 / FPS)
        dur = 0.032
        t = np.arange(int(dur * SR)) / SR
        freq = 2100 if step_idx % 2 == 0 else 1650
        click = (np.sin(2 * np.pi * freq * t) * 0.65 + rng.standard_normal(len(t)) * 0.35) * np.exp(-t * 170) * 0.14
        _add_stereo(mix, int(t_tick_cur * SR), click, pan=-0.35)
        t_tick_cur += float(np.interp(prog, [0, 0.5, 1], [0.14, 0.055, 0.12]))
        step_idx += 1

    # 5. f142: Urgent Breaking News alert chime (3-beat broadcast tone)
    for idx, freq in enumerate((880.0, 1174.66, 880.0)):
        n = int(0.16 * SR)
        t = np.arange(n) / SR
        env = (1 - np.exp(-t * 450)) * np.exp(-t * 9.5)
        tone = 0.17 * env * (np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(2 * np.pi * freq * 2 * t))
        _add_stereo(mix, 142 * SPF + idx * int(0.14 * SR), tone, pan=-0.18)

    # 6. Passing car Doppler whooshes (Car 1: f194..214 L->R, Car 2: f238..258 R->L)
    for f0, dur_f, p0, p1, amp in ((194, 22, -0.9, 0.9, 0.28), (238, 22, 0.9, -0.9, 0.34)):
        n = dur_f * SPF
        t = np.linspace(0, 1, n)
        env = np.sin(np.pi * t) ** 1.4
        noise = rng.standard_normal(n)
        rumble = _lowpass(noise, 260) * 2.1
        tire = _bandpass(noise, 320, 1200) * 1.4
        doppler_freq = np.interp(t, [0, 0.48, 0.52, 1], [118, 112, 82, 74])
        engine = np.sin(2 * np.pi * np.cumsum(doppler_freq) / SR) * 0.22
        car = (rumble + tire + engine) * env * amp
        _add_panned(mix, f0 * SPF, car, np.linspace(p0, p1, n))

    # 7. f220..229: Fluorescent tube buzz/crackle + breaker THUD + power-down pitch drop
    blk_len = 10 * SPF
    tb = np.arange(blk_len) / SR
    flicker_gate = np.zeros(blk_len)
    for ff, amp_f in ((220, 0.1), (221, 0.05), (222, 1.0), (223, 0.95), (224, 0.08), (225, 0.05), (226, 0.85), (227, 0.0)):
        s0 = (ff - 220) * SPF
        flicker_gate[s0:s0 + SPF] = amp_f
    buzz = (np.sin(2 * np.pi * 100 * tb) + 0.5 * np.sin(2 * np.pi * 300 * tb) + 0.3 * _highpass(rng.standard_normal(blk_len), 2400))
    _add_stereo(mix, 220 * SPF, buzz * flicker_gate * 0.18, pan=0.0)

    # Heavy breaker THUD at f228
    thud_n = int(0.32 * SR)
    tt = np.arange(thud_n) / SR
    thud = (np.sin(2 * np.pi * (88 * np.exp(-tt * 9.0) + 34) * tt) * np.exp(-tt * 14) * 0.58
            + _highpass(rng.standard_normal(thud_n), 1500) * np.exp(-tt * 75) * 0.25)
    _add_stereo(mix, 228 * SPF, thud, pan=0.0)

    # Electrical power-down sweep (f226..230)
    dn_n = int(0.18 * SR)
    td = np.arange(dn_n) / SR
    f_sweep = 420 * np.exp(-td * 16) + 36
    pdown = np.sin(2 * np.pi * np.cumsum(f_sweep) / SR) * np.exp(-td * 12) * 0.18
    _add_stereo(mix, 226 * SPF, pdown, pan=0.0)

    # Eerie dead-air silence (~120ms = f229..231.9) before dark drone starts at f232
    mix[229 * SPF:232 * SPF, :] *= 0.02

    # 8. f232..335: Dark sub-bass tension drone + pulsing emergency hum + faint distant siren
    dr_start = 232 * SPF
    dr_len = N - dr_start
    tdr = np.arange(dr_len) / SR
    fade_dr = np.minimum(1.0, tdr / 0.65)
    fade_out = np.minimum(1.0, (tdr[-1] - tdr) / 0.25)
    pulse = 0.72 + 0.28 * np.sin(2 * np.pi * (0.25 * FPS / (2 * np.pi)) * tdr)
    drone = (
        0.22 * np.sin(2 * np.pi * 41.2 * tdr)
        + 0.10 * np.sin(2 * np.pi * 61.7 * tdr)
        + 0.05 * np.sin(2 * np.pi * 123.4 * tdr) * pulse
    ) * fade_dr * fade_out
    # Faint distant siren wafting through night glass
    siren_f = 680 + 170 * np.sin(2 * np.pi * 0.68 * tdr)
    siren = np.sin(2 * np.pi * np.cumsum(siren_f) / SR) * 0.014 * np.clip((tdr - 0.8) / 1.5, 0, 1) * fade_out
    _add_stereo(mix, dr_start, drone, pan=0.0)
    _add_stereo(mix, dr_start, siren, pan=0.45)

    # 9. f292: Heavy glass slam THUD + low filtered zombie growl synced to lunge!
    slam_n = int(0.45 * SR)
    ts = np.arange(slam_n) / SR
    glass_thud = (
        0.72 * np.sin(2 * np.pi * (115 * np.exp(-ts * 12) + 36) * ts) * np.exp(-ts * 11)
        + 0.34 * _bandpass(rng.standard_normal(slam_n), 900, 4200) * np.exp(-ts * 32)
        + 0.22 * np.sin(2 * np.pi * 1820 * ts) * np.exp(-ts * 24)
    )
    _add_stereo(mix, 292 * SPF, glass_thud, pan=0.04)

    # Low filtered zombie growl texture (f293..318)
    gr_n = int(1.05 * SR)
    tg = np.arange(gr_n) / SR
    g_env = np.clip(tg / 0.08, 0, 1) * np.exp(-tg * 2.1)
    throat_f = 92 - 22 * (tg / tg[-1]) + 7 * np.sin(2 * np.pi * 19 * tg)
    ph = 2 * np.pi * np.cumsum(throat_f) / SR
    growl_src = np.tanh(2.4 * (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph)))
    rasp = _bandpass(rng.standard_normal(gr_n), 220, 950) * 0.65
    growl = _lowpass(growl_src * 0.45 + rasp, 880) * g_env * 0.42
    _add_stereo(mix, 293 * SPF, growl, pan=0.04)

    # Soft peak safety before loudnorm
    peak = float(np.max(np.abs(mix)))
    if peak > 0.95:
        mix *= 0.95 / peak
    pcm = np.clip(mix * 32767.0, -32768, 32767).astype('<i2')
    wav_write(str(raw_wav), SR, pcm)

    normalize_loudness(raw_wav, dest_wav, target_i=-14.0, target_tp=-1.0)
    raw_wav.unlink(missing_ok=True)
    return dest_wav


if __name__ == '__main__':
    out = Path(__file__).resolve().parent / 'output' / 'mart_v2_audio.wav'
    build_audio(out)
    print(f'wrote {out}')
