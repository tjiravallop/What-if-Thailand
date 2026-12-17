"""Extract isolated authentic Zombie heads, reference silhouettes, and infected body sprites
from creative/phase_05/cast_f3/infected-01.png and creative/pose_rig/cast-bodies.webp into:
- creative/pose_rig/zombie-heads.webp & zombie-heads.json (Z01..Z05 head + ref sprites)
- creative/pose_rig/zombie-bodies.webp (exact layout of cast-bodies.json recolored to undead olive skin + grime)

Strictly separated from human cast-heads.webp / cast-bodies.webp! Pure PIL (no numpy).
"""
import colorsys
import json
import pathlib
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent
CAST = ROOT.parent / 'phase_05' / 'cast_f3'
INFECTED_SRC = CAST / 'infected-01.png'

# Seam paths from creative/phase_05/cast_f3/infected.js (seams[0]) isolating the 5 zombies cleanly.
def x_min_for(idx: int, y: int) -> int:
    if idx == 0:
        return 0
    if idx == 1:
        return 284 if y < 248 else 244
    if idx == 2:
        return 592 if y < 171 else (558 if y < 517 else 517)
    if idx == 3:
        return 924 if y < 311 else 853
    return 1156


def x_max_for(idx: int, y: int) -> int:
    if idx == 4:
        return 1536
    return x_min_for(idx + 1, y)


# Character specs calibrated from infected-01.png annotated grid & matched to cast-heads.json world scale.
ZOMBIE_HEADS = [
    {
        'id': 'Z01',
        'index': 0,
        'cast_ref_key': '01A_neutral',
        'ear': (164, 152),
        'poly': [
            (38, 38), (270, 38), (270, 236),
            (220, 236), (190, 198), (182, 182),
            (172, 166), (159, 166), (138, 196), (38, 196),
        ],
    },
    {
        'id': 'Z02',
        'index': 1,
        'cast_ref_key': '02A_neutral',
        'ear': (457, 114),
        'poly': [
            (348, 12), (588, 12), (588, 182),
            (532, 178), (496, 164), (470, 146),
            (463, 126), (447, 128), (434, 145), (348, 145),
        ],
    },
    {
        'id': 'Z03',
        'index': 2,
        'cast_ref_key': '03A_neutral',
        'ear': (796, 196),
        'poly': [
            (695, 95), (924, 95), (924, 272),
            (866, 270), (836, 254), (812, 228),
            (801, 212), (784, 210), (772, 194), (695, 194),
        ],
    },
    {
        'id': 'Z04',
        'index': 3,
        'cast_ref_key': '04A_neutral',
        'ear': (1036, 354),
        'poly': [
            (920, 240), (1148, 240), (1148, 412),
            (1092, 410), (1062, 392), (1046, 372),
            (1026, 369), (998, 366), (920, 366),
        ],
    },
    {
        'id': 'Z05',
        'index': 4,
        'cast_ref_key': '05A_neutral',
        'ear': (1376, 134),
        'poly': [
            (1285, 22), (1532, 22), (1532, 204),
            (1456, 202), (1426, 186), (1396, 162),
            (1382, 146), (1362, 148), (1345, 154), (1285, 154),
        ],
    },
]


def isolate_actor(src: Image.Image, idx: int) -> Image.Image:
    w, h = src.size
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    spx, opx = src.load(), out.load()
    for y in range(h):
        x0 = x_min_for(idx, y)
        x1 = x_max_for(idx, y)
        for x in range(x0, x1):
            px = spx[x, y]
            if px[3] > 0:
                opx[x, y] = px
    return out


def crop_trimmed(im: Image.Image, max_h: int = 340) -> Image.Image:
    bbox = im.getbbox()
    if not bbox:
        raise RuntimeError('Empty isolated zombie silhouette')
    cropped = im.crop(bbox)
    if cropped.height > max_h:
        nw = max(1, round(cropped.width * max_h / cropped.height))
        cropped = cropped.resize((nw, max_h), Image.Resampling.LANCZOS)
    return cropped


