#!/usr/bin/env python3
"""EP001 P3-G V4 — S14 (2.50s) & S45-49 (14.50s) Audio Prototype (W05/T05 + Real Button #3).

Reuses FoleyTimeline & filters from creative/stage_onescene_demo/engine/foley_synth.py
without modifying core engine files. Outputs separated 48kHz stereo WAV stems + masters.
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
BASE_DIR = Path(__file__).resolve().parent


def write_stem(tl: FoleyTimeline, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    peak = float(np.max(np.abs(tl.buf)))
    data = tl.buf.copy()
    if peak > 0.92:
        data *= 0.92 / peak
    pcm = np.clip(data * 32767.0, -32768, 32767).astype(np.int16)
    wavfile.write(str(path), SR, pcm)


def synth_shirt_pull(rng: np.random.Generator, dur: float = 0.28, amp: float = 0.24) -> np.ndarray:
    """Crisp cotton/poly collared shirt fabric tension & light rustle (W05/T05)."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 0.7
    crisp = _bandpass(rng.standard_normal(n), 1100, 4200) * env * amp * 0.7
    body = _bandpass(rng.standard_normal(n), 380, 1100) * env * amp * 0.45
    return crisp + body


def synth_button_click(rng: np.random.Generator) -> np.ndarray:
    """Single crisp plastic-clip-on-real-shirt-button click (F2940, button #3)."""
    dur = 0.055
    n = int(SR * dur)
    t = np.arange(n) / SR
    # Sharp resonant click (hard resin button + plastic lanyard clip)
    click1 = np.sin(2 * np.pi * 3450.0 * t) * np.exp(-t * 140.0) * 0.65
    click2 = np.sin(2 * np.pi * 5900.0 * t) * np.exp(-t * 210.0) * 0.42
    transient = _highpass(rng.standard_normal(n), 2200) * np.exp(-t * 180.0) * 0.55
    return click1 + click2 + transient


def synth_lanyard_tap(rng: np.random.Generator) -> np.ndarray:
    """Single soft lanyard card tap against fabric in S46."""
    dur = 0.09
    n = int(SR * dur)
    t = np.arange(n) / SR
    tap = np.sin(2 * np.pi * 680.0 * t * np.exp(-t * 18.0)) * np.exp(-t * 55.0) * 0.48
    card = _bandpass(rng.standard_normal(n), 1400, 3800) * np.exp(-t * 75.0) * 0.35
    return tap + card


def synth_crack_cut(rng: np.random.Generator) -> np.ndarray:
    """Sharp S11-style phone-clip cut crack at F3024."""
    dur = 0.07
    n = int(SR * dur)
    t = np.arange(n) / SR
    snap = _bandpass(rng.standard_normal(n), 1800, 6200) * np.exp(-t * 110.0) * 0.72
    thump = np.sin(2 * np.pi * 190.0 * t) * np.exp(-t * 70.0) * 0.45
    return snap + thump


def build_s14() -> dict:
    """S14: F708-767 (60f = 2.50s). Gasp F740 + muffled clip when finger covers lens F744."""
    total_f = 60
    f0 = 708
    rng = np.random.default_rng(2026014)
    stems_dir = BASE_DIR / "stems_s14"

    # Stem 1: Phone-clip station ambience (muffled low-pass after F744 -> local f36)
    s_amb = FoleyTimeline(total_f, FPS, seed=141)
    n_tot = int(total_f * SR / FPS)
    cut_s = int((744 - f0) * SR / FPS)
    raw_bed = _bandpass(rng.standard_normal(n_tot), 220, 2800) * 0.14
    muffled = _lowpass(raw_bed, 420) * 0.45
    amb = np.concatenate([raw_bed[:cut_s], muffled[cut_s:]])
    s_amb._add_stereo(0, amb, pan=0.0)

    # Stem 2: Sharp breath gasp (F740-745) + finger-cover low thump at F744
    s_fx = FoleyTimeline(total_f, FPS, seed=142)
    n_gasp = int(0.22 * SR)
    tg = np.arange(n_gasp) / SR
    gasp = _bandpass(rng.standard_normal(n_gasp), 950, 3200) * np.sin(np.pi * tg / 0.22) ** 0.8 * 0.36
    s_fx._add_stereo(int((740 - f0) * SR / FPS), gasp, pan=0.0)

    n_cov = int(0.14 * SR)
    tc = np.arange(n_cov) / SR
    cov = np.sin(2 * np.pi * 75.0 * tc * np.exp(-tc * 12.0)) * np.exp(-tc * 28.0) * 0.55
    s_fx._add_stereo(int((744 - f0) * SR / FPS), cov, pan=0.08)

    write_stem(s_amb, stems_dir / "stem_01_amb_clip_muffle.wav")
    write_stem(s_fx, stems_dir / "stem_02_sfx_gasp_cover.wav")

    master_tl = FoleyTimeline(total_f, FPS, seed=149)
    master_tl.buf += s_amb.buf + s_fx.buf
    master_wav = BASE_DIR / "S14_foley_amb_master.wav"
    master_tl.master(master_wav, target_i=-14.0, target_tp=-1.0, target_lra=11.0)
    return {
        "shot": "S14",
        "global_range": "[708, 768)",
        "frames": total_f,
        "duration_sec": total_f / FPS,
        "master_wav": master_wav.name,
        "loudness": measure_loudness(master_wav),
    }


