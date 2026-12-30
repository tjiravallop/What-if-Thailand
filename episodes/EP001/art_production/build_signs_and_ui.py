#!/usr/bin/env python3
"""
Build EP001 V5.1 Production Art P0/P1 Signs & Phone Feed UI textures + JSON specs.
Aligned 100% to EP001_V5_1.json (wit/ep001/production-shotlist @ 47b18b5, 24 fps, S01-S49)
and style-matched to existing F3 BTS signs (bts_sign_e4_asok.png, bts_sign_khukhot_up.png).

Outputs (all under episodes/EP001/art_production/):
  P0-2: signs/sign_route_strip_e4_e5_overhead.png        (2048x256, standard S04/S05/S21)
        signs/sign_route_strip_e4_e5_6stations_green.png (2048x256, S24 safe-plan highlight)
        signs/sign_route_strip_e4_e5_6stations_doors.png (2048x256, S35/S37/S40 V5.1 neutral 6/6 open doors, NO red infection coding)
        signs/sign_route_strip_e4_e5.json
  P0-3: signs/sign_return_to_kheha_landing.png           (1024x480, hanging w/ struts)
        signs/sign_return_to_kheha_landing_decal.png     (1024x274, face-only decal)
        signs/sign_return_to_kheha_landing.json
  P0-5: signs/sign_exit_street_landing.png               (1024x480, hanging w/ struts, S20 dual-sign)
        signs/sign_exit_street_landing_decal.png         (1024x274, face-only decal, NO unverified exit #)
        signs/sign_exit_street_landing.json
  P1-1: signs/sign_e5_phromphong.png                     (1024x720, hanging w/ struts)
        signs/sign_e5_phromphong_decal.png               (1024x340, face-only decal)
        signs/sign_e5_phromphong.json
  P1-2: ui/phone_feed_1750_asok.png                      (540x960, opaque 3D screen S02/S04/S27)
        ui/phone_feed_1750_asok_overlay.png              (540x960, transparent center S01/S03/S09/S10/S13/S14/S47)
        ui/phone_feed_1809_warning.png                   (540x960, V5.1 S22/S23 "อย่าไปอโศกนะ ลงพร้อมพงษ์เลย!" + 18.4K)
        ui/phone_feed_1733_clip_map.png                  (540x960, V5.1 S36 neutral 6-stop open-door phone map)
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
LIME = (143, 198, 63, 255)         # #8FC63F (Sukhumvit Line normal green)
LIME_DARK = (108, 158, 44, 255)
AMBER = (242, 182, 67, 255)        # #F2B643 (Street exit wayfinding amber)
FRAME_TOP = (198, 190, 174, 255)
FRAME_MID = (132, 144, 154, 255)
FRAME_BOT = (88, 99, 110, 255)
STRUT_DARK = (28, 42, 58, 255)
STRUT_HI = (68, 86, 106, 255)
WHITE = (248, 250, 252, 255)
CREAM = (242, 236, 214, 255)
MUTED = (136, 154, 172, 255)
ALERT_RED = (228, 68, 64, 255)
PINK_TAPE = (224, 72, 138, 255)
GREEN_OK = (46, 204, 113, 255)
CYAN_DOOR = (182, 230, 248, 255)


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


def draw_metallic_panel(img, box, radius=24, frame_w=16, bar_h=24, bar_col=LIME):
    draw = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=FRAME_MID, outline=INK, width=7)
    draw.rounded_rectangle([x0 + 6, y0 + 6, x1 - 6, y0 + frame_w + 4], radius=radius // 2, fill=FRAME_TOP)
    draw.rounded_rectangle([x0 + 6, y1 - frame_w - 4, x1 - 6, y1 - 6], radius=radius // 2, fill=FRAME_BOT)
    ix0, iy0, ix1, iy1 = x0 + frame_w, y0 + frame_w, x1 - frame_w, y1 - frame_w
    draw.rounded_rectangle([ix0, iy0, ix1, iy1], radius=max(8, radius - 10),
                           fill=NAVY_BG, outline=INK, width=5)
    draw.rectangle([ix0 + 10, iy0 + 5, ix1 - 10, iy0 + 13], fill=(28, 48, 72, 255))
    bar_pad = 12
    by1 = iy1 - 8
    by0 = by1 - bar_h
    draw.rectangle([ix0 + bar_pad, by0, ix1 - bar_pad, by1], fill=bar_col, outline=INK, width=2)
    return (ix0, iy0, ix1, by0)


def draw_hanging_struts(img, x_left, x_right, top_y, panel_y, strut_w=46):
    draw = ImageDraw.Draw(img)
    for cx in (x_left, x_right):
        draw.rounded_rectangle([cx - strut_w * 0.95, top_y, cx + strut_w * 0.95, top_y + 24],
                               radius=5, fill=STRUT_DARK, outline=INK, width=6)
        draw.rectangle([cx - strut_w * 0.72, top_y + 5, cx + strut_w * 0.45, top_y + 11], fill=STRUT_HI)
        draw.rectangle([cx - strut_w / 2, top_y + 20, cx + strut_w / 2, panel_y - 24],
                       fill=STRUT_DARK, outline=INK, width=6)
        draw.rectangle([cx - strut_w / 2 + 8, top_y + 26, cx - strut_w / 2 + 16, panel_y - 28],
                       fill=STRUT_HI)
        draw.rounded_rectangle([cx - strut_w * 0.85, panel_y - 34, cx + strut_w * 0.85, panel_y + 6],
                               radius=6, fill=STRUT_DARK, outline=INK, width=6)
        draw.rectangle([cx - strut_w * 0.55, panel_y - 26, cx - strut_w * 0.2, panel_y - 6], fill=STRUT_HI)


def draw_up_arrow(draw, cx, cy, size, fill):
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


def draw_left_arrow_icon(draw, cx, cy, size, fill):
    s = size
    pts = [
        (cx - s * 0.58, cy),
        (cx - s * 0.05, cy - s * 0.52),
        (cx + s * 0.16, cy - s * 0.52),
        (cx - s * 0.20, cy - s * 0.14),
        (cx + s * 0.56, cy - s * 0.14),
        (cx + s * 0.56, cy + s * 0.14),
        (cx - s * 0.20, cy + s * 0.14),
        (cx + s * 0.16, cy + s * 0.52),
        (cx - s * 0.05, cy + s * 0.52),
    ]
    draw.polygon(pts, fill=fill)


def draw_right_arrow(draw, cx, cy, w, h, fill):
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


def draw_open_door_icon(draw, cx, cy, w, h, door_col=WHITE, arrow_col=LIME):
    """Crisp splitting BTS sliding-door pictogram (V5.1 S35/S37/S40: 'รูปประตูแยกออก')."""
    # Outer door frame
    draw.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                           radius=4, fill=NAVY_DARK, outline=door_col, width=2)
    # Left & right open door leaves pushed to outer edges
    lw = w * 0.22
    draw.rectangle([cx - w / 2 + 2, cy - h / 2 + 2, cx - w / 2 + 2 + lw, cy + h / 2 - 2], fill=door_col)
    draw.rectangle([cx + w / 2 - 2 - lw, cy - h / 2 + 2, cx + w / 2 - 2, cy + h / 2 - 2], fill=door_col)
    # Outward split chevrons < >
    aw = w * 0.16
    ah = h * 0.34
    draw.polygon([(cx - 3, cy - ah / 2), (cx - 3 - aw, cy), (cx - 3, cy + ah / 2)], fill=arrow_col)
    draw.polygon([(cx + 3, cy - ah / 2), (cx + 3 + aw, cy), (cx + 3, cy + ah / 2)], fill=arrow_col)


# =============================================================================
# P1-1: E5 Phrom Phong Station Sign (matched to bts_sign_e4_asok.png)
# =============================================================================
def build_e5_phromphong():
    W, H = 1024, 720
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    panel_box = (24, 240, W - 24, H - 28)
    draw_hanging_struts(im, 240, W - 240, 12, panel_box[1], strut_w=48)
    inner = draw_metallic_panel(im, panel_box, radius=24, frame_w=20, bar_h=28, bar_col=LIME)
    draw = ImageDraw.Draw(im)
    ix0, iy0, ix1, iy1 = inner

    r = 108
    cx, cy = ix0 + 150, (iy0 + iy1) // 2 + 4
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LIME, outline=INK, width=5)
    draw_centered_text(draw, (cx - r, cy - r, cx + r, cy + r), "E5", font(118, True), NAVY_DARK)

    tx0, tx1 = cx + r + 32, ix1 - 28
    draw_centered_text(draw, (tx0, iy0 + 26, tx1, iy0 + 196), "พร้อมพงษ์", font(112, True),
                       WHITE, stroke_width=4, stroke_fill=INK)
    draw_centered_text(draw, (tx0, iy0 + 198, tx1, iy1 - 12), "PHROM PHONG", font(66, True),
                       WHITE, stroke_width=3, stroke_fill=INK)

    hang_path = os.path.join(SIGNS_DIR, "sign_e5_phromphong.png")
    im.save(hang_path)

    DW, DH = 1024, 340
    dec = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
    inner_d = draw_metallic_panel(dec, (8, 8, DW - 8, DH - 8), radius=16, frame_w=14, bar_h=20, bar_col=LIME)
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
        "shotsUsed": ["S25", "S26", "S38", "S39", "S41"],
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
        "rights": {"status": "ORIGINAL_PENDING_REVIEW", "internalOnly": True, "verifiedForExternalRelease": False}
    }
    with open(os.path.join(SIGNS_DIR, "sign_e5_phromphong.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
    return hang_path, dec_path


# =============================================================================
# P0-3: Return to Kheha Landing Sign (S20, NO unverified Exit numbers)
# =============================================================================
def build_return_to_kheha():
    W, H = 1024, 480
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    panel_box = (20, 146, W - 20, H - 18)
    draw_hanging_struts(im, 198, W - 198, 12, panel_box[1], strut_w=42)
    inner = draw_metallic_panel(im, panel_box, radius=20, frame_w=16, bar_h=22, bar_col=LIME)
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

    DW, DH = 1024, 274
    dec = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
    inner_d = draw_metallic_panel(dec, (6, 6, DW - 6, DH - 6), radius=14, frame_w=12, bar_h=16, bar_col=LIME)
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
        "mountHint": {"landingSignWorldPosM": [4.58, 0.85, 10.12]},
        "rights": {"status": "ORIGINAL_PENDING_REVIEW", "internalOnly": True, "verifiedForExternalRelease": False}
    }
    with open(os.path.join(SIGNS_DIR, "sign_return_to_kheha_landing.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
    return hang_path, dec_path


# =============================================================================
# P0-5 (NEW FOR V5.1 S20): Street Exit Landing Sign (paired with To Kheha)
# V5.1 S20: "เปิดให้เห็นป้ายฝั่งเคหะและทางลงถนนพร้อมกันก่อนหมุนไหล่"
# Strictly NO unverified Exit numbers!
# =============================================================================
def build_exit_street_landing():
    W, H = 1024, 480
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    panel_box = (20, 146, W - 20, H - 18)
    draw_hanging_struts(im, 198, W - 198, 12, panel_box[1], strut_w=42)
    inner = draw_metallic_panel(im, panel_box, radius=20, frame_w=16, bar_h=22, bar_col=AMBER)
    draw = ImageDraw.Draw(im)
    ix0, iy0, ix1, iy1 = inner

    r = 86
    cx, cy = ix0 + 124, (iy0 + iy1) // 2 + 2
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=AMBER, outline=INK, width=5)
    draw_left_arrow_icon(draw, cx, cy, 114, NAVY_DARK)

    tx0, tx1 = cx + r + 24, ix1 - 24
    draw_centered_text(draw, (tx0, iy0 + 10, tx1, iy0 + 146), "ทางลงถนน", font(92, True),
                       WHITE, stroke_width=4, stroke_fill=INK)
    draw_centered_text(draw, (tx0, iy0 + 148, tx1, iy1 - 8), "STREET EXIT", font(52, True),
                       AMBER, stroke_width=3, stroke_fill=INK)

    hang_path = os.path.join(SIGNS_DIR, "sign_exit_street_landing.png")
    im.save(hang_path)

    DW, DH = 1024, 274
    dec = Image.new("RGBA", (DW, DH), (0, 0, 0, 0))
    inner_d = draw_metallic_panel(dec, (6, 6, DW - 6, DH - 6), radius=14, frame_w=12, bar_h=16, bar_col=AMBER)
    dd = ImageDraw.Draw(dec)
    dx0, dy0, dx1, dy1 = inner_d
    dr = 72
    dcx, dcy = dx0 + 104, (dy0 + dy1) // 2 + 2
    dd.ellipse([dcx - dr, dcy - dr, dcx + dr, dcy + dr], fill=AMBER, outline=INK, width=4)
    draw_left_arrow_icon(dd, dcx, dcy, 96, NAVY_DARK)

    dtx0, dtx1 = dcx + dr + 18, dx1 - 20
    draw_centered_text(dd, (dtx0, dy0 + 6, dtx1, dy0 + 126), "ทางลงถนน", font(82, True),
                       WHITE, stroke_width=4, stroke_fill=INK)
    draw_centered_text(dd, (dtx0, dy0 + 126, dtx1, dy1 - 6), "STREET EXIT", font(46, True),
                       AMBER, stroke_width=3, stroke_fill=INK)

    dec_path = os.path.join(SIGNS_DIR, "sign_exit_street_landing_decal.png")
    dec.save(dec_path)

    spec = {
        "assetId": "sign_exit_street_landing",
        "priority": "P0",
        "category": "Thai_Signs_BTS",
        "v51Reason": "V5.1 S20 explicitly frames BOTH 'ไปทางเคหะ' and 'ทางลงถนน' simultaneously before G03 shoulder turn.",
        "shotsUsed": ["S20"],
        "files": {
            "hangingSprite": "episodes/EP001/art_production/signs/sign_exit_street_landing.png",
            "faceDecal": "episodes/EP001/art_production/signs/sign_exit_street_landing_decal.png"
        },
        "dimensionsMeters": {"width": 1.10, "height": 0.32, "depth": 0.08},
        "kitCompatible": "kit:wayfinding",
        "asokContinuityGuard": {
            "exitNumbersOmitted": True,
            "reason": "No unverified Exit 1-6 numbers; uses amber direction arrow '← ทางลงถนน / STREET EXIT' matching s19_21_stage.js."
        },
        "mountHint": {"landingExitSignWorldPosM": [4.08, 0.55, 11.42], "rotationYRad": 1.5708},
        "rights": {"status": "ORIGINAL_PENDING_REVIEW", "internalOnly": True, "verifiedForExternalRelease": False}
    }
    with open(os.path.join(SIGNS_DIR, "sign_exit_street_landing.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
    return hang_path, dec_path


# =============================================================================
# P0-2: BTS Sukhumvit Overhead Route Strip & V5.1 Neutral 6-Door Graphic
# Layout Left->Right: E3..E10
# V5.1 S40 CRITICAL RULE:
#   "เปลี่ยนเส้นทางสีเขียว E5 เป็นรูปประตูแยกออกเหมือนอีกห้าจุด หยุดที่ 6/6
#    ใช้สีเดียวกับผังปกติ ไม่สื่อว่ายืนยันผู้ติดเชื้อ"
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

    bg = (242, 246, 248, 255) if mode == "overhead" else (18, 30, 46, 255)
    draw.rounded_rectangle([4, 4, W - 4, H - 4], radius=16, fill=bg, outline=INK, width=6)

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
    else:  # V5.1 neutral 6/6 open-doors palette (normal Sukhumvit line color, ZERO red infection coding!)
        draw.text((28, 16), "ก่อนอโศก เปิดประตู 6 สถานี  •  6 / 6  (บางจาก -> พร้อมพงษ์)", font=font(24, True), fill=LIME)
        draw.text((W - 380, 16), "E4 อโศก (นอกวงนับ 6 จุด)", font=font(22, True), fill=MUTED)

    line_y = 136
    xs = [148 + i * 250 for i in range(len(STATIONS))]

    if mode == "overhead":
        draw.rectangle([xs[0] - 50, line_y - 9, xs[-1] + 50, line_y + 9], fill=LIME, outline=INK, width=2)
        draw_right_arrow(draw, (xs[1] + xs[2]) // 2, line_y, 44, 24, NAVY_DARK)
    elif mode == "green":
        draw.rectangle([xs[0] - 50, line_y - 8, xs[-1] + 50, line_y + 8], fill=(64, 82, 98, 255))
        draw.rectangle([xs[1], line_y - 10, xs[2], line_y + 10], fill=GREEN_OK, outline=INK, width=2)
        draw_right_arrow(draw, (xs[1] + xs[2]) // 2, line_y, 44, 24, INK)
    else:
        # Normal BTS Sukhumvit lime track covering E5..E10 (6 stops), greyed E3..E4 outside count
        draw.rectangle([xs[0] - 50, line_y - 8, xs[2], line_y + 8], fill=(68, 78, 90, 255))
        draw.rectangle([xs[2], line_y - 11, xs[-1] + 30, line_y + 11], fill=LIME, outline=INK, width=2)
        for k in range(2, len(STATIONS) - 1):
            draw_left_arrow(draw, (xs[k] + xs[k + 1]) // 2, line_y, 38, 22, NAVY_DARK)

    count_map = {"E10": "1", "E9": "2", "E8": "3", "E7": "4", "E6": "5", "E5": "6"}
    for idx, (code, th, en) in enumerate(STATIONS):
        cx = xs[idx]
        is_asok = (code == "E4")
        is_pp = (code == "E5")
        in_six = code in count_map

        if mode == "overhead":
            r = 25 if (is_asok or is_pp) else 19
            fill = (255, 214, 72, 255) if is_asok else (LIME if is_pp else WHITE)
            out = INK
            txt_th_col = INK
            txt_en_col = (54, 72, 88, 255)
            code_col = NAVY_DARK
        elif mode == "green":
            r = 26 if is_pp else (22 if is_asok else 17)
            fill = GREEN_OK if is_pp else ((196, 130, 64, 255) if is_asok else (70, 88, 106, 255))
            out = WHITE if (is_pp or is_asok) else INK
            txt_th_col = WHITE if (is_pp or is_asok) else MUTED
            txt_en_col = CREAM if is_pp else MUTED
            code_col = INK if is_pp else WHITE
        else:  # neutral V5.1 open-door 6/6
            r = 25 if is_pp else (21 if in_six else 17)
            fill = LIME if in_six else (96, 106, 118, 255)
            out = WHITE if is_pp else INK
            txt_th_col = WHITE if in_six else (112, 124, 138, 255)
            txt_en_col = CREAM if in_six else (92, 104, 118, 255)
            code_col = NAVY_DARK if in_six else (190, 198, 206, 255)

        if is_pp and mode != "overhead":
            halo_col = GREEN_OK if mode == "green" else WHITE
            draw.ellipse([cx - r - 8, line_y - r - 8, cx + r + 8, line_y + r + 8],
                         outline=halo_col, width=4)

        draw.ellipse([cx - r, line_y - r, cx + r, line_y + r], fill=fill, outline=out, width=4)
        node_label = count_map[code] if (mode == "doors" and in_six) else code
        draw_centered_text(draw, (cx - r, line_y - r, cx + r, line_y + r), node_label,
                           font(22 if len(node_label) <= 2 else 17, True), code_col)

        if mode == "doors":
            if in_six:
                # Splitting open-door icon right above station node + code (V5.1 S35/S37/S40)
                draw_open_door_icon(draw, cx - 26, 84, 40, 26, door_col=WHITE, arrow_col=LIME)
                draw.text((cx + 2, 71), code, font=font(20, True), fill=CREAM if is_pp else WHITE)
            else:
                draw_centered_text(draw, (cx - 48, 70, cx + 48, 98), code, font(19, True), (110, 120, 132, 255))
        else:
            if is_asok:
                tag = "อโศก (ต้นเรื่อง)" if mode == "green" else "E4"
                draw_centered_text(draw, (cx - 90, 68, cx + 90, 96), tag, font(19, True),
                                   AMBER if mode == "green" else NAVY_DARK)
            elif is_pp:
                tag = "ลงที่นี่ (แผนของคุณ)" if mode == "green" else "E5"
                draw_centered_text(draw, (cx - 110, 68, cx + 110, 96), tag, font(20, True),
                                   GREEN_OK if mode == "green" else LIME_DARK)

        th_size = 28 if (is_asok or is_pp) else 23
        draw_centered_text(draw, (cx - 118, 170, cx + 118, 210), th, font(th_size, True), txt_th_col)
        draw_centered_text(draw, (cx - 118, 210, cx + 118, 240), en, font(18, False), txt_en_col)

    return im


def build_route_strips():
    # Clean up superseded V4 red strip if present so OneScene uses V5.1 neutral doors strip only
    old_red = os.path.join(SIGNS_DIR, "sign_route_strip_e4_e5_6stations_red.png")
    if os.path.exists(old_red):
        os.remove(old_red)

    p_over = os.path.join(SIGNS_DIR, "sign_route_strip_e4_e5_overhead.png")
    p_green = os.path.join(SIGNS_DIR, "sign_route_strip_e4_e5_6stations_green.png")
    p_doors = os.path.join(SIGNS_DIR, "sign_route_strip_e4_e5_6stations_doors.png")
    _render_route_strip("overhead").save(p_over)
    _render_route_strip("green").save(p_green)
    _render_route_strip("doors").save(p_doors)

    spec = {
        "assetId": "sign_route_strip_e4_e5",
        "priority": "P0",
        "category": "Thai_Signs_BTS",
        "scriptVersion": "EP001 V5.1 (47b18b5)",
        "shotsUsed": ["S04", "S05", "S21", "S24", "S35", "S37", "S40"],
        "files": {
            "overheadStandard": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_overhead.png",
            "safePlanGreen": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_6stations_green.png",
            "sixStationsOpenDoorsV51": "episodes/EP001/art_production/signs/sign_route_strip_e4_e5_6stations_doors.png"
        },
        "stationOrderLeftToRight": [s[0] + " " + s[1] for s in STATIONS],
        "v51Compliance": {
            "s40ColorRule": "Uses normal BTS Sukhumvit lime/navy palette with splitting open-door pictograms on all 6 stops (E10->E5) and E4 Asok greyed outside count; ZERO red 'confirmed infected' alert coloring per EP001_V5_1.json S40."
        },
        "dimensionsMeters": {"width": 1.42, "height": 0.175, "depth": 0.03},
        "kitCompatible": "kit:route",
        "mountHint": {"trainHeaderWorldPosM": [1.31, 2.38, 0.0]},
        "rights": {"status": "ORIGINAL_PENDING_REVIEW", "internalOnly": True, "verifiedForExternalRelease": False}
    }
    with open(os.path.join(SIGNS_DIR, "sign_route_strip_e4_e5.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
    return p_over, p_green, p_doors


# =============================================================================
# P1-2: Phone Feed UI Screens (540x960 RGBA, V5.1 copy & S01/S03/S23/S36 sync)
# =============================================================================
def _draw_status_bar(draw, W, clock_str):
    draw.rectangle([0, 0, W, 56], fill=(10, 14, 22, 235))
    draw.text((26, 14), clock_str, font=font(24, True), fill=WHITE)
    for i, bh in enumerate([8, 13, 18, 23]):
        draw.rectangle([W - 118 + i * 10, 38 - bh, W - 112 + i * 10, 38], fill=WHITE)
    draw.rounded_rectangle([W - 64, 16, W - 24, 38], radius=4, outline=WHITE, width=2)
    draw.rectangle([W - 60, 20, W - 34, 34], fill=GREEN_OK)
    draw.rectangle([W - 22, 22, W - 18, 32], fill=WHITE)


def _draw_feed_side_icons(draw, W, likes="42.1K", comments="6.8K", shares="18.4K"):
    cx = W - 52
    items = [(530, "H", likes, ALERT_RED), (630, "C", comments, WHITE), (730, "S", shares, CREAM)]
    for cy, sym, val, col in items:
        draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(16, 24, 36, 200), outline=(90, 110, 130, 220), width=2)
        if sym == "H":
            draw.polygon([(cx, cy + 12), (cx - 13, cy - 2), (cx - 7, cy - 11), (cx, cy - 4),
                          (cx + 7, cy - 11), (cx + 13, cy - 2)], fill=col)
        elif sym == "C":
            draw.rounded_rectangle([cx - 12, cy - 10, cx + 12, cy + 6], radius=5, fill=col)
            draw.polygon([(cx - 4, cy + 5), (cx - 10, cy + 13), (cx + 2, cy + 5)], fill=col)
        else:
            draw_right_arrow(draw, cx, cy, 24, 18, col)
        draw_centered_text(draw, (cx - 42, cy + 30, cx + 42, cy + 56), val, font(18, True), WHITE)


def build_phone_feeds():
    W, H = 540, 960

    # 1) phone_feed_1750_asok_overlay.png (Transparent center for S01/S03/S09-10/S13-14/S47)
    # V5.1 S01: "อโศก 17:50 • เหตุการณ์สมมติ"
    # V5.1 S03: "ถ่าย 17:50 อโศก • ชื่อช่องอยู่เหนือขอบประตู"
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    _draw_status_bar(od, W, "18:00")
    # Channel name cleanly above top door frame edge (V5.1 S03)
    od.rounded_rectangle([22, 68, 286, 114], radius=12, fill=(14, 20, 30, 220), outline=ALERT_RED, width=2)
    od.ellipse([36, 82, 52, 98], fill=ALERT_RED)
    od.text((62, 76), "ถ่าย 17:50 • อโศก", font=font(22, True), fill=WHITE)
    # Fictional-event disclaimer pill top-right (V5.1 S01)
    od.rounded_rectangle([344, 68, W - 22, 114], radius=12, fill=(14, 20, 30, 205), outline=(120, 140, 160, 210), width=2)
    draw_centered_text(od, (346, 70, W - 24, 112), "เหตุการณ์สมมติ", font(19, True), CREAM)
    # Unbranded channel header strip directly above door lintel
    od.rounded_rectangle([22, 122, 274, 156], radius=8, fill=(14, 20, 30, 185))
    od.text((34, 126), "@bkk_commuter_live", font=font(20, True), fill=LIME)

    for (x, y, dx, dy) in [(22, 170, 26, 26), (W - 22, 170, -26, 26), (22, 792, 26, -26), (W - 22, 792, -26, -26)]:
        od.line([(x, y), (x + dx, y)], fill=(255, 255, 255, 160), width=3)
        od.line([(x, y), (x, y + dy)], fill=(255, 255, 255, 160), width=3)
    for y in range(796, H):
        a = int(215 * (y - 796) / (H - 796))
        od.line([(0, y), (W, y)], fill=(10, 14, 22, a))
    od.text((26, 834), "เกิดอะไรขึ้นที่ BTS อโศก คนวิ่งสวนเต็มบันได!", font=font(21, False), fill=WHITE)
    od.rectangle([26, 916, W - 26, 924], fill=(90, 104, 120, 190))
    od.rectangle([26, 916, 238, 924], fill=ALERT_RED)
    od.ellipse([230, 910, 246, 930], fill=WHITE)
    _draw_feed_side_icons(od, W, likes="38.2K", comments="5.1K", shares="14.9K")
    p_1750_ov = os.path.join(UI_DIR, "phone_feed_1750_asok_overlay.png")
    ov.save(p_1750_ov)

    # 2) phone_feed_1750_asok.png (Opaque 3D screen texture for phone_light.glb)
    sc = Image.new("RGBA", (W, H), (22, 30, 42, 255))
    sd = ImageDraw.Draw(sc)
    sd.rectangle([0, 56, W, 810], fill=(34, 46, 62, 255))
    sd.rectangle([0, 162, 74, 810], fill=(52, 64, 78, 255), outline=INK, width=4)
    sd.rectangle([W - 74, 162, W, 810], fill=(52, 64, 78, 255), outline=INK, width=4)
    sd.rectangle([0, 152, W, 174], fill=(42, 54, 68, 255), outline=INK, width=3)  # Top door lintel below channel name
    sd.rectangle([74, 620, W - 74, 810], fill=(78, 86, 94, 255))
    sd.rectangle([74, 648, W - 74, 676], fill=(224, 178, 44, 255), outline=INK, width=2)
    sd.polygon([(92, 320), (220, 320), (206, 650), (108, 650)], fill=(38, 52, 74, 255), outline=INK)
    sd.rounded_rectangle([226, 568, 302, 706], radius=10, fill=(28, 34, 44, 255), outline=INK, width=4)
    sd.rectangle([280, 502, 294, 572], fill=(22, 28, 36, 255), outline=INK, width=3)
    sd.rectangle([228, 616, 300, 668], fill=PINK_TAPE, outline=INK, width=3)
    sd.polygon([(274, 668), (300, 652), (306, 676)], fill=(246, 118, 174, 255), outline=INK)
    raw_scene = sc.copy()
    sc = Image.alpha_composite(sc, ov)
    p_1750 = os.path.join(UI_DIR, "phone_feed_1750_asok.png")
    sc.save(p_1750)

    # 3) phone_feed_1809_warning.png (V5.1 S22/S23: "อย่าไปอโศกนะ ลงพร้อมพงษ์เลย!" + 18.4K)
    w_im = Image.new("RGBA", (W, H), (14, 19, 28, 255))
    wd = ImageDraw.Draw(w_im)
    _draw_status_bar(wd, W, "18:09")
    wd.rectangle([0, 56, W, 116], fill=(20, 28, 40, 255))
    wd.text((28, 72), "ฟีดข่าวด่วน • สุขุมวิท", font=font(28, True), fill=WHITE)
    wd.rounded_rectangle([W - 134, 68, W - 24, 106], radius=10, fill=ALERT_RED)
    draw_centered_text(wd, (W - 134, 68, W - 24, 106), "18:09", font(24, True), WHITE)

    card = (22, 134, W - 22, 854)
    wd.rounded_rectangle(card, radius=20, fill=(24, 34, 48, 255), outline=(66, 86, 110, 255), width=3)
    wd.ellipse([44, 156, 98, 210], fill=LIME, outline=INK, width=3)
    draw_centered_text(wd, (44, 156, 98, 210), "B", font(30, True), NAVY_DARK)
    wd.text((114, 156), "สายรายงานรถไฟฟ้า", font=font(24, True), fill=WHITE)
    wd.text((114, 186), "4 นาทีที่แล้ว • ทองหล่อ - พร้อมพงษ์", font=font(18, False), fill=MUTED)

    # Exact V5.1 S23 headline copy
    wd.rounded_rectangle([42, 232, W - 42, 396], radius=14, fill=(36, 22, 30, 255), outline=ALERT_RED, width=3)
    draw_centered_text(wd, (52, 246, W - 52, 316), "อย่าไปอโศกนะ", font(46, True), (255, 222, 110, 255))
    draw_centered_text(wd, (52, 314, W - 52, 384), "ลงพร้อมพงษ์เลย!", font(46, True), WHITE)

    thumb = raw_scene.crop((0, 446, W, 788)).resize((452, 286), Image.Resampling.LANCZOS)
    w_im.paste(thumb, (44, 418))
    wd.rectangle([44, 418, 496, 704], outline=(104, 124, 146, 255), width=3)
    wd.rounded_rectangle([58, 432, 274, 470], radius=8, fill=(14, 20, 30, 220))
    wd.text((70, 438), "คลิป 17:50 • อโศก", font=font(21, True), fill=CREAM)
    wd.ellipse([434, 432, 482, 480], fill=(14, 20, 30, 210), outline=WHITE, width=2)
    wd.polygon([(452, 444), (452, 468), (470, 456)], fill=WHITE)

    wd.rectangle([44, 728, W - 44, 731], fill=(56, 72, 92, 255))
    wd.rounded_rectangle([44, 748, 266, 826], radius=12, fill=(32, 48, 66, 255), outline=LIME, width=3)
    draw_centered_text(wd, (50, 752, 260, 792), "18.4K แชร์", font(32, True), LIME)
    draw_centered_text(wd, (50, 792, 260, 822), "ส่งต่อใน 10 นาที", font(17, False), CREAM)

    wd.rounded_rectangle([284, 748, W - 44, 826], radius=12, fill=(32, 44, 58, 255))
    draw_centered_text(wd, (290, 756, W - 50, 794), "2.9K ความเห็น", font(24, True), WHITE)
    draw_centered_text(wd, (290, 792, W - 50, 822), "คนรอลง E5 แน่น", font(17, False), MUTED)

    wd.rectangle([0, 886, W, H], fill=(12, 16, 24, 255))
    draw_centered_text(wd, (0, 896, W, 944), "เลื่อนเพื่อดูโพสต์ก่อนหน้า", font(20, False), MUTED)
    p_1809 = os.path.join(UI_DIR, "phone_feed_1809_warning.png")
    w_im.save(p_1809)

    # 4) phone_feed_1733_clip_map.png (V5.1 S36: neutral BTS Sukhumvit open-door palette)
    m_im = Image.new("RGBA", (W, H), (14, 22, 34, 255))
    md = ImageDraw.Draw(m_im)
    _draw_status_bar(md, W, "18:14")
    md.rectangle([0, 56, W, 122], fill=NAVY_DARK)
    md.text((26, 72), "ผังขบวน 17:33  (บางจาก -> อโศก)", font=font(25, True), fill=WHITE)
    md.rectangle([0, 122, W, 128], fill=LIME)

    md.rounded_rectangle([20, 152, W - 20, 564], radius=18, fill=(20, 32, 48, 255), outline=(74, 96, 120, 255), width=3)
    md.text((40, 174), "เปิดประตูทุกสถานี (ขวาไปซ้าย)", font=font(24, True), fill=CREAM)
    draw_left_arrow(md, W - 76, 190, 52, 24, LIME)

    sub_stops = [
        ("E5", "พร้อมพงษ์", "6", False),
        ("E6", "ทองหล่อ", "5", False),
        ("E7", "เอกมัย", "4", False),
        ("E8", "พระโขนง", "3", True),
        ("E9", "อ่อนนุช", "2", True),
        ("E10", "บางจาก", "1", True),
    ]
    y_track = 342
    md.rectangle([52, y_track - 7, W - 52, y_track + 7], fill=(64, 80, 98, 255))
    md.rectangle([296, y_track - 9, W - 52, y_track + 9], fill=LIME)
    for i, (code, name, num, lit) in enumerate(sub_stops):
        cx = 64 + i * 82
        r = 22 if lit else 17
        col = LIME if lit else (76, 92, 108, 255)
        md.ellipse([cx - r, y_track - r, cx + r, y_track + r], fill=col, outline=WHITE if lit else INK, width=3)
        draw_centered_text(md, (cx - r, y_track - r, cx + r, y_track + r), num, font(20, True),
                           NAVY_DARK if lit else WHITE)
        if lit:
            draw_open_door_icon(md, cx, y_track - 48, 34, 22, door_col=WHITE, arrow_col=LIME)
            draw_centered_text(md, (cx - 34, y_track - 88, cx + 34, y_track - 62), code, font(17, True), CREAM)
        else:
            draw_centered_text(md, (cx - 34, y_track - 58, cx + 34, y_track - 30), code, font(17, True), MUTED)
        ly = y_track + (34 if i % 2 == 0 else 72)
        draw_centered_text(md, (cx - 56, ly, cx + 56, ly + 32), name, font(18, True),
                           WHITE if lit else MUTED)

    md.rounded_rectangle([40, 480, W - 40, 540], radius=12, fill=(24, 42, 54, 255), outline=LIME, width=2)
    draw_centered_text(md, (46, 484, W - 46, 536), "1 บางจาก  •  2 อ่อนนุช  •  3 พระโขนง", font(24, True), WHITE)

    md.rounded_rectangle([20, 590, W - 20, 888], radius=18, fill=(22, 30, 42, 255), outline=(64, 82, 102, 255), width=2)
    md.text((40, 612), "คลิปต้นทาง • ถ่าย 17:33 (ตู้ T17)", font=font(24, True), fill=LIME)
    md.text((40, 650), "เสียงประกาศ: \"สถานีต่อไป... บางจาก\"", font=font(24, True), fill=WHITE)
    md.text((40, 692), "รปภ. วิทยุเทปชมพู ยืนขอความช่วยเหลือ", font=font(21, False), fill=CREAM)
    for i in range(28):
        bx = 44 + i * 16
        bh = int(16 + 38 * abs(math.sin(i * 0.55)))
        col = CYAN_DOOR if 10 <= i <= 20 else LIME
        md.rectangle([bx, 816 - bh, bx + 9, 816], fill=col)
    md.text((40, 836), "ก่อนอโศก เปิดประตูไปแล้ว 6 สถานี", font=font(22, True), fill=CREAM)

    p_1733 = os.path.join(UI_DIR, "phone_feed_1733_clip_map.png")
    m_im.save(p_1733)

    spec = {
        "assetId": "prop_phone_feed_screen",
        "priority": "P1",
        "category": "UI_Phone_Feed",
        "scriptVersion": "EP001 V5.1 (47b18b5)",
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
            "normalAxis": "+Z"
        },
        "shotsUsed": ["S01", "S02", "S03", "S04", "S09", "S10", "S12", "S13", "S14", "S22", "S23", "S27", "S36", "S38", "S47"],
        "files": {
            "feed1750Opaque3DScreen": "episodes/EP001/art_production/ui/phone_feed_1750_asok.png",
            "feed1750TransparentOverlay": "episodes/EP001/art_production/ui/phone_feed_1750_asok_overlay.png",
            "feed1809WarningV51": "episodes/EP001/art_production/ui/phone_feed_1809_warning.png",
            "feed1733MapOpenDoorsV51": "episodes/EP001/art_production/ui/phone_feed_1733_clip_map.png"
        },
        "v51Updates": [
            "S01/S03 overlay includes 'ถ่าย 17:50 • อโศก', 'เหตุการณ์สมมติ', and '@bkk_commuter_live' positioned cleanly above door lintel.",
            "S22/S23 warning card updated to exact V5.1 copy: 'อย่าไปอโศกนะ ลงพร้อมพงษ์เลย!' + 18.4K shares.",
            "S36 phone map aligned with V5.1 neutral Sukhumvit open-door palette (no red infection alert coding)."
        ],
        "brandSafety": {"unbranded": True},
        "rights": {"status": "ORIGINAL_PENDING_REVIEW", "internalOnly": True, "verifiedForExternalRelease": False}
    }
    with open(os.path.join(UI_DIR, "prop_phone_feed_screen.json"), "w", encoding="utf-8") as f:
        json.dump(spec, f, ensure_ascii=False, indent=2)
    return p_1750, p_1750_ov, p_1809, p_1733


def main():
    e5 = build_e5_phromphong()
    kh = build_return_to_kheha()
    ex = build_exit_street_landing()
    rt = build_route_strips()
    ph = build_phone_feeds()
    print("Generated EP001 V5.1 signs & phone feed UI:")
    for p in (*e5, *kh, *ex, *rt, *ph):
        im = Image.open(p)
        print(f"  - {os.path.relpath(p, BASE_DIR)}  {im.size} {im.mode} ({os.path.getsize(p):,} B)")


if __name__ == "__main__":
    main()
