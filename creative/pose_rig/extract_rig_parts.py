"""Extract and sculpt high-fidelity articulated body-part sprites directly from
creative/phase_05/cast_f3/lineup-a.png for the 3 preview Character Sheet actors (01, 02, 05).

V5 (P1 Grade-B+ upgrade):
- ZERO baked cyan rims on individual parts (rim light is rendered cleanly as a single
  unbroken exterior silhouette pass in cast-skins.js so cyan never cuts across chests/knees!).
- Exact 1:1 Idle torso-to-head proportions derived from lineup-a.png measurements.
- Surgically cleaned real painted torsos (zero orange pocket-hand scrap on 02, zero back
  sleeve strip or collar spike on 05, zero red-folder notch on 01).
- Pure unobstructed paper/fabric grain swatches (zero dark ink lines inside tiles) combined
  with crisp graphic-novel F3 cel-shading & minimal authentic drape folds (zero zebra stripes!).
- True ball-and-socket shoulder caps, borderless elbow & wrist joins, razor-sharp wristwatches,
  articulated bare ankle on 01 shin, and crisp true side-profile shoes flush on y=0.
"""
import json
import pathlib
from PIL import Image, ImageDraw, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent
CAST = ROOT.parent / 'phase_05' / 'cast_f3'

INK = (20, 17, 22, 255)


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
            if r < 72 and g > 125 and b > 135 and (g - r) > 78:
                px[x, y] = (0, 0, 0, 0)
    return out


def darken_far(img: Image.Image, factor: float = 0.74, cool: tuple = (0.95, 0.98, 1.05)) -> Image.Image:
    """Create a depth-separated far-side sprite preserving crisp dark ink and authentic grain."""
    out = img.copy()
    px = out.load()
    w, h = out.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            if r < 34 and g < 34 and b < 38:
                continue
            nr = max(0, min(255, int(r * factor * cool[0])))
            ng = max(0, min(255, int(g * factor * cool[1])))
            nb = max(0, min(255, int(b * factor * cool[2])))
            px[x, y] = (nr, ng, nb, a)
    return out


def make_seamless_tile(src: Image.Image, box: tuple) -> Image.Image:
    """Extract a verified pure unobstructed fabric/skin swatch and mirror-tile it 2x2."""
    t = src.crop(box).convert('RGBA')
    w, h = t.size
    out = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    out.paste(t, (0, 0))
    out.paste(t.transpose(Image.Transpose.FLIP_LEFT_RIGHT), (w, 0))
    out.paste(t.transpose(Image.Transpose.FLIP_TOP_BOTTOM), (0, h))
    out.paste(t.transpose(Image.Transpose.FLIP_LEFT_RIGHT).transpose(Image.Transpose.FLIP_TOP_BOTTOM), (w, h))
    return out


def make_tinted_grain_tile(base_tile: Image.Image, target_rgb: tuple) -> Image.Image:
    """Transfer the authentic risograph/paper luminance grain from base_tile onto a target RGB tone."""
    px = base_tile.load()
    w, h = base_tile.size
    rs, gs, bs = [], [], []
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > 200:
                rs.append(r); gs.append(g); bs.append(b)
    ar = sum(rs) / max(1, len(rs))
    ag = sum(gs) / max(1, len(gs))
    ab = sum(bs) / max(1, len(bs))
    tr, tg, tb = target_rgb
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    opx = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            lum_d = ((r - ar) * 0.3 + (g - ag) * 0.59 + (b - ab) * 0.11)
            opx[x, y] = (
                max(0, min(255, int(tr + lum_d))),
                max(0, min(255, int(tg + lum_d))),
                max(0, min(255, int(tb + lum_d))),
                a,
            )
    return out


def fill_with_tile(size: tuple, tile: Image.Image, offset=(0, 0)) -> Image.Image:
    w, h = size
    tw, th = tile.size
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ox, oy = offset
    for y in range((oy % th) - th, h, th):
        for x in range((ox % tw) - tw, w, tw):
            out.paste(tile, (x, y))
    return out