def build_s45_49() -> dict:
    """S45-49: F2892-3239 (348f = 14.50s). New shirt F2926, real button #3 click F2940, hard silence F3239."""
    total_f = 348
    f0 = 2892
    rng = np.random.default_rng(2026459)
    stems_dir = BASE_DIR / "stems_s45_49"

    def lf(gf: float) -> int:
        return int((gf - f0) * SR / FPS)

    # Stem 1: Rain & Tense Atmosphere Bed (drops in S46, hard-cut at F3239)
    s_amb = FoleyTimeline(total_f, FPS, seed=451)
    # S45 rain (F2892..2952 -> local 0..60)
    s_amb.add_rain_bed(0, 60, amp=0.11)
    # S46 reduced rain (F2952..3024 -> local 60..132)
    s_amb.add_rain_bed(60, 132, amp=0.03)
    # S47 phone clip hum (F3024..3072 -> local 132..180)
    n47 = int(48 * SR / FPS)
    hum47 = _bandpass(rng.standard_normal(n47), 240, 1400) * 0.06
    s_amb._add_stereo(lf(3024), hum47, pan=0.0)
    # S48-S49 dolly-zoom low tension bed (F3072..3239 -> local 180..347), pocket quieter at F3120-3131
    s_amb.add_dolly_riser(180, 347, amp=0.12)
    # Guarantee silence on F3239 (local 347..348)
    s_amb.buf[lf(3239):] = 0.0

    # Stem 2: New Shirt Fabric Foley (S45 F2926 pull + subtle chin/collar rustle S48 F3132)
    s_cloth = FoleyTimeline(total_f, FPS, seed=452)
    s_cloth._add_stereo(lf(2926), synth_shirt_pull(rng, 0.30, 0.28), pan=0.06)
    s_cloth._add_stereo(lf(3132), synth_shirt_pull(rng, 0.22, 0.10), pan=0.02)

    # Stem 3: Real Button #3 Click (F2940), S46 Lanyard Tap (F2962), S47 Cut Crack (F3024)
    s_props = FoleyTimeline(total_f, FPS, seed=453)
    s_props._add_stereo(lf(2940), synth_button_click(rng), pan=0.05)
    s_props._add_stereo(lf(2962), synth_lanyard_tap(rng), pan=0.04)
    s_props._add_stereo(lf(3024), synth_crack_cut(rng), pan=0.0)

    write_stem(s_amb, stems_dir / "stem_01_amb_rain_tension.wav")
    write_stem(s_cloth, stems_dir / "stem_02_foley_w05_shirt.wav")
    write_stem(s_props, stems_dir / "stem_03_sfx_button3_lanyard_cut.wav")

    master_tl = FoleyTimeline(total_f, FPS, seed=459)
    master_tl.buf += s_amb.buf + s_cloth.buf + s_props.buf
    master_tl.buf[lf(3239):] = 0.0
    master_wav = BASE_DIR / "S45_49_foley_amb_master.wav"
    master_tl.master(master_wav, target_i=-14.0, target_tp=-1.0, target_lra=11.0)

    # Post-normalize hard silence enforcement on F3239 (final black frame)
    sr_out, pcm = wavfile.read(str(master_wav))
    cut_black = int((3239 - f0) * sr_out / FPS)
    pcm[cut_black:] = 0
    wavfile.write(str(master_wav), sr_out, pcm)

    return {
        "shot": "S45-49",
        "global_range": "[2892, 3240)",
        "frames": total_f,
        "duration_sec": total_f / FPS,
        "master_wav": master_wav.name,
        "f3239_max_abs_sample": int(np.max(np.abs(pcm[cut_black:]))),
        "loudness": measure_loudness(master_wav),
    }


def main() -> None:
    report = {
        "s14": build_s14(),
        "s45_49": build_s45_49(),
    }
    (BASE_DIR / "S14_S45_49_audio_metrics.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
