#!/usr/bin/env python3
"""Extract keyframe contact sheets from EP001 Draft Animatic MP4 for Checkpoint 2 visual inspection."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parents[3]
EXPORT_DIR = REPO_ROOT / "exports" / "WIT_S01_EP001_Draft_Animatic"
REPORT_PATH = EXPORT_DIR / "build_report.json"

HERO_SHOTS = [
    ("EP001-S001", 0.35, "S001 D7 Hook + Title"),
    ("EP001-S004", 0.80, "S004 Custom Bed Snooze"),
    ("EP001-S008", 0.50, "S008 Asok P7 + Z01 Hint"),
    ("EP001-S010", 0.65, "S010 Custom Sardine Gag"),
    ("EP001-S016", 0.60, "S016 Z01 Hero Turn"),
    ("EP001-S017", 0.55, "S017 INF-001 Left Forearm"),
    ("EP001-S018", 0.60, "S018 P7 Panic + Daniel"),
    ("EP001-S019", 0.55, "S019 INF-002 R Hand Dorsum"),
    ("EP001-S022", 0.55, "S022 INF-003 R Upper Arm"),
    ("EP001-S024", 0.50, "S024 Phrom Phong Evac"),
    ("EP001-S026", 0.55, "S026 Left Dress + R Phone"),
    ("EP001-S028", 0.65, "S028 Custom Aunt Jim UI"),
]


def main() -> None:
    rep = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    mp4 = Path(rep["outputs"]["master_mp4"])
    shots_by_id = {s["shot_id"]: s for s in rep["shots"]}

    frames_dir = EXPORT_DIR / "keyframes"
    frames_dir.mkdir(parents=True, exist_ok=True)

    thumbs: list[tuple[str, Image.Image]] = []
    for sid, frac, label in HERO_SHOTS:
        sh = shots_by_id[sid]
        f_idx = int(sh["start_frame"] + sh["duration_frames"] * frac)
        out_png = frames_dir / f"{sid}_f{f_idx:04d}.png"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", str(mp4),
                "-vf", f"select=eq(n\\,{f_idx})",
                "-vframes", "1",
                str(out_png),
            ],
            check=True,
        )
        im = Image.open(out_png).convert("RGB").resize((270, 480), Image.Resampling.LANCZOS)
        thumbs.append((f"{label} (f{f_idx})", im))

    # 4 cols x 3 rows contact sheet
    cols, rows = 4, 3
    sheet = Image.new("RGB", (cols * 282 + 20, rows * 524 + 50), (12, 20, 28))
    dr = ImageDraw.Draw(sheet)
    dr.text((16, 12), f"EP001 DRAFT ANIMATIC KEYFRAMES ({rep['total_frames']}f / {rep['duration_seconds']}s)", fill=(255, 205, 100))
    for idx, (lbl, im) in enumerate(thumbs):
        r, c = divmod(idx, cols)
        x0 = 14 + c * 282
        y0 = 56 + r * 524
        dr.text((x0 + 2, y0 - 22), lbl, fill=(142, 248, 238))
        sheet.paste(im, (x0, y0))

    sheet_path = EXPORT_DIR / "EP001_Draft_Keyframes_ContactSheet.png"
    sheet.save(sheet_path)
    print(f"Saved contact sheet: {sheet_path}")


if __name__ == "__main__":
    main()