def fill_poly_with_texture(canvas: Image.Image, poly: list, tile: Image.Image, offset=(0, 0)):
    mask = Image.new('L', canvas.size, 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    tiled = fill_with_tile(canvas.size, tile, offset)
    canvas.paste(tiled, (0, 0), mask)


def add_ink_outline(
    img: Image.Image,
    radius: int = 3,
    skip_top_px: int = 0,
    skip_bottom_px: int = 0,
    skip_left_px: int = 0,
    skip_right_px: int = 0,
) -> Image.Image:
    """Add crisp hand-drawn dark ink contour around opaque regions, keeping borderless joint caps clean."""
    w, h = img.size
    alpha = img.split()[3]
    dilated = alpha.filter(ImageFilter.MaxFilter(radius * 2 + 1))
    d_draw = ImageDraw.Draw(dilated)
    if skip_top_px > 0:
        d_draw.rectangle((0, 0, w, skip_top_px), fill=0)
    if skip_bottom_px > 0:
        d_draw.rectangle((0, h - skip_bottom_px, w, h), fill=0)
    if skip_left_px > 0:
        d_draw.rectangle((0, 0, skip_left_px, h), fill=0)
    if skip_right_px > 0:
        d_draw.rectangle((w - skip_right_px, 0, w, h), fill=0)
    outline = Image.new('RGBA', (w, h), INK)
    outline.putalpha(dilated.point(lambda a: 255 if a > 100 else 0))
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    out.alpha_composite(outline)
    out.alpha_composite(img)
    return out


def build_cel_limb(
    base_tile: Image.Image,
    shadow_tile: Image.Image,
    hi_tile: Image.Image,
    cw: int,
    ch: int,
    top_cy: float,
    bot_cy: float,
    mask_fn,
    shadow_polys: list,
    hi_polys: list,
    ink_polys: list,
    ink_r: int = 3,
    skip_top_px: int = 0,
    skip_bottom_px: int = 0,
):
    """Build a crisp graphic-novel F3 cel-shaded limb using authentic paper/fabric grain tiles."""
    mask = Image.new('L', (cw, ch), 0)
    mask_fn(ImageDraw.Draw(mask))

    layer = fill_with_tile((cw, ch), base_tile)
    for poly in shadow_polys:
        fill_poly_with_texture(layer, poly, shadow_tile)
    for poly in hi_polys:
        fill_poly_with_texture(layer, poly, hi_tile)

    idraw = ImageDraw.Draw(layer)
    for poly in ink_polys:
        idraw.polygon(poly, fill=INK)

    shaped = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    shaped.paste(layer, (0, 0), mask)
    shaped = add_ink_outline(shaped, radius=ink_r, skip_top_px=skip_top_px, skip_bottom_px=skip_bottom_px)
    return shaped


def build_trouser_thigh(
    base_tile: Image.Image,
    shadow_rgb: tuple,
    hi_rgb: tuple,
    out_w: int,
    out_h: int,
    top_r: float,
    bot_r: float,
    pad: int = 12,
):
    """Tailored side-profile trouser thigh with clean graphic F3 folds (zero zebra stripes!)."""
    cw = out_w + pad * 2
    ch = out_h + pad * 2
    cx = cw / 2.0
    top_cy = pad + top_r
    bot_cy = pad + out_h - bot_r
    bone_len = bot_cy - top_cy

    shadow_tile = make_tinted_grain_tile(base_tile, shadow_rgb)
    hi_tile = make_tinted_grain_tile(base_tile, hi_rgb)

    def draw_mask(md):
        md.ellipse((cx - top_r, top_cy - top_r, cx + top_r, top_cy + top_r), fill=255)
        mid_y = top_cy + bone_len * 0.45
        md.polygon([
            (cx - top_r, top_cy),
            (cx + top_r, top_cy),
            (cx + top_r * 0.94, mid_y),
            (cx + bot_r, bot_cy),
            (cx - bot_r, bot_cy),
            (cx - top_r * 0.96, mid_y),
        ], fill=255)
        md.ellipse((cx - bot_r, bot_cy - bot_r, cx + bot_r, bot_cy + bot_r), fill=255)

    # Back-side cel shadow plane (+ subtle angled trouser pleat shadow matching lineup-a!)
    shadow_polys = [
        [
            (cx - top_r - 4, top_cy - top_r),
            (cx - top_r * 0.10, top_cy - top_r),
            (cx - top_r * 0.18, top_cy + bone_len * 0.42),
            (cx - bot_r * 0.04, bot_cy + bot_r),
            (cx - bot_r - 6, bot_cy + bot_r),
            (cx - top_r - 6, top_cy + bone_len * 0.5),
        ],
    ]
    # Crisp sunlit front highlight edge (right/+X side faces key light)
    hi_polys = [
        [
            (cx + top_r * 0.48, top_cy + 8),
            (cx + top_r + 2, top_cy),
            (cx + bot_r + 2, bot_cy - 6),
            (cx + bot_r * 0.55, bot_cy - 10),
            (cx + top_r * 0.62, top_cy + bone_len * 0.45),
        ],
    ]
    # Two sleek subtle graphic ink fold accents (slender diagonal creases matching lineup-a!)
    ink_polys = [
        # Slender upper-thigh diagonal pleat crease
        [
            (cx - top_r * 0.56, top_cy + bone_len * 0.12),
            (cx + top_r * 0.18, top_cy + bone_len * 0.29),
            (cx - top_r * 0.08, top_cy + bone_len * 0.30),
            (cx - top_r * 0.62, top_cy + bone_len * 0.17),
        ],
        # Slender lower-thigh crease leading toward back of knee
        [
            (cx + bot_r * 0.52, top_cy + bone_len * 0.62),
            (cx - bot_r * 0.38, top_cy + bone_len * 0.86),
            (cx + bot_r * 0.16, top_cy + bone_len * 0.76),
        ],
    ]

    im = build_cel_limb(
        base_tile, shadow_tile, hi_tile, cw, ch, top_cy, bot_cy,
        draw_mask, shadow_polys, hi_polys, ink_polys,
        ink_r=3, skip_top_px=int(top_cy), skip_bottom_px=0,
    )
    return im, cx, top_cy, bone_len


def build_trouser_shin(
    base_tile: Image.Image,
    shadow_rgb: tuple,
    hi_rgb: tuple,
    out_w: int,
    out_h: int,
    top_r: float,
    bot_r: float,
    cropped_ankle_skin: tuple = None,  # (skin_tile, skin_sh_rgb, ankle_ext_px, ankle_w_half)
    pad: int = 12,
):
    """Tailored side-profile trouser shin with borderless knee blend cap and crisp flat cuff hem.
    Optional articulated bare-ankle stem for 01's cropped high-waist trousers!"""
    extra_bot = cropped_ankle_skin[2] if cropped_ankle_skin else 0
    cw = out_w + pad * 2
    ch = out_h + extra_bot + pad * 2
    cx = cw / 2.0
    top_cy = pad + top_r
    cuff_y = pad + out_h - 6
    ankle_cy = cuff_y + extra_bot
    bone_len = ankle_cy - top_cy

    shadow_tile = make_tinted_grain_tile(base_tile, shadow_rgb)
    hi_tile = make_tinted_grain_tile(base_tile, hi_rgb)

    def draw_trouser_mask(md):
        md.ellipse((cx - top_r, top_cy - top_r, cx + top_r, top_cy + top_r), fill=255)
        mid_y = top_cy + (cuff_y - top_cy) * 0.36
        md.polygon([
            (cx - top_r, top_cy),
            (cx + top_r, top_cy),
            (cx + top_r * 0.94, mid_y),
            (cx + bot_r, cuff_y),
            (cx - bot_r, cuff_y + 2),
            (cx - top_r * 1.04, mid_y),
        ], fill=255)

    shadow_polys = [
        [
            (cx - top_r - 6, top_cy - top_r),
            (cx - top_r * 0.08, top_cy - top_r),
            (cx - top_r * 0.16, top_cy + (cuff_y - top_cy) * 0.38),
            (cx - bot_r * 0.05, cuff_y + 6),
            (cx - bot_r - 6, cuff_y + 6),
            (cx - top_r - 6, top_cy + (cuff_y - top_cy) * 0.45),
        ],
    ]
    hi_polys = [
        [
            (cx + top_r * 0.46, top_cy + 14),
            (cx + top_r + 2, top_cy + 8),
            (cx + bot_r + 2, cuff_y - 2),
            (cx + bot_r * 0.50, cuff_y - 2),
            (cx + top_r * 0.56, top_cy + (cuff_y - top_cy) * 0.42),
        ],
    ]
    ink_polys = [
        # Subtle back-of-calf fold
        [
            (cx + bot_r * 0.48, top_cy + (cuff_y - top_cy) * 0.34),
            (cx - bot_r * 0.62, top_cy + (cuff_y - top_cy) * 0.58),
            (cx - bot_r * 0.08, top_cy + (cuff_y - top_cy) * 0.50),
        ],
        # Crisp cuff hem crease just above bottom
        [
            (cx - bot_r * 0.72, cuff_y - 12),
            (cx + bot_r * 0.52, cuff_y - 22),
            (cx + bot_r * 0.16, cuff_y - 11),
        ],
    ]

    trouser_im = build_cel_limb(
        base_tile, shadow_tile, hi_tile, cw, ch, top_cy, cuff_y,
        draw_trouser_mask, shadow_polys, hi_polys, ink_polys,
        ink_r=3, skip_top_px=int(top_cy), skip_bottom_px=0,
    )

    if cropped_ankle_skin is None:
        return trouser_im, cx, top_cy, bone_len

    # Articulated slender bare ankle emerging cleanly from beneath 01's cropped cuff!
    skin_tile, skin_sh_rgb, ext_px, aw = cropped_ankle_skin
    skin_sh = make_tinted_grain_tile(skin_tile, skin_sh_rgb)
    amask = Image.new('L', (cw, ch), 0)
    ad = ImageDraw.Draw(amask)
    ad.polygon([
        (cx - aw * 1.12, cuff_y - 10),
        (cx + aw * 1.12, cuff_y - 10),
        (cx + aw * 0.96, ankle_cy + 14),
        (cx - aw * 0.92, ankle_cy + 14),
    ], fill=255)
    alayer = fill_with_tile((cw, ch), skin_tile)
    fill_poly_with_texture(alayer, [
        (cx - aw * 1.2, cuff_y - 10),
        (cx + aw * 1.2, cuff_y - 10),
        (cx + aw * 1.2, cuff_y + 12),
        (cx - aw * 1.2, cuff_y + 18),
    ], skin_sh)  # cast shadow under trouser cuff!
    fill_poly_with_texture(alayer, [
        (cx - aw * 1.2, cuff_y - 10),
        (cx - aw * 0.12, cuff_y - 10),
        (cx - aw * 0.08, ankle_cy + 14),
        (cx - aw * 1.2, ankle_cy + 14),
    ], skin_sh)
    ashaped = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    ashaped.paste(alayer, (0, 0), amask)
    ashaped = add_ink_outline(ashaped, radius=3, skip_top_px=int(cuff_y - 2), skip_bottom_px=12)

    out = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    out.alpha_composite(ashaped)
    out.alpha_composite(trouser_im)
    return out, cx, top_cy, bone_len


def build_shorts_thigh(
    shorts_tile: Image.Image,
    shorts_sh_rgb: tuple,
    shorts_hi_rgb: tuple,
    skin_tile: Image.Image,
    skin_sh_rgb: tuple,
    skin_hi_rgb: tuple,
    out_w: int = 76,
    out_h: int = 216,
    top_r: float = 31.0,
    hem_r: float = 28.0,
    knee_r: float = 17.0,
    shorts_frac: float = 0.65,
    pad: int = 12,
):
    """School shorts upper ~65% ending in crisp wide hem + bare boy lower thigh/knee blending borderlessly at bottom."""
    cw = out_w + pad * 2
    ch = out_h + pad * 2
    cx = cw / 2.0
    top_cy = pad + top_r
    bot_cy = pad + out_h - knee_r
    bone_len = bot_cy - top_cy
    hem_y = top_cy + bone_len * shorts_frac

    # 1) Bare lower thigh + knee dome (borderless bottom knee blend!)
    skin_sh = make_tinted_grain_tile(skin_tile, skin_sh_rgb)
    skin_hi = make_tinted_grain_tile(skin_tile, skin_hi_rgb)
    thigh_w_top = knee_r * 1.16

    def draw_bare_mask(md):
        md.polygon([
            (cx - thigh_w_top, hem_y - 12),
            (cx + thigh_w_top, hem_y - 12),
            (cx + knee_r, bot_cy),
            (cx - knee_r, bot_cy),
        ], fill=255)
        md.ellipse((cx - knee_r, bot_cy - knee_r, cx + knee_r, bot_cy + knee_r), fill=255)

    bare_sh = [
        [(cx - thigh_w_top - 4, hem_y - 14), (cx + thigh_w_top + 4, hem_y - 14), (cx + thigh_w_top + 4, hem_y + 11), (cx - thigh_w_top - 4, hem_y + 16)],
        [(cx - thigh_w_top - 4, hem_y - 12), (cx - thigh_w_top * 0.22, hem_y - 12), (cx - knee_r * 0.18, bot_cy + knee_r), (cx - knee_r - 4, bot_cy + knee_r)],
    ]
    bare_hi = [
        [(cx + thigh_w_top * 0.40, hem_y + 6), (cx + thigh_w_top + 2, hem_y + 6), (cx + knee_r + 2, bot_cy - 4), (cx + knee_r * 0.40, bot_cy - 4)],
    ]
    bare_im = build_cel_limb(
        skin_tile, skin_sh, skin_hi, cw, ch, hem_y, bot_cy,
        draw_bare_mask, bare_sh, bare_hi, [],
        ink_r=3, skip_top_px=int(hem_y - 4), skip_bottom_px=int(ch - bot_cy),
    )

    # 2) Wide pleated navy school shorts over upper ~65%
    sh_sh = make_tinted_grain_tile(shorts_tile, shorts_sh_rgb)
    sh_hi = make_tinted_grain_tile(shorts_tile, shorts_hi_rgb)

    def draw_shorts_mask(md):
        md.ellipse((cx - top_r, top_cy - top_r, cx + top_r, top_cy + top_r), fill=255)
        md.polygon([
            (cx - top_r, top_cy),
            (cx + top_r, top_cy),
            (cx + hem_r * 1.04, hem_y),
            (cx - hem_r * 1.06, hem_y + 2),
        ], fill=255)

    sh_shadow = [
        [(cx - top_r - 6, top_cy - top_r), (cx - top_r * 0.12, top_cy - top_r), (cx - hem_r * 0.18, hem_y + 4), (cx - hem_r - 8, hem_y + 4)],
    ]
    sh_hi_polys = [
        [(cx + top_r * 0.44, top_cy + 8), (cx + top_r + 4, top_cy), (cx + hem_r + 4, hem_y - 4), (cx + hem_r * 0.46, hem_y - 4)],
    ]
    sh_ink = [
        [(cx - hem_r * 0.62, top_cy + 36), (cx + hem_r * 0.18, top_cy + 56), (cx - hem_r * 0.12, top_cy + 62), (cx - hem_r * 0.68, top_cy + 46)],
    ]
    shorts_im = build_cel_limb(
        shorts_tile, sh_sh, sh_hi, cw, ch, top_cy, hem_y,
        draw_shorts_mask, sh_shadow, sh_hi_polys, sh_ink,
        ink_r=3, skip_top_px=int(top_cy), skip_bottom_px=0,
    )

    out = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    out.alpha_composite(bare_im)
    out.alpha_composite(shorts_im)
    return out, cx, top_cy, bone_len


def build_sock_shin(
    skin_tile: Image.Image,
    skin_sh_rgb: tuple,
    skin_hi_rgb: tuple,
    sock_tile: Image.Image,
    sock_sh_rgb: tuple,
    out_w: int = 66,
    out_h: int = 212,
    top_r: float = 16.5,
    ankle_r: float = 11.5,
    sock_frac: float = 0.52,
    pad: int = 12,
):
    """Bare boy calf top half (borderless knee blend) + crisp white ribbed school sock bottom half."""
    cw = out_w + pad * 2
    ch = out_h + pad * 2
    cx = cw / 2.0
    top_cy = pad + top_r
    bot_cy = pad + out_h - 6
    bone_len = bot_cy - top_cy
    sock_y = top_cy + bone_len * (1.0 - sock_frac)
    calf_x = cx - 2.0

    # 1) Bare upper calf + knee top dome
    skin_sh = make_tinted_grain_tile(skin_tile, skin_sh_rgb)
    skin_hi = make_tinted_grain_tile(skin_tile, skin_hi_rgb)
    sock_top_r = ankle_r * 1.15

    def draw_calf_mask(md):
        md.ellipse((cx - top_r, top_cy - top_r, cx + top_r, top_cy + top_r), fill=255)
        mid_y = top_cy + (sock_y - top_cy) * 0.42
        md.polygon([
            (cx - top_r, top_cy),
            (cx + top_r, top_cy),
            (cx + top_r * 0.96, mid_y),
            (cx + sock_top_r, sock_y + 12),
            (cx - sock_top_r, sock_y + 12),
            (calf_x - top_r * 1.06, mid_y),
        ], fill=255)

    calf_sh = [
        [(cx - top_r - 8, top_cy - top_r), (cx - top_r * 0.12, top_cy - top_r), (cx - sock_top_r * 0.14, sock_y + 14), (cx - sock_top_r - 8, sock_y + 14)],
    ]
    calf_hi = [
        [(cx + top_r * 0.45, top_cy + 12), (cx + top_r + 4, top_cy + 8), (cx + sock_top_r + 2, sock_y + 8), (cx + sock_top_r * 0.45, sock_y + 8)],
    ]
    calf_im = build_cel_limb(
        skin_tile, skin_sh, skin_hi, cw, ch, top_cy, sock_y + 10,
        draw_calf_mask, calf_sh, calf_hi, [],
        ink_r=3, skip_top_px=int(top_cy), skip_bottom_px=12,
    )

    # 2) Crisp white school sock over bottom ~52%
    sock_sh = make_tinted_grain_tile(sock_tile, sock_sh_rgb)
    sock_hi = make_tinted_grain_tile(sock_tile, (255, 253, 246))

    def draw_sock_mask(md):
        md.polygon([
            (cx - sock_top_r * 1.06, sock_y),
            (cx + sock_top_r * 1.06, sock_y),
            (cx + ankle_r, bot_cy),
            (cx - ankle_r, bot_cy),
        ], fill=255)

    sock_shadow = [
        [(cx - sock_top_r - 6, sock_y), (cx - sock_top_r * 0.12, sock_y), (cx - ankle_r * 0.10, bot_cy + 6), (cx - ankle_r - 6, bot_cy + 6)],
        [(cx - sock_top_r - 2, sock_y), (cx + sock_top_r + 2, sock_y), (cx + sock_top_r + 2, sock_y + 12), (cx - sock_top_r - 2, sock_y + 14)],
    ]
    sock_hi_polys = [
        [(cx + sock_top_r * 0.45, sock_y + 14), (cx + sock_top_r + 4, sock_y + 14), (cx + ankle_r + 4, bot_cy), (cx + ankle_r * 0.45, bot_cy)],
    ]
    sock_ink = [
        [(cx - sock_top_r * 1.06, sock_y - 1), (cx + sock_top_r * 1.06, sock_y - 1), (cx + sock_top_r * 1.06, sock_y + 1.5), (cx - sock_top_r * 1.06, sock_y + 1.5)],
    ]
    sock_im = build_cel_limb(
        sock_tile, sock_sh, sock_hi, cw, ch, sock_y, bot_cy,
        draw_sock_mask, sock_shadow, sock_hi_polys, sock_ink,
        ink_r=3, skip_top_px=0, skip_bottom_px=8,
    )
    # Subtle vertical rib creases on cuff
    sd = ImageDraw.Draw(sock_im)
    for rx in (-5, 0, 5):
        sd.line([(cx + rx, sock_y + 2), (cx + rx, sock_y + 10)], fill=(182, 178, 170, 220), width=1)
    sd.line([(cx - sock_top_r + 1, sock_y + 12), (cx + sock_top_r - 1, sock_y + 11)], fill=(140, 138, 136, 220), width=1)

    out = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    out.alpha_composite(calf_im)
    out.alpha_composite(sock_im)
    return out, cx, top_cy, bone_len


def build_pelvis_bridge(base_tile: Image.Image, shadow_rgb: tuple, w: int, h: int):
    """Smooth fabric pelvis socket with exterior back/seat contour ONLY (no circular hip seam!)."""
    shadow_tile = make_tinted_grain_tile(base_tile, shadow_rgb)
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).ellipse((6, 6, w - 6, h - 6), fill=255)
    layer = fill_with_tile((w, h), base_tile)
    fill_poly_with_texture(layer, [(0, 0), (w * 0.45, 0), (w * 0.38, h), (0, h)], shadow_tile)
    shaped = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    shaped.paste(layer, (0, 0), mask)
    # Outline ONLY outer left/bottom seat arc, borderless on top & front so torso/thigh fuse cleanly
    shaped = add_ink_outline(shaped, radius=3, skip_top_px=int(h * 0.48), skip_right_px=int(w * 0.44))
    return shaped, w / 2.0, h / 2.0


