#!/usr/bin/env python3
"""Regression Tests for Library Hardening 01 (INT-GAP-04).

Verifies:
1. Pilot F162 from wit/library/motion @ 316b90b (events-f3.json)
2. Shifted turn_pivot time F162 -> F197 (proves zero hardcoded frames)
3. Dry vs Wet surface selection (dry surfaces NEVER auto-select FT_SHOE_SCUFF_WET_TILE)
4. Speed/force loudness scaling
5. Cross-type anti-duplication across turn_pivot / scuff / foot_contact
6. Per-actor hold_windows & multi-actor concurrent support + legacy list compatibility
7. All existing event types + all 32 events from d376b10 (events-04.json)
"""
from __future__ import annotations

import copy
import json
import subprocess as sp
from pathlib import Path

from motion_audio_selector import FPS, resolve_timeline

BASE_DIR = Path(__file__).resolve().parent
ROOT = BASE_DIR.parents[2]


def _git_json(ref: str, path: str) -> dict:
    raw = sp.check_output(["git", "show", f"{ref}:{path}"], cwd=str(ROOT), text=True)
    return json.loads(raw)


def main() -> None:
    results = {}

    # 1. Pilot F162 (real events-f3.json @ 316b90b)
    f3_data = _git_json("316b90b", "creative/library/motion/events-f3.json")
    r_f162 = resolve_timeline(f3_data["events"], hold_windows=f3_data["hold_windows"])
    assert r_f162["accepted_count"] == 11, r_f162
    assert r_f162["rejected_count"] == 0, r_f162
    assert r_f162["internalOnly"] is True
    assert r_f162["commercial_license_approved"] is False
    pivot_162 = [c for c in r_f162["accepted"] if c["type"] == "turn_pivot"]
    assert len(pivot_162) == 1
    p162 = pivot_162[0]
    assert p162["frame"] == 162
    assert p162["actor"] == "G03"
    assert p162["foot"] == "R"
    assert p162["part"] == "R.toe"
    assert p162["motion"] == "f3.turn"
    assert p162["sound_id"] == "FT_LANDING_TILE_RUBBER"  # NOT wet tile!
    assert p162["params"]["articulation"] == "turn_pivot"
    assert p162["params"]["wet_surface"] is False
    results["pilot_f162"] = {
        "pass": True,
        "accepted": r_f162["accepted_count"],
        "rejected": r_f162["rejected_count"],
        "pivot_sound_id": p162["sound_id"],
        "pivot_weight": p162["params"]["weight"],
        "pivot_gain_db": p162["params"]["gain_db"],
    }

    # 2. Shift turn_pivot F162 -> F197 (no hardcoded frames)
    shifted_events = copy.deepcopy(f3_data["events"])
    for ev in shifted_events:
        if ev["type"] == "turn_pivot":
            ev["frame"] = 197
    # 2a) With hold_windows [[0,24]] (outside hold) -> accepted at F197
    r_f197_open = resolve_timeline(shifted_events, hold_windows=[[0, 24]])
    p197 = [c for c in r_f197_open["accepted"] if c["type"] == "turn_pivot"]
    assert len(p197) == 1 and p197[0]["frame"] == 197 and p197[0]["time_sec"] == round(197 / FPS, 3)
    # 2b) With original hold_windows [[0,24],[184,216]] -> F197 is inside [184,216) so cleanly blocked!
    r_f197_held = resolve_timeline(shifted_events, hold_windows=f3_data["hold_windows"])
    assert r_f197_held["accepted_count"] == 10 and r_f197_held["rejected_count"] == 1
    assert "BLOCKED_IN_HOLD_WINDOW" in r_f197_held["rejected"][0]["reason"]
    results["shifted_f197_no_hardcode"] = {
        "pass": True,
        "f197_open_accepted": True,
        "f197_in_hold_blocked": True,
    }

    # 3. Dry vs Wet surface + Speed/Force scaling
    dry_surfaces = ["landing_tile", "concrete_stairs", "train_floor", "street_asphalt"]
    for surf in dry_surfaces:
        r_dry = resolve_timeline([{"frame": 10, "actor": "G03", "type": "turn_pivot", "surface": surf, "speed_mps": 0.9, "foot": "R", "part": "R.toe", "motion": "f3.turn"}])
        assert r_dry["accepted"][0]["sound_id"] != "FT_SHOE_SCUFF_WET_TILE", f"Dry {surf} picked wet tile!"
    r_wet = resolve_timeline([{"frame": 10, "actor": "G03", "type": "turn_pivot", "surface": "wet_tile", "speed_mps": 0.9, "foot": "R", "part": "R.toe", "motion": "f3.turn"}])
    assert r_wet["accepted"][0]["sound_id"] == "FT_SHOE_SCUFF_WET_TILE"

    r_slow = resolve_timeline([{"frame": 10, "actor": "G03", "type": "turn_pivot", "surface": "landing_tile", "speed_mps": 0.4, "foot": "R", "part": "R.toe"}])
    r_fast = resolve_timeline([{"frame": 10, "actor": "G03", "type": "turn_pivot", "surface": "landing_tile", "speed_mps": 2.2, "foot": "R", "part": "R.heel"}])
    assert r_fast["accepted"][0]["params"]["weight"] > r_slow["accepted"][0]["params"]["weight"]
    assert r_fast["accepted"][0]["params"]["gain_db"] > r_slow["accepted"][0]["params"]["gain_db"]
    results["dry_vs_wet_and_speed_scaling"] = {
        "pass": True,
        "dry_surfaces_checked": dry_surfaces,
        "wet_tile_uses_wet_sfx": True,
        "slow_weight": r_slow["accepted"][0]["params"]["weight"],
        "fast_weight": r_fast["accepted"][0]["params"]["weight"],
    }

    # 4. Cross-type anti-duplication (turn_pivot / scuff / foot_contact)
    dup_events = [
        {"frame": 162, "actor": "G03", "type": "foot_contact", "surface": "landing_tile", "speed_mps": 0.8},
        {"frame": 162, "actor": "G03", "type": "turn_pivot", "surface": "landing_tile", "speed_mps": 0.8, "foot": "R", "part": "R.toe"},
        {"frame": 164, "actor": "G03", "type": "scuff", "surface": "landing_tile", "speed_mps": 0.8},
        {"frame": 170, "actor": "G03", "type": "foot_contact", "surface": "landing_tile", "speed_mps": 1.1},
        {"frame": 172, "actor": "G03", "type": "turn_pivot", "surface": "landing_tile", "speed_mps": 0.9},
    ]
    r_dup = resolve_timeline(dup_events)
    assert r_dup["accepted_count"] == 2  # F162 turn_pivot + F170 foot_contact
    assert r_dup["rejected_count"] == 3  # F162 foot_contact, F164 scuff, F172 turn_pivot
    assert r_dup["accepted"][0]["type"] == "turn_pivot" and r_dup["accepted"][0]["frame"] == 162
    assert r_dup["accepted"][1]["type"] == "foot_contact" and r_dup["accepted"][1]["frame"] == 170
    results["anti_duplication_cross_type"] = {
        "pass": True,
        "accepted_count": r_dup["accepted_count"],
        "rejected_count": r_dup["rejected_count"],
        "rejected_reasons": [x["reason"] for x in r_dup["rejected"]],
    }

    # 5. Multi-actor hold_windows + all existing event types
    multi_events = [
        {"frame": 162, "actor": "G03", "type": "turn_pivot", "surface": "landing_tile", "speed_mps": 0.78},
        {"frame": 162, "actor": "HERO", "type": "turn_pivot", "surface": "concrete_stairs", "speed_mps": 1.1},
        {"frame": 162, "actor": "HERO", "type": "cloth"},
        {"frame": 180, "actor": "HERO", "type": "brake_stop", "surface": "concrete_stairs", "speed_mps": 0.5},
        {"frame": 190, "actor": "HERO", "type": "fall_impact", "surface": "concrete_stairs", "part": "hands"},
        {"frame": 200, "actor": "CAM", "type": "camera_bump"},
        {"frame": 210, "actor": "HERO", "type": "scuff", "surface": "wet_tile"},
    ]
    r_multi = resolve_timeline(multi_events, hold_windows={"G03": [(150, 175)], "HERO": [(0, 24)]})
    assert r_multi["hold_windows_mode"] == "per_actor_dict"
    assert r_multi["accepted_count"] == 6 and r_multi["rejected_count"] == 1  # G03 blocked; HERO allowed
    results["multi_actor_and_all_types"] = {
        "pass": True,
        "accepted_count": r_multi["accepted_count"],
        "rejected_count": r_multi["rejected_count"],
    }

    # 6. Backward compatibility with d376b10:events-04.json (32 events)
    m21_data = _git_json("d376b10", "creative/library/motion/events-04.json")
    r_m21 = resolve_timeline(m21_data["events"], hold_windows=m21_data["hold_windows"])
    assert r_m21["accepted_count"] == 32 and r_m21["rejected_count"] == 0
    results["legacy_events_04_32_events"] = {"pass": True, "accepted": 32, "rejected": 0}

    report = {
        "suite": "INT-GAP-04 Library Hardening 01 Regression",
        "motion_ref": "wit/library/motion @ 316b90b",
        "all_passed": True,
        "internalOnly": True,
        "commercial_license_approved": False,
        "tests": results,
    }
    (BASE_DIR / "hardening_01_test_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
