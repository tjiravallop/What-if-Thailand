#!/usr/bin/env python3
"""Universal Environment Audio Phase 1 — Acoustic Space, Distance, Obstruction & Ambient Crossfade Processor.

Applies 8 environment presets from ENVIRONMENT_PRESETS.json to any mono Foley/SFX cue
and renders continuous multi-segment ambient beds with equal-power crossfades.

internalOnly = True; commercial_license_approved = False; Prototype DSP only; zero paid APIs.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy.signal import butter, filtfilt

SR = 48000
PRESETS_PATH = Path(__file__).resolve().parent / "ENVIRONMENT_PRESETS.json"


def load_presets() -> dict[str, dict[str, Any]]:
    return json.loads(PRESETS_PATH.read_text(encoding="utf-8"))["presets"]


def _bp(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    nyq = SR / 2.0
    lo_n = max(0.001, min(0.95, lo / nyq))
    hi_n = max(lo_n + 0.01, min(0.98, hi / nyq))
    b, a = butter(2, [lo_n, hi_n], btype="band")
    return filtfilt(b, a, x)


def _lp(x: np.ndarray, cutoff: float) -> np.ndarray:
    nyq = SR / 2.0
    c = max(0.01, min(0.98, cutoff / nyq))
    b, a = butter(2, c, btype="low")
    return filtfilt(b, a, x)


def apply_environment(
    mono_sig: np.ndarray,
    preset_id: str,
    distance_m: float = 1.5,
    obstruction: float = 0.0,
    pan: float = 0.0,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Process a mono cue with distance attenuation, obstruction LPF, early reflections, RT60 tail, and stereo pan."""
    presets = load_presets()
    if preset_id not in presets:
        raise ValueError(f"Unknown environment preset: {preset_id}")
    cfg = presets[preset_id]
    rng = rng or np.random.default_rng(1001)

    dist = max(0.25, float(distance_m))
    obs = float(np.clip(obstruction, 0.0, 1.0))

    # 1. Distance attenuation + air absorption LPF
    dist_gain = 1.0 / (1.0 + 0.32 * max(0.0, dist - 1.0))
    air_cut = max(1400.0, float(cfg["air_lpf_hz"]) - max(0.0, dist - 1.0) * 650.0)
    dry = _lp(mono_sig.astype(np.float64), air_cut) * dist_gain

    # 2. Obstruction / Occlusion (LPF + attenuation)
    if obs > 0.0:
        obs_cut = max(650.0, air_cut * (1.0 - 0.85 * obs))
        obs_gain = 10.0 ** (-10.0 * obs / 20.0)
        dry = _lp(dry, obs_cut) * obs_gain

    # 3. Early reflections + diffuse RT60 tail
    rt60 = float(cfg["rt60_sec"])
    wet_mix = float(cfg["wet_mix"]) * (1.0 + min(0.6, max(0.0, dist - 1.5) * 0.12))
    tail_samples = int(min(1.6, rt60 * 1.15) * SR)
    out_len = len(dry) + tail_samples
    dry_pad = np.zeros(out_len, dtype=np.float64)
    dry_pad[: len(dry)] = dry

    wet_l = np.zeros(out_len, dtype=np.float64)
    wet_r = np.zeros(out_len, dtype=np.float64)

    for idx, (d_ms, g) in enumerate(zip(cfg["early_delays_ms"], cfg["early_gains"])):
        d_s = int((d_ms / 1000.0) * SR)
        if d_s < out_len:
            n = min(len(dry), out_len - d_s)
            if idx % 2 == 0:
                wet_l[d_s : d_s + n] += dry[:n] * g
                wet_r[d_s : d_s + n] += dry[:n] * (g * 0.72)
            else:
                wet_r[d_s : d_s + n] += dry[:n] * g
                wet_l[d_s : d_s + n] += dry[:n] * (g * 0.72)

    # Simple diffuse exponential tail via decorrelated feedback comb taps
    if rt60 >= 0.25 and tail_samples > 0:
        ir_n = min(tail_samples, int(rt60 * SR))
        t_ir = np.arange(ir_n) / SR
        decay = np.exp(-6.91 * t_ir / max(0.15, rt60))
        ir_l = _lp(rng.standard_normal(ir_n) * decay, min(4200.0, air_cut)) * 0.18
        ir_r = _lp(rng.standard_normal(ir_n) * decay, min(4200.0, air_cut)) * 0.18
        conv_l = np.convolve(dry, ir_l)[:out_len]
        conv_r = np.convolve(dry, ir_r)[:out_len]
        wet_l[: len(conv_l)] += conv_l
        wet_r[: len(conv_r)] += conv_r

    # 4. Constant-power stereo pan for dry + blended wet
    ang = (np.clip(float(pan), -1.0, 1.0) + 1.0) * np.pi / 4.0
    stereo = np.zeros((out_len, 2), dtype=np.float64)
    stereo[:, 0] = dry_pad * np.cos(ang) + wet_l * wet_mix
    stereo[:, 1] = dry_pad * np.sin(ang) + wet_r * wet_mix
    return stereo


def _synth_ambient_bed(preset_id: str, n_samples: int, rng: np.random.Generator) -> np.ndarray:
    """Synthesize a smooth, spike-free stereo ambient bed for a preset."""
    cfg = load_presets()[preset_id]["ambient_profile"]
    amp = float(cfg["amp"])
    raw_l = rng.standard_normal(n_samples)
    raw_r = rng.standard_normal(n_samples)
    bed_l = _bp(raw_l, float(cfg["bp_lo"]), float(cfg["bp_hi"])) * amp
    bed_r = _bp(raw_r, float(cfg["bp_lo"]), float(cfg["bp_hi"])) * amp

    if "hum_hz" in cfg:
        t = np.arange(n_samples) / SR
        for i, hz in enumerate(cfg["hum_hz"]):
            hum = np.sin(2.0 * np.pi * float(hz) * t) * (amp * (0.55 if i == 0 else 0.25))
            bed_l += hum
            bed_r += hum

    return np.stack([bed_l, bed_r], axis=1)


def render_ambient_timeline(
    total_frames: int,
    segments: list[dict[str, Any]],
    fps: int = 24,
    crossfade_sec: float = 0.45,
    seed: int = 20261229,
) -> np.ndarray:
    """Render continuous ambient stereo timeline with equal-power crossfades between environments."""
    rng = np.random.default_rng(seed)
    n_total = int(round((total_frames / fps) * SR))
    out = np.zeros((n_total, 2), dtype=np.float64)
    xf_n = max(1, int(crossfade_sec * SR))

    for i, seg in enumerate(segments):
        s0 = max(0, int(round((int(seg["start_frame"]) / fps) * SR)))
        s1 = min(n_total, int(round((int(seg["end_frame"]) / fps) * SR)))
        # Extend slightly for equal-power crossfade overlap
        ext0 = max(0, s0 - (xf_n // 2 if i > 0 else 0))
        ext1 = min(n_total, s1 + (xf_n // 2 if i < len(segments) - 1 else 0))
        seg_len = ext1 - ext0
        if seg_len <= 0:
            continue

        bed = _synth_ambient_bed(seg["preset"], seg_len, rng)
        env = np.ones(seg_len, dtype=np.float64)
        if i > 0:
            fi = min(xf_n, seg_len)
            env[:fi] *= np.sin(0.5 * np.pi * np.linspace(0.0, 1.0, fi))
        if i < len(segments) - 1:
            fo = min(xf_n, seg_len)
            env[-fo:] *= np.cos(0.5 * np.pi * np.linspace(0.0, 1.0, fo))
        out[ext0:ext1] += bed * env[:, None]

    return out
