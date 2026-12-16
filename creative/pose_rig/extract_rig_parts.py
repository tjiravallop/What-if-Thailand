"""Extract high-fidelity textured body-part sprites directly from
creative/phase_05/cast_f3/lineup-a.png for the 3 preview Character Sheet actors (01, 02, 05).

V3 upgrades:
- True contour-hugging F3 cyan rim light baked strictly onto the exterior back (-X) silhouette
  of near parts (never floating straight bars!).
- Faithful 1:1 Idle silhouette volume for torsos, sleeves, and trousers.
- Crisp natural trouser cuff hems draping cleanly OVER side-profile shoes/boots (02, 05)
  and cleanly above the real painted bare ankle on 01's loafer.
- Seamless borderless joint caps at knees, elbows, and hips.
"""
import json
import pathlib
from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent
CAST = ROOT.parent / 'phase_05' / 'cast_f3'

INK = (20, 17, 20, 255)
RIM = (18, 198, 202, 255)


def remove_cyan_rim(img: Image.Image) -> Image.Image:
    """Strip exterior bright cyan rim glow pixels (preserving teal clothes via chroma/hue test)."""
    out = img.copy()
    px = out.load()
    w, h = out.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            if r < 68 and g > 125 and b > 135 and (g - r) > 80:
                px[x, y] = (0, 0, 0, 0)
    return out


def darken_far(img: Image.Image, factor: float = 0.74, cool: tuple = (0.96, 0.98, 1.04)) -> Image.Image:
    """Create a depth-separated far-side sprite preserving crisp ink and paper grain."""
    out = img.copy()
    px = out.load()
    w, h = out.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            if r < 38 and g < 38 and b < 42:
                continue
            nr = max(0, min(255, int(r * factor * cool[0])))
            ng = max(0, min(255, int(g * factor * cool[1])))
            nb = max(0, min(255, int(b * factor * cool[2])))
            px[x, y] = (nr, ng, nb, a)
    return out


def add_ink_outline(img: Image.Image, radius: int = 2, skip_top_px: int = 0, skip_bottom_px: int = 0) -> Image.Image:
    """Add crisp hand-drawn dark ink contour around opaque regions, keeping borderless joint caps clean."""
    w, h = img.size
    alpha = img.split()[3]
    dilated = alpha.filter(ImageFilter.MaxFilter(radius * 2 + 1))
    if skip_top_px > 0 or skip_bottom_px > 0:
        d_draw = ImageDraw.Draw(dilated)
        if skip_top_px > 0:
            d_draw.rectangle((0, 0, w, skip_top_px), fill=0)
        if skip_bottom_px > 0:
            d_draw.rectangle((0, h - skip_bottom_px, w, h), fill=0)
    outline = Image.new('RGBA', (w, h), INK)
    outline.putalpha(dilated.point(lambda a: 255 if a > 100 else 0))
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    out.alpha_composite(outline)
    out.alpha_composite(img)
    return out


def add_contour_rim(img: Image.Image, dx: int = -5, skip_top_px: int = 0, skip_bottom_px: int = 0) -> Image.Image:
    """Bake a crisp F3 cyan rim strictly conforming to the back (-X) silhouette of a sprite,
    clipped out of top/bottom joint caps so it never pokes across bends."""
    w, h = img.size
    alpha = img.split()[3]
    rim_alpha = alpha.point(lambda a: 255 if a > 140 else 0)
    if skip_top_px > 0 or skip_bottom_px > 0:
        rd = ImageDraw.Draw(rim_alpha)
        if skip_top_px > 0:
            rd.rectangle((0, 0, w, skip_top_px), fill=0)
        if skip_bottom_px > 0:
            rd.rectangle((0, h - skip_bottom_px, w, h), fill=0)
    rim_layer = Image.new('RGBA', (w, h), RIM)
    rim_layer.putalpha(rim_alpha)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    out.alpha_composite(rim_layer, (dx, 0))
    out.alpha_composite(img, (0, 0))
    return out


def make_seamless_tile(src: Image.Image, box: tuple) -> Image.Image:
    """Extract a clean fabric/skin texture patch and mirror-tile it 2x2."""
    t = src.crop(box).convert('RGBA')
    w, h = t.size
    out = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    out.paste(t, (0, 0))
    out.paste(t.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (w, 0))
    out.paste(t.transpose(Image.Transpose.FLIP_TOP_BOTTOM), (0, h))
    out.paste(t.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transpose(Image.Transpose.FLIP_TOP_BOTTOM), (w, h))
    return out


