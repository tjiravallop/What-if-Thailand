#!/usr/bin/env python3
"""Build 4 key category preview WAVs for the Universal Audio Library.

Uses pure NumPy/SciPy DSP + FFmpeg loudnorm (same algorithm as sound.py / foley_synth.py)
without modifying core engine or episode files and without calling paid APIs.
"""
from __future__ import annotations

import json
import subprocess as sp
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, filtfilt

SR = 48000
OUT_DIR = Path(__file__).resolve().parent / "previews"


def _bp(x, lo, hi):
    b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], btype="band")
    return filtfilt(b, a, x)


def _lp(x, cut):
    b, a = butter(2, cut / (SR / 2), btype="low")
    return filtfilt(b, a, x)


def _hp(x, cut):
    b, a = butter(2, cut / (SR / 2), btype="high")
    return filtfilt(b, a, x)


def place(buf: np.ndarray, t_sec: float, mono: np.ndarray, pan: float = 0.0) -> None:
    s0 = int(t_sec * SR)
    n = min(len(mono), len(buf) - s0)
    if n <= 0:
        return
    ang = (np.clip(pan, -1.0, 1.0) + 1.0) * np.pi / 4.0
    buf[s0 : s0 + n, 0] += mono[:n] * np.cos(ang)
    buf[s0 : s0 + n, 1] += mono[:n] * np.sin(ang)


def save_normalized(buf: np.ndarray, dest: Path) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    raw = dest.with_suffix(".raw.wav")
    peak = float(np.max(np.abs(buf)))
    data = buf * (0.9 / peak) if peak > 0.9 else buf
    wavfile.write(str(raw), SR, np.clip(data * 32767.0, -32768, 32767).astype(np.int16))
    sp.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", str(raw),
            "-af", "loudnorm=I=-14:TP=-1.0:LRA=11",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(dest),
        ],
        check=True,
    )
    raw.unlink(missing_ok=True)
    p = sp.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration,size", "-of", "json", str(dest)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(p.stdout)["format"]
    return {"file": dest.name, "duration_sec": round(float(info["duration"]), 2), "size_bytes": int(info["size"])}


def main() -> None:
    rng = np.random.default_rng(20261229)
    manifest = []

    # Preview 1: Footsteps across surfaces (4.0s)
    b1 = np.zeros((int(4.0 * SR), 2))
    for i, (t0, f_body, lo, hi, wt) in enumerate([
        (0.2, 115, 700, 3200, 0.5),   # concrete
        (0.9, 98, 550, 2600, 0.55),   # landing
        (1.6, 88, 900, 3800, 0.85),   # heel plant brake
        (2.4, 135, 1100, 4200, 0.45), # train floor
        (3.1, 105, 800, 3500, 0.5),   # street
    ]):
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        sig = (np.sin(2 * np.pi * f_body * t * np.exp(-t * 15)) * np.exp(-t * 36) * 0.6
               + _bp(rng.standard_normal(n), lo, hi) * np.exp(-t * 40) * 0.45) * wt
        place(b1, t0, sig, pan=-0.3 + 0.15 * i)
    manifest.append(save_normalized(b1, OUT_DIR / "prev_01_footsteps_surfaces.wav"))

    # Preview 2: Foley cloth & props (4.0s)
    b2 = np.zeros((int(4.0 * SR), 2))
    # Shirt pull
    n = int(0.30 * SR); t = np.arange(n) / SR
    place(b2, 0.2, _bp(rng.standard_normal(n), 1100, 4200) * np.sin(np.pi * t / 0.30) * 0.35, 0.0)
    # Real button click
    n = int(0.055 * SR); t = np.arange(n) / SR
    click = np.sin(2 * np.pi * 3450 * t) * np.exp(-t * 140) * 0.65 + _hp(rng.standard_normal(n), 2200) * np.exp(-t * 180) * 0.5
    place(b2, 1.0, click, 0.05)
    # Lanyard tap
    n = int(0.09 * SR); t = np.arange(n) / SR
    place(b2, 1.8, np.sin(2 * np.pi * 680 * t) * np.exp(-t * 55) * 0.5, 0.0)
    # Cut crack
    n = int(0.07 * SR); t = np.arange(n) / SR
    place(b2, 2.7, _bp(rng.standard_normal(n), 1800, 6200) * np.exp(-t * 110) * 0.7, 0.0)
    manifest.append(save_normalized(b2, OUT_DIR / "prev_02_foley_cloth_props.wav"))

    # Preview 3: Doors, Train & Ambience (4.5s)
    b3 = np.zeros((int(4.5 * SR), 2))
    n1 = int(2.0 * SR)
    place(b3, 0.0, _bp(rng.standard_normal(n1), 180, 920) * 0.14 + _lp(rng.standard_normal(n1), 2200) * 0.06, 0.0)
    n2 = int(2.5 * SR); t2 = np.arange(n2) / SR
    place(b3, 2.0, np.sin(2 * np.pi * 96 * t2) * 0.07 + _bp(rng.standard_normal(n2), 140, 620) * 0.05, 0.0)
    # Door chime + slide + thud
    nd = int(0.9 * SR); td = np.arange(nd) / SR
    door = np.sin(2 * np.pi * 880 * td) * np.exp(-td * 12) * 0.2 + _bp(rng.standard_normal(nd), 380, 1800) * np.sin(np.pi * td / 0.9) * 0.25
    place(b3, 3.3, door, 0.2)
    manifest.append(save_normalized(b3, OUT_DIR / "prev_03_doors_train_ambience.wav"))

    # Preview 4: Impact, Zombie & Horror + Censor Beep (4.5s)
    b4 = np.zeros((int(4.5 * SR), 2))
    n = int(0.18 * SR); t = np.arange(n) / SR
    place(b4, 0.2, np.sin(2 * np.pi * 62 * t * np.exp(-t * 10)) * np.exp(-t * 24) * 0.75, 0.0)
    # Zombie growl
    nz = int(1.1 * SR); tz = np.arange(nz) / SR
    growl = _bp(rng.standard_normal(nz), 90, 420) * np.sin(np.pi * tz / 1.1) * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * tz)) * 0.45
    place(b4, 1.0, growl, 0.0)
    # 1000 Hz 8-frame censor beep (0.333s)
    nb = int(0.333 * SR); tb = np.arange(nb) / SR
    place(b4, 3.2, np.sin(2 * np.pi * 1000 * tb) * 0.35, 0.0)
    manifest.append(save_normalized(b4, OUT_DIR / "prev_04_impact_zombie_horror.wav"))

    (OUT_DIR / "previews_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
