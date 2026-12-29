#!/usr/bin/env python3
"""EP001 P3-G V4 — S19-21 (F1032-1223, 192f = 8.00s @ 24fps) Audio Prototype.

Reuses FoleyTimeline & filters from creative/stage_onescene_demo/engine/foley_synth.py
without modifying core engine files. Outputs separated 48kHz stereo WAV stems + master.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "creative/stage_onescene_demo/engine"))

from foley_synth import (  # noqa: E402
    SR,
    FoleyTimeline,
    _bandpass,
    _highpass,
    _lowpass,
    measure_loudness,
)

FPS = 24
F0_GLOBAL = 1032
TOTAL_FRAMES = 192  # F1032..F1223 (8.00s)
OUT_DIR = Path(__file__).resolve().parent / "stems"


def lf(global_frame: float) -> float:
    return global_frame - F0_GLOBAL


def write_stem(tl: FoleyTimeline, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(tl.buf)))
    data = tl.buf.copy()
    if peak > 0.92:
        data *= 0.92 / peak
    pcm = np.clip(data * 32767.0, -32768, 32767).astype(np.int16)
    wavfile.write(str(path), SR, pcm)


def synth_step(rng: np.random.Generator, material: str = "concrete", weight: float = 1.0) -> np.ndarray:
    """Short rubber-sole footstep tailored to material (concrete, landing, train_floor)."""
    dur = 0.085 if material != "heel_plant" else 0.14
    n = int(SR * dur)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    if material == "concrete":
        body = np.sin(2 * np.pi * 115.0 * t * np.exp(-t * 18.0)) * np.exp(-t * 48.0) * 0.55
        grit = _bandpass(noise, 700, 3200) * np.exp(-t * 52.0) * 0.45
        sig = body + grit
    elif material == "landing":
        body = np.sin(2 * np.pi * 98.0 * t * np.exp(-t * 14.0)) * np.exp(-t * 42.0) * 0.65
        grit = _bandpass(noise, 550, 2600) * np.exp(-t * 46.0) * 0.42
        sig = body + grit
    elif material == "heel_plant":
        # Heavy heel strike + brief rubber-on-tile brake squeak
        thud = np.sin(2 * np.pi * 88.0 * t * np.exp(-t * 12.0)) * np.exp(-t * 28.0) * 0.85
        scrape = _bandpass(noise, 900, 3800) * np.exp(-t * 22.0) * 0.55
        squeak = np.sin(2 * np.pi * (1650.0 - 380.0 * t) * t) * np.exp(-t * 34.0) * 0.14
        sig = thud + scrape + squeak
    else:  # train_floor (vinyl/metal deck)
        body = np.sin(2 * np.pi * 135.0 * t * np.exp(-t * 20.0)) * np.exp(-t * 58.0) * 0.48
        tap = _bandpass(noise, 1100, 4200) * np.exp(-t * 65.0) * 0.35
        sig = body + tap
    return sig * weight


def synth_scuff(rng: np.random.Generator, dur: float = 0.16) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 0.8
    grit = _bandpass(rng.standard_normal(n), 1200, 4800) * env * 0.42
    rub = _bandpass(rng.standard_normal(n), 320, 950) * env * 0.28
    return grit + rub


def synth_camera_bump(rng: np.random.Generator, dur: float = 0.18) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * 62.0 * t * np.exp(-t * 10.0)) * np.exp(-t * 24.0) * 0.72
    body = _lowpass(rng.standard_normal(n), 280) * np.exp(-t * 28.0) * 0.45
    return thump + body


def synth_cloth(rng: np.random.Generator, dur: float = 0.22, amp: float = 0.16) -> np.ndarray:
    n = int(SR * dur)
    t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0))
    return _bandpass(rng.standard_normal(n), 450, 2200) * env * amp


def synth_train_door(rng: np.random.Generator) -> np.ndarray:
    """S21 door close: F1202 slide start -> F1211 halfway -> F1221 shut thud (22 frames = 0.917s)."""
    dur = 22.0 / FPS
    n = int(SR * dur)
    t = np.arange(n) / SR
    sig = np.zeros(n, dtype=np.float64)

    # Short soft BTS chime at start (0.00-0.22s)
    chime_n = int(SR * 0.22)
    tc = np.arange(chime_n) / SR
    chime = (
        np.sin(2 * np.pi * 880.0 * tc) * np.exp(-tc * 11.0) * 0.14
        + np.sin(2 * np.pi * 660.0 * np.maximum(tc - 0.08, 0.0))
        * (tc >= 0.08)
        * np.exp(-np.maximum(tc - 0.08, 0.0) * 12.0)
        * 0.12
    )
    sig[:chime_n] += chime

    # Pneumatic slide hiss from F1202 (0.0s) to F1221 (19/24 = 0.792s)
    slide_end = int(SR * (19.0 / FPS))
    ts = np.arange(slide_end) / SR
    slide_env = np.sin(np.pi * np.clip(ts / (19.0 / FPS), 0.0, 1.0)) ** 0.6
    slide = _bandpass(rng.standard_normal(slide_end), 380, 1800) * slide_env * 0.22
    motor = np.sin(2 * np.pi * 165.0 * ts) * slide_env * 0.05
    sig[:slide_end] += slide + motor

    # Door shut thud at F1221 (19/24 = 0.792s), tail ends cleanly before F1224
    thud_start = slide_end
    thud_n = n - thud_start
    tt = np.arange(thud_n) / SR
    thud = np.sin(2 * np.pi * 78.0 * tt * np.exp(-tt * 14.0)) * np.exp(-tt * 28.0) * 0.68
    latch = _bandpass(rng.standard_normal(thud_n), 900, 3200) * np.exp(-tt * 45.0) * 0.34
    sig[thud_start:] += thud + latch
    return sig


def build() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261229)

    # Stem 1: Station & Crowd Ambience (S19-S20: F1032..1163 -> local f0..132)
    s_amb = FoleyTimeline(TOTAL_FRAMES, FPS, seed=101)
    s_amb.add_rain_bed(0, 132, amp=0.07)
    s_amb.add_wind_bed(0, 132, amp=0.05)
    # Diffuse crowd murmur/movement bed (bandpassed low-mid, NO solo footstep spikes)
    n_amb = int(132 * SR / FPS)
    crowd_raw = rng.standard_normal(n_amb)
    crowd_bed = _bandpass(crowd_raw, 180, 920) * 0.11
    # Gentle duck around heel plant F1125..F1138 (local f93..106)
    t_f = np.linspace(0, 132, n_amb)
    duck = np.ones(n_amb)
    duck[(t_f >= 91) & (t_f <= 108)] = 0.55
    s_amb._add_stereo(0, crowd_bed * duck, pan=0.08)

    # Stem 2: G03 Solo Footsteps (strictly locked to G03.csv @ 6dbbac8 & e14e363)
    s_steps = FoleyTimeline(TOTAL_FRAMES, FPS, seed=202)
    step_events = [
        # S19 descent (POV left rail -> slight left pan)
        (1040, "concrete", -0.28, 0.38),
        (1055, "concrete", -0.22, 0.40),
        (1070, "concrete", -0.18, 0.42),
        (1084, "concrete", -0.12, 0.44),
        (1097, "concrete", -0.10, 0.45),
        # S20 last stairs + landing + heel plant brake + pivot + return
        (1106, "concrete", -0.05, 0.48),
        (1114, "landing", 0.00, 0.50),
        (1120, "landing", 0.05, 0.52),
        (1125, "heel_plant", 0.08, 0.82),  # F1125 heel plant brake; silent F1126..1138
        (1139, "landing", 0.14, 0.52),     # pivot catch
        (1146, "landing", 0.18, 0.46),
        (1153, "concrete", 0.22, 0.44),
        (1160, "concrete", 0.25, 0.42),
        # S21 cut F1164 -> boarding train floor (right-to-center pan)
        (1176, "train_floor", 0.28, 0.46),
        (1190, "train_floor", 0.12, 0.44),
        (1200, "train_floor", 0.00, 0.40),  # stop at F1200; no steps F1201..1223
    ]
    for gf, mat, pan, wt in step_events:
        start = int(lf(gf) * SR / FPS)
        s_steps._add_stereo(start, synth_step(rng, mat, wt), pan=pan)

    # Stem 3: Shoe Scuff (F1080-1084) + Camera Tilt Bump (F1084)
    s_scuff = FoleyTimeline(TOTAL_FRAMES, FPS, seed=303)
    s_scuff._add_stereo(int(lf(1080) * SR / FPS), synth_scuff(rng, 4.0 / FPS), pan=-0.15)
    s_scuff._add_stereo(int(lf(1084) * SR / FPS), synth_camera_bump(rng, 0.18), pan=-0.05)

    # Stem 4: Cloth & Movement Rustle (G03)
    s_cloth = FoleyTimeline(TOTAL_FRAMES, FPS, seed=404)
    for gf, dur, pan, amp in [
        (1055, 0.22, -0.20, 0.10),
        (1084, 0.24, -0.10, 0.14),
        (1125, 0.30, 0.08, 0.20),   # brake + hand touch arm
        (1139, 0.28, 0.16, 0.16),   # pivot turn
        (1176, 0.24, 0.22, 0.13),   # step into train
        (1204, 0.32, 0.00, 0.12),   # turn in place F1201-1223
    ]:
        s_cloth._add_stereo(int(lf(gf) * SR / FPS), synth_cloth(rng, dur, amp), pan=pan)

    # Stem 5: S21 Train Cabin Ambience + Door Close (F1164..1223 -> local f132..192)
    s_train = FoleyTimeline(TOTAL_FRAMES, FPS, seed=505)
    n_tr = int(60 * SR / FPS)
    t_tr = np.arange(n_tr) / SR
    ac_hum = (
        np.sin(2 * np.pi * 96.0 * t_tr) * 0.055
        + np.sin(2 * np.pi * 192.0 * t_tr) * 0.025
        + _bandpass(rng.standard_normal(n_tr), 140, 620) * 0.045
    )
    # Soft fade-in 2f at cut F1164
    fade = np.minimum(1.0, np.arange(n_tr) / int(SR * 2 / FPS))
    s_train._add_stereo(int(lf(1164) * SR / FPS), ac_hum * fade, pan=0.0)
    s_train._add_stereo(int(lf(1202) * SR / FPS), synth_train_door(rng), pan=0.22)

    stems = {
        "stem_01_amb_station_crowd.wav": s_amb,
        "stem_02_foley_g03_steps.wav": s_steps,
        "stem_03_sfx_scuff_bump.wav": s_scuff,
        "stem_04_foley_cloth.wav": s_cloth,
        "stem_05_amb_train_door.wav": s_train,
    }
    for name, tl in stems.items():
        write_stem(tl, OUT_DIR / name)

    # Combine into Master Foley/AMB 8s WAV and loudness-normalize via FoleyTimeline.master()
    master_tl = FoleyTimeline(TOTAL_FRAMES, FPS, seed=999)
    for tl in stems.values():
        master_tl.buf += tl.buf
    master_wav = Path(__file__).resolve().parent / "S19_21_foley_amb_master.wav"
    master_tl.master(master_wav, target_i=-14.0, target_tp=-1.0, target_lra=11.0)
    metrics = measure_loudness(master_wav)
    report = {
        "duration_sec": TOTAL_FRAMES / FPS,
        "frames": TOTAL_FRAMES,
        "fps": FPS,
        "global_range": "[1032, 1224)",
        "sample_rate_hz": SR,
        "channels": 2,
        "master_wav": str(master_wav.name),
        "stems": list(stems.keys()),
        "loudness": metrics,
    }
    (Path(__file__).resolve().parent / "S19_21_audio_metrics.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    build()
