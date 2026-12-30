#!/usr/bin/env python3
"""
Build EP001 Production Art P0/P1 Signs & Phone Feed UI textures + JSON specs.
Style-matched to existing F3 BTS signs (bts_sign_e4_asok.png, bts_sign_khukhot_up.png)
and EP001_DIRECTION_V4.md (24 fps, S01-S49).

Outputs (all under episodes/EP001/art_production/):
  P0-2: signs/sign_route_strip_e4_e5_overhead.png       (2048x256, standard S04/S05/S21)
        signs/sign_route_strip_e4_e5_6stations_green.png (2048x256, S24 safe trap)
        signs/sign_route_strip_e4_e5_6stations_red.png   (2048x256, S35-40 6/6 reveal)
        signs/sign_route_strip_e4_e5.json
  P0-3: signs/sign_return_to_kheha_landing.png           (1024x480, hanging w/ struts)
        signs/sign_return_to_kheha_landing_decal.png     (1024x274, face-only decal)
        signs/sign_return_to_kheha_landing.json
  P1-1: signs/sign_e5_phromphong.png                     (1024x720, hanging w/ struts)
        signs/sign_e5_phromphong_decal.png               (1024x340, face-only decal)
        signs/sign_e5_phromphong.json
  P1-2: ui/phone_feed_1750_asok.png                      (540x960, opaque 3D screen S04/S27)
        ui/phone_feed_1750_asok_overlay.png              (540x960, transparent center S03)
        ui/phone_feed_1809_warning.png                   (540x960, S22/S23 18.4K warning)
        ui/phone_feed_1733_clip_map.png                  (540x960, S36 OTS 6-station phone map)
        ui/prop_phone_feed_screen.json
"""
import json
import math
import os
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SIGNS_DIR = os.path.join(BASE_DIR, "signs")
UI_DIR = os.path.join(BASE_DIR, "ui")
os.makedirs(SIGNS_DIR, exist_ok=True)
os.makedirs(UI_DIR, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"
FONT_REG = "/usr/share/fonts/opentype/tlwg/Loma.otf"

# F3 BTS Palette (sampled from bts_sign_e4_asok.png & bts_sign_khukhot_up.png)
INK = (11, 28, 41, 255)            # #0B1C29
NAVY_BG = (19, 34, 54, 255)        # #132236
NAVY_DARK = (14, 25, 42, 255)      # #0E192A
LIME = (143, 198, 63, 255)         # #8FC63F (Sukhumvit Line green)
LIME_DARK = (108, 158, 44, 255)
FRAME_TOP = (198, 190, 174, 255)   # warm metallic highlight
FRAME_MID = (132, 144, 154, 255)
FRAME_BOT = (88, 99, 110, 255)
STRUT_DARK = (28, 42, 58, 255)
STRUT_HI = (68, 86, 106, 255)
WHITE = (248, 250, 252, 255)
CREAM = (242, 236, 214, 255)
MUTED = (136, 154, 172, 255)
ALERT_RED = (228, 68, 64, 255)
ALERT_RED_DIM = (150, 42, 46, 255)
PINK_TAPE = (224, 72, 138, 255)
GREEN_OK = (46, 204, 113, 255)


def font(size, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def draw_centered_text(draw, box, text, fnt, fill, stroke_width=0, stroke_fill=None):
    x0, y0, x1, y1 = box
    bb = draw.textbbox((0, 0), text, font=fnt, stroke_width=stroke_width)
    tw = bb[2] - bb[0]
    th = bb[3] - bb[1]
    tx = x0 + (x1 - x0 - tw) / 2 - bb[0]
    ty = y0 + (y1 - y0 - th) / 2 - bb[1]
    draw.text((tx, ty), text, font=fnt, fill=fill,
              stroke_width=stroke_width, stroke_fill=stroke_fill)


def draw_metallic_panel(img, box, radius=24, frame_w=16, lime_bar_h=24):
    """Draw F3 BTS metallic beveled dark-navy sign box with bottom lime accent."""
    draw = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    # Outer ink outline
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=FRAME_MID, outline=INK, width=7)
    # Metallic top bevel & bottom shadow
    draw.rounded_rectangle([x0 + 6, y0 + 6, x1 - 6, y0 + frame_w + 4], radius=radius // 2, fill=FRAME_TOP)
    draw.rounded_rectangle([x0 + 6, y1 - frame_w - 4, x1 - 6, y1 - 6], radius=radius // 2, fill=FRAME_BOT)
    # Inner navy face
    ix0, iy0, ix1, iy1 = x0 + frame_w, y0 + frame_w, x1 - frame_w, y1 - frame_w
    draw.rounded_rectangle([ix0, iy0, ix1, iy1], radius=max(8, radius - 10),
                           fill=NAVY_BG, outline=INK, width=5)
    # Subtle inner sheen top
    draw.rectangle([ix0 + 10, iy0 + 5, ix1 - 10, iy0 + 13], fill=(28, 48, 72, 255))
    # Bottom lime green Sukhumvit bar
    bar_pad = 12
    by1 = iy1 - 8
    by0 = by1 - lime_bar_h
    draw.rectangle([ix0 + bar_pad, by0, ix1 - bar_pad, by1], fill=LIME, outline=INK, width=2)
    return (ix0, iy0, ix1, by0)


def draw_hanging_struts(img, x_left, x_right, top_y, panel_y, strut_w=46):
    """Draw dual F3 hanging ceiling struts matching bts_sign_e4_asok.png."""
    draw = ImageDraw.Draw(img)
    for cx in (x_left, x_right):
        # Top flange
        draw.rounded_rectangle([cx - strut_w * 0.95, top_y, cx + strut_w * 0.95, top_y + 24],
                               radius=5, fill=STRUT_DARK, outline=INK, width=6)
        draw.rectangle([cx - strut_w * 0.72, top_y + 5, cx + strut_w * 0.45, top_y + 11], fill=STRUT_HI)
        # Vertical pole
        draw.rectangle([cx - strut_w / 2, top_y + 20, cx + strut_w / 2, panel_y - 24],
                       fill=STRUT_DARK, outline=INK, width=6)
        draw.rectangle([cx - strut_w / 2 + 8, top_y + 26, cx - strut_w / 2 + 16, panel_y - 28],
                       fill=STRUT_HI)
        # Lower mount clamp
        draw.rounded_rectangle([cx - strut_w * 0.85, panel_y - 34, cx + strut_w * 0.85, panel_y + 6],
                               radius=6, fill=STRUT_DARK, outline=INK, width=6)
        draw.rectangle([cx - strut_w * 0.55, panel_y - 26, cx - strut_w * 0.2, panel_y - 6], fill=STRUT_HI)


def draw_up_arrow(draw, cx, cy, size, fill):
    """Crisp vector upward arrow inside direction circle."""
    s = size
    pts = [
        (cx, cy - s * 0.58),
        (cx + s * 0.52, cy - s * 0.05),
        (cx + s * 0.52, cy + s * 0.16),
        (cx + s * 0.14, cy - s * 0.20),
        (cx + s * 0.14, cy + s * 0.56),
        (cx - s * 0.14, cy + s * 0.56),
        (cx - s * 0.14, cy - s * 0.20),
        (cx - s * 0.52, cy + s * 0.16),
        (cx - s * 0.52, cy - s * 0.05),
    ]
    draw.polygon(pts, fill=fill)


def draw_right_arrow(draw, cx, cy, w, h, fill):
    """Crisp vector right arrow."""
    pts = [
        (cx - w / 2, cy - h * 0.24),
        (cx + w * 0.08, cy - h * 0.24),
        (cx + w * 0.08, cy - h * 0.55),
        (cx + w / 2, cy),
        (cx + w * 0.08, cy + h * 0.55),
        (cx + w * 0.08, cy + h * 0.24),
        (cx - w / 2, cy + h * 0.24),
    ]
    draw.polygon(pts, fill=fill)


def draw_left_arrow(draw, cx, cy, w, h, fill):
    """Crisp vector left arrow (inbound Bang Chak -> Phrom Phong)."""
    pts = [
        (cx + w / 2, cy - h * 0.24),
        (cx - w * 0.08, cy - h * 0.24),
        (cx - w * 0.08, cy - h * 0.55),
        (cx - w / 2, cy),
        (cx - w * 0.08, cy + h * 0.55),
        (cx - w * 0.08, cy + h * 0.24),
        (cx + w / 2, cy + h * 0.24),
    ]
    draw.polygon(pts, fill=fill)


# =============================================================================
# P1-1: E5 Phrom Phong Station Sign (matched to bts_sign_e4_asok.png)
# =============================================================================
def build_e5_phromphong():
    # 1) Full hanging sign (1024x720 RGBA)
    W, H = 1024, 720
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    panel_box = (24, 240, W - 24, H - 28)
    draw_hanging_struts(im, 240, W - 240, 12, panel_box[1], strut_w=48)
    inner = draw_metallic_panel(im, panel_box, radius=24, frame_w=20, lime_bar_h=28)
    draw = ImageDraw.Draw(im)
    ix0, iy0, ix1, iy1 = inner

    # Left green E5 circle
    r = 108
    cx, cy = ix0 + 150, (iy0 + iy1) // 2 + 4
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LIME, outline=INK, width=5)
    draw_centered_text(draw, (cx - r, cy - r, cx + r, cy + r), "E5", font(118, True), NAVY_DARK)

    # Thai + English Station Name
    tx0, tx1 = cx + r + 32, ix1 - 28
    draw_centered_text(draw, (tx0, iy0 + 26, tx1, iy0 + 196), "พร้อมพงษ์", font(112, True),
                       WHITE, stroke_width=4, stroke_fill=INK)
    draw_centered_text(draw, (tx0, iy0 + 198, tx1, iy1 - 12), "PHROM PHONG", font(66, True),
                       WHITE, stroke_width=3, stroke_fill=INK)

    hang_path = os.path.join(SIGNS_DIR, "sign_e5_phromphong.png")
    im.save(hang_path)

    # 2) Face-only decal (1024x340 RGBA) for direct 3D light-box projection
    DW, DH = 1024, 340
    dec = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
    inner_d = draw_metallic_panel(dec, (8, 8, DW - 8, DH - 8), radius=16, frame_w=14, lime_bar_h=20)
    dd = ImageDraw.Draw(dec)
    dx0, dy0, dx1, dy1 = inner_d
    dr = 82
    dcx, dcy = dx0 + 124, (dy0 + dy1) // 2 + 2
    dd.ellipse([dcx - dr, dcy - dr, dcx + dr, dcy + dr], fill=LIME, outline=INK, width=4)
    draw_centered_text(dd, (dcx - dr, dcy - dr, dcx + dr, dcy + dr), "E5", font(90, True), NAVY_DARK)
    dtx0, dtx1 = dcx + dr + 24, dx1 - 24
    draw_centered_text(dd, (dtx0, dy0 + 12, dtx1, dy0 + 150), "พร้อมพงษ์", font(92, True),
                       WHITE, stroke_width=4, stroke_fill=INK)
    draw_centered_text(dd, (dtx0, dy0 + 148, dtx1, dy1 - 8), "PHROM PHONG", font(54, True),
                       WHITE, stroke_width=3, stroke_fill=INK)
    dec_path = os.path.join(SIGNS_DIR, "sign_e5_phromphong_decal.png")
    dec.save(dec_path)

    spec = {
        "assetId": "sign_e5_phromphong",
        "priority": "P1",
        "category": "Thai_Signs_BTS",
        "styleMatchReference": "creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_e4_asok.png",
        "shotsUsed": ["S25", "S38", "S41"],
        "files": {
            "hangingSprite": "episodes/EP001/art_production/signs/sign_e5_phromphong.png",
            "faceDecal": "episodes/EP001/art_production/signs/sign_e5_phromphong_decal.png"
        },
        "dimensionsMeters": {"width": 1.90, "height": 0.63, "depth": 0.08},
        "kitCompatible": "kit:wayfinding",
        "mountHint": {
            "platformSignWallPosM": [4.596, 2.67, 0.0],
            "note": "Drop-in replacement for bts_sign_e4_asok.png on Phrom Phong platform/exit shots (S25/S38/S41)."
        },
        "rights": {
            "status": "ORIGINAL_PENDING_REVIEW",
            "internalOnly": True,
            "verifiedForExternalRelease": False
        }
    }
    with open(os.path.join(SIGNS_DIR, "sign_e5_phromphong.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
    return hang_path, dec_path


# =============================================================================
# P0-3: Return to Kheha Landing Sign (matched to bts_sign_khukhot_up.png)
# Strictly NO unverified Exit numbers per ASOK_BLOCKOUT_SPEC.json!
# =============================================================================
def build_return_to_kheha():
    # 1) Full hanging sign (1024x480 RGBA)
    W, H = 1024, 480
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    panel_box = (20, 146, W - 20, H - 18)
    draw_hanging_struts(im, 198, W - 198, 12, panel_box[1], strut_w=42)
    inner = draw_metallic_panel(im, panel_box, radius=20, frame_w=16, lime_bar_h=22)
    draw = ImageDraw.Draw(im)
    ix0, iy0, ix1, iy1 = inner

    r = 86
    cx, cy = ix0 + 124, (iy0 + iy1) // 2 + 2
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LIME, outline=INK, width=5)
    draw_up_arrow(draw, cx, cy, 118, NAVY_DARK)

    tx0, tx1 = cx + r + 24, ix1 - 24
    draw_centered_text(draw, (tx0, iy0 + 10, tx1, iy0 + 146), "ไปทางเคหะ", font(92, True),
                       CREAM, stroke_width=4, stroke_fill=INK)
    draw_centered_text(draw, (tx0, iy0 + 148, tx1, iy1 - 8), "TO KHEHA (E23)", font(50, True),
                       CREAM, stroke_width=3, stroke_fill=INK)

    hang_path = os.path.join(SIGNS_DIR, "sign_return_to_kheha_landing.png")
    im.save(hang_path)

    # 2) Face-only decal (1024x274 RGBA) exact fit for S20 1.32x0.35m light-box
    DW, DH = 1024, 274
    dec = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
    inner_d = draw_metallic_panel(dec, (6, 6, DW - 6, DH - 6), radius=14, frame_w=12, lime_bar_h=16)
    dd = ImageDraw.Draw(dec)
    dx0, dy0, dx1, dy1 = inner_d
    dr = 72
    dcx, dcy = dx0 + 104, (dy0 + dy1) // 2 + 2
    dd.ellipse([dcx - dr, dcy - dr, dcx + dr, dcy + dr], fill=LIME, outline=INK, width=4)
    draw_up_arrow(dd, dcx, dcy, 98, NAVY_DARK)

    dtx0, dtx1 = dcx + dr + 18, dx1 - 20
    draw_centered_text(dd, (dtx0, dy0 + 6, dtx1, dy0 + 126), "ไปทางเคหะ", font(82, True),
                       CREAM, stroke_width=4, stroke_fill=INK)
    draw_centered_text(dd, (dtx0, dy0 + 126, dtx1, dy1 - 6), "TO KHEHA (E23)", font(44, True),
                       CREAM, stroke_width=3, stroke_fill=INK)

    dec_path = os.path.join(SIGNS_DIR, "sign_return_to_kheha_landing_decal.png")
    dec.save(dec_path)

    spec = {
        "assetId": "sign_return_to_kheha_landing",
        "priority": "P0",
        "category": "Thai_Signs_BTS",
        "styleMatchReference": "creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_khukhot_up.png",
        "shotsUsed": ["S20"],
        "files": {
            "hangingSprite": "episodes/EP001/art_production/signs/sign_return_to_kheha_landing.png",
            "faceDecal": "episodes/EP001/art_production/signs/sign_return_to_kheha_landing_decal.png"
        },
        "dimensionsMeters": {"width": 1.32, "height": 0.35, "depth": 0.08},
        "kitCompatible": "kit:wayfinding",
        "asokContinuityGuard": {
            "exitNumbersOmitted": True,
            "reason": "Per ASOK_BLOCKOUT_SPEC.json (6f07468), physical Exit 1-6 numbers at Asok cannot be verified offline; sign shows only verified direction 'ไปทางเคหะ / TO KHEHA (E23)'."
        },
        "mountHint": {
            "landingSignWorldPosM": [4.58, 0.85, 10.12],
            "note": "Mounts cleanly on upper stair canopy beam facing +Z/+X for S20 MS camera end-hold."
        },
        "rights": {
            "status": "ORIGINAL_PENDING_REVIEW",
            "internalOnly": True,
            "verifiedForExternalRelease": False
        }
    }
    with open(os.path.join(SIGNS_DIR, "sign_return_to_kheha_landing.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
    return hang_path, dec_path


# =============================================================================
# P0-2: BTS Sukhumvit Overhead Route Strip E4 -> E5 & 6-Station Reveal Overlays
# Layout: Left-to-Right E3 -> E4 -> E5 -> E6 -> E7 -> E8 -> E9 -> E10
# Guarantees:
#   - S05 / S21 / S24: E5 พร้อมพงษ์ is strictly 1 stop RIGHT of E4 อโศก
#   - S35-S40: Inbound train from E10 บางจาก -> E5 พร้อมพงษ์ moves RIGHT-TO-LEFT
# =============================================================================
STATIONS = [
    ("E3", "นานา", "Nana"),
    ("E4", "อโศก", "Asok"),
    ("E5", "พร้อมพงษ์", "Phrom Phong"),
    ("E6", "ทองหล่อ", "Thong Lo"),
    ("E7", "เอกมัย", "Ekkamai"),
    ("E8", "พระโขนง", "Phra Khanong"),
    ("E9", "อ่อนนุช", "On Nut"),
    ("E10", "บางจาก", "Bang Chak"),
]


def _render_route_strip(mode):
    W, H = 2048, 256
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)

    # Outer metal bezel
    bg = (242, 246, 248, 255) if mode == "overhead" else (18, 30, 46, 255)
    draw.rounded_rectangle([4, 4, W - 4, H - 4], radius=16, fill=bg, outline=INK, width=6)

    # Top header band
    header_h = 44
    draw.rectangle([10, 10, W - 10, 10 + header_h], fill=NAVY_DARK)
    draw.rectangle([10, 10 + header_h, W - 10, 16 + header_h], fill=LIME)

    if mode == "overhead":
        draw.text((28, 16), "สายสุขุมวิท  SUKHUMVIT LINE", font=font(24, True), fill=WHITE)
        draw.text((W - 430, 16), "E4 อโศก   -   E5 พร้อมพงษ์", font=font(24, True), fill=LIME)
        draw_right_arrow(draw, W - 266, 32, 30, 18, LIME)
    elif mode == "green":
        draw.text((28, 16), "แผนของคุณ  •  ลง E5 พร้อมพงษ์ (ห่างอโศก 1 สถานี)", font=font(24, True), fill=GREEN_OK)
        draw.text((W - 310, 16), "18:09 • พร้อมพงษ์", font=font(22, True), fill=CREAM)
    else:
        draw.text((28, 16), "ขบวน 17:33 เปิดประตูแล้ว  6 / 6  สถานี (บางจาก -> พร้อมพงษ์)", font=font(24, True), fill=ALERT_RED)
        draw.text((W - 370, 16), "E4 อโศก (นอกวงนับ 6 จุด)", font=font(22, True), fill=MUTED)

    # Horizontal track line
    line_y = 132
    xs = [148 + i * 250 for i in range(len(STATIONS))]

    # Base track bar
    if mode == "overhead":
        draw.rectangle([xs[0] - 50, line_y - 9, xs[-1] + 50, line_y + 9], fill=LIME, outline=INK, width=2)
        # Direction chevron between E4 and E5
        draw_right_arrow(draw, (xs[1] + xs[2]) // 2, line_y, 44, 24, NAVY_DARK)
    elif mode == "green":
        draw.rectangle([xs[0] - 50, line_y - 8, xs[-1] + 50, line_y + 8], fill=(64, 82, 98, 255))
        draw.rectangle([xs[1], line_y - 10, xs[2], line_y + 10], fill=GREEN_OK, outline=INK, width=2)
        draw_right_arrow(draw, (xs[1] + xs[2]) // 2, line_y, 44, 24, INK)
    else:
        # Red segment covering E5..E10 (6 stations), muted grey for E3..E4
        draw.rectangle([xs[0] - 50, line_y - 8, xs[2], line_y + 8], fill=(68, 78, 90, 255))
        draw.rectangle([xs[2], line_y - 11, xs[-1] + 30, line_y + 11], fill=ALERT_RED, outline=INK, width=2)
        # Right-to-left inbound arrows between stations 10->5
        for k in range(2, len(STATIONS) - 1):
            draw_left_arrow(draw, (xs[k] + xs[k + 1]) // 2, line_y, 38, 22, WHITE)

    # Draw station nodes
    count_map = {"E10": "1", "E9": "2", "E8": "3", "E7": "4", "E6": "5", "E5": "6"}
    for idx, (code, th, en) in enumerate(STATIONS):
        cx = xs[idx]
        is_asok = (code == "E4")
        is_pp = (code == "E5")
        in_six = code in count_map

        # Node circle styling
        if mode == "overhead":
            r = 25 if (is_asok or is_pp) else 19
            fill = (255, 214, 72, 255) if is_asok else (LIME if is_pp else WHITE)
            out = INK
            txt_th_col = INK
            txt_en_col = (54, 72, 88, 255)
            code_col = NAVY_DARK
        elif mode == "green":
            r = 26 if is_pp else (22 if is_asok else 17)
            fill = GREEN_OK if is_pp else ((196, 68, 64, 255) if is_asok else (70, 88, 106, 255))
            out = WHITE if (is_pp or is_asok) else INK
            txt_th_col = WHITE if (is_pp or is_asok) else MUTED
            txt_en_col = CREAM if is_pp else MUTED
            code_col = INK if is_pp else WHITE
        else:  # red 6/6 reveal
            r = 27 if is_pp else (23 if in_six else 17)
            fill = ALERT_RED if in_six else (96, 106, 118, 255)
            out = WHITE if is_pp else INK
            txt_th_col = WHITE if in_six else (112, 124, 138, 255)
            txt_en_col = (255, 198, 192, 255) if in_six else (92, 104, 118, 255)
            code_col = WHITE if in_six else (190, 198, 206, 255)

        if is_pp and mode != "overhead":
            # Outer highlight halo for Phrom Phong (player's station)
            halo_col = GREEN_OK if mode == "green" else ALERT_RED
            draw.ellipse([cx - r - 8, line_y - r - 8, cx + r + 8, line_y + r + 8],
                         outline=halo_col, width=4)

        draw.ellipse([cx - r, line_y - r, cx + r, line_y + r], fill=fill, outline=out, width=4)
        node_label = count_map[code] if (mode == "red" and in_six) else code
        draw_centered_text(draw, (cx - r, line_y - r, cx + r, line_y + r), node_label,
                           font(22 if len(node_label) <= 2 else 17, True), code_col)

        # Station code pill above node in red mode so E5..E10 stay unmistakable
        if mode == "red":
            pill_col = (255, 112, 106, 255) if in_six else (110, 120, 132, 255)
            draw_centered_text(draw, (cx - 48, 66, cx + 48, 96), code, font(20, True), pill_col)
        else:
            # Subtle marker above E4 / E5
            if is_asok:
                tag = "อโศก (ต้นเรื่อง)" if mode == "green" else "E4"
                draw_centered_text(draw, (cx - 90, 68, cx + 90, 96), tag, font(19, True),
                                   ALERT_RED if mode == "green" else NAVY_DARK)
            elif is_pp:
                tag = "ลงที่นี่ (แผนของคุณ)" if mode == "green" else "E5"
                draw_centered_text(draw, (cx - 110, 68, cx + 110, 96), tag, font(20, True),
                                   GREEN_OK if mode == "green" else LIME_DARK)

        # Thai + English labels below track
        th_size = 28 if (is_asok or is_pp) else 23
        draw_centered_text(draw, (cx - 118, 166, cx + 118, 206), th, font(th_size, True), txt_th_col)
        draw_centered_text(draw, (cx - 118, 208, cx + 118, 238), en, font(18, False), txt_en_col)

    return im


def build_route_strips():
    p_over = os.path.join(SIGNS_DIR, "sign_route_strip_e4_e5_overhead.png")
    p_green = os.path.join(SIGNS_DIR, "sign_route_strip_e4_e5_6stations_green.png")
    p_red = os.path.join(SIGNS_DIR, "sign_route_strip_e4_e5_6stations_red.png")
    _render_route_strip("overhead").save(p_over)
    _render_route_strip("green").save(p_green)
    _render_route_strip("red").save(p_red)

    spec = {
        "assetId": "sign_route_strip_e4_e5",
        "priority": "P0",
        "category": "Thai_Signs_BTS",
        "shotsUsed": ["S04", "S05", "S21", "S24", "S35", "S37", "S40"],
        "files": {
            "overheadStandard": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_overhead.png",
            "safeTrapGreen": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_6stations_green.png",
            "sixStationsRed": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_6stations_red.png"
        },
        "stationOrderLeftToRight": [s[0] + " " + s[1] for s in STATIONS],
        "directionalContinuity": {
            "S05_S21_S24": "E5 พร้อมพงษ์ sits strictly 1 stop RIGHT of E4 อโศก.",
            "S35_S40": "Inbound train moves RIGHT-TO-LEFT from E10 บางจาก (#1) -> E9 -> E8 -> E7 -> E6 -> E5 พร้อมพงษ์ (#6); E4 อโศก stays greyed outside the 6-station count."
        },
        "dimensionsMeters": {"width": 1.42, "height": 0.175, "depth": 0.03},
        "kitCompatible": "kit:route",
        "mountHint": {
            "trainHeaderWorldPosM": [1.31, 2.38, 0.0],
            "note": "Exact aspect 2048x256 (8:1) matching kit:route header plane in s19_21_stage.js."
        },
        "rights": {
            "status": "ORIGINAL_PENDING_REVIEW",
            "internalOnly": True,
            "verifiedForExternalRelease": False
        }
    }
    with open(os.path.join(SIGNS_DIR, "sign_route_strip_e4_e5.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
    return p_over, p_green, p_red


# =============================================================================
# P1-2: Phone Feed UI Screens (540x960 RGBA, unbranded Thai social feed)
# Maps directly to .agents/skills/wit-stage-onescene/assets/ep003/phone_light.glb
# =============================================================================
def _draw_status_bar(draw, W, clock_str):
    draw.rectangle([0, 0, W, 56], fill=(10, 14, 22, 235))
    draw.text((26, 14), clock_str, font=font(24, True), fill=WHITE)
    # Signal bars + battery icon (unbranded)
    for i, bh in enumerate([8, 13, 18, 23]):
        draw.rectangle([W - 118 + i * 10, 38 - bh, W - 112 + i * 10, 38], fill=WHITE)
    draw.rounded_rectangle([W - 64, 16, W - 24, 38], radius=4, outline=WHITE, width=2)
    draw.rectangle([W - 60, 20, W - 34, 34], fill=GREEN_OK)
    draw.rectangle([W - 22, 22, W - 18, 32], fill=WHITE)


def _draw_feed_side_icons(draw, W, likes="42.1K", comments="6.8K", shares="18.4K"):
    cx = W - 52
    items = [(530, "♥", likes, ALERT_RED), (630, "●", comments, WHITE), (730, "↗", shares, CREAM)]
    for cy, sym, val, col in items:
        draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(16, 24, 36, 200), outline=(90, 110, 130, 220), width=2)
        if sym == "♥":
            # Crisp vector heart
            draw.polygon([(cx, cy + 12), (cx - 13, cy - 2), (cx - 7, cy - 11), (cx, cy - 4),
                          (cx + 7, cy - 11), (cx + 13, cy - 2)], fill=col)
        elif sym == "●":
            # Crisp speech bubble
            draw.rounded_rectangle([cx - 12, cy - 10, cx + 12, cy + 6], radius=5, fill=col)
            draw.polygon([(cx - 4, cy + 5), (cx - 10, cy + 13), (cx + 2, cy + 5)], fill=col)
        else:
            # Crisp share arrow
            draw_right_arrow(draw, cx, cy, 24, 18, col)
        draw_centered_text(draw, (cx - 42, cy + 30, cx + 42, cy + 56), val, font(18, True), WHITE)


def build_phone_feeds():
    W, H = 540, 960

    # 1) phone_feed_1750_asok_overlay.png (Transparent center for S03 live compositing)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    _draw_status_bar(od, W, "18:00")
    # Top clip timestamp badge (V4 S03: "ถ่าย 17:50 อโศก")
    od.rounded_rectangle([24, 74, 294, 124], radius=12, fill=(14, 20, 30, 215), outline=ALERT_RED, width=3)
    od.ellipse([40, 90, 58, 108], fill=ALERT_RED)
    od.text((70, 82), "ถ่าย 17:50 • อโศก", font=font(24, True), fill=WHITE)
    # Subtle REC frame corners
    for (x, y, dx, dy) in [(22, 146, 26, 26), (W - 22, 146, -26, 26), (22, 790, 26, -26), (W - 22, 790, -26, -26)]:
        od.line([(x, y), (x + dx, y)], fill=(255, 255, 255, 160), width=3)
        od.line([(x, y), (x, y + dy)], fill=(255, 255, 255, 160), width=3)
    # Bottom gradient scrim + caption bar
    for y in range(790, H):
        a = int(215 * (y - 790) / (H - 790))
        od.line([(0, y), (W, y)], fill=(10, 14, 22, a))
    od.text((26, 826), "@bkk_commuter_live", font=font(22, True), fill=CREAM)
    od.text((26, 860), "เกิดอะไรขึ้นที่ BTS อโศก ทุกคนถอยหมด!", font=font(22, False), fill=WHITE)
    # Scrubber bar paused at S03
    od.rectangle([26, 916, W - 26, 924], fill=(90, 104, 120, 190))
    od.rectangle([26, 916, 238, 924], fill=ALERT_RED)
    od.ellipse([230, 910, 246, 930], fill=WHITE)
    _draw_feed_side_icons(od, W, likes="38.2K", comments="5.1K", shares="14.9K")
    p_1750_ov = os.path.join(UI_DIR, "phone_feed_1750_asok_overlay.png")
    ov.save(p_1750_ov)

    # 2) phone_feed_1750_asok.png (Opaque 3D screen texture for S04/S27 phone_light.glb)
    sc = Image.new("RGBA", (W, H), (22, 30, 42, 255))
    sd = ImageDraw.Draw(sc)
    # Stylized S03 train door sill + pink-tape radio cue in lower center
    sd.rectangle([0, 56, W, 810], fill=(34, 46, 62, 255))
    # Train door left/right framing vertical edges (matches V4 S03 "ขอบประตูตั้งตรง")
    sd.rectangle([0, 56, 74, 810], fill=(52, 64, 78, 255), outline=INK, width=4)
    sd.rectangle([W - 74, 56, W, 810], fill=(52, 64, 78, 255), outline=INK, width=4)
    # Platform floor + yellow gap warning strip
    sd.rectangle([74, 620, W - 74, 810], fill=(78, 86, 94, 255))
    sd.rectangle([74, 648, W - 74, 676], fill=(224, 178, 44, 255), outline=INK, width=2)
    # Guard uniform trouser edge left
    sd.polygon([(92, 320), (220, 320), (206, 650), (108, 650)], fill=(38, 52, 74, 255), outline=INK)
    # Pink-tape radio falling mid-low center
    sd.rounded_rectangle([226, 568, 302, 706], radius=10, fill=(28, 34, 44, 255), outline=INK, width=4)
    sd.rectangle([280, 502, 294, 572], fill=(22, 28, 36, 255), outline=INK, width=3)
    sd.rectangle([228, 616, 300, 668], fill=PINK_TAPE, outline=INK, width=3)
    # 22-deg folded pink corner bottom-right
    sd.polygon([(274, 668), (300, 652), (306, 676)], fill=(246, 118, 174, 255), outline=INK)
    raw_scene = sc.copy()
    sc = Image.alpha_composite(sc, ov)
    p_1750 = os.path.join(UI_DIR, "phone_feed_1750_asok.png")
    sc.save(p_1750)

    # 3) phone_feed_1809_warning.png (S22/S23: "ใครจะเข้าอโศก ลงพร้อมพงษ์ก่อนนะ!" + 18.4K)
    w_im = Image.new("RGBA", (W, H), (14, 19, 28, 255))
    wd = ImageDraw.Draw(w_im)
    _draw_status_bar(wd, W, "18:09")
    # Feed header
    wd.rectangle([0, 56, W, 116], fill=(20, 28, 40, 255))
    wd.text((28, 72), "ฟีดข่าวด่วน • สุขุมวิท", font=font(28, True), fill=WHITE)
    wd.rounded_rectangle([W - 134, 68, W - 24, 106], radius=10, fill=ALERT_RED)
    draw_centered_text(wd, (W - 134, 68, W - 24, 106), "18:09", font(24, True), WHITE)

    # Main alert card (clean static layout for S23 zoom)
    card = (22, 134, W - 22, 854)
    wd.rounded_rectangle(card, radius=20, fill=(24, 34, 48, 255), outline=(66, 86, 110, 255), width=3)
    # Author row
    wd.ellipse([44, 156, 98, 210], fill=LIME, outline=INK, width=3)
    draw_centered_text(wd, (44, 156, 98, 210), "B", font(30, True), NAVY_DARK)
    wd.text((114, 156), "สายรายงานรถไฟฟ้า", font=font(24, True), fill=WHITE)
    wd.text((114, 186), "4 นาทีที่แล้ว • ทองหล่อ - พร้อมพงษ์", font=font(18, False), fill=MUTED)

    # Warning headline box (high-contrast for S23 zoom)
    wd.rounded_rectangle([42, 232, W - 42, 396], radius=14, fill=(36, 22, 30, 255), outline=ALERT_RED, width=3)
    draw_centered_text(wd, (52, 246, W - 52, 316), "ใครจะเข้าอโศก", font(44, True), (255, 222, 110, 255))
    draw_centered_text(wd, (52, 314, W - 52, 384), "ลงพร้อมพงษ์ก่อนนะ!", font(44, True), WHITE)

    # Embedded clip thumbnail matching S03 (aspect-exact 1.58:1 crop, zero nested HUD)
    thumb = raw_scene.crop((0, 446, W, 788)).resize((452, 286), Image.Resampling.LANCZOS)
    w_im.paste(thumb, (44, 418))
    wd.rectangle([44, 418, 496, 704], outline=(104, 124, 146, 255), width=3)
    wd.rounded_rectangle([58, 432, 274, 470], radius=8, fill=(14, 20, 30, 220))
    wd.text((70, 438), "คลิป 17:50 • อโศก", font=font(21, True), fill=CREAM)
    # Subtle play badge top-right of video thumbnail
    wd.ellipse([434, 432, 482, 480], fill=(14, 20, 30, 210), outline=WHITE, width=2)
    wd.polygon([(452, 444), (452, 468), (470, 456)], fill=WHITE)

    # Engagement row featuring 18.4K shares (V4 S23: "เผยยอดแชร์จำลอง 18.4K รองจากคำเตือน")
    wd.rectangle([44, 728, W - 44, 731], fill=(56, 72, 92, 255))
    wd.rounded_rectangle([44, 748, 266, 826], radius=12, fill=(32, 48, 66, 255), outline=LIME, width=3)
    draw_centered_text(wd, (50, 752, 260, 792), "18.4K แชร์", font(32, True), LIME)
    draw_centered_text(wd, (50, 792, 260, 822), "ส่งต่อใน 10 นาที", font(17, False), CREAM)

    wd.rounded_rectangle([284, 748, W - 44, 826], radius=12, fill=(32, 44, 58, 255))
    draw_centered_text(wd, (290, 756, W - 50, 794), "2.9K ความเห็น", font(24, True), WHITE)
    draw_centered_text(wd, (290, 792, W - 50, 822), "คนรอลง E5 แน่น", font(17, False), MUTED)

    # Bottom bar
    wd.rectangle([0, 886, W, H], fill=(12, 16, 24, 255))
    draw_centered_text(wd, (0, 896, W, 944), "เลื่อนเพื่อดูโพสต์ก่อนหน้า", font(20, False), MUTED)
    p_1809 = os.path.join(UI_DIR, "phone_feed_1809_warning.png")
    w_im.save(p_1809)

    # 4) phone_feed_1733_clip_map.png (S36 OTS phone map: E10 Bang Chak -> E5 Phrom Phong)
    m_im = Image.new("RGBA", (W, H), (14, 22, 34, 255))
    md = ImageDraw.Draw(m_im)
    _draw_status_bar(md, W, "18:14")
    md.rectangle([0, 56, W, 122], fill=NAVY_DARK)
    md.text((26, 72), "ผังขบวน 17:33  (บางจาก -> อโศก)", font=font(25, True), fill=WHITE)
    md.rectangle([0, 122, W, 128], fill=ALERT_RED)

    # Cropped interactive map section (E10 right -> E5 left matching S35/S36)
    md.rounded_rectangle([20, 152, W - 20, 564], radius=18, fill=(20, 32, 48, 255), outline=(74, 96, 120, 255), width=3)
    md.text((40, 174), "เปิดประตูทุกสถานี (ขวาไปซ้าย)", font=font(24, True), fill=CREAM)
    draw_left_arrow(md, W - 76, 190, 52, 24, ALERT_RED)

    # Focus on stops 1..3 (Bang Chak -> On Nut -> Phra Khanong) + preview of E7..E5
    sub_stops = [
        ("E5", "พร้อมพงษ์", "6", False),
        ("E6", "ทองหล่อ", "5", False),
        ("E7", "เอกมัย", "4", False),
        ("E8", "พระโขนง", "3", True),
        ("E9", "อ่อนนุช", "2", True),
        ("E10", "บางจาก", "1", True),
    ]
    y_track = 336
    md.rectangle([52, y_track - 7, W - 52, y_track + 7], fill=(64, 80, 98, 255))
    md.rectangle([296, y_track - 9, W - 52, y_track + 9], fill=ALERT_RED)
    for i, (code, name, num, lit) in enumerate(sub_stops):
        cx = 64 + i * 82
        r = 22 if lit else 17
        col = ALERT_RED if lit else (76, 92, 108, 255)
        md.ellipse([cx - r, y_track - r, cx + r, y_track + r], fill=col, outline=WHITE if lit else INK, width=3)
        draw_centered_text(md, (cx - r, y_track - r, cx + r, y_track + r), num, font(20, True), WHITE)
        draw_centered_text(md, (cx - 38, y_track - 58, cx + 38, y_track - 30), code, font(18, True),
                           CREAM if lit else MUTED)
        # Stagger Thai labels to stay crystal clear on 540px phone width
        ly = y_track + (34 if i % 2 == 0 else 72)
        draw_centered_text(md, (cx - 56, ly, cx + 56, ly + 32), name, font(18, True),
                           WHITE if lit else MUTED)

    md.rounded_rectangle([40, 480, W - 40, 540], radius=12, fill=(42, 24, 30, 255), outline=ALERT_RED, width=2)
    draw_centered_text(md, (46, 484, W - 46, 536), "1 บางจาก  •  2 อ่อนนุช  •  3 พระโขนง", font(24, True), WHITE)

    # Bottom clip reference card (17:33 PA speaker clip)
    md.rounded_rectangle([20, 590, W - 20, 888], radius=18, fill=(22, 30, 42, 255), outline=(64, 82, 102, 255), width=2)
    md.text((40, 612), "คลิปต้นทาง • ถ่าย 17:33 (ตู้ T17)", font=font(24, True), fill=LIME)
    md.text((40, 650), "เสียงประกาศ: \"สถานีต่อไป... บางจาก\"", font=font(24, True), fill=WHITE)
    md.text((40, 692), "รปภ. วิทยุเทปชมพู ยืนขอความช่วยเหลือ", font=font(21, False), fill=CREAM)
    # Waveform bars
    for i in range(28):
        bx = 44 + i * 16
        bh = int(16 + 38 * abs(math.sin(i * 0.55)))
        col = ALERT_RED if 10 <= i <= 20 else LIME
        md.rectangle([bx, 816 - bh, bx + 9, 816], fill=col)
    md.text((40, 836), "ระยะจากบางจากถึงพร้อมพงษ์ = 6 สถานี", font=font(22, True), fill=(255, 210, 110, 255))

    p_1733 = os.path.join(UI_DIR, "phone_feed_1733_clip_map.png")
    m_im.save(p_1733)

    spec = {
        "assetId": "prop_phone_feed_screen",
        "priority": "P1",
        "category": "UI_Phone_Feed",
        "targetPhoneGlb": ".agents/skills/wit-stage-onescene/assets/ep003/phone_light.glb",
        "targetPhoneBoundsMeters": {
            "min": [-0.038, 0.0, -0.011],
            "max": [0.0415, 0.158, 0.0095],
            "dims": [0.0795, 0.158, 0.0205]
        },
        "screenPlaneOverlayMeters": {
            "width": 0.071,
            "height": 0.144,
            "localCenter": [0.00175, 0.080, 0.0102],
            "normalAxis": "+Z",
            "note": "Place a MeshBasicMaterial plane at localCenter (+0.7mm proud of front glass z=0.0095) as child of phone_light.glb."
        },
        "shotsUsed": ["S03", "S04", "S22", "S23", "S27", "S36"],
        "files": {
            "feed1750Opaque3DScreen": "episodes/EP001/art_production/ui/phone_feed_1750_asok.png",
            "feed1750TransparentOverlay": "episodes/EP001/art_production/ui/phone_feed_1750_asok_overlay.png",
            "feed1809Warning18_4K": "episodes/EP001/art_production/ui/phone_feed_1809_warning.png",
            "feed1733Map6Stations": "episodes/EP001/art_production/ui/phone_feed_1733_clip_map.png"
        },
        "brandSafety": {
            "unbranded": True,
            "note": "Zero third-party social platform logos or watermarks; mock share count 18.4K matches EP001_DIRECTION_V4.md S23."
        },
        "rights": {
            "status": "ORIGINAL_PENDING_REVIEW",
            "internalOnly": True,
            "verifiedForExternalRelease": False
        }
    }
    with open(os.path.join(UI_DIR, "prop_phone_feed_screen.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
    return p_1750, p_1750_ov, p_1809, p_1733


def main():
    e5 = build_e5_phromphong()
    kh = build_return_to_kheha()
    rt = build_route_strips()
    ph = build_phone_feeds()
    print("Generated P0/P1 signs and phone feed UI:")
    for p in (*e5, *kh, *rt, *ph):
        im = Image.open(p)
        print(f"  - {os.path.relpath(p, BASE_DIR)}  {im.size} {im.mode} ({os.path.getsize(p):,} B)")


if __name__ == "__main__":
    main()
