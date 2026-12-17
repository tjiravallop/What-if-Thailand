#!/usr/bin/env python3
"""Build EP001 Draft Technical Manifest (29 parent shots, retimed integer frames from real scratch VO)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
VOICE_REPORT = REPO_ROOT / "episodes" / "EP001" / "audio" / "voice_timing_report.json"
OUT_MANIFEST = Path(__file__).resolve().parent / "episode_draft.json"


def _shot_specs() -> dict[str, dict[str, Any]]:
    """Return producer & staging params for all 29 Storyboard v1.3 parent shots.
    Strictly preserves:
      - Ton = 02/02A, Orange INF-001 = 26/26A (left_forearm), Gray INF-002 = W08/T08 (right_hand_dorsum),
        Blue INF-003 = W16/T16 (right_upper_arm), Daniel = W09/T09, Yumi = W05/T05,
        Fahsai = 09/09A, Aunt Jim = 10/10A, ST01/ST02 = 05/05A & 05/05B, Z01 = 02/Z02 (slow ONLY!).
      - ZERO running zombies (ZR-01).
      - All 3 bitten victims remain HUMAN through S029 (ZR-06).
    """
    return {
        "EP001-S001": {
            "producer": "f3_rig",
            "seed": 1001,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural D7 street placeholder"},
            "params": {
                "scene": {"preset": "street_d7_chaos", "tint": "rgba(18, 40, 48, 0.14)"},
                "camera": {"x_from": -45, "x_to": 45, "zoom_from": 1.0, "zoom_to": 1.08, "shake_px": 3},
                "actors": [
                    {"id": "z_d7_1", "outfit": "02", "head": "Z02", "zombie": True, "action": "zWalkDrag", "x": 420, "x_to": 510, "y": 1460, "scale": 1.12},
                    {"id": "z_d7_2", "outfit": "13", "head": "Z13", "zombie": True, "action": "zWalkLurch", "x": 740, "x_to": 650, "y": 1360, "scale": 0.96, "flip": True},
                    {"id": "civ_cross", "outfit": "01", "head": "01A", "expression": "fear", "action": "runPanic", "x": 140, "x_to": 980, "y": 1620, "scale": 1.32},
                ],
            },
        },
        "EP001-S002": {
            "producer": "f3_rig",
            "seed": 1002,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural D7 street placeholder"},
            "params": {
                "scene": {"preset": "street_d7_chaos"},
                "camera": {"x_from": 0, "x_to": 0, "zoom_from": 1.0, "zoom_to": 1.06},
                "actors": [
                    {"id": "z_d7_idle", "outfit": "05", "head": "Z05", "zombie": True, "action": "zIdleHunch", "x": 540, "y": 1390, "scale": 0.92},
                    {"id": "z_d7_far", "outfit": "13", "head": "Z13", "zombie": True, "action": "zWalkDrag", "x": 280, "x_to": 350, "y": 1310, "scale": 0.78},
                ],
            },
        },
        "EP001-S003": {
            "producer": "f3_rig",
            "seed": 1003,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural D1 street placeholder"},
            "params": {
                "scene": {"preset": "street_rush_hour", "sign_text": "สุขุมวิท · D1 เช้าวันศุกร์"},
                "camera": {"x_from": -30, "x_to": 30, "zoom_from": 1.0, "zoom_to": 1.04},
                "actors": [
                    {"id": "ton", "outfit": "02", "head": "02A", "expression": "worry", "action": "walk", "x": 280, "x_to": 620, "y": 1540, "scale": 1.22},
                ],
                "crowd": {"count": 10, "seed": 1003, "exclude_outfits": ["02"], "mode": "board_train", "y_min": 1240, "y_max": 1500, "scale_min": 0.84, "scale_max": 1.12},
            },
        },
        "EP001-S004": {
            "producer": "custom_html",
            "seed": 1004,
            "provenance": {"status": "OWN_ORIGINAL", "source": "episodes/EP001/custom/s004_bed_snooze.html"},
            "params": {"html": "episodes/EP001/custom/s004_bed_snooze.html"},
        },
        "EP001-S005": {
            "producer": "f3_rig",
            "seed": 1005,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural office placeholder"},
            "params": {
                "scene": {"preset": "office_d1"},
                "camera": {"x_from": -15, "x_to": 15, "zoom_from": 1.02, "zoom_to": 1.08},
                "actors": [
                    {"id": "ton", "outfit": "02", "head": "02A", "expression": "strain", "action": "chair", "x": 470, "y": 1540, "scale": 1.32},
                    {"id": "coworker", "outfit": "01", "head": "01B", "expression": "worry", "action": "chair", "x": 790, "y": 1460, "scale": 1.12, "flip": True},
                ],
            },
        },
        "EP001-S006": {
            "producer": "f3_rig",
            "seed": 1006,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural office placeholder"},
            "params": {
                "scene": {"preset": "office_d1"},
                "camera": {"x_from": 0, "x_to": 0, "zoom_from": 1.08, "zoom_to": 1.18},
                "actors": [
                    {
                        "id": "ton",
                        "outfit": "02",
                        "head": "02A",
                        "expression": "anger",
                        "action": "idleBreath",
                        "x": 540,
                        "y": 1580,
                        "scale": 1.42,
                        "props": ["phone_right"],
                        "lip_sync": True,
                    }
                ],
            },
        },
        "EP001-S007": {
            "producer": "f3_rig",
            "seed": 1007,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural rainy street placeholder"},
            "params": {
                "scene": {"preset": "street_rush_hour", "sign_text": "BTS ASOK ↗  (17:35)", "tint": "rgba(25, 58, 76, 0.16)"},
                "camera": {"x_from": -40, "x_to": 40, "zoom_from": 1.0, "zoom_to": 1.05},
                "actors": [
                    {"id": "ton", "outfit": "02", "head": "02A", "expression": "worry", "action": "walkBrisk", "x": 300, "x_to": 740, "y": 1560, "scale": 1.28}
                ],
                "crowd": {"count": 10, "seed": 1007, "exclude_outfits": ["02"], "mode": "board_train", "y_min": 1240, "y_max": 1490, "scale_min": 0.85, "scale_max": 1.12},
            },
        },
        "EP001-S008": {
            "producer": "f3_rig",
            "seed": 1008,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + P7 Crowd + procedural Asok placeholder"},
            "params": {
                "scene": {"preset": "bts_platform_asok", "clock_text": "17:45  ·  ชานชาลา 1", "train_present": False},
                "camera": {"x_from": -35, "x_to": 35, "zoom_from": 1.0, "zoom_to": 1.05},
                "actors": [
                    {"id": "ton", "outfit": "02", "head": "02A", "expression": "worry", "action": "walk", "x": 310, "x_to": 480, "y": 1560, "scale": 1.24},
                    {"id": "yumi", "outfit": "W05", "head": "T05", "expression": "smirk", "action": "idleBreath", "x": 760, "y": 1510, "scale": 1.16, "flip": True},
                    # Subtle foreshadowing of Z01 far right (slow idle hunch + subtle collar blood hint)
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zIdleHunch", "x": 885, "y": 1340, "scale": 0.94, "flip": True, "props": ["blood_hint"]},
                ],
                "crowd": {"count": 12, "seed": 1008, "exclude_outfits": ["02", "W05"], "mode": "commute_dense", "y_min": 1240, "y_max": 1540, "scale_min": 0.84, "scale_max": 1.14},
            },
        },
        "EP001-S009": {
            "producer": "f3_rig",
            "seed": 1009,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + P7 Crowd + procedural Asok placeholder"},
            "params": {
                "scene": {"preset": "bts_platform_asok", "clock_text": "17:45  ·  ขบวนเข้าเทียบชานชาลา", "train_present": True},
                "camera": {"x_from": 20, "x_to": -20, "zoom_from": 1.02, "zoom_to": 1.08},
                "actors": [
                    {"id": "ton", "outfit": "02", "head": "02A", "expression": "strain", "action": "walkSlow", "x": 410, "x_to": 510, "y": 1560, "scale": 1.24},
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zWalkDrag", "x": 790, "x_to": 690, "y": 1370, "scale": 0.98, "flip": True, "props": ["blood_hint"]},
                ],
                "crowd": {"count": 12, "seed": 1009, "exclude_outfits": ["02"], "mode": "board_train", "y_min": 1250, "y_max": 1560, "scale_min": 0.85, "scale_max": 1.16},
            },
        },
        "EP001-S010": {
            "producer": "custom_html",
            "seed": 1010,
            "provenance": {"status": "OWN_ORIGINAL", "source": "episodes/EP001/custom/s010_sardine_gag.html"},
            "params": {"html": "episodes/EP001/custom/s010_sardine_gag.html"},
        },
        "EP001-S011": {
            "producer": "f3_rig",
            "seed": 1011,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural BTS interior"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 280},
                "camera": {"x_from": -15, "x_to": 15, "zoom_from": 1.05, "zoom_to": 1.12},
                "actors": [
                    {"id": "ton", "outfit": "02", "head": "02A", "expression": "smirk", "action": "idleBreath", "x": 390, "y": 1560, "scale": 1.34},
                    {"id": "daniel", "outfit": "W09", "head": "T09", "expression": "worry", "action": "idleBreath", "x": 690, "y": 1550, "scale": 1.32, "flip": True, "lip_sync": True},
                    {"id": "yumi", "outfit": "W05", "head": "T05", "expression": "worry", "action": "idleBreath", "x": 870, "y": 1450, "scale": 1.10, "flip": True},
                ],
                "crowd": {"count": 10, "seed": 1011, "exclude_outfits": ["02", "W09", "W05"], "mode": "commute_dense", "y_min": 1270, "y_max": 1490, "scale_min": 0.88, "scale_max": 1.12},
            },
        },
        "EP001-S012": {
            "producer": "f3_rig",
            "seed": 1012,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural BTS interior"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 260, "tint": "rgba(12, 34, 42, 0.12)"},
                "camera": {"x_from": -25, "x_to": 25, "zoom_from": 1.02, "zoom_to": 1.14},
                "actors": [
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zIdleTwitch", "x": 540, "y": 1500, "scale": 1.24, "props": ["blood_hint"]},
                    {"id": "orange", "outfit": "26", "head": "26A", "expression": "worry", "action": "idleBreath", "x": 290, "y": 1560, "scale": 1.28},
                    {"id": "gray", "outfit": "W08", "head": "T08", "expression": "worry", "action": "idleBreath", "x": 790, "y": 1560, "scale": 1.26, "flip": True},
                ],
                "crowd": {"count": 10, "seed": 1012, "exclude_outfits": ["02", "26", "W08"], "mode": "commute_dense", "y_min": 1260, "y_max": 1460, "scale_min": 0.88, "scale_max": 1.10},
            },
        },
        "EP001-S013": {
            "producer": "f3_rig",
            "seed": 1013,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural BTS interior"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 260},
                "camera": {"x_from": 0, "x_to": 25, "zoom_from": 1.04, "zoom_to": 1.10},
                "actors": [
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zWalkLurch", "x": 450, "x_to": 555, "y": 1520, "scale": 1.26},
                    {"id": "gray", "outfit": "W08", "head": "T08", "expression": "shock", "action": "hurtStagger", "x": 700, "x_to": 775, "y": 1540, "scale": 1.26, "flip": True},
                    {"id": "orange", "outfit": "26", "head": "26A", "expression": "worry", "action": "idleBreath", "x": 260, "y": 1560, "scale": 1.28},
                ],
                "crowd": {"count": 8, "seed": 1013, "exclude_outfits": ["02", "26", "W08"], "mode": "commute_dense", "y_min": 1260, "y_max": 1450},
            },
        },
        "EP001-S014": {
            "producer": "f3_rig",
            "seed": 1014,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural BTS interior"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 250},
                "camera": {"x_from": -15, "x_to": 15, "zoom_from": 1.02, "zoom_to": 1.09},
                "actors": [
                    {"id": "orange", "outfit": "26", "head": "26A", "expression": "worry", "action": "walkSlow", "x": 280, "x_to": 440, "y": 1550, "scale": 1.28},
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zIdleTwitch", "x": 620, "y": 1530, "scale": 1.26, "flip": True},
                    {"id": "blue", "outfit": "W16", "head": "T16", "expression": "worry", "action": "waveCall", "x": 850, "y": 1500, "scale": 1.18, "flip": True},
                ],
                "crowd": {"count": 8, "seed": 1014, "exclude_outfits": ["02", "26", "W16"], "mode": "commute_dense", "y_min": 1260, "y_max": 1440},
            },
        },
        "EP001-S015": {
            "producer": "f3_rig",
            "seed": 1015,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural BTS interior"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 250},
                "camera": {"x_from": 0, "x_to": -20, "zoom_from": 1.04, "zoom_to": 1.12},
                "actors": [
                    {"id": "fahsai", "outfit": "09", "head": "09A", "expression": "worry", "action": "idleBreath", "x": 310, "y": 1590, "scale": 1.34, "props": ["phone_right"]},
                    {"id": "orange", "outfit": "26", "head": "26A", "expression": "worry", "action": "idleBreath", "x": 570, "y": 1500, "scale": 1.18},
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zIdleHunch", "x": 740, "y": 1490, "scale": 1.18, "flip": True},
                ],
                "crowd": {"count": 8, "seed": 1015, "exclude_outfits": ["02", "09", "26"], "mode": "commute_dense", "y_min": 1260, "y_max": 1430},
            },
        },
        "EP001-S016": {
            "producer": "f3_rig",
            "seed": 1016,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + procedural BTS interior"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 240, "tint": "rgba(10, 32, 38, 0.20)"},
                "camera": {"x_from": 0, "x_to": 0, "zoom_from": 1.14, "zoom_to": 1.34},
                "actors": [
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zAlertTurn", "x": 560, "y": 1540, "scale": 1.42},
                    {"id": "orange", "outfit": "26", "head": "26A", "expression": "shock", "action": "idleBreath", "x": 280, "y": 1610, "scale": 1.36},
                ],
            },
        },
        "EP001-S017": {
            "producer": "f3_rig",
            "seed": 1017,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + locked INF-001 left_forearm staging"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 250, "tint": "rgba(90, 22, 18, 0.14)"},
                "camera": {"x_from": 0, "x_to": -20, "zoom_from": 1.08, "zoom_to": 1.22, "shake_px": 5},
                "actors": [
                    # Z01 slow bite lunge -> Orange INF-001 recoils with LOCKED anatomical left_forearm injury!
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zBiteLunge", "x": 620, "x_to": 545, "y": 1540, "scale": 1.32, "flip": True},
                    {"id": "orange", "outfit": "26", "head": "26A", "expression": "shock", "action": "hurtStagger", "x": 420, "x_to": 340, "y": 1560, "scale": 1.32, "injury_dressing": "left_forearm"},
                ],
                "crowd": {"count": 8, "seed": 1017, "exclude_outfits": ["02", "26"], "mode": "panic_scatter", "react_start_frame": 36, "threat_x": 540, "exit_dir": "away_from_threat", "y_min": 1260, "y_max": 1440},
            },
        },
        "EP001-S018": {
            "producer": "f3_rig",
            "seed": 1018,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + Minimal P7 staggered panic crowd"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 260},
                "camera": {"x_from": 15, "x_to": -30, "zoom_from": 1.0, "zoom_to": 1.08, "shake_px": 3},
                "actors": [
                    {"id": "ton", "outfit": "02", "head": "02A", "expression": "shock", "action": "hurtStagger", "x": 350, "x_to": 260, "y": 1590, "scale": 1.32, "lip_sync": True},
                    {"id": "daniel", "outfit": "W09", "head": "T09", "expression": "fear", "action": "hurtStagger", "x": 760, "x_to": 850, "y": 1560, "scale": 1.26, "flip": True},
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zWalkReach", "x": 540, "x_to": 500, "y": 1430, "scale": 1.08, "flip": True},
                ],
                "crowd": {"count": 14, "seed": 1018, "exclude_outfits": ["02", "W09"], "mode": "panic_scatter", "react_start_frame": 16, "wave_spread_frames": 24, "threat_x": 540, "exit_dir": "away_from_threat", "exit_speed": 135, "y_min": 1250, "y_max": 1520},
            },
        },
        "EP001-S019": {
            "producer": "f3_rig",
            "seed": 1019,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + locked INF-002 right_hand_dorsum staging"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 260, "tint": "rgba(80, 20, 18, 0.12)"},
                "camera": {"x_from": -15, "x_to": 25, "zoom_from": 1.06, "zoom_to": 1.18, "shake_px": 4},
                "actors": [
                    # Orange separates left; Gray INF-002 pushes in & receives LOCKED right_hand_dorsum bite!
                    {"id": "orange", "outfit": "26", "head": "26A", "expression": "fear", "action": "walkBrisk", "x": 320, "x_to": 170, "y": 1580, "scale": 1.28, "flip": True, "injury_dressing": "left_forearm"},
                    {"id": "gray", "outfit": "W08", "head": "T08", "expression": "strain", "action": "pushForce", "x": 520, "x_to": 480, "y": 1560, "scale": 1.30, "injury_dressing": "right_hand_dorsum"},
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zBiteLunge", "x": 690, "x_to": 615, "y": 1545, "scale": 1.28, "flip": True},
                ],
                "crowd": {"count": 8, "seed": 1019, "exclude_outfits": ["02", "26", "W08"], "mode": "commute_dense", "y_min": 1260, "y_max": 1430},
            },
        },
        "EP001-S020": {
            "producer": "f3_rig",
            "seed": 1020,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + generic emergency call staging"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 240},
                "camera": {"x_from": 0, "x_to": 0, "zoom_from": 1.06, "zoom_to": 1.14},
                "actors": [
                    {"id": "caller", "outfit": "13", "head": "13A", "expression": "fear", "action": "waveCall", "x": 520, "y": 1560, "scale": 1.34, "props": ["phone_right"]},
                ],
                "crowd": {"count": 8, "seed": 1020, "exclude_outfits": ["13"], "mode": "commute_dense", "y_min": 1260, "y_max": 1440},
            },
        },
        "EP001-S021": {
            "producer": "f3_rig",
            "seed": 1021,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + Minimal P7 crowd + slow Z01 ZR-01"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 240},
                "camera": {"x_from": 25, "x_to": -25, "zoom_from": 1.0, "zoom_to": 1.06},
                "actors": [
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zWalkDrag", "x": 620, "x_to": 520, "y": 1500, "scale": 1.20, "flip": True},
                    {"id": "ton", "outfit": "02", "head": "02A", "expression": "fear", "action": "hurtStagger", "x": 270, "x_to": 195, "y": 1580, "scale": 1.28},
                    {"id": "daniel", "outfit": "W09", "head": "T09", "expression": "fear", "action": "hurtStagger", "x": 380, "x_to": 300, "y": 1540, "scale": 1.24},
                ],
                "crowd": {"count": 14, "seed": 1021, "exclude_outfits": ["02", "W09"], "mode": "panic_scatter", "react_start_frame": 12, "wave_spread_frames": 20, "threat_x": 600, "exit_dir": "left", "exit_speed": 85, "y_min": 1250, "y_max": 1500},
            },
        },
        "EP001-S022": {
            "producer": "f3_rig",
            "seed": 1022,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + locked INF-003 right_upper_arm staging"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 180, "tint": "rgba(85, 22, 20, 0.14)"},
                "camera": {"x_from": -15, "x_to": 20, "zoom_from": 1.06, "zoom_to": 1.18, "shake_px": 4},
                "actors": [
                    # Blue INF-003 receives LOCKED right_upper_arm bite; Gray assists rescue pull
                    {"id": "blue", "outfit": "W16", "head": "T16", "expression": "shock", "action": "hurtStagger", "x": 470, "x_to": 370, "y": 1560, "scale": 1.30, "injury_dressing": "right_upper_arm"},
                    {"id": "z01", "outfit": "02", "head": "Z02", "zombie": True, "action": "zBiteLunge", "x": 660, "x_to": 585, "y": 1540, "scale": 1.28, "flip": True},
                    {"id": "gray", "outfit": "W08", "head": "T08", "expression": "strain", "action": "pushForce", "x": 280, "x_to": 220, "y": 1580, "scale": 1.26, "injury_dressing": "right_hand_dorsum"},
                ],
                "crowd": {"count": 8, "seed": 1022, "exclude_outfits": ["02", "W08", "W16"], "mode": "commute_dense", "y_min": 1260, "y_max": 1430},
            },
        },
        "EP001-S023": {
            "producer": "f3_rig",
            "seed": 1023,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + decelerating BTS interior + sliding doors"},
            "params": {
                "scene": {"preset": "bts_interior", "train_speed": 45, "door_open": [0.0, 1.0], "route_text": "PHROM PHONG  ·  สถานีพร้อมพงษ์ (17:50)"},
                "camera": {"x_from": 0, "x_to": 0, "zoom_from": 1.0, "zoom_to": 1.08},
                "actors": [
                    {"id": "ton", "outfit": "02", "head": "02A", "expression": "fear", "action": "walkBrisk", "x": 270, "x_to": 480, "y": 1560, "scale": 1.28},
                    {"id": "daniel", "outfit": "W09", "head": "T09", "expression": "fear", "action": "walkBrisk", "x": 800, "x_to": 590, "y": 1550, "scale": 1.26, "flip": True},
                ],
                "crowd": {"count": 10, "seed": 1023, "exclude_outfits": ["02", "W09"], "mode": "board_train", "y_min": 1260, "y_max": 1490},
            },
        },
        "EP001-S024": {
            "producer": "f3_rig",
            "seed": 1024,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + P7 Crowd + procedural Phrom Phong platform"},
            "params": {
                "scene": {"preset": "bts_platform_phrom_phong", "clock_text": "17:50  ·  ชานชาลา 1 (พร้อมพงษ์)", "train_present": True},
                "camera": {"x_from": -35, "x_to": 35, "zoom_from": 1.0, "zoom_to": 1.05},
                "actors": [
                    # Z01 stays inside train doorway (far background, slow idle hunch!)
                    {"id": "z01_inside", "outfit": "02", "head": "Z02", "zombie": True, "action": "zIdleHunch", "x": 540, "y": 1255, "scale": 0.78},
                    {"id": "ton", "outfit": "02", "head": "02A", "expression": "fear", "action": "runPanic", "x": 440, "x_to": 130, "y": 1580, "scale": 1.26, "flip": True},
                    {"id": "orange", "outfit": "26", "head": "26A", "expression": "worry", "action": "walkSlow", "x": 620, "x_to": 830, "y": 1560, "scale": 1.24, "injury_dressing": "left_forearm"},
                    {"id": "gray", "outfit": "W08", "head": "T08", "expression": "strain", "action": "walkSlow", "x": 490, "x_to": 330, "y": 1500, "scale": 1.18, "flip": True, "injury_dressing": "right_hand_dorsum"},
                    {"id": "blue", "outfit": "W16", "head": "T16", "expression": "cry", "action": "walkSlow", "x": 580, "x_to": 720, "y": 1490, "scale": 1.16, "injury_dressing": "right_upper_arm"},
                ],
                "crowd": {"count": 14, "seed": 1024, "exclude_outfits": ["02", "26", "W08", "W16"], "mode": "platform_evac", "react_start_frame": 10, "wave_spread_frames": 18, "threat_x": 540, "exit_dir": "away_from_threat", "exit_speed": 185, "y_min": 1270, "y_max": 1640},
            },
        },
        "EP001-S025": {
            "producer": "f3_rig",
            "seed": 1025,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + Phrom Phong security response"},
            "params": {
                "scene": {"preset": "bts_platform_phrom_phong", "clock_text": "17:51  ·  เจ้าหน้าที่กั้นพื้นที่", "train_present": True},
                "camera": {"x_from": -20, "x_to": 20, "zoom_from": 1.02, "zoom_to": 1.08},
                "actors": [
                    {"id": "st01", "outfit": "05", "head": "05A", "expression": "anger", "action": "waveCall", "x": 420, "y": 1560, "scale": 1.32, "props": ["radio"]},
                    {"id": "st02", "outfit": "05", "head": "05B", "expression": "worry", "action": "walkBrisk", "x": 740, "x_to": 610, "y": 1540, "scale": 1.28, "flip": True},
                ],
                "crowd": {"count": 10, "seed": 1025, "exclude_outfits": ["05"], "mode": "platform_evac", "react_start_frame": 0, "exit_dir": "left", "exit_speed": 140, "y_min": 1260, "y_max": 1490},
            },
        },
        "EP001-S026": {
            "producer": "f3_rig",
            "seed": 1026,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + locked INF-001 left_forearm + right phone"},
            "params": {
                "scene": {"preset": "platform_stairs", "sign_text": "ทางออก 2  EXIT  ↓  (17:54)"},
                "camera": {"x_from": -35, "x_to": 35, "zoom_from": 1.02, "zoom_to": 1.10},
                "actors": [
                    # LOCKED CONTINUITY: left_forearm dressing + phone in RIGHT hand + still HUMAN!
                    {
                        "id": "orange",
                        "outfit": "26",
                        "head": "26A",
                        "expression": "worry",
                        "action": "walk",
                        "x": 340,
                        "x_to": 710,
                        "y": 1560,
                        "scale": 1.32,
                        "injury_dressing": "left_forearm",
                        "props": ["phone_right"],
                        "lip_sync": True,
                    }
                ],
                "crowd": {"count": 6, "seed": 1026, "exclude_outfits": ["26"], "mode": "board_train", "y_min": 1260, "y_max": 1440},
            },
        },
        "EP001-S027": {
            "producer": "f3_rig",
            "seed": 1027,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + locked INF-002/INF-003 dressings"},
            "params": {
                "scene": {"preset": "bts_platform_phrom_phong", "clock_text": "17:55  ·  จุดปฐมพยาบาล", "train_present": False},
                "camera": {"x_from": -15, "x_to": 15, "zoom_from": 1.04, "zoom_to": 1.10},
                "actors": [
                    # Both seated, dressed on locked anatomical sites, still HUMAN!
                    {"id": "gray", "outfit": "W08", "head": "T08", "expression": "worry", "action": "chair", "x": 360, "y": 1560, "scale": 1.28, "injury_dressing": "right_hand_dorsum"},
                    {"id": "blue", "outfit": "W16", "head": "T16", "expression": "cry", "action": "chair", "x": 720, "y": 1560, "scale": 1.26, "flip": True, "injury_dressing": "right_upper_arm"},
                    {"id": "st01", "outfit": "05", "head": "05A", "expression": "worry", "action": "idleBreath", "x": 540, "y": 1490, "scale": 1.18, "props": ["radio"]},
                ],
            },
        },
        "EP001-S028": {
            "producer": "custom_html",
            "seed": 1028,
            "provenance": {"status": "OWN_ORIGINAL", "source": "episodes/EP001/custom/s028_aunt_phone.html"},
            "params": {"html": "episodes/EP001/custom/s028_aunt_phone.html"},
        },
        "EP001-S029": {
            "producer": "f3_rig",
            "seed": 1029,
            "provenance": {"status": "OWN_ORIGINAL", "source": "F3Rig + P5 V3 + EP001 cliffhanger (human INF-001 + end cue + fade)"},
            "params": {
                "scene": {"preset": "street_rush_hour", "sign_text": "สุขุมวิท · 18:05", "tint": "rgba(12, 24, 34, 0.24)"},
                "camera": {"x_from": 0, "x_to": 20, "zoom_from": 1.0, "zoom_to": 1.12},
                "actors": [
                    {"id": "orange", "outfit": "26", "head": "26A", "expression": "worry", "action": "walkSlow", "x": 420, "x_to": 630, "y": 1560, "scale": 1.30, "injury_dressing": "left_forearm"}
                ],
                "crowd": {"count": 10, "seed": 1029, "exclude_outfits": ["26"], "mode": "board_train", "y_min": 1260, "y_max": 1490},
            },
        },
    }


def main() -> None:
    vr = json.loads(VOICE_REPORT.read_text(encoding="utf-8"))
    specs = _shot_specs()

    shots: list[dict[str, Any]] = []
    subtitles: list[dict[str, Any]] = []
    audio_cues: list[dict[str, Any]] = []
    time_badges: list[dict[str, Any]] = []

    cursor = 0
    for s_timing in vr["shots"]:
        sid = s_timing["shot_id"]
        dur = int(s_timing["retimed_frames"])
        sp = specs[sid]
        shots.append(
            {
                "shot_id": sid,
                "producer": sp["producer"],
                "duration_frames": dur,
                "seed": sp["seed"],
                "provenance": sp["provenance"],
                "params": sp["params"],
            }
        )

        # Day / Time badge matching Storyboard v1.3 continuity
        num = int(sid.split("S")[1])
        if num <= 2:
            tb = {"day": "DAY 7", "time": "17:45", "loc": "สุขุมวิท"}
        elif num <= 4:
            tb = {"day": "DAY 1", "time": "07:05", "loc": "กรุงเทพฯ"}
        elif num <= 6:
            tb = {"day": "DAY 1", "time": "17:00", "loc": "ออฟฟิศ"}
        elif num == 7:
            tb = {"day": "DAY 1", "time": "17:35", "loc": "สุขุมวิท"}
        elif num <= 10:
            tb = {"day": "DAY 1", "time": "17:45", "loc": "BTS อโศก"}
        elif num <= 23:
            tb = {"day": "DAY 1", "time": "17:47", "loc": "ขบวนรถไฟฟ้า"}
        elif num <= 27:
            tb = {"day": "DAY 1", "time": "17:50", "loc": "BTS พร้อมพงษ์"}
        else:
            tb = {"day": "DAY 1", "time": "18:05", "loc": "กรุงเทพฯ"}

        if time_badges and time_badges[-1]["day"] == tb["day"] and time_badges[-1]["time"] == tb["time"] and time_badges[-1]["loc"] == tb["loc"]:
            time_badges[-1]["end_frame"] = cursor + dur
        else:
            time_badges.append({"start_frame": cursor, "end_frame": cursor + dur, **tb})

        # Add measured voice cues & matching Thai subtitles
        for cue in s_timing["cues"]:
            stem = "dialogue" if cue["mode"] == "CHARACTER_DIALOGUE" else "narration"
            audio_cues.append(
                {
                    "id": cue["id"],
                    "stem": stem,
                    "shot_id": sid,
                    "offset_frames": int(cue["offset_frames"]),
                    "path": cue["wav_path"],
                    "gain_db": 0.0,
                    "provenance": {"status": "OWN_ORIGINAL", "source": "offline espeak-ng scratch VO"},
                }
            )
            speaker_prefix = cue["speaker"] if stem == "dialogue" else ""
            sub_end = min(dur, int(cue["offset_frames"]) + int(cue["duration_frames"]) + 6)
            subtitles.append(
                {
                    "shot_id": sid,
                    "offset_frames": int(cue["offset_frames"]),
                    "duration_frames": max(12, sub_end - int(cue["offset_frames"])),
                    "speaker": speaker_prefix,
                    "text": cue["text"],
                }
            )
        cursor += dur

    total_frames = cursor

    # Subtle ambience & SFX cues anchored by shot_id
    audio_cues.extend(
        [
            {"id": "amb_full_bed", "stem": "ambience", "start_frame": 0, "synth": "crowd_rumble", "duration_frames": total_frames, "gain_db": -22.0, "provenance": {"status": "OWN_ORIGINAL"}},
            {"id": "sfx_s004_alarm", "stem": "sfx", "shot_id": "EP001-S004", "offset_frames": 4, "synth": "alarm_beep", "duration_frames": 30, "gain_db": -12.0, "provenance": {"status": "OWN_ORIGINAL"}},
            {"id": "sfx_s009_chime", "stem": "sfx", "shot_id": "EP001-S009", "offset_frames": 12, "synth": "bts_chime", "duration_frames": 24, "gain_db": -10.0, "provenance": {"status": "OWN_ORIGINAL"}},
            {"id": "sfx_s017_impact", "stem": "sfx", "shot_id": "EP001-S017", "offset_frames": 30, "synth": "impact", "duration_frames": 24, "gain_db": -8.0, "provenance": {"status": "OWN_ORIGINAL"}},
            {"id": "sfx_s019_impact", "stem": "sfx", "shot_id": "EP001-S019", "offset_frames": 24, "synth": "impact", "duration_frames": 24, "gain_db": -8.0, "provenance": {"status": "OWN_ORIGINAL"}},
            {"id": "sfx_s022_impact", "stem": "sfx", "shot_id": "EP001-S022", "offset_frames": 24, "synth": "impact", "duration_frames": 24, "gain_db": -8.0, "provenance": {"status": "OWN_ORIGINAL"}},
            {"id": "sfx_s023_chime", "stem": "sfx", "shot_id": "EP001-S023", "offset_frames": 18, "synth": "bts_chime", "duration_frames": 24, "gain_db": -10.0, "provenance": {"status": "OWN_ORIGINAL"}},
            {"id": "sfx_s028_buzz", "stem": "sfx", "shot_id": "EP001-S028", "offset_frames": 54, "synth": "phone_buzz", "duration_frames": 18, "gain_db": -11.0, "provenance": {"status": "OWN_ORIGINAL"}},
            {"id": "sfx_s029_stinger", "stem": "sfx", "shot_id": "EP001-S029", "offset_frames": max(0, shots[-1]["duration_frames"] - 48), "synth": "end_stinger", "duration_frames": 48, "gain_db": -9.0, "provenance": {"status": "OWN_ORIGINAL"}},
        ]
    )

    fade_start = total_frames - 24
    end_card_start = total_frames - 48

    manifest = {
        "episode_id": "WIT_S01_EP001_Draft_Animatic",
        "title": "WHAT IF: THAILAND EP001 — ขบวนที่พาเชื้อไปด้วย (Draft Animatic v1.3 Retimed)",
        "storyboard_version": "WIT_S01_EP001_STORYBOARD_v1.3",
        "build_mode": "draft",
        "fps": 24,
        "resolution": [1080, 1920],
        "shots": shots,
        "overlays": {
            "draft_banner": "DRAFT ANIMATIC — CHECKPOINT 2 REVIEW ONLY",
            "disclaimer": "เรื่องสมมติเพื่อความบันเทิง",
            "show_shot_stamp": True,
            "safe_bottom_px": 270,
            "opening_title": {
                "start_frame": 0,
                "end_frame": 72,
                "title": "WHAT IF: THAILAND",
                "subtitle": "เมื่อซอมบี้บุกประเทศไทย",
            },
            "end_card": {
                "start_frame": end_card_start,
                "end_frame": fade_start,
                "kicker": "EP002 NEXT",
                "title": "แชร์ก่อน วิ่งทีหลัง",
                "subtitle": "WHAT IF: THAILAND",
            },
            "time_badges": time_badges,
        },
        "subtitles": subtitles,
        "audio": {
            "bed_duck_db": -11.0,
            "fade_out_frames": 24,
            "cues": audio_cues,
        },
        "qc": {
            "intentional_black_ranges": [
                {
                    "start_frame": fade_start,
                    "end_frame": total_frames,
                    "apply_fade": True,
                    "fade_type": "out",
                    "reason": "Planned S029 final 1-second fade to black after 2s end cue",
                }
            ],
            "allow_static_ranges": [],
        },
    }

    OUT_MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_MANIFEST} ({len(shots)} shots, {total_frames} frames = {total_frames/24:.2f}s)")


if __name__ == "__main__":
    main()
