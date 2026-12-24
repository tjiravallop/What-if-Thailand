#!/usr/bin/env python3
"""Generate an 8-tile blocking preview contact sheet over real EP002 BG plates (incl. T32 + T31 Shot/Reverse-Shot)."""

import json
from pathlib import Path
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[3]
MOTION_DIR = Path(__file__).resolve().parent
BLOCKING = json.loads((MOTION_DIR / "EP002_MOTION_BLOCKING.json").read_text(encoding="utf-8"))
ART = json.loads((REPO / "episodes/EP002/art/EP002_ART_MANIFEST.json").read_text(encoding="utf-8"))

# (shot_id, explicit_bg_override_or_None, label_suffix)
TILES = [
    ("SC01_SH02", "T25", ""),
    ("SC02_SH04", "T30", "L:Taxi+24A R:01A"),
    ("SC02_SH06", "T30", ""),
    ("SC03_SH08", "T28", ""),
    ("SC04_SH12", "T44", ""),
    ("SC05_SH15", "T32", "Front 24A + Mirror"),
    ("SC05_SH15", "T31", "Rear Z ALONE 1300px"),
    ("SC06_SH18", "T34", ""),
]

TILE_W, TILE_H = 270, 480  # 1/4 of 1080x1920
SX, SY = TILE_W / 1080.0, TILE_H / 1920.0
PLATE_CROP_X0 = 260  # center crop of 1600x1920 -> 1080x1920

art_by_id = {s["shot_id"]: s for s in ART["shots"]}
blk_by_id = {s["shot_id"]: s for s in BLOCKING["shots"]}

sheet = Image.new("RGB", (TILE_W * 4, TILE_H * 2), (18, 20, 26))

for idx, (sid, bg_id, suffix) in enumerate(TILES):
    shot = blk_by_id[sid]
    art = art_by_id[sid]
    bg_ref = next((b for b in art["bg_refs"] if b["id"] == bg_id), art["bg_refs"][0])
    bg_path = REPO / f"creative/environments/handoff/{bg_id}/far.png"

    if bg_path.exists():
        im = Image.open(bg_path).convert("RGB")
        if im.size[0] >= 1600:
            im = im.crop((PLATE_CROP_X0, 0, PLATE_CROP_X0 + 1080, 1920))
        tile = im.resize((TILE_W, TILE_H), Image.Resampling.LANCZOS)
    else:
        tile = Image.new("RGB", (TILE_W, TILE_H), (35, 38, 46))

    draw = ImageDraw.Draw(tile)
    anchor = bg_ref.get("anchor", {})
    horizon_y = anchor.get("horizon_y")
    if horizon_y:
        hy = int(horizon_y * SY)
        draw.line([(0, hy), (TILE_W, hy)], fill=(0, 220, 255), width=1)

    # Draw Safe Box outline
    draw.rectangle(
        [int(120 * SX), int(288 * SY), int(780 * SX), int(1040 * SY)],
        outline=(255, 210, 60),
        width=1,
    )

    # Highlight T32 steering wheel & rearview mirror boxes if on T32
    if bg_id == "T32":
        for key, col in [("rearview_mirror_box_plate1600", (255, 110, 255)), ("steering_wheel_box_plate1600", (100, 200, 255))]:
            box = anchor.get(key)
            if box:
                x0, y0, x1, y1 = box
                draw.rectangle(
                    [int((x0 - PLATE_CROP_X0) * SX), int(y0 * SY), int((x1 - PLATE_CROP_X0) * SX), int(y1 * SY)],
                    outline=col,
                    width=2,
                )

    for actor in shot.get("actors", []):
        if actor.get("bg_plate") and actor["bg_plate"] != bg_id:
            continue
        cx = int(actor["x_start"] * SX)
        # For seated cropped interior shots (T31/T32), draw visible upper torso box
        if actor.get("seat_y") and actor.get("visible_upper_px"):
            y_bot = int(actor["seat_y"] * SY)
            y_top = int((actor["seat_y"] - actor["visible_upper_px"]) * SY)
            w = max(36, int((actor["x_range"][1] - actor["x_range"][0]) * SX)) if actor.get("x_range") else 76
        elif actor.get("head_y_range") and bg_id == "T32":
            y_top = int(actor["head_y_range"][0] * SY)
            y_bot = int(1220 * SY)
            w = 72
        else:
            y_bot = int(actor["ground_y"] * SY)
            h = int(actor["char_height_px"] * SY)
            y_top = y_bot - h
            w = max(24, int(h * 0.34))

        color = (255, 90, 90) if actor.get("render_mode") == "F3Scenes.silhouette" else (80, 255, 140)
        draw.rectangle([cx - w // 2, y_top, cx + w // 2, y_bot], outline=color, width=2)
        draw.line([(cx - w // 2 - 4, y_bot), (cx + w // 2 + 4, y_bot)], fill=(255, 255, 255), width=2)
        label = f"{actor['character_id']} {actor['motion_id']}"
        draw.text((max(2, cx - w // 2), max(18, y_top - 12)), label, fill=color)

    draw.rectangle([0, 0, TILE_W, 18], fill=(0, 0, 0))
    title = f"{sid} ({bg_id})" + (f" {suffix}" if suffix else "")
    draw.text((4, 4), title[:42], fill=(255, 255, 255))

    col, row = idx % 4, idx // 4
    sheet.paste(tile, (col * TILE_W, row * TILE_H))

out_path = MOTION_DIR / "ep002_blocking_preview.jpg"
sheet.save(out_path, quality=88)
print(f"Saved preview: {out_path} ({sheet.size[0]}x{sheet.size[1]})")