def build_textured_forearm(
    skin_tile: Image.Image,
    shadow_rgb: tuple,
    hi_rgb: tuple,
    out_w: int,
    out_h: int,
    top_r: float,
    bot_r: float,
    watch_style: str = None,  # None | 'slim' (01) | 'sport' (02)
    pad: int = 10,
):
    """Anatomical tapered forearm with borderless elbow AND borderless wrist joins + razor-sharp watch!"""
    cw = out_w + pad * 2
    ch = out_h + pad * 2
    cx = cw / 2.0
    top_cy = pad + top_r
    bot_cy = pad + out_h - bot_r
    bone_len = bot_cy - top_cy

    shadow_tile = make_tinted_grain_tile(skin_tile, shadow_rgb)
    hi_tile = make_tinted_grain_tile(skin_tile, hi_rgb)

    def draw_mask(md):
        md.ellipse((cx - top_r, top_cy - top_r, cx + top_r, top_cy + top_r), fill=255)
        # Anatomical slight forearm muscle swell at 22% below elbow, tapering cleanly to wrist
        swell_y = top_cy + bone_len * 0.22
        md.polygon([
            (cx - top_r, top_cy),
            (cx + top_r, top_cy),
            (cx + top_r * 1.04, swell_y),
            (cx + bot_r, bot_cy + 4),
            (cx - bot_r, bot_cy + 4),
            (cx - top_r * 1.02, swell_y),
        ], fill=255)
        md.ellipse((cx - bot_r, bot_cy - bot_r, cx + bot_r, bot_cy + bot_r), fill=255)

    shadow_polys = [
        # Crisp F3 cel-shadow on back/left edge matching fingers() shading
        [
            (cx - top_r - 4, top_cy - top_r),
            (cx - top_r * 0.22, top_cy - top_r),
            (cx - top_r * 0.30, top_cy + bone_len * 0.35),
            (cx - bot_r * 0.18, bot_cy + bot_r),
            (cx - bot_r - 4, bot_cy + bot_r),
        ],
    ]
    hi_polys = [
        # Sunlit warm highlight strip on front/right edge
        [
            (cx + top_r * 0.42, top_cy + 6),
            (cx + top_r + 2, top_cy + 4),
            (cx + bot_r + 2, bot_cy - 6),
            (cx + bot_r * 0.45, bot_cy - 6),
        ],
    ]

    shaped = build_cel_limb(
        skin_tile, shadow_tile, hi_tile, cw, ch, top_cy, bot_cy,
        draw_mask, shadow_polys, hi_polys, [],
        ink_r=3, skip_top_px=int(top_cy), skip_bottom_px=int(ch - bot_cy),
    )

    if watch_style:
        wd = ImageDraw.Draw(shaped)
        wy = int(top_cy + bone_len * 0.80)
        # Local half-width at watch position
        t = 0.80
        half_w = top_r * (1 - t) + bot_r * t + 3.5
        if watch_style == 'slim':
            # 01 slim dark leather strap + crisp warm-gold/ivory dress watch case
            wd.rounded_rectangle((cx - half_w, wy - 7, cx + half_w, wy + 7), radius=3, fill=INK)
            wd.rectangle((cx - half_w + 3, wy - 4, cx + half_w - 3, wy + 4), fill=(52, 42, 44, 255))
            wd.rounded_rectangle((cx - 4, wy - 8, cx + 10, wy + 8), radius=3, fill=INK)
            wd.rounded_rectangle((cx - 2, wy - 6, cx + 8, wy + 6), radius=2, fill=(238, 210, 152, 255))
            wd.rectangle((cx, wy - 4, cx + 6, wy + 4), fill=(36, 46, 52, 255))
            wd.line((cx + 2, wy - 2, cx + 5, wy - 2), fill=(255, 240, 195, 255), width=1)
        else:
            # 02 sturdy dark band + silver-bezel commuter wristwatch
            wd.rounded_rectangle((cx - half_w, wy - 8, cx + half_w, wy + 8), radius=3, fill=INK)
            wd.rectangle((cx - half_w + 3, wy - 5, cx + half_w - 3, wy + 5), fill=(46, 48, 54, 255))
            wd.ellipse((cx - 4, wy - 10, cx + 14, wy + 10), fill=INK)
            wd.ellipse((cx - 1, wy - 8, cx + 12, wy + 8), fill=(228, 224, 206, 255))
            wd.ellipse((cx + 1, wy - 5, cx + 10, wy + 5), fill=(32, 48, 56, 255))
            wd.line((cx + 4, wy - 2, cx + 8, wy - 2), fill=(255, 245, 210, 255), width=2)

    return shaped, cx, top_cy, bone_len


def build_01_rolled_sleeve(cream_tile: Image.Image):
    """01 crisp rolled-up cream blouse sleeve centered on shoulder socket (zero red dot!)."""
    cw, ch = 104, 200
    cx = cw / 2.0
    top_cy = 34.0
    bot_cy = 164.0
    bone_len = bot_cy - top_cy

    sh_tile = make_tinted_grain_tile(cream_tile, (212, 168, 118))
    deep_tile = make_tinted_grain_tile(cream_tile, (170, 126, 86))
    hi_tile = make_tinted_grain_tile(cream_tile, (255, 232, 188))

    def draw_mask(md):
        # Smooth rounded deltoid cap centered cleanly on shoulder
        md.ellipse((cx - 26, top_cy - 24, cx + 26, top_cy + 26), fill=255)
        # Soft pleated blouse drape + wider rolled cuff near elbow
        md.polygon([
            (cx - 26, top_cy + 2),
            (cx + 26, top_cy + 2),
            (cx + 28, top_cy + 78),
            (cx + 30, bot_cy - 18),
            (cx + 27, bot_cy + 6),
            (cx - 27, bot_cy + 6),
            (cx - 30, bot_cy - 18),
            (cx - 29, top_cy + 76),
        ], fill=255)

    shadow_polys = [
        [(cx - 34, top_cy - 10), (cx - 4, top_cy - 10), (cx - 10, bot_cy - 20), (cx - 34, bot_cy - 20)],
        [(cx - 34, bot_cy - 24), (cx + 34, bot_cy - 20), (cx + 34, bot_cy + 10), (cx - 34, bot_cy + 10)],
    ]
    hi_polys = [
        [(cx + 8, top_cy - 12), (cx + 30, top_cy - 4), (cx + 28, bot_cy - 24), (cx + 10, bot_cy - 26)],
        # Highlight along rolled cuff top rim
        [(cx - 24, bot_cy - 20), (cx + 28, bot_cy - 24), (cx + 26, bot_cy - 6), (cx - 20, bot_cy - 6)],
    ]
    ink_polys = [
        # Crisp blouse elbow fold & cuff turn line
        [(cx - 28, top_cy + 48), (cx + 12, top_cy + 66), (cx - 8, top_cy + 72), (cx - 28, top_cy + 58)],
        [(cx + 26, top_cy + 88), (cx - 10, top_cy + 104), (cx + 10, top_cy + 108), (cx + 28, top_cy + 96)],
        # Crisp rolled cuff separation line
        [(cx - 30, bot_cy - 23), (cx + 30, bot_cy - 25), (cx + 30, bot_cy - 20), (cx - 30, bot_cy - 17)],
        # Inner cuff opening shadow line
        [(cx - 26, bot_cy + 1), (cx + 26, bot_cy + 1), (cx + 26, bot_cy + 6), (cx - 26, bot_cy + 6)],
    ]

    im = build_cel_limb(
        cream_tile, sh_tile, hi_tile, cw, ch, top_cy, bot_cy,
        draw_mask, shadow_polys, hi_polys, ink_polys,
        ink_r=3, skip_top_px=0, skip_bottom_px=0,
    )
    # Add deeper underside cuff shadow cleanly inside mask
    return im, cx, top_cy, bone_len


