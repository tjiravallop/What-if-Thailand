#!/usr/bin/env python3
"""Regression Tests for Universal Environment Audio Phase 1.

Verifies:
1. All 8 Environment Presets load and process cleanly without NaN/Inf.
2. Distance attenuation (far < near RMS).
3. Obstruction/occlusion attenuation (obstructed < clear RMS).
4. Stereo L/R panning accuracy.
5. Continuous ambient crossfade continuity (no hard cut / no click jump at boundary).
6. Optional Terrain metadata (ground_height, step_index, slope_angle, terrain_segment)
   + 100% backward compatibility with existing 316b90b (11 events) and d376b10 (32 events).
"""
from __future__ import annotations

import json
import subprocess as sp
from pathlib import Path

import numpy as np

from env_audio_processor import SR, apply_environment, load_presets, render_ambient_timeline
from motion_audio_selector import resolve_timeline

BASE_DIR = Path(__file__).resolve().parent
ROOT = BASE_DIR.parents[2]


def _rms(x: np.ndarray) -> float:
    return float(np.sqrt(np.mean(x ** 2)))


def main() -> None:
    presets = load_presets()
    expected = {
        "outdoor_street", "bts_station", "train_interior", "building_corridor",
        "stairwell", "closed_room", "open_plaza", "tunnel",
    }
    assert set(presets.keys()) == expected, f"Preset mismatch: {set(presets.keys())}"

    rng = np.random.default_rng(777)
    impulse = np.zeros(int(0.10 * SR), dtype=np.float64)
    t = np.arange(len(impulse)) / SR
    impulse = np.sin(2 * np.pi * 240.0 * t) * np.exp(-t * 35.0) * 0.8

    # 1. All 8 presets render cleanly
    for pid in sorted(expected):
        out = apply_environment(impulse, pid, distance_m=1.5, obstruction=0.0, pan=0.0, rng=rng)
        assert out.ndim == 2 and out.shape[1] == 2
        assert np.all(np.isfinite(out)) and _rms(out) > 0.0

    # 2. Distance attenuation
    near = apply_environment(impulse, "outdoor_street", distance_m=1.0, rng=np.random.default_rng(1))
    far = apply_environment(impulse, "outdoor_street", distance_m=6.0, rng=np.random.default_rng(1))
    assert _rms(far) < _rms(near) * 0.55

    # 3. Obstruction attenuation
    clear = apply_environment(impulse, "building_corridor", distance_m=2.0, obstruction=0.0, rng=np.random.default_rng(2))
    blocked = apply_environment(impulse, "building_corridor", distance_m=2.0, obstruction=0.8, rng=np.random.default_rng(2))
    assert _rms(blocked) < _rms(clear) * 0.50

    # 4. Left / Right stereo pan
    left_sig = apply_environment(impulse, "closed_room", distance_m=1.2, pan=-0.85, rng=np.random.default_rng(3))
    right_sig = apply_environment(impulse, "closed_room", distance_m=1.2, pan=0.85, rng=np.random.default_rng(3))
    assert _rms(left_sig[:, 0]) > _rms(left_sig[:, 1]) * 2.0
    assert _rms(right_sig[:, 1]) > _rms(right_sig[:, 0]) * 2.0

    # 5. Ambient crossfade continuity (no click spike at f72 boundary)
    amb = render_ambient_timeline(
        144,
        [
            {"preset": "outdoor_street", "start_frame": 0, "end_frame": 72},
            {"preset": "tunnel", "start_frame": 72, "end_frame": 144},
        ],
        fps=24,
        crossfade_sec=0.5,
        seed=55,
    )
    b_idx = int((72 / 24.0) * SR)
    max_step_diff = float(np.max(np.abs(np.diff(amb[b_idx - 100 : b_idx + 100], axis=0))))
    assert max_step_diff < 0.08, f"Click detected at crossfade boundary: {max_step_diff}"

    # 6. Optional Terrain metadata + backward compatibility
    ev_down = {
        "frame": 10, "actor": "G03", "type": "foot_contact", "surface": "concrete_stairs",
        "speed_mps": 1.2, "ground_height": -0.64, "step_index": 4, "slope_angle": -25.0,
        "terrain_segment": "asok_stair_down", "env_preset": "stairwell", "distance_m": 2.2, "obstruction": 0.1,
    }
    ev_up = dict(ev_down, frame=20, slope_angle=25.0, step_index=5)
    r_ter = resolve_timeline([ev_down, ev_up])
    assert r_ter["accepted_count"] == 2
    assert r_ter["accepted"][0]["params"]["terrain"]["step_index"] == 4
    assert r_ter["accepted"][0]["params"]["weight"] > r_ter["accepted"][1]["params"]["weight"]

    # Backward compatibility with 316b90b (11 events) and d376b10 (32 events)
    f3 = json.loads(sp.check_output(["git", "show", "316b90b:creative/library/motion/events-f3.json"], cwd=str(ROOT), text=True))
    m21 = json.loads(sp.check_output(["git", "show", "d376b10:creative/library/motion/events-04.json"], cwd=str(ROOT), text=True))
    assert resolve_timeline(f3["events"], hold_windows=f3["hold_windows"])["accepted_count"] == 11
    assert resolve_timeline(m21["events"], hold_windows=m21["hold_windows"])["accepted_count"] == 32

    report = {
        "suite": "Universal Environment Audio Phase 1 Regression",
        "all_passed": True,
        "presets_count": len(presets),
        "crossfade_max_sample_diff": round(max_step_diff, 5),
        "terrain_metadata_pass": True,
        "legacy_compat_pass": True,
        "internalOnly": True,
        "commercial_license_approved": False,
    }
    (BASE_DIR / "env_audio_phase1_test_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
