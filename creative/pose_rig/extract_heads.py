"""Extract clean isolated head sprites (A/B neutral + all 9 expressions: 5 core + 4 plus)
and sheet thumbnails for the 5 Character Sheet rigs (01, 02, 03, 04, 05) into
creative/pose_rig/cast-heads.webp and cast-heads.json.

Re-run whenever adding characters or updating sheets in ../phase_05/cast_f3/.
"""
from collections import deque
import json
import pathlib
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent
CAST = ROOT.parent / 'phase_05' / 'cast_f3'
EXPR = CAST / 'expressions'
PLUS = EXPR / 'plus'

# Target characters from the approved 01-05 sheet:
# index in lineup-a.png (0..4), id, ear pivot in lineup-a, exact 1:1 scale to F3Rig design units,
# polygon mask in lineup-a coordinates that KEEPS the head+hair and cuts away neck/collar cleanly,
# and heads-b crop (u, v, earX, earY, scale_in_lineup).
PREVIEW_CHARS = [
    {
        'id': '01',
        'index': 0,
        'ear_a': (145, 133),
        # Match 01A neutral (from lineup-a) closely to 01B and 01A expressions so head size NEVER pops mid-action!
        'rig_scale': 0.482,
        'expr_scale_a': 1.15,
        'expr_scale_b': 1.07,
        'alt_b_scale_mul': 1.06,
        'expr_row_adj_a': {
            'worry': (0.0, 0.0, 1.03),
            'fear': (0.0, 0.0, 1.03),
            'strain': (0.0, 0.0, 1.03),
        },
        'expr_row_adj_b': {
            'worry': (0.0, -3.5, 1.05),
            'smirk': (0.0, -4.0, 1.01),
            'happy': (0.0, -4.0, 1.02),
            'laugh': (0.0, -5.0, 0.99),
            'strain': (0.0, -4.0, 1.05),
        },
        # Clean head + bob silhouette without jagged hanging tail
        'head_poly_a': [
            (0, 20), (245, 20), (245, 198),
            (204, 196), (178, 178), (160, 158), (156, 152),
            (147, 154), (138, 186), (108, 192), (0, 192),
        ],
        'alt_b': (0, 432, 146, 431, 0.355),
        'ref_crop': (0, 25, 288, 1015),
    },
    {
        'id': '02',
        'index': 1,
        'ear_a': (441, 96),
        'rig_scale': 0.496,
        'expr_scale_a': 1.05,
        'expr_scale_b': 0.93,
        'expr_row_adj_a': {
            'worry': (0.0, 0.0, 1.03),
            'strain': (0.0, 0.0, 1.03),
        },
        'expr_row_adj_b': {
            'worry': (0.0, -2.0, 1.04),
            'smirk': (0.0, -2.5, 1.02),
            'happy': (0.0, -3.0, 1.02),
            'laugh': (0.0, -3.5, 0.99),
            'strain': (0.0, -2.0, 1.05),
        },
        'head_poly_a': [
            (330, 0), (565, 0), (565, 158),
            (504, 150), (476, 141), (455, 129), (448, 114),
            (436, 116), (425, 130), (330, 130),
        ],
        'alt_b': (432, 854, 565, 426, 0.350),
        'ref_crop': (288, 0, 573, 1012),
    },
    {
        'id': '03',
        'index': 2,
        'ear_a': (741, 174),
        'rig_scale': 0.495,
        'expr_scale_a': 1.11,
        'expr_scale_b': 1.00,
        'alt_b_scale_mul': 1.06,
        'expr_row_adj_a': {
            'shock': (0.0, 7.0, 1.00),
            'cry': (0.0, 7.0, 1.00),
            'fear': (0.0, 7.0, 1.00),
            'anger': (0.0, 7.0, 1.00),
            'worry': (0.0, 7.0, 1.01),
            'smirk': (0.0, 7.0, 1.00),
            'happy': (0.0, 7.0, 1.00),
            'laugh': (0.0, 6.0, 0.99),
            'strain': (0.0, 7.0, 1.01),
        },
        'expr_row_adj_b': {
            'worry': (0.0, 2.0, 1.04),
            'strain': (0.0, 2.0, 1.05),
        },
        'head_poly_a': [
            (675, 70), (860, 70), (860, 224),
            (822, 222), (794, 219), (770, 209), (754, 196),
            (742, 193), (732, 191), (720, 195), (708, 185), (675, 185),
        ],
        'alt_b': (854, 1296, 984, 440, 0.354),
        'ref_crop': (580, 15, 912, 1012),
    },
    {
        'id': '04',
        'index': 3,
        'ear_a': (1036, 357),
        'rig_scale': 0.494,
        'expr_scale_a': 1.08,
        'expr_scale_b': 1.03,
        'alt_b_scale_mul': 1.07,
        'expr_row_adj_a': {
            'shock': (0.0, 3.0, 1.00),
            'cry': (0.0, 3.0, 1.00),
            'fear': (0.0, 3.0, 1.00),
            'anger': (0.0, 3.0, 1.00),
            'worry': (0.0, 3.0, 1.01),
            'smirk': (0.0, 3.0, 1.00),
            'happy': (0.0, 3.0, 1.00),
            'laugh': (0.0, 3.0, 0.99),
            'strain': (0.0, 3.0, 1.01),
        },
        'expr_row_adj_b': {
            'worry': (0.0, 1.5, 1.04),
            'strain': (0.0, 1.5, 1.04),
            'smirk': (0.0, -3.5, 1.00),
            'happy': (0.0, -3.5, 1.00),
            'laugh': (0.0, -3.5, 1.00),
        },
        'head_poly_a': [
            (945, 250), (1140, 250), (1140, 412),
            (1102, 408), (1086, 405), (1068, 393), (1050, 380),
            (1041, 372), (1031, 372), (1022, 383), (1000, 386), (945, 386),
        ],
        'alt_b': (1296, 1700, 1443, 454, 0.380),
        'ref_crop': (912, 250, 1183, 1012),
    },
    {
        'id': '05',
        'index': 4,
        'ear_a': (1347, 105),
        'rig_scale': 0.506,
        'expr_scale_a': 0.99,
        'expr_scale_b': 1.00,
        'expr_row_adj_a': {
            'shock': (0.0, 4.0, 0.99),
            'cry': (0.0, 4.0, 0.98),
            'fear': (0.0, 3.5, 0.99),
            'anger': (0.0, 4.5, 0.96),
            'worry': (0.0, 4.5, 1.01),
            'smirk': (0.0, 4.0, 1.00),
            'happy': (0.0, 4.0, 0.99),
            'laugh': (0.0, 4.0, 0.98),
            'strain': (0.0, 3.5, 1.01),
        },
        'expr_row_adj_b': {
            'worry': (0.0, 0.0, 1.04),
            'strain': (0.0, -1.5, 1.04),
            'laugh': (0.0, -2.5, 0.97),
        },
        'head_poly_a': [
            (1235, 0), (1495, 0), (1495, 160),
            (1414, 155), (1385, 148), (1358, 139), (1350, 122),
            (1337, 120), (1325, 134), (1235, 134),
        ],
        'alt_b': (1700, 2172, 1861, 427, 0.345),
        'ref_crop': (1183, 0, 1525, 1015),
    },
]

