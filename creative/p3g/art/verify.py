#!/usr/bin/env python3
"""Offline verifier for P3-G 02 Art deliverables (creative/p3g/art/)."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
ART_DIR = Path(__file__).resolve().parent


def check(cond: bool, msg: str, errors: list[str]) -> None:
    if not cond:
        errors.append(msg)


def main() -> int:
    errors: list[str] = []

    blockout = json.loads((ART_DIR / "ASOK_BLOCKOUT_SPEC.json").read_text(encoding="utf-8"))
    props = json.loads((ART_DIR / "PROP_CONTINUITY_SPEC.json").read_text(encoding="utf-8"))
    ledger = json.loads((ART_DIR / "ASSET_REUSE_LEDGER.json").read_text(encoding="utf-8"))

    p3a = json.loads((ROOT / "creative/environments/stage_25d_art/p3/ASSET_AUDIT.json").read_text(encoding="utf-8"))
    p3e_contract = json.loads((ROOT / "creative/environments/stage_25d_art/p3e/MATERIAL_CONTRACT.json").read_text(encoding="utf-8"))
    p3e_reg = json.loads((ROOT / "creative/environments/stage_25d_art/p3e/REGISTRY.json").read_text(encoding="utf-8"))

    # 1. Check V3 frame ranges (exact 14 requested shots)
    expected_v3 = {
        "S01": (0, 36),
        "S02": (36, 72),
        "S03": (72, 120),
        "S04": (120, 180),
        "S05": (180, 216),
        "S14": (708, 768),
        "S19": (1032, 1104),
        "S20": (1104, 1164),
        "S21": (1164, 1224),
        "S45": (2892, 2952),
        "S46": (2952, 3024),
        "S47": (3024, 3072),
        "S48": (3072, 3192),
        "S49": (3192, 3240),
    }
    shots_found = {s["shot"]: s for s in blockout["shotHandoffTable"]}
    check(set(shots_found.keys()) == set(expected_v3.keys()), f"Shot set mismatch: {set(shots_found) ^ set(expected_v3)}", errors)
    for sid, (st, en) in expected_v3.items():
        if sid in shots_found:
            row = shots_found[sid]
            check(row["code_range"] == [st, en], f"{sid} code_range {row['code_range']} != {[st, en]}", errors)
            check(row["frame_inclusive"] == f"F{st}-{en - 1}", f"{sid} frame_inclusive {row['frame_inclusive']} != F{st}-{en - 1}", errors)
            for req in ("actor_prop_ids", "world_pos_m", "yaw_deg", "contact_or_gaze_point", "must_show", "must_hide", "status"):
                check(req in row, f"{sid} missing field {req}", errors)

    # 2. Check BTS door & platform alignment with bts_layout.js
    door_zone = next(z for z in blockout["zones"] if z["id"] == "zone_door_aperture")
    da = door_zone["anchors"]
    check(da["train_jamb_inner_x"] == 1.40, "door jamb X != 1.40", errors)
    check(da["train_slider_x"] == 1.43, "door slider X != 1.43", errors)
    check(da["platform_edge_x"] == 1.48, "platform edge X != 1.48", errors)
    check(da["psd_barrier_x"] == 1.65, "PSD barrier X != 1.65", errors)
    check(da["clear_width_z"] == [-0.75, 0.75], "door clear Z != [-0.75, 0.75]", errors)
    check(da["clear_height_y"] == 2.05, "door clear height != 2.05", errors)
    check(da["psd_height_y"] == 1.45, "PSD height != 1.45", errors)

    # Check right-handed upper stairs consistency & no colliding column at z=7.20
    deck_zone = next(z for z in blockout["zones"] if z["id"] == "zone_platform_deck")
    check(
        deck_zone["anchors"]["column_z_positions"] == [-2.4, 2.4],
        f"zone_platform_deck column_z_positions {deck_zone['anchors']['column_z_positions']} != [-2.4, 2.4]",
        errors,
    )
    st_zone = next(z for z in blockout["zones"] if z["id"] == "zone_stairs_upper_asok")
    check(
        st_zone["anchors"]["left_down_lane_x"] == blockout["rightHandedStairCorrection"]["upperStairsDownLeftLaneX"] == 5.60,
        "Upper stair right-handed left_down_lane_x mismatch",
        errors,
    )

    # 3. Check prop separation (guard pink radio vs G03 yellow card) & fold lock
    prop_by_id = {p["propId"]: p for p in props["props"]}
    check("prop_guard_radio_pink_tape" in prop_by_id, "Missing prop_guard_radio_pink_tape", errors)
    check("prop_g03_card_yellow_tape" in prop_by_id, "Missing prop_g03_card_yellow_tape", errors)
    radio = prop_by_id["prop_guard_radio_pink_tape"]
    card = prop_by_id["prop_g03_card_yellow_tape"]
    check(radio["ownerActorId"] != card["ownerActorId"], "Radio and Card must have distinct owners", errors)
    check(props["separationRule"]["contrastChecks"]["radioTapeHex"] != props["separationRule"]["contrastChecks"]["cardTapeHex"], "Tape colors must be distinct", errors)
    check(card["foldContinuityLock"]["screenAlignmentTarget_1080x1920"]["normalizedXY"] == [0.45, 0.48], "Fold alignment target must be [0.45, 0.48]", errors)
    check("F742" in card["foldContinuityLock"]["screenAlignmentTarget_1080x1920"]["s14SourceFrame"], "S14 source frame F742 missing", errors)
    check("38f" in card["foldContinuityLock"]["screenAlignmentTarget_1080x1920"]["s47PlaybackRule"], "S47 38f hold missing", errors)
    check(card["ownerActorId"] == "g03_w05_t05", "G03 ownerActorId must be g03_w05_t05", errors)
    check(card["garmentMountAndRigConflict"]["w16OutfitConflictFlagFor00"]["severity"] == "RESOLVED_OWNER_APPROVED_W05_T05", "W05/T05 recast resolution missing", errors)

    # 4. Check Kit/Material/Asset ID preservation against P3-A and P3-E.2
    p3a_kit_ids = [k["id"] for k in p3a["kits"]]
    ledger_kit_ids = [k["kitId"] for k in ledger["kits"]]
    check(ledger_kit_ids == p3a_kit_ids, "Ledger Kit IDs do not match P3-A ASSET_AUDIT.json", errors)

    p3e_mats = {(a["materialId"], a["assetId"]): a["sha256"] for a in p3e_contract["assets"]}
    ledger_mats = {(a["materialId"], a["assetId"]): a["sha256"] for a in ledger["materialAssets"]}
    check(ledger_mats == p3e_mats, "Ledger Material/Asset IDs or SHA256 do not match P3-E.2 MATERIAL_CONTRACT.json", errors)

    reg_by_id = {s["id"]: s for s in p3e_reg["sources"]}
    for item in ledger["existingSourcesChecked"]:
        sid = item["assetId"]
        check(sid in reg_by_id, f"Unknown source ID {sid}", errors)
        if sid in reg_by_id:
            rec = reg_by_id[sid]
            check(item["sha256"] == rec["sha256"], f"SHA mismatch for {sid}", errors)
            check(item["sourceStatus"] == rec["sourceStatus"], f"sourceStatus mismatch for {sid}", errors)
            check(item["rightsFlag"] == rec["rightsFlag"], f"rightsFlag mismatch for {sid}", errors)
        if sid.startswith("T09.") or sid.startswith("T10."):
            check(item["p3gAction"] == "BLOCKED_DO_NOT_USE", f"{sid} must be BLOCKED_DO_NOT_USE", errors)

    # 5. Check rendered reference PNG sheets exist and are valid images
    expected_refs = [
        ("01_asok_blockout_plan.png", (1920, 1200)),
        ("02_prop_guard_radio_pink.png", (1600, 1000)),
        ("03_prop_g03_card_yellow.png", (1600, 1080)),
        ("04_g03_garment_anchors.png", (1600, 1000)),
        ("05_bts_signage_route_ref.png", (1600, 1000)),
    ]
    for fname, exp_size in expected_refs:
        p = ART_DIR / "refs" / fname
        check(p.exists(), f"Missing ref image {p}", errors)
        if p.exists():
            im = Image.open(p)
            check(im.size == exp_size, f"{fname} size {im.size} != {exp_size}", errors)
            check(p.stat().st_size < 1024 * 1024, f"{fname} exceeds 1 MiB ({p.stat().st_size} B)", errors)

    if errors:
        print("FAILED P3-G 02 Art verification:")
        for e in errors:
            print("  -", e)
        return 1

    print(
        f"PASS P3-G 02 Art verify: {len(shots_found)} V3 shots, "
        f"{len(ledger_kit_ids)} kits, {len(ledger_mats)} material assets, "
        f"{len(ledger['existingSourcesChecked'])} audited sources, "
        f"{len(ledger['gapsToCreate'])} gaps, {len(expected_refs)} ref PNGs OK."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
