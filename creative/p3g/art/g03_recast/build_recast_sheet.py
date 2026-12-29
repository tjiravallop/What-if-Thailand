#!/usr/bin/env python3
"""Build side-by-side P9 R7 visual comparison board for EP001 G03 recasting.

Renders live P9 R7 Body + R3 Head views (0, 135, 180 deg) from creative/pose_rig/
into /tmp without modifying any tracked files outside creative/p3g/art/g03_recast/,
then composes creative/p3g/art/g03_recast/g03_recast_comparison.png with Thai labels
and real prop_g03_card_yellow_tape contrast strips.
"""

from __future__ import annotations

import base64
import json
import pathlib
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont

REPO = pathlib.Path(__file__).resolve().parents[4]
OUT_DIR = pathlib.Path(__file__).resolve().parent
SPEC_PATH = OUT_DIR / "G03_RECAST_CANDIDATES.json"
OUT_PNG = OUT_DIR / "g03_recast_comparison.png"
PROP_SPRITE = REPO / "creative/p3g/art/prop_g03_card_yellow_tape/sprites/front.png"

FONT_REG = "/usr/share/fonts/opentype/tlwg/Loma.otf"
FONT_BOLD = "/usr/share/fonts/opentype/tlwg/Loma-Bold.otf"


def safe_text(s: str) -> str:
    return (
        s.replace("→", "->")
        .replace("←", "<-")
        .replace("↑", "^")
        .replace("↓", "v")
        .replace("≤", "<=")
        .replace("≥", ">=")
        .replace("–", "-")
        .replace("—", "-")
        .replace("•", "|")
    )


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def wrap_thai(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    """Wrap Thai/mixed text cleanly without overflowing max_w."""
    text = safe_text(text)
    lines: list[str] = []
    for para in text.split("\n"):
        if draw.textlength(para, font=font) <= max_w:
            lines.append(para)
            continue
        # Tokenize by spaces first; fallback to character wrapping for long Thai runs
        words = para.split(" ")
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip() if cur else w
            if draw.textlength(trial, font=font) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                    cur = ""
                if draw.textlength(w, font=font) <= max_w:
                    cur = w
                else:
                    buf = ""
                    for ch in w:
                        if draw.textlength(buf + ch, font=font) <= max_w:
                            buf += ch
                        else:
                            if buf:
                                lines.append(buf)
                            buf = ch
                    cur = buf
        if cur:
            lines.append(cur)
    return lines


def build_temp_bundles(tmp: pathlib.Path) -> None:
    js = r"""
const fs = require('node:fs');
const path = require('node:path');
const repo = process.argv[1];
const out = process.argv[2];
const rig = path.join(repo, 'creative/pose_rig');
const read = s => fs.readFileSync(path.join(rig, s), 'utf8');
const b64 = s => fs.readFileSync(path.join(rig, s)).toString('base64');

const portrait = read('../phase_05/f3_v3/hero.js').split('function upper(')[0]
  .replace('const pitch=.014', 'const pitch=(m.swing??0)*.14+.014');
const castSkins = read('cast-skins.js')
  .replace('@castAtlas', () => b64('cast-heads.webp'))
  .replace('@castRects', () => read('cast-heads.json').trim())
  .replace('@bodyAtlas', () => b64('cast-bodies.webp'))
  .replace('@bodyRects', () => read('cast-bodies.json').trim())
  .replace('@sideHeads', () => b64('p9/zombie-profiles.webp'))
  .replace('@zombieHeads', () => b64('zombie-heads.webp'))
  .replace('@zombieRects', () => read('zombie-heads.json').trim())
  .replace('@zombieBodies', () => b64('zombie-bodies.webp'));
const draw = read('draw.js')
  .replace('// @castSkins', () => castSkins)
  .replace('@atlas', () => b64('../phase_05/f3_v3/art/infected.png'))
  .replace('// @portrait', () => portrait);
const code = read('poses.js')
  .replace('function atTimeZombie', () => read('sequence.js') + '\n function atTimeZombie')
  .replace('// @motion', () => read('motion.js'))
  .replace('// @locomotion', () => read('locomotion.js'))
  .replace('// @extraMotions', () => read('extra-motions.js'))
  .replace('// @zombieMotions', () => read('zombie-motions.js'))
  .replace('// @profiles', () => read('profiles.js'))
  .replace(' return {bones,profiles,resolveProfile,stairPresets,actions,zombieActions,bikeDefaults,sample,atTime,sampleZombie,atTimeZombie}',
    () => draw + '\n return {bones,profiles,resolveProfile,stairPresets,actions,zombieActions,bikeDefaults,sample,atTime,sampleZombie,atTimeZombie,sequence,draw,ready,characters,zombieCharacters,castExpressions,drawCastRef,drawCastHead,drawZombieRef,drawZombieHead,drawZombieProfile}');
fs.writeFileSync(path.join(out, 'f3-rig.js'), code);

const sheets = [0,1,2,3,4,5,'z'].map(i => b64('p5-'+i+'.webp'));
const portraits = Array.from({length:16}, (_,i) => b64('p9/heads-'+i+'.webp'));
const front = {};
for (const face of ['shock','fear','anger','cry','smirk','happy','laugh','strain']) {
  front[face] = [0,1,2].map(i => b64('p9/front/'+face+'-'+i+'.webp'));
}
const wardrobe = read('wardrobe.js')
  .replace('/*OUTFITS*/', () => read('outfits.json'))
  .replace('/*SPRITES*/', () => JSON.stringify(sheets))
  .replace('/*P9*/[]', () => JSON.stringify(portraits))
  .replace('/*FRONT*/{}', () => JSON.stringify(front));
fs.writeFileSync(path.join(out, 'f3-wardrobe.js'), wardrobe);
for (const src of [
  path.join(repo, '.agents/skills/wit-production/scripts/angle.js'),
  path.join(rig, 'p9/body/study.js'),
  path.join(rig, 'p9/hands/hands.js'),
]) {
  fs.copyFileSync(src, path.join(out, path.basename(src)));
}
"""
    subprocess.run(["node", "-e", js, str(REPO), str(tmp)], check=True)


def render_p9_portraits(tmp: pathlib.Path, pairs: list[str]) -> dict[str, dict[int, Image.Image]]:
    from playwright.sync_api import sync_playwright

    html = """<!doctype html><html><body style="margin:0;background:transparent">
<script src="f3-rig.js"></script>
<script src="f3-wardrobe.js"></script>
<script src="angle.js"></script>
<script src="study.js"></script>
<script src="hands.js"></script>
<script>
window.renderViews = async (pairs, angles) => {
  await F3Wardrobe.ready;
  const rig = bodyStudy(false, {frontShoulders: true, wardrobe: P9, handLibrary: F3Hands});
  const out = {};
  const w = 220, h = 440;
  for (const pair of pairs) {
    out[pair] = {};
    for (const angle of angles) {
      const c = document.createElement('canvas');
      c.width = w; c.height = h;
      const g = c.getContext('2d');
      g.save();
      g.translate(w / 2, h - 24);
      g.scale(1.48, 1.48);
      g.beginPath(); g.ellipse(0, 0, 40, 4, 0, 0, Math.PI * 2);
      g.fillStyle = 'rgba(20,38,44,0.16)'; g.fill();
      rig.draw(g, {pair, motion: 'idle', angle});
      g.restore();
      out[pair][angle] = c.toDataURL('image/png').split(',')[1];
    }
  }
  return out;
};
</script></body></html>"""
    (tmp / "render.html").write_text(html, encoding="utf-8")
    angles = [0, 135, 180]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--disable-gpu", "--no-sandbox"])
        page = b.new_page()
        page.goto("file://" + str(tmp / "render.html"), wait_until="load", timeout=60000)
        raw = page.evaluate("([pairs, angles]) => window.renderViews(pairs, angles)", [pairs, angles])
        b.close()

    imgs: dict[str, dict[int, Image.Image]] = {}
    for pair, amap in raw.items():
        imgs[pair] = {}
        for ang_str, b64_str in amap.items():
            pfile = tmp / f"{pair.replace('/', '_')}_{ang_str}.png"
            pfile.write_bytes(base64.b64decode(b64_str))
            imgs[pair][int(ang_str)] = Image.open(pfile).convert("RGBA")
    return imgs


def draw_badge(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    bg: str,
    fg: str,
    font: ImageFont.FreeTypeFont,
    pad_x: int = 10,
    pad_y: int = 4,
) -> int:
    txt = safe_text(text)
    tw = int(draw.textlength(txt, font=font))
    bbox = draw.textbbox((0, 0), txt, font=font)
    th = bbox[3] - bbox[1]
    w = tw + pad_x * 2
    h = th + pad_y * 2 + 2
    draw.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=bg)
    draw.text((x + pad_x, y + pad_y - bbox[1] // 2), txt, fill=fg, font=font)
    return w


def main() -> None:
    spec = json.loads(SPEC_PATH.read_text("utf-8"))
    outgoing = spec["outgoing_character"]
    candidates = spec["candidates"]
    all_pairs = [outgoing["character_id"]] + [c["character_id"] for c in candidates]

    with tempfile.TemporaryDirectory(prefix="p9_recast_") as td:
        tmp = pathlib.Path(td)
        build_temp_bundles(tmp)
        views = render_p9_portraits(tmp, all_pairs)

    prop_img = Image.open(PROP_SPRITE).convert("RGBA") if PROP_SPRITE.exists() else None

    W, H = 2480, 1780
    img = Image.new("RGBA", (W, H), "#eef2f1")
    draw = ImageDraw.Draw(img)

    f_title = load_font(34, bold=True)
    f_sub = load_font(19, bold=False)
    f_col_id = load_font(30, bold=True)
    f_col_sub = load_font(18, bold=False)
    f_sec = load_font(18, bold=True)
    f_body = load_font(16, bold=False)
    f_small = load_font(15, bold=False)
    f_badge = load_font(15, bold=True)

    # Header bar
    draw.rectangle([0, 0, W, 108], fill="#12282d")
    draw.text((34, 18), safe_text("Signal Studio | EP001 Character Recasting (G03) - เปรียบเทียบตัวเลือกจากคลัง P9 เดิม"), fill="#ffd27d", font=f_title)
    draw.text(
        (34, 66),
        safe_text("ฐาน P9 R7 Body + R3 Head (Profile R02, 78 ท่ามาตรฐาน, 8 มุม, 9 สีหน้า) | เทียบกับตัวเดิม W16/T16 ที่มีกล้องคล้องคอ | บท EP001 V4 (2c8d5cf) | HOLD รอเจมส์เลือก"),
        fill="#a8dbd0",
        font=f_sub,
    )
    draw_badge(draw, W - 265, 28, "HOLD | รอเจ้าของเลือก", "#c95b3c", "#ffffff", f_sec, pad_x=16, pad_y=8)

    # Column layout (4 columns: Outgoing + 3 Candidates)
    margin_x = 28
    gap_x = 20
    col_w = (W - margin_x * 2 - gap_x * 3) // 4
    top_y = 128
    card_h = 1480

    cards = [
        {
            "is_outgoing": True,
            "border": "#b84a39",
            "hdr_bg": "#4a2320",
            "hdr_fg": "#ffd2c7",
            "tag": "ตัวเดิม (เปลี่ยนออก · มีกล้อง)",
            "tag_bg": "#b84a39",
            "id": outgoing["character_id"],
            "title": f"{outgoing['catalog_label']} | style={outgoing['style']}",
            "shirt": outgoing["shirt_hex"],
            "pants": outgoing["pants_hex"],
            "cr": outgoing["yellow_tape_contrast_ratio"],
            "sleeve": outgoing["sleeve"],
            "checks": [
                ("กล้องคล้องคอ", "มีกล้อง (FAIL)", "#b84a39"),
                ("แขนเสื้อ / กระดุม", "แขนกุด / ไม่มี", "#b84a39"),
                ("หน้าอกโล่งสำหรับบัตร", "สายกล้องบังอก", "#b84a39"),
                ("คงคำว่า 'เสื้อฟ้า' V4", "ตรง (ฟ้าอมเขียว)", "#2f7a5b"),
                ("ชน Cast ใน S01", "ตัวเดิม G03", "#5a6b70"),
                ("Rig R02 / 78 ท่า", "ผ่านครบ 100%", "#2f7a5b"),
            ],
            "pros": [
                "สีฟ้าอมเขียว (#11918e) ตัดกับเทปเหลืองพอใช้ (CR 2.41:1)",
                "ผ่านการทดสอบ P9 Rig R02 และ 78 ท่ามาตรฐานแล้ว",
            ],
            "cons": [
                "มีกล้องถ่ายรูปห้อยกลางอก + สายสะพายกล้อง ดูเหมือนนักท่องเที่ยวมากกว่าผู้โดยสาร BTS ประจำวัน",
                "แขนกุด (sleeve=0) และไม่มีกระดุมหน้า ขัดกับ S45 (จีบผ้ารั้งสายบัตร / คลิปกระทบกระดุม)",
                "ต้องปรับพร็อพและเสียง F2940 ใช้ตัวล็อกสายแทนกระดุม",
            ],
        }
    ]

    palette = [
        ("#c88a1e", "#163b36", "#fff1c7", "#c88a1e"),  # Rank 1: Gold / Deep Teal
        ("#2c6b8e", "#183344", "#d6f0ff", "#2c6b8e"),  # Rank 2: Steel Blue
        ("#8c3b4a", "#3d1e29", "#ffdce2", "#8c3b4a"),  # Rank 3: Crimson
    ]

    for idx, c in enumerate(candidates):
        border, hdr_bg, hdr_fg, tag_bg = palette[idx]
        ev = c["criteria_evaluation"]
        status_color = {"PASS": "#22744f", "WARN": "#b87414", "FAIL": "#b84a39"}
        checks = [
            ("ไม่มีกล้องคล้องคอ", "ผ่าน (ไม่มีกล้อง)", status_color[ev["no_neck_camera"]]),
            (
                "แขนเสื้อ / กระดุมหน้า",
                f"แขนสั้น / {'มีกระดุมจริง' if c['visual_details']['front_buttons'] else 'ไม่มีกระดุม'}",
                "#22744f" if c["visual_details"]["front_buttons"] else "#b87414",
            ),
            (
                "หน้าอกโล่งสำหรับสายบัตร",
                "โล่ง 100% (ไม่มีสาย)" if not c["visual_details"]["chest_strap_or_bag"] else (
                    "มีสายกระเป๋า+บัตรเดิม" if c["visual_details"].get("baked_in_lanyard") else "มีสายสะพายกระเป๋า"
                ),
                status_color[ev["no_distracting_chest_accessories"]],
            ),
            (
                "คงคำว่า 'เสื้อฟ้า' V4",
                "คงคำเดิม 100%" if c["outfit_id"] == "W05" else f"แก้สีเป็น {'ครีม' if c['outfit_id']=='01' else 'แดง'}",
                "#22744f" if c["outfit_id"] == "W05" else "#b87414",
            ),
            (
                "สถานะ Cast ทั้ง S01",
                "ชน YUM (EP025-30)" if c["outfit_id"] == "W05" else (
                    "ชุดชน WORK (EP003)" if c["outfit_id"] == "01" else "ว่าง 100% ทั้ง 30 ตอน"
                ),
                "#22744f" if c["outfit_id"] == "W18" else "#b87414",
            ),
            (
                "Rig R02 / 78 ท่า / Z",
                f"ผ่านครบ | {'มี Z01' if c['rig_verification']['has_premade_z_head'] else 'ไม่มีหัว Z'}",
                "#22744f",
            ),
        ]
        cards.append(
            {
                "is_outgoing": False,
                "border": border,
                "hdr_bg": hdr_bg,
                "hdr_fg": hdr_fg,
                "tag": c["tag"],
                "tag_bg": tag_bg,
                "id": c["character_id"],
                "title": f"{c['catalog_label']} | style={c['style']}",
                "shirt": c["shirt_hex"],
                "pants": c["pants_hex"],
                "cr": c["yellow_tape_contrast_ratio"],
                "sleeve": c["sleeve"],
                "checks": checks,
                "pros": c["pros"],
                "cons": c["limitations"],
                "alt_note": (
                    "หัวผู้หญิงอื่นในกลุ่ม W01-05: T01 (ผมบลอนด์) | T05 เหมาะกับบริบทไทยที่สุด"
                    if c["outfit_id"] == "W05"
                    else (
                        "หัวผู้หญิงอื่นในกลุ่มชุด 01: C04 (ผมประบ่า), C05 (หางม้า)"
                        if c["outfit_id"] == "01"
                        else "คงหน้าเดิม G03 (T16) ไม่มีดอกไม้ | หรือสลับหัว T18 (มีดอกไม้ทัดหู)"
                    )
                ),
            }
        )

    for i, card in enumerate(cards):
        x0 = margin_x + i * (col_w + gap_x)
        y0 = top_y
        # Card container
        draw.rounded_rectangle([x0, y0, x0 + col_w, y0 + card_h], radius=14, fill="#ffffff", outline=card["border"], width=4 if i == 1 else 2)
        # Header block
        draw.rounded_rectangle([x0 + 2, y0 + 2, x0 + col_w - 2, y0 + 114], radius=12, fill=card["hdr_bg"])
        draw.rectangle([x0 + 2, y0 + 92, x0 + col_w - 2, y0 + 114], fill=card["hdr_bg"])
        draw_badge(draw, x0 + 16, y0 + 14, card["tag"], card["tag_bg"], "#ffffff", f_badge, pad_x=10, pad_y=4)
        draw.text((x0 + 16, y0 + 48), safe_text(card["id"]), fill="#ffffff", font=f_col_id)
        draw.text((x0 + 16, y0 + 84), safe_text(card["title"]), fill=card["hdr_fg"], font=f_col_sub)

        # P9 3-view strip (0, 135, 180 deg)
        vy = y0 + 124
        vh = 372
        draw.rectangle([x0 + 12, vy, x0 + col_w - 12, vy + vh], fill="#f7f4ea", outline="#d8ddd9", width=1)
        sub_w = (col_w - 24) // 3
        angle_labels = [(0, "0 deg (หน้าตรง)"), (135, "135 deg (S45-49)"), (180, "180 deg (S19/S21)")]
        for ai, (ang, albl) in enumerate(angle_labels):
            sx = x0 + 12 + ai * sub_w
            if ai > 0:
                draw.line([(sx, vy), (sx, vy + vh)], fill="#e2e5df", width=1)
            sprite = views[card["id"]][ang]
            # Fit cleanly inside sub_w x (vh - 34)
            target_h = vh - 38
            scale = min((sub_w - 8) / sprite.width, target_h / sprite.height)
            nw, nh = int(sprite.width * scale), int(sprite.height * scale)
            resized = sprite.resize((nw, nh), Image.Resampling.LANCZOS)
            px = sx + (sub_w - nw) // 2
            py = vy + 6 + (target_h - nh)
            img.alpha_composite(resized, (px, py))
            lw = draw.textlength(safe_text(albl), font=f_small)
            draw.text((sx + (sub_w - lw) / 2, vy + vh - 26), safe_text(albl), fill="#32474b", font=f_small)

        # Yellow tape contrast + real prop preview strip
        cy = vy + vh + 12
        ch = 112
        draw.rounded_rectangle([x0 + 12, cy, x0 + col_w - 12, cy + ch], radius=10, fill="#f2f5f4", outline="#cfd7d5", width=1)
        # Shirt swatch + yellow tape bar + real prop thumbnail
        sw_x, sw_y, sw_w, sw_h = x0 + 22, cy + 12, 236, 88
        draw.rounded_rectangle([sw_x, sw_y, sw_x + sw_w, sw_y + sw_h], radius=8, fill=card["shirt"], outline="#1f2c30", width=2)
        # Draw yellow tape swatch + prop card preview on actual shirt color
        draw.rectangle([sw_x + 14, sw_y + 16, sw_x + 122, sw_y + 38], fill="#F2C92E", outline="#1a1a1a", width=1)
        draw.text((sw_x + 18, sw_y + 17), safe_text("เทป #F2C92E"), fill="#181818", font=f_small)
        draw.text((sw_x + 14, sw_y + 46), safe_text(f"เสื้อ {card['shirt']}"), fill="#ffffff" if card["cr"] >= 2.2 else "#182428", font=f_small)
        draw.text((sw_x + 14, sw_y + 64), safe_text(f"CR เทป = {card['cr']:.2f}:1"), fill="#ffe98a" if card["cr"] >= 2.2 else "#8f2d1b", font=f_badge)

        if prop_img is not None:
            pw, ph = 52, 74
            p_thumb = prop_img.resize((pw, ph), Image.Resampling.LANCZOS)
            img.alpha_composite(p_thumb, (sw_x + sw_w - pw - 14, sw_y + 7))

        # Contrast verdict text next to swatch
        tx = sw_x + sw_w + 14
        cr = card["cr"]
        cr_verdict = "ตัดสีชัดมาก" if cr >= 3.0 else ("ตัดสีปานกลาง" if cr >= 2.2 else "ตัดสีต่ำ (กลืนง่าย)")
        cr_col = "#1d6e4a" if cr >= 3.0 else ("#9c6b12" if cr >= 2.2 else "#b84a39")
        draw.text((tx, cy + 14), safe_text("ทดสอบเทปเหลืองบนสีเสื้อ"), fill="#1e3136", font=f_sec)
        draw.text((tx, cy + 40), safe_text(f"Contrast: {cr:.2f}:1 ({cr_verdict})"), fill=cr_col, font=f_badge)
        draw.text((tx, cy + 66), safe_text(f"กางเกง/กระโปรง: {card['pants']}"), fill="#42585e", font=f_small)
        draw.text((tx, cy + 86), safe_text(f"Profile: R02 | sleeve={card['sleeve']}"), fill="#42585e", font=f_small)

        # 6-row Criteria Checklist Table
        ty = cy + ch + 14
        row_h = 34
        for ri, (k, val, vcol) in enumerate(card["checks"]):
            ry = ty + ri * row_h
            bg = "#f8faf9" if ri % 2 == 0 else "#eef3f2"
            draw.rectangle([x0 + 12, ry, x0 + col_w - 12, ry + row_h - 2], fill=bg)
            draw.text((x0 + 20, ry + 7), safe_text(k), fill="#263b40", font=f_small)
            vw = draw.textlength(safe_text(val), font=f_badge)
            draw.text((x0 + col_w - 20 - vw, ry + 7), safe_text(val), fill=vcol, font=f_badge)

        # Pros section
        py_cur = ty + len(card["checks"]) * row_h + 14
        draw.text((x0 + 16, py_cur), safe_text("ข้อดี / จุดเด่น"), fill="#1c6644", font=f_sec)
        py_cur += 26
        max_tw = col_w - 60
        for item in card["pros"]:
            lines = wrap_thai(draw, item, f_body, max_tw)
            for li, ln in enumerate(lines):
                prefix = "+ " if li == 0 else "  "
                draw.text((x0 + 16, py_cur), safe_text(prefix + ln), fill="#1b302a", font=f_body)
                py_cur += 20
            py_cur += 3

        # Cons section
        py_cur = max(py_cur + 14, y0 + 1138)
        draw.line([(x0 + 16, py_cur - 8), (x0 + col_w - 16, py_cur - 8)], fill="#d8e0de", width=1)
        draw.text((x0 + 16, py_cur), safe_text("ข้อจำกัด / ประเด็นที่ต้องตัดสินใจ"), fill="#a33c2a", font=f_sec)
        py_cur += 26
        for item in card["cons"]:
            lines = wrap_thai(draw, item, f_body, max_tw)
            for li, ln in enumerate(lines):
                prefix = "! " if li == 0 else "  "
                draw.text((x0 + 16, py_cur), safe_text(prefix + ln), fill="#4a2620", font=f_body)
                py_cur += 20
            py_cur += 3

        # Alternate head note at bottom of candidate card
        if not card["is_outgoing"] and card.get("alt_note"):
            ny = y0 + card_h - 46
            draw.rounded_rectangle([x0 + 12, ny, x0 + col_w - 12, y0 + card_h - 10], radius=8, fill="#eef3f2")
            draw.text((x0 + 18, ny + 8), safe_text(card["alt_note"]), fill="#344c52", font=f_small)

    # Footer: Excluded R02/R03 catalog summary
    fy = top_y + card_h + 18
    fh = H - fy - 18
    draw.rounded_rectangle([margin_x, fy, W - margin_x, fy + fh], radius=12, fill="#193238", outline="#2e545c", width=2)
    draw.text((margin_x + 20, fy + 12), safe_text("สรุปคลัง R02/R03 เดิมที่ตรวจครบแล้วแต่คัดออก (ตรวจครบ 50 ชุดใน creative/pose_rig/outfits.json ไม่สร้างตัวใหม่):"), fill="#ffd27d", font=f_sec)
    excl_line1 = (
        "- 27/27B, 27/C05 (คุณแม่เชิ้ตเขียวลายดอก): ลุคชุดอยู่บ้าน/คุณแม่ ลายดอกทองอาจกวนเทปเหลือง และชุดซ้ำกับ HOME 27/27A ใน EP003  |  "
        "- W11/T11 (เสื้อกล้ามครีม+กางเกงแดง): แขนกุด+แว่นคาดผม+สายสะพาย ดูเหมือนนักท่องเที่ยว (CR 1.19:1)  |  "
        "- W07/T07 (เอี๊ยมยีนส์ขาสั้น): หมวกแก๊ปเปิดหัว+เอี๊ยม ดูลำลอง/ท่องเที่ยว"
    )
    excl_line2 = (
        "- 14/14A (นักศึกษาหญิง): ชุดนักศึกษา+กระเป๋าเหลืองชนสีเบาะแส และชุด 14 ถูกใช้แล้ว (MATE/NEW)  |  "
        "- W01, W10, W14, 29 (โทนเหลือง): สีเสื้อกลืนเทปเหลือง (W01 มีกล้องด้วย)  |  "
        "- W20 (เสื้อคลุมรีสอร์ต): ลุคท่องเที่ยว  |  - 06, 08, 10, 12, 17, 19, 25: ชุดอาชีพ/นักเรียน/ผู้สูงวัยเฉพาะทาง"
    )
    draw.text((margin_x + 20, fy + 44), safe_text(excl_line1), fill="#d7ebe6", font=f_body)
    draw.text((margin_x + 20, fy + 74), safe_text(excl_line2), fill="#d7ebe6", font=f_body)
    draw.text(
        (margin_x + 20, fy + 106),
        safe_text("หมายเหตุขอบเขต 02 อาร์ต: ยังไม่เปลี่ยนตัวละครในฉากจริง ไม่แก้ไฟล์ทีมอื่น/Engine/Pose Rig เดิม | รอเจมส์เลือกตัวละครและ 00 ต้น แจ้งยืนยันก่อนดำเนินการขั้นต่อไป"),
        fill="#9bdacc",
        font=f_small,
    )

    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT_PNG, "PNG", optimize=True)
    print(f"Wrote {OUT_PNG} ({W}x{H})")


if __name__ == "__main__":
    main()
