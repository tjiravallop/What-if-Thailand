#!/usr/bin/env python3
"""Build 4-Environment Comparison Demos + Continuous Crossfade Demo (Universal Environment Audio Phase 1).

Uses the exact same real Motion Events (316b90b:creative/library/motion/events-f3.json, 216f = 9.00s @ 24fps)
across 4 environments (outdoor_street, bts_station, train_interior, tunnel) + 1 continuous transition demo.

internalOnly = True; commercial_license_approved = False; Prototype DSP only; zero paid APIs.
"""
from __future__ import annotations

import copy
import json
import subprocess as sp
from pathlib import Path

import numpy as np

from build_motion_demos import render_cue
from build_previews import SR, save_normalized
from env_audio_processor import apply_environment, load_presets, render_ambient_timeline
from motion_audio_selector import FPS, resolve_timeline

BASE_DIR = Path(__file__).resolve().parent
ROOT = BASE_DIR.parents[2]
OUT_DIR = BASE_DIR / "previews"
TOTAL_FRAMES = 216  # 9.00s @ 24fps


def _add_stereo(buf: np.ndarray, t_sec: float, stereo_sig: np.ndarray) -> None:
    s0 = int(round(t_sec * SR))
    n = min(len(stereo_sig), len(buf) - s0)
    if n > 0:
        buf[s0 : s0 + n] += stereo_sig[:n]


def render_single_env(f3_data: dict, preset_id: str, out_name: str, seed: int) -> dict:
    presets = load_presets()
    default_surf = presets[preset_id]["default_surface"]
    events = copy.deepcopy(f3_data["events"])
    for ev in events:
        ev["surface"] = default_surf
    res = resolve_timeline(events, hold_windows=f3_data["hold_windows"])

    amb = render_ambient_timeline(
        TOTAL_FRAMES,
        [{"preset": preset_id, "start_frame": 0, "end_frame": TOTAL_FRAMES}],
        fps=FPS,
        seed=seed,
    )
    buf = amb.copy()
    rng = np.random.default_rng(seed + 100)
    for cue in res["accepted"]:
        mono = render_cue(rng, cue)
        proc = apply_environment(
            mono,
            preset_id=preset_id,
            distance_m=1.8,
            obstruction=0.0,
            pan=float(cue["params"].get("pan", 0.0)),
            rng=rng,
        )
        _add_stereo(buf, cue["time_sec"], proc)

    info = save_normalized(buf, OUT_DIR / out_name)
    info["preset"] = preset_id
    info["surface"] = default_surf
    info["accepted_events"] = res["accepted_count"]
    info["internalOnly"] = True
    info["commercial_license_approved"] = False
    return info


def render_continuous_transition(f3_data: dict, out_name: str, seed: int) -> dict:
    """Continuous transition: outdoor_street [0,72) -> bts_station [72,144) -> train_interior [144,216)."""
    segments = [
        {"preset": "outdoor_street", "start_frame": 0, "end_frame": 72},
        {"preset": "bts_station", "start_frame": 72, "end_frame": 144},
        {"preset": "train_interior", "start_frame": 144, "end_frame": 216},
    ]
    amb = render_ambient_timeline(TOTAL_FRAMES, segments, fps=FPS, crossfade_sec=0.50, seed=seed)
    buf = amb.copy()

    events = copy.deepcopy(f3_data["events"])
    for ev in events:
        f = ev["frame"]
        if f < 72:
            ev["surface"] = "street_asphalt"
            ev["env_preset"] = "outdoor_street"
            ev["distance_m"] = 2.5
            ev["obstruction"] = 0.0
            ev["pan"] = -0.25
        elif f < 144:
            ev["surface"] = "landing_tile"
            ev["env_preset"] = "bts_station"
            ev["distance_m"] = 1.6
            ev["obstruction"] = 0.15
            ev["pan"] = 0.0
        else:
            ev["surface"] = "train_floor"
            ev["env_preset"] = "train_interior"
            ev["distance_m"] = 1.2
            ev["obstruction"] = 0.35
            ev["pan"] = 0.25

    res = resolve_timeline(events, hold_windows=f3_data["hold_windows"])
    rng = np.random.default_rng(seed + 200)
    for cue in res["accepted"]:
        mono = render_cue(rng, cue)
        p = cue["params"]
        proc = apply_environment(
            mono,
            preset_id=p.get("env_preset", "bts_station"),
            distance_m=float(p.get("distance_m", 1.8)),
            obstruction=float(p.get("obstruction", 0.0)),
            pan=float(p.get("pan", 0.0)),
            rng=rng,
        )
        _add_stereo(buf, cue["time_sec"], proc)

    info = save_normalized(buf, OUT_DIR / out_name)
    info["preset"] = "continuous_transition (outdoor_street -> bts_station -> train_interior)"
    info["accepted_events"] = res["accepted_count"]
    info["internalOnly"] = True
    info["commercial_license_approved"] = False
    return info


def main() -> None:
    raw = sp.check_output(
        ["git", "show", "316b90b:creative/library/motion/events-f3.json"],
        cwd=str(ROOT),
        text=True,
    )
    f3_data = json.loads(raw)
    demos = [
        render_single_env(f3_data, "outdoor_street", "env_demo_01_outdoor_street.wav", 101),
        render_single_env(f3_data, "bts_station", "env_demo_02_bts_station.wav", 102),
        render_single_env(f3_data, "train_interior", "env_demo_03_train_interior.wav", 103),
        render_single_env(f3_data, "tunnel", "env_demo_04_tunnel.wav", 104),
        render_continuous_transition(f3_data, "env_demo_05_continuous_transition.wav", 105),
    ]
    report = {
        "phase": "Universal Environment Audio Phase 1",
        "motion_events_ref": "wit/library/motion @ 316b90b (events-f3.json)",
        "fps": FPS,
        "frames": TOTAL_FRAMES,
        "duration_sec": TOTAL_FRAMES / FPS,
        "internalOnly": True,
        "commercial_license_approved": False,
        "demos": demos,
    }
    (OUT_DIR / "env_demo_metrics.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
