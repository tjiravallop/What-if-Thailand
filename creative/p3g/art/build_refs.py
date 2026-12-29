#!/usr/bin/env python3
"""Generate deterministic P3-G art blockout and two-sided prop reference sheets.

Offline Pillow-only generator (no paid API, no WebGL, no external downloads).
Outputs PNG sheets into creative/p3g/art/refs/.
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = Path(__file__).resolve().parent / "refs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Loma covers full Thai + Latin + digits + punctuation (• – — × ° ±) cleanly.
THAI_FONT_CANDIDATES = [
    Path("/usr/share/fonts/opentype/tlwg/Loma.otf"),
    Path("/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"),
    ROOT / "creative/phase_05/art/Thai.ttf",
]
THAI_BOLD_CANDIDATES = [
    Path("/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"),
    Path("/usr/share/fonts/opentype/tlwg/Loma.otf"),
    ROOT / "creative/phase_05/art/Thai.ttf",
]

# Shared TRUE F3 / P3-A palette
BG_DARK = "#0F1E2B"
BG_CARD = "#162A3A"
BG_PAPER = "#ECE8DE"
INK = "#0B1C29"
TEXT_LIGHT = "#F2EFE8"
TEXT_MUTED = "#9CB2C2"
ACCENT_CYAN = "#4CC3C8"
ACCENT_AMBER = "#F2B643"
ACCENT_GREEN = "#84C341"
ACCENT_RED = "#E05A47"
PINK_TAPE = "#E0488A"
PINK_SHADOW = "#9E255C"
PINK_HI = "#F9A8CB"
YELLOW_TAPE = "#F2C92E"
YELLOW_SHADOW = "#C79A18"
YELLOW_HI = "#FFF1A8"
W16_BLUE = "#46749D"  # Updated to W05/T05 collared blue shirt (owner approved)
W16_BLUE_DARK = "#2B4D6B"
W16_PANTS = "#F8E0B1"  # W05 cream pleated skirt
GUARD_SHIRT = "#FFD99D"
GUARD_PANTS = "#232435"
SKIN = "#D99C72"
SKIN_DARK = "#A86E4B"
LANYARD_NAVY = "#1D2B3D"
GRID_LINE = "#253E52"

SYMBOL_FALLBACK = {
    "→": "->",
    "←": "<-",
    "↑": "^",
    "↓": "v",
    "≤": "<=",
    "≥": ">=",
}


def clean(txt: str) -> str:
    for k, v in SYMBOL_FALLBACK.items():
        txt = txt.replace(k, v)
    return txt


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    cands = THAI_BOLD_CANDIDATES if bold else THAI_FONT_CANDIDATES
    for p in cands:
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


F_TITLE = load_font(27, bold=True)
F_SUB = load_font(17, bold=False)
F_H2 = load_font(20, bold=True)
F_BODY = load_font(16, bold=False)
F_BOLD = load_font(16, bold=True)
F_SMALL = load_font(14, bold=False)
F_SMALL_B = load_font(14, bold=True)
F_TINY = load_font(12, bold=False)
F_TINY_B = load_font(12, bold=True)


def draw_text(d: ImageDraw.ImageDraw, xy: tuple[float, float], txt: str, font, fill: str) -> None:
    d.text(xy, clean(txt), font=font, fill=fill)


def draw_centered_text(
    d: ImageDraw.ImageDraw,
    cx: float,
    y: float,
    txt: str,
    font,
    fill: str,
) -> tuple[float, float, float, float]:
    s = clean(txt)
    bb = d.textbbox((0, 0), s, font=font)
    tw = bb[2] - bb[0]
    tx = cx - tw / 2 - bb[0]
    d.text((tx, y), s, font=font, fill=fill)
    return (tx + bb[0], y + bb[1], tx + bb[2], y + bb[3])


def draw_centered_xy_text(
    d: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    txt: str,
    font,
    fill: str,
) -> None:
    s = clean(txt)
    bb = d.textbbox((0, 0), s, font=font)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    d.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), s, font=font, fill=fill)


def draw_pill_label(
    d: ImageDraw.ImageDraw,
    x: float,
    y: float,
    txt: str,
    font,
    fill: str,
    bg: str = "#0D1C28",
    outline: str | None = None,
    pad_x: int = 7,
    pad_y: int = 5,
    center_x: bool = False,
    spacing: int = 3,
    radius: int = 5,
    outline_width: int = 1,
) -> tuple[float, float, float, float]:
    s = clean(txt)
    bb = d.multiline_textbbox((0, 0), s, font=font, spacing=spacing, align="center" if center_x else "left")
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    # Extra vertical margin for Thai upper/lower vowels and tone marks
    extra_top = 2
    extra_bot = 2
    if center_x:
        rx0 = x - tw / 2 - pad_x
    else:
        rx0 = x
    ry0 = y
    rx1 = rx0 + tw + 2 * pad_x
    ry1 = ry0 + th + 2 * pad_y + extra_top + extra_bot
    d.rounded_rectangle(
        [rx0, ry0, rx1, ry1],
        radius=radius,
        fill=bg,
        outline=outline,
        width=outline_width if outline else 0,
    )
    tx = rx0 + pad_x - bb[0]
    ty = ry0 + pad_y + extra_top - bb[1]
    d.multiline_text(
        (tx, ty),
        s,
        font=font,
        fill=fill,
        spacing=spacing,
        align="center" if center_x else "left",
    )
    return (rx0, ry0, rx1, ry1)


def draw_header(draw: ImageDraw.ImageDraw, w: int, title: str, subtitle: str, badge: str) -> None:
    draw.rectangle([0, 0, w, 96], fill="#0A1520")
    draw.line([0, 96, w, 96], fill=ACCENT_CYAN, width=3)
    draw_text(draw, (32, 16), title, font=F_TITLE, fill=TEXT_LIGHT)
    draw_text(draw, (32, 58), subtitle, font=F_SUB, fill=TEXT_MUTED)
    bx0 = w - 312
    draw.rounded_rectangle([bx0, 22, w - 28, 72], radius=8, fill="#1E384C", outline=ACCENT_AMBER, width=2)
    draw_centered_xy_text(draw, (bx0 + w - 28) / 2, 47, badge, font=F_BOLD, fill=ACCENT_AMBER)


def draw_arrow(
    draw: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: str,
    width: int = 3,
    head: float = 11.0,
) -> None:
    draw.line([p0, p1], fill=color, width=width)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    a1 = ang + math.pi * 0.82
    a2 = ang - math.pi * 0.82
    pts = [
        p1,
        (p1[0] + head * math.cos(a1), p1[1] + head * math.sin(a1)),
        (p1[0] + head * math.cos(a2), p1[1] + head * math.sin(a2)),
    ]
    draw.polygon(pts, fill=color)


def draw_dashed_rect(
    draw: ImageDraw.ImageDraw,
    box: tuple[float, float, float, float],
    color: str,
    width: int = 2,
    dash: int = 10,
) -> None:
    x0, y0, x1, y1 = box
    for x in range(int(x0), int(x1), dash * 2):
        draw.line([(x, y0), (min(x + dash, x1), y0)], fill=color, width=width)
        draw.line([(x, y1), (min(x + dash, x1), y1)], fill=color, width=width)
    for y in range(int(y0), int(y1), dash * 2):
        draw.line([(x0, y), (x0, min(y + dash, y1))], fill=color, width=width)
        draw.line([(x1, y), (x1, min(y + dash, y1))], fill=color, width=width)


def build_01_asok_blockout() -> Path:
    W, H = 1920, 1200
    im = Image.new("RGB", (W, H), BG_DARK)
    d = ImageDraw.Draw(im)
    draw_header(
        d,
        W,
        "02 อาร์ต • P3-G ผังหยาบสถานี BTS อโศก (E4) + แกนโลกและสเกล",
        "ฐานพิกัด bts_layout.js (3445461) | 1 หน่วย = 1 เมตร | +Y ขึ้น | รถขาออก E4 -> E5 ไป -Z | ชานชาลา +X",
        "INTERNAL ONLY • P3-G ART",
    )

    px0, py0, pw, ph = 32, 118, 1080, 740
    d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=10, fill=BG_CARD, outline="#2D4A60", width=2)
    draw_text(d, (px0 + 20, py0 + 12), "PLAN VIEW (ผังพื้นระดับชานชาลา y = 0.00 ม. และชานพัก y = -1.60 ม.)", font=F_H2, fill=ACCENT_CYAN)

    # Z-aligned Plan & Elevation with clean left margin for Y-axis labels
    scale = 40.0
    oz_u = px0 + 468
    ox_v = py0 + 532

    def w2p(wx: float, wz: float) -> tuple[float, float]:
        return (oz_u + wz * scale, ox_v - wx * scale)

    for gz in range(-7, 14):
        u = oz_u + gz * scale
        if px0 + 162 <= u <= px0 + pw - 20:
            col = "#365770" if gz == 0 else GRID_LINE
            d.line([(u, py0 + 70), (u, py0 + ph - 55)], fill=col, width=2 if gz == 0 else 1)
            if gz % 2 == 0 or gz in (-7, 7, 13):
                draw_centered_text(d, u, py0 + ph - 48, f"{gz:+d}" if gz != 0 else "0", font=F_TINY, fill=TEXT_MUTED)
    for gx in range(-2, 8):
        v = ox_v - gx * scale
        if py0 + 70 <= v <= py0 + ph - 55:
            col = "#365770" if gx == 0 else GRID_LINE
            d.line([(px0 + 162, v), (px0 + pw - 20, v)], fill=col, width=2 if gx == 0 else 1)
            draw_text(d, (px0 + 126, v - 8), f"{gx:+d}" if gx != 0 else "0", font=F_TINY, fill=TEXT_MUTED)

    draw_text(d, (px0 + pw - 245, py0 + ph - 28), "แกน Z (เมตร) -> +Z ทางลงบันได", font=F_SMALL, fill=ACCENT_CYAN)
    draw_text(d, (px0 + 162, py0 + ph - 28), "<- -Z ทิศรถขาออก E4 -> E5 (เคหะ)", font=F_SMALL, fill=ACCENT_GREEN)
    draw_text(d, (px0 + 114, py0 + 52), "+X (ม.)", font=F_SMALL, fill=ACCENT_CYAN)

    # Train interior
    p_tl = w2p(1.40, -7.20)
    p_br = w2p(-1.40, 7.20)
    d.rectangle([p_tl[0], p_tl[1], p_br[0], p_br[1]], fill="#243B4D", outline="#6FA3BE", width=2)
    for sx in (-1, 1):
        for bz in (-2.4, 2.4):
            a = w2p(sx * 1.145 + 0.245, bz - 0.92)
            b = w2p(sx * 1.145 - 0.245, bz + 0.92)
            d.rectangle([a[0], a[1], b[0], b[1]], fill="#C7763E", outline=INK, width=1)
    for sx in (-1, 1):
        for pz in (-3.4, -1.4, 1.4, 3.4):
            pu, pv = w2p(sx * 0.83, pz)
            d.ellipse([pu - 3, pv - 3, pu + 3, pv + 3], fill="#E6EEF2", outline=INK)

    # Platform deck
    dp_tl = w2p(6.28, -7.20)
    dp_br = w2p(1.48, 7.20)
    d.rectangle([dp_tl[0], dp_tl[1], dp_br[0], dp_br[1]], fill="#2A4454", outline=ACCENT_GREEN, width=2)
    for wx, col in [(2.00, "#E5B93A"), (3.50, "#B89B42")]:
        a = w2p(wx + 0.15, -7.20)
        b = w2p(wx - 0.15, 7.20)
        d.rectangle([a[0], a[1], b[0], b[1]], fill=col)

    for z0, z1 in [(-7.20, -0.75), (0.75, 7.20)]:
        d.line([w2p(1.43, z0), w2p(1.43, z1)], fill="#A8D0E6", width=4)
        d.line([w2p(1.65, z0), w2p(1.65, z1)], fill="#63B8D0", width=4)
    da0 = w2p(1.72, -0.75)
    da1 = w2p(1.37, 0.75)
    d.rectangle([da0[0], da0[1], da1[0], da1[1]], fill="#296452", outline=ACCENT_GREEN, width=2)

    # Canopy columns: omit z=7.20 because it collides with upper stair entrance (per BTS_PLATFORM_V1.md & bts_layout.js)
    for cz in (-2.4, 2.4):
        a = w2p(4.65 + 0.21, cz - 0.21)
        b = w2p(4.65 - 0.21, cz + 0.21)
        d.rectangle([a[0], a[1], b[0], b[1]], fill="#122330", outline="#9AC2D8", width=2)
    # Subtle dashed marker showing omitted column at z=7.20
    om0 = w2p(4.65 + 0.21, 7.20 - 0.21)
    om1 = w2p(4.65 - 0.21, 7.20 + 0.21)
    draw_dashed_rect(d, (om0[0], om0[1], om1[0], om1[1]), "#6A8698", width=1, dash=4)

    # Upper stairs
    st_tl = w2p(6.05, 7.40)
    st_br = w2p(4.25, 10.20)
    d.rectangle([st_tl[0], st_tl[1], st_br[0], st_br[1]], fill="#3B3526", outline=ACCENT_AMBER, width=2)
    for i in range(1, 10):
        sz = 7.40 + i * 0.28
        d.line([w2p(6.05, sz), w2p(4.25, sz)], fill="#7A6C48", width=1)
    d.line([w2p(5.15, 7.40), w2p(5.15, 10.20)], fill="#E8EEF2", width=3)
    d.line([w2p(6.00, 7.40), w2p(6.00, 10.20)], fill=ACCENT_AMBER, width=3)
    d.line([w2p(4.30, 7.40), w2p(4.30, 10.20)], fill="#C5D4DE", width=2)

    # Mid landing
    ld_tl = w2p(6.28, 10.20)
    ld_br = w2p(4.05, 12.20)
    d.rectangle([ld_tl[0], ld_tl[1], ld_br[0], ld_br[1]], fill="#453924", outline=ACCENT_AMBER, width=2)

    # Lower stairs to street
    ls_tl = w2p(4.05, 10.65)
    ls_br = w2p(1.25, 12.20)
    d.rectangle([ls_tl[0], ls_tl[1], ls_br[0], ls_br[1]], fill="#4A2724", outline=ACCENT_RED, width=2)
    for i in range(1, 10):
        sx = 4.05 - i * 0.28
        d.line([w2p(sx, 10.65), w2p(sx, 12.20)], fill="#8C4842", width=1)

    az0 = w2p(6.48, 7.28)
    az1 = w2p(1.10, 12.38)
    draw_dashed_rect(d, (az0[0], az0[1], az1[0], az1[1]), ACCENT_AMBER, width=2, dash=8)

    # Continuous G03 route arrows (zero teleport gap)
    draw_arrow(d, w2p(5.60, 7.45), w2p(5.60, 10.85), W16_BLUE, width=4, head=10)
    draw_arrow(d, w2p(5.55, 10.95), w2p(5.15, 11.20), ACCENT_AMBER, width=3, head=9)
    draw_arrow(d, w2p(5.15, 11.20), w2p(4.70, 10.35), ACCENT_CYAN, width=4, head=10)
    draw_arrow(d, w2p(4.70, 10.20), w2p(4.70, 7.35), ACCENT_CYAN, width=4, head=10)
    d.line([w2p(4.70, 7.35), w2p(3.05, 6.75)], fill=ACCENT_CYAN, width=4)
    draw_arrow(d, w2p(3.05, 6.75), w2p(3.05, 0.345), ACCENT_CYAN, width=4, head=10)
    draw_arrow(d, w2p(3.05, 0.345), w2p(0.85, 0.345), ACCENT_GREEN, width=4, head=10)

    markers = [
        (0.0, 0.0, "#FFFFFF"),
        (6.00, 8.95, ACCENT_AMBER),
        (5.55, 10.95, W16_BLUE),
        (3.35, 11.42, ACCENT_RED),
        (4.65, 0.0, ACCENT_GREEN),
        (1.38, 0.0, "#7CE8FF"),
        (4.70, 10.35, ACCENT_AMBER),
        (2.95, -0.95, YELLOW_TAPE),
        (1.44, -0.18, PINK_TAPE),
    ]
    for wx, wz, col in markers:
        u, v = w2p(wx, wz)
        d.ellipse([u - 6, v - 6, u + 6, v + 6], fill=col, outline=INK, width=2)

    # Primary area labels
    draw_text(d, (w2p(0.30, -6.95)[0], w2p(0.30, -6.95)[1]), "ตู้รถ BTS (x=-1.40..+1.40)", font=F_BOLD, fill="#CFE6F2")
    draw_text(d, (w2p(6.02, -6.95)[0], w2p(6.02, -6.95)[1]), "ชานชาลา E4 อโศก (VERIFIED ENGINE SET |z| <= 7.2 ม.)", font=F_BOLD, fill=ACCENT_GREEN)

    # Assumption zone banner centered cleanly above dashed box
    az_cx = (az0[0] + az1[0]) / 2
    draw_pill_label(
        d,
        az_cx,
        az0[1] - 114,
        "โซนสมมติฐานทดลอง\n(รอสำรวจผังอโศกจริง)",
        font=F_SMALL_B,
        fill=ACCENT_AMBER,
        bg="#241D18",
        outline=ACCENT_AMBER,
        pad_x=10,
        pad_y=5,
        center_x=True,
    )

    # Clean pill labels with leader lines (ZERO overlaps on stair treads or grid)
    # 1. S01 handrail grip
    s01_pt = w2p(6.00, 8.95)
    b_s01 = draw_pill_label(d, s01_pt[0] - 88, az0[1] - 46, "S01 มือจับราวซ้าย", font=F_TINY_B, fill=ACCENT_AMBER, outline=ACCENT_AMBER, pad_x=6, pad_y=4)
    d.line([((b_s01[0] + b_s01[2]) / 2, b_s01[3]), s01_pt], fill=ACCENT_AMBER, width=2)

    # 2. S19 down-left lane (place above dashed box left side)
    s19_pt = w2p(5.60, 8.35)
    b_s19 = draw_pill_label(d, az0[0] - 150, w2p(6.95, 0)[1] - 16, "S19 ลงซ้าย (x=5.60)", font=F_TINY_B, fill="#96F5F0", outline=W16_BLUE, pad_x=6, pad_y=4)
    d.line([(b_s19[2], (b_s19[1] + b_s19[3]) / 2), (s19_pt[0] - 3, s19_pt[1])], fill=W16_BLUE, width=2)

    # 3. Return-up lane (placed cleanly in empty area below stairs)
    up_pt = w2p(4.70, 8.70)
    b_up = draw_pill_label(d, w2p(0, 7.65)[0], w2p(3.25, 0)[1], "ขึ้นกลับเคหะ (x=4.70)", font=F_TINY_B, fill=ACCENT_CYAN, outline=ACCENT_CYAN, pad_x=6, pad_y=4)
    d.line([((b_up[0] + b_up[2]) / 2, b_up[1]), up_pt], fill=ACCENT_CYAN, width=2)

    # 4. Mid landing S20 (outside right of landing)
    ld_pt = w2p(5.55, 10.95)
    b_s20 = draw_pill_label(d, az1[0] - 115, az0[1] - 46, "ชานพัก S20", font=F_TINY_B, fill=ACCENT_AMBER, outline=ACCENT_AMBER, pad_x=6, pad_y=4)
    d.line([(b_s20[0] + 35, b_s20[3]), ld_pt], fill=ACCENT_AMBER, width=2)

    # 5. Return sign "ไปทางเคหะ" (leader to amber dot at [4.70, 10.35])
    sg_pt = w2p(4.70, 10.35)
    b_sg = draw_pill_label(d, w2p(0, 7.20)[0], w2p(2.15, 0)[1], "ป้ายไปเคหะ [4.70,10.35]", font=F_TINY, fill=ACCENT_AMBER, outline=ACCENT_AMBER, pad_x=6, pad_y=4)
    d.line([(b_sg[2], (b_sg[1] + b_sg[3]) / 2), sg_pt], fill=ACCENT_AMBER, width=2)

    # 6. Lower stairs fallen person label (shifted cleanly right outside stair wall with tick)
    st_low_pt = w2p(3.35, 11.42)
    b_low = draw_pill_label(d, w2p(0, 12.60)[0], w2p(3.40, 0)[1], "ทางลงถนน\n(คนล้ม)", font=F_TINY_B, fill="#FFB4A8", bg="#2E1917", outline=ACCENT_RED, pad_x=6, pad_y=4)
    d.line([(b_low[0], (b_low[1] + b_low[3]) / 2), st_low_pt], fill=ACCENT_RED, width=2)

    # 7. E4 sign, S21 boarding, S14 G03
    draw_text(d, (w2p(4.92, 0.25)[0], w2p(4.92, 0.25)[1]), "ป้าย E4", font=F_TINY_B, fill=ACCENT_GREEN)
    draw_text(d, (w2p(2.82, 0.72)[0], w2p(2.82, 0.72)[1]), "S21 ก้าวขึ้นรถ", font=F_TINY_B, fill=ACCENT_GREEN)
    b_s14 = draw_pill_label(d, w2p(0, -4.15)[0], w2p(3.25, 0)[1], "S14 G03 (F742)", font=F_TINY_B, fill=YELLOW_TAPE, outline=YELLOW_SHADOW, pad_x=6, pad_y=3)
    d.line([(b_s14[2], (b_s14[1] + b_s14[3]) / 2), w2p(2.95, -0.95)], fill=YELLOW_TAPE, width=1)

    # 8. Origin O(0,0,0), Route strip E4->E5, S03 pink radio (separated cleanly from train title!)
    o_pt = w2p(0.0, 0.0)
    draw_text(d, (o_pt[0] + 10, o_pt[1] - 7), "O (0,0,0)", font=F_TINY_B, fill=TEXT_LIGHT)

    rt_pt = w2p(1.38, 0.0)
    b_rt = draw_pill_label(d, w2p(0, -6.55)[0], w2p(-0.46, 0)[1], "ผัง E4->E5 [1.38,2.185,0]", font=F_TINY, fill="#7CE8FF", outline="#4CC3C8", pad_x=6, pad_y=3)
    d.line([(b_rt[2], (b_rt[1] + b_rt[3]) / 2), rt_pt], fill="#7CE8FF", width=1)

    s03_pt = w2p(1.44, -0.18)
    b_s03 = draw_pill_label(d, w2p(0, -6.55)[0], w2p(-1.26, 0)[1], "S03 วิทยุชมพู [1.44,0.02,-0.18]", font=F_TINY, fill=PINK_HI, outline=PINK_TAPE, pad_x=6, pad_y=3)
    d.line([(b_s03[2], b_s03[1] + 4), s03_pt], fill=PINK_TAPE, width=1)

    # Omitted column callout placed cleanly on open platform deck with leader to dashed box
    om_pt = w2p(4.65, 7.20)
    b_om = draw_pill_label(d, w2p(0, 2.35)[0], w2p(5.85, 0)[1], "งดเสา z=7.2 (ไม่ขวางบันได)", font=F_TINY, fill="#9DB6C6", bg="#162A3A", outline="#5B788A", pad_x=5, pad_y=3)
    d.line([(b_om[2], (b_om[1] + b_om[3]) / 2), (om_pt[0] - 8, om_pt[1])], fill="#6A8698", width=1)

    # Scale bar
    sb_x, sb_y = px0 + 162, py0 + 636
    d.line([(sb_x, sb_y), (sb_x + 2 * scale, sb_y)], fill=TEXT_LIGHT, width=4)
    for k in range(3):
        tx = sb_x + k * scale
        d.line([(tx, sb_y - 6), (tx, sb_y + 6)], fill=TEXT_LIGHT, width=2)
        draw_centered_text(d, tx, sb_y + 9, f"{k}m", font=F_TINY, fill=TEXT_LIGHT)

    # Bottom-left: SIDE ELEVATION (strictly Z-aligned with Plan View)
    ex0, ey0, ew, eh = 32, 876, 1080, 292
    d.rounded_rectangle([ex0, ey0, ex0 + ew, ey0 + eh], radius=10, fill=BG_CARD, outline="#2D4A60", width=2)
    draw_text(d, (ex0 + 20, ey0 + 10), "SIDE ELEVATION (รูปตัดแกน Z–Y แสดงระดับความสูง +Y ขึ้น เป็นเมตร)", font=F_H2, fill=ACCENT_CYAN)

    ey_zero = ey0 + 165
    ey_scale = 28.0

    def wy2p(wz: float, wy: float) -> tuple[float, float]:
        return (oz_u + wz * scale, ey_zero - wy * ey_scale)

    for gy, lbl in [
        (3.6, "+3.60m หลังคา"),
        (2.67, "+2.67m ป้าย E4"),
        (2.05, "+2.05m ประตู"),
        (0.0, "0.00m พื้นชาน"),
        (-1.6, "-1.60m ชานพัก"),
        (-3.2, "-3.20m ช่วงล่าง"),
    ]:
        v = ey_zero - gy * ey_scale
        d.line([(ex0 + 162, v), (ex0 + ew - 20, v)], fill="#233C50" if gy != 0 else "#4F7E99", width=2 if gy == 0 else 1)
        draw_text(d, (ex0 + 16, v - 8), lbl, font=F_TINY, fill=TEXT_LIGHT if gy in (0.0, -1.6) else TEXT_MUTED)

    # Platform slab & canopy
    a, b = wy2p(-7.2, 0.0), wy2p(7.4, -0.20)
    d.rectangle([a[0], a[1], b[0], b[1]], fill="#3C5E73", outline=ACCENT_GREEN, width=2)
    a, b = wy2p(-7.2, 3.65), wy2p(7.2, 3.55)
    d.rectangle([a[0], a[1], b[0], b[1]], fill="#4C6D80", outline="#8BB2C7")

    # Door opening & centered E4 sign
    a, b = wy2p(-0.75, 2.05), wy2p(0.75, 0.0)
    d.rectangle([a[0], a[1], b[0], b[1]], fill="#224D43", outline=ACCENT_GREEN, width=2)
    draw_centered_xy_text(d, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, "ประตู\n2.05m", font=F_TINY, fill=TEXT_LIGHT)

    sa, sb = wy2p(-1.20, 2.98), wy2p(1.20, 2.36)
    d.rectangle([sa[0], sa[1], sb[0], sb[1]], fill="#152B3D", outline=ACCENT_GREEN, width=2)
    draw_centered_xy_text(d, (sa[0] + sb[0]) / 2, (sa[1] + sb[1]) / 2, "E4 อโศก", font=F_TINY_B, fill=ACCENT_GREEN)

    # Upper stairs elevation
    pts_stair = [wy2p(7.40, 0.0)]
    for i in range(10):
        z_a = 7.40 + i * 0.28
        y_a = -i * 0.16
        pts_stair.append(wy2p(z_a, y_a - 0.16))
        pts_stair.append(wy2p(z_a + 0.28, y_a - 0.16))
    pts_stair.append(wy2p(12.20, -1.60))
    pts_stair.append(wy2p(12.20, -1.80))
    pts_stair.append(wy2p(10.05, -1.80))
    pts_stair.append(wy2p(7.25, -0.20))
    d.polygon(pts_stair, fill="#635434", outline=ACCENT_AMBER)

    d.line([wy2p(7.40, 0.92), wy2p(10.20, -0.68)], fill=ACCENT_AMBER, width=3)
    s01u, s01v = wy2p(8.95, -0.02)
    d.ellipse([s01u - 5, s01v - 5, s01u + 5, s01v + 5], fill=ACCENT_AMBER, outline=INK, width=2)
    draw_text(d, (s01u - 28, s01v - 38), "S01 มือจับราว", font=F_TINY_B, fill=ACCENT_AMBER)

    a, b = wy2p(10.25, 0.83), wy2p(10.45, 0.47)
    d.rectangle([a[0], a[1], b[0], b[1]], fill="#152B3D", outline=ACCENT_AMBER, width=2)
    draw_text(d, (b[0] + 8, a[1] - 6), "ป้ายไปเคหะ\n(y=+0.65m)", font=F_TINY, fill=ACCENT_AMBER)

    # Lower stair dashed box + clean label OUTSIDE right with leader (never overflowing box)
    a, b = wy2p(10.65, -1.60), wy2p(12.20, -3.20)
    draw_dashed_rect(d, (a[0], a[1], b[0], b[1]), ACCENT_RED, width=2, dash=6)
    draw_text(d, (b[0] + 10, (a[1] + b[1]) / 2 - 14), "ทางลงถนน\n(หัก -X)", font=F_TINY_B, fill="#FFB4A8")
    d.line([(b[0] + 2, (a[1] + b[1]) / 2), (b[0] + 8, (a[1] + b[1]) / 2)], fill=ACCENT_RED, width=2)

    # Right panel
    rx0, ry0, rw, rh = 1134, 118, 754, 1050
    d.rounded_rectangle([rx0, ry0, rx0 + rw, ry0 + rh], radius=10, fill=BG_CARD, outline="#2D4A60", width=2)
    draw_text(d, (rx0 + 22, ry0 + 14), "พิกัดโลกส่งต่อ 03 มูฟ & OneScene (เมตร, +Y ขึ้น)", font=F_H2, fill=ACCENT_CYAN)

    rows = [
        ("ช่องประตู + รั้วกั้น PSD", "[1.43..1.65, 0..2.05, ±0.75]", "VERIFIED", ACCENT_GREEN),
        ("ทางเข้ารถ S21 (เลนเข้า)", "[2.35 -> 0.85, 0.00, +0.345]", "VERIFIED", ACCENT_GREEN),
        ("ป้าย E4 อโศก (ผ่านประตู)", "[4.65, 2.67, 0.00] yaw -90°", "REUSE/ADAPT", ACCENT_GREEN),
        ("ผัง E4->E5 เหนือประตู", "[1.38, 2.185, 0.00] yaw -90°", "GAP (สร้างใหม่)", ACCENT_AMBER),
        ("S03 วิทยุชมพู รปภ. ตก", "[1.44, 0.02, -0.18] (เอว 0.98)", "HERO PROP", PINK_HI),
        ("S14 G03 ซ้าย (F742)", "[2.95, 0.00, -0.95] yaw +90°", "FOLD LOCK", YELLOW_TAPE),
        ("ทางลงช่วงบน (10 ขั้น)", "x=4.25..6.05 z=7.4..10.2", "ASSUMPTION", ACCENT_AMBER),
        ("S01 มือจับราวซ้าย", "[6.00, -0.02, 8.95] (+Z->ซ้าย+X)", "ASSUMPTION", ACCENT_AMBER),
        ("S19 เลนลงซ้าย G03", "x=5.60 z=8.24..9.64 y=-0.48..-1.28", "ASSUMPTION", ACCENT_AMBER),
        ("S20 ชานพัก + ปักเท้าหยุด", "[5.55, -1.60, 10.95]", "ASSUMPTION", ACCENT_AMBER),
        ("S20 จุดกลับตัว (U-turn)", "[5.15, -1.60, 11.20] -> x=4.70", "ASSUMPTION", ACCENT_AMBER),
        ("S20 ป้ายไปทางเคหะ", "[4.70, 0.65, 10.35] yaw 0°", "GAP (สร้างใหม่)", ACCENT_AMBER),
        ("S19-20 คนล้มทางลงถนน", "[3.35, -2.24, 11.42] (หัก -X)", "ASSUMPTION", ACCENT_RED),
    ]
    y_cur = ry0 + 54
    for name, coord, status, col in rows:
        d.rounded_rectangle([rx0 + 18, y_cur, rx0 + rw - 18, y_cur + 40], radius=6, fill="#122433", outline="#243D52")
        draw_text(d, (rx0 + 26, y_cur + 9), name, font=F_BOLD, fill=TEXT_LIGHT)
        coord_font = F_TINY if len(coord) > 31 else F_SMALL
        draw_text(d, (rx0 + 236, y_cur + (12 if coord_font is F_TINY else 10)), coord, font=coord_font, fill=ACCENT_CYAN)
        draw_text(d, (rx0 + 592, y_cur + 10), status, font=F_SMALL, fill=col)
        y_cur += 46

    gy0 = y_cur + 12
    d.rounded_rectangle([rx0 + 18, gy0, rx0 + rw - 18, ry0 + rh - 18], radius=8, fill="#241D18", outline=ACCENT_AMBER, width=2)
    draw_text(d, (rx0 + 30, gy0 + 12), "จุดที่ยังตรวจผังอโศกจริงไม่ได้ (แยกจากสิ่งที่ยืนยันได้แล้ว)", font=F_H2, fill=ACCENT_AMBER)
    gaps = [
        "1. ระยะ Z จริงระหว่างประตูรถกับหัวบันไดลง Concourse ฝั่งเคหะ (สมมติ z=+7.40 ม.)",
        "2. รูปทรงชานพัก (U-turn vs L-turn) และแนว Paid Area / Fare Gate: ถ้า S19-20 อยู่นอก",
        "   Paid Area จริง G03 ต้องผ่านประตูตั๋วกลับเข้า -> เสนอ 00 วางใน Paid Area",
        "3. หมายเลขทางออกอโศก (Exit 1-6) -> เว้นเลขทางออกไว้ก่อนตาม BTS_PLATFORM_V1.md",
        "4. ความสูงชั้น Concourse และจำนวนขั้นจริง (ใช้สเปก P3-A: 10 ขั้น x 0.16 ม. = 1.60 ม.)",
        "5. งดเสา x=4.65, z=7.20 ตาม BTS_PLATFORM_V1.md เพื่อเปิดทางเข้าบันได/เลนกลับขึ้น",
        "6. ป้ายคลังเดิมขาด 'E5 พร้อมพงษ์' และ 'ไปทางเคหะ' (มีเฉพาะ E4, E6-10 และคูคต)",
        "7. กฎมือขวา: เดินมุ่ง +Z (+Y ขึ้น) -> ซ้ายมือคือ +X (x=5.60) ขวามือคือ -X (x=4.70)",
        "   ไม่ทำกล้องหรือคีย์ท่าซ้ำ (ส่งเฉพาะผัง/จุดยึด/สิ่งเห็น-ซ่อนให้ 03 & OneScene)",
    ]
    gy = gy0 + 48
    for line in gaps:
        draw_text(d, (rx0 + 30, gy), line, font=F_SMALL, fill="#F3E4CE")
        gy += 26

    out = OUT_DIR / "01_asok_blockout_plan.png"
    im.save(out, optimize=True)
    return out


def _draw_wrist_strap_loop(
    d: ImageDraw.ImageDraw,
    eye_x: float,
    eye_y: float,
    side: int,
    s: float,
) -> None:
    """Draw a continuous drooping wrist-strap cord attached to the eyelet lug."""
    # side = -1 (left on front view), +1 (right on back view)
    lug_w, lug_h = int(6 * s), int(10 * s)
    if side < 0:
        d.rounded_rectangle([eye_x - lug_w, eye_y - lug_h // 2, eye_x + 2, eye_y + lug_h // 2], radius=2, fill="#1E262E", outline=INK, width=2)
        anchor_x = eye_x - lug_w + 1
    else:
        d.rounded_rectangle([eye_x - 2, eye_y - lug_h // 2, eye_x + lug_w, eye_y + lug_h // 2], radius=2, fill="#1E262E", outline=INK, width=2)
        anchor_x = eye_x + lug_w - 1

    # Smooth teardrop cord loop emerging from anchor and returning cleanly to anchor
    pts = []
    steps = 28
    for i in range(steps + 1):
        t = i / steps  # 0..1
        ang = t * math.pi * 2.0
        # Outward loop centered slightly below eyelet
        lx = anchor_x + side * (math.sin(t * math.pi) ** 0.85) * (24.0 * s)
        ly = eye_y + math.sin(ang) * (10.0 * s) + (math.sin(t * math.pi) ** 1.2) * (16.0 * s)
        # Force smooth drooping teardrop profile
        dx = math.sin(t * math.pi) * (24.0 * s)
        dy = (1.0 - math.cos(t * math.pi * 2.0)) * 0.5 * (24.0 * s) - math.sin(t * math.pi * 2.0) * (14.0 * s)
        pts.append((anchor_x + side * dx, eye_y + dy))
    # Outer dark outline then inner dark-gray cord highlight
    d.line(pts, fill=INK, width=8, joint="curve")
    d.line(pts, fill="#2E3944", width=4, joint="curve")


def draw_pink_radio_front(d: ImageDraw.ImageDraw, cx: int, cy: int, s: float = 2.35) -> dict[str, tuple[float, float]]:
    bw, bh = int(60 * s), int(135 * s)
    x0, y0 = cx - bw // 2, cy - bh // 2
    x1, y1 = x0 + bw, y0 + bh

    ant_w, ant_h = int(12 * s), int(110 * s)
    ax0 = x1 - int(18 * s)
    d.rounded_rectangle([ax0, y0 - ant_h, ax0 + ant_w, y0 + 4], radius=5, fill="#1E252C", outline=INK, width=4)
    for kx in (x0 + int(14 * s), x0 + int(32 * s)):
        d.rounded_rectangle([kx, y0 - int(18 * s), kx + int(12 * s), y0 + 2], radius=3, fill="#38434E", outline=INK, width=3)

    # Attached wrist strap eyelet + cord loop at upper-left corner
    _draw_wrist_strap_loop(d, x0 + 2, y0 + int(14 * s), side=-1, s=s)

    # Left PTT button
    ptt_y0, ptt_y1 = y0 + int(32 * s), y0 + int(60 * s)
    d.rounded_rectangle([x0 - int(7 * s), ptt_y0, x0 + 2, ptt_y1], radius=4, fill="#4C5A67", outline=INK, width=3)

    d.rounded_rectangle([x0, y0, x1, y1], radius=int(10 * s), fill="#29323B", outline=INK, width=5)
    d.rounded_rectangle([x0 + 8, y0 + 8, x1 - 8, y1 - 8], radius=int(7 * s), fill="#323D47", outline="#4B5B69", width=2)

    for i in range(6):
        sy = y0 + int((16 + i * 7) * s)
        d.rounded_rectangle([x0 + int(10 * s), sy, x1 - int(10 * s), sy + int(3.2 * s)], radius=2, fill="#11181F")
    d.ellipse([x0 + int(8 * s), y0 + int(7 * s), x0 + int(14 * s), y0 + int(13 * s)], fill="#55D977", outline=INK, width=2)
    d.rectangle([x0 + int(12 * s), y0 + int(60 * s), x1 - int(12 * s), y0 + int(68 * s)], fill="#4D5A66", outline=INK, width=2)

    for r in range(4):
        for c in range(3):
            kx = x0 + int((11 + c * 14) * s)
            ky = y0 + int((75 + r * 12) * s)
            d.rounded_rectangle([kx, ky, kx + int(10 * s), ky + int(8 * s)], radius=2, fill="#1D252C", outline=INK, width=2)

    ty0 = y0 + int(74 * s)
    ty1 = y0 + int(108 * s)
    d.rectangle([x0 - 3, ty0, x1 + 3, ty1], fill=PINK_TAPE, outline=INK, width=4)
    d.line([(x0 - 2, ty0 + int(11 * s)), (x1 + 2, ty0 + int(13 * s))], fill=PINK_SHADOW, width=3)
    d.line([(x0 - 2, ty0 + int(23 * s)), (x1 + 2, ty0 + int(21 * s))], fill=PINK_SHADOW, width=3)
    d.rectangle([x0 + int(4 * s), ty0 + 4, x0 + int(11 * s), ty1 - 4], fill=PINK_HI)

    # Bottom-right 22-deg dog-ear fold tab
    fx, fy = x1 + 3, ty1
    tab = [
        (fx, fy - int(11 * s)),
        (fx - int(14 * s), fy + int(2 * s)),
        (fx - int(2 * s), fy + int(7 * s)),
        (fx + int(6 * s), fy - int(3 * s)),
    ]
    d.polygon(tab, fill=PINK_HI, outline=INK)
    d.line([tab[0], tab[1], tab[2], tab[3], tab[0]], fill=INK, width=3)
    d.line([tab[0], tab[2]], fill=PINK_SHADOW, width=2)

    return {
        "top": (x0, y0 - ant_h),
        "body_top": (x0, y0),
        "body_bot": (x0, y1),
        "tape_top": (x0, ty0),
        "tape_bot": (x0, ty1),
        "ptt": (x0 - int(7 * s), (ptt_y0 + ptt_y1) / 2),
        "tab": (fx + int(4 * s), fy),
    }


def draw_pink_radio_back(d: ImageDraw.ImageDraw, cx: int, cy: int, s: float = 2.35) -> dict[str, tuple[float, float]]:
    bw, bh = int(60 * s), int(135 * s)
    x0, y0 = cx - bw // 2, cy - bh // 2
    x1, y1 = x0 + bw, y0 + bh

    ant_w, ant_h = int(12 * s), int(110 * s)
    ax0 = x0 + int(6 * s)
    d.rounded_rectangle([ax0, y0 - ant_h, ax0 + ant_w, y0 + 4], radius=5, fill="#1E252C", outline=INK, width=4)
    for kx in (x1 - int(26 * s), x1 - int(44 * s)):
        d.rounded_rectangle([kx, y0 - int(18 * s), kx + int(12 * s), y0 + 2], radius=3, fill="#38434E", outline=INK, width=3)

    # Attached wrist strap eyelet + cord loop at upper-right corner (mirrored from front)
    _draw_wrist_strap_loop(d, x1 - 2, y0 + int(14 * s), side=1, s=s)

    # Right PTT button (mirrored from front left)
    d.rounded_rectangle([x1 - 2, y0 + int(32 * s), x1 + int(7 * s), y0 + int(60 * s)], radius=4, fill="#4C5A67", outline=INK, width=3)

    d.rounded_rectangle([x0, y0, x1, y1], radius=int(10 * s), fill="#232A31", outline=INK, width=5)
    d.rounded_rectangle([x0 + int(6 * s), y0 + int(18 * s), x1 - int(6 * s), y1 - int(8 * s)], radius=int(6 * s), fill="#2B343D", outline="#151C22", width=3)

    # Pink tape band running behind lower edge of belt clip
    ty0 = y0 + int(74 * s)
    ty1 = y0 + int(108 * s)
    d.rectangle([x0 - 3, ty0, x1 + 3, ty1], fill=PINK_TAPE, outline=INK, width=4)
    d.line([(x0 + int(16 * s), ty0), (x0 + int(16 * s), ty1)], fill=PINK_SHADOW, width=4)
    d.line([(x0 - 2, ty0 + int(13 * s)), (x1 + 2, ty0 + int(11 * s))], fill=PINK_SHADOW, width=3)

    # Peeking pink dog-ear tip on bottom-LEFT back edge (matches Front bottom-right tab!)
    peek = [
        (x0 - 3, ty1 - int(10 * s)),
        (x0 - int(10 * s), ty1 - int(1 * s)),
        (x0 - 3, ty1 + int(4 * s)),
    ]
    d.polygon(peek, fill=PINK_HI, outline=INK)
    d.line([peek[0], peek[1], peek[2]], fill=INK, width=3)

    # Drop shadow beneath belt clip over body and pink tape for clear 3D depth
    cw = int(24 * s)
    clip_y0, clip_y1 = y0 + int(16 * s), y0 + int(82 * s)
    d.rounded_rectangle([cx - cw // 2 + 5, clip_y0 + 6, cx + cw // 2 + 6, clip_y1 + 7], radius=6, fill="#16101B")

    # Spring belt clip
    d.rounded_rectangle([cx - cw // 2, clip_y0, cx + cw // 2, clip_y1], radius=6, fill="#4A5662", outline=INK, width=4)
    d.rectangle([cx - cw // 2 + 5, clip_y0 + 4, cx + cw // 2 - 5, clip_y0 + 14], fill="#6C7C8B", outline=INK, width=2)
    for sx in (-6, 6):
        d.ellipse([cx + int(sx * s) - 4, clip_y0 + int(9 * s) - 4, cx + int(sx * s) + 4, clip_y0 + int(9 * s) + 4], fill="#1D242B")

    return {
        "strap": (x1 + int(24 * s), y0 + int(20 * s)),
        "clip_edge": (cx + cw // 2, clip_y1 - int(16 * s)),
        "ptt_bot": y0 + int(60 * s),
    }


def build_02_guard_radio_pink() -> Path:
    W, H = 1600, 1000
    im = Image.new("RGB", (W, H), BG_DARK)
    d = ImageDraw.Draw(im)
    draw_header(
        d,
        W,
        "02 อาร์ต • พร็อพสองด้าน: วิทยุ รปภ. เทปชมพู (prop_guard_radio_pink_tape)",
        "เจ้าของ: รปภ. 05 / 05A / Z05 (เอวขวา y = 0.98 ม.) | ช็อต: S03, S10, S11, S13, S29, S30 | แยกขาดจากสายบัตร G03",
        "HERO PROP 1/2 • PINK TAPE",
    )

    d.rounded_rectangle([32, 118, 1030, 968], radius=10, fill=BG_PAPER, outline="#3B566B", width=3)
    draw_text(d, (56, 134), "TWO-SIDED TURNAROUND (ตัวเครื่อง 6.0 × 13.5 ซม. | รวมเสา 24.5 ซม.)", font=F_H2, fill=INK)

    for gx in range(60, 1010, 40):
        d.line([(gx, 175), (gx, 915)], fill="#DDD7C8", width=1)
    for gy in range(180, 915, 40):
        d.line([(60, gy), (1010, gy)], fill="#DDD7C8", width=1)

    s = 2.35
    f_pts = draw_pink_radio_front(d, 285, 620, s=s)
    b_pts = draw_pink_radio_back(d, 655, 620, s=s)

    draw_centered_text(d, 285, 818, "FRONT (ด้านหน้า)", font=F_H2, fill=INK)
    draw_centered_text(d, 655, 818, "BACK (ด้านหลัง + คลิปเอว)", font=F_H2, fill=INK)

    # Dimension brackets: total height 24.5 cm (outer left), body height 13.5 cm (inner left), tape band 3.4 cm (mid)
    bx_tot = 128
    d.line([(bx_tot, f_pts["top"][1]), (bx_tot, f_pts["body_bot"][1])], fill=INK, width=2)
    d.line([(bx_tot - 7, f_pts["top"][1]), (bx_tot + 7, f_pts["top"][1])], fill=INK, width=2)
    d.line([(bx_tot - 7, f_pts["body_bot"][1]), (bx_tot + 7, f_pts["body_bot"][1])], fill=INK, width=2)
    draw_text(d, (46, 360), "24.5 ซม.\n(รวมเสา)", font=F_SMALL_B, fill=INK)

    bx_body = 166
    d.line([(bx_body, f_pts["body_top"][1]), (bx_body, f_pts["body_bot"][1])], fill="#4B5B69", width=2)
    d.line([(bx_body - 6, f_pts["body_top"][1]), (bx_body + 6, f_pts["body_top"][1])], fill="#4B5B69", width=2)
    d.line([(bx_body - 6, f_pts["body_bot"][1]), (bx_body + 6, f_pts["body_bot"][1])], fill="#4B5B69", width=2)
    draw_text(d, (46, 650), "13.5 ซม.\n(ตัวเครื่อง)", font=F_TINY, fill="#4B5B69")

    # Tape band height bracket right of front tape
    bx_tp = 374
    d.line([(bx_tp, f_pts["tape_top"][1]), (bx_tp, f_pts["tape_bot"][1])], fill=PINK_SHADOW, width=2)
    d.line([(bx_tp - 5, f_pts["tape_top"][1]), (bx_tp + 5, f_pts["tape_top"][1])], fill=PINK_SHADOW, width=2)
    d.line([(bx_tp - 5, f_pts["tape_bot"][1]), (bx_tp + 5, f_pts["tape_bot"][1])], fill=PINK_SHADOW, width=2)
    draw_text(d, (384, (f_pts["tape_top"][1] + f_pts["tape_bot"][1]) / 2 - 9), "แถบ 3.4 ซม.", font=F_TINY_B, fill=PINK_SHADOW)

    # Clean, non-overlapping callouts
    draw_text(d, (46, 560), "ปุ่ม PTT\n(S30 นิ้วโป้ง)", font=F_SMALL, fill=INK)
    d.line([(138, 578), (192, 578)], fill=INK, width=2)
    draw_arrow(d, (192, 578), (f_pts["ptt"][0] - 4, f_pts["ptt"][1] + 10), INK, width=2, head=9)

    draw_text(d, (396, 732), "ปลายเทปชมพูพับย้อน\nมุมล่างขวา (22°)\nเห็นตรงกัน S03/S11/S30", font=F_SMALL_B, fill=PINK_SHADOW)
    draw_arrow(d, (392, 742), (f_pts["tab"][0] + 2, f_pts["tab"][1] + 2), PINK_SHADOW, width=3, head=10)

    draw_text(d, (818, 412), "สายคล้องข้อมือ\n(ยึดห่วงมุมบน\nS11 ตึง->คลาย)", font=F_SMALL, fill=INK)
    draw_arrow(d, (812, 434), (b_pts["strap"][0] - 4, b_pts["strap"][1] + 12), INK, width=2, head=9)

    # Elbowed leader routed cleanly BELOW wrist strap and PTT button directly to belt clip
    draw_text(d, (818, 636), "คลิปเอวสปริง\n(S10 ปัดหลุด)", font=F_SMALL, fill=INK)
    elbow_y = b_pts["ptt_bot"] + 34
    d.line([(812, 650), (748, 650), (748, elbow_y), (702, elbow_y)], fill=INK, width=2)
    draw_arrow(d, (702, elbow_y), (b_pts["clip_edge"][0] + 4, elbow_y - 26), INK, width=2, head=9)

    # Scale bar matched to s = 2.35
    d.line([(64, 910), (64 + int(100 * s), 910)], fill=INK, width=4)
    for mm, lbl in [(0, "0"), (50, "5 ซม."), (100, "10 ซม. (0.10 ม.)")]:
        tx = 64 + int(mm * s)
        d.line([(tx, 904), (tx, 916)], fill=INK, width=2)
        draw_text(d, (tx - (0 if mm == 0 else 16), 920), lbl, font=F_SMALL, fill=INK)

    # Right panel
    rx = 1054
    d.rounded_rectangle([rx, 118, 1568, 968], radius=10, fill=BG_CARD, outline="#2D4A60", width=2)
    draw_text(d, (rx + 20, 134), "กฎแยกพร็อพเด็ดขาด (ANTI-CONFUSION)", font=F_H2, fill=PINK_HI)

    d.rounded_rectangle([rx + 20, 176, 1548, 298], radius=8, fill="#101E2B", outline=PINK_TAPE, width=2)
    d.rectangle([rx + 36, 194, rx + 96, 254], fill=PINK_TAPE, outline=TEXT_LIGHT, width=2)
    draw_text(d, (rx + 110, 190), "วิทยุ รปภ. 05/Z05 • #E0488A (ชมพูสด)", font=F_BOLD, fill=PINK_HI)
    draw_text(d, (rx + 110, 218), "ทรงกล่องหนา+เสา • ติดเอวขวา y=0.98 ม.", font=F_SMALL, fill=TEXT_LIGHT)
    draw_text(d, (rx + 110, 242), "ช็อต: S03, S10, S11, S13, S29, S30", font=F_SMALL, fill=TEXT_MUTED)
    draw_text(d, (rx + 36, 266), "ห้ามใช้เทปชมพู รปภ. แทนสายบัตรเทปเหลือง G03 เด็ดขาด", font=F_BOLD, fill=ACCENT_AMBER)

    d.rounded_rectangle([rx + 20, 312, 1548, 410], radius=8, fill="#101E2B", outline=YELLOW_TAPE, width=2)
    d.rectangle([rx + 36, 330, rx + 96, 390], fill=YELLOW_TAPE, outline=TEXT_LIGHT, width=2)
    draw_text(d, (rx + 110, 326), "เทียบกับ: สายบัตร G03 • #F2C92E (เหลือง)", font=F_BOLD, fill=YELLOW_TAPE)
    draw_text(d, (rx + 110, 354), "ซองบัตรบาง+สายคล้องคอ • อก/ข้างขวา y=1.16 ม.", font=F_SMALL, fill=TEXT_LIGHT)
    draw_text(d, (rx + 110, 378), "ต่างสี 275° + ต่างทรงชัดแม้ย่อขาวดำ 270×480", font=F_SMALL, fill=TEXT_MUTED)

    draw_text(d, (rx + 20, 430), "ความต่อเนื่องของวิทยุในคิว V3", font=F_H2, fill=ACCENT_CYAN)
    cues = [
        ("S03 (F72–119)", "หลุดจากเอว ร่วงชนขอบประตู [1.44, 0.02, -0.18]\nอยู่กลางล่างเฟรมมือถือ ตัดก่อนเห็นคนรับ"),
        ("S10 (F480–539)", "บานเปิด รปภ. 05/Z05 เซ มือปัดเข็มขัดขวา"),
        ("S11 (F540–599)", "มาโคร 3/4 ต่ำ สายคล้องตึง->คลาย กระแทกมุม\nหมุนให้ด้านหน้าเทปชมพู + ปลายพับหงายขึ้น"),
        ("S13 (F648–707)", "ลุงก้มเก็บยื่นจากซ้าย รปภ. คว้าแขนขวา"),
        ("S29–30 (17:33)", "คลิปก่อนอโศก: 05/05A ยกวิทยุ นิ้วโป้งกด PTT\nวางปลายพับเทปชมพูตำแหน่งเดียวกับ S11"),
    ]
    cy = 468
    for tag, desc in cues:
        d.rounded_rectangle([rx + 20, cy, 1548, cy + 72], radius=6, fill="#122433", outline="#264056")
        draw_text(d, (rx + 32, cy + 8), tag, font=F_BOLD, fill=ACCENT_AMBER)
        draw_text(d, (rx + 32, cy + 30), desc, font=F_SMALL, fill=TEXT_LIGHT)
        cy += 80

    d.rounded_rectangle([rx + 20, 880, 1548, 952], radius=6, fill="#241D18", outline=ACCENT_AMBER)
    draw_text(d, (rx + 32, 892), "Catalog Check: คลังมีเฉพาะ furn_vhf_radio_desk_lamp (ตั้งโต๊ะ)", font=F_SMALL, fill=ACCENT_AMBER)
    draw_text(d, (rx + 32, 918), "สถานะ: GAP_NEW_HERO_PROP • ORIGINAL_PENDING_REVIEW", font=F_SMALL, fill=TEXT_LIGHT)

    out = OUT_DIR / "02_prop_guard_radio_pink.png"
    im.save(out, optimize=True)
    return out


def _draw_break_ribbon_top(d: ImageDraw.ImageDraw, cx: float, y_top: float, half_w: float) -> None:
    """Draw a clean zigzag break line across the top of a cropped lanyard ribbon."""
    pts = []
    n = 6
    for i in range(n + 1):
        px = (cx - half_w - 4) + (2 * half_w + 8) * (i / n)
        py = y_top + (-5 if i % 2 == 0 else 5)
        pts.append((px, py))
    d.line(pts, fill=BG_PAPER, width=7)
    d.line(pts, fill="#5C6C78", width=2)


def draw_g03_card(d: ImageDraw.ImageDraw, cx: int, cy: int, back: bool = False, s: float = 2.6) -> tuple[int, int]:
    hw, hh = int(68 * s), int(102 * s)
    x0, y0 = cx - hw // 2, cy - hh // 2 + int(45 * s)
    x1, y1 = x0 + hw, y0 + hh

    # Parallel twin lanyard ribbons rising smoothly to a zigzag break line
    rw = int(13 * s)
    strap_top = y0 - int(112 * s)
    left_rib = [
        (cx - int(22 * s), strap_top),
        (cx - int(22 * s) + rw, strap_top),
        (cx - int(3 * s) + rw // 2, y0 - int(24 * s)),
        (cx - int(10 * s), y0 - int(24 * s)),
    ]
    right_rib = [
        (cx + int(22 * s) - rw, strap_top),
        (cx + int(22 * s), strap_top),
        (cx + int(10 * s), y0 - int(24 * s)),
        (cx + int(3 * s) - rw // 2, y0 - int(24 * s)),
    ]
    for rib in (left_rib, right_rib):
        d.polygon(rib, fill=LANYARD_NAVY, outline=INK)
        d.line(rib + [rib[0]], fill=INK, width=3)
    # Subtle weave center stitch lines
    d.line([((left_rib[0][0] + left_rib[1][0]) / 2, strap_top + 4), ((left_rib[2][0] + left_rib[3][0]) / 2, y0 - int(24 * s))], fill="#2E445E", width=2)
    d.line([((right_rib[0][0] + right_rib[1][0]) / 2, strap_top + 4), ((right_rib[2][0] + right_rib[3][0]) / 2, y0 - int(24 * s))], fill="#2E445E", width=2)
    _draw_break_ribbon_top(d, cx, strap_top, int(24 * s))
    draw_centered_text(d, cx, strap_top - 22, "สายคล้องยาว 42 ซม. ถึงปกคอ", font=F_TINY, fill="#4A5B68")

    # Plastic clip between strap and sleeve
    cl_w, cl_h = int(18 * s), int(28 * s)
    cy0 = y0 - cl_h + 4
    d.rounded_rectangle([cx - cl_w // 2, cy0, cx + cl_w // 2, y0 + 6], radius=4, fill="#3B4652", outline=INK, width=4)
    if back:
        d.rectangle([cx - int(4 * s), cy0 + int(4 * s), cx + int(4 * s), cy0 + int(18 * s)], fill="#637382", outline=INK, width=2)
    else:
        d.ellipse([cx - int(3 * s), cy0 + int(15 * s), cx + int(3 * s), cy0 + int(21 * s)], fill="#1A2229")

    # Yellow tape band wrapping strap above clip
    tw, th = int(26 * s), int(32 * s)
    tx0 = cx - tw // 2
    ty0 = y0 - int(44 * s)
    tx1, ty1 = tx0 + tw, ty0 + th
    d.rounded_rectangle([tx0, ty0, tx1, ty1], radius=3, fill=YELLOW_TAPE, outline=INK, width=4)

    tan28 = math.tan(math.radians(28))
    if not back:
        d.rectangle([tx0 + 4, ty0 + 4, tx0 + int(5 * s), ty1 - 4], fill=YELLOW_HI)
        # Exact 28-deg diagonal dog-ear fold from top-right pointing down-left
        fold_len = int(18 * s)
        fold_dy = fold_len * tan28
        fold_pts = [
            (tx1 + 1, ty0 + int(4 * s)),
            (tx1 - fold_len, ty0 + int(4 * s) + fold_dy),
            (tx1 + int(3 * s), ty0 + int(4 * s) + fold_dy + int(2 * s)),
        ]
        d.polygon([(p[0] - 2, p[1] + 4) for p in fold_pts], fill=YELLOW_SHADOW)
        d.polygon(fold_pts, fill=YELLOW_HI, outline=INK)
        d.line([fold_pts[0], fold_pts[1], fold_pts[2], fold_pts[0]], fill=INK, width=3)
        # Secondary horizontal crease below fold
        d.line([(tx0 + int(6 * s), ty0 + int(23 * s)), (tx1 - int(3 * s), ty0 + int(23 * s))], fill=YELLOW_SHADOW, width=3)
    else:
        d.line([(tx0 + int(7 * s), ty0 + 2), (tx0 + int(7 * s), ty1 - 2)], fill=YELLOW_SHADOW, width=4)
        peek = [
            (tx0, ty0 + int(5 * s)),
            (tx0 - int(7 * s), ty0 + int(15 * s)),
            (tx0, ty0 + int(18 * s)),
        ]
        d.polygon(peek, fill=YELLOW_TAPE, outline=INK)
        d.line([peek[0], peek[1], peek[2]], fill=INK, width=3)

    d.rounded_rectangle([x0, y0, x1, y1], radius=int(7 * s), fill="#D8E2E6", outline=INK, width=4)
    d.rounded_rectangle([cx - int(10 * s), y0 + int(4 * s), cx + int(10 * s), y0 + int(9 * s)], radius=3, fill=BG_PAPER, outline=INK, width=2)

    pad_x, pad_y = int(7 * s), int(12 * s)
    cx0, cy_c0, cx1, cy_c1 = x0 + pad_x, y0 + pad_y, x1 - pad_x, y1 - int(6 * s)
    if not back:
        d.rounded_rectangle([cx0, cy_c0, cx1, cy_c1], radius=4, fill="#F3EFE4", outline="#7A8A94", width=2)
        d.rectangle([cx0 + 1, cy_c0 + 1, cx1 - 1, cy_c0 + int(16 * s)], fill="#2A4B7C")
        d.rectangle([cx0 + int(8 * s), cy_c0 + int(6 * s), cx1 - int(8 * s), cy_c0 + int(10 * s)], fill="#B5CCE8")
        px0, py0_b = cx - int(14 * s), cy_c0 + int(22 * s)
        d.rectangle([px0, py0_b, px0 + int(28 * s), py0_b + int(32 * s)], fill="#A8BDC9", outline="#4E6573", width=2)
        d.ellipse([cx - int(6 * s), py0_b + int(5 * s), cx + int(6 * s), py0_b + int(17 * s)], fill="#5F7685")
        d.pieslice([cx - int(11 * s), py0_b + int(18 * s), cx + int(11 * s), py0_b + int(38 * s)], 180, 360, fill=W16_BLUE)
        d.rectangle([cx0 + int(8 * s), cy_c0 + int(60 * s), cx1 - int(8 * s), cy_c0 + int(64 * s)], fill="#4E5B66")
        d.rectangle([cx0 + int(12 * s), cy_c0 + int(68 * s), cx1 - int(12 * s), cy_c0 + int(71 * s)], fill="#8C99A3")
        for bi in range(14):
            bx = cx0 + int((7 + bi * 2.9) * s)
            bw_b = 2 if bi % 3 == 0 else 4
            d.rectangle([bx, cy_c1 - int(11 * s), bx + bw_b, cy_c1 - int(3 * s)], fill=INK)
    else:
        d.rounded_rectangle([cx0, cy_c0, cx1, cy_c1], radius=4, fill="#E7E2D6", outline="#7A8A94", width=2)
        d.rectangle([cx0 + 1, cy_c0 + int(12 * s), cx1 - 1, cy_c0 + int(24 * s)], fill="#232A31")
        for li in range(3):
            ly = cy_c0 + int((42 + li * 7) * s)
            d.rectangle([cx0 + int(8 * s), ly, cx1 - int(8 * s), ly + 3], fill="#9CA5AB")

    return (cx, ty0 + th // 2)


def build_03_g03_card_yellow() -> Path:
    W, H = 1600, 1080
    im = Image.new("RGB", (W, H), BG_DARK)
    d = ImageDraw.Draw(im)
    draw_header(
        d,
        W,
        "02 อาร์ต • พร็อพสองด้าน + ล็อกรอยพับ: สายบัตร G03 (prop_g03_card_yellow_tape)",
        "เจ้าของ: G03 เสื้อฟ้า W16/T16 | ล็อกรอยพับสามเหลี่ยม 28° ข้าม S14 (F742) -> S46 (X45% Y48%) -> S47 (ค้าง F742 38f)",
        "HERO PROP 2/2 • FOLD LOCK",
    )

    d.rounded_rectangle([32, 118, 970, 1048], radius=10, fill=BG_PAPER, outline="#3B566B", width=3)
    draw_text(d, (54, 134), "TWO-SIDED TURNAROUND (ซอง 6.8×10.2 ซม. | แถบเทปเหลือง 2.2×3.0 ซม.)", font=F_H2, fill=INK)

    for gx in range(56, 950, 40):
        d.line([(gx, 175), (gx, 990)], fill="#DDD7C8", width=1)
    for gy in range(180, 990, 40):
        d.line([(56, gy), (950, gy)], fill="#DDD7C8", width=1)

    s = 2.6
    fx_f, fy_f = draw_g03_card(d, 285, 600, back=False, s=s)
    draw_g03_card(d, 705, 600, back=True, s=s)

    draw_centered_text(d, 285, 922, "FRONT (ด้านหน้า)", font=F_H2, fill=INK)
    draw_centered_text(d, 705, 922, "BACK (ด้านหลัง)", font=F_H2, fill=INK)

    # Larger Zoom inset with exact 28-deg fold + angle arc + generous padding
    izx0, izy0, izx1, izy1 = 404, 192, 602, 408
    d.rounded_rectangle([izx0, izy0, izx1, izy1], radius=8, fill="#FFFBF0", outline=YELLOW_SHADOW, width=3)
    draw_centered_text(d, (izx0 + izx1) / 2, izy0 + 10, "ซูมรอยพับ 28° (ห้ามกลับ)", font=F_SMALL_B, fill=INK)

    bx0, by0, bx1, by1 = izx0 + 44, izy0 + 46, izx1 - 44, izy1 - 46
    d.rectangle([bx0, by0, bx1, by1], fill=YELLOW_TAPE, outline=INK, width=4)
    tan28 = math.tan(math.radians(28))
    zlen = 90
    zdy = zlen * tan28
    ztop_y = by0 + 16
    zfold = [(bx1 + 2, ztop_y), (bx1 - zlen, ztop_y + zdy), (bx1 + 10, ztop_y + zdy + 8)]
    d.polygon([(p[0] - 3, p[1] + 5) for p in zfold], fill=YELLOW_SHADOW)
    d.polygon(zfold, fill=YELLOW_HI, outline=INK)
    d.line([zfold[0], zfold[1], zfold[2], zfold[0]], fill=INK, width=3)
    # Dashed horizontal reference + 28 deg angle arc at top-right vertex
    d.line([(bx0 + 10, ztop_y), (bx1 - 6, ztop_y)], fill="#8A6910", width=1)
    d.arc([bx1 - 46, ztop_y - 23, bx1 + 2, ztop_y + 23], start=152, end=180, fill=ACCENT_RED, width=2)
    draw_text(d, (bx1 - 74, ztop_y - 18), "28°", font=F_TINY_B, fill=ACCENT_RED)
    # Secondary crease
    d.line([(bx0 + 14, by1 - 24), (bx1 - 8, by1 - 24)], fill=YELLOW_SHADOW, width=4)
    draw_centered_text(d, (izx0 + izx1) / 2, izy1 - 30, "18×12 มม. ชี้ลงซ้าย", font=F_TINY_B, fill=INK)
    draw_arrow(d, (izx0, izy0 + 145), (fx_f + 35, fy_f - 10), YELLOW_SHADOW, width=3, head=10)

    draw_arrow(d, (830, 565), (748, 565), INK, width=2, head=9)
    draw_text(d, (836, 536), "สปริงคลิป\n(จุดกระทบ\nS45)", font=F_SMALL, fill=INK)

    draw_arrow(d, (138, 502), (242, 502), YELLOW_SHADOW, width=3, head=10)
    draw_text(d, (54, 472), "เทปเหลือง\n#F2C92E\nพันซ่อมสาย", font=F_SMALL, fill=INK)

    draw_arrow(d, (138, 750), (190, 750), INK, width=2, head=9)
    draw_text(d, (54, 722), "บัตรโรงงาน\nไม่ใส่ชื่อ\nบริษัทจริง", font=F_SMALL, fill=INK)

    # Scale bar with 0, 5 cm, 10 cm ticks
    d.line([(60, 995), (60 + int(100 * s), 995)], fill=INK, width=4)
    for mm, lbl in [(0, "0"), (50, "5 ซม."), (100, "10 ซม. (0.10 ม.)")]:
        tx = 60 + int(mm * s)
        d.line([(tx, 989), (tx, 1001)], fill=INK, width=2)
        draw_text(d, (tx - (0 if mm == 0 else 18), 1006), lbl, font=F_SMALL, fill=INK)

    # Right panel: S46 & S47 9:16 alignment frames
    rx = 994
    d.rounded_rectangle([rx, 118, 1568, 1048], radius=10, fill=BG_CARD, outline="#2D4A60", width=2)
    draw_text(d, (rx + 20, 134), "ล็อกตำแหน่งรอยพับข้าม S14 / S46 / S47", font=F_H2, fill=YELLOW_TAPE)

    fw, fh = 240, 426
    fy_box = 182
    f1x = rx + 32
    f2x = rx + 302
    for fx_box, title, sub, is_s47 in [
        (f1x, "S46 มาโคร (F2952–3023)", "นิ่ง >=18f • ไหล่ขวาบังหน้า", False),
        (f2x, "S47 คลิปจริง (F3024–3071)", "F736–745 (10f) + F742 (38f)", True),
    ]:
        tx = fx_box + int(fw * 0.45)  # X = 45% (108 px)
        ty = fy_box + int(fh * 0.48)  # Y = 48% (204 px)

        d.rectangle([fx_box, fy_box, fx_box + fw, fy_box + fh], fill="#11212F", outline=ACCENT_CYAN, width=2)
        # Subtle Y 65-74% safe zone band drawn FIRST (under silhouettes)
        sy0 = fy_box + int(fh * 0.65)
        sy1 = fy_box + int(fh * 0.74)
        d.rectangle([fx_box + 2, sy0, fx_box + fw - 2, sy1], fill="#1C3144")
        for hx in range(fx_box + 4, fx_box + fw - 4, 16):
            d.line([(hx, sy1), (min(hx + 10, fx_box + fw - 4), sy0)], fill="#27435B", width=1)

        if not is_s47:
            # S46: Recognizable back-right 135-deg G03 shoulder & bun blocking face
            # Head + hair bun behind raised right shoulder
            d.ellipse([fx_box + 34, fy_box + 36, fx_box + 102, fy_box + 104], fill="#241D1B", outline=INK, width=2)
            d.ellipse([fx_box + 46, fy_box + 22, fx_box + 82, fy_box + 56], fill="#2E2522", outline=INK, width=2)
            # Skin ear/cheek edge hint only (no eyes!)
            d.pieslice([fx_box + 74, fy_box + 54, fx_box + 104, fy_box + 88], 290, 60, fill=SKIN, outline=INK)
            # Curved blue torso/right shoulder blocking face
            sh_pts = [
                (fx_box + 4, fy_box + 118),
                (fx_box + 44, fy_box + 90),
                (fx_box + 108, fy_box + 88),
                (fx_box + 132, fy_box + 116),
                (fx_box + 138, fy_box + 275),
                (fx_box + 4, fy_box + 275),
            ]
            d.polygon(sh_pts, fill=W16_BLUE, outline=INK)
            d.line(sh_pts, fill=INK, width=3)
            # Crossbody dark strap
            d.line([(fx_box + 18, fy_box + 108), (fx_box + 124, fy_box + 260)], fill="#263845", width=9)
            # Lanyard strap coming around shoulder down to card at crosshair (tx, ty)
            d.line([(fx_box + 82, fy_box + 92), (tx, ty - 14)], fill=LANYARD_NAVY, width=5)
            # Small ID card hanging below fold
            d.rounded_rectangle([tx - 15, ty + 14, tx + 15, ty + 54], radius=3, fill="#D8E2E6", outline=INK, width=2)
            d.rectangle([tx - 11, ty + 18, tx + 11, ty + 25], fill="#2A4B7C")
            draw_pill_label(d, fx_box + 66, fy_box + 142, "ไหล่ขวา G03\nบังหน้า", font=F_TINY, fill=TEXT_LIGHT, bg="#0B4A48", outline=W16_BLUE, pad_x=5, pad_y=3, center_x=True)
        else:
            # S47: 17:50 clip border + 3 recognizable head+shoulder+torso silhouettes
            d.rectangle([fx_box + 6, fy_box + 6, fx_box + fw - 6, fy_box + fh - 6], outline="#7EA4BA", width=2)
            draw_text(d, (fx_box + 14, fy_box + 14), "REC 17:50 อโศก (F742 จริง)", font=F_TINY, fill="#FF8C7A")

            # G03 (left, center 88 -> chest right side lands directly under X45%=108!)
            d.ellipse([fx_box + 72, fy_box + 122, fx_box + 104, fy_box + 154], fill=SKIN, outline=INK, width=2)
            d.pieslice([fx_box + 71, fy_box + 118, fx_box + 105, fy_box + 142], 180, 360, fill="#241D1B", outline=INK)
            d.rounded_rectangle([fx_box + 54, fy_box + 156, fx_box + 122, fy_box + 312], radius=12, fill=W16_BLUE, outline=INK, width=2)
            # Lanyard + card hanging at (tx, ty) on G03's right chest
            d.line([(fx_box + 82, fy_box + 158), (tx, ty - 10)], fill=LANYARD_NAVY, width=3)
            d.line([(fx_box + 96, fy_box + 158), (tx, ty - 10)], fill=LANYARD_NAVY, width=3)
            d.rounded_rectangle([tx - 7, ty + 10, tx + 7, ty + 28], radius=2, fill="#F3EFE4", outline=INK, width=1)

            # G02 (middle)
            d.ellipse([fx_box + 139, fy_box + 118, fx_box + 167, fy_box + 148], fill=SKIN, outline=INK, width=2)
            d.pieslice([fx_box + 138, fy_box + 116, fx_box + 168, fy_box + 136], 180, 360, fill="#1E2024", outline=INK)
            d.rounded_rectangle([fx_box + 130, fy_box + 150, fx_box + 176, fy_box + 306], radius=10, fill="#454A52", outline=INK, width=2)

            # G01 (right)
            d.ellipse([fx_box + 190, fy_box + 124, fx_box + 218, fy_box + 154], fill=SKIN, outline=INK, width=2)
            d.pieslice([fx_box + 189, fy_box + 122, fx_box + 219, fy_box + 140], 180, 360, fill="#241D1B", outline=INK)
            d.rounded_rectangle([fx_box + 182, fy_box + 156, fx_box + 226, fy_box + 308], radius=10, fill="#E29622", outline=INK, width=2)

            draw_centered_text(d, fx_box + 88, fy_box + 258, "G03", font=F_TINY_B, fill=TEXT_LIGHT)
            draw_centered_text(d, fx_box + 153, fy_box + 258, "G02", font=F_TINY_B, fill=TEXT_LIGHT)
            draw_centered_text(d, fx_box + 204, fy_box + 258, "G01", font=F_TINY_B, fill=INK)

            # Translucent red cue along far-right edge marking F744 finger occlusion
            ov = Image.new("RGBA", (18, fh - 16), (224, 90, 71, 88))
            im.paste(Image.alpha_composite(im.crop((fx_box + fw - 24, fy_box + 8, fx_box + fw - 6, fy_box + fh - 8)).convert("RGBA"), ov).convert("RGB"), (fx_box + fw - 24, fy_box + 8))
            # Single clean right-aligned badge inside frame
            d.rounded_rectangle([fx_box + fw - 112, fy_box + 36, fx_box + fw - 10, fy_box + 60], radius=4, fill="#3A1A18", outline=ACCENT_RED, width=1)
            draw_centered_xy_text(d, fx_box + fw - 61, fy_box + 48, "F744 นิ้วบังขวา", font=F_TINY, fill="#FFB4A8")

        # Yellow fold badge + exact crosshair at (X45%, Y48%)
        d.rectangle([tx - 10, ty - 12, tx + 10, ty + 12], fill=YELLOW_TAPE, outline=INK, width=2)
        d.polygon([(tx + 10, ty - 8), (tx - 4, ty + 2), (tx + 11, ty + 3)], fill=YELLOW_HI, outline=INK)
        d.line([(fx_box, ty), (fx_box + fw, ty)], fill=ACCENT_AMBER, width=1)
        d.line([(tx, fy_box), (tx, fy_box + fh)], fill=ACCENT_AMBER, width=1)
        d.ellipse([tx - 18, ty - 18, tx + 18, ty + 18], outline=ACCENT_AMBER, width=2)

        # Clean pill drawn AFTER silhouettes at Y=82% with upward tick to Y 65-74% band
        pill_y = fy_box + int(fh * 0.81)
        pill_box = draw_pill_label(
            d,
            fx_box + fw / 2,
            pill_y,
            "งดซับและพากย์ S46–47",
            font=F_TINY_B,
            fill=TEXT_LIGHT,
            bg="#0D1C28",
            outline="#4C6D80",
            pad_x=8,
            pad_y=4,
            center_x=True,
        )
        d.line([(fx_box + fw / 2, sy1), (fx_box + fw / 2, pill_box[1])], fill="#4C6D80", width=1)

        draw_text(d, (fx_box, fy_box + fh + 8), title, font=F_BOLD, fill=TEXT_LIGHT)
        draw_text(d, (fx_box, fy_box + fh + 30), sub, font=F_TINY, fill=TEXT_MUTED)

    ry_b = 672
    d.rounded_rectangle([rx + 20, ry_b, 1548, 1028], radius=8, fill="#122433", outline=YELLOW_TAPE, width=2)
    draw_text(d, (rx + 32, ry_b + 12), "ข้อบังคับหลักฐาน F742 (S14 -> S46 -> S47)", font=F_H2, fill=YELLOW_TAPE)
    rules = [
        "1. เป้าหมายจอ 1080×1920: X=45% (486px), Y=48% (922px), ±32px",
        "2. S14 (F708–767): เห็น G01 ขวา / G02 กลาง / G03 ซ้าย (F724–743)",
        "   เก็บเฟรมหลักฐานจริงที่ F742 (F-2 ก่อนนิ้วคนถ่ายบังขวา F744)",
        "3. S46 (F2952–3023): สายแกว่งคืนครึ่งระยะ นิ่ง >=18f ก่อนตัด F3023",
        "4. S47 (F3024–3071): เล่น S14 F736–745 ที่ F3024–3033 (10f)",
        "   แล้วค้าง F742 จริงอีก 38f เริ่ม F3034–3071 (ภาพเต็มก่อนครอป)",
        "5. ห้ามวาดแทน ห้ามกลับซ้ายขวา ห้ามตีวงเฉลย งดพากย์และซับ S46–47",
        "6. รอยพับ 28° เอียงซ้ายไม่สมมาตร -> จับ mirror/flip error ได้ทันที",
    ]
    ry = ry_b + 50
    for line in rules:
        draw_text(d, (rx + 32, ry), line, font=F_SMALL, fill=TEXT_LIGHT)
        ry += 35

    out = OUT_DIR / "03_prop_g03_card_yellow.png"
    im.save(out, optimize=True)
    return out


def draw_person_schematic(
    d: ImageDraw.ImageDraw,
    cx: int,
    foot_y: int,
    height_m: float,
    ppm: float,
    shirt_col: str,
    pants_col: str,
    view: str,
    show_card_mode: str,
    is_guard: bool = False,
) -> None:
    h_px = int(height_m * ppm)
    top_y = foot_y - h_px
    head_r = int(0.112 * ppm)
    head_cy = top_y + head_r + 6
    neck_top = head_cy + head_r - 8
    sh_y = foot_y - int(height_m * 0.805 * ppm)
    neck_bot = sh_y + 10
    waist_y = foot_y - int(height_m * 0.56 * ppm)
    hip_y = foot_y - int(height_m * 0.50 * ppm)
    sh_hw = int((0.185 if is_guard else 0.155) * ppm)
    waist_hw = int((0.152 if is_guard else 0.12) * ppm)
    neck_hw = int((0.045 if is_guard else 0.036) * ppm)

    # Lower garment: W05 pleated cream skirt + bare shins vs Guard trousers
    if is_guard:
        l_leg = [(cx - waist_hw, hip_y - 4), (cx - 4, hip_y - 4), (cx - 7, foot_y - 12), (cx - waist_hw + 6, foot_y - 12)]
        r_leg = [(cx + 4, hip_y - 4), (cx + waist_hw, hip_y - 4), (cx + waist_hw - 6, foot_y - 12), (cx + 7, foot_y - 12)]
        for leg in (l_leg, r_leg):
            d.polygon(leg, fill=pants_col, outline=INK)
            d.line(leg + [leg[0]], fill=INK, width=3)
    else:
        knee_y = foot_y - int(height_m * 0.27 * ppm)
        for lx_off in (-waist_hw + 12, 8):
            d.rectangle([cx + lx_off, knee_y - 8, cx + lx_off + int(0.055 * ppm), foot_y - 12], fill=SKIN, outline=INK, width=3)
        skirt_pts = [(cx - waist_hw, hip_y - 4), (cx + waist_hw, hip_y - 4), (cx + waist_hw + 18, knee_y + 12), (cx - waist_hw - 18, knee_y + 12)]
        d.polygon(skirt_pts, fill=pants_col, outline=INK)
        d.line(skirt_pts + [skirt_pts[0]], fill=INK, width=3)
        for p_frac in (-0.6, -0.2, 0.2, 0.6):
            d.line([(cx + int(waist_hw * p_frac), hip_y + 2), (cx + int((waist_hw + 14) * p_frac), knee_y + 10)], fill="#BFA882", width=2)
        # Black waist belt with gold buckle
        d.rectangle([cx - waist_hw - 1, hip_y - 9, cx + waist_hw + 1, hip_y + 1], fill="#1D2229", outline=INK, width=2)
        if view == "0":
            d.rectangle([cx - 6, hip_y - 8, cx + 6, hip_y], fill=ACCENT_AMBER, outline=INK, width=1)
    d.rounded_rectangle([cx - waist_hw, foot_y - 14, cx - 2, foot_y], radius=5, fill="#262E36", outline=INK, width=2)
    d.rounded_rectangle([cx + 2, foot_y - 14, cx + waist_hw, foot_y], radius=5, fill="#262E36", outline=INK, width=2)

    # Neck connecting head to torso
    d.rectangle([cx - neck_hw, neck_top, cx + neck_hw, neck_bot], fill=SKIN, outline=INK, width=3)

    # Slightly sloped shoulders torso
    torso = [
        (cx - neck_hw - 2, sh_y - 6),
        (cx + neck_hw + 2, sh_y - 6),
        (cx + sh_hw, sh_y + 10),
        (cx + waist_hw, hip_y),
        (cx - waist_hw, hip_y),
        (cx - sh_hw, sh_y + 10),
    ]
    d.polygon(torso, fill=shirt_col, outline=INK)
    d.line(torso + [torso[0]], fill=INK, width=3)

    # W05 collared shirt + 5 real cream front buttons (matches angle.js R7)
    if not is_guard and view == "0":
        d.polygon([(cx - neck_hw - 2, sh_y - 6), (cx - neck_hw - 10, sh_y + 12), (cx - 3, sh_y + 16), (cx, sh_y + 4)], fill="#5B8BB4", outline=INK)
        d.polygon([(cx + neck_hw + 2, sh_y - 6), (cx + neck_hw + 10, sh_y + 12), (cx + 3, sh_y + 16), (cx, sh_y + 4)], fill="#5B8BB4", outline=INK)
        d.line([(cx, sh_y + 8), (cx, hip_y - 10)], fill="#1C3347", width=2)
        for bi, b_ym in enumerate((1.248, 1.197, 1.147, 1.096, 1.045)):
            by_b = foot_y - int(b_ym * ppm)
            r_b = 4 if bi == 2 else 3
            d.ellipse([cx - r_b, by_b - r_b, cx + r_b, by_b + r_b], fill="#FFF0CE", outline=ACCENT_RED if bi == 2 else INK, width=2 if bi == 2 else 1)
    elif is_guard:
        # Guard shirt collar & shoulder epaulettes
        d.polygon([(cx - neck_hw, sh_y - 6), (cx + neck_hw, sh_y - 6), (cx, sh_y + 14)], fill="#EBC184", outline=INK)
        d.rectangle([cx - sh_hw + 4, sh_y + 2, cx - neck_hw - 12, sh_y + 11], fill="#1E283B", outline=INK, width=2)
        d.rectangle([cx + neck_hw + 12, sh_y + 2, cx + sh_hw - 4, sh_y + 11], fill="#1E283B", outline=INK, width=2)

    # Arms (W05 has short sleeves sleeve=1 on both arms!)
    arm_w = int(0.052 * ppm)
    if show_card_mode == "back_right_s45_46":
        # 135-deg back-right S45: right arm hangs slightly out; LEFT arm reaches across front to grip right upper arm at y=1.24m!
        rx_a = cx + sh_hw + arm_w // 2 - 4
        d.rounded_rectangle([rx_a - arm_w // 2, sh_y + 10, rx_a + arm_w // 2, hip_y + int(0.07 * ppm)], radius=9, fill=SKIN, outline=INK, width=3)
        d.rounded_rectangle([rx_a - arm_w // 2 - 3, sh_y + 8, rx_a + arm_w // 2 + 3, sh_y + int(0.18 * ppm)], radius=6, fill=shirt_col, outline=INK, width=3)
        grip_y = foot_y - int(1.24 * ppm)
        grip_x = rx_a
        lx_a = cx - sh_hw - arm_w // 2 + 6
        d.rounded_rectangle([lx_a - arm_w // 2, sh_y + 10, lx_a + arm_w // 2, sh_y + int(0.24 * ppm)], radius=9, fill=SKIN, outline=INK, width=3)
        d.rounded_rectangle([lx_a - arm_w // 2 - 3, sh_y + 8, lx_a + arm_w // 2 + 3, sh_y + int(0.17 * ppm)], radius=6, fill=shirt_col, outline=INK, width=3)
        d.line([(lx_a, sh_y + int(0.21 * ppm)), (cx + 12, grip_y + 8), (grip_x - 4, grip_y)], fill=INK, width=int(0.044 * ppm), joint="curve")
        d.line([(lx_a, sh_y + int(0.21 * ppm)), (cx + 12, grip_y + 8), (grip_x - 4, grip_y)], fill=SKIN_DARK, width=int(0.032 * ppm), joint="curve")
    else:
        for side in (-1, 1):
            ax = cx + side * (sh_hw + arm_w // 2 - 4)
            d.rounded_rectangle([ax - arm_w // 2, sh_y + 10, ax + arm_w // 2, hip_y + int(0.07 * ppm)], radius=9, fill=SKIN, outline=INK, width=3)
            # Both W05 (sleeve=1) and Guard (sleeve=1) have short sleeves
            d.rounded_rectangle([ax - arm_w // 2 - 3, sh_y + 8, ax + arm_w // 2 + 3, sh_y + int(0.18 * ppm)], radius=6, fill=shirt_col, outline=INK, width=3)

    # Note: W05/T05 has NO crossbody strap and NO neck camera (clean chest & back!)

    # Guard belt + pink-tape radio on right hip (screen LEFT in 0° front view)
    if is_guard:
        d.rectangle([cx - waist_hw - 2, waist_y - 6, cx + waist_hw + 2, waist_y + 8], fill="#1D2229", outline=INK, width=2)
        d.rectangle([cx - 8, waist_y - 5, cx + 8, waist_y + 7], fill="#8A9AA8", outline=INK, width=2)
        rx = cx - waist_hw - 14
        ry = foot_y - int(0.98 * ppm)
        d.rounded_rectangle([rx - 10, ry - 18, rx + 10, ry + 18], radius=3, fill="#2A343E", outline=INK, width=3)
        d.line([(rx + 5, ry - 18), (rx + 5, ry - 40)], fill=INK, width=3)
        d.rectangle([rx - 11, ry - 2, rx + 11, ry + 10], fill=PINK_TAPE, outline=INK, width=2)

    # Head & hair / cap (proper anatomy — T05 neat brown bun with small pink clip on actor's LEFT)
    if view == "180":
        # Full back of head brown hair + bun on top/back (T05; clip on actor's LEFT = screen LEFT in 180°)
        d.ellipse([cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r], fill="#4A3224", outline=INK, width=3)
        d.ellipse([cx - 18, head_cy - head_r - 12, cx + 18, head_cy - head_r + 18], fill="#5E402E", outline=INK, width=3)
        d.ellipse([cx - 21, head_cy - head_r - 6, cx - 11, head_cy - head_r + 4], fill="#F5A6B8", outline=INK, width=1)
    elif view == "135":
        # Back-right 3/4: hair + bun, slight right cheek edge facing right
        d.ellipse([cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r], fill=SKIN, outline=INK, width=3)
        d.pieslice([cx - head_r - 2, head_cy - head_r - 2, cx + head_r + 2, head_cy + head_r + 2], 70, 318, fill="#4A3224", outline=INK)
        d.ellipse([cx - 24, head_cy - head_r - 10, cx + 8, head_cy - head_r + 18], fill="#5E402E", outline=INK, width=3)
        d.ellipse([cx - 22, head_cy - head_r - 4, cx - 12, head_cy - head_r + 6], fill="#F5A6B8", outline=INK, width=1)
        # Cheek edge highlight dot (S48 rack focus target)
        d.ellipse([cx + head_r - 11, head_cy + 5, cx + head_r - 3, head_cy + 13], fill=ACCENT_CYAN, outline=INK, width=1)
    else:
        d.ellipse([cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r], fill=SKIN, outline=INK, width=3)
        if is_guard:
            cap_bot = head_cy - int(head_r * 0.36)
            cap_top = head_cy - head_r - 14
            cap_pts = [
                (cx - head_r - 8, cap_top + 10),
                (cx + head_r + 8, cap_top + 10),
                (cx + head_r + 2, cap_bot),
                (cx - head_r - 2, cap_bot),
            ]
            d.polygon(cap_pts, fill="#1E283B", outline=INK)
            d.line(cap_pts + [cap_pts[0]], fill=INK, width=3)
            d.pieslice([cx - head_r - 6, cap_top, cx + head_r + 6, cap_top + 28], 180, 360, fill="#1E283B", outline=INK)
            d.ellipse([cx - 5, cap_top + 10, cx + 5, cap_top + 20], fill=ACCENT_AMBER, outline=INK, width=1)
            d.rounded_rectangle([cx - head_r - 3, cap_bot - 3, cx + head_r + 3, cap_bot + 5], radius=3, fill="#111722", outline=INK, width=2)
        else:
            # T05 front brown hair + top bun + small pink clip on actor's LEFT (screen RIGHT in 0° front view)
            d.ellipse([cx - 17, head_cy - head_r - 12, cx + 17, head_cy - head_r + 12], fill="#5E402E", outline=INK, width=3)
            d.ellipse([cx + 10, head_cy - head_r - 6, cx + 20, head_cy - head_r + 4], fill="#F5A6B8", outline=INK, width=1)
            d.pieslice([cx - head_r - 2, head_cy - head_r - 3, cx + head_r + 2, head_cy + 14], 188, 352, fill="#4A3224", outline=INK)

    # G03 Lanyard + Yellow Tape Card states
    if show_card_mode == "front_s14":
        card_x = cx - int(0.065 * ppm)
        card_y = foot_y - int(1.18 * ppm)
        d.line([(cx - 10, neck_bot - 6), (card_x, card_y - 16)], fill=LANYARD_NAVY, width=4)
        d.line([(cx + 10, neck_bot - 6), (card_x, card_y - 16)], fill=LANYARD_NAVY, width=4)
        d.rectangle([card_x - 8, card_y - 18, card_x + 8, card_y - 6], fill=YELLOW_TAPE, outline=INK, width=2)
        d.rectangle([card_x - 11, card_y - 4, card_x + 11, card_y + 20], fill="#F3EFE4", outline=INK, width=2)
    elif show_card_mode == "back_right_s45_46":
        card_x = cx + sh_hw + int(0.055 * ppm)
        card_y = foot_y - int(1.155 * ppm)
        d.line([(cx + 8, neck_bot - 2), (card_x, card_y - 16)], fill=LANYARD_NAVY, width=4)
        d.rectangle([card_x - 10, card_y - 20, card_x + 10, card_y - 6], fill=YELLOW_TAPE, outline=INK, width=2)
        d.rectangle([card_x - 12, card_y - 4, card_x + 12, card_y + 22], fill="#F3EFE4", outline=INK, width=2)
        # Amber grip highlight ring where left hand grasps right upper arm (y=1.24m)
        grip_y = foot_y - int(1.24 * ppm)
        grip_x = cx + sh_hw + int(0.02 * ppm)
        d.ellipse([grip_x - 13, grip_y - 10, grip_x + 13, grip_y + 10], fill=SKIN_DARK, outline=ACCENT_AMBER, width=3)
        draw_text(d, (cx - 122, grip_y - 68), "S45 มือซ้ายกุม\nแขนสั้นขวา", font=F_TINY_B, fill="#9C6B14")
        draw_arrow(d, (cx - 46, grip_y - 40), (grip_x - 14, grip_y - 4), "#9C6B14", width=2, head=8)
        eye_y = foot_y - int(1.54 * ppm)
        d.line([(cx - 88, eye_y), (cx + 114, eye_y)], fill=ACCENT_RED, width=2)
        px_l, px_r = cx + 76, cx + 106
        py_t, py_b = eye_y - 46, eye_y + 46
        d.rectangle([px_l, py_t, px_r, py_b], fill="#243647", outline=ACCENT_RED, width=2)
        draw_centered_text(d, (px_l + px_r) / 2, py_t - 42, "ขอบเสา\nS49", font=F_TINY_B, fill=ACCENT_RED)
    elif show_card_mode == "back_s21_hidden":
        d.arc([cx - 22, neck_bot - 18, cx + 22, neck_bot + 10], start=10, end=170, fill=LANYARD_NAVY, width=4)
        by = foot_y - int(1.18 * ppm)
        draw_pill_label(
            d,
            cx,
            by - 6,
            "บัตรซ่อนด้านหน้า\n(ไม่เห็นใน S21)",
            font=F_TINY,
            fill=ACCENT_AMBER,
            bg="#0F1E2B",
            outline=ACCENT_AMBER,
            pad_x=9,
            pad_y=7,
            center_x=True,
            spacing=4,
        )


def build_04_garment_anchors() -> Path:
    W, H = 1600, 1000
    im = Image.new("RGB", (W, H), BG_DARK)
    d = ImageDraw.Draw(im)
    draw_header(
        d,
        W,
        "02 อาร์ต • จุดยึดบัตรกับเสื้อ G03 (W05/T05) & จุดยึดวิทยุ รปภ. (05/Z05)",
        "อัปเดตตามมติเจ้าของเลือก W05/T05 (R02 สูง 1.68 ม., เชิ้ตฟ้าแขนสั้น+กระดุมจริง, อกโล่งไม่มีกล้อง) | พิกัด local จากพื้นเท้า y=0",
        "GARMENT ANCHORS • W05/T05",
    )

    d.rounded_rectangle([32, 118, 1090, 968], radius=10, fill=BG_PAPER, outline="#3B566B", width=3)
    draw_text(d, (54, 134), "สเกลความสูงและจุดยึดพร็อพ (เมตรจากพื้น y = 0.00 ม. | ช่องประตู BTS สูง 2.05 ม.)", font=F_H2, fill=INK)

    ppm = 326.0
    foot_y = 858

    for ym, lbl, col in [
        (2.05, "2.05 ม. ขอบบนประตู BTS", "#3B7D56"),
        (1.80, "1.80 ม. ยอดหัว รปภ. (R06)", "#3C4C5C"),
        (1.68, "1.68 ม. ยอดหัว G03 (R02)", W16_BLUE_DARK),
        (1.54, "1.54 ม. แนวตา G03 (S49)", ACCENT_RED),
        (1.38, "1.38 ม. ปกคอสายบัตร", "#5D6C75"),
        (1.24, "1.24 ม. แขนสั้นขวา S45", "#9C6B14"),
        (1.15, "1.15 ม. กระดุม 3 / เทป S46", "#9C6B14"),
        (0.98, "0.98 ม. เอวขวา รปภ. S03", PINK_SHADOW),
        (0.00, "0.00 ม. พื้นรองเท้า", INK),
    ]:
        yy = foot_y - int(ym * ppm)
        if 170 <= yy <= 870:
            d.line([(230, yy), (1068, yy)], fill=col if ym in (0.0, 2.05, 1.54) else "#CBC4B5", width=2 if ym in (0.0, 2.05) else 1)
            draw_text(d, (46, yy - 8), lbl, font=F_TINY_B if ym in (0.0, 2.05, 1.80, 1.68, 1.54) else F_TINY, fill=col)

    draw_person_schematic(d, 325, foot_y, 1.68, ppm, W16_BLUE, W16_PANTS, "0", "front_s14", False)
    draw_person_schematic(d, 550, foot_y, 1.68, ppm, W16_BLUE, W16_PANTS, "135", "back_right_s45_46", False)
    draw_person_schematic(d, 770, foot_y, 1.68, ppm, W16_BLUE, W16_PANTS, "180", "back_s21_hidden", False)
    draw_person_schematic(d, 965, foot_y, 1.80, ppm, GUARD_SHIRT, GUARD_PANTS, "0", "none", True)

    labels = [
        (325, "G03 W05/T05 • 0° หน้า\nS14 (อกโล่ง · กระดุมจริง)"),
        (550, "G03 W05/T05 • 135° หลังขวา\nS45–46 รั้งออก / S49 บังตา"),
        (770, "G03 W05/T05 • 180° หลัง\nS21 ซ่อนสายหลังไหล่"),
        (965, "รปภ. 05 • 0° หน้า\nS03/10 วิทยุชมพูเอวขวา"),
    ]
    for lx, ltxt in labels:
        draw_centered_text(d, lx, 876, ltxt, font=F_BOLD, fill=INK)

    rx = 1112
    d.rounded_rectangle([rx, 118, 1568, 968], radius=10, fill=BG_CARD, outline="#2D4A60", width=2)
    draw_text(d, (rx + 20, 134), "พิกัดจุดยึด local-to-actor (เมตร)", font=F_H2, fill=ACCENT_CYAN)
    draw_text(d, (rx + 20, 162), "แกนตัวละคร W05/T05: +X ขวา, +Y ขึ้น, +Z หน้า", font=F_TINY, fill=TEXT_MUTED)

    anchors = [
        ("G03 ปกคอสายคล้อง", "[0.000, 1.385, -0.055]"),
        ("G03 ยอดไหล่ขวา (บังหน้า S46)", "[+0.150, 1.355, 0.000]"),
        ("G03 แขนสั้นขวา (S45 มือซ้ายกุม)", "[+0.165, 1.240, +0.020]"),
        ("G03 กระดุมหน้า 3 (F2940 กระทบ)", "[0.000, 1.147, +0.096]"),
        ("G03 บัตรพักหน้าอก (S14 F742)", "[+0.065, 1.180, +0.105]"),
        ("G03 บัตรรั้งออกขวา (S46 มาโคร)", "[+0.155, 1.155, +0.015]"),
        ("G03 ขอบแก้มขวา / แนวตา S49", "[+0.055,1.49] / y=1.54"),
        ("รปภ. 05 วิทยุชมพูเอวขวา", "[+0.175, 0.980, +0.055]"),
    ]
    ay = 188
    for name, val in anchors:
        d.rounded_rectangle([rx + 18, ay, 1550, ay + 40], radius=5, fill="#122433", outline="#243D52")
        draw_text(d, (rx + 26, ay + 10), name, font=F_SMALL, fill=TEXT_LIGHT)
        draw_text(d, (rx + 266, ay + 10), val, font=F_SMALL, fill=ACCENT_AMBER)
        ay += 46

    fy = ay + 14
    d.rounded_rectangle([rx + 18, fy, 1550, 950], radius=8, fill="#143026", outline="#4CC38A", width=2)
    draw_text(d, (rx + 30, fy + 12), "RESOLVED • เจ้าของเลือก W05/T05", font=F_H2, fill="#7EF0B8")
    flag_lines = [
        "มติเจ้าของ (เจมส์) เปลี่ยน G03 จาก W16/T16 -> W05/T05:",
        "• เชิ้ตฟ้าแขนสั้น (#46749d, sleeve=1) + กระโปรงครีม (#f8e0b1)",
        "• อกโล่ง 100% ไม่มีกล้องคล้องคอ ไม่มีสายสะพายเฉียง",
        "• มีกระดุมหน้า 5 เม็ดจริง (angle.js R7 y=22..66/80)",
        "• F2940: ลิ้นสปริงคลิปกระทบกระดุมเม็ด 3 [0, 1.147, +0.096]",
        "• คงคำว่า 'เสื้อฟ้า' ในบท V4 100% และเทปเหลือง CR 3.10:1",
        "• Profile R02 เดิม (78 ท่า / 8 มุม / 9 สีหน้า) ไม่กระทบ blocking",
        "• หมายเหตุ S47: ห้ามกลับซ้ายขวา (กิ๊บชมพู T05 อยู่ซ้ายมวยผม",
        "  และรอยพับเทป 28° ชี้ลงซ้ายต้องคงทิศเดิมทุกช็อต)",
        "• 00 ต้น รับช่วงรีแคสต์ YUM (EP025-030) ออกจาก W05/T05",
    ]
    ly = fy + 48
    for line in flag_lines:
        draw_text(d, (rx + 30, ly), line, font=F_SMALL, fill="#E4F7EE")
        ly += 26

    out = OUT_DIR / "04_g03_garment_anchors.png"
    im.save(out, optimize=True)
    return out


def _draw_sign_hangers(d: ImageDraw.ImageDraw, sx0: float, sx1: float, sy0: float) -> None:
    """Draw mounting bracket stubs matching Thai_Signs_BTS style."""
    for frac in (0.20, 0.80):
        hx = sx0 + (sx1 - sx0) * frac
        d.rectangle([hx - 6, sy0 - 16, hx + 6, sy0], fill="#243442", outline=INK, width=2)
        d.rectangle([hx - 12, sy0 - 20, hx + 12, sy0 - 15], fill="#3A4F61", outline=INK, width=2)


def build_05_signage_route() -> Path:
    W, H = 1600, 1000
    im = Image.new("RGB", (W, H), BG_DARK)
    d = ImageDraw.Draw(im)
    draw_header(
        d,
        W,
        "02 อาร์ต • ชุดป้ายอโศก / เคหะ / ผังเหนือประตู E4 -> E5",
        "คง Kit ID: wayfinding (1.90×0.46×0.05 ม.) & route (1.50×0.18×0.015 ม.) | เว้นเลขทางออกจนตรวจผังอโศกจริง",
        "SIGNAGE & ROUTE • P3-G",
    )

    d.rounded_rectangle([32, 118, 1568, 468], radius=10, fill=BG_CARD, outline=ACCENT_GREEN, width=2)
    draw_text(d, (52, 132), "1. ป้ายที่มีอยู่จริงในคลัง (creative/environments/handoff/props_library/Thai_Signs_BTS/) — ตรวจสิทธิ์ก่อนเผยแพร่", font=F_H2, fill=ACCENT_GREEN)

    existing_signs = [
        ("bts_sign_e4_asok.png", "bts_sign_e4_asok\nREUSE/ADAPT • S14/S21", 56),
        ("bts_sign_khukhot_up.png", "bts_sign_khukhot_up\nมีเฉพาะคูคต (อ้างสี/ฟอนต์)", 435),
        ("bts_sign_platform_up.png", "bts_sign_platform_up\nREUSE/ADAPT • ขึ้นชานชาลา", 814),
        ("bts_sign_exit_1_left.png", "bts_sign_exit_1_left\nADAPT ลบเลข 1 ชั่วคราว (S19–20)", 1193),
    ]
    sign_dir = ROOT / "creative/environments/handoff/props_library/Thai_Signs_BTS"
    for fname, cap, sx in existing_signs:
        d.rounded_rectangle([sx, 174, sx + 348, 444], radius=8, fill="#11212F", outline="#325066", width=2)
        p = sign_dir / fname
        if p.exists():
            src = Image.open(p).convert("RGBA")
            src.thumbnail((320, 185), Image.Resampling.LANCZOS)
            bg_box = Image.new("RGBA", (320, 185), (235, 232, 224, 255))
            ox = (320 - src.width) // 2
            oy = (185 - src.height) // 2
            bg_box.alpha_composite(src, (ox, oy))
            im.paste(bg_box.convert("RGB"), (sx + 14, 188))
        draw_text(d, (sx + 14, 386), cap, font=F_SMALL, fill=TEXT_LIGHT)

    d.rounded_rectangle([32, 488, 1568, 972], radius=10, fill=BG_CARD, outline=ACCENT_AMBER, width=2)
    draw_text(d, (52, 504), "2. ป้ายและผังที่ขาดจริงในคลัง (GAP_NEW_GRAPHIC — ห้าม bake ลง texture ผนัง, ใช้กรอบ kit wayfinding/route)", font=F_H2, fill=ACCENT_AMBER)

    # A) Route strip above door (larger strip + exact centering + S05 finger target BELOW station name)
    rx0, ry0, rx1, ry1 = 56, 544, 1544, 738
    d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=8, fill="#0D1924", outline=ACCENT_CYAN, width=2)
    draw_text(d, (rx0 + 16, ry0 + 10), "A) sign_route_strip_e4_e5 (kit: route • 1.50×0.18×0.015 ม. | S04, S05, S21) — E5 พร้อมพงษ์อยู่ขวา E4 อโศก 1 จุด", font=F_BOLD, fill=ACCENT_CYAN)
    draw_text(d, (rx1 - 332, ry0 + 12), "<- ขาเข้าอโศก (S04–05)  |  ขาออก E4->E5 (S21) ->", font=F_TINY_B, fill="#96DCE0")

    bx0, by0, bx1, by1 = rx0 + 24, 582, rx1 - 24, 724
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=6, fill="#ECECE6", outline=INK, width=3)

    line_y = by0 + 46
    d.line([(bx0 + 82, line_y), (bx1 - 82, line_y)], fill="#6DB638", width=10)
    stations = [
        ("E2", "เพลินจิต", "Phloen Chit", False, False),
        ("E3", "นานา", "Nana", False, False),
        ("E4", "อโศก", "Asok", True, False),
        ("E5", "พร้อมพงษ์", "Phrom Phong", False, True),
        ("E6", "ทองหล่อ", "Thong Lo", False, False),
        ("E7", "เอกมัย", "Ekkamai", False, False),
        ("E8", "พระโขนง", "Phra Khanong", False, False),
        ("E9", "อ่อนนุช", "On Nut", False, False),
        ("E10", "บางจาก", "Bang Chak", False, False),
    ]
    step_x = (bx1 - bx0 - 180) / (len(stations) - 1)
    for i, (code, th, en, is_e4, is_e5) in enumerate(stations):
        sx = int(bx0 + 90 + i * step_x)
        r = 16 if (is_e4 or is_e5) else 12
        fill = "#162A3A" if is_e4 else ("#84C341" if is_e5 else "#FFFFFF")
        d.ellipse([sx - r, line_y - r, sx + r, line_y + r], fill=fill, outline=INK, width=3)
        draw_centered_text(d, sx, line_y - 35, code, font=F_TINY_B if (is_e4 or is_e5) else F_TINY, fill=INK)
        draw_centered_text(d, sx, line_y + 18, th, font=F_BOLD if (is_e4 or is_e5) else F_TINY, fill=INK)
        draw_centered_text(d, sx, line_y + 39, en, font=F_TINY, fill="#4B5B66")
        if is_e5:
            # S05 finger target BELOW station name pointing upward (matches V3 S05 verbatim)
            draw_arrow(d, (sx, by1 - 21), (sx, line_y + 56), "#B03A2E", width=3, head=8)
            draw_centered_text(d, sx, by1 - 19, "เป้านิ้วชี้ S05 ค้างใต้ชื่อ (ไม่แตะ E4 อโศก)", font=F_TINY_B, fill="#B03A2E")

    # B) Return to Kheha sign (with hanging bracket stubs & clean wording)
    kx0, ky0, kx1, ky1 = 56, 752, 780, 954
    d.rounded_rectangle([kx0, ky0, kx1, ky1], radius=8, fill="#0D1924", outline=ACCENT_AMBER, width=2)
    draw_text(d, (kx0 + 16, ky0 + 10), "B) sign_return_to_kheha_landing (kit: wayfinding • 1.40×0.36 ม. | S20)", font=F_BOLD, fill=ACCENT_AMBER)
    sx0, sy0, sx1, sy1 = kx0 + 30, ky0 + 58, kx1 - 30, ky1 - 20
    _draw_sign_hangers(d, sx0, sx1, sy0)
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=10, fill="#122132", outline="#8FA3B0", width=4)
    d.rectangle([sx0 + 12, sy1 - 18, sx1 - 12, sy1 - 8], fill=ACCENT_GREEN)
    cx_a, cy_a = sx0 + 78, (sy0 + sy1 - 14) // 2
    d.ellipse([cx_a - 42, cy_a - 42, cx_a + 42, cy_a + 42], fill=ACCENT_GREEN, outline=INK, width=3)
    draw_arrow(d, (cx_a, cy_a + 22), (cx_a, cy_a - 24), INK, width=8, head=18)
    draw_text(d, (sx0 + 148, sy0 + 16), "ไปทางเคหะ", font=load_font(34, bold=True), fill="#F5EED8")
    draw_text(d, (sx0 + 150, sy0 + 66), "ชานชาลา • TO KHEHA (E4 -> E5)", font=F_H2, fill="#D6DFD8")

    # C) Missing E5 Phrom Phong sign (centered E5 badge, hanging stubs, crisp notes + swatch)
    ex0, ey0, ex1, ey1 = 804, 752, 1544, 954
    d.rounded_rectangle([ex0, ey0, ex1, ey1], radius=8, fill="#0D1924", outline=ACCENT_AMBER, width=2)
    draw_text(d, (ex0 + 16, ey0 + 10), "C) sign_e5_phromphong (ขาดในคลัง มี E4, E6–E10) + สิทธิ์", font=F_BOLD, fill=ACCENT_AMBER)
    sx0, sy0, sx1, sy1 = ex0 + 30, ey0 + 58, ex0 + 426, ey1 - 20
    _draw_sign_hangers(d, sx0, sx1, sy0)
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=10, fill="#122132", outline="#8FA3B0", width=4)
    d.rectangle([sx0 + 10, sy1 - 18, sx1 - 10, sy1 - 8], fill=ACCENT_GREEN)
    cx_e, cy_e = sx0 + 62, (sy0 + sy1 - 14) // 2
    d.ellipse([cx_e - 36, cy_e - 36, cx_e + 36, cy_e + 36], fill=ACCENT_GREEN, outline=INK, width=3)
    draw_centered_xy_text(d, cx_e, cy_e, "E5", font=load_font(26, bold=True), fill=INK)
    draw_text(d, (sx0 + 114, sy0 + 18), "พร้อมพงษ์", font=load_font(28, bold=True), fill=TEXT_LIGHT)
    draw_text(d, (sx0 + 116, sy0 + 64), "PHROM PHONG", font=F_BOLD, fill="#D6DFD8")

    draw_text(d, (ex0 + 446, ey0 + 36), "หมายเหตุสิทธิ์ & การใช้งาน:", font=F_BOLD, fill=ACCENT_CYAN)
    notes = [
        "• ป้ายจำลองสำหรับทดลองภายใน",
        "  (ORIGINAL_PENDING_REVIEW)",
        "• ห้ามคัดลอกโลโก้ BTS จริง",
        "• เว้นเลขทางออกอโศกจนยืนยันผัง",
        "• ด้านหลังป้ายใช้พื้นโลหะเข้ม",
        "  (material: metal/post)",
    ]
    ny = ey0 + 60
    for n in notes:
        draw_text(d, (ex0 + 446, ny), n, font=F_TINY, fill=TEXT_LIGHT)
        ny += 18
    # Small dark metal back-face swatch with comfortable bottom padding (>=16px)
    d.rectangle([ex0 + 446, ny + 4, ex0 + 474, ny + 22], fill="#1B2B3A", outline="#8FA3B0", width=1)
    draw_text(d, (ex0 + 482, ny + 5), "#1B2B3A (สีด้านหลังป้าย)", font=F_TINY, fill=TEXT_MUTED)

    out = OUT_DIR / "05_bts_signage_route_ref.png"
    im.save(out, optimize=True)
    return out


def main() -> None:
    outputs = [
        build_01_asok_blockout(),
        build_02_guard_radio_pink(),
        build_03_g03_card_yellow(),
        build_04_garment_anchors(),
        build_05_signage_route(),
    ]
    for p in outputs:
        im = Image.open(p)
        print(f"OK {p.relative_to(ROOT)} ({im.size[0]}x{im.size[1]}, {p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