EXPR_KEYS = ['shock', 'cry', 'fear', 'anger', 'worry']
PLUS_KEYS = ['smirk', 'happy', 'laugh', 'strain']


def split_components(image: Image.Image, rows: int = 5):
    """Port of creative/phase_05/cast_f3/expressions/parts.js connected-component splitter."""
    w, h = image.size
    px = image.load()
    labels = [0] * (w * h)
    serial = 0
    boxes = []
    for y in range(h):
        for x in range(w):
            idx = y * w + x
            if labels[idx] or px[x, y][3] < 60:
                continue
            serial += 1
            labels[idx] = serial
            q = deque([(x, y)])
            count = 0
            left = right = x
            top = bottom = y
            while q:
                cx, cy = q.popleft()
                count += 1
                if cx < left:
                    left = cx
                if cx > right:
                    right = cx
                if cy < top:
                    top = cy
                if cy > bottom:
                    bottom = cy
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h:
                        nidx = ny * w + nx
                        if not labels[nidx] and px[nx, ny][3] >= 60:
                            labels[nidx] = serial
                            q.append((nx, ny))
            if count > 1500:
                boxes.append((serial, left, top, right, bottom))
    if len(boxes) != 5 * rows:
        raise RuntimeError(f'Expected {5 * rows} sprites, found {len(boxes)}')
    boxes.sort(key=lambda b: b[2] + b[4])
    grid = []
    for r in range(rows):
        row_boxes = sorted(boxes[r * 5:(r + 1) * 5], key=lambda b: b[1])
        row_imgs = []
        for serial, left, top, right, bottom in row_boxes:
            bw, bh = right - left + 1, bottom - top + 1
            out = Image.new('RGBA', (bw + 4, bh + 4), (0, 0, 0, 0))
            opx = out.load()
            for yy in range(max(0, top - 2), min(h, bottom + 3)):
                for xx in range(max(0, left - 2), min(w, right + 3)):
                    k = yy * w + xx
                    if labels[k] != serial:
                        if labels[k]:
                            continue
                        adj = False
                        for nx, ny in ((xx - 1, yy), (xx + 1, yy), (xx, yy - 1), (xx, yy + 1)):
                            if 0 <= nx < w and 0 <= ny < h and labels[ny * w + nx] == serial:
                                adj = True
                                break
                        if not adj:
                            continue
                    opx[xx - left + 2, yy - top + 2] = px[xx, yy]
            row_imgs.append((out, bw, bh))
        grid.append(row_imgs)
    return grid


