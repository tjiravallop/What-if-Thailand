#!/usr/bin/env python3
"""Motion Audio Integration — 03 Motion @ d376b10 (32 real events, 534f = 22.25s @ 24fps).

Reads d376b10:creative/library/motion/events-04.json directly from Git (read-only, never modifies 03's files).
Renders separated stems + master WAV (-14 LUFS) and writes Sync Report JSON + Markdown.
Optionally muxes onto 03's 1x silent MP4 with `-c:v copy` if passed as CLI arg 1.
"""
from __future__ import annotations

import json
import subprocess as sp
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from build_motion_demos import render_cue
from build_previews import SR, place, save_normalized
from motion_audio_selector import FPS, resolve_timeline

BASE_DIR = Path(__file__).resolve().parent
ROOT = BASE_DIR.parents[2]
TOTAL_FRAMES = 534
DURATION_SEC = TOTAL_FRAMES / FPS  # 22.25s
MOTION_REF = "d376b10"


def load_motion_events() -> dict:
    raw = sp.check_output(
        ["git", "show", f"{MOTION_REF}:creative/library/motion/events-04.json"],
        cwd=str(ROOT),
        text=True,
    )
    return json.loads(raw)


def run_multi_actor_regression_test() -> dict:
    """Verify per-actor hold_windows allows Actor B to step while Actor A is held, and keeps legacy list working."""
    events = [
        {"frame": 50, "actor": "G03", "type": "foot_contact", "surface": "landing_tile", "speed_mps": 1.2},
        {"frame": 50, "actor": "HERO", "type": "foot_contact", "surface": "concrete_stairs", "speed_mps": 2.9},
        {"frame": 52, "actor": "HERO", "type": "foot_contact", "surface": "concrete_stairs", "speed_mps": 2.9},  # dup <4f
        {"frame": 60, "actor": "HERO", "type": "fall_impact", "surface": "concrete_stairs", "part": "hands"},
    ]
    res_dict = resolve_timeline(events, hold_windows={"G03": [(44, 74)], "HERO": [(100, 120)]})
    assert res_dict["hold_windows_mode"] == "per_actor_dict"
    assert res_dict["accepted_count"] == 2  # HERO f50 (FT_CONCRETE_STAIRS_RUBBER sprint) + HERO f60 (IMP_BODY_FALL_IMPACT)
    assert res_dict["rejected_count"] == 2  # G03 f50 (hold) + HERO f52 (dup <4f)
    assert res_dict["accepted"][0]["sound_id"] == "FT_CONCRETE_STAIRS_RUBBER"
    assert res_dict["accepted"][0]["params"]["pace_tier"] == "sprint"
    assert res_dict["accepted"][1]["sound_id"] == "IMP_BODY_FALL_IMPACT"

    res_legacy = resolve_timeline(events, hold_windows=[(44, 74)])
    assert res_legacy["hold_windows_mode"] == "legacy_global_list"
    assert res_legacy["accepted_count"] == 1  # Only HERO f60 (fall_impact); both G03 f50 and HERO f50 blocked
    return {
        "per_actor_dict_pass": True,
        "legacy_global_list_pass": True,
        "surface_first_sprint_pass": True,
        "fall_impact_separated_pass": True,
    }


def main() -> None:
    reg = run_multi_actor_regression_test()
    data = load_motion_events()
    events = data["events"]
    hold_windows = data["hold_windows"]

    # Validate legacy compatibility with 03's events-04.json (list of [start, end])
    res = resolve_timeline(events, hold_windows=hold_windows)
    assert res["accepted_count"] == 32, f"Expected 32, got {res['accepted_count']}"
    assert res["rejected_count"] == 0, f"Unexpected rejects: {res['rejected']}"

    # Also verify identical result when passed as per-actor dict
    res_actor = resolve_timeline(events, hold_windows={"G03": hold_windows})
    assert res_actor["accepted_count"] == 32 and res_actor["rejected_count"] == 0

    rng = np.random.default_rng(2026122921)
    n_samples = int(round(DURATION_SEC * SR))
    buf_steps = np.zeros((n_samples, 2))
    buf_impacts = np.zeros((n_samples, 2))
    buf_cloth = np.zeros((n_samples, 2))

    for cue in res["accepted"]:
        sig = render_cue(rng, cue)
        pan = float(cue["params"].get("pan", 0.0))
        if cue["type"] == "foot_contact":
            place(buf_steps, cue["time_sec"], sig, pan=pan)
        else:
            place(buf_impacts, cue["time_sec"], sig, pan=pan)
            # Subtle cloth follow-through 1 frame after brake_stop / fall_impact
            cloth_cue = {"sound_id": "FL_CLOTH_MOVEMENT_RUSTLE", "params": {"dur_s": 0.22, "amp": 0.16, "pan": pan}}
            place(buf_cloth, cue["time_sec"] + (1.0 / FPS), render_cue(rng, cloth_cue), pan=pan)

    stems_dir = BASE_DIR / "stems_motion21"
    s1 = save_normalized(buf_steps, stems_dir / "stem_01_footsteps_landing_tile.wav")
    s2 = save_normalized(buf_impacts, stems_dir / "stem_02_brake_and_body_fall.wav")
    s3 = save_normalized(buf_cloth, stems_dir / "stem_03_cloth_follow.wav")
    master = save_normalized(buf_steps + buf_impacts + buf_cloth, BASE_DIR / "motion_21_integration_master.wav")

    sound_counts = dict(Counter(c["sound_id"] for c in res["accepted"]))
    pace_counts = dict(Counter(c["params"].get("pace_tier", c["type"]) for c in res["accepted"]))

    muxed_mp4 = None
    if len(sys.argv) > 1:
        src_mp4 = Path(sys.argv[1]).resolve()
        out_mp4 = BASE_DIR / "motion_21_1x_with_audio.mp4"
        sp.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(src_mp4),
                "-i", str(BASE_DIR / "motion_21_integration_master.wav"),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-movflags", "+faststart", "-shortest", str(out_mp4),
            ],
            check=True,
        )
        muxed_mp4 = str(out_mp4.name)

    report = {
        "motion_ref": f"wit/library/motion @ {MOTION_REF}",
        "pair": data["pair"],
        "fps": FPS,
        "total_frames": TOTAL_FRAMES,
        "duration_sec": DURATION_SEC,
        "events_total": len(events),
        "accepted_count": res["accepted_count"],
        "rejected_count": res["rejected_count"],
        "sound_id_counts": sound_counts,
        "pace_or_type_counts": pace_counts,
        "regression_tests": reg,
        "master_wav": master,
        "stems": [s1, s2, s3],
        "muxed_mp4": muxed_mp4,
        "commercial_license_approved": False,
        "cues": res["accepted"],
    }
    (BASE_DIR / "motion_21_sync_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in report.items() if k != "cues"}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
