#!/usr/bin/env python3
"""Build Before & After Turn-Pivot Preview WAVs for INT-GAP-04 (Library Hardening 01).

Generates (48 kHz Stereo PCM, -14 LUFS, internalOnly=True, commercial_license_approved=False):
1. previews/prev_turn_pivot_before_wet_fallback.wav  (2.0s) — Before: wet-tile scuff + duplicate step artifact
2. previews/prev_turn_pivot_after_dry_surface.wav    (2.0s) — After: clean dry landing_tile pivot (F162 f3.turn)
3. previews/prev_f3_pilot_9s_after.wav               (9.0s) — Full 216f events-f3.json sequence (walk->run->brake->turn_pivot F162)
"""
from __future__ import annotations

import json
import subprocess as sp
from pathlib import Path

import numpy as np

from build_motion_demos import render_cue
from build_previews import SR, place, save_normalized
from motion_audio_selector import FPS, resolve_timeline

BASE_DIR = Path(__file__).resolve().parent
ROOT = BASE_DIR.parents[2]
OUT_DIR = BASE_DIR / "previews"


def main() -> None:
    rng = np.random.default_rng(2026122904)
    raw = sp.check_output(
        ["git", "show", "316b90b:creative/library/motion/events-f3.json"],
        cwd=str(ROOT),
        text=True,
    )
    f3_data = json.loads(raw)
    res = resolve_timeline(f3_data["events"], hold_windows=f3_data["hold_windows"])

    # 1. BEFORE: simulates old wet-tile fallback + overlapping footstep artifact
    b_before = np.zeros((int(2.0 * SR), 2))
    wet_cue = {"sound_id": "FT_SHOE_SCUFF_WET_TILE", "params": {"dur_s": 0.16, "pan": 0.0}}
    dup_step = {"sound_id": "FT_LANDING_TILE_RUBBER", "params": {"material": "landing", "weight": 0.55, "pan": 0.0}}
    place(b_before, 0.40, render_cue(rng, wet_cue), pan=0.0)
    place(b_before, 0.44, render_cue(rng, dup_step), pan=0.0)  # unwanted overlap
    m_before = save_normalized(b_before, OUT_DIR / "prev_turn_pivot_before_wet_fallback.wav")

    # 2. AFTER: clean dry landing_tile turn_pivot from real F162 cue (no wet sound, no duplicate)
    p162 = [c for c in res["accepted"] if c["type"] == "turn_pivot"][0]
    b_after = np.zeros((int(2.0 * SR), 2))
    place(b_after, 0.40, render_cue(rng, p162), pan=0.0)
    # Also include higher-speed dry pivot at 1.20s to hear speed/force scaling
    fast_res = resolve_timeline([{
        "frame": 10, "actor": "G03", "type": "turn_pivot",
        "surface": "landing_tile", "speed_mps": 2.1, "foot": "R", "part": "R.heel", "motion": "f3.turn",
    }])
    place(b_after, 1.20, render_cue(rng, fast_res["accepted"][0]), pan=0.0)
    m_after = save_normalized(b_after, OUT_DIR / "prev_turn_pivot_after_dry_surface.wav")

    # 3. FULL 9.0s (216f @ 24fps) F3 Pilot sequence (events-f3.json @ 316b90b)
    b_full = np.zeros((int((216 / FPS) * SR), 2))
    for cue in res["accepted"]:
        place(b_full, cue["time_sec"], render_cue(rng, cue), pan=float(cue["params"].get("pan", 0.0)))
    m_full = save_normalized(b_full, OUT_DIR / "prev_f3_pilot_9s_after.wav")

    manifest = {
        "task": "INT-GAP-04 Turn-Pivot Previews (Before / After / Full F3 Pilot 9s)",
        "internalOnly": True,
        "commercial_license_approved": False,
        "previews": [m_before, m_after, m_full],
    }
    (OUT_DIR / "turn_pivot_previews_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
