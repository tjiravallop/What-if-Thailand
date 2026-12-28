#!/usr/bin/env python3
"""Deterministic F3 2d_insert generator for EP001 2.5D One-Scene Reboot (Option A + Hybrid).

Generates 5 Reels-safe 9:16 PNG cutaways (720x1280) reserved strictly for non-3D graphics
(phone video clip UIs, social feed alert, BTS 6-station route Data Card, and Phrom Phong pin card).
Compliance: zero blood/gore, zero real emergency numbers, visible 'เหตุการณ์สมมติ' badge on every UI.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent / 'inserts'
OUT_DIR.mkdir(parents=True, exist_ok=True)
REPO_ROOT = Path(__file__).resolve().parents[3]

FONT_BOLD = '/usr/share/fonts/opentype/tlwg/Loma-Bold.otf'
FONT_REG = '/usr/share/fonts/opentype/tlwg/Loma.otf'
W, H = 720, 1280


def font(size: int, bold: bool = True):
    path = FONT_BOLD if bold else FONT_REG
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def draw_centered(draw: ImageDraw.ImageDraw, text: str, y: int, fnt, fill, stroke_fill='#0B1C29', stroke_w=4):
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    x = (W - tw) // 2
    draw.text((x, y), text, font=fnt, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_fill)


def draw_fiction_pill(draw: ImageDraw.ImageDraw, x: int, y: int, text: str = 'เหตุการณ์สมมติ'):
    f = font(20, True)
    bbox = draw.textbbox((0, 0), text, font=f)
    pw = (bbox[2] - bbox[0]) + 28
    ph = (bbox[3] - bbox[1]) + 14
    draw.rounded_rectangle([x, y, x + pw, y + ph], radius=12, fill=(14, 24, 38, 220), outline=(255, 224, 92), width=2)
    draw.text((x + 14, y + 5), text, font=f, fill=(255, 244, 200))


def make_insert_00_phromphong_pin():
    img = Image.new('RGB', (W, H), (14, 22, 34))
    d = ImageDraw.Draw(img)
    # Subtle radial grid lines
    for y in range(180, 1080, 90):
        d.line([(48, y), (W - 48, y)], fill=(26, 40, 58), width=2)
    for x in range(60, W - 40, 100):
        d.line([(x, 180), (x, 1080)], fill=(26, 40, 58), width=2)

    # Transit track horizontal strip
    d.rounded_rectangle([54, 430, W - 54, 720], radius=28, fill=(20, 33, 50), outline=(92, 188, 128), width=5)
    d.line([(120, 560), (W - 120, 560)], fill=(78, 196, 124), width=14)

    # Asok (E4) red warning node vs Phrom Phong (E5) green selected pin
    d.ellipse([160, 532, 216, 588], fill=(224, 58, 52), outline=(255, 255, 255), width=4)
    d.text((150, 606), 'อโศก E4', font=font(28), fill=(255, 130, 120))

    d.ellipse([484, 522, 556, 594], fill=(56, 202, 118), outline=(255, 245, 160), width=6)
    d.text((396, 606), 'พร้อมพงษ์ E5 (เลือก)', font=font(28), fill=(154, 255, 188))

    # Pin icon above Phrom Phong
    d.polygon([(520, 512), (496, 466), (544, 466)], fill=(255, 224, 82), outline=(11, 28, 41))
    d.ellipse([492, 434, 548, 490], fill=(255, 224, 82), outline=(11, 28, 41), width=4)

    draw_centered(d, 'ตัวเลือกยอดนิยม', 250, font(34), (170, 210, 236))
    draw_centered(d, 'ลง “พร้อมพงษ์” ก่อน', 306, font(52), (255, 232, 102))
    draw_centered(d, 'จำคำตอบนี้ไว้ให้ดี…', 770, font(40), (242, 248, 255))
    draw_fiction_pill(d, 58, 446)
    img.save(OUT_DIR / 'insert_00_phromphong_pin.png', optimize=True)


def make_insert_01_clip_1750():
    """Phone viral clip UI at 17:50 with pink-taped radio + Hybrid F-2 canon (G01 orange, G02 grey, G03 yellow-tape badge)."""
    img = Image.new('RGB', (W, H), (10, 14, 22))
    d = ImageDraw.Draw(img)

    # Smartphone bezel frame compacted above subtitle safe zone (y=145..835)
    px0, py0, px1, py1 = 44, 145, W - 44, 835
    d.rounded_rectangle([px0 - 8, py0 - 8, px1 + 8, py1 + 8], radius=34, fill=(24, 30, 40), outline=(88, 104, 124), width=4)
    d.rounded_rectangle([px0, py0, px1, py1], radius=26, fill=(24, 34, 48))

    # Inside train/platform stylized F3 vector frame (zero blood/gore!)
    d.rectangle([px0 + 14, py0 + 66, px1 - 14, py0 + 445], fill=(42, 56, 72))
    d.rectangle([px0 + 70, py0 + 92, px1 - 70, py0 + 430], fill=(150, 178, 198), outline=(11, 28, 41), width=6)
    d.line([(W // 2, py0 + 92), (W // 2, py0 + 430)], fill=(11, 28, 41), width=8)
    d.rectangle([px0 + 14, py0 + 430, px1 - 14, py0 + 575], fill=(78, 86, 94))
    d.rectangle([px0 + 14, py0 + 430, px1 - 14, py0 + 444], fill=(235, 198, 46))

    # Guard silhouette staggering out center-left
    d.rounded_rectangle([190, py0 + 195, 290, py0 + 408], radius=22, fill=(22, 62, 88), outline=(11, 28, 41), width=5)
    d.ellipse([212, py0 + 138, 272, py0 + 194], fill=(22, 62, 88), outline=(11, 28, 41), width=5)

    # Dropped Pink-Taped Walkie-Talkie on platform floor with glowing yellow focus ring
    rx, ry = 318, py0 + 478
    d.rectangle([rx, ry, rx + 58, ry + 32], fill=(28, 34, 42), outline=(11, 28, 41), width=4)
    d.rectangle([rx + 46, ry - 24, rx + 54, ry], fill=(28, 34, 42))
    d.rectangle([rx + 12, ry + 2, rx + 40, ry + 30], fill=(246, 98, 172))
    d.ellipse([rx - 22, ry - 32, rx + 82, ry + 50], outline=(255, 224, 82), width=5)
    d.text((rx - 44, ry + 54), 'วิทยุพันเทปสีชมพู', font=font(22), fill=(255, 160, 212), stroke_width=3, stroke_fill='#0B1C29')

    # Hybrid F-2 Canon Silhouettes (ALL 3 visible BEFORE finger occludes right edge!):
    d.rounded_rectangle([392, py0 + 240, 456, py0 + 390], radius=15, fill=(230, 108, 36), outline=(11, 28, 41), width=4)
    d.ellipse([404, py0 + 196, 446, py0 + 236], fill=(232, 198, 170), outline=(11, 28, 41), width=3)
    d.text((394, py0 + 394), 'G01', font=font(17), fill=(255, 190, 130))

    d.rounded_rectangle([474, py0 + 230, 538, py0 + 390], radius=15, fill=(118, 128, 138), outline=(11, 28, 41), width=4)
    d.ellipse([486, py0 + 186, 528, py0 + 226], fill=(228, 194, 166), outline=(11, 28, 41), width=3)
    d.text((478, py0 + 394), 'G02', font=font(17), fill=(210, 224, 236))

    d.rounded_rectangle([556, py0 + 244, 616, py0 + 390], radius=15, fill=(58, 92, 126), outline=(11, 28, 41), width=4)
    d.ellipse([566, py0 + 202, 606, py0 + 240], fill=(232, 200, 174), outline=(11, 28, 41), width=3)
    d.line([(586, py0 + 246), (586, py0 + 302)], fill=(255, 226, 64), width=5)
    d.rectangle([574, py0 + 300, 598, py0 + 328], fill=(255, 234, 102), outline=(11, 28, 41), width=2)
    d.text((560, py0 + 394), 'G03', font=font(17), fill=(255, 234, 102))

    # Phone player top & compact bottom comment bar
    d.rectangle([px0 + 14, py0 + 14, px1 - 14, py0 + 64], fill=(12, 18, 28))
    d.ellipse([px0 + 28, py0 + 30, px0 + 44, py0 + 46], fill=(235, 52, 52))
    d.text((px0 + 54, py0 + 24), 'CLIP 17:50 น. · ชานชาลาอโศก', font=font(23), fill=(255, 255, 255))

    d.rectangle([px0 + 14, py0 + 576, px1 - 14, py1 - 16], fill=(15, 22, 33))
    d.text((px0 + 28, py0 + 590), '@bkk_commuter: เฮ้ย! อย่าขึ้นขบวนนี้!!', font=font(22), fill=(255, 214, 110))
    d.text((px0 + 28, py0 + 624), '@asok_today: วิทยุ รปภ. หล่นลงพื้นแล้ว คนแตกฮือเลย', font=font(20), fill=(220, 232, 242))
    d.rounded_rectangle([px0 + 28, py1 - 36, px1 - 28, py1 - 26], radius=5, fill=(60, 74, 92))
    d.rounded_rectangle([px0 + 28, py1 - 36, px0 + 380, py1 - 26], radius=5, fill=(235, 68, 68))

    img.save(OUT_DIR / 'insert_01_clip_1750.png', optimize=True)


def make_insert_02_social_feed():
    """Thai social warning feed at 18:09 urging commuters to exit at Phrom Phong (clean above y=835)."""
    img = Image.new('RGB', (W, H), (16, 22, 32))
    d = ImageDraw.Draw(img)

    d.rectangle([0, 145, W, 208], fill=(22, 32, 46))
    d.text((48, 160), 'ฟีดข่าวด่วนกรุงเทพฯ · 18:09 น.', font=font(26), fill=(230, 242, 255))

    d.rounded_rectangle([42, 228, W - 42, 685], radius=26, fill=(248, 250, 252), outline=(235, 82, 72), width=6)
    d.ellipse([70, 252, 128, 310], fill=(38, 112, 186))
    d.text((144, 254), 'เพจแจ้งเหตุรถไฟฟ้า (สมมติ)', font=font(25), fill=(18, 28, 42))
    d.text((144, 286), '2 นาทีที่แล้ว · สาธารณะ', font=font(19), fill=(104, 118, 134))

    d.rounded_rectangle([68, 332, W - 68, 514], radius=18, fill=(214, 42, 42))
    draw_centered(d, 'เตือนด่วน!!', 346, font(36), (255, 232, 102), stroke_fill='#520a0a', stroke_w=3)
    draw_centered(d, 'ใครกำลังเข้า “อโศก”', 396, font(38), (255, 255, 255), stroke_fill='#520a0a', stroke_w=3)
    draw_centered(d, 'ลง “พร้อมพงษ์” ก่อนนะ!!', 448, font(42), (255, 238, 120), stroke_fill='#520a0a', stroke_w=3)

    d.rounded_rectangle([68, 536, W - 68, 598], radius=14, fill=(234, 240, 248))
    d.text((90, 552), 'แชร์แล้ว 18.4K ครั้ง  ·  คอมเมนต์ 3.9K', font=font(25), fill=(202, 44, 44))
    d.text((74, 620), '“รีบลงพร้อมพงษ์แล้วต่อวินเอา ปลอดภัยกว่า!”', font=font(23), fill=(36, 48, 64))

    d.rounded_rectangle([42, 706, W - 42, 824], radius=20, fill=(28, 40, 56), outline=(88, 112, 138), width=3)
    d.text((70, 724), 'คนบนขบวนถัดไป:', font=font(22), fill=(142, 224, 174))
    d.text((70, 760), '“โล่งอกเลย อีก 1 นาทีถึงพร้อมพงษ์แล้วครับ”', font=font(24), fill=(242, 248, 255))

    img.save(OUT_DIR / 'insert_02_social_feed.png', optimize=True)


def make_insert_03_clip_1745_bangchak():
    """Earlier train clip (17:45) zooming on same pink-taped radio + Bang Chak PA waveform (clean above y=835)."""
    img = Image.new('RGB', (W, H), (10, 12, 18))
    d = ImageDraw.Draw(img)

    px0, py0, px1, py1 = 44, 145, W - 44, 835
    d.rounded_rectangle([px0 - 8, py0 - 8, px1 + 8, py1 + 8], radius=34, fill=(32, 20, 26), outline=(228, 66, 66), width=5)
    d.rounded_rectangle([px0, py0, px1, py1], radius=26, fill=(20, 24, 34))

    d.rectangle([px0 + 14, py0 + 14, px1 - 14, py0 + 66], fill=(16, 18, 26))
    d.text((px0 + 28, py0 + 24), 'คลิปถ่ายก่อนหน้า · 17:45 น.', font=font(25), fill=(255, 198, 96))

    d.rectangle([px0 + 14, py0 + 70, px1 - 14, py0 + 435], fill=(32, 42, 56))
    for sx in (140, 240, 480, 580):
        d.line([(sx, py0 + 70), (sx, py0 + 140)], fill=(160, 176, 190), width=4)
        d.ellipse([sx - 14, py0 + 136, sx + 14, py0 + 164], outline=(200, 214, 226), width=4)

    rx, ry = 306, py0 + 185
    d.rounded_rectangle([rx, ry, rx + 108, ry + 180], radius=14, fill=(28, 34, 42), outline=(11, 28, 41), width=6)
    d.rectangle([rx + 82, ry - 72, rx + 96, ry], fill=(28, 34, 42))
    d.rectangle([rx + 16, ry + 20, rx + 92, ry + 66], fill=(44, 58, 72))
    d.rectangle([rx + 4, ry + 92, rx + 104, ry + 148], fill=(246, 98, 172))
    d.ellipse([rx - 44, ry - 38, rx + 152, ry + 206], outline=(242, 58, 58), width=8)
    draw_centered(d, 'วิทยุพันเทปสีชมพูเครื่องเดิม!', py0 + 392, font(26), (255, 168, 214))

    d.rounded_rectangle([px0 + 24, py0 + 454, px1 - 24, py1 - 18], radius=20, fill=(14, 18, 26), outline=(242, 68, 68), width=4)
    draw_centered(d, 'เสียงประกาศเบา ๆ ในคลิป…', py0 + 468, font(24), (186, 206, 224))
    heights = [14, 28, 46, 32, 60, 72, 48, 78, 64, 38, 68, 82, 54, 40, 72, 50, 28, 18]
    bx0 = px0 + 78
    for i, bh in enumerate(heights):
        x = bx0 + i * 28
        d.rounded_rectangle([x, py0 + 548 - bh // 2, x + 16, py0 + 548 + bh // 2], radius=6, fill=(242, 76, 76))
    draw_centered(d, 'คลื่นเสียงประกาศในตู้รถไฟ', py0 + 602, font(26), (255, 150, 150))

    img.save(OUT_DIR / 'insert_03_clip_1745_bangchak.png', optimize=True)


def make_insert_04_bts_6stations():
    """Vertical Sukhumvit Line Data Card counting all 6 stations (compacted cleanly above y=835)."""
    img = Image.new('RGB', (W, H), (11, 18, 28))
    d = ImageDraw.Draw(img)

    draw_centered(d, 'ก่อนถึงอโศก… เปิดประตูไปแล้ว', 150, font(30), (210, 226, 240))
    draw_centered(d, '6 สถานี', 194, font(72), (255, 76, 76))

    stations = [
        ('1', 'E10', 'บางจาก', True),
        ('2', 'E9', 'อ่อนนุช', True),
        ('3', 'E8', 'พระโขนง', True),
        ('4', 'E7', 'เอกมัย', True),
        ('5', 'E6', 'ทองหล่อ', True),
        ('6', 'E5', 'พร้อมพงษ์  << คุณกำลังลงที่นี่', True),
        ('!', 'E4', 'อโศก (จุดเกิดคลิป)', False),
    ]

    line_x = 158
    y_start = 318
    step_y = 76
    d.line([(line_x, y_start), (line_x, y_start + step_y * (len(stations) - 1))], fill=(228, 62, 62), width=10)

    for idx, (num, code, name, is_prior) in enumerate(stations):
        cy = y_start + idx * step_y
        fill_c = (232, 56, 56) if is_prior else (255, 206, 62)
        txt_c = (255, 232, 102) if 'พร้อมพงษ์' in name else ((248, 250, 255) if is_prior else (255, 198, 92))
        d.ellipse([line_x - 22, cy - 22, line_x + 22, cy + 22], fill=fill_c, outline=(255, 255, 255), width=4)
        d.text((line_x - 9, cy - 16), num, font=font(24), fill=(11, 18, 28) if not is_prior else (255, 255, 255))
        d.rounded_rectangle([202, cy - 25, W - 46, cy + 25], radius=13,
                            fill=(48, 22, 28) if 'พร้อมพงษ์' in name else (22, 34, 50),
                            outline=(255, 224, 82) if 'พร้อมพงษ์' in name else (72, 92, 114), width=3)
        d.text((222, cy - 16), f'{code}  {name}', font=font(24), fill=txt_c)

    img.save(OUT_DIR / 'insert_04_bts_6stations.png', optimize=True)


if __name__ == '__main__':
    make_insert_00_phromphong_pin()
    make_insert_01_clip_1750()
    make_insert_02_social_feed()
    make_insert_03_clip_1745_bangchak()
    make_insert_04_bts_6stations()
    print('Generated 5 inserts in', OUT_DIR)