def build_short_sleeve_upper_arm(
    sleeve_tile: Image.Image,
    sleeve_sh_rgb: tuple,
    sleeve_hi_rgb: tuple,
    skin_tile: Image.Image,
    skin_sh_rgb: tuple,
    skin_hi_rgb: tuple,
    sleeve_w_half: float,
    bicep_top_r: float,
    elbow_r: float,
    cuff_stripe_rgb: tuple = None,
    badge_crop: Image.Image = None,
    plaid_lines: bool = False,
):
    """True ball-and-socket short sleeve + sculpted anatomical bare bicep with borderless elbow dome!"""
    cw, ch = 116, 200
    cx = cw / 2.0
    top_cy = 34.0
    hem_y = 114.0
    bot_cy = 166.0
    bone_len = bot_cy - top_cy

    # 1) Sculpted anatomical bare upper arm (borderless bottom dome so it merges cleanly into forearm!)
    skin_sh = make_tinted_grain_tile(skin_tile, skin_sh_rgb)
    skin_hi = make_tinted_grain_tile(skin_tile, skin_hi_rgb)

    def draw_bicep_mask(md):
        md.polygon([
            (cx - bicep_top_r, hem_y - 12),
            (cx + bicep_top_r, hem_y - 12),
            (cx + elbow_r, bot_cy),
            (cx - elbow_r, bot_cy),
        ], fill=255)
        md.ellipse((cx - elbow_r, bot_cy - elbow_r, cx + elbow_r, bot_cy + elbow_r), fill=255)

    bicep_sh = [
        # Cast shadow right under sleeve hem!
        [(cx - bicep_top_r - 4, hem_y - 14), (cx + bicep_top_r + 4, hem_y - 14), (cx + bicep_top_r + 4, hem_y + 12), (cx - bicep_top_r - 4, hem_y + 18)],
        # Triceps shadow along back/left side
        [(cx - bicep_top_r - 4, hem_y - 12), (cx - bicep_top_r * 0.18, hem_y - 12), (cx - elbow_r * 0.16, bot_cy + elbow_r), (cx - elbow_r - 4, bot_cy + elbow_r)],
    ]
    bicep_hi = [
        [(cx + bicep_top_r * 0.42, hem_y + 8), (cx + bicep_top_r + 2, hem_y + 6), (cx + elbow_r + 2, bot_cy - 6), (cx + elbow_r * 0.45, bot_cy - 6)],
    ]
    bicep_im = build_cel_limb(
        skin_tile, skin_sh, skin_hi, cw, ch, hem_y, bot_cy,
        draw_bicep_mask, bicep_sh, bicep_hi, [],
        ink_r=3, skip_top_px=int(hem_y - 4), skip_bottom_px=int(ch - bot_cy),
    )

    # 2) Tailored short sleeve cap centered cleanly on shoulder socket
    sl_sh = make_tinted_grain_tile(sleeve_tile, sleeve_sh_rgb)
    sl_hi = make_tinted_grain_tile(sleeve_tile, sleeve_hi_rgb)
    cap_r = sleeve_w_half * 0.94

    def draw_sleeve_mask(md):
        md.ellipse((cx - cap_r, top_cy - cap_r * 0.84, cx + cap_r, top_cy + cap_r * 0.90), fill=255)
        md.polygon([
            (cx - cap_r, top_cy),
            (cx + cap_r, top_cy),
            (cx + sleeve_w_half * 1.06, hem_y),
            (cx - sleeve_w_half * 1.08, hem_y + 2),
        ], fill=255)

    sl_shadow_polys = [
        [(cx - sleeve_w_half - 6, top_cy - cap_r), (cx - sleeve_w_half * 0.16, top_cy - cap_r), (cx - sleeve_w_half * 0.24, hem_y + 6), (cx - sleeve_w_half - 8, hem_y + 6)],
    ]
    sl_hi_polys = [
        [(cx + sleeve_w_half * 0.36, top_cy - cap_r * 0.4), (cx + sleeve_w_half + 4, top_cy), (cx + sleeve_w_half + 4, hem_y - 4), (cx + sleeve_w_half * 0.44, hem_y - 4)],
    ]
    sl_ink = [] if badge_crop is not None else [
        [(cx - sleeve_w_half * 0.85, top_cy + 36), (cx + sleeve_w_half * 0.22, top_cy + 50), (cx - sleeve_w_half * 0.18, top_cy + 56), (cx - sleeve_w_half * 0.92, top_cy + 46)],
    ]

    sleeve_im = build_cel_limb(
        sleeve_tile, sl_sh, sl_hi, cw, ch, top_cy, hem_y,
        draw_sleeve_mask, sl_shadow_polys, sl_hi_polys, sl_ink,
        ink_r=3, skip_top_px=0, skip_bottom_px=0,
    )

    # Optional iconic polo double cream cuff trim (02)
    if cuff_stripe_rgb is not None:
        stripe_layer = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        std = ImageDraw.Draw(stripe_layer)
        std.polygon([
            (cx - sleeve_w_half * 1.06, hem_y - 16),
            (cx + sleeve_w_half * 1.04, hem_y - 18),
            (cx + sleeve_w_half * 1.05, hem_y - 9),
            (cx - sleeve_w_half * 1.07, hem_y - 7),
        ], fill=(*cuff_stripe_rgb, 255))
        std.line((cx - sleeve_w_half * 1.08, hem_y - 16, cx + sleeve_w_half * 1.06, hem_y - 18), fill=INK, width=2)
        std.line((cx - sleeve_w_half * 1.08, hem_y - 7, cx + sleeve_w_half * 1.06, hem_y - 9), fill=INK, width=2)
        # Clip stripe inside sleeve interior WITHOUT erasing the dark-teal sleeve pixels!
        sl_mask = Image.new('L', (cw, ch), 0)
        draw_sleeve_mask(ImageDraw.Draw(sl_mask))
        clipped_stripe = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        clipped_stripe.paste(stripe_layer, (0, 0), sl_mask)
        sleeve_im.alpha_composite(clipped_stripe)

    # Optional real extracted shield emblem patch (05)
    if badge_crop is not None:
        bw = int(sleeve_w_half * 1.12)
        bh = max(16, round(badge_crop.height * (bw / badge_crop.width)))
        b_im = badge_crop.resize((bw, bh), Image.Resampling.LANCZOS)
        sleeve_im.alpha_composite(b_im, (int(cx - bw / 2), int(top_cy + 14)))

    if plaid_lines:
        pl_layer = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        pd = ImageDraw.Draw(pl_layer)
        # Authentic warm cream & mahogany vertical/horizontal plaid checks matching 03 shirt
        for px in (-18, -3, 12, 27):
            pd.line([(cx + px, top_cy - cap_r), (cx + px - 2, hem_y + 2)], fill=(238, 214, 178, 215), width=2)
        for py in (top_cy - 6, top_cy + 16, top_cy + 38, top_cy + 60):
            pd.line([(cx - sleeve_w_half * 1.12, py), (cx + sleeve_w_half * 1.12, py + 3)], fill=(238, 214, 178, 215), width=2)
            pd.line([(cx - sleeve_w_half * 1.12, py + 9), (cx + sleeve_w_half * 1.12, py + 12)], fill=(116, 40, 24, 150), width=1)
        pl_mask = Image.new('L', (cw, ch), 0)
        draw_sleeve_mask(ImageDraw.Draw(pl_mask))
        # Preserve outer ink border cleanly by masking inside shrunk silhouette
        from PIL import ImageFilter
        pl_clip = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
        pl_clip.paste(pl_layer, (0, 0), pl_mask)
        sleeve_im.alpha_composite(pl_clip)

    out = Image.new('RGBA', (cw, ch), (0, 0, 0, 0))
    out.alpha_composite(bicep_im)
    out.alpha_composite(sleeve_im)
    return out, cx, top_cy, bone_len


