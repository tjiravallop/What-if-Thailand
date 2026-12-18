"""Master Overlay & Subtitle renderer using Chromium HarfBuzz shaping for crisp Thai typography."""
from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Any

from .safety import publish_bytes
from .utils import RENDER_CACHE_DIR, THAI_FONT_PATH, sha256_file, sha256_json


def _fmt_srt_time(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000.0))
    h, rem = divmod(ms, 3600_000)
    m, rem = divmod(rem, 60_000)
    s, ms_rem = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms_rem:03d}"


def write_srt(manifest: dict[str, Any], out_srt: Path) -> Path:
    fps = int(manifest["fps"])
    lines: list[str] = []
    for idx, sub in enumerate(manifest.get("subtitles", []), start=1):
        t0 = _fmt_srt_time(sub["start_frame"] / fps)
        t1 = _fmt_srt_time(sub["end_frame"] / fps)
        text = str(sub.get("text", "")).strip()
        if not text:
            continue
        lines.append(f"{idx}\n{t0} --> {t1}\n{text}\n")
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    publish_bytes(out_srt, "\n".join(lines).encode())
    return out_srt


def _compute_overlay_segments(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    """Partition [0, total_frames) into minimal contiguous segments with identical active overlay state."""
    total_frames = int(manifest["total_frames"])
    ov = manifest.get("overlays", {})
    subs = manifest.get("subtitles", [])
    build_mode = manifest.get("build_mode", "draft")

    breakpoints: set[int] = {0, total_frames}

    # Opening title card
    opening = ov.get("opening_title")
    if isinstance(opening, dict):
        breakpoints.add(max(0, min(total_frames, int(opening.get("start_frame", 0)))))
        breakpoints.add(max(0, min(total_frames, int(opening.get("end_frame", min(72, total_frames))))))

    # End card
    end_card = ov.get("end_card")
    if isinstance(end_card, dict):
        breakpoints.add(max(0, min(total_frames, int(end_card.get("start_frame", max(0, total_frames - 48))))))
        breakpoints.add(max(0, min(total_frames, int(end_card.get("end_frame", total_frames)))))

    # Time / day badges
    for badge in ov.get("time_badges", []):
        breakpoints.add(max(0, min(total_frames, int(badge["start_frame"]))))
        breakpoints.add(max(0, min(total_frames, int(badge["end_frame"]))))

    # Subtitles
    for sub in subs:
        breakpoints.add(max(0, min(total_frames, int(sub["start_frame"]))))
        breakpoints.add(max(0, min(total_frames, int(sub["end_frame"]))))

    # Shot debug stamp if enabled
    show_shot_stamp = bool(ov.get("show_shot_stamp", build_mode == "draft"))
    if show_shot_stamp:
        for sh in manifest["shots"]:
            breakpoints.add(sh["start_frame"])
            breakpoints.add(sh["end_frame"])

    pts = sorted(breakpoints)
    segments: list[dict[str, Any]] = []

    for a, b in zip(pts, pts[1:]):
        if b <= a:
            continue
        mid = a

        active_opening = None
        if isinstance(opening, dict):
            s0 = int(opening.get("start_frame", 0))
            s1 = int(opening.get("end_frame", min(72, total_frames)))
            if s0 <= mid < s1:
                active_opening = {
                    "title": opening.get("title", "WHAT IF: THAILAND"),
                    "subtitle": opening.get("subtitle", "เมื่อซอมบี้บุกประเทศไทย"),
                }

        active_end = None
        if isinstance(end_card, dict):
            s0 = int(end_card.get("start_frame", max(0, total_frames - 48)))
            s1 = int(end_card.get("end_frame", total_frames))
            if s0 <= mid < s1:
                active_end = {
                    "kicker": end_card.get("kicker", "NEXT EPISODE"),
                    "title": end_card.get("title", ""),
                    "subtitle": end_card.get("subtitle", ""),
                }

        active_badge = None
        for badge in ov.get("time_badges", []):
            if int(badge["start_frame"]) <= mid < int(badge["end_frame"]):
                active_badge = {"day": badge.get("day", ""), "time": badge.get("time", ""), "loc": badge.get("loc", "")}
                break

        active_subs = [
            {"text": s.get("text", ""), "speaker": s.get("speaker", "")}
            for s in subs
            if int(s["start_frame"]) <= mid < int(s["end_frame"]) and str(s.get("text", "")).strip()
        ]

        active_shot_stamp = None
        if show_shot_stamp:
            for sh in manifest["shots"]:
                if sh["start_frame"] <= mid < sh["end_frame"]:
                    active_shot_stamp = f"{sh['shot_id']} · {sh['producer']}"
                    break

        state = {
            "draft_banner": ov.get("draft_banner", "DRAFT PREVIEW — NOT FOR RELEASE") if build_mode == "draft" else None,
            "disclaimer": ov.get("disclaimer", "เรื่องสมมติเพื่อความบันเทิง"),
            "brand_watermark": ov.get("brand_watermark", "WHAT IF: THAILAND"),
            "opening": active_opening,
            "end_card": active_end,
            "time_badge": active_badge,
            "subtitles": active_subs,
            "shot_stamp": active_shot_stamp,
            "safe_bottom_px": int(ov.get("safe_bottom_px", 270)),
        }

        # Merge identical adjacent states
        if segments and segments[-1]["state"] == state:
            segments[-1]["end_frame"] = b
        else:
            segments.append({"start_frame": a, "end_frame": b, "state": state})

    return segments


_OVERLAY_HTML = """<!doctype html>
<html lang="th"><head><meta charset="utf-8"><style>
@font-face {
  font-family: 'WitThai';
  src: url('data:font/ttf;base64,__FONT_B64__') format('truetype');
  font-weight: 100 900;
}
html, body {
  margin: 0; padding: 0; background: transparent; overflow: hidden;
  width: __W__px; height: __H__px; font-family: 'WitThai', sans-serif;
}
canvas { display: block; width: __W__px; height: __H__px; }
</style></head>
<body><canvas id="ov" width="__W__" height="__H__"></canvas>
<script>
window.OV_READY = (async () => {
  await document.fonts.ready;
  await document.fonts.load("700 44px 'WitThai'");
  return true;
})();

function roundRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

function wrapThai(ctx, text, maxW) {
  // Break cleanly by spaces/newlines first, then character clusters if line exceeds maxW
  const out = [];
  for (const para of String(text).split('\\n')) {
    const tokens = para.split(/(\\s+)/);
    let line = '';
    for (const tok of tokens) {
      const test = line + tok;
      if (ctx.measureText(test).width <= maxW) {
        line = test;
      } else if (line.trim()) {
        out.push(line.trim());
        line = tok.trimStart();
      } else {
        // Long Thai token without spaces -> split by Intl.Segmenter if available
        const seg = (typeof Intl !== 'undefined' && Intl.Segmenter)
          ? [...new Intl.Segmenter('th', { granularity: 'word' }).segment(tok)].map(s => s.segment)
          : [...tok];
        for (const w of seg) {
          if (ctx.measureText(line + w).width <= maxW) line += w;
          else { if (line) out.push(line); line = w; }
        }
      }
    }
    if (line.trim()) out.push(line.trim());
  }
  return out;
}

window.renderOverlay = (state) => {
  const cv = document.getElementById('ov');
  const ctx = cv.getContext('2d');
  const W = cv.width, H = cv.height;
  ctx.clearRect(0, 0, W, H);

  // 1. Draft watermark ribbon (top-left safe zone)
  if (state.draft_banner) {
    ctx.save();
    roundRect(ctx, 44, 56, 560, 50, 10);
    ctx.fillStyle = 'rgba(210, 48, 34, 0.88)';
    ctx.fill();
    ctx.strokeStyle = '#ffd166';
    ctx.lineWidth = 2.5;
    ctx.stroke();
    ctx.fillStyle = '#fff8e7';
    ctx.font = "700 24px 'WitThai', sans-serif";
    ctx.textBaseline = 'middle';
    ctx.fillText(state.draft_banner, 66, 81);
    ctx.restore();
  }

  // 2. Shot stamp in draft mode (under draft ribbon)
  if (state.shot_stamp) {
    ctx.save();
    roundRect(ctx, 44, 118, 390, 40, 8);
    ctx.fillStyle = 'rgba(10, 22, 30, 0.78)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(72, 229, 212, 0.75)';
    ctx.lineWidth = 1.5;
    ctx.stroke();
    ctx.fillStyle = '#7cf3e6';
    ctx.font = "600 22px 'WitThai', monospace";
    ctx.textBaseline = 'middle';
    ctx.fillText(state.shot_stamp, 60, 138);
    ctx.restore();
  }

  // 3. Top-right Day / Time badge
  if (state.time_badge) {
    ctx.save();
    const tb = state.time_badge;
    const line1 = [tb.day, tb.time].filter(Boolean).join(' · ');
    const line2 = tb.loc || '';
    const bw = 340, bh = line2 ? 84 : 52;
    const bx = W - bw - 44, by = 56;
    roundRect(ctx, bx, by, bw, bh, 12);
    ctx.fillStyle = 'rgba(11, 20, 28, 0.84)';
    ctx.fill();
    ctx.strokeStyle = '#53e2d4';
    ctx.lineWidth = 2.5;
    ctx.stroke();
    ctx.fillStyle = '#ffbe4f';
    ctx.font = "700 28px 'WitThai', sans-serif";
    ctx.textAlign = 'right';
    ctx.textBaseline = 'top';
    ctx.fillText(line1, bx + bw - 20, by + 12);
    if (line2) {
      ctx.fillStyle = '#d7f4f2';
      ctx.font = "500 22px 'WitThai', sans-serif";
      ctx.fillText(line2, bx + bw - 20, by + 48);
    }
    ctx.restore();
  }

  // 4. Fiction disclaimer + tiny brand mark (safe top-right under time badge or bottom-left)
  if (state.disclaimer) {
    ctx.save();
    ctx.font = "600 22px 'WitThai', sans-serif";
    const tw = ctx.measureText(state.disclaimer).width + 32;
    const bx = W - tw - 44, by = state.time_badge ? 152 : 56;
    roundRect(ctx, bx, by, tw, 38, 8);
    ctx.fillStyle = 'rgba(12, 18, 25, 0.65)';
    ctx.fill();
    ctx.fillStyle = 'rgba(248, 236, 205, 0.88)';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(state.disclaimer, bx + tw / 2, by + 19);
    ctx.restore();
  }

  // 5. Opening Title Banner (upper third, non-occluding)
  if (state.opening) {
    ctx.save();
    const bw = 880, bh = 166;
    const bx = (W - bw) / 2, by = 228;
    roundRect(ctx, bx, by, bw, bh, 18);
    ctx.fillStyle = 'rgba(10, 18, 26, 0.82)';
    ctx.fill();
    ctx.strokeStyle = '#ff9933';
    ctx.lineWidth = 4;
    ctx.stroke();

    // Cyan graphic-novel accent bar
    ctx.fillStyle = '#4de2d5';
    ctx.fillRect(bx + 24, by + 24, 10, bh - 48);

    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#ffbe4f';
    ctx.font = "900 54px 'WitThai', sans-serif";
    ctx.fillText(state.opening.title, W / 2 + 8, by + 62);

    ctx.fillStyle = '#fff5dc';
    ctx.font = "700 40px 'WitThai', sans-serif";
    ctx.fillText(state.opening.subtitle, W / 2 + 8, by + 122);
    ctx.restore();
  }

  // 6. End Card (centered)
  if (state.end_card) {
    ctx.save();
    const bw = 900, bh = 230;
    const bx = (W - bw) / 2, by = (H - bh) / 2 - 40;
    roundRect(ctx, bx, by, bw, bh, 22);
    ctx.fillStyle = 'rgba(9, 15, 22, 0.90)';
    ctx.fill();
    ctx.strokeStyle = '#4de2d5';
    ctx.lineWidth = 4;
    ctx.stroke();

    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#4de2d5';
    ctx.font = "700 30px 'WitThai', sans-serif";
    ctx.fillText(state.end_card.kicker || 'NEXT EPISODE', W / 2, by + 54);

    ctx.fillStyle = '#ffbe4f';
    ctx.font = "800 50px 'WitThai', sans-serif";
    ctx.fillText(state.end_card.title || '', W / 2, by + 122);

    if (state.end_card.subtitle) {
      ctx.fillStyle = '#fff3d6';
      ctx.font = "600 32px 'WitThai', sans-serif";
      ctx.fillText(state.end_card.subtitle, W / 2, by + 182);
    }
    ctx.restore();
  }

  // 7. Mobile-safe Thai Subtitles (bottom safe zone above TikTok/Reels/Shorts UI)
  if (state.subtitles && state.subtitles.length > 0) {
    ctx.save();
    ctx.font = "700 42px 'WitThai', sans-serif";
    const maxW = W - 160;
    const allLines = [];
    for (const s of state.subtitles) {
      const prefix = s.speaker ? `${s.speaker}: ` : '';
      for (const ln of wrapThai(ctx, prefix + s.text, maxW)) {
        allLines.push(ln);
      }
    }
    const lineH = 56;
    const padX = 36, padY = 22;
    const boxH = allLines.length * lineH + padY * 2;
    const maxLineW = Math.max(...allLines.map(l => ctx.measureText(l).width), 260);
    const boxW = Math.min(W - 88, maxLineW + padX * 2);
    const bx = (W - boxW) / 2;
    const by = H - (state.safe_bottom_px || 270) - boxH;

    roundRect(ctx, bx, by, boxW, boxH, 16);
    ctx.fillStyle = 'rgba(10, 16, 24, 0.86)';
    ctx.fill();
    ctx.strokeStyle = 'rgba(83, 226, 212, 0.65)';
    ctx.lineWidth = 2.5;
    ctx.stroke();

    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    allLines.forEach((ln, idx) => {
      const ty = by + padY + idx * lineH + lineH / 2;
      ctx.lineWidth = 6;
      ctx.strokeStyle = '#0a1119';
      ctx.strokeText(ln, W / 2, ty);
      ctx.fillStyle = '#fff7e2';
      ctx.fillText(ln, W / 2, ty);
    });
    ctx.restore();
  }

  return cv.toDataURL('image/png');
};
</script></body></html>
"""


def render_overlay_segments(
    manifest: dict[str, Any],
    browser: Any,
    cache_dir: Path | None = None,
) -> list[dict[str, Any]]:
    """Render (with caching) transparent PNGs for each unique overlay state across the episode."""
    w, h = manifest["resolution"]
    segments = _compute_overlay_segments(manifest)
    out_dir = (cache_dir or RENDER_CACHE_DIR) / "overlays"
    out_dir.mkdir(parents=True, exist_ok=True)
    font_hash = sha256_file(THAI_FONT_PATH) if THAI_FONT_PATH.exists() else "NOFONT"

    # Identify cache misses
    needed: list[tuple[dict[str, Any], Path, str]] = []
    for seg in segments:
        key = sha256_json({"w": w, "h": h, "font": font_hash, "state": seg["state"]})[:16]
        png_path = out_dir / f"ov_{key}.png"
        seg["png_path"] = str(png_path)
        seg["cache_key"] = key
        if not png_path.exists():
            needed.append((seg, png_path, key))

    if needed:
        font_b64 = base64.b64encode(THAI_FONT_PATH.read_bytes()).decode("ascii") if THAI_FONT_PATH.exists() else ""
        html = (
            _OVERLAY_HTML.replace("__FONT_B64__", font_b64)
            .replace("__W__", str(w))
            .replace("__H__", str(h))
        )
        page = browser.new_page(viewport={"width": w, "height": h})
        try:
            page.set_content(html, wait_until="load")
            page.evaluate("() => window.OV_READY")
            for seg, png_path, _ in needed:
                data_url = page.evaluate("(st) => window.renderOverlay(st)", seg["state"])
                raw = base64.b64decode(data_url.split(",", 1)[1])
                publish_bytes(png_path, raw)
        finally:
            page.close()

    return segments