def trim_with_pivot(img: Image.Image, ear_x: float, ear_y: float, pad: int = 2, max_dim: int = 200):
    bbox = img.getbbox()
    if not bbox:
        raise RuntimeError('Empty head crop')
    l, t, r, b = bbox
    l = max(0, l - pad)
    t = max(0, t - pad)
    r = min(img.width, r + pad)
    b = min(img.height, b + pad)
    cropped = img.crop((l, t, r, b))
    ex = ear_x - l
    ey = ear_y - t
    scale_factor = 1.0
    if max(cropped.width, cropped.height) > max_dim:
        scale_factor = max_dim / max(cropped.width, cropped.height)
        nw = max(1, round(cropped.width * scale_factor))
        nh = max(1, round(cropped.height * scale_factor))
        cropped = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
        ex *= scale_factor
        ey *= scale_factor
    return cropped, ex, ey, scale_factor


def pack_sprites(items, max_width=1440, gap=4):
    """Simple shelf packer returning atlas image + rect map."""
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
    heads_b = Image.open(CAST / 'heads-b.png').convert('RGBA')
    expr_a = Image.open(EXPR / '01a.png').convert('RGBA')
    expr_b = Image.open(EXPR / '01b.png').convert('RGBA')
    plus_a = Image.open(PLUS / '01a.png').convert('RGBA')
    plus_b = Image.open(PLUS / '01b.png').convert('RGBA')
    anchors = json.loads((EXPR / 'anchors.json').read_text())
    plus_adj = json.loads((PLUS / 'adjustments.json').read_text())

    grid_a = split_components(expr_a, 5)
    grid_b = split_components(expr_b, 5)
    pgrid_a = split_components(plus_a, 4)
    pgrid_b = split_components(plus_b, 4)

    sprites = []

    for ch in PREVIEW_CHARS:
        cid = ch['id']
        idx = ch['index']
        rig_scale = ch['rig_scale']

        # 1) Variant A neutral from lineup-a.png with clean jawline mask
        mask = Image.new('L', lineup.size, 0)
        ImageDraw.Draw(mask).polygon(ch['head_poly_a'], fill=255)
        head_a_full = Image.new('RGBA', lineup.size, (0, 0, 0, 0))
        head_a_full.paste(lineup, (0, 0), mask)
        im_a, ex_a, ey_a, sf_a = trim_with_pivot(head_a_full, ch['ear_a'][0], ch['ear_a'][1], max_dim=210)
        sprites.append({
            'key': f'{cid}A_neutral',
            'img': im_a,
            'meta': {'earX': round(ex_a, 2), 'earY': round(ey_a, 2), 'scale': round(rig_scale / sf_a, 4)},
        })

        # 2) Variant B neutral from heads-b.png (strip faint alpha speck/glow < 24 so bbox hugs real pixels)
        bu, bv, bpx, bpy, bk = ch['alt_b']
        crop_b = heads_b.crop((bu, 0, bv, heads_b.height))
        crop_b.putalpha(crop_b.getchannel('A').point(lambda p: p if p >= 24 else 0))
        im_b, ex_b, ey_b, sf_b = trim_with_pivot(crop_b, bpx - bu, bpy, max_dim=210)
        b_mul = ch.get('alt_b_scale_mul', 1.0)
        sprites.append({
            'key': f'{cid}B_neutral',
            'img': im_b,
            'meta': {'earX': round(ex_b, 2), 'earY': round(ey_b, 2), 'scale': round((bk * rig_scale * b_mul) / sf_b, 4)},
        })

        # 3) Core 5 + Plus 4 expressions for A & B (matching official parts.js anchoring + normalized sizing!)
        for v_label, grid, pgrid, anc_key, emul, radj_map in (
            ('A', grid_a, pgrid_a, '01a', ch.get('expr_scale_a', 1.0), ch.get('expr_row_adj_a', {})),
            ('B', grid_b, pgrid_b, '01b', ch.get('expr_scale_b', 1.0), ch.get('expr_row_adj_b', {})),
        ):
            anc_entry = anchors[anc_key][idx]
            ear_x_anc, ear_y_anc, target_w = anc_entry[:3]
            row_adjs = anc_entry[3] if len(anc_entry) > 3 else None

            # Core 5 expressions
            for r, ekey in enumerate(EXPR_KEYS):
                eimg, bw, bh = grid[r][idx]
                dx, dy = row_adjs[r] if (row_adjs and r < len(row_adjs)) else (0, 0)
                edx, edy, esc = radj_map.get(ekey, (0.0, 0.0, 1.0))
                lineup_k = (target_w / bw) * emul * esc
                im_e, ex_e, ey_e, sf_e = trim_with_pivot(eimg, ear_x_anc + 2 + dx + edx, ear_y_anc + 2 + dy + edy, max_dim=186)
                sprites.append({
                    'key': f'{cid}{v_label}_{ekey}',
                    'img': im_e,
                    'meta': {'earX': round(ex_e, 2), 'earY': round(ey_e, 2), 'scale': round((lineup_k * rig_scale) / sf_e, 4)},
                })

            # Plus 4 expressions (smirk, happy, laugh, strain) anchored relative to worry (row 4)
            ref_img, ref_bw, ref_bh = grid[4][idx]
            ref_dx, ref_dy = row_adjs[4] if (row_adjs and len(row_adjs) > 4) else (0, 0)
            ref_x = ear_x_anc + ref_dx
            ref_y = ear_y_anc + ref_dy
            padj = plus_adj.get(anc_key, {})
            p_char = (padj.get('adjust') or [None] * 5)[idx] or [0, 0, 1]
            pdx, pdy = p_char[0], p_char[1]
            pscale = p_char[2] if len(p_char) > 2 else 1.0
            for r, ekey in enumerate(PLUS_KEYS):
                eimg, bw, bh = pgrid[r][idx]
                rows_tbl = padj.get('rows') or []
                rx, ry = (rows_tbl[r][idx] if (r < len(rows_tbl) and rows_tbl[r] and idx < len(rows_tbl[r]) and rows_tbl[r][idx]) else (0, 0))
                edx, edy, esc = radj_map.get(ekey, (0.0, 0.0, 1.0))
                px_ear = 2.0 + bw * (ref_x / ref_bw + pdx + rx) + edx
                py_ear = 2.0 + bh * (ref_y / ref_bh + pdy + ry) + edy
                lineup_k = ((target_w * pscale) / bw) * emul * esc
                im_e, ex_e, ey_e, sf_e = trim_with_pivot(eimg, px_ear, py_ear, max_dim=186)
                sprites.append({
                    'key': f'{cid}{v_label}_{ekey}',
                    'img': im_e,
                    'meta': {'earX': round(ex_e, 2), 'earY': round(ey_e, 2), 'scale': round((lineup_k * rig_scale) / sf_e, 4)},
                })

        # 4) Full-body character sheet reference thumbnail (Variant A, crisp ~115x320)
        rc = ch['ref_crop']
        ref_im = lineup.crop(rc)
        ref_bbox = ref_im.getbbox()
        ref_im = ref_im.crop(ref_bbox)
        target_h = 340
        target_w = max(1, round(ref_im.width * (target_h / ref_im.height)))
        ref_im = ref_im.resize((target_w, target_h), Image.Resampling.LANCZOS)
        sprites.append({
            'key': f'{cid}_ref',
            'img': ref_im,
            'meta': {},
        })

    atlas, rects = pack_sprites(sprites, max_width=1440, gap=4)
    out_webp = ROOT / 'cast-heads.webp'
    out_json = ROOT / 'cast-heads.json'
    atlas.save(out_webp, format='WEBP', quality=88, method=6)
    out_json.write_text(json.dumps(rects, separators=(',', ':'), sort_keys=True))
    print(f'Saved {out_webp} ({atlas.size}, {out_webp.stat().st_size / 1024:.1f} KB) with {len(rects)} sprites')

    # Save visual verification contact sheet of all 10 looks (neutral + 9 expr) for 01-05 A & B
    cols = ['neutral', 'shock', 'cry', 'fear', 'anger', 'worry', 'smirk', 'happy', 'laugh', 'strain']
    row_list = [(f'0{i}', v) for i in range(1, 6) for v in ('A', 'B')]
    dbg = Image.new('RGBA', (len(cols) * 140 + 40, len(row_list) * 145 + 20), (246, 242, 228, 255))
    d = ImageDraw.Draw(dbg)
    for r_i, (cid, v) in enumerate(row_list):
        d.text((8, 70 + r_i * 145), f'{cid}{v}', fill=(20, 40, 45, 255))
        for c_i, suf in enumerate(cols):
            m = rects[f'{cid}{v}_{suf}']
            sp = atlas.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h']))
            sc = m['scale'] * 1.45
            sw, sh = max(1, round(m['w'] * sc)), max(1, round(m['h'] * sc))
            sp_r = sp.resize((sw, sh), Image.Resampling.LANCZOS)
            cx = 92 + c_i * 140
            cy = 82 + r_i * 145
            ox = round(cx - m['earX'] * sc)
            oy = round(cy - m['earY'] * sc)
            dbg.alpha_composite(sp_r, (ox, oy))
            d.line((cx - 6, cy, cx + 6, cy), fill=(255, 30, 80, 200), width=2)
            d.line((cx, cy - 6, cx, cy + 6), fill=(255, 30, 80, 200), width=2)
    dbg.save('/tmp/extracted_heads_9expr.png')
    print('Saved /tmp/extracted_heads_9expr.png')


if __name__ == '__main__':
    main()