def extract_head(actor_img: Image.Image, poly: list, ear: tuple, ref_world_h: float):
    mask = Image.new('L', actor_img.size, 0)
    ImageDraw.Draw(mask).polygon(poly, fill=255)
    head = Image.new('RGBA', actor_img.size, (0, 0, 0, 0))
    head.paste(actor_img, (0, 0), mask)
    bbox = head.getbbox()
    if not bbox:
        raise RuntimeError('Empty zombie head mask')
    l, t, r, b = bbox
    l = max(0, l - 2); t = max(0, t - 2)
    r = min(actor_img.width, r + 2); b = min(actor_img.height, b + 2)
    cropped = head.crop((l, t, r, b))
    ex = ear[0] - l
    ey = ear[1] - t
    scale = round(ref_world_h / cropped.height, 4)
    return cropped, ex, ey, scale


def build_zombie_heads():
    src = Image.open(INFECTED_SRC).convert('RGBA')
    cast_heads = json.loads((ROOT / 'cast-heads.json').read_text(encoding='utf-8'))

    entries = []
    rects = {}
    for spec in ZOMBIE_HEADS:
        zid = spec['id']
        actor = isolate_actor(src, spec['index'])
        ref_im = crop_trimmed(actor, max_h=340)
        entries.append((f'{zid}_ref', ref_im, None))

        cm = cast_heads[spec['cast_ref_key']]
        ref_world_h = cm['h'] * cm['scale']
        head_im, ex, ey, sc = extract_head(actor, spec['poly'], spec['ear'], ref_world_h)
        entries.append((f'{zid}_head', head_im, (ex, ey, sc)))

    pad = 4
    max_w = 1040
    cx = cy = row_h = 0
    placed = []
    for key, im, extra in entries:
        if cx + im.width + pad > max_w:
            cx = 0
            cy += row_h + pad
            row_h = 0
        placed.append((key, im, cx, cy, extra))
        row_h = max(row_h, im.height)
        cx += im.width + pad

    atlas = Image.new('RGBA', (max_w, cy + row_h + pad), (0, 0, 0, 0))
    for key, im, x, y, extra in placed:
        atlas.paste(im, (x, y))
        info = {'x': x, 'y': y, 'w': im.width, 'h': im.height}
        if extra is not None:
            ex, ey, sc = extra
            info.update({'earX': round(ex, 2), 'earY': round(ey, 2), 'scale': sc})
        rects[key] = info

    atlas.save(ROOT / 'zombie-heads.webp', format='WEBP', lossless=True, method=6)
    (ROOT / 'zombie-heads.json').write_text(json.dumps(rects, separators=(',', ':')), encoding='utf-8')
    print(f'Saved zombie-heads.webp {atlas.size} with {len(rects)} entries')
    for spec in ZOMBIE_HEADS:
        zid = spec['id']
        print(' ', zid, rects[f'{zid}_head'], 'ref:', rects[f'{zid}_ref'])


