#!/usr/bin/env python3
"""Generate a compact 8-shot blocking preview contact sheet over real EP002 BG plates."""

import json
from pathlib import Path
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[3]
MOTION_DIR = Path(__file__).resolve().parent
BLOCKING = json.loads((MOTION_DIR / "EP002_MOTION_BLOCKING.json").read_text(encoding="utf-8"))
ART = json.loads((REPO / "episodes/EP002/art/EP002_ART_MANIFEST.json").read_text(encoding="utf-8"))

KEY_SHOTS = [
    "SC01_SH02", "SC02_SH04", "SC02_SH06", "SC03_SH08",
    "SC04_SH12", "SC05_SH15", "SC05_SH17", "SC06_SH18",
]

TILE_W, TILE_H = 270, 480  # 1/4 of 1080x1920
SX, SY = TILE_W / 1080.0, TILE_H / 1920.0

art_by_id = {s["shot_id"]: s for s in ART["shots"]}
blk_by_id = {s["shot_id"]: s for s in BLOCKING["shots"]}

sheet = Image.new("RGB", (TILE_W * 4, TILE_H * 2), (18, 20, 26))

for idx, sid in enumerate(KEY_SHOTS):
    shot = blk_by_id[sid]
    art = art_by_id[sid]
    bg_id = art["bg_refs"][0]["id"]
    bg_path = REPO / f"creative/environments/handoff/{bg_id}/far.png"

    if bg_path.exists():
        im = Image.open(bg_path).convert("RGB")
        # Center-crop 1600x1920 plate to 1080x1920 target
        if im.size[0] >= 1600:
            im = im.crop((260, 0, 1340, 1920))
        tile = im.resize((TILE_W, TILE_H), Image.Resampling.LANCZOS)
    else:
        tile = Image.new("RGB", (TILE_W, TILE_H), (35, 38, 46))

    draw = ImageDraw.Draw(tile)
    anchor = art["bg_refs"][0].get("anchor", {})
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

    for actor in shot.get("actors", []):
        cx = int(actor["x_start"] * SX)
        gy = int(actor["ground_y"] * SY)
        h = int(actor["char_height_px"] * SY)
        w = max(24, int(h * 0.34))
        color = (255, 90, 90) if actor.get("render_mode") == "F3Scenes.silhouette" else (80, 255, 140)
        draw.rectangle([cx - w // 2, gy - h, cx + w // 2, gy], outline=color, width=2)
        draw.line([(cx - w // 2 - 4, gy), (cx + w // 2 + 4, gy)], fill=(255, 255, 255), width=2)
        label = f"{actor['character_id']} {actor['motion_id']}"
        draw.text((max(2, cx - w // 2), max(16, gy - h - 12)), label, fill=color)

    draw.rectangle([0, 0, TILE_W, 18], fill=(0, 0, 0))
    draw.text((6, 4), f"{sid} ({bg_id})", fill=(255, 255, 255))

    col, row = idx % 4, idx // 4
    sheet.paste(tile, (col * TILE_W, row * TILE_H))

out_path = MOTION_DIR / "ep002_blocking_preview.jpg"
sheet.save(out_path, quality=88)
print(f"Saved preview: {out_path} ({sheet.size[0]}x{sheet.size[1]})")
