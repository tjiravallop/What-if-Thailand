#!/usr/bin/env python3
"""Universal Audio Library — Motion & Event -> Sound ID Selector (INT-GAP-04 Hardened).

Capabilities:
1. Surface-first selection for foot_contact and turn_pivot, then speed/force-scaled dynamics.
2. Direct `turn_pivot` support using frame, actor, foot, part, surface, speed_mps, and motion.
   Dry surfaces NEVER auto-select wet-tile sound (FT_SHOE_SCUFF_WET_TILE is restricted to wet surfaces).
3. Separate body fall impact (IMP_BODY_FALL_IMPACT, prototype DSP / ADAPT) from camera bump (IMP_CAMERA_BUMP).
4. Cross-type anti-duplication guard across turn_pivot / scuff / foot_contact per actor,
   plus per-actor hold_windows dict with full backward compatibility for legacy list.

internalOnly = True; commercial_license_approved = False; zero paid APIs.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

CATALOG_PATH = Path(__file__).resolve().parent / "CATALOG.json"
FPS = 24

SURFACE_TO_FOOTSTEP = {
    "street_asphalt": ("FT_STREET_RUN_ASPHALT", "asphalt", 0.46),
    "asphalt": ("FT_STREET_RUN_ASPHALT", "asphalt", 0.46),
    "train_floor": ("FT_TRAIN_FLOOR_VINYL", "train_floor", 0.44),
    "landing_tile": ("FT_LANDING_TILE_RUBBER", "landing", 0.48),
    "concrete_stairs": ("FT_CONCRETE_STAIRS_RUBBER", "concrete", 0.42),
}

DRY_PIVOT_BASE_WEIGHT = {
    "street_asphalt": 0.40,
    "asphalt": 0.40,
    "concrete_stairs": 0.38,
    "landing_tile": 0.34,
    "train_floor": 0.30,
}

GROUND_CONTACT_TYPES = {"turn_pivot", "scuff", "foot_contact"}
EVENT_PRIORITY = {
    "brake_stop": 0,
    "turn_pivot": 0,
    "fall_impact": 0,
    "scuff": 1,
    "foot_contact": 2,
    "camera_bump": 2,
    "cloth": 3,
}


def load_catalog() -> dict[str, dict[str, Any]]:
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return {item["sound_id"]: item for item in data["items"]}


def _is_wet_surface(surface: str, event: dict[str, Any]) -> bool:
    if event.get("wet") is True:
        return True
    tokens = set((surface or "").lower().replace("-", "_").split("_"))
    return bool(tokens & {"wet", "puddle", "rain", "rainy", "soaked", "slick"})


def _speed_tier(speed: float) -> str:
    if speed >= 2.8:
        return "sprint"
    if speed >= 1.8:
        return "jog"
    return "walk"


def _weight_to_gain_db(weight: float) -> float:
    return round(20.0 * math.log10(max(0.05, weight)), 2)


def select_sound(event: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Select (sound_id, params) from a motion/scene event."""
    etype = event["type"]
    surface = str(event.get("surface", "concrete_stairs"))
    speed = float(event.get("speed_mps", 1.2))
    pan = float(event.get("pan", 0.0))
    foot = str(event.get("foot", ""))
    part = str(event.get("part", ""))
    motion = str(event.get("motion", ""))
    is_wet = _is_wet_surface(surface, event)

    if etype == "foot_contact":
        sound_id, material, base_weight = SURFACE_TO_FOOTSTEP.get(
            surface, ("FT_CONCRETE_STAIRS_RUBBER", "concrete", 0.42)
        )
        slope_deg = float(event["slope_angle"]) if "slope_angle" in event and event["slope_angle"] is not None else 0.0
        slope_delta = -0.004 * slope_deg  # downhill (<0) slightly heavier heel load; uphill (>0) slightly lighter
        weight = round(min(0.95, max(0.20, base_weight + max(0.0, speed - 1.0) * 0.085 + slope_delta)), 3)
        attack_scale = round(max(0.65, 1.0 - max(0.0, speed - 1.2) * 0.075), 3)
        params: dict[str, Any] = {
            "surface": surface,
            "material": material,
            "articulation": "foot_contact",
            "wet_surface": is_wet,
            "foot": foot,
            "part": part,
            "motion": motion,
            "speed_mps": round(speed, 3),
            "pace_tier": _speed_tier(speed),
            "weight": weight,
            "gain_db": _weight_to_gain_db(weight),
            "attack_scale": attack_scale,
            "pan": pan,
        }
        terrain = {
            k: event[k]
            for k in ("ground_height", "step_index", "slope_angle", "terrain_segment")
            if k in event and event[k] is not None
        }
        if terrain:
            params["terrain"] = terrain
        for k in ("env_preset", "distance_m", "obstruction"):
            if k in event and event[k] is not None:
                params[k] = event[k]
        return sound_id, params

    if etype == "turn_pivot":
        # Reuse existing catalog sounds first; NEVER auto-select wet-tile sound on dry surfaces.
        heel_bonus = 0.06 if "heel" in part.lower() else 0.0
        force_scale = min(0.42, max(0.0, speed) * 0.18)
        if is_wet:
            weight = round(min(0.86, 0.36 + force_scale + heel_bonus), 3)
            return "FT_SHOE_SCUFF_WET_TILE", {
                "surface": surface,
                "material": "wet_tile",
                "articulation": "turn_pivot",
                "wet_surface": True,
                "foot": foot,
                "part": part,
                "motion": motion,
                "speed_mps": round(speed, 3),
                "dur_s": round(max(0.11, 0.19 - min(0.06, speed * 0.02)), 3),
                "weight": weight,
                "gain_db": _weight_to_gain_db(weight),
                "pan": pan,
            }

        sound_id, material, _ = SURFACE_TO_FOOTSTEP.get(
            surface, ("FT_CONCRETE_STAIRS_RUBBER", "concrete", 0.42)
        )
        base_w = DRY_PIVOT_BASE_WEIGHT.get(surface, 0.36)
        weight = round(min(0.85, max(0.25, base_w + force_scale + heel_bonus)), 3)
        return sound_id, {
            "surface": surface,
            "material": material,
            "articulation": "turn_pivot",
            "wet_surface": False,
            "foot": foot,
            "part": part,
            "motion": motion,
            "speed_mps": round(speed, 3),
            "dur_s": round(max(0.10, 0.17 - min(0.05, speed * 0.02)), 3),
            "weight": weight,
            "gain_db": _weight_to_gain_db(weight),
            "pan": pan,
        }

    if etype == "brake_stop":
        return "FT_HEEL_PLANT_BRAKE", {
            "surface": surface,
            "material": "heel_plant",
            "articulation": "brake_stop",
            "wet_surface": is_wet,
            "foot": foot,
            "part": part,
            "motion": motion,
            "speed_mps": round(speed, 3),
            "weight": 0.84,
            "gain_db": _weight_to_gain_db(0.84),
            "pan": pan,
        }

    if etype == "scuff":
        if is_wet:
            return "FT_SHOE_SCUFF_WET_TILE", {
                "surface": surface,
                "material": "wet_tile",
                "articulation": "scuff",
                "wet_surface": True,
                "foot": foot,
                "part": part,
                "motion": motion,
                "dur_s": 0.16,
                "weight": 0.50,
                "gain_db": _weight_to_gain_db(0.50),
                "pan": pan,
            }
        sound_id, material, _ = SURFACE_TO_FOOTSTEP.get(
            surface, ("FT_CONCRETE_STAIRS_RUBBER", "concrete", 0.42)
        )
        return sound_id, {
            "surface": surface,
            "material": material,
            "articulation": "scuff",
            "wet_surface": False,
            "foot": foot,
            "part": part,
            "motion": motion,
            "dur_s": 0.14,
            "weight": 0.42,
            "gain_db": _weight_to_gain_db(0.42),
            "pan": pan,
        }

    if etype == "fall_impact":
        return "IMP_BODY_FALL_IMPACT", {
            "surface": surface,
            "part": part or "body",
            "motion": motion,
            "dur_s": 0.26,
            "weight": 0.88,
            "gain_db": _weight_to_gain_db(0.88),
            "pan": pan,
            "prototype_dsp": True,
            "requires_recorded_upgrade_for_final": True,
        }

    if etype == "camera_bump":
        return "IMP_CAMERA_BUMP", {
            "dur_s": 0.18,
            "freq_hz": 62.0,
            "weight": 0.78,
            "gain_db": _weight_to_gain_db(0.78),
            "pan": pan,
        }

    if etype == "cloth":
        return "FL_CLOTH_MOVEMENT_RUSTLE", {"dur_s": 0.24, "amp": 0.14, "pan": pan}

    raise ValueError(f"Unsupported event type: {etype}")


