#!/usr/bin/env python3
"""Generate 100% own-original offline fixtures for 12s Integration Sample & AT01–AT11."""
from __future__ import annotations

import json
import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parents[3]
ASSETS_DIR = Path(__file__).resolve().parent
APPROVED_DIR = REPO_ROOT / "approved_media" / "test_clips"
THAI_FONT = REPO_ROOT / "creative" / "phase_05" / "f3_v3" / "art" / "Thai.ttf"


def make_sardine_label(out_png: Path, accent: tuple[int, int, int] = (78, 226, 212)) -> None:
    """Create original graphic stamp PNG for TEST-B preload & AT04 dependency invalidation."""
    img = Image.new("RGBA", (380, 220), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    # Shadow + pill
    draw.rounded_rectangle((14, 18, 372, 212), radius=24, fill=(*accent, 255))
    draw.rounded_rectangle((6, 8, 364, 202), radius=24, fill=(20, 25, 38, 255), outline=(255, 190, 79, 255), width=6)
    try:
        f_big = ImageFont.truetype(str(THAI_FONT), 36)
        f_sm = ImageFont.truetype(str(THAI_FONT), 24)
    except Exception:
        f_big = ImageFont.load_default()
        f_sm = ImageFont.load_default()
    draw.text((185, 72), "ASOK 17:45", fill=(255, 190, 79, 255), font=f_big, anchor="mm")
    draw.text((185, 134), "RUSH HOUR · 120%", fill=(142, 248, 238, 255), font=f_sm, anchor="mm")
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def make_video_with_1khz_tone(out_mp4: Path, n_frames: int = 96, fps: int = 24, label: str = "TEST-C MEDIA ASSET") -> None:
    """Create an own-original 1080x1920 24fps MP4 WITH an embedded loud 1 kHz sine tone (for AT06 isolation test)."""
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    # 1. Generate 48kHz 1kHz test tone WAV
    sr = 48000
    n_samples = int(n_frames * (sr // fps))
    t = np.arange(n_samples, dtype=np.float32) / float(sr)
    tone = (0.45 * np.sin(2.0 * np.pi * 1000.0 * t)).astype(np.float32)
    stereo = np.stack([tone, tone], axis=1)
    tone_wav = out_mp4.with_suffix(".tone.wav")
    with wave.open(str(tone_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(np.clip(stereo * 32767, -32768, 32767).astype(np.int16).tobytes())

    # 2. Generate animated RGB frames via PIL piped to FFmpeg (SIGNAL PUPPET cyan/amber moving transit card)
    try:
        f_big = ImageFont.truetype(str(THAI_FONT), 54)
        f_sm = ImageFont.truetype(str(THAI_FONT), 34)
    except Exception:
        f_big = ImageFont.load_default()
        f_sm = ImageFont.load_default()

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo", "-s", "1080x1920", "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
        "-i", str(tone_wav),
        "-c:v", "libx264", "-crf", "16", "-preset", "fast",
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
        "-frames:v", str(n_frames),
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        for i in range(n_frames):
            u = i / max(1, n_frames - 1)
            img = Image.new("RGB", (1080, 1920), (14, 28, 39))
            d = ImageDraw.Draw(img)
            # Moving train silhouette & cyan light bars across 1080x1920
            shift = int(u * 420)
            for bx in range(-200, 1400, 220):
                d.rectangle((bx - shift % 220, 420, bx - shift % 220 + 130, 960), fill=(26, 54, 70))
            # Elevated BTS track deck
            d.rectangle((0, 960, 1080, 1080), fill=(35, 62, 76))
            d.line((0, 960, 1080, 960), fill=(78, 226, 212), width=6)
            # Moving train car crossing
            tx = int(-260 + u * 880)
            d.rounded_rectangle((tx, 790, tx + 680, 955), radius=24, fill=(215, 226, 232), outline=(18, 22, 34), width=6)
            d.rectangle((tx + 12, 892, tx + 668, 922), fill=(28, 72, 108))
            d.rectangle((tx + 12, 922, tx + 668, 936), fill=(214, 69, 46))
            for wx in range(tx + 46, tx + 620, 130):
                d.rectangle((wx, 818, wx + 92, 878), fill=(22, 46, 62))
            # Graphic card badge
            d.rounded_rectangle((110, 1140, 970, 1380), radius=22, fill=(16, 30, 42), outline=(78, 226, 212), width=4)
            d.text((540, 1215), label, fill=(255, 190, 79), font=f_big, anchor="mm")
            d.text((540, 1305), f"ขบวนออกจากอโศก · Frame {i:03d}/{n_frames}", fill=(142, 248, 238), font=f_sm, anchor="mm")
            proc.stdin.write(img.tobytes())
    finally:
        proc.stdin.close()
    err = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
    if proc.wait() != 0:
        raise RuntimeError(f"Failed generating {out_mp4}: {err}")
    tone_wav.unlink(missing_ok=True)


def make_thai_voice_hook(out_wav: Path, text: str) -> None:
    """Synthesize offline Thai scratch narration at 48 kHz using espeak-ng."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    raw = out_wav.with_suffix(".raw.wav")
    subprocess.run(["espeak-ng", "-v", "th", "-s", "150", "-p", "46", "-w", str(raw), text], check=True)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(out_wav)],
        check=True,
    )
    raw.unlink(missing_ok=True)


def make_cheap_placeholder_png(out_png: Path) -> None:
    """Create a 1080x1920 permitted draft placeholder PNG for AT02 >150s variable duration test."""
    img = Image.new("RGB", (1080, 1920), (18, 34, 46))
    d = ImageDraw.Draw(img)
    d.rectangle((60, 60, 1020, 1860), outline=(78, 226, 212), width=6)
    try:
        f_big = ImageFont.truetype(str(THAI_FONT), 54)
    except Exception:
        f_big = ImageFont.load_default()
    d.text((540, 920), "AT02 VARIABLE DURATION FIXTURE", fill=(255, 190, 79), font=f_big, anchor="mm")
    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)


def register_approved_test_clip() -> None:
    """Create and register a pinned approved_media test clip for AT08."""
    import hashlib

    APPROVED_DIR.mkdir(parents=True, exist_ok=True)
    clip_path = APPROVED_DIR / "test_approved_v1.mp4"
    make_video_with_1khz_tone(clip_path, n_frames=48, fps=24, label="APPROVED PINNED CLIP v1")
    h = hashlib.sha256(clip_path.read_bytes()).hexdigest()

    reg_path = REPO_ROOT / "approved_media" / "registry.json"
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    artifacts = [a for a in reg.get("artifacts", []) if a.get("asset_id") != "TEST-APPROVED-CLIP"]
    artifacts.append(
        {
            "asset_id": "TEST-APPROVED-CLIP",
            "version": "v1",
            "path": clip_path.relative_to(REPO_ROOT).as_posix(),
            "sha256": h,
            "duration_frames": 48,
            "fps": 24,
            "resolution": [1080, 1920],
            "provenance": {"status": "OWN_ORIGINAL", "source": "generate_fixtures.py (AT08 test fixture)"},
        }
    )
    reg["artifacts"] = artifacts
    reg_path.write_text(json.dumps(reg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> None:
    make_sardine_label(ASSETS_DIR / "sardine_label.png")
    make_video_with_1khz_tone(ASSETS_DIR / "test_c_source_with_1khz.mp4", n_frames=96, fps=24)
    make_thai_voice_hook(
        ASSETS_DIR / "test_voice_hook.wav",
        "เย็นวันอังคาร ห้าโมงสี่สิบห้า รถไฟฟ้าอโศกแน่นเหมือนปลากระป๋อง และขบวนนี้จะเปลี่ยนทั้งกรุงเทพ",
    )
    make_cheap_placeholder_png(ASSETS_DIR / "at02_placeholder.png")
    register_approved_test_clip()
    print("Generated integration_12s fixtures successfully.")


if __name__ == "__main__":
    main()
