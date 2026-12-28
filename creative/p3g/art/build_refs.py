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
W16_BLUE = "#11918E"
W16_BLUE_DARK = "#0B6664"
W16_PANTS = "#F4DDAD"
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
F_TINY = load_font(12, bold=False)


def draw_text(d: ImageDraw.ImageDraw, xy: tuple[float, float], txt: str, font, fill: str) -> None:
    d.text(xy, clean(txt), font=font, fill=fill)


def draw_header(draw: ImageDraw.ImageDraw, w: int, title: str, subtitle: str, badge: str) -> None:
    draw.rectangle([0, 0, w, 96], fill="#0A1520")
    draw.line([0, 96, w, 96], fill=ACCENT_CYAN, width=3)
    draw_text(draw, (32, 16), title, font=F_TITLE, fill=TEXT_LIGHT)
    draw_text(draw, (32, 58), subtitle, font=F_SUB, fill=TEXT_MUTED)
    bx0 = w - 312
    draw.rounded_rectangle([bx0, 22, w - 28, 72], radius=8, fill="#1E384C", outline=ACCENT_AMBER, width=2)
    draw_text(draw, (bx0 + 18, 36), badge, font=F_BOLD, fill=ACCENT_AMBER)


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

    scale = 44.0
    oz_u = px0 + 390
    ox_v = py0 + 540

    def w2p(wx: float, wz: float) -> tuple[float, float]:
        return (oz_u + wz * scale, ox_v - wx * scale)

    for gz in range(-7, 14):
        u = oz_u + gz * scale
        if px0 + 40 <= u <= px0 + pw - 20:
            col = "#365770" if gz == 0 else GRID_LINE
            d.line([(u, py0 + 70), (u, py0 + ph - 55)], fill=col, width=2 if gz == 0 else 1)
            if gz % 2 == 0 or gz in (-7, 7, 13):
                draw_text(d, (u - 12, py0 + ph - 48), f"{gz:+d}" if gz != 0 else "0", font=F_TINY, fill=TEXT_MUTED)
    for gx in range(-2, 8):
        v = ox_v - gx * scale
        if py0 + 70 <= v <= py0 + ph - 55:
            col = "#365770" if gx == 0 else GRID_LINE
            d.line([(px0 + 45, v), (px0 + pw - 20, v)], fill=col, width=2 if gx == 0 else 1)
            draw_text(d, (px0 + 14, v - 8), f"{gx:+d}" if gx != 0 else "0", font=F_TINY, fill=TEXT_MUTED)

    draw_text(d, (px0 + pw - 245, py0 + ph - 28), "แกน Z (เมตร) -> +Z ทางลงบันได", font=F_SMALL, fill=ACCENT_CYAN)
    draw_text(d, (px0 + 50, py0 + ph - 28), "<- -Z ทิศรถขาออก E4 -> E5 (เคหะ)", font=F_SMALL, fill=ACCENT_GREEN)
    draw_text(d, (px0 + 12, py0 + 52), "+X (ม.)", font=F_SMALL, fill=ACCENT_CYAN)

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

    for cz in (-2.4, 2.4, 7.2):
        a = w2p(4.65 + 0.21, cz - 0.21)
        b = w2p(4.65 - 0.21, cz + 0.21)
        d.rectangle([a[0], a[1], b[0], b[1]], fill="#122330", outline="#9AC2D8", width=2)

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

    # Route arrows
    draw_arrow(d, w2p(5.60, 7.50), w2p(5.60, 10.85), W16_BLUE, width=4, head=11)
    draw_arrow(d, w2p(5.55, 10.95), w2p(5.15, 11.20), ACCENT_AMBER, width=3, head=9)
    draw_arrow(d, w2p(5.15, 11.20), w2p(4.70, 10.35), ACCENT_CYAN, width=4, head=11)
    draw_arrow(d, w2p(4.70, 10.20), w2p(4.70, 7.50), ACCENT_CYAN, width=4, head=11)
    draw_arrow(d, w2p(3.05, 7.10), w2p(3.05, 0.45), ACCENT_CYAN, width=3, head=10)
    draw_arrow(d, w2p(3.05, 0.345), w2p(0.85, 0.345), ACCENT_GREEN, width=4, head=11)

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

    draw_text(d, (w2p(0.35, -6.9)[0], w2p(0.35, -6.9)[1]), "ตู้รถ BTS (x=-1.40..+1.40)", font=F_BOLD, fill="#CFE6F2")
    draw_text(d, (w2p(6.05, -6.9)[0], w2p(6.05, -6.9)[1]), "ชานชาลา E4 อโศก (VERIFIED ENGINE SET |z| <= 7.2 ม.)", font=F_BOLD, fill=ACCENT_GREEN)
    draw_text(d, (w2p(6.60, 7.25)[0] - 45, w2p(6.60, 7.25)[1] - 26), "โซนสมมติฐานทดลอง (รอสำรวจผังอโศกจริง)", font=F_BOLD, fill=ACCENT_AMBER)
    draw_text(d, (w2p(5.95, 7.52)[0], w2p(5.95, 7.52)[1] + 2), "S19 ลงซ้าย", font=F_TINY, fill="#96F5F0")
    draw_text(d, (w2p(4.65, 7.52)[0], w2p(4.65, 7.52)[1] + 2), "ขึ้นกลับเคหะ", font=F_TINY, fill=ACCENT_CYAN)
    draw_text(d, (w2p(2.70, 10.80)[0], w2p(2.70, 10.80)[1] - 10), "ทางลงถนน\n(คนล้ม)", font=F_TINY, fill="#FFB4A8")
    draw_text(d, (w2p(2.95, 0.65)[0], w2p(2.95, 0.65)[1] + 2), "S21 ก้าวขึ้นรถ", font=F_TINY, fill=ACCENT_GREEN)
    draw_text(d, (w2p(0.65, -2.50)[0], w2p(0.65, -2.50)[1]), "S03 วิทยุชมพู [1.44,0.02,-0.18]", font=F_TINY, fill=PINK_HI)
    draw_text(d, (w2p(3.05, -3.55)[0], w2p(3.05, -3.55)[1] - 4), "S14 G03 (F742)", font=F_TINY, fill=YELLOW_TAPE)
    draw_text(d, (w2p(4.95, 0.25)[0], w2p(4.95, 0.25)[1]), "ป้าย E4", font=F_TINY, fill=ACCENT_GREEN)
    draw_text(d, (w2p(6.20, 10.28)[0], w2p(6.20, 10.28)[1] + 4), "ชานพัก S20", font=F_TINY, fill=ACCENT_AMBER)

    sb_x, sb_y = px0 + 48, py0 + 632
    d.line([(sb_x, sb_y), (sb_x + 2 * scale, sb_y)], fill=TEXT_LIGHT, width=4)
    for k in range(3):
        tx = sb_x + k * scale
        d.line([(tx, sb_y - 6), (tx, sb_y + 6)], fill=TEXT_LIGHT, width=2)
        draw_text(d, (tx - 6, sb_y + 8), f"{k}m", font=F_TINY, fill=TEXT_LIGHT)

    # Bottom-left: SIDE ELEVATION
    ex0, ey0, ew, eh = 32, 876, 1080, 292
    d.rounded_rectangle([ex0, ey0, ex0 + ew, ey0 + eh], radius=10, fill=BG_CARD, outline="#2D4A60", width=2)
    draw_text(d, (ex0 + 20, ey0 + 10), "SIDE ELEVATION (รูปตัดแกน Z–Y แสดงระดับความสูง +Y ขึ้น เป็นเมตร)", font=F_H2, fill=ACCENT_CYAN)

    ey_zero = ey0 + 165
    ey_scale = 28.0

    def wy2p(wz: float, wy: float) -> tuple[float, float]:
        return (oz_u + wz * scale, ey_zero - wy * ey_scale)

    for gy, lbl in [(3.6, "+3.60m หลังคา"), (2.67, "+2.67m ป้าย E4"), (2.05, "+2.05m ประตู"), (0.0, "0.00m พื้นชาน"), (-1.6, "-1.60m ชานพัก"), (-3.2, "-3.20m ช่วงล่าง")]:
        v = ey_zero - gy * ey_scale
        d.line([(ex0 + 130, v), (ex0 + ew - 20, v)], fill="#233C50" if gy != 0 else "#4F7E99", width=2 if gy == 0 else 1)
        draw_text(d, (ex0 + 14, v - 8), lbl, font=F_TINY, fill=TEXT_LIGHT if gy in (0.0, -1.6) else TEXT_MUTED)

    a, b = wy2p(-7.2, 0.0), wy2p(7.4, -0.20)
    d.rectangle([a[0], a[1], b[0], b[1]], fill="#3C5E73", outline=ACCENT_GREEN, width=2)
    a, b = wy2p(-7.2, 3.65), wy2p(7.2, 3.55)
    d.rectangle([a[0], a[1], b[0], b[1]], fill="#4C6D80", outline="#8BB2C7")
    a, b = wy2p(-0.75, 2.05), wy2p(0.75, 0.0)
    d.rectangle([a[0], a[1], b[0], b[1]], fill="#224D43", outline=ACCENT_GREEN, width=2)
    draw_text(d, (a[0] + 6, a[1] + 16), "ประตู\n2.05m", font=F_TINY, fill=TEXT_LIGHT)
    a, b = wy2p(-0.95, 2.90), wy2p(0.95, 2.44)
    d.rectangle([a[0], a[1], b[0], b[1]], fill="#152B3D", outline=ACCENT_GREEN, width=2)
    draw_text(d, (a[0] + 14, a[1] - 2), "E4 อโศก", font=F_TINY, fill=ACCENT_GREEN)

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
    draw_text(d, (s01u - 42, s01v - 34), "S01 มือจับราว", font=F_TINY, fill=ACCENT_AMBER)

    a, b = wy2p(10.25, 0.83), wy2p(10.45, 0.47)
    d.rectangle([a[0], a[1], b[0], b[1]], fill="#152B3D", outline=ACCENT_AMBER, width=2)
    draw_text(d, (b[0] + 8, a[1] - 4), "ป้ายไปเคหะ (y=+0.65m)", font=F_TINY, fill=ACCENT_AMBER)

    a, b = wy2p(10.85, -1.60), wy2p(12.05, -3.20)
    draw_dashed_rect(d, (a[0], a[1], b[0], b[1]), ACCENT_RED, width=2, dash=6)
    draw_text(d, (a[0] + 4, (a[1] + b[1]) / 2 - 14), "ทางลงถนน\n(หัก -X)", font=F_TINY, fill="#FFB4A8")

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
        ("S19 เลนลงซ้าย G03", "x=5.60 z=8.24->9.64 y=-0.48..-1.28", "ASSUMPTION", ACCENT_AMBER),
        ("S20 ชานพัก + ปักเท้าหยุด", "[5.55, -1.60, 10.95]", "ASSUMPTION", ACCENT_AMBER),
        ("S20 จุดกลับตัว (U-turn)", "[5.15, -1.60, 11.20] -> x=4.70", "ASSUMPTION", ACCENT_AMBER),
        ("S20 ป้ายไปทางเคหะ", "[4.70, 0.65, 10.35] yaw 0°", "GAP (สร้างใหม่)", ACCENT_AMBER),
        ("S19-20 คนล้มทางลงถนน", "[3.35, -2.24, 11.42] (หัก -X)", "ASSUMPTION", ACCENT_RED),
    ]
    y_cur = ry0 + 54
    for name, coord, status, col in rows:
        d.rounded_rectangle([rx0 + 18, y_cur, rx0 + rw - 18, y_cur + 40], radius=6, fill="#122433", outline="#243D52")
        draw_text(d, (rx0 + 26, y_cur + 9), name, font=F_BOLD, fill=TEXT_LIGHT)
        draw_text(d, (rx0 + 252, y_cur + 10), coord, font=F_SMALL, fill=ACCENT_CYAN)
        draw_text(d, (rx0 + 580, y_cur + 10), status, font=F_SMALL, fill=col)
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
        "5. ป้ายคลังเดิมขาด 'E5 พร้อมพงษ์' และ 'ไปทางเคหะ' (มีเฉพาะ E4, E6-10 และคูคต)",
        "6. กฎมือขวา: เดินมุ่ง +Z (+Y ขึ้น) -> ซ้ายมือคือ +X (x=5.60) ขวามือคือ -X (x=4.70)",
        "   ไม่ทำกล้องหรือคีย์ท่าซ้ำ (ส่งเฉพาะผัง/จุดยึด/สิ่งเห็น-ซ่อนให้ 03 & OneScene)",
    ]
    gy = gy0 + 48
    for line in gaps:
        draw_text(d, (rx0 + 30, gy), line, font=F_SMALL, fill="#F3E4CE")
        gy += 27

    out = OUT_DIR / "01_asok_blockout_plan.png"
    im.save(out, optimize=True)
    return out