def is_skin_pixel(key: str, lx: int, ly: int, w: int, h: int, R: int, G: int, B: int, hd: float, s: float, v: float) -> bool:
    """Surgical per-part detector distinguishing bare F3 human skin from tan/yellow/red/brown garments."""
    cid = key[:2]
    part = key[3:]
    # Preserve pure black ink / near-black shadows everywhere
    if max(R, G, B) < 42:
        return False

    if part == 'pelvis':
        return False
    if part in ('thigh_near', 'thigh_far'):
        # 04 schoolboy shorts end above bare thigh/knee skin (ly >= 150)
        return cid == '04' and ly >= 148 and 14 <= hd <= 37 and s >= 0.45 and v >= 0.44
    if part in ('shoe_near', 'shoe_far'):
        # Only 03 open leather sandals show bare arch skin; straps & sole are darker (v < 0.64)
        return cid == '03' and 17 <= hd <= 37 and s >= 0.50 and v >= 0.66
    if part in ('fore_near', 'fore_far'):
        return 13 <= hd <= 37 and s >= 0.48 and v >= 0.44
    if part in ('upper_near', 'upper_far'):
        if cid == '01':
            return False  # full rolled cream sleeve
        if cid == '03':
            return ly >= h * 0.42 and 14 <= hd <= 37 and s >= 0.48 and v >= 0.44
        return 14 <= hd <= 37 and s >= 0.48 and v >= 0.44
    if part in ('shin_near', 'shin_far'):
        if cid == '01':
            return ly >= h * 0.72 and 14 <= hd <= 37 and s >= 0.48 and v >= 0.44
        if cid == '03':
            return ly >= h * 0.74 and 14 <= hd <= 37 and s >= 0.48 and v >= 0.44
        if cid == '04':
            return ly <= h * 0.70 and 14 <= hd <= 37 and s >= 0.48 and v >= 0.44
        return False  # 02 chinos & 05 trousers reach ankle/boot
    if part == 'torso':
        # Restrict strictly to collar V neck wedge (preserving 01 red lanyard, 03 red plaid, 04 yellow backpack)
        if cid == '01':
            return ly <= 88 and 46 <= lx <= 98 and 24 <= hd <= 38 and s >= 0.46 and v >= 0.50
        if cid == '02':
            return ly <= 80 and 50 <= lx <= 104 and 15 <= hd <= 38 and s >= 0.45 and v >= 0.45
        if cid == '03':
            return ly <= 78 and 66 <= lx <= 126 and 25 <= hd <= 38 and s >= 0.45 and v >= 0.55
        if cid == '04':
            return ly <= 58 and 92 <= lx <= 140 and 16 <= hd <= 38 and s >= 0.45 and v >= 0.48
        if cid == '05':
            return ly <= 32 and 70 <= lx <= 104 and 15 <= hd <= 38 and s >= 0.45 and v >= 0.45
        return False
    return False


def build_zombie_bodies():
    atlas = Image.open(ROOT / 'cast-bodies.webp').convert('RGBA')
    rects = json.loads((ROOT / 'cast-bodies.json').read_text(encoding='utf-8'))
    out = atlas.copy()
    px = out.load()

    skin_px = cloth_px = 0
    for key, r in rects.items():
        rx, ry, rw, rh = r['x'], r['y'], r['w'], r['h']
        for ly in range(rh):
            gy = ry + ly
            if gy < 0 or gy >= out.height:
                continue
            for lx in range(rw):
                gx = rx + lx
                if gx < 0 or gx >= out.width:
                    continue
                R, G, B, A = px[gx, gy]
                if A < 15 or max(R, G, B) < 38:
                    continue
                h, s, v = colorsys.rgb_to_hsv(R / 255.0, G / 255.0, B / 255.0)
                hd = h * 360.0
                if is_skin_pixel(key, lx, ly, rw, rh, R, G, B, hd, s, v):
                    # Map healthy orange skin to infected-01.png olive-gold (#c2a556 / #d2b768 / #7d6d3b)
                    nh = 49.0 + (hd - 26.0) * 0.25
                    nh = max(44.0, min(55.0, nh)) / 360.0
                    ns = max(0.32, min(0.62, s * 0.62))
                    nv = max(0.36, min(0.86, v * 0.88))
                    nr, ng, nb = colorsys.hsv_to_rgb(nh, ns, nv)
                    px[gx, gy] = (int(nr * 255), int(ng * 255), int(nb * 255), A)
                    skin_px += 1
                elif v > 0.14:
                    # Subtle undead cloth grime & cool-olive desaturation matching infected-01.png
                    nr = max(0, min(255, int((R * 0.84 + 0.16 * (0.299 * R + 0.587 * G + 0.114 * B)) * 0.90)))
                    ng = max(0, min(255, int((G * 0.86 + 0.14 * (0.299 * R + 0.587 * G + 0.114 * B)) * 0.93)))
                    nb = max(0, min(255, int((B * 0.82 + 0.18 * (0.299 * R + 0.587 * G + 0.114 * B)) * 0.86)))
                    px[gx, gy] = (nr, ng, nb, A)
                    cloth_px += 1

    out.save(ROOT / 'zombie-bodies.webp', format='WEBP', lossless=True, method=6)
    print(f'Saved zombie-bodies.webp {out.size}: {skin_px} skin px -> olive, {cloth_px} cloth px weathered')


if __name__ == '__main__':
    build_zombie_heads()
    build_zombie_bodies()