def build_side_shoe(style: str, grain_ref: Image.Image):
    """Build crisp 2.5x supersampled true side-profile shoes aligned to exact native Master Rig foot geometry."""
    S = 2.5
    W, H = 200, 120
    ax, ay = 64.0, 56.0  # ankle pivot; sole sits flush at ay + foot.height*S

    def pt(rx, ry):
        return (ax + rx * S, ay + ry * S)

    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    if style == 'loafer_01':
        # 01 (R02) sleek feminine black penny loafer (heel=-16, toe=+41, sole flush at +18)
        d.polygon([
            pt(-15.0, -1.5), pt(-9.5, -1.5), pt(-4.5, 5.4), pt(6.5, 5.4),
            pt(15.0, -1.8), pt(25.0, 3.0), pt(37.5, 7.6), pt(41.0, 12.8),
            pt(40.2, 18.0), pt(8.5, 18.0), pt(5.5, 15.8), pt(-1.5, 15.8),
            pt(-3.2, 18.0), pt(-15.5, 18.0), pt(-16.0, 9.0),
        ], fill=INK)
        d.polygon([
            pt(-12.6, 1.0), pt(-9.0, 1.0), pt(-3.8, 7.0), pt(7.2, 7.0),
            pt(15.5, 1.0), pt(24.4, 5.2), pt(36.2, 9.2), pt(38.4, 13.8),
            pt(-13.4, 13.8),
        ], fill=(38, 40, 48, 255))
        d.polygon([
            pt(10.0, 2.2), pt(16.6, 0.2), pt(21.0, 7.0), pt(14.0, 8.8),
        ], fill=(22, 24, 30, 255))
        d.polygon([
            pt(16.2, 2.6), pt(24.6, 5.8), pt(35.0, 9.6), pt(31.8, 11.0), pt(18.2, 5.6),
        ], fill=(228, 218, 196, 255))
        d.line([pt(11.6, 3.2), pt(16.5, 1.6)], fill=(214, 206, 188, 255), width=3)
        d.line([pt(-11.2, 10.8), pt(37.0, 11.4)], fill=(82, 86, 98, 255), width=2)
        d.line([pt(-14.0, 14.8), pt(38.6, 14.8)], fill=(120, 118, 112, 255), width=2)

    elif style == 'sneaker_02':
        # 02 (R01) crisp cream low-top sneaker (rounded toe box, heel=-17, toe=+44, sole flush at +19)
        cream_base = make_tinted_grain_tile(grain_ref, (244, 224, 186))
        cream_sh = make_tinted_grain_tile(grain_ref, (206, 182, 142))
        sole_col = (249, 241, 214, 255)
        smask = Image.new('L', (W, H), 0)
        sd = ImageDraw.Draw(smask)
        sd.polygon([
            pt(-16.0, -5.5), pt(8.0, -5.5), pt(16.5, 2.5), pt(28.5, 6.0),
            pt(38.5, 8.2), pt(42.5, 11.0), pt(43.8, 14.5), pt(42.5, 18.0),
            pt(-16.5, 18.0), pt(-17.0, 6.0),
        ], fill=255)
        layer = fill_with_tile((W, H), cream_base)
        fill_poly_with_texture(layer, [
            pt(-18, -6), pt(4, -6), pt(14, 14), pt(-18, 14),
        ], cream_sh)
        ld = ImageDraw.Draw(layer)
        ld.polygon([pt(-14, -6), pt(9, -6), pt(6, 0), pt(-11, 0)], fill=(175, 134, 92, 255))
        ld.polygon([pt(-18, 12.6), pt(45, 12.6), pt(44, 18.8), pt(-18, 18.8)], fill=sole_col)
        ld.line([pt(-17, 12.6), pt(43.5, 12.6)], fill=INK, width=4)
        ld.line([pt(-16, 15.8), pt(42.0, 15.8)], fill=(182, 168, 140, 255), width=2)
        ld.line([pt(-16, 6.5), pt(-4, 6.5), pt(4, 12.6)], fill=INK, width=3)
        ld.line([pt(6, 0.5), pt(18, 12.6)], fill=INK, width=3)
        ld.line([pt(24, 6.2), pt(31, 12.6)], fill=INK, width=3)
        for lx, ly in [(11.5, 0.8), (15.5, 3.0), (19.5, 5.2)]:
            ld.line([pt(lx - 2.2, ly + 1.8), pt(lx + 2.5, ly - 1.2)], fill=INK, width=4)
            ld.line([pt(lx - 1.8, ly + 1.4), pt(lx + 2.0, ly - 0.9)], fill=(255, 246, 224, 255), width=2)
        shaped = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        shaped.paste(layer, (0, 0), smask)
        im = add_ink_outline(shaped, radius=3)

    elif style == 'sandal_03':
        # 03 (R05) open brown leather strap sandal showing bare foot/toes, sole flush at +18, heel=-17, toe=+43
        skin_base = make_tinted_grain_tile(grain_ref, (242, 146, 52))
        skin_sh = make_tinted_grain_tile(grain_ref, (186, 84, 32))
        leather_base = (128, 72, 36, 255)
        leather_hi = (176, 112, 62, 255)
        sole_top = (92, 54, 30, 255)
        sole_bot = (54, 34, 22, 255)
        smask = Image.new('L', (W, H), 0)
        sd = ImageDraw.Draw(smask)
        sd.polygon([
            pt(-13.5, -2.0), pt(8.5, -2.0), pt(19.0, 4.5), pt(33.5, 7.6),
            pt(40.5, 10.0), pt(41.8, 13.5), pt(41.2, 16.8), pt(-15.5, 16.8), pt(-15.8, 7.0),
        ], fill=255)
        layer = fill_with_tile((W, H), skin_base)
        fill_poly_with_texture(layer, [
            pt(-16, -3), pt(0, -3), pt(4, 13), pt(-16, 13),
        ], skin_sh)
        ld = ImageDraw.Draw(layer)
        # Footbed + dark outsole (+12.4 .. +17)
        ld.polygon([pt(-16.2, 12.2), pt(42.2, 12.2), pt(41.6, 17.2), pt(-16.0, 17.2)], fill=sole_bot)
        ld.line([pt(-16, 12.2), pt(42.0, 12.2)], fill=INK, width=4)
        ld.line([pt(-15.5, 14.2), pt(41.2, 14.2)], fill=sole_top, width=3)
        # Toe division line for bare front toes
        ld.line([pt(34.5, 10.2), pt(39.0, 12.2)], fill=INK, width=2)
        # Leather straps across instep/vamp + heel collar
        for strap in [
            [pt(2.0, 1.5), pt(9.5, 2.5), pt(16.5, 12.2), pt(9.0, 12.2)],
            [pt(15.5, 4.0), pt(23.5, 5.8), pt(30.5, 12.2), pt(22.5, 12.2)],
            [pt(-15.2, 4.2), pt(-5.0, 4.6), pt(-2.5, 12.2), pt(-15.5, 12.2)],
        ]:
            ld.polygon(strap, fill=leather_base, outline=INK, width=2)
            ld.line([strap[0], strap[1]], fill=leather_hi, width=2)
        shaped = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        shaped.paste(layer, (0, 0), smask)
        im = add_ink_outline(shaped, radius=3, skip_top_px=int(ay - 2.0 * S + 3))

    elif style == 'school_04':
        # 04 (R04) classic Thai student glossy black lace-up/loafer shoe, heel=-14, toe=+35, sole flush at +16
        d.polygon([
            pt(-13.2, -1.0), pt(-7.0, -1.0), pt(-1.5, 3.6), pt(6.5, 3.4),
            pt(13.5, -1.5), pt(22.5, 2.8), pt(31.8, 6.2), pt(35.0, 10.8),
            pt(34.2, 16.0), pt(6.5, 16.0), pt(4.5, 14.2), pt(-0.8, 14.2),
            pt(-2.5, 16.0), pt(-13.8, 16.0), pt(-14.0, 7.5),
        ], fill=INK)
        d.polygon([
            pt(-11.0, 1.2), pt(-6.8, 1.2), pt(-1.2, 5.2), pt(7.0, 5.0),
            pt(13.8, 0.8), pt(22.0, 4.6), pt(30.6, 8.0), pt(32.6, 11.8),
            pt(-11.5, 11.8),
        ], fill=(38, 42, 52, 255))
        # Crisp student shoe upper gloss highlights + sole welt
        d.polygon([
            pt(15.2, 2.6), pt(22.8, 5.4), pt(29.8, 8.4), pt(26.5, 9.8), pt(16.0, 5.0),
        ], fill=(168, 178, 198, 255))
        d.line([pt(9.5, 2.2), pt(14.5, 0.8)], fill=(192, 200, 216, 255), width=2)
        d.line([pt(-11.0, 11.6), pt(33.0, 11.8)], fill=(86, 92, 106, 255), width=2)
        d.line([pt(-12.5, 13.8), pt(33.2, 13.8)], fill=(118, 122, 132, 255), width=2)

    else:
        # 05 (R06) rugged black lace-up tactical combat boot (heel=-19, toe=+47, sole flush at +20)
        smask = Image.new('L', (W, H), 0)
        sd = ImageDraw.Draw(smask)
        sd.polygon([
            pt(-16.5, -14.0), pt(12.5, -14.0), pt(16.0, 0.0), pt(28.0, 4.8),
            pt(40.0, 7.6), pt(44.5, 10.8), pt(45.8, 14.5), pt(45.0, 18.8),
            pt(7.5, 18.8), pt(4.8, 17.0), pt(-1.5, 17.0), pt(-3.8, 18.8),
            pt(-17.8, 18.8), pt(-18.2, 4.0),
        ], fill=255)
        boot_base = make_tinted_grain_tile(grain_ref, (36, 38, 46))
        boot_hi = make_tinted_grain_tile(grain_ref, (74, 80, 96))
        layer = fill_with_tile((W, H), boot_base)
        fill_poly_with_texture(layer, [
            pt(8, -6), pt(23, 4), pt(43, 9.5), pt(41.5, 14.0), pt(10, 13.0),
        ], boot_hi)
        ld = ImageDraw.Draw(layer)
        ld.line([pt(26.5, 4.8), pt(29.5, 14.0)], fill=INK, width=3)
        ld.polygon([pt(30.0, 6.8), pt(41.0, 10.0), pt(39.0, 11.8), pt(30.5, 8.8)], fill=(148, 156, 174, 255))
        ld.line([pt(-17, 4.0), pt(-3, 5.2), pt(1, 14.0)], fill=INK, width=3)
        ld.polygon([pt(-18.5, 13.8), pt(46.5, 13.8), pt(45.5, 19.6), pt(-18.5, 19.6)], fill=(18, 19, 24, 255))
        ld.line([pt(-17.5, 14.0), pt(45.0, 14.0)], fill=(96, 102, 114, 255), width=2)
        for lx in [12, 20, 29, 37]:
            ld.line([pt(lx, 15.8), pt(lx, 19.0)], fill=(68, 72, 82, 255), width=2)
        for ly in [-9.0, -4.5, 0.0, 4.0]:
            lx = 13.0 + max(0, ly) * 0.75
            ld.line([pt(lx - 5.5, ly + 1.0), pt(lx + 1.5, ly - 0.6)], fill=(134, 140, 152, 255), width=3)
        shaped = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        shaped.paste(layer, (0, 0), smask)
        im = add_ink_outline(shaped, radius=3, skip_top_px=int(ay - 14.0 * S + 4))

    return im, ax, ay, 1.0 / S


