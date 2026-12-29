#!/usr/bin/env python3
"""Universal Audio Library Phase 2.1 — Motion & Event -> Sound ID Selector with Anti-Duplication Guard.

Fixes integrated with 03 Motion @ d376b10:
1. Surface-first selection for foot_contact, then speed-scaled dynamics (walk/jog/sprint).
2. Separate body fall impact (IMP_BODY_FALL_IMPACT, prototype DSP / ADAPT) from camera bump (IMP_CAMERA_BUMP).
3. Per-actor hold_windows dict (multi-actor concurrent support) with full backward compatibility for legacy list.

Prototype DSP only; does NOT auto-approve commercial licensing and does NOT call paid APIs.
"""
from __future__ import annotations

import json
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


def load_catalog() -> dict[str, dict[str, Any]]:
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return {item["sound_id"]: item for item in data["items"]}


def _speed_tier(speed: float) -> str:
    if speed >= 2.8:
        return "sprint"
    if speed >= 1.8:
        return "jog"
    return "walk"


def select_sound(event: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Select (sound_id, params) from a motion/scene event."""
    etype = event["type"]
    surface = event.get("surface", "concrete_stairs")
    speed = float(event.get("speed_mps", 1.2))
    pan = float(event.get("pan", 0.0))

    if etype == "foot_contact":
        sound_id, material, base_weight = SURFACE_TO_FOOTSTEP.get(
            surface, ("FT_CONCRETE_STAIRS_RUBBER", "concrete", 0.42)
        )
        weight = round(min(0.92, base_weight + max(0.0, speed - 1.0) * 0.085), 3)
        attack_scale = round(max(0.65, 1.0 - max(0.0, speed - 1.2) * 0.075), 3)
        return sound_id, {
            "surface": surface,
            "material": material,
            "speed_mps": round(speed, 3),
            "pace_tier": _speed_tier(speed),
            "weight": weight,
            "attack_scale": attack_scale,
            "pan": pan,
        }

    if etype == "brake_stop":
        return "FT_HEEL_PLANT_BRAKE", {
            "surface": surface,
            "material": "heel_plant",
            "speed_mps": round(speed, 3),
            "weight": 0.84,
            "pan": pan,
        }

    if etype == "scuff":
        return "FT_SHOE_SCUFF_WET_TILE", {"surface": surface, "dur_s": 0.16, "pan": pan}

    if etype == "fall_impact":
        return "IMP_BODY_FALL_IMPACT", {
            "surface": surface,
            "part": event.get("part", "body"),
            "dur_s": 0.26,
            "weight": 0.88,
            "pan": pan,
            "prototype_dsp": True,
            "requires_recorded_upgrade_for_final": True,
        }

    if etype == "camera_bump":
        return "IMP_CAMERA_BUMP", {"dur_s": 0.18, "freq_hz": 62.0, "weight": 0.78, "pan": pan}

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
    # Backward-compatible legacy list applies to all actors
    return [(int(a), int(b)) for a, b in hold_windows]


def resolve_timeline(
    events: list[dict[str, Any]],
    hold_windows: list[tuple[int, int]] | list[list[int]] | dict[str, list[tuple[int, int]] | list[list[int]]] | None = None,
    min_step_gap_frames: int = 4,
) -> dict[str, Any]:
    """Resolve motion events into deduplicated audio cues with per-actor anti-collision checks."""
    catalog = load_catalog()
    last_step_frame: dict[str, int] = {}
    accepted = []
    rejected = []

    for ev in sorted(events, key=lambda e: (int(e["frame"]), str(e.get("actor", "HERO")))):
        frame = int(ev["frame"])
        actor = str(ev.get("actor", "HERO"))
        etype = ev["type"]

        # Guard 1: Block footsteps during actor-specific (or legacy global) hold windows
        actor_holds = _windows_for_actor(hold_windows, actor)
        if etype == "foot_contact" and any(a <= frame < b for a, b in actor_holds):
            rejected.append({"event": ev, "reason": f"BLOCKED_IN_HOLD_WINDOW (actor={actor})"})
            continue

        # Guard 2: Block duplicate footsteps within min_step_gap_frames for same actor
        if etype == "foot_contact":
            prev = last_step_frame.get(actor)
            if prev is not None and (frame - prev) < min_step_gap_frames:
                rejected.append({"event": ev, "reason": f"DUPLICATE_STEP_GAP<{min_step_gap_frames}f (actor={actor}, prev={prev})"})
                continue
            last_step_frame[actor] = frame

        sound_id, params = select_sound(ev)
        meta = catalog[sound_id]
        accepted.append({
            "frame": frame,
            "time_sec": round(frame / FPS, 3),
            "actor": actor,
            "type": etype,
            "motion": ev.get("motion", ""),
            "part": ev.get("part", ""),
            "sound_id": sound_id,
            "bus": meta["bus"],
            "catalog_status": meta["status"],
            "source_type": meta["source_type"],
            "commercial_license_approved": False,
            "params": params,
        })

    return {
        "fps": FPS,
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
        "hold_windows_mode": "per_actor_dict" if isinstance(hold_windows, dict) else "legacy_global_list",
        "commercial_license_approved": False,
        "accepted": accepted,
        "rejected": rejected,
    }