def _windows_for_actor(
    hold_windows: list[tuple[int, int]] | list[list[int]] | dict[str, list[tuple[int, int]] | list[list[int]]] | None,
    actor: str,
) -> list[tuple[int, int]]:
    if not hold_windows:
        return []
    if isinstance(hold_windows, dict):
        wins = list(hold_windows.get(actor, [])) + list(hold_windows.get("*", []))
        return [(int(a), int(b)) for a, b in wins]
    return [(int(a), int(b)) for a, b in hold_windows]


def resolve_timeline(
    events: list[dict[str, Any]],
    hold_windows: list[tuple[int, int]] | list[list[int]] | dict[str, list[tuple[int, int]] | list[list[int]]] | None = None,
    min_step_gap_frames: int = 4,
) -> dict[str, Any]:
    """Resolve motion events into deduplicated audio cues with per-actor anti-collision checks."""
    catalog = load_catalog()
    last_ground_contact: dict[str, tuple[int, str]] = {}
    accepted = []
    rejected = []

    ordered = sorted(
        events,
        key=lambda e: (int(e["frame"]), str(e.get("actor", "HERO")), EVENT_PRIORITY.get(e["type"], 9)),
    )

    for ev in ordered:
        frame = int(ev["frame"])
        actor = str(ev.get("actor", "HERO"))
        etype = ev["type"]

        # Guard 1: Block ground-contact events (foot_contact/turn_pivot/scuff) during hold windows
        actor_holds = _windows_for_actor(hold_windows, actor)
        if etype in GROUND_CONTACT_TYPES and any(a <= frame < b for a, b in actor_holds):
            rejected.append({"event": ev, "reason": f"BLOCKED_IN_HOLD_WINDOW (actor={actor}, type={etype})"})
            continue

        # Guard 2: Cross-type anti-duplication across turn_pivot / scuff / foot_contact per actor
        if etype in GROUND_CONTACT_TYPES:
            prev = last_ground_contact.get(actor)
            if prev is not None and (frame - prev[0]) < min_step_gap_frames:
                rejected.append({
                    "event": ev,
                    "reason": f"DUPLICATE_GROUND_CONTACT_GAP<{min_step_gap_frames}f (actor={actor}, type={etype}, prev={prev[0]}:{prev[1]})",
                })
                continue
            last_ground_contact[actor] = (frame, etype)

        sound_id, params = select_sound(ev)
        meta = catalog[sound_id]
        accepted.append({
            "frame": frame,
            "time_sec": round(frame / FPS, 3),
            "actor": actor,
            "type": etype,
            "motion": ev.get("motion", ""),
            "foot": ev.get("foot", ""),
            "part": ev.get("part", ""),
            "sound_id": sound_id,
            "bus": meta["bus"],
            "catalog_status": meta["status"],
            "source_type": meta["source_type"],
            "internalOnly": True,
            "commercial_license_approved": False,
            "params": params,
        })

    return {
        "fps": FPS,
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
        "hold_windows_mode": "per_actor_dict" if isinstance(hold_windows, dict) else "legacy_global_list",
        "internalOnly": True,
        "commercial_license_approved": False,
        "accepted": accepted,
        "rejected": rejected,
    }
