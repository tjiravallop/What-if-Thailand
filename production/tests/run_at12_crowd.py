#!/usr/bin/env python3
"""AT12 — Minimal P7 Crowd Integration Proof (18 deterministic P5 actors + slow Z01 + occlusion)."""
from __future__ import annotations

import json
import resource
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from production.lib.utils import EXPORTS_DIR, RENDER_CACHE_DIR, git_info
from production.p8 import build_episode

OUT_DIR = EXPORTS_DIR / "at12_p7_crowd"


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = {
        "episode_id": "P7_Crowd_AT12",
        "title": "AT12 — Minimal P7 Multi-Actor Crowd Proof (18 commuters + slow Z01)",
        "build_mode": "draft",
        "fps": 24,
        "resolution": [1080, 1920],
        "shots": [
            {
                "shot_id": "P7-CROWD-01",
                "producer": "f3_rig",
                "duration_frames": 120,
                "seed": 707,
                "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + F3Wardrobe + Minimal P7 Crowd"},
                "params": {
                    "scene": {
                        "preset": "bts_platform_phrom_phong",
                        "clock_text": "17:50  ·  AT12 P7 CROWD (18+3 ACTORS)",
                        "train_present": True,
                    },
                    "camera": {"x_from": -35, "x_to": 35, "zoom_from": 1.0, "zoom_to": 1.05},
                    "actors": [
                        {
                            "id": "z01_slow",
                            "outfit": "02",
                            "head": "Z02",
                            "zombie": True,
                            "expression": "infected",
                            "action": "zWalkDrag",
                            "x": 510,
                            "x_to": 570,
                            "y": 1340,
                            "scale": 1.02,
                        },
                        {
                            "id": "ton_hero",
                            "outfit": "02",
                            "head": "02A",
                            "expression": "fear",
                            "action": "runPanic",
                            "x": 380,
                            "x_to": 110,
                            "y": 1560,
                            "scale": 1.24,
                            "flip": True,
                        },
                        {
                            "id": "daniel_hero",
                            "outfit": "W09",
                            "head": "T09",
                            "expression": "shock",
                            "action": "run",
                            "x": 690,
                            "x_to": 960,
                            "y": 1520,
                            "scale": 1.20,
                            "flip": False,
                        },
                    ],
                    "crowd": {
                        "count": 18,
                        "seed": 707,
                        "exclude_outfits": ["02", "W09"],
                        "mode": "platform_evac",
                        "x_min": 120,
                        "x_max": 960,
                        "y_min": 1230,
                        "y_max": 1680,
                        "scale_min": 0.86,
                        "scale_max": 1.26,
                        "react_start_frame": 28,
                        "wave_spread_frames": 24,
                        "threat_x": 540,
                        "exit_dir": "away_from_threat",
                        "exit_speed": 210,
                    },
                },
            }
        ],
        "overlays": {
            "draft_banner": "DRAFT PREVIEW — AT12 P7 CROWD PROOF",
            "disclaimer": "เรื่องสมมติเพื่อการทดสอบระบบฝูงชน P7",
            "show_shot_stamp": True,
            "time_badges": [{"start_frame": 0, "end_frame": 120, "day": "DAY 1", "time": "17:50", "loc": "พร้อมพงษ์ (P7)"}],
        },
        "subtitles": [
            {"shot_id": "P7-CROWD-01", "offset_frames": 0, "duration_frames": 115, "text": "ทดสอบฝูงชน P7: 21 ตัวละคร แยกจังหวะตื่นตระหนก + ซอมบี้เดินช้า Z01"}
        ],
        "audio": {
            "cues": [
                {
                    "id": "amb_crowd",
                    "stem": "ambience",
                    "start_frame": 0,
                    "synth": "crowd_rumble",
                    "duration_frames": 120,
                    "gain_db": -16.0,
                    "provenance": {"status": "OWN_ORIGINAL"},
                }
            ]
        },
        "qc": {"intentional_black_ranges": [], "allow_static_ranges": []},
    }

    with tempfile.TemporaryDirectory() as td:
        mp = Path(td) / "at12_crowd.json"
        mp.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        rep = build_episode(mp, codec="ffv1", out_dir=OUT_DIR, cache_dir=RENDER_CACHE_DIR, make_mobile=True)

    # Extract 6 keyframes across [0, 120) to verify staggered reaction & coherent exit visually
    master_mp4 = Path(rep["outputs"]["master_mp4"])
    sample_frames = [0, 24, 42, 66, 90, 114]
    thumbs = []
    for f in sample_frames:
        png = OUT_DIR / f"frame_{f:03d}.png"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(master_mp4), "-vf", f"select=eq(n\\,{f})", "-vframes", "1", str(png)],
            check=True,
        )
        thumbs.append((f, Image.open(png).convert("RGB").resize((360, 640), Image.Resampling.LANCZOS)))

    strip = Image.new("RGB", (360 * 3 + 40, 640 * 2 + 90), (12, 20, 28))
    dr = ImageDraw.Draw(strip)
    for idx, (f, im) in enumerate(thumbs):
        r, c = divmod(idx, 3)
        x0 = 10 + c * 370
        y0 = 36 + r * 676
        dr.text((x0 + 8, y0 - 24), f"Frame {f:03d} ({f/24:.2f}s)", fill=(142, 248, 238))
        strip.paste(im, (x0, y0))
    strip_path = OUT_DIR / "AT12_P7_crowd_strip.png"
    strip.save(strip_path)

    rss_mb = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1)
    at12_res = {
        "status": "PASS" if rep["qc"]["passed"] else "FAIL",
        "git": git_info(),
        "actor_count": {"explicit": 3, "crowd": 18, "total": 21, "zombie_action": "zWalkDrag"},
        "decoded_frames": rep["qc"]["video"]["decoded_frames"],
        "render_ms": rep["shots"][0]["render_ms"],
        "ms_per_frame": round(rep["shots"][0]["render_ms"] / 120.0, 2),
        "total_wall_ms": rep["timings"]["total_wall_ms"],
        "python_peak_rss_mb": rss_mb,
        "qc_passed": rep["qc"]["passed"],
        "qc_defects": rep["qc"]["defects"],
        "artifacts": [str(master_mp4), rep["mobile_preview"]["mobile_mp4"], str(strip_path), rep["report_path"]],
    }
    res_path = OUT_DIR / "at12_result.json"
    res_path.write_text(json.dumps(at12_res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(at12_res, indent=2, ensure_ascii=False))
    return 0 if at12_res["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