def extract_01_parts(lineup: Image.Image):
    """01 Office Worker: surgically cleaned real torso + true 1:1 proportions + articulated ankle & loafer."""
    parts = {}
    cream_tile = make_seamless_tile(lineup, (166, 267, 184, 285))
    teal_tile = make_seamless_tile(lineup, (160, 506, 176, 522))
    skin_tile = make_seamless_tile(lineup, (72, 422, 86, 436))

    # 1) TORSO (surgically restored real blouse + red lanyard + ID badge + high-waist teal pleats)
    tx0, ty0, tx1, ty1 = 104, 180, 246, 474
    torso = remove_cyan_rim(lineup.crop((tx0, ty0, tx1, ty1)))
    t_poly = [
        (134 - tx0, 188 - ty0), (154 - tx0, 196 - ty0), (194 - tx0, 198 - ty0),
        (216 - tx0, 224 - ty0), (238 - tx0, 284 - ty0), (222 - tx0, 356 - ty0),
        (225 - tx0, 400 - ty0), (226 - tx0, 456 - ty0), (214 - tx0, 470 - ty0),
        (132 - tx0, 470 - ty0), (122 - tx0, 446 - ty0), (124 - tx0, 368 - ty0),
        (120 - tx0, 286 - ty0), (122 - tx0, 212 - ty0),
    ]
    tmask = Image.new('L', torso.size, 0)
    ImageDraw.Draw(tmask).polygon(t_poly, fill=255)
    clean_torso = Image.new('RGBA', torso.size, (0, 0, 0, 0))
    clean_torso.paste(torso, (0, 0), tmask)

    # Clean tiny dark folder/armhole wedge on lower-left cream blouse (x=120..146, y=336..368)
    fill_poly_with_texture(clean_torso, [
        (120 - tx0, 336 - ty0), (144 - tx0, 342 - ty0),
        (140 - tx0, 368 - ty0), (122 - tx0, 368 - ty0),
    ], cream_tile)
    # Restore real teal pleated waistband where red folder overlapped (x=122..172, y=382..470)
    waist_fill = lineup.crop((170, 382, 222, 470)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    fmask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(fmask).polygon([
        (120 - tx0, 382 - ty0), (170 - tx0, 382 - ty0), (168 - tx0, 470 - ty0),
        (132 - tx0, 470 - ty0), (120 - tx0, 446 - ty0),
    ], fill=255)
    tmp_fill = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    tmp_fill.paste(waist_fill, (120 - tx0, 382 - ty0))
    clean_torso.paste(tmp_fill, (0, 0), fmask)
    belt_patch = lineup.crop((168, 362, 214, 388))
    bmask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(bmask).polygon([
        (122 - tx0, 364 - ty0), (170 - tx0, 364 - ty0), (170 - tx0, 388 - ty0), (120 - tx0, 388 - ty0),
    ], fill=255)
    tmp_belt = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    tmp_belt.paste(belt_patch, (124 - tx0, 364 - ty0))
    clean_torso.paste(tmp_belt, (0, 0), bmask)

    clean_torso = add_ink_outline(clean_torso, radius=2, skip_bottom_px=24)
    parts['torso'] = (clean_torso, {
        'hipX': round(174 - tx0, 2), 'hipY': round(464 - ty0, 2),
        'scaleX': 0.525, 'scaleY': 0.535,
    })

    # 2) PELVIS BRIDGE
    pelv, pcx, pcy = build_pelvis_bridge(teal_tile, (22, 46, 46), 92, 74)
    parts['pelvis'] = (pelv, {'cx': pcx, 'cy': pcy, 'scale': 0.58})

    # 3) UPPER ARM SLEEVE (clean rolled cream blouse sleeve, zero red dot!)
    up_base, ux, uy, ulen = build_01_rolled_sleeve(cream_tile)
    parts['upper_near'] = (up_base, {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.56})
    parts['upper_far'] = (darken_far(up_base, 0.76), {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.56})

    # 4) FOREARM + SLIM DRESS WRISTWATCH (borderless elbow & wrist!)
    fore_near, fx, fy, flen = build_textured_forearm(
        skin_tile, (198, 92, 36), (255, 206, 122),
        out_w=38, out_h=152, top_r=15.5, bot_r=10.5, watch_style='slim',
    )
    fore_far_base, ffx, ffy, fflen = build_textured_forearm(
        skin_tile, (198, 92, 36), (255, 206, 122),
        out_w=38, out_h=152, top_r=15.5, bot_r=10.5, watch_style=None,
    )
    parts['fore_near'] = (fore_near, {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.53})
    parts['fore_far'] = (darken_far(fore_far_base, 0.77), {'px': round(ffx, 2), 'py': round(ffy, 2), 'len': round(fflen, 2), 'wScale': 0.53})

    # 5) THIGH (sleek tailored forest-teal trousers, zero zebra stripes!)
    th_base, thx, thy, thlen = build_trouser_thigh(
        teal_tile, (20, 44, 44), (56, 102, 98),
        out_w=72, out_h=236, top_r=31, bot_r=24, pad=12,
    )
    parts['thigh_near'] = (th_base, {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.58})
    parts['thigh_far'] = (darken_far(th_base, 0.72), {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.58})

    # 6) SHIN: Tailored cropped teal cuff + articulated slender bare ankle!
    sh_base, shx, shy, shlen = build_trouser_shin(
        teal_tile, (20, 44, 44), (56, 102, 98),
        out_w=64, out_h=204, top_r=24, bot_r=19.5,
        cropped_ankle_skin=(skin_tile, (198, 92, 36), 28, 12.0),
        pad=12,
    )
    parts['shin_near'] = (sh_base, {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen, 2), 'wScale': 0.58})
    parts['shin_far'] = (darken_far(sh_base, 0.74), {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen, 2), 'wScale': 0.58})

    # 7) SLEEK SIDE-PROFILE BLACK PENNY LOAFER (flush y=+19, graceful proportion!)
    shoe_near, sx, sy, sscale = build_side_shoe('loafer_01', cream_tile)
    parts['shoe_near'] = (shoe_near, {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})
    parts['shoe_far'] = (darken_far(shoe_near, 0.74), {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})

    return parts


def extract_02_parts(lineup: Image.Image):
    """02 Commuter: surgically cleaned real polo torso (zero orange wrist!) + clean khaki chinos + cream sneaker."""
    parts = {}
    polo_tile = make_seamless_tile(lineup, (458, 284, 476, 302))
    khaki_tile = make_seamless_tile(lineup, (441, 512, 459, 530))
    skin_tile = make_seamless_tile(lineup, (352, 345, 368, 361))

    # 1) TORSO (clean athletic back curve, zero orange pocket-hand scrap, zero hunchback!)
    tx0, ty0, tx1, ty1 = 388, 148, 540, 468
    torso = remove_cyan_rim(lineup.crop((tx0, ty0, tx1, ty1)))
    t_poly = [
        (418 - tx0, 152 - ty0), (474 - tx0, 160 - ty0), (506 - tx0, 192 - ty0),
        (534 - tx0, 248 - ty0), (534 - tx0, 320 - ty0), (526 - tx0, 382 - ty0),
        (530 - tx0, 424 - ty0), (528 - tx0, 464 - ty0), (408 - tx0, 464 - ty0),
        (402 - tx0, 412 - ty0), (402 - tx0, 364 - ty0), (400 - tx0, 276 - ty0),
        (400 - tx0, 186 - ty0),
    ]
    tmask = Image.new('L', torso.size, 0)
    ImageDraw.Draw(tmask).polygon(t_poly, fill=255)
    clean_torso = Image.new('RGBA', torso.size, (0, 0, 0, 0))
    clean_torso.paste(torso, (0, 0), tmask)

    # Erase ANY trace of the orange wrist/hand on lower-left waist (x=398..424, y=360..424)
    # 1a) Dark-teal polo hem at y=354..394
    polo_sh = make_tinted_grain_tile(polo_tile, (24, 50, 50))
    fill_poly_with_texture(clean_torso, [
        (400 - tx0, 350 - ty0), (426 - tx0, 350 - ty0),
        (424 - tx0, 396 - ty0), (400 - tx0, 396 - ty0),
    ], polo_sh)
    # 1b) Real black leather belt continuation at y=394..416
    belt_src = lineup.crop((432, 392, 460, 416))
    bmask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(bmask).polygon([
        (401 - tx0, 392 - ty0), (432 - tx0, 392 - ty0),
        (432 - tx0, 416 - ty0), (402 - tx0, 416 - ty0),
    ], fill=255)
    tmp_b = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    tmp_b.paste(belt_src, (402 - tx0, 392 - ty0))
    clean_torso.paste(tmp_b, (0, 0), bmask)
    # 1c) Clean pleated khaki hip fill at y=414..466
    pocket_fill = lineup.crop((444, 414, 492, 466)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    pmask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(pmask).polygon([
        (402 - tx0, 414 - ty0), (438 - tx0, 414 - ty0),
        (434 - tx0, 464 - ty0), (406 - tx0, 464 - ty0),
    ], fill=255)
    tmp_p = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    tmp_p.paste(pocket_fill, (400 - tx0, 414 - ty0))
    clean_torso.paste(tmp_p, (0, 0), pmask)

    clean_torso = add_ink_outline(clean_torso, radius=2, skip_bottom_px=22)
    parts['torso'] = (clean_torso, {
        'hipX': round(464 - tx0, 2), 'hipY': round(456 - ty0, 2),
        'scaleX': 0.530, 'scaleY': 0.535,
    })

    # 2) PELVIS BRIDGE
    pelv, pcx, pcy = build_pelvis_bridge(khaki_tile, (136, 94, 52), 102, 82)
    parts['pelvis'] = (pelv, {'cx': pcx, 'cy': pcy, 'scale': 0.62})

    # 3) UPPER ARM: crisp dark-teal polo short sleeve with cream cuff stripe + sculpted bare bicep!
    up_base, ux, uy, ulen = build_short_sleeve_upper_arm(
        polo_tile, (20, 44, 46), (56, 102, 98),
        skin_tile, (194, 88, 34), (255, 204, 118),
        sleeve_w_half=32.0, bicep_top_r=20.0, elbow_r=17.5,
        cuff_stripe_rgb=(245, 224, 178), badge_crop=None,
    )
    parts['upper_near'] = (up_base, {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.58})
    parts['upper_far'] = (darken_far(up_base, 0.76), {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.58})

    # 4) FOREARM + COMMUTER WRISTWATCH (borderless elbow & wrist!)
    fore_near, fx, fy, flen = build_textured_forearm(
        skin_tile, (194, 88, 34), (255, 204, 118),
        out_w=46, out_h=158, top_r=18.5, bot_r=12.5, watch_style='sport',
    )
    fore_far_base, ffx, ffy, fflen = build_textured_forearm(
        skin_tile, (194, 88, 34), (255, 204, 118),
        out_w=46, out_h=158, top_r=18.5, bot_r=12.5, watch_style=None,
    )
    parts['fore_near'] = (fore_near, {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.55})
    parts['fore_far'] = (darken_far(fore_far_base, 0.77), {'px': round(ffx, 2), 'py': round(ffy, 2), 'len': round(fflen, 2), 'wScale': 0.55})

    # 5) THIGH (relaxed pleated khaki chinos — ZERO zebra stripes!)
    th_base, thx, thy, thlen = build_trouser_thigh(
        khaki_tile, (138, 96, 54), (222, 178, 120),
        out_w=82, out_h=240, top_r=36, bot_r=28, pad=12,
    )
    parts['thigh_near'] = (th_base, {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.60})
    parts['thigh_far'] = (darken_far(th_base, 0.73), {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.60})

    # 6) SHIN: Crisp khaki cuff ending cleanly AT sneaker collar (NEVER piercing ground in squat!)
    sh_base, shx, shy, shlen = build_trouser_shin(
        khaki_tile, (138, 96, 54), (222, 178, 120),
        out_w=72, out_h=224, top_r=28, bot_r=22,
        cropped_ankle_skin=None, pad=12,
    )
    # Use shlen + 4 so cuff sits neatly at y = -2..0 right over sneaker collar!
    parts['shin_near'] = (sh_base, {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 6, 2), 'wScale': 0.59})
    parts['shin_far'] = (darken_far(sh_base, 0.74), {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 6, 2), 'wScale': 0.59})

    # 7) CRISP SIDE-PROFILE CREAM SNEAKER (fully visible below khaki hem, flush at y=+19!)
    shoe_near, sx, sy, sscale = build_side_shoe('sneaker_02', khaki_tile)
    parts['shoe_near'] = (shoe_near, {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})
    parts['shoe_far'] = (darken_far(shoe_near, 0.75), {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})

    return parts


