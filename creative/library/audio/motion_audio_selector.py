#!/usr/bin/env python3
"""Universal Audio Library Phase 2 — Motion & Event -> Sound ID Selector with Anti-Duplication Guard.

Maps foot_contact, impact, surface, and actor speed to Sound IDs from CATALOG.json.
Prototype DSP only; does NOT auto-approve commercial licensing and does NOT call paid APIs.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

CATALOG_PATH = Path(__file__).resolve().parent / "CATALOG.json"
FPS = 24


def load_catalog() -> dict[str, dict[str, Any]]:
    data = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    return {item["sound_id"]: item for item in data["items"]}


def select_sound(event: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    """Select (sound_id, params) from a motion/scene event."""
    etype = event["type"]
    surface = event.get("surface", "concrete_stairs")
    speed = float(event.get("speed_mps", 1.2))
    pan = float(event.get("pan", 0.0))

    if etype == "foot_contact":
        if speed >= 2.2:
            return "FT_STREET_RUN_ASPHALT", {"material": "asphalt", "weight": min(0.85, 0.45 + speed * 0.1), "pan": pan}
        if surface == "train_floor":
            return "FT_TRAIN_FLOOR_VINYL", {"material": "train_floor", "weight": 0.44, "pan": pan}
        if surface == "landing_tile":
            return "FT_LANDING_TILE_RUBBER", {"material": "landing", "weight": 0.50, "pan": pan}
        return "FT_CONCRETE_STAIRS_RUBBER", {"material": "concrete", "weight": 0.42, "pan": pan}

    if etype == "brake_stop":
        return "FT_HEEL_PLANT_BRAKE", {"material": "heel_plant", "weight": 0.82, "pan": pan}

    if etype == "scuff":
        return "FT_SHOE_SCUFF_WET_TILE", {"dur_s": 0.16, "pan": pan}

    if etype == "fall_impact":
        return "IMP_CAMERA_BUMP", {"dur_s": 0.22, "freq_hz": 58.0, "weight": 0.88, "pan": pan, "prototype_sub_for": "IMP_BODY_FALL_GLASS_CRACK"}

    if etype == "cloth":
        return "FL_CLOTH_MOVEMENT_RUSTLE", {"dur_s": 0.24, "amp": 0.14, "pan": pan}

    raise ValueError(f"Unsupported event type: {etype}")


def resolve_timeline(
    events: list[dict[str, Any]],
    hold_windows: list[tuple[int, int]] | None = None,
    min_step_gap_frames: int = 4,
) -> dict[str, Any]:
    """Resolve motion events into deduplicated audio cues with anti-collision checks."""
    catalog = load_catalog()
    hold_windows = hold_windows or []
    last_step_frame: dict[str, int] = {}
    accepted = []
    rejected = []

    for ev in sorted(events, key=lambda e: int(e["frame"])):
        frame = int(ev["frame"])
        actor = ev.get("actor", "HERO")
        etype = ev["type"]

        # Guard 1: Block footsteps during stationary / hold windows
        if etype == "foot_contact" and any(a <= frame < b for a, b in hold_windows):
            rejected.append({"event": ev, "reason": "BLOCKED_IN_HOLD_WINDOW"})
            continue

        # Guard 2: Block duplicate footsteps within min_step_gap_frames for same actor
        if etype == "foot_contact":
            prev = last_step_frame.get(actor)
            if prev is not None and (frame - prev) < min_step_gap_frames:
                rejected.append({"event": ev, "reason": f"DUPLICATE_STEP_GAP<{min_step_gap_frames}f (prev={prev})"})
                continue
            last_step_frame[actor] = frame

        sound_id, params = select_sound(ev)
        meta = catalog[sound_id]
        accepted.append({
            "frame": frame,
            "time_sec": round(frame / FPS, 3),
            "actor": actor,
            "type": etype,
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
        "commercial_license_approved": False,
        "accepted": accepted,
        "rejected": rejected,
    }


if __name__ == "__main__":
    sample = [
        {"frame": 10, "actor": "G03", "type": "foot_contact", "surface": "concrete_stairs", "speed_mps": 1.2},
        {"frame": 11, "actor": "G03", "type": "foot_contact", "surface": "concrete_stairs", "speed_mps": 1.2},
        {"frame": 25, "actor": "G03", "type": "brake_stop", "surface": "landing_tile", "speed_mps": 0.0},
        {"frame": 30, "actor": "G03", "type": "foot_contact", "surface": "landing_tile", "speed_mps": 0.0},
    ]
    print(json.dumps(resolve_timeline(sample, hold_windows=[(26, 39)]), ensure_ascii=False, indent=2))