def draw_pink_radio_front(d: ImageDraw.ImageDraw, cx: int, cy: int, s: float = 2.6) -> None:
    bw, bh = int(60 * s), int(135 * s)
    x0, y0 = cx - bw // 2, cy - bh // 2
    x1, y1 = x0 + bw, y0 + bh

    ant_w, ant_h = int(12 * s), int(110 * s)
    ax0 = x1 - int(18 * s)
    d.rounded_rectangle([ax0, y0 - ant_h, ax0 + ant_w, y0 + 4], radius=5, fill="#1E252C", outline=INK, width=4)
    for kx in (x0 + int(14 * s), x0 + int(32 * s)):
        d.rounded_rectangle([kx, y0 - int(18 * s), kx + int(12 * s), y0 + 2], radius=3, fill="#38434E", outline=INK, width=3)

    d.rounded_rectangle([x0 - int(7 * s), y0 + int(22 * s), x0 + 2, y0 + int(50 * s)], radius=4, fill="#4C5A67", outline=INK, width=3)
    d.arc([x0 - int(32 * s), y0 - int(10 * s), x0 + int(14 * s), y0 + int(55 * s)], start=110, end=290, fill="#1A2229", width=7)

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


def draw_pink_radio_back(d: ImageDraw.ImageDraw, cx: int, cy: int, s: float = 2.6) -> None:
    bw, bh = int(60 * s), int(135 * s)
    x0, y0 = cx - bw // 2, cy - bh // 2
    x1, y1 = x0 + bw, y0 + bh

    ant_w, ant_h = int(12 * s), int(110 * s)
    ax0 = x0 + int(6 * s)
    d.rounded_rectangle([ax0, y0 - ant_h, ax0 + ant_w, y0 + 4], radius=5, fill="#1E252C", outline=INK, width=4)
    for kx in (x1 - int(26 * s), x1 - int(44 * s)):
        d.rounded_rectangle([kx, y0 - int(18 * s), kx + int(12 * s), y0 + 2], radius=3, fill="#38434E", outline=INK, width=3)

    d.rounded_rectangle([x1 - 2, y0 + int(22 * s), x1 + int(7 * s), y0 + int(50 * s)], radius=4, fill="#4C5A67", outline=INK, width=3)
    d.arc([x1 - int(14 * s), y0 - int(10 * s), x1 + int(32 * s), y0 + int(55 * s)], start=250, end=70, fill="#1A2229", width=7)

    d.rounded_rectangle([x0, y0, x1, y1], radius=int(10 * s), fill="#232A31", outline=INK, width=5)
    d.rounded_rectangle([x0 + int(6 * s), y0 + int(18 * s), x1 - int(6 * s), y1 - int(8 * s)], radius=int(6 * s), fill="#2B343D", outline="#151C22", width=3)

    ty0 = y0 + int(74 * s)
    ty1 = y0 + int(108 * s)
    d.rectangle([x0 - 3, ty0, x1 + 3, ty1], fill=PINK_TAPE, outline=INK, width=4)
    d.line([(x0 + int(16 * s), ty0), (x0 + int(16 * s), ty1)], fill=PINK_SHADOW, width=4)
    d.line([(x0 - 2, ty0 + int(13 * s)), (x1 + 2, ty0 + int(11 * s))], fill=PINK_SHADOW, width=3)

    cw = int(24 * s)
    d.rounded_rectangle([cx - cw // 2, y0 + int(16 * s), cx + cw // 2, y0 + int(82 * s)], radius=6, fill="#4A5662", outline=INK, width=4)
    d.rectangle([cx - cw // 2 + 5, y0 + int(20 * s), cx + cw // 2 - 5, y0 + int(30 * s)], fill="#6C7C8B", outline=INK, width=2)
    for sx in (-6, 6):
        d.ellipse([cx + int(sx * s) - 4, y0 + int(25 * s) - 4, cx + int(sx * s) + 4, y0 + int(25 * s) + 4], fill="#1D242B")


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

    draw_pink_radio_front(d, 345, 625, s=2.5)
    draw_pink_radio_back(d, 745, 625, s=2.5)

    draw_text(d, (265, 830), "FRONT (ด้านหน้า)", font=F_H2, fill=INK)
    draw_text(d, (645, 830), "BACK (ด้านหลัง + คลิปเอว)", font=F_H2, fill=INK)

    # Dimension bracket left of radio
    bx = 148
    d.line([(bx, 625 - int(67.5 * 2.5) - int(110 * 2.5)), (bx, 625 + int(67.5 * 2.5))], fill=INK, width=2)
    d.line([(bx - 8, 625 - int(67.5 * 2.5) - int(110 * 2.5)), (bx + 8, 625 - int(67.5 * 2.5) - int(110 * 2.5))], fill=INK, width=2)
    d.line([(bx - 8, 625 + int(67.5 * 2.5)), (bx + 8, 625 + int(67.5 * 2.5))], fill=INK, width=2)
    draw_text(d, (52, 410), "24.5 ซม.\n(รวมเสา)", font=F_BOLD, fill=INK)

    draw_arrow(d, (490, 745), (432, 725), PINK_SHADOW, width=3)
    draw_text(d, (496, 722), "ปลายเทปชมพูพับย้อน\nมุมล่างขวา (22°)\nเห็นตรงกัน S03/S11/S30", font=F_BOLD, fill=PINK_SHADOW)

    draw_arrow(d, (168, 550), (250, 545), INK, width=2)
    draw_text(d, (52, 535), "ปุ่ม PTT\n(S30 นิ้วโป้ง)", font=F_SMALL, fill=INK)

    draw_arrow(d, (882, 575), (780, 585), INK, width=2)
    draw_text(d, (888, 558), "คลิปเอวสปริง\n(S10 ปัดหลุด)", font=F_SMALL, fill=INK)

    draw_arrow(d, (882, 445), (852, 470), INK, width=2)
    draw_text(d, (888, 425), "สายคล้องข้อมือ\n(S11 ตึง->คลาย)", font=F_SMALL, fill=INK)

    d.line([(64, 910), (64 + int(100 * 2.5), 910)], fill=INK, width=4)
    draw_text(d, (64, 920), "0", font=F_SMALL, fill=INK)
    draw_text(d, (64 + int(50 * 2.5) - 10, 920), "5 ซม.", font=F_SMALL, fill=INK)
    draw_text(d, (64 + int(100 * 2.5) - 16, 920), "10 ซม. (0.10 ม.)", font=F_SMALL, fill=INK)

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


def draw_g03_card(d: ImageDraw.ImageDraw, cx: int, cy: int, back: bool = False, s: float = 2.6) -> tuple[int, int]:
    hw, hh = int(68 * s), int(102 * s)
    x0, y0 = cx - hw // 2, cy - hh // 2 + int(45 * s)
    x1, y1 = x0 + hw, y0 + hh

    sw = int(15 * s)
    strap_top = y0 - int(115 * s)
    d.polygon(
        [(cx - sw, strap_top), (cx - sw // 2 - 4, y0 - int(22 * s)), (cx + sw // 2 + 4, y0 - int(22 * s)), (cx + sw, strap_top)],
        fill=LANYARD_NAVY,
        outline=INK,
    )
    d.line([(cx, strap_top), (cx, y0 - int(48 * s))], fill="#09131D", width=4)

    cl_w, cl_h = int(18 * s), int(28 * s)
    cy0 = y0 - cl_h + 4
    d.rounded_rectangle([cx - cl_w // 2, cy0, cx + cl_w // 2, y0 + 6], radius=4, fill="#3B4652", outline=INK, width=4)
    if back:
        d.rectangle([cx - int(4 * s), cy0 + int(4 * s), cx + int(4 * s), cy0 + int(18 * s)], fill="#637382", outline=INK, width=2)
    else:
        d.ellipse([cx - int(3 * s), cy0 + int(15 * s), cx + int(3 * s), cy0 + int(21 * s)], fill="#1A2229")

    tw, th = int(26 * s), int(32 * s)
    tx0 = cx - tw // 2
    ty0 = y0 - int(44 * s)
    tx1, ty1 = tx0 + tw, ty0 + th
    d.rounded_rectangle([tx0, ty0, tx1, ty1], radius=3, fill=YELLOW_TAPE, outline=INK, width=4)
    if not back:
        d.rectangle([tx0 + 4, ty0 + 4, tx0 + int(5 * s), ty1 - 4], fill=YELLOW_HI)
        fold_pts = [
            (tx1, ty0 + int(3 * s)),
            (tx0 + int(7 * s), ty0 + int(17 * s)),
            (tx1 + int(5 * s), ty0 + int(18 * s)),
        ]
        d.polygon([(p[0] - 2, p[1] + 4) for p in fold_pts], fill=YELLOW_SHADOW)
        d.polygon(fold_pts, fill=YELLOW_HI, outline=INK)
        d.line([fold_pts[0], fold_pts[1], fold_pts[2], fold_pts[0]], fill=INK, width=3)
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

    fx_f, fy_f = draw_g03_card(d, 285, 595, back=False, s=2.6)
    draw_g03_card(d, 705, 595, back=True, s=2.6)

    draw_text(d, (195, 920), "FRONT (ด้านหน้า)", font=F_H2, fill=INK)
    draw_text(d, (610, 920), "BACK (ด้านหลัง)", font=F_H2, fill=INK)

    izx0, izy0, izx1, izy1 = 412, 198, 596, 384
    d.rounded_rectangle([izx0, izy0, izx1, izy1], radius=8, fill="#FFFBF0", outline=YELLOW_SHADOW, width=3)
    draw_text(d, (izx0 + 12, izy0 + 8), "ซูมรอยพับ 28° (ห้ามกลับ)", font=F_SMALL, fill=INK)
    bx0, by0, bx1, by1 = izx0 + 40, izy0 + 44, izx1 - 40, izy1 - 28
    d.rectangle([bx0, by0, bx1, by1], fill=YELLOW_TAPE, outline=INK, width=4)
    zfold = [(bx1, by0 + 10), (bx0 + 18, by0 + 62), (bx1 + 14, by0 + 64)]
    d.polygon([(p[0] - 3, p[1] + 6) for p in zfold], fill=YELLOW_SHADOW)
    d.polygon(zfold, fill=YELLOW_HI, outline=INK)
    d.line([zfold[0], zfold[1], zfold[2], zfold[0]], fill=INK, width=3)
    d.line([(bx0 + 14, by0 + 84), (bx1 - 8, by0 + 84)], fill=YELLOW_SHADOW, width=4)
    draw_text(d, (izx0 + 28, izy1 - 24), "18×12 มม. ชี้ลงซ้าย", font=F_TINY, fill=INK)
    draw_arrow(d, (izx0, izy0 + 130), (fx_f + 35, fy_f - 10), YELLOW_SHADOW, width=3)

    draw_arrow(d, (830, 560), (748, 560), INK, width=2)
    draw_text(d, (836, 535), "สปริงคลิป\n(จุดกระทบ\nS45)", font=F_SMALL, fill=INK)

    draw_arrow(d, (135, 495), (242, 495), YELLOW_SHADOW, width=3)
    draw_text(d, (54, 466), "เทปเหลือง\n#F2C92E\nพันซ่อมสาย", font=F_SMALL, fill=INK)

    draw_arrow(d, (135, 745), (190, 745), INK, width=2)
    draw_text(d, (54, 722), "บัตรโรงงาน\nไม่ใส่ชื่อ\nบริษัทจริง", font=F_SMALL, fill=INK)

    d.line([(60, 995), (60 + int(100 * 2.6), 995)], fill=INK, width=4)
    draw_text(d, (60, 1005), "0", font=F_SMALL, fill=INK)
    draw_text(d, (60 + int(100 * 2.6) - 20, 1005), "10 ซม. (0.10 ม.)", font=F_SMALL, fill=INK)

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
        d.rectangle([fx_box, fy_box, fx_box + fw, fy_box + fh], fill="#11212F", outline=ACCENT_CYAN, width=2)
        d.rectangle([fx_box + 2, fy_box + int(fh * 0.65), fx_box + fw - 2, fy_box + int(fh * 0.74)], fill="#1E3345")
        draw_text(d, (fx_box + 10, fy_box + int(fh * 0.67)), "งดซับและพากย์ S46–47", font=F_TINY, fill=TEXT_MUTED)

        if not is_s47:
            d.pieslice([fx_box - 50, fy_box + 30, fx_box + 170, fy_box + 260], 260, 30, fill=W16_BLUE, outline=INK)
            draw_text(d, (fx_box + 18, fy_box + 98), "ไหล่ G03\nบังหน้า", font=F_TINY, fill=TEXT_LIGHT)
        else:
            d.rectangle([fx_box + 6, fy_box + 6, fx_box + fw - 6, fy_box + fh - 6], outline="#7EA4BA", width=2)
            draw_text(d, (fx_box + 14, fy_box + 14), "REC 17:50 อโศก (F742 จริง)", font=F_TINY, fill="#FF8C7A")
            d.rounded_rectangle([fx_box + 42, fy_box + 150, fx_box + 112, fy_box + 310], radius=12, fill=W16_BLUE, outline=INK)
            d.rounded_rectangle([fx_box + 118, fy_box + 145, fx_box + 170, fy_box + 305], radius=10, fill="#454A52", outline=INK)
            d.rounded_rectangle([fx_box + 176, fy_box + 152, fx_box + 226, fy_box + 305], radius=10, fill="#E29622", outline=INK)
            draw_text(d, (fx_box + 58, fy_box + 262), "G03", font=F_TINY, fill=TEXT_LIGHT)
            draw_text(d, (fx_box + 130, fy_box + 262), "G02", font=F_TINY, fill=TEXT_LIGHT)
            draw_text(d, (fx_box + 188, fy_box + 262), "G01", font=F_TINY, fill=INK)

        tx = fx_box + int(fw * 0.45)
        ty = fy_box + int(fh * 0.48)
        d.rectangle([tx - 10, ty - 12, tx + 10, ty + 12], fill=YELLOW_TAPE, outline=INK, width=2)
        d.polygon([(tx + 10, ty - 8), (tx - 4, ty + 2), (tx + 12, ty + 3)], fill=YELLOW_HI, outline=INK)
        d.line([(fx_box, ty), (fx_box + fw, ty)], fill=ACCENT_AMBER, width=1)
        d.line([(tx, fy_box), (tx, fy_box + fh)], fill=ACCENT_AMBER, width=1)
        d.ellipse([tx - 18, ty - 18, tx + 18, ty + 18], outline=ACCENT_AMBER, width=2)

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
    head_r = int(0.115 * ppm)
    head_cy = top_y + head_r + 2
    neck_y = foot_y - int(height_m * 0.825 * ppm)
    sh_y = foot_y - int(height_m * 0.805 * ppm)
    waist_y = foot_y - int(height_m * 0.56 * ppm)
    hip_y = foot_y - int(height_m * 0.50 * ppm)
    sh_hw = int((0.18 if is_guard else 0.155) * ppm)
    waist_hw = int((0.155 if is_guard else 0.12) * ppm)

    d.rounded_rectangle([cx - waist_hw, hip_y - 6, cx - 3, foot_y - 10], radius=8, fill=pants_col, outline=INK, width=3)
    d.rounded_rectangle([cx + 3, hip_y - 6, cx + waist_hw, foot_y - 10], radius=8, fill=pants_col, outline=INK, width=3)
    d.rounded_rectangle([cx - waist_hw - 4, foot_y - 14, cx - 2, foot_y], radius=4, fill="#262E36", outline=INK, width=2)
    d.rounded_rectangle([cx + 2, foot_y - 14, cx + waist_hw + 4, foot_y], radius=4, fill="#262E36", outline=INK, width=2)

    torso = [(cx - sh_hw, sh_y), (cx + sh_hw, sh_y), (cx + waist_hw, hip_y), (cx - waist_hw, hip_y)]
    d.polygon(torso, fill=shirt_col, outline=INK)
    d.line(torso + [torso[0]], fill=INK, width=3)

    arm_w = int(0.055 * ppm)
    for side in (-1, 1):
        ax = cx + side * (sh_hw + arm_w // 2 - 2)
        d.rounded_rectangle([ax - arm_w // 2, sh_y + 4, ax + arm_w // 2, hip_y + int(0.08 * ppm)], radius=8, fill=SKIN, outline=INK, width=3)
        if is_guard:
            d.rounded_rectangle([ax - arm_w // 2 - 2, sh_y + 2, ax + arm_w // 2 + 2, sh_y + int(0.18 * ppm)], radius=6, fill=shirt_col, outline=INK, width=3)

    if not is_guard:
        if view == "0":
            d.line([(cx - sh_hw + 12, sh_y + 2), (cx + waist_hw - 4, hip_y - 8)], fill="#2D3D4A", width=8)
        elif view == "180":
            d.line([(cx + sh_hw - 12, sh_y + 2), (cx - waist_hw + 4, hip_y - 8)], fill="#2D3D4A", width=8)
        elif view == "135":
            d.line([(cx + sh_hw - 18, sh_y + 4), (cx - waist_hw + 12, hip_y - 6)], fill="#2D3D4A", width=7)

    if is_guard:
        d.rectangle([cx - waist_hw - 2, waist_y - 6, cx + waist_hw + 2, waist_y + 8], fill="#1D2229", outline=INK, width=2)
        rx = cx - waist_hw - 14
        ry = foot_y - int(0.98 * ppm)
        d.rounded_rectangle([rx - 10, ry - 18, rx + 10, ry + 18], radius=3, fill="#2A343E", outline=INK, width=3)
        d.line([(rx + 5, ry - 18), (rx + 5, ry - 40)], fill=INK, width=3)
        d.rectangle([rx - 11, ry - 2, rx + 11, ry + 10], fill=PINK_TAPE, outline=INK, width=2)

    d.ellipse([cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r], fill=SKIN, outline=INK, width=3)
    if view == "180":
        d.ellipse([cx - head_r - 2, head_cy - head_r - 2, cx + head_r + 2, head_cy + head_r - 6], fill="#241D1B", outline=INK, width=3)
    elif view == "135":
        d.pieslice([cx - head_r - 2, head_cy - head_r - 2, cx + head_r + 2, head_cy + head_r + 2], 70, 315, fill="#241D1B", outline=INK)
        d.ellipse([cx + head_r - 10, head_cy + 4, cx + head_r - 2, head_cy + 12], fill=ACCENT_CYAN)
    else:
        if is_guard:
            d.pieslice([cx - head_r - 4, head_cy - head_r - 8, cx + head_r + 4, head_cy + 4], 180, 360, fill="#1E283B", outline=INK)
            d.rectangle([cx - head_r - 6, head_cy - 6, cx + head_r + 6, head_cy], fill="#121824", outline=INK, width=2)
        else:
            d.pieslice([cx - head_r - 2, head_cy - head_r - 4, cx + head_r + 2, head_cy + 4], 190, 350, fill="#241D1B", outline=INK)

    if show_card_mode == "front_s14":
        card_x = cx - int(0.065 * ppm)
        card_y = foot_y - int(1.18 * ppm)
        d.line([(cx - 10, neck_y), (card_x, card_y - 16)], fill=LANYARD_NAVY, width=4)
        d.line([(cx + 10, neck_y), (card_x, card_y - 16)], fill=LANYARD_NAVY, width=4)
        d.rectangle([card_x - 8, card_y - 18, card_x + 8, card_y - 6], fill=YELLOW_TAPE, outline=INK, width=2)
        d.rectangle([card_x - 11, card_y - 4, card_x + 11, card_y + 20], fill="#F3EFE4", outline=INK, width=2)
    elif show_card_mode == "back_right_s45_46":
        card_x = cx + sh_hw + int(0.05 * ppm)
        card_y = foot_y - int(1.155 * ppm)
        d.line([(cx + 4, neck_y + 4), (card_x, card_y - 16)], fill=LANYARD_NAVY, width=4)
        d.rectangle([card_x - 10, card_y - 20, card_x + 10, card_y - 6], fill=YELLOW_TAPE, outline=INK, width=2)
        d.rectangle([card_x - 12, card_y - 4, card_x + 12, card_y + 22], fill="#F3EFE4", outline=INK, width=2)
        grip_y = foot_y - int(1.24 * ppm)
        d.ellipse([cx + sh_hw - 12, grip_y - 9, cx + sh_hw + 12, grip_y + 9], fill=SKIN_DARK, outline=ACCENT_AMBER, width=2)
        eye_y = foot_y - int(1.54 * ppm)
        d.line([(cx - 95, eye_y), (cx + 110, eye_y)], fill=ACCENT_RED, width=2)
        d.rectangle([cx + 76, eye_y - 46, cx + 106, eye_y + 46], fill="#243647", outline=ACCENT_RED, width=2)
        draw_text(d, (cx + 72, eye_y - 76), "ขอบเสา\nS49", font=F_TINY, fill=ACCENT_RED)
    elif show_card_mode == "back_s21_hidden":
        d.arc([cx - 22, neck_y - 10, cx + 22, neck_y + 16], start=10, end=170, fill=LANYARD_NAVY, width=4)
        by = foot_y - int(1.18 * ppm)
        d.rounded_rectangle([cx - 62, by - 4, cx + 62, by + 34], radius=5, fill="#0F1E2B", outline=ACCENT_AMBER)
        draw_text(d, (cx - 54, by), "บัตรซ่อนด้านหน้า\n(ไม่เห็นใน S21)", font=F_TINY, fill=ACCENT_AMBER)


def build_04_garment_anchors() -> Path:
    W, H = 1600, 1000
    im = Image.new("RGB", (W, H), BG_DARK)
    d = ImageDraw.Draw(im)
    draw_header(
        d,
        W,
        "02 อาร์ต • จุดยึดบัตรกับเสื้อ G03 (W16/T16) & จุดยึดวิทยุ รปภ. (05/Z05)",
        "เทียบสเกลเมตรจริงจาก profiles.js (R02 สูง 1.68 ม., R06 สูง 1.80 ม.) | ระบุพิกัด local-to-actor จากพื้นเท้า y=0",
        "GARMENT ANCHORS • P3-G",
    )

    d.rounded_rectangle([32, 118, 1090, 968], radius=10, fill=BG_PAPER, outline="#3B566B", width=3)
    draw_text(d, (54, 134), "สเกลความสูงและจุดยึดพร็อพ (เมตรจากพื้น y = 0.00 ม. | ช่องประตู BTS สูง 2.05 ม.)", font=F_H2, fill=INK)

    ppm = 330.0
    foot_y = 855

    for ym, lbl, col in [
        (2.05, "2.05 ม. ขอบบนประตู BTS", "#3B7D56"),
        (1.68, "1.68 ม. ยอดหัว G03 (R02)", W16_BLUE_DARK),
        (1.54, "1.54 ม. แนวตา G03 (S49)", ACCENT_RED),
        (1.38, "1.38 ม. ปกคอสายบัตร", "#5D6C75"),
        (1.24, "1.24 ม. ต้นแขนขวา S45", "#9C6B14"),
        (1.16, "1.16 ม. รอยพับเทปเหลือง S46", "#9C6B14"),
        (0.98, "0.98 ม. เอวขวา รปภ. S03", PINK_SHADOW),
        (0.00, "0.00 ม. พื้นรองเท้า", INK),
    ]:
        yy = foot_y - int(ym * ppm)
        if 170 <= yy <= 870:
            d.line([(228, yy), (1068, yy)], fill=col if ym in (0.0, 2.05, 1.54) else "#CBC4B5", width=2 if ym in (0.0, 2.05) else 1)
            draw_text(d, (46, yy - 8), lbl, font=F_TINY, fill=col)

    draw_person_schematic(d, 325, foot_y, 1.68, ppm, W16_BLUE, W16_PANTS, "0", "front_s14", False)
    draw_person_schematic(d, 550, foot_y, 1.68, ppm, W16_BLUE, W16_PANTS, "135", "back_right_s45_46", False)
    draw_person_schematic(d, 770, foot_y, 1.68, ppm, W16_BLUE, W16_PANTS, "180", "back_s21_hidden", False)
    draw_person_schematic(d, 965, foot_y, 1.80, ppm, GUARD_SHIRT, GUARD_PANTS, "0", "none", True)

    labels = [
        (250, "G03 • 0° หน้า\nS14 (F742 เห็นชัด)"),
        (465, "G03 • 135° หลังขวา\nS45–46 รั้งออก / S49 บังตา"),
        (705, "G03 • 180° หลัง\nS21 ซ่อนสายหลังไหล่"),
        (892, "รปภ. 05 • 0° หน้า\nS03/10 วิทยุชมพูเอวขวา"),
    ]
    for lx, ltxt in labels:
        draw_text(d, (lx, 872), ltxt, font=F_BOLD, fill=INK)

    rx = 1112
    d.rounded_rectangle([rx, 118, 1568, 968], radius=10, fill=BG_CARD, outline="#2D4A60", width=2)
    draw_text(d, (rx + 20, 134), "พิกัดจุดยึด local-to-actor (เมตร)", font=F_H2, fill=ACCENT_CYAN)
    draw_text(d, (rx + 20, 162), "แกนตัวละคร: +X ขวา, +Y ขึ้นจากเท้า, +Z หน้า", font=F_TINY, fill=TEXT_MUTED)

    anchors = [
        ("G03 ปกคอสายคล้อง", "[0.000, 1.385, -0.055]"),
        ("G03 ยอดไหล่ขวา (บังหน้า S46)", "[+0.150, 1.355, 0.000]"),
        ("G03 ต้นแขนขวา (S45 มือซ้ายกุม)", "[+0.165, 1.240, +0.020]"),
        ("G03 บัตรพักหน้าอก (S14 F742)", "[+0.065, 1.180, +0.105]"),
        ("G03 บัตรรั้งออกขวา (S45–46)", "[+0.155, 1.155, +0.015]"),
        ("G03 ขอบแก้มขวา (S48 โฟกัส)", "[+0.055, 1.490, +0.045]"),
        ("G03 แนวดวงตา (S49 เสาเฉือน)", "[0.000, 1.540, +0.065]"),
        ("รปภ. 05 วิทยุชมพูเอวขวา", "[+0.175, 0.980, +0.055]"),
    ]
    ay = 188
    for name, val in anchors:
        d.rounded_rectangle([rx + 18, ay, 1550, ay + 40], radius=5, fill="#122433", outline="#243D52")
        draw_text(d, (rx + 26, ay + 10), name, font=F_SMALL, fill=TEXT_LIGHT)
        draw_text(d, (rx + 262, ay + 10), val, font=F_SMALL, fill=ACCENT_AMBER)
        ay += 46

    fy = ay + 14
    d.rounded_rectangle([rx + 18, fy, 1550, 950], radius=8, fill="#2E1C1A", outline=ACCENT_RED, width=2)
    draw_text(d, (rx + 30, fy + 12), "ข้อขัดแย้งชุด W16/T16 (ส่ง 00 ตัดสิน)", font=F_H2, fill="#FF8C7A")
    flag_lines = [
        "ตรวจจาก P9 outfits.json + review/18.webp:",
        "• W16 เสื้อฟ้า (#11918e) มี sleeve=0 (แขนกุดคอวี)",
        "• ไม่มีกระดุมหน้า แต่มีสายสะพายเฉียงสีเข้มอยู่เดิม",
        "• ขณะที่บท V3 S45 ระบุ: 'จีบผ้ารั้งสายบัตรออกมา'",
        "  และ 'ผ้าตึง คลิปพลาสติกกระทบกระดุม'",
        "",
        "ทางเลือกเสนอ 00 ต้น (02 ไม่แก้ Rig P9 เอง):",
        "Option A (คง W16 เดิม): ให้คลิปรั้งออกจากสายสะพาย",
        "  และกระทบตัวล็อกสายแทนกระดุม (แจ้ง 04 ปรับเสียง)",
        "Option B (คงบทกระดุม+จีบผ้า): ใช้เสื้อเชิ้ต #11918e",
        "  แขนสั้นมีกระดุมเฉพาะ insert S45–49 หรือเปลี่ยนชุด",
        "  โดยคงสี #11918e ให้ต่อเนื่องกับ S14/S19–21",
    ]
    ly = fy + 48
    for line in flag_lines:
        draw_text(d, (rx + 30, ly), line, font=F_SMALL, fill="#F8E7E4")
        ly += 26

    out = OUT_DIR / "04_g03_garment_anchors.png"
    im.save(out, optimize=True)
    return out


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

    d.rounded_rectangle([32, 488, 1568, 968], radius=10, fill=BG_CARD, outline=ACCENT_AMBER, width=2)
    draw_text(d, (52, 504), "2. ป้ายและผังที่ขาดจริงในคลัง (GAP_NEW_GRAPHIC — ห้าม bake ลง texture ผนัง, ใช้กรอบ kit wayfinding/route)", font=F_H2, fill=ACCENT_AMBER)

    rx0, ry0, rx1, ry1 = 56, 550, 1544, 725
    d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=8, fill="#0D1924", outline=ACCENT_CYAN, width=2)
    draw_text(d, (rx0 + 16, ry0 + 10), "A) sign_route_strip_e4_e5 (kit: route • 1.50×0.18×0.015 ม. | S04, S05, S21) — E5 พร้อมพงษ์อยู่ขวา E4 อโศก 1 จุด", font=F_BOLD, fill=ACCENT_CYAN)

    bx0, by0, bx1, by1 = rx0 + 24, ry0 + 46, rx1 - 24, ry1 - 18
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=6, fill="#ECECE6", outline=INK, width=3)
    line_y = by0 + 54
    d.line([(bx0 + 70, line_y), (bx1 - 70, line_y)], fill="#6DB638", width=10)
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
        draw_text(d, (sx - 12, line_y - 36), code, font=F_TINY, fill=INK)
        draw_text(d, (sx - 30, line_y + 18), th, font=F_BOLD if (is_e4 or is_e5) else F_TINY, fill=INK)
        draw_text(d, (sx - 34, line_y + 38), en, font=F_TINY, fill="#4B5B66")
        if is_e5:
            draw_text(d, (sx - 56, by0 + 4), "^ เป้านิ้ว S05 (ไม่แตะ E4)", font=F_TINY, fill="#B03A2E")

    kx0, ky0, kx1, ky1 = 56, 748, 780, 946
    d.rounded_rectangle([kx0, ky0, kx1, ky1], radius=8, fill="#0D1924", outline=ACCENT_AMBER, width=2)
    draw_text(d, (kx0 + 16, ky0 + 10), "B) sign_return_to_kheha_landing (kit: wayfinding • 1.40×0.36 ม. | S20)", font=F_BOLD, fill=ACCENT_AMBER)
    sx0, sy0, sx1, sy1 = kx0 + 30, ky0 + 44, kx1 - 30, ky1 - 24
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=10, fill="#122132", outline="#8FA3B0", width=4)
    d.rectangle([sx0 + 12, sy1 - 18, sx1 - 12, sy1 - 8], fill=ACCENT_GREEN)
    cx_a, cy_a = sx0 + 78, (sy0 + sy1 - 12) // 2
    d.ellipse([cx_a - 42, cy_a - 42, cx_a + 42, cy_a + 42], fill=ACCENT_GREEN, outline=INK, width=3)
    draw_arrow(d, (cx_a, cy_a + 22), (cx_a, cy_a - 24), INK, width=8, head=18)
    draw_text(d, (sx0 + 150, sy0 + 14), "ไปทางเคหะ (ชานชาลา)", font=load_font(28, bold=True), fill="#F5EED8")
    draw_text(d, (sx0 + 152, sy0 + 62), "TO KHEHA  •  E4 -> E5", font=F_H2, fill="#D6DFD8")

    ex0, ey0, ex1, ey1 = 804, 748, 1544, 946
    d.rounded_rectangle([ex0, ey0, ex1, ey1], radius=8, fill="#0D1924", outline=ACCENT_AMBER, width=2)
    draw_text(d, (ex0 + 16, ey0 + 10), "C) sign_e5_phromphong (ขาดในคลัง มี E4, E6–E10) + สิทธิ์", font=F_BOLD, fill=ACCENT_AMBER)
    sx0, sy0, sx1, sy1 = ex0 + 30, ey0 + 44, ex0 + 430, ey1 - 24
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=10, fill="#122132", outline="#8FA3B0", width=4)
    d.rectangle([sx0 + 10, sy1 - 18, sx1 - 10, sy1 - 8], fill=ACCENT_GREEN)
    cx_e, cy_e = sx0 + 62, (sy0 + sy1 - 12) // 2
    d.ellipse([cx_e - 36, cy_e - 36, cx_e + 36, cy_e + 36], fill=ACCENT_GREEN, outline=INK, width=3)
    draw_text(d, (cx_e - 16, cy_e - 14), "E5", font=F_H2, fill=INK)
    draw_text(d, (sx0 + 116, sy0 + 16), "พร้อมพงษ์", font=load_font(26, bold=True), fill=TEXT_LIGHT)
    draw_text(d, (sx0 + 118, sy0 + 60), "PHROM PHONG", font=F_BOLD, fill="#D6DFD8")

    draw_text(d, (ex0 + 446, ey0 + 48), "หมายเหตุสิทธิ์ & การใช้งาน:", font=F_BOLD, fill=ACCENT_CYAN)
    notes = [
        "• ป้ายทุกชิ้นเป็นป้ายจำลองสำหรับ",
        "  ทดลองภายใน (ORIGINAL_PENDING)",
        "• ห้ามคัดลอกโลโก้ BTS จริง",
        "• เว้นเลขทางออกอโศกจนยืนยันผัง",
        "• ด้านหลังป้ายแขวนใช้พื้นโลหะเข้ม",
        "  #1B2B3A (material: metal/post)",
    ]
    ny = ey0 + 76
    for n in notes:
        draw_text(d, (ex0 + 446, ny), n, font=F_TINY, fill=TEXT_LIGHT)
        ny += 20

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