def extract_05_parts(lineup: Image.Image):
    """05 Transit Security Guard: surgically cleaned vest torso + real shield sleeve + combat boot."""
    parts = {}
    shirt_tile = make_seamless_tile(lineup, (1266, 275, 1280, 289))
    vest_tile = make_seamless_tile(lineup, (1380, 317, 1398, 335))
    navy_tile = make_seamless_tile(lineup, (1360, 514, 1378, 532))
    skin_tile = make_seamless_tile(lineup, (1230, 326, 1246, 342))

    # 1) TORSO (erased back cream sleeve strip, smoothed collar shoulder line, erased right sliver!)
    tx0, ty0, tx1, ty1 = 1288, 152, 1466, 502
    torso = remove_cyan_rim(lineup.crop((tx0, ty0, tx1, ty1)))
    t_poly = [
        (1322 - tx0, 156 - ty0), (1396 - tx0, 170 - ty0), (1440 - tx0, 206 - ty0),
        (1454 - tx0, 276 - ty0), (1454 - tx0, 386 - ty0), (1458 - tx0, 444 - ty0),
        (1446 - tx0, 496 - ty0), (1314 - tx0, 496 - ty0), (1298 - tx0, 456 - ty0),
        (1302 - tx0, 382 - ty0), (1314 - tx0, 314 - ty0), (1320 - tx0, 250 - ty0),
        (1312 - tx0, 198 - ty0), (1306 - tx0, 176 - ty0),
    ]
    tmask = Image.new('L', torso.size, 0)
    ImageDraw.Draw(tmask).polygon(t_poly, fill=255)
    clean_torso = Image.new('RGBA', torso.size, (0, 0, 0, 0))
    clean_torso.paste(torso, (0, 0), tmask)

    # Clean ANY stray cream sleeve pixels along back vest edge (x=1304..1326, y=184..314) with dark navy vest!
    vest_sh = make_tinted_grain_tile(vest_tile, (36, 35, 44))
    px = clean_torso.load()
    for yy in range(184 - ty0, 326 - ty0):
        for xx in range(1300 - tx0, 1334 - tx0):
            r, g, b, a = px[xx, yy]
            if a > 80 and r > 135 and g > 115 and b > 95:
                # Replace stray cream sleeve pixel along back armhole with textured navy vest
                px[xx, yy] = vest_sh.getpixel((xx % vest_sh.width, yy % vest_sh.height))
    # Clean stray cream/skin sliver on far-right chest edge (x=1444..1458, y=260..420)
    for yy in range(255 - ty0, 425 - ty0):
        for xx in range(1442 - tx0, 1459 - tx0):
            r, g, b, a = px[xx, yy]
            if a > 80 and (r > 120 and g > 85 and (yy > 350 - ty0 or b < 120)):
                px[xx, yy] = vest_sh.getpixel((xx % vest_sh.width, yy % vest_sh.height))

    clean_torso = add_ink_outline(clean_torso, radius=2, skip_bottom_px=24)
    parts['torso'] = (clean_torso, {
        'hipX': round(1378 - tx0, 2), 'hipY': round(486 - ty0, 2),
        'scaleX': 0.538, 'scaleY': 0.525,
    })

    # 2) PELVIS BRIDGE
    pelv, pcx, pcy = build_pelvis_bridge(navy_tile, (30, 29, 38), 110, 88)
    parts['pelvis'] = (pelv, {'cx': pcx, 'cy': pcy, 'scale': 0.64})

    # 3) UPPER ARM: crisp cream uniform short sleeve + REAL extracted dark-navy shield emblem + bare bicep!
    raw_badge = remove_cyan_rim(lineup.crop((1232, 224, 1280, 292)))
    # Mask shield strictly to the shield contour (zero adjacent dark fold!)
    bmask = Image.new('L', raw_badge.size, 0)
    ImageDraw.Draw(bmask).polygon([
        (20, 2), (45, 14), (40, 44), (17, 65), (2, 50), (3, 18),
    ], fill=255)
    shield_badge = Image.new('RGBA', raw_badge.size, (0, 0, 0, 0))
    shield_badge.paste(raw_badge, (0, 0), bmask)

    up_base, ux, uy, ulen = build_short_sleeve_upper_arm(
        shirt_tile, (204, 166, 124), (255, 232, 192),
        skin_tile, (190, 86, 32), (255, 200, 114),
        sleeve_w_half=36.0, bicep_top_r=22.5, elbow_r=19.5,
        cuff_stripe_rgb=None, badge_crop=shield_badge,
    )
    parts['upper_near'] = (up_base, {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.61})
    parts['upper_far'] = (darken_far(up_base, 0.76), {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.61})

    # 4) FOREARM (sturdy bare forearm, borderless elbow & wrist!)
    fore_near, fx, fy, flen = build_textured_forearm(
        skin_tile, (190, 86, 32), (255, 200, 114),
        out_w=52, out_h=164, top_r=21.0, bot_r=14.0, watch_style=None,
    )
    parts['fore_near'] = (fore_near, {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.58})
    parts['fore_far'] = (darken_far(fore_near, 0.76), {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.58})

    # 5) THIGH (sturdy tactical navy uniform trousers — ZERO zebra stripes!)
    th_base, thx, thy, thlen = build_trouser_thigh(
        navy_tile, (28, 28, 36), (74, 74, 88),
        out_w=90, out_h=242, top_r=39, bot_r=31, pad=12,
    )
    parts['thigh_near'] = (th_base, {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.62})
    parts['thigh_far'] = (darken_far(th_base, 0.73), {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.62})

    # 6) SHIN: Crisp navy uniform cuff draping neatly over combat boot shaft!
    sh_base, shx, shy, shlen = build_trouser_shin(
        navy_tile, (28, 28, 36), (74, 74, 88),
        out_w=80, out_h=222, top_r=31, bot_r=24.5,
        cropped_ankle_skin=None, pad=12,
    )
    parts['shin_near'] = (sh_base, {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 12, 2), 'wScale': 0.62})
    parts['shin_far'] = (darken_far(sh_base, 0.73), {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 12, 2), 'wScale': 0.62})

    # 7) RUGGED SIDE-PROFILE BLACK COMBAT BOOT (flush at y=+20!)
    shoe_near, sx, sy, sscale = build_side_shoe('boot_05', navy_tile)
    parts['shoe_near'] = (shoe_near, {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})
    parts['shoe_far'] = (darken_far(shoe_near, 0.74), {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})

    return parts


def extract_03_parts(lineup: Image.Image):
    """03 Elderly Shopkeeper (R05): red plaid overshirt + white undershirt + dark trousers + brown sandals."""
    parts = {}
    plaid_tile = make_seamless_tile(lineup, (684, 334, 698, 348))
    pant_tile = make_seamless_tile(lineup, (742, 668, 760, 686))
    skin_tile = make_seamless_tile(lineup, (669, 435, 683, 449))

    # 1) TORSO (clean open red plaid overshirt + white singlet undershirt + dark waistband, zero bag strap/far arm!)
    tx0, ty0, tx1, ty1 = 686, 198, 868, 560
    torso = remove_cyan_rim(lineup.crop((tx0, ty0, tx1, ty1)))
    t_poly = [
        (726 - tx0, 206 - ty0), (778 - tx0, 206 - ty0), (804 - tx0, 224 - ty0),
        (834 - tx0, 260 - ty0), (848 - tx0, 326 - ty0), (850 - tx0, 386 - ty0),
        (854 - tx0, 456 - ty0), (852 - tx0, 550 - ty0), (714 - tx0, 550 - ty0),
        (706 - tx0, 480 - ty0), (702 - tx0, 390 - ty0), (702 - tx0, 300 - ty0),
        (708 - tx0, 226 - ty0),
    ]
    tmask = Image.new('L', torso.size, 0)
    ImageDraw.Draw(tmask).polygon(t_poly, fill=255)
    clean_torso = Image.new('RGBA', torso.size, (0, 0, 0, 0))
    clean_torso.paste(torso, (0, 0), tmask)

    # Restore continuous back plaid panel along left back/hip where cuff & canvas bag strap overlapped (x=698..740, y=332..552)
    plaid_patch = remove_cyan_rim(lineup.crop((738, 332, 774, 502)))
    pmask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(pmask).polygon([
        (698 - tx0, 336 - ty0), (736 - tx0, 336 - ty0), (736 - tx0, 502 - ty0), (704 - tx0, 502 - ty0),
    ], fill=255)
    tmp_p = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    tmp_p.paste(plaid_patch, (698 - tx0, 332 - ty0))
    clean_torso.paste(tmp_p, (0, 0), Image.composite(pmask, Image.new('L', clean_torso.size, 0), tmask))

    # Restore clean dark trouser waistband along bottom-left corner where bag strap crossed (x=706..740, y=502..552)
    pant_patch = lineup.crop((742, 502, 774, 552))
    wmask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(wmask).polygon([
        (704 - tx0, 502 - ty0), (738 - tx0, 502 - ty0), (738 - tx0, 552 - ty0), (712 - tx0, 552 - ty0),
    ], fill=255)
    tmp_w = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    tmp_w.paste(pant_patch, (706 - tx0, 502 - ty0))
    clean_torso.paste(tmp_w, (0, 0), Image.composite(wmask, Image.new('L', clean_torso.size, 0), tmask))

    clean_torso = add_ink_outline(clean_torso, radius=2, skip_bottom_px=22)
    parts['torso'] = (clean_torso, {
        'hipX': round(780 - tx0, 2), 'hipY': round(542 - ty0, 2),
        'scaleX': 0.478, 'scaleY': 0.480,
    })

    # 2) PELVIS BRIDGE
    pelv, pcx, pcy = build_pelvis_bridge(pant_tile, (28, 28, 34), 104, 84)
    parts['pelvis'] = (pelv, {'cx': pcx, 'cy': pcy, 'scale': 0.61})

    # 3) UPPER ARM: crisp plaid overshirt short sleeve + bare muscular older bicep
    up_base, ux, uy, ulen = build_short_sleeve_upper_arm(
        plaid_tile, (104, 42, 26), (214, 118, 84),
        skin_tile, (186, 84, 32), (252, 200, 114),
        sleeve_w_half=33.0, bicep_top_r=19.5, elbow_r=17.0,
        cuff_stripe_rgb=None, badge_crop=None, plaid_lines=True,
    )
    parts['upper_near'] = (up_base, {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.56})
    parts['upper_far'] = (darken_far(up_base, 0.76), {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.56})

    # 4) FOREARM (bare weathered forearm, borderless elbow & wrist)
    fore_near, fx, fy, flen = build_textured_forearm(
        skin_tile, (186, 84, 32), (252, 200, 114),
        out_w=44, out_h=152, top_r=18.0, bot_r=12.0, watch_style=None,
    )
    parts['fore_near'] = (fore_near, {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.54})
    parts['fore_far'] = (darken_far(fore_near, 0.76), {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.54})

    # 5) THIGH (dark slate shopkeeper trousers)
    th_base, thx, thy, thlen = build_trouser_thigh(
        pant_tile, (28, 28, 34), (84, 82, 92),
        out_w=82, out_h=228, top_r=36, bot_r=28, pad=12,
    )
    parts['thigh_near'] = (th_base, {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.59})
    parts['thigh_far'] = (darken_far(th_base, 0.73), {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.59})

    # 6) SHIN (dark trouser cuff stopping cleanly above open ankle for leather sandals!)
    sh_base, shx, shy, shlen = build_trouser_shin(
        pant_tile, (28, 28, 34), (84, 82, 92),
        out_w=72, out_h=202, top_r=28, bot_r=22.5,
        cropped_ankle_skin=(skin_tile, (186, 84, 32), 18, 12.0), pad=12,
    )
    parts['shin_near'] = (sh_base, {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 3, 2), 'wScale': 0.58})
    parts['shin_far'] = (darken_far(sh_base, 0.73), {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 3, 2), 'wScale': 0.58})

    # 7) BROWN LEATHER OPEN SANDALS OVER BARE FOOT (flush y=+18)
    shoe_near, sx, sy, sscale = build_side_shoe('sandal_03', skin_tile)
    parts['shoe_near'] = (shoe_near, {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})
    parts['shoe_far'] = (darken_far(shoe_near, 0.75), {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})

    return parts


