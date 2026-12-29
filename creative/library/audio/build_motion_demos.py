#!/usr/bin/env python3
"""Build 4 Motion Prototype Audio Demos (Walk, Run, Brake/Stop, Fall) using motion_audio_selector.py.

Demonstrates Foot Contact, Impact, Surface, Speed -> Sound ID resolution + Anti-Duplication Guard.
Prototype DSP only (commercial_license_approved=False); zero paid APIs.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from build_previews import SR, _bp, _lp, place, save_normalized
from motion_audio_selector import FPS, resolve_timeline

OUT_DIR = Path(__file__).resolve().parent / "previews"


def render_cue(rng: np.random.Generator, cue: dict) -> np.ndarray:
    sid = cue["sound_id"]
    p = cue["params"]
    art = p.get("articulation", "")
    if sid in ("FT_CONCRETE_STAIRS_RUBBER", "FT_LANDING_TILE_RUBBER", "FT_TRAIN_FLOOR_VINYL", "FT_STREET_RUN_ASPHALT"):
        f_map = {"concrete": (115, 700, 3200), "landing": (98, 550, 2600), "train_floor": (135, 1100, 4200), "asphalt": (108, 820, 3600)}
        fb, lo, hi = f_map.get(p.get("material", "concrete"), (115, 700, 3200))
        if art == "turn_pivot":
            dur = float(p.get("dur_s", 0.15))
            n = int(dur * SR)
            t = np.arange(n) / SR
            env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 0.75
            # Dry rubber-sole twist on floor surface (short dry friction + subtle sole weight, NO wet splash)
            dry_twist = _bp(rng.standard_normal(n), lo * 1.1, hi * 0.9) * env * 0.52
            sole_load = np.sin(2 * np.pi * (fb * 0.95) * t * np.exp(-t * 10)) * np.exp(-t * 28) * 0.34
            return (dry_twist + sole_load) * float(p.get("weight", 0.45))
        if art == "scuff":
            dur = float(p.get("dur_s", 0.14))
            n = int(dur * SR)
            t = np.arange(n) / SR
            env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 0.8
            return _bp(rng.standard_normal(n), lo * 1.2, hi) * env * float(p.get("weight", 0.42))
        n = int(0.095 * SR)
        t = np.arange(n) / SR
        sig = (np.sin(2 * np.pi * fb * t * np.exp(-t * 16)) * np.exp(-t * 44) * 0.60
               + _bp(rng.standard_normal(n), lo, hi) * np.exp(-t * 48) * 0.45)
        return sig * float(p.get("weight", 0.5))

    if sid == "FT_HEEL_PLANT_BRAKE":
        n = int(0.15 * SR)
        t = np.arange(n) / SR
        thud = np.sin(2 * np.pi * 88 * t * np.exp(-t * 12)) * np.exp(-t * 26) * 0.85
        scrape = _bp(rng.standard_normal(n), 900, 3800) * np.exp(-t * 20) * 0.55
        squeak = np.sin(2 * np.pi * (1650 - 380 * t) * t) * np.exp(-t * 32) * 0.14
        return (thud + scrape + squeak) * float(p.get("weight", 0.82))

    if sid == "FT_SHOE_SCUFF_WET_TILE":
        dur = float(p.get("dur_s", 0.16))
        n = int(dur * SR)
        t = np.arange(n) / SR
        env = np.sin(np.pi * np.clip(t / dur, 0.0, 1.0)) ** 0.8
        return _bp(rng.standard_normal(n), 1200, 4800) * env * 0.45

    if sid == "IMP_BODY_FALL_IMPACT":
        dur = float(p.get("dur_s", 0.26))
        n = int(dur * SR)
        t = np.arange(n) / SR
        palm_slap = _bp(rng.standard_normal(n), 320, 1800) * np.exp(-t * 36) * 0.65
        body_thud = np.sin(2 * np.pi * 68.0 * t * np.exp(-t * 10)) * np.exp(-t * 18) * 0.80
        settle = _lp(rng.standard_normal(n), 240) * np.exp(-t * 16) * 0.45
        return (palm_slap + body_thud + settle) * float(p.get("weight", 0.88))

    if sid == "IMP_CAMERA_BUMP":
        dur = float(p.get("dur_s", 0.22))
        n = int(dur * SR)
        t = np.arange(n) / SR
        thump = np.sin(2 * np.pi * float(p.get("freq_hz", 58.0)) * t * np.exp(-t * 9)) * np.exp(-t * 20) * 0.85
        body = _lp(rng.standard_normal(n), 260) * np.exp(-t * 22) * 0.55
        return (thump + body) * float(p.get("weight", 0.85))

    if sid == "FL_CLOTH_MOVEMENT_RUSTLE":
        dur = float(p.get("dur_s", 0.24))
        n = int(dur * SR)
        t = np.arange(n) / SR
        return _bp(rng.standard_normal(n), 450, 2200) * np.sin(np.pi * t / dur) * float(p.get("amp", 0.14))

    return np.zeros(int(0.05 * SR))


def build_demo(name: str, dur_s: float, events: list[dict], hold_windows=None, seed: int = 1) -> dict:
    rng = np.random.default_rng(seed)
    res = resolve_timeline(events, hold_windows=hold_windows)
    buf = np.zeros((int(dur_s * SR), 2))
    for cue in res["accepted"]:
        sig = render_cue(rng, cue)
        place(buf, cue["time_sec"], sig, pan=float(cue["params"].get("pan", 0.0)))
    info = save_normalized(buf, OUT_DIR / name)
    info["accepted_count"] = res["accepted_count"]
    info["rejected_count"] = res["rejected_count"]
    info["rejected_reasons"] = [r["reason"] for r in res["rejected"]]
    info["commercial_license_approved"] = False
    return info


def main() -> None:
    demos = [
        # 1. Walk (concrete stairs -> landing, includes intentional duplicate at f25 to verify guard)
        build_demo(
            "demo_01_walk_concrete.wav", 3.0,
            [
                {"frame": 6, "actor": "G03", "type": "foot_contact", "surface": "concrete_stairs", "speed_mps": 1.2, "pan": -0.2},
                {"frame": 18, "actor": "G03", "type": "foot_contact", "surface": "concrete_stairs", "speed_mps": 1.2, "pan": -0.1},
                {"frame": 25, "actor": "G03", "type": "foot_contact", "surface": "concrete_stairs", "speed_mps": 1.2, "pan": -0.05},
                {"frame": 26, "actor": "G03", "type": "foot_contact", "surface": "concrete_stairs", "speed_mps": 1.2, "pan": -0.05},  # dup blocked
                {"frame": 38, "actor": "G03", "type": "foot_contact", "surface": "landing_tile", "speed_mps": 1.2, "pan": 0.05},
                {"frame": 50, "actor": "G03", "type": "foot_contact", "surface": "landing_tile", "speed_mps": 1.2, "pan": 0.15},
            ],
            seed=11,
        ),
        # 2. Run (street asphalt, speed 3.4 m/s + cloth rustle)
        build_demo(
            "demo_02_run_asphalt.wav", 3.0,
            [
                {"frame": 4, "actor": "HERO", "type": "foot_contact", "surface": "street_asphalt", "speed_mps": 3.4, "pan": -0.25},
                {"frame": 12, "actor": "HERO", "type": "foot_contact", "surface": "street_asphalt", "speed_mps": 3.4, "pan": -0.15},
                {"frame": 12, "actor": "HERO", "type": "cloth", "pan": -0.15},
                {"frame": 20, "actor": "HERO", "type": "foot_contact", "surface": "street_asphalt", "speed_mps": 3.4, "pan": -0.05},
                {"frame": 28, "actor": "HERO", "type": "foot_contact", "surface": "street_asphalt", "speed_mps": 3.4, "pan": 0.05},
                {"frame": 36, "actor": "HERO", "type": "foot_contact", "surface": "street_asphalt", "speed_mps": 3.4, "pan": 0.15},
                {"frame": 44, "actor": "HERO", "type": "foot_contact", "surface": "street_asphalt", "speed_mps": 3.4, "pan": 0.25},
            ],
            seed=22,
        ),
        # 3. Brake / Stop (heel plant at f24 + hold window [25, 42) blocking accidental step at f30)
        build_demo(
            "demo_03_brake_stop.wav", 3.0,
            [
                {"frame": 6, "actor": "G03", "type": "foot_contact", "surface": "concrete_stairs", "speed_mps": 1.6, "pan": -0.1},
                {"frame": 16, "actor": "G03", "type": "foot_contact", "surface": "landing_tile", "speed_mps": 1.4, "pan": 0.0},
                {"frame": 24, "actor": "G03", "type": "brake_stop", "surface": "landing_tile", "speed_mps": 0.0, "pan": 0.05},
                {"frame": 24, "actor": "G03", "type": "cloth", "pan": 0.05},
                {"frame": 30, "actor": "G03", "type": "foot_contact", "surface": "landing_tile", "speed_mps": 0.0, "pan": 0.05},  # blocked in hold
                {"frame": 44, "actor": "G03", "type": "foot_contact", "surface": "landing_tile", "speed_mps": 1.1, "pan": 0.12},
            ],
            hold_windows=[(25, 42)],
            seed=33,
        ),
        # 4. Fall (wet tile scuff -> slip -> heavy body fall impact + cloth settle)
        build_demo(
            "demo_04_fall_impact.wav", 3.0,
            [
                {"frame": 8, "actor": "VICTIM", "type": "foot_contact", "surface": "landing_tile", "speed_mps": 1.8, "pan": -0.1},
                {"frame": 18, "actor": "VICTIM", "type": "scuff", "surface": "wet_tile", "pan": -0.05},
                {"frame": 24, "actor": "VICTIM", "type": "fall_impact", "surface": "landing_tile", "pan": 0.0},
                {"frame": 26, "actor": "VICTIM", "type": "cloth", "pan": 0.0},
            ],
            seed=44,
        ),
    ]
    (OUT_DIR / "demo_motion_manifest.json").write_text(json.dumps(demos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(demos, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