def fill_poly_with_texture(canvas: Image.Image, poly: list, tile: Image.Image, offset=(0, 0)):
    mask = Image.new('L', canvas.size, 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    tw, th = tile.size
    tiled = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    ox, oy = offset
    for y in range((oy % th) - th, canvas.height, th):
        for x in range((ox % tw) - tw, canvas.width, tw):
            tiled.paste(tile, (x, y))
    canvas.paste(tiled, (0, 0), mask)


def build_textured_forearm(
    skin_tile: Image.Image,
    out_w: int,
    out_h: int,
    top_r: float,
    bot_r: float,
    watch_crop: Image.Image = None,
    watch_y_ratio: float = 0.78,
    pad: int = 10,
):
    cw = out_w + pad * 2
    ch = out_h + pad * 2
    cx = cw / 2.0
    top_cy = pad + top_r
    bot_cy = pad + out_h - bot_r
    bone_len = bot_cy - top_cy

    mask = Image.new('L', (cw, ch), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((cx - top_r, top_cy - top_r, cx + top_r, top_cy + top_r), fill=255)
    md.polygon([
        (cx - top_r, top_cy), (cx + top_r, top_cy),
        (cx + bot_r, bot_cy), (cx - bot_r, bot_cy),
    ], fill=255)
    md.ellipse((cx - bot_r, bot_cy - bot_r, cx + bot_r, bot_cy + bot_r), fill=255)

    layer = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    fill_poly_with_texture(layer, [(0, 0), (cw, 0), (cw, ch), (0, ch)], skin_tile)

    sh = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.polygon([
        (cx + top_r * 0.25, top_cy + 4),
        (cx + top_r + 2, top_cy),
        (cx + bot_r + 2, bot_cy),
        (cx + bot_r * 0.15, bot_cy),
    ], fill=(162, 72, 24, 130))
    sd.polygon([
        (cx - top_r + 2, top_cy + 12),
        (cx - top_r * 0.35, top_cy + 16),
        (cx - bot_r * 0.35, bot_cy - 18),
        (cx - bot_r + 2, bot_cy - 24),
    ], fill=(255, 214, 130, 80))
    layer = Image.alpha_composite(layer, sh)

    shaped = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    shaped.paste(layer, (0, 0), mask)
    shaped = add_ink_outline(shaped, radius=3, skip_top_px=int(top_cy))

    if watch_crop is not None:
        wy = int(top_cy + bone_len * watch_y_ratio)
        wr_w = int(bot_r * 2.4)
        wr_h = max(12, round(watch_crop.height * (wr_w / watch_crop.width)))
        w_im = watch_crop.resize((wr_w, wr_h), Image.Resampling.LANCZOS)
        shaped.alpha_composite(w_im, (int(cx - wr_w / 2), wy - wr_h // 2))

    return shaped, cx, top_cy, bone_len


def build_limb_from_source(
    src: Image.Image,
    crop_box: tuple,
    angle_deg: float,
    out_w: int,
    out_h: int,
    top_r: float,
    bot_r: float,
    flat_bottom_cuff: bool = False,
    borderless_top: bool = False,
    borderless_bot: bool = False,
    ink_r: int = 3,
    extra_crop_poly=None,
    fallback_tile=None,
    pad: int = 12,
):
    """Extract a real painted limb segment from lineup-a.png, straighten along bone axis,
    sculpt rounded joint caps OR a crisp tailored flat trouser cuff at the bottom."""
    raw = remove_cyan_rim(src.crop(crop_box).convert('RGBA'))
    if extra_crop_poly is not None:
        m = Image.new('L', raw.size, 0)
        ImageDraw.Draw(m).polygon(extra_crop_poly, fill=255)
        tmp = Image.new('RGBA', raw.size, (0, 0, 0, 0))
        tmp.paste(raw, (0, 0), m)
        raw = tmp
    if abs(angle_deg) > 0.05:
        raw = raw.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    bb = raw.getbbox()
    if bb:
        raw = raw.crop(bb)

    cw = out_w + pad * 2
    ch = out_h + pad * 2
    cx = cw / 2.0
    top_cy = pad + top_r
    bot_cy = pad + out_h - (8 if flat_bottom_cuff else bot_r)
    bone_len = bot_cy - top_cy

    mask = Image.new('L', (cw, ch), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((cx - top_r, top_cy - top_r, cx + top_r, top_cy + top_r), fill=255)
    if flat_bottom_cuff:
        # Tailored trouser leg with natural slight calf taper down to a crisp flat/slightly curved cuff hem
        mid_y = top_cy + bone_len * 0.34
        calf_back = top_r * 1.05
        md.polygon([
            (cx - top_r, top_cy),
            (cx + top_r, top_cy),
            (cx + top_r * 0.94, mid_y),
            (cx + bot_r, bot_cy + 4),
            (cx - bot_r, bot_cy + 6),
            (cx - calf_back, mid_y),
        ], fill=255)
    else:
        md.polygon([
            (cx - top_r, top_cy), (cx + top_r, top_cy),
            (cx + bot_r, bot_cy), (cx - bot_r, bot_cy),
        ], fill=255)
        md.ellipse((cx - bot_r, bot_cy - bot_r, cx + bot_r, bot_cy + bot_r), fill=255)

    stretched = raw.resize((out_w + 8, out_h + 8), Image.Resampling.LANCZOS)
    layer = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    if fallback_tile is not None:
        fill_poly_with_texture(layer, [(0, 0), (cw, 0), (cw, ch), (0, ch)], fallback_tile)
    layer.alpha_composite(stretched, (pad - 4, pad - 4))

    shaped = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    shaped.paste(layer, (0, 0), mask)

    skip_top = int(top_cy) if borderless_top else 0
    skip_bot = int(ch - bot_cy) if borderless_bot else 0
    shaped = add_ink_outline(shaped, radius=ink_r, skip_top_px=skip_top, skip_bottom_px=skip_bot)

    return shaped, cx, top_cy, bone_len


def extract_shoe_sprite(src: Image.Image, crop_box: tuple, mask_poly=None, target_w: int = 156):
    raw = remove_cyan_rim(src.crop(crop_box).convert('RGBA'))
    if mask_poly is not None:
        m = Image.new('L', raw.size, 0)
        ImageDraw.Draw(m).polygon(mask_poly, fill=255)
        tmp = Image.new('RGBA', raw.size, (0, 0, 0, 0))
        tmp.paste(raw, (0, 0), m)
        raw = tmp
    bb = raw.getbbox()
    if bb:
        raw = raw.crop(bb)
    k = target_w / raw.width
    nh = max(1, round(raw.height * k))
    im = raw.resize((target_w, nh), Image.Resampling.LANCZOS)
    rig_scale = 63.0 / target_w
    ankle_x = 18.0 / rig_scale
    ankle_y = nh - (19.0 / rig_scale)
    return im, ankle_x, ankle_y, rig_scale


def extract_01_parts(lineup: Image.Image):
    """01 Office Worker: fuller faithful Idle blouse + high-waist pleated trousers + loafer + contour cyan rim."""
    parts = {}
    teal_tile = make_seamless_tile(lineup, (166, 480, 190, 518))
    cream_tile = make_seamless_tile(lineup, (132, 232, 162, 268))
    skin_tile = make_seamless_tile(lineup, (70, 395, 88, 445))

    # 1) TORSO (padded 10px left for true contour cyan rim! Trim neck stump above collar y=194)
    tx0, ty0, tx1, ty1 = 92, 184, 240, 482
    torso = remove_cyan_rim(lineup.crop((tx0, ty0, tx1, ty1)))
    t_poly = [
        (134 - tx0, 191 - ty0), (156 - tx0, 199 - ty0), (195 - tx0, 199 - ty0), (218 - tx0, 230 - ty0),
        (232 - tx0, 285 - ty0), (224 - tx0, 345 - ty0), (223 - tx0, 390 - ty0),
        (225 - tx0, 444 - ty0), (206 - tx0, 474 - ty0), (138 - tx0, 474 - ty0),
        (114 - tx0, 446 - ty0), (118 - tx0, 368 - ty0), (116 - tx0, 280 - ty0),
        (120 - tx0, 212 - ty0),
    ]
    tmask = Image.new('L', torso.size, 0)
    ImageDraw.Draw(tmask).polygon(t_poly, fill=255)
    clean_torso = Image.new('RGBA', torso.size, (0, 0, 0, 0))
    clean_torso.paste(torso, (0, 0), tmask)
    waist_fill = lineup.crop((168, 388, 222, 474)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    folder_mask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(folder_mask).polygon([
        (113 - tx0, 382 - ty0), (168 - tx0, 382 - ty0), (165 - tx0, 474 - ty0),
        (136 - tx0, 474 - ty0), (113 - tx0, 446 - ty0),
    ], fill=255)
    tmp_fill = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    tmp_fill.paste(waist_fill, (114 - tx0, 386 - ty0))
    clean_torso.paste(tmp_fill, (0, 0), folder_mask)
    belt_patch = lineup.crop((168, 364, 214, 392))
    belt_mask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(belt_mask).polygon([
        (116 - tx0, 368 - ty0), (168 - tx0, 366 - ty0), (168 - tx0, 390 - ty0), (114 - tx0, 390 - ty0),
    ], fill=255)
    tmp_belt = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    tmp_belt.paste(belt_patch, (120 - tx0, 366 - ty0))
    clean_torso.paste(tmp_belt, (0, 0), belt_mask)
    clean_torso = add_ink_outline(clean_torso, radius=2, skip_bottom_px=26)
    clean_torso = add_contour_rim(clean_torso, dx=-6, skip_top_px=18, skip_bottom_px=34)
    parts['torso'] = (clean_torso, {
        'hipX': round(170 - tx0, 2), 'hipY': round(452 - ty0, 2),
        'scaleX': 0.625, 'scaleY': 0.625,
    })

    # 2) PELVIS BRIDGE (smooth textured teal capsule sized for faithful hip fullness)
    pelv = Image.new('RGBA', (104, 86), (0, 0, 0, 0))
    fill_poly_with_texture(pelv, [(0, 0), (104, 0), (104, 86), (0, 86)], teal_tile)
    pm = Image.new('L', pelv.size, 0)
    ImageDraw.Draw(pm).ellipse((8, 8, 96, 78), fill=255)
    pelv_s = Image.new('RGBA', pelv.size, (0, 0, 0, 0))
    pelv_s.paste(pelv, (0, 0), pm)
    pelv_s = add_ink_outline(pelv_s, radius=3)
    parts['pelvis'] = (pelv_s, {'cx': 52, 'cy': 43, 'scale': 0.66})

    # 3) UPPER ARM SLEEVE (01 fuller puffed rolled cream blouse sleeve with contour cyan rim!)
    sl_poly = [(36, 2), (76, 4), (74, 146), (62, 168), (8, 168), (0, 134), (14, 52)]
    up_base, ux, uy, ulen = build_limb_from_source(
        lineup, (50, 206, 126, 378), angle_deg=-5,
        out_w=78, out_h=178, top_r=28, bot_r=28,
        borderless_top=False, borderless_bot=False, ink_r=3,
        extra_crop_poly=sl_poly, fallback_tile=cream_tile, pad=12,
    )
    up_near = add_contour_rim(up_base, dx=-5, skip_top_px=12, skip_bottom_px=12)
    parts['upper_near'] = (up_near, {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.61})
    parts['upper_far'] = (darken_far(up_base, 0.75), {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.61})

    # 4) FOREARM + REAL WRISTWATCH
    watch_01 = remove_cyan_rim(lineup.crop((232, 480, 264, 504)))
    fore_near, fx, fy, flen = build_textured_forearm(
        skin_tile, out_w=40, out_h=154, top_r=17, bot_r=11.5, watch_crop=watch_01, watch_y_ratio=0.77,
    )
    fore_far_base, ffx, ffy, fflen = build_textured_forearm(
        skin_tile, out_w=40, out_h=154, top_r=17, bot_r=11.5, watch_crop=None,
    )
    parts['fore_near'] = (fore_near, {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.54})
    parts['fore_far'] = (darken_far(fore_far_base, 0.77), {'px': round(ffx, 2), 'py': round(ffy, 2), 'len': round(fflen, 2), 'wScale': 0.54})

    # 5) THIGH (fuller tailored teal trousers with contour back rim!)
    th_base, thx, thy, thlen = build_limb_from_source(
        lineup, (156, 462, 224, 695), angle_deg=-3.5,
        out_w=86, out_h=244, top_r=38, bot_r=30,
        borderless_top=True, borderless_bot=False, ink_r=3,
        fallback_tile=teal_tile, pad=12,
    )
    th_near = add_contour_rim(th_base, dx=-5, skip_top_px=34, skip_bottom_px=28)
    parts['thigh_near'] = (th_near, {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.62})
    parts['thigh_far'] = (darken_far(th_base, 0.72), {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.62})

    # 6) SHIN: Crisp tailored cropped trouser cuff ending cleanly OVER the real painted ankle of 01_shoe!
    sh_base, shx, shy, shlen = build_limb_from_source(
        lineup, (144, 688, 208, 918), angle_deg=-4.5,
        out_w=72, out_h=216, top_r=30, bot_r=24,
        flat_bottom_cuff=True, borderless_top=True, borderless_bot=False, ink_r=3,
        fallback_tile=teal_tile, pad=12,
    )
    # No back rim on shin (matches draw.js rim grammar so folded knees in squat/chair stay spotless!)
    parts['shin_near'] = (sh_base, {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 12, 2), 'wScale': 0.61})
    parts['shin_far'] = (darken_far(sh_base, 0.74), {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 12, 2), 'wScale': 0.61})

    # 7) SIDE-PROFILE SHOE + REAL PAINTED ANKLE (drawn BEHIND shin so cropped cuff overlaps naturally!)
    shoe_near, sx, sy, sscale = extract_shoe_sprite(lineup, (150, 910, 270, 1002), target_w=154)
    parts['shoe_near'] = (shoe_near, {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})
    parts['shoe_far'] = (darken_far(shoe_near, 0.72), {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})

    return parts


def extract_02_parts(lineup: Image.Image):
    """02 Commuter: faithful fuller polo silhouette + relaxed pleated chinos + crisp cuff over sneakers."""
    parts = {}
    shirt_tile = make_seamless_tile(lineup, (434, 240, 466, 278))
    khaki_tile = make_seamless_tile(lineup, (452, 476, 474, 498))
    skin_tile = make_seamless_tile(lineup, (342, 336, 368, 364))

    # 1) TORSO (padded 10px left for contour rim)
    tx0, ty0, tx1, ty1 = 378, 152, 528, 474
    torso = remove_cyan_rim(lineup.crop((tx0, ty0, tx1, ty1)))
    t_poly = [
        (416 - tx0, 154 - ty0), (478 - tx0, 162 - ty0), (510 - tx0, 206 - ty0),
        (522 - tx0, 278 - ty0), (512 - tx0, 384 - ty0), (518 - tx0, 446 - ty0),
        (492 - tx0, 472 - ty0), (410 - tx0, 472 - ty0), (392 - tx0, 446 - ty0),
        (396 - tx0, 390 - ty0), (398 - tx0, 300 - ty0), (396 - tx0, 198 - ty0),
    ]
    tmask = Image.new('L', torso.size, 0)
    ImageDraw.Draw(tmask).polygon(t_poly, fill=255)
    clean_torso = Image.new('RGBA', torso.size, (0, 0, 0, 0))
    clean_torso.paste(torso, (0, 0), tmask)
    armhole_mask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(armhole_mask).polygon([
        (394 - tx0, 278 - ty0), (416 - tx0, 278 - ty0), (416 - tx0, 394 - ty0), (394 - tx0, 394 - ty0),
    ], fill=255)
    tmp_s = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    fill_poly_with_texture(tmp_s, [(0, 0), (tmp_s.width, 0), (tmp_s.width, tmp_s.height), (0, tmp_s.height)], shirt_tile)
    clean_torso.paste(tmp_s, (0, 0), armhole_mask)
    pocket_fill = lineup.crop((444, 412, 496, 472)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    pmask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(pmask).polygon([
        (392 - tx0, 416 - ty0), (434 - tx0, 414 - ty0), (428 - tx0, 472 - ty0), (394 - tx0, 472 - ty0),
    ], fill=255)
    tmp_p = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    tmp_p.paste(pocket_fill, (392 - tx0, 414 - ty0))
    clean_torso.paste(tmp_p, (0, 0), pmask)
    clean_torso = add_ink_outline(clean_torso, radius=2, skip_bottom_px=26)
    clean_torso = add_contour_rim(clean_torso, dx=-6, skip_top_px=18, skip_bottom_px=34)
    parts['torso'] = (clean_torso, {
        'hipX': round(456 - tx0, 2), 'hipY': round(450 - ty0, 2),
        'scaleX': 0.625, 'scaleY': 0.575,
    })

    # 2) PELVIS BRIDGE
    pelv = Image.new('RGBA', (112, 90), (0, 0, 0, 0))
    fill_poly_with_texture(pelv, [(0, 0), (112, 0), (112, 90), (0, 90)], khaki_tile)
    pm = Image.new('L', pelv.size, 0)
    ImageDraw.Draw(pm).ellipse((8, 8, 104, 82), fill=255)
    pelv_s = Image.new('RGBA', pelv.size, (0, 0, 0, 0))
    pelv_s.paste(pelv, (0, 0), pm)
    pelv_s = add_ink_outline(pelv_s, radius=3)
    parts['pelvis'] = (pelv_s, {'cx': 56, 'cy': 45, 'scale': 0.68})

    # 3) UPPER ARM: fuller short sleeve + bare bicep + contour rim (seated slightly lower on shoulder socket)
    sleeve_crop = remove_cyan_rim(lineup.crop((326, 188, 412, 326)))
    uw, uh = 104, 192
    up_base = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    bicep = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    fill_poly_with_texture(bicep, [(0, 0), (uw, 0), (uw, uh), (0, uh)], skin_tile)
    bm = Image.new('L', (uw, uh), 0)
    bd = ImageDraw.Draw(bm)
    bd.polygon([(30, 88), (76, 88), (73, 162), (33, 162)], fill=255)
    bd.ellipse((33, 142, 73, 182), fill=255)
    bicep_clean = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    bicep_clean.paste(bicep, (0, 0), bm)
    sh_ov = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    ImageDraw.Draw(sh_ov).polygon([(58, 94), (75, 94), (72, 164), (56, 154)], fill=(158, 68, 24, 125))
    bicep_clean = Image.alpha_composite(bicep_clean, sh_ov)
    bicep_clean.putalpha(bm)
    bicep_clean = add_ink_outline(bicep_clean, radius=3, skip_top_px=96)
    up_base.alpha_composite(bicep_clean)
    sl_resized = sleeve_crop.resize((86, 124), Image.Resampling.LANCZOS)
    sm = Image.new('L', (uw, uh), 0)
    sd = ImageDraw.Draw(sm)
    sd.ellipse((14, 8, 90, 74), fill=255)
    sd.polygon([(14, 38), (90, 38), (88, 122), (16, 122)], fill=255)
    sl_layer = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    sl_layer.paste(sl_resized, (9, 6))
    sl_clean = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    sl_clean.paste(sl_layer, (0, 0), sm)
    sl_clean = add_ink_outline(sl_clean, radius=3)
    up_base.alpha_composite(sl_clean)
    up_near = add_contour_rim(up_base, dx=-5, skip_top_px=14, skip_bottom_px=24)
    parts['upper_near'] = (up_near, {'px': 52.0, 'py': 28.0, 'len': 134.0, 'wScale': 0.62})
    parts['upper_far'] = (darken_far(up_base, 0.76), {'px': 52.0, 'py': 28.0, 'len': 134.0, 'wScale': 0.62})

    # 4) FOREARM + REAL WRISTWATCH
    watch_02 = remove_cyan_rim(lineup.crop((516, 496, 554, 526)))
    fore_near, fx, fy, flen = build_textured_forearm(
        skin_tile, out_w=48, out_h=160, top_r=20, bot_r=13.5, watch_crop=watch_02, watch_y_ratio=0.77,
    )
    fore_far_base, ffx, ffy, fflen = build_textured_forearm(
        skin_tile, out_w=48, out_h=160, top_r=20, bot_r=13.5, watch_crop=None,
    )
    parts['fore_near'] = (fore_near, {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.56})
    parts['fore_far'] = (darken_far(fore_far_base, 0.78), {'px': round(ffx, 2), 'py': round(ffy, 2), 'len': round(fflen, 2), 'wScale': 0.56})

    # 5) THIGH (fuller relaxed pleated khaki chinos + contour back rim)
    th_base, thx, thy, thlen = build_limb_from_source(
        lineup, (420, 455, 525, 705), angle_deg=-5,
        out_w=96, out_h=246, top_r=42, bot_r=33,
        borderless_top=True, borderless_bot=False, ink_r=3,
        fallback_tile=khaki_tile, pad=12,
    )
    th_near = add_contour_rim(th_base, dx=-5, skip_top_px=38, skip_bottom_px=30)
    parts['thigh_near'] = (th_near, {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.64})
    parts['thigh_far'] = (darken_far(th_base, 0.73), {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.64})

    # 6) SHIN: Crisp tailored flat trouser cuff draping cleanly OVER cream sneaker collar!
    sh_base, shx, shy, shlen = build_limb_from_source(
        lineup, (396, 690, 500, 912), angle_deg=-5.5,
        out_w=86, out_h=240, top_r=33, bot_r=26,
        flat_bottom_cuff=True, borderless_top=True, borderless_bot=False, ink_r=3,
        fallback_tile=khaki_tile, pad=12,
    )
    parts['shin_near'] = (sh_base, {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen - 10, 2), 'wScale': 0.63})
    parts['shin_far'] = (darken_far(sh_base, 0.74), {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen - 10, 2), 'wScale': 0.63})

    # 7) SIDE-PROFILE SNEAKER (drawn BEHIND shin cuff!)
    shoe_near, sx, sy, sscale = extract_shoe_sprite(lineup, (434, 916, 570, 998), target_w=156)
    parts['shoe_near'] = (shoe_near, {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})
    parts['shoe_far'] = (darken_far(shoe_near, 0.74), {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})

    return parts


def extract_05_parts(lineup: Image.Image):
    """05 Security Guard: broad heroic tactical vest + prominent shield sleeve + sturdy trousers draping over combat boots."""
    parts = {}
    navy_tile = make_seamless_tile(lineup, (1362, 545, 1396, 582))
    skin_tile = make_seamless_tile(lineup, (1222, 318, 1250, 346))

    # 1) TORSO (smooth shoulder slope behind collar + faithful broad vest silhouette!)
    tx0, ty0, tx1, ty1 = 1278, 155, 1466, 505
    torso = remove_cyan_rim(lineup.crop((tx0, ty0, tx1, ty1)))
    t_poly = [
        (1324 - tx0, 160 - ty0), (1402 - tx0, 174 - ty0), (1446 - tx0, 214 - ty0),
        (1456 - tx0, 315 - ty0), (1458 - tx0, 456 - ty0), (1444 - tx0, 496 - ty0),
        (1312 - tx0, 496 - ty0), (1292 - tx0, 466 - ty0), (1292 - tx0, 396 - ty0),
        (1306 - tx0, 286 - ty0), (1314 - tx0, 194 - ty0),
    ]
    tmask = Image.new('L', torso.size, 0)
    ImageDraw.Draw(tmask).polygon(t_poly, fill=255)
    clean_torso = Image.new('RGBA', torso.size, (0, 0, 0, 0))
    clean_torso.paste(torso, (0, 0), tmask)
    clean_torso = add_ink_outline(clean_torso, radius=2, skip_bottom_px=26)
    clean_torso = add_contour_rim(clean_torso, dx=-6, skip_top_px=24, skip_bottom_px=34)
    parts['torso'] = (clean_torso, {
        'hipX': round(1374 - tx0, 2), 'hipY': round(482 - ty0, 2),
        'scaleX': 0.615, 'scaleY': 0.545,
    })

    # 2) PELVIS BRIDGE
    pelv = Image.new('RGBA', (118, 94), (0, 0, 0, 0))
    fill_poly_with_texture(pelv, [(0, 0), (118, 0), (118, 94), (0, 94)], navy_tile)
    pm = Image.new('L', pelv.size, 0)
    ImageDraw.Draw(pm).ellipse((8, 8, 110, 86), fill=255)
    pelv_s = Image.new('RGBA', pelv.size, (0, 0, 0, 0))
    pelv_s.paste(pelv, (0, 0), pm)
    pelv_s = add_ink_outline(pelv_s, radius=3)
    parts['pelvis'] = (pelv_s, {'cx': 59, 'cy': 47, 'scale': 0.68})

    # 3) UPPER ARM: broad cream uniform sleeve with shield emblem (seated cleanly below shoulder epaulette!)
    sleeve_crop = remove_cyan_rim(lineup.crop((1194, 186, 1304, 340)))
    uw, uh = 110, 196
    up_base = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    bicep = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    fill_poly_with_texture(bicep, [(0, 0), (uw, 0), (uw, uh), (0, uh)], skin_tile)
    bm = Image.new('L', (uw, uh), 0)
    bd = ImageDraw.Draw(bm)
    bd.polygon([(30, 90), (82, 90), (78, 166), (34, 166)], fill=255)
    bd.ellipse((34, 144, 78, 188), fill=255)
    bicep_clean = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    bicep_clean.paste(bicep, (0, 0), bm)
    sh_ov = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    ImageDraw.Draw(sh_ov).polygon([(62, 96), (80, 96), (76, 168), (60, 158)], fill=(150, 64, 22, 130))
    bicep_clean = Image.alpha_composite(bicep_clean, sh_ov)
    bicep_clean.putalpha(bm)
    bicep_clean = add_ink_outline(bicep_clean, radius=3, skip_top_px=98)
    up_base.alpha_composite(bicep_clean)
    sl_resized = sleeve_crop.resize((92, 130), Image.Resampling.LANCZOS)
    sm = Image.new('L', (uw, uh), 0)
    sd = ImageDraw.Draw(sm)
    sd.ellipse((14, 8, 96, 76), fill=255)
    sd.polygon([(14, 40), (96, 40), (94, 126), (16, 126)], fill=255)
    sl_layer = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    sl_layer.paste(sl_resized, (9, 6))
    sl_clean = Image.new('RGBA', (uw, uh), (0, 0, 0, 0))
    sl_clean.paste(sl_layer, (0, 0), sm)
    sl_clean = add_ink_outline(sl_clean, radius=3)
    up_base.alpha_composite(sl_clean)
    up_near = add_contour_rim(up_base, dx=-5, skip_top_px=16, skip_bottom_px=24)
    parts['upper_near'] = (up_near, {'px': 55.0, 'py': 24.0, 'len': 140.0, 'wScale': 0.64})
    parts['upper_far'] = (darken_far(up_base, 0.76), {'px': 55.0, 'py': 24.0, 'len': 140.0, 'wScale': 0.64})

    # 4) FOREARM
    fore_near, fx, fy, flen = build_textured_forearm(
        skin_tile, out_w=54, out_h=166, top_r=22.5, bot_r=14.5, watch_crop=None,
    )
    parts['fore_near'] = (fore_near, {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.58})
    parts['fore_far'] = (darken_far(fore_near, 0.76), {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.58})

    # 5) THIGH (broad uniform trousers + contour back rim)
    th_base, thx, thy, thlen = build_limb_from_source(
        lineup, (1336, 495, 1450, 735), angle_deg=-5,
        out_w=102, out_h=246, top_r=44, bot_r=35,
        borderless_top=True, borderless_bot=False, ink_r=3,
        fallback_tile=navy_tile, pad=12,
    )
    th_near = add_contour_rim(th_base, dx=-5, skip_top_px=40, skip_bottom_px=32)
    parts['thigh_near'] = (th_near, {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.65})
    parts['thigh_far'] = (darken_far(th_base, 0.72), {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.65})

    # 6) SHIN: Crisp flat uniform trouser cuff draping cleanly OVER top of combat boot shaft!
    sh_base, shx, shy, shlen = build_limb_from_source(
        lineup, (1356, 718, 1426, 910), angle_deg=-5,
        out_w=90, out_h=232, top_r=35, bot_r=29,
        flat_bottom_cuff=True, borderless_top=True, borderless_bot=False, ink_r=3,
        fallback_tile=navy_tile, pad=12,
    )
    parts['shin_near'] = (sh_base, {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 6, 2), 'wScale': 0.64})
    parts['shin_far'] = (darken_far(sh_base, 0.72), {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 6, 2), 'wScale': 0.64})

    # 7) SIDE-PROFILE BOOT (drawn BEHIND uniform trouser cuff!)
    shoe_near, sx, sy, sscale = extract_shoe_sprite(lineup, (1338, 905, 1512, 1006), target_w=162)
    parts['shoe_near'] = (shoe_near, {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})
    parts['shoe_far'] = (darken_far(shoe_near, 0.72), {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})

    return parts


def pack_sprites(items, max_width=1440, gap=6):
    ordered = sorted(items, key=lambda it: -it['img'].height)
    x = gap
    y = gap
    row_h = 0
    placed = []
    for it in ordered:
        im = it['img']
        if x + im.width + gap > max_width:
            x = gap
            y += row_h + gap
            row_h = 0
        placed.append((it, x, y))
        x += im.width + gap
        row_h = max(row_h, im.height)
    total_h = y + row_h + gap
    atlas = Image.new('RGBA', (max_width, total_h), (0, 0, 0, 0))
    rects = {}
    for it, px, py in placed:
        atlas.paste(it['img'], (px, py))
        meta = dict(it['meta'])
        meta.update({'x': px, 'y': py, 'w': it['img'].width, 'h': it['img'].height})
        rects[it['key']] = meta
    bb = atlas.getbbox()
    if bb:
        atlas = atlas.crop((0, 0, bb[2] + gap, bb[3] + gap))
    return atlas, rects


def main():
    lineup = Image.open(CAST / 'lineup-a.png').convert('RGBA')
    sprites = []
    extractors = [
        ('01', extract_01_parts),
        ('02', extract_02_parts),
        ('05', extract_05_parts),
    ]
    for cid, fn in extractors:
        parts = fn(lineup)
        for pname, (im, meta) in parts.items():
            sprites.append({'key': f'{cid}_{pname}', 'img': im, 'meta': meta})

    atlas, rects = pack_sprites(sprites, max_width=1440, gap=6)
    out_webp = ROOT / 'cast-bodies.webp'
    out_json = ROOT / 'cast-bodies.json'
    atlas.save(out_webp, format='WEBP', quality=92, method=6)
    out_json.write_text(json.dumps(rects, separators=(',', ':'), sort_keys=True))
    print(f'Saved {out_webp} ({atlas.size}, {out_webp.stat().st_size / 1024:.1f} KB) with {len(rects)} body sprites')


if __name__ == '__main__':
    main()