def extract_04_parts(lineup: Image.Image):
    """04 Schoolboy (R04): clean white uniform shirt + yellow backpack + shorts + bare knees + white socks + school shoes."""
    parts = {}
    shirt_tile = make_seamless_tile(lineup, (1068, 517, 1082, 531))
    shorts_tile = make_seamless_tile(lineup, (1053, 664, 1069, 680))
    pack_tile = make_seamless_tile(lineup, (967, 582, 981, 596))
    skin_tile = make_seamless_tile(lineup, (1080, 761, 1094, 775))
    sock_tile = make_seamless_tile(lineup, (1079, 876, 1089, 886))

    # 1) TORSO: surgically cleaned white shirt + yellow backpack & strap + black belt, ZERO Idle fists/arm!
    tx0, ty0, tx1, ty1 = 944, 382, 1110, 636
    torso = remove_cyan_rim(lineup.crop((tx0, ty0, tx1, ty1)))
    t_poly = [
        (1012 - tx0, 390 - ty0), (1076 - tx0, 390 - ty0), (1085 - tx0, 424 - ty0),
        (1082 - tx0, 456 - ty0), (1083 - tx0, 498 - ty0), (1094 - tx0, 536 - ty0), (1094 - tx0, 580 - ty0),
        (1090 - tx0, 626 - ty0), (1014 - tx0, 626 - ty0), (1004 - tx0, 594 - ty0),
        (964 - tx0, 620 - ty0), (950 - tx0, 560 - ty0), (954 - tx0, 480 - ty0),
        (978 - tx0, 422 - ty0),
    ]
    tmask = Image.new('L', torso.size, 0)
    ImageDraw.Draw(tmask).polygon(t_poly, fill=255)
    clean_torso = Image.new('RGBA', torso.size, (0, 0, 0, 0))
    clean_torso.paste(torso, (0, 0), tmask)

    # 1a) Replace Idle near sleeve & forearm/fist occlusion across white shirt chest (x=978..1084, y=432..542)
    shirt_sh = make_tinted_grain_tile(shirt_tile, (192, 198, 212))
    shirt_patch = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    shirt_mask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(shirt_mask).polygon([
        (980 - tx0, 434 - ty0), (1086 - tx0, 434 - ty0),
        (1090 - tx0, 534 - ty0), (1010 - tx0, 540 - ty0), (980 - tx0, 524 - ty0),
    ], fill=255)
    shirt_fill = fill_with_tile(clean_torso.size, shirt_tile)
    fill_poly_with_texture(shirt_fill, [
        (978 - tx0, 432 - ty0), (1030 - tx0, 432 - ty0),
        (1022 - tx0, 544 - ty0), (978 - tx0, 544 - ty0),
    ], shirt_sh)
    # Crisp shirt button placket + vertical fold crease on sunlit front
    sd_p = ImageDraw.Draw(shirt_fill)
    sd_p.line([(1062 - tx0, 436 - ty0), (1066 - tx0, 558 - ty0)], fill=(154, 158, 170, 220), width=2)
    sd_p.line([(1022 - tx0, 495 - ty0), (1048 - tx0, 532 - ty0)], fill=INK, width=2)
    shirt_patch.paste(shirt_fill, (0, 0), Image.composite(shirt_mask, Image.new('L', clean_torso.size, 0), tmask))
    clean_torso.alpha_composite(shirt_patch)

    # 1b) Paint continuous back yellow backpack body (x=954..996) + continuous front shoulder strap over cleaned shirt!
    pack_sh = make_tinted_grain_tile(pack_tile, (204, 136, 12))
    pack_hi = make_tinted_grain_tile(pack_tile, (255, 224, 96))
    strap_layer = fill_with_tile(clean_torso.size, pack_tile)
    fill_poly_with_texture(strap_layer, [
        (952 - tx0, 460 - ty0), (986 - tx0, 460 - ty0), (998 - tx0, 546 - ty0), (952 - tx0, 546 - ty0),
    ], pack_sh)
    fill_poly_with_texture(strap_layer, [
        (1012 - tx0, 412 - ty0), (1026 - tx0, 412 - ty0), (1042 - tx0, 476 - ty0), (1030 - tx0, 476 - ty0),
    ], pack_hi)
    strap_mask = Image.new('L', clean_torso.size, 0)
    smd = ImageDraw.Draw(strap_mask)
    # Clean left side of backpack body where sleeve overlapped (x=964..996, y=444..528)
    smd.polygon([
        (962 - tx0, 444 - ty0), (994 - tx0, 444 - ty0),
        (1002 - tx0, 534 - ty0), (962 - tx0, 534 - ty0),
    ], fill=255)
    # Continuous curved diagonal shoulder strap without fist gap!
    smd.polygon([
        (1004 - tx0, 414 - ty0), (1022 - tx0, 410 - ty0),
        (1042 - tx0, 472 - ty0), (1030 - tx0, 518 - ty0), (1002 - tx0, 548 - ty0),
        (990 - tx0, 538 - ty0), (1016 - tx0, 504 - ty0), (1022 - tx0, 472 - ty0),
    ], fill=255)
    pack_patch = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    pack_patch.paste(strap_layer, (0, 0), Image.composite(strap_mask, Image.new('L', clean_torso.size, 0), tmask))
    clean_torso.alpha_composite(pack_patch)
    # Crisp ink outline borders for restored backpack strap
    ctd = ImageDraw.Draw(clean_torso)
    ctd.line([(1022 - tx0, 410 - ty0), (1042 - tx0, 472 - ty0), (1030 - tx0, 518 - ty0), (1002 - tx0, 548 - ty0)], fill=INK, width=2)
    ctd.line([(1004 - tx0, 414 - ty0), (1022 - tx0, 472 - ty0), (1016 - tx0, 504 - ty0), (990 - tx0, 538 - ty0)], fill=INK, width=2)

    # Restore clean untouched collar edges on top of strap (y=390..436)
    collar_crop = remove_cyan_rim(lineup.crop((1012, 390, 1088, 438)))
    cmask = Image.new('L', clean_torso.size, 0)
    ImageDraw.Draw(cmask).polygon([
        (1012 - tx0, 390 - ty0), (1088 - tx0, 390 - ty0),
        (1086 - tx0, 436 - ty0), (1012 - tx0, 436 - ty0),
    ], fill=255)
    tmp_c = Image.new('RGBA', clean_torso.size, (0, 0, 0, 0))
    tmp_c.paste(collar_crop, (1012 - tx0, 390 - ty0))
    clean_torso.paste(tmp_c, (0, 0), Image.composite(cmask, Image.new('L', clean_torso.size, 0), tmask))

    clean_torso = add_ink_outline(clean_torso, radius=2, skip_bottom_px=18)
    parts['torso'] = (clean_torso, {
        'hipX': round(1054 - tx0, 2), 'hipY': round(614 - ty0, 2),
        'scaleX': 0.495, 'scaleY': 0.515,
    })

    # 2) PELVIS BRIDGE (navy school shorts hip core)
    pelv, pcx, pcy = build_pelvis_bridge(shorts_tile, (26, 30, 44), 86, 70)
    parts['pelvis'] = (pelv, {'cx': pcx, 'cy': pcy, 'scale': 0.58})

    # 3) UPPER ARM (crisp white uniform short sleeve + slender bare child bicep)
    up_base, ux, uy, ulen = build_short_sleeve_upper_arm(
        shirt_tile, (182, 186, 198), (252, 250, 245),
        skin_tile, (188, 86, 32), (255, 204, 120),
        sleeve_w_half=25.5, bicep_top_r=15.0, elbow_r=13.2,
        cuff_stripe_rgb=None, badge_crop=None,
    )
    parts['upper_near'] = (up_base, {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.55})
    parts['upper_far'] = (darken_far(up_base, 0.76), {'px': round(ux, 2), 'py': round(uy, 2), 'len': round(ulen, 2), 'wScale': 0.55})

    # 4) FOREARM (slender bare child forearm, borderless elbow & wrist)
    fore_near, fx, fy, flen = build_textured_forearm(
        skin_tile, (188, 86, 32), (255, 204, 120),
        out_w=34, out_h=142, top_r=14.0, bot_r=9.8, watch_style=None,
    )
    parts['fore_near'] = (fore_near, {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.53})
    parts['fore_far'] = (darken_far(fore_near, 0.76), {'px': round(fx, 2), 'py': round(fy, 2), 'len': round(flen, 2), 'wScale': 0.53})

    # 5) THIGH (navy school shorts upper ~65% + bare lower thigh & knee dome!)
    th_base, thx, thy, thlen = build_shorts_thigh(
        shorts_tile, (26, 30, 44), (66, 74, 96),
        skin_tile, (188, 86, 32), (255, 204, 120),
        out_w=76, out_h=216, top_r=31.0, hem_r=28.0, knee_r=17.0,
        shorts_frac=0.65, pad=12,
    )
    parts['thigh_near'] = (th_base, {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.56})
    parts['thigh_far'] = (darken_far(th_base, 0.73), {'px': round(thx, 2), 'py': round(thy, 2), 'len': round(thlen, 2), 'wScale': 0.56})

    # 6) SHIN (bare boy calf top half + white ribbed school sock bottom half!)
    sh_base, shx, shy, shlen = build_sock_shin(
        skin_tile, (188, 86, 32), (255, 204, 120),
        sock_tile, (194, 190, 182),
        out_w=66, out_h=212, top_r=16.5, ankle_r=11.5,
        sock_frac=0.52, pad=12,
    )
    parts['shin_near'] = (sh_base, {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 4, 2), 'wScale': 0.55})
    parts['shin_far'] = (darken_far(sh_base, 0.74), {'px': round(shx, 2), 'py': round(shy, 2), 'len': round(shlen + 4, 2), 'wScale': 0.55})

    # 7) GLOSSY BLACK THAI STUDENT SCHOOL SHOE (flush y=+16)
    shoe_near, sx, sy, sscale = build_side_shoe('school_04', shorts_tile)
    parts['shoe_near'] = (shoe_near, {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})
    parts['shoe_far'] = (darken_far(shoe_near, 0.74), {'ax': round(sx, 2), 'ay': round(sy, 2), 'scale': round(sscale, 4)})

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
        ('03', extract_03_parts),
        ('04', extract_04_parts),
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
