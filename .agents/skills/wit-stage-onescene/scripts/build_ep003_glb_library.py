"""Pure-Python offline Binary glTF 2.0 (.glb) library builder for EP003 reusable Hero Props.

Generates 9 lightweight (<40 KB each) multi-material .glb props with crisp normals,
emissive screens/LEDs, doubleSided hollow/strap geometry, and exact normalized local
anchors written to assets/catalog.json. Zero external 3D dependencies.
"""
import json
import math
from pathlib import Path
import struct

SKILL_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = SKILL_DIR / 'assets' / 'ep003'
CATALOG_PATH = SKILL_DIR / 'assets' / 'catalog.json'


def _norm3(x, y, z):
    ln = max(1e-6, math.hypot(x, y, z))
    return (x / ln, y / ln, z / ln)


def _rot_x(pt, ang):
    c, s = math.cos(ang), math.sin(ang)
    return (pt[0], pt[1] * c - pt[2] * s, pt[1] * s + pt[2] * c)


def _rot_y(pt, ang):
    c, s = math.cos(ang), math.sin(ang)
    return (pt[0] * c + pt[2] * s, pt[1], -pt[0] * s + pt[2] * c)


def _rot_z(pt, ang):
    c, s = math.cos(ang), math.sin(ang)
    return (pt[0] * c - pt[1] * s, pt[0] * s + pt[1] * c, pt[2])


def _xform_pt(pt, rx=0.0, ry=0.0, rz=0.0, tx=0.0, ty=0.0, tz=0.0):
    p = pt
    if rx:
        p = _rot_x(p, rx)
    if rz:
        p = _rot_z(p, rz)
    if ry:
        p = _rot_y(p, ry)
    return (p[0] + tx, p[1] + ty, p[2] + tz)


def _xform_nrm(n, rx=0.0, ry=0.0, rz=0.0):
    p = n
    if rx:
        p = _rot_x(p, rx)
    if rz:
        p = _rot_z(p, rz)
    if ry:
        p = _rot_y(p, ry)
    return _norm3(*p)


class PartBuilder:
    def __init__(self, mat_idx: int):
        self.mat_idx = mat_idx
        self.verts = []
        self.norms = []
        self.idx = []

    def add_quad(self, p0, p1, p2, p3, nrm):
        base = len(self.verts)
        for p in (p0, p1, p2, p3):
            self.verts.append(p)
            self.norms.append(nrm)
        self.idx.extend((base, base + 1, base + 2, base, base + 2, base + 3))

    def add_box(self, sx, sy, sz, cx=0.0, cy=0.0, cz=0.0, rx=0.0, ry=0.0, rz=0.0):
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        faces = [
            # +Z front
            ([(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)], (0, 0, 1)),
            # -Z back
            ([(hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz)], (0, 0, -1)),
            # +X right
            ([(hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz)], (1, 0, 0)),
            # -X left
            ([(-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz)], (-1, 0, 0)),
            # +Y top
            ([(-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)], (0, 1, 0)),
            # -Y bottom
            ([(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)], (0, -1, 0)),
        ]
        for pts, nrm in faces:
            tp = [_xform_pt(p, rx, ry, rz, cx, cy, cz) for p in pts]
            tn = _xform_nrm(nrm, rx, ry, rz)
            self.add_quad(tp[0], tp[1], tp[2], tp[3], tn)

    def add_cyl(self, r_top, r_bot, h, segs=14, cx=0.0, cy=0.0, cz=0.0, rx=0.0, ry=0.0, rz=0.0):
        hy = h * 0.5
        base = len(self.verts)
        for ring_i, (r, y) in enumerate(((r_bot, -hy), (r_top, hy))):
            for s in range(segs):
                a = (s / segs) * math.tau
                ca, sa = math.cos(a), math.sin(a)
                p = _xform_pt((ca * r, y, sa * r), rx, ry, rz, cx, cy, cz)
                n = _xform_nrm((ca, (r_bot - r_top) / max(1e-4, h), sa), rx, ry, rz)
                self.verts.append(p)
                self.norms.append(n)
        for s in range(segs):
            s2 = (s + 1) % segs
            a = base + s
            b = base + s2
            c = base + segs + s
            d = base + segs + s2
            self.idx.extend((a, c, b, b, c, d))
        # Caps
        bot_c = len(self.verts)
        self.verts.append(_xform_pt((0, -hy, 0), rx, ry, rz, cx, cy, cz))
        self.norms.append(_xform_nrm((0, -1, 0), rx, ry, rz))
        for s in range(segs):
            a = (s / segs) * math.tau
            self.verts.append(_xform_pt((math.cos(a) * r_bot, -hy, math.sin(a) * r_bot), rx, ry, rz, cx, cy, cz))
            self.norms.append(_xform_nrm((0, -1, 0), rx, ry, rz))
        for s in range(segs):
            s2 = (s + 1) % segs
            self.idx.extend((bot_c, bot_c + 1 + s, bot_c + 1 + s2))
        top_c = len(self.verts)
        self.verts.append(_xform_pt((0, hy, 0), rx, ry, rz, cx, cy, cz))
        self.norms.append(_xform_nrm((0, 1, 0), rx, ry, rz))
        for s in range(segs):
            a = (s / segs) * math.tau
            self.verts.append(_xform_pt((math.cos(a) * r_top, hy, math.sin(a) * r_top), rx, ry, rz, cx, cy, cz))
            self.norms.append(_xform_nrm((0, 1, 0), rx, ry, rz))
        for s in range(segs):
            s2 = (s + 1) % segs
            self.idx.extend((top_c, top_c + 1 + s2, top_c + 1 + s))

    def add_torus(self, major_r, minor_r, seg_maj=16, seg_min=8, cx=0.0, cy=0.0, cz=0.0, rx=0.0, ry=0.0, rz=0.0):
        base = len(self.verts)
        for i in range(seg_maj):
            u = (i / seg_maj) * math.tau
            cu, su = math.cos(u), math.sin(u)
            for j in range(seg_min):
                v = (j / seg_min) * math.tau
                cv, sv = math.cos(v), math.sin(v)
                rr = major_r + minor_r * cv
                px, py, pz = rr * cu, minor_r * sv, rr * su
                nx, ny, nz = cv * cu, sv, cv * su
                self.verts.append(_xform_pt((px, py, pz), rx, ry, rz, cx, cy, cz))
                self.norms.append(_xform_nrm((nx, ny, nz), rx, ry, rz))
        for i in range(seg_maj):
            i2 = (i + 1) % seg_maj
            for j in range(seg_min):
                j2 = (j + 1) % seg_min
                a = base + i * seg_min + j
                b = base + i2 * seg_min + j
                c = base + i * seg_min + j2
                d = base + i2 * seg_min + j2
                self.idx.extend((a, b, c, b, d, c))

    def add_tube(self, points_rr, segs=10):
        base = len(self.verts)
        for i, (px, py, pz, r) in enumerate(points_rr):
            if i < len(points_rr) - 1:
                nx, ny, nz, _ = points_rr[i + 1]
                tx, ty, tz = nx - px, ny - py, nz - pz
            else:
                ox, oy, oz, _ = points_rr[i - 1]
                tx, ty, tz = px - ox, py - oy, pz - oz
            tx, ty, tz = _norm3(tx, ty, tz)
            bx, by, bz = -ty, tx, 0.0
            bl = math.hypot(bx, by, bz)
            if bl < 1e-4:
                bx, by, bz = 1.0, 0.0, 0.0
            else:
                bx, by, bz = bx / bl, by / bl, bz / bl
            nx2 = ty * bz - tz * by
            ny2 = tz * bx - tx * bz
            nz2 = tx * by - ty * bx
            for s in range(segs):
                ang = (s / segs) * math.tau
                ca, sa = math.cos(ang), math.sin(ang)
                rx = ca * bx + sa * nx2
                ry = ca * by + sa * ny2
                rz = ca * bz + sa * nz2
                self.verts.append((px + rx * r, py + ry * r, pz + rz * r))
                self.norms.append(_norm3(rx, ry, rz))
        for i in range(len(points_rr) - 1):
            for s in range(segs):
                s2 = (s + 1) % segs
                a = base + i * segs + s
                b = base + i * segs + s2
                c = base + (i + 1) * segs + s
                d = base + (i + 1) * segs + s2
                self.idx.extend((a, b, c, b, d, c))


def _pad4(b: bytes, fill: bytes = b'\x00') -> bytes:
    rem = len(b) % 4
    return b if rem == 0 else b + fill * (4 - rem)


def _write_glb(out_path: Path, name: str, materials: list, parts: list, normalize_h: float, raw_anchors: dict):
    all_verts = [v for p in parts for v in p.verts]
    xs = [v[0] for v in all_verts]
    ys = [v[1] for v in all_verts]
    zs = [v[2] for v in all_verts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    min_z, max_z = min(zs), max(zs)
    cx = (min_x + max_x) * 0.5
    cz = (min_z + max_z) * 0.5
    raw_h = max(1e-4, max_y - min_y)
    sc = normalize_h / raw_h

    norm_anchors = {
        ak: [
            round((ax - cx) * sc, 4),
            round((ay - min_y) * sc, 4),
            round((az - cz) * sc, 4),
        ]
        for ak, (ax, ay, az) in raw_anchors.items()
    }

    bin_chunks = []
    buffer_views = []
    accessors = []
    primitives = []
    byte_off = 0
    total_verts = 0
    total_tris = 0

    for p in parts:
        if not p.verts:
            continue
        pos_f = [c for v in p.verts for c in v]
        nrm_f = [c for n in p.norms for c in n]
        pos_raw = struct.pack(f'<{len(pos_f)}f', *pos_f)
        nrm_raw = struct.pack(f'<{len(nrm_f)}f', *nrm_f)
        idx_raw = struct.pack(f'<{len(p.idx)}H', *p.idx)

        pos_b = _pad4(pos_raw)
        nrm_b = _pad4(nrm_raw)
        idx_b = _pad4(idx_raw)

        pxs = [v[0] for v in p.verts]
        pys = [v[1] for v in p.verts]
        pzs = [v[2] for v in p.verts]

        bv_pos = len(buffer_views)
        buffer_views.append({'buffer': 0, 'byteOffset': byte_off, 'byteLength': len(pos_raw), 'target': 34962})
        acc_pos = len(accessors)
        accessors.append({
            'bufferView': bv_pos, 'componentType': 5126, 'count': len(p.verts), 'type': 'VEC3',
            'min': [min(pxs), min(pys), min(pzs)], 'max': [max(pxs), max(pys), max(pzs)],
        })
        byte_off += len(pos_b)

        bv_nrm = len(buffer_views)
        buffer_views.append({'buffer': 0, 'byteOffset': byte_off, 'byteLength': len(nrm_raw), 'target': 34962})
        acc_nrm = len(accessors)
        accessors.append({
            'bufferView': bv_nrm, 'componentType': 5126, 'count': len(p.norms), 'type': 'VEC3',
        })
        byte_off += len(nrm_b)

        bv_idx = len(buffer_views)
        buffer_views.append({'buffer': 0, 'byteOffset': byte_off, 'byteLength': len(idx_raw), 'target': 34963})
        acc_idx = len(accessors)
        accessors.append({
            'bufferView': bv_idx, 'componentType': 5123, 'count': len(p.idx), 'type': 'SCALAR',
        })
        byte_off += len(idx_b)

        bin_chunks.extend((pos_b, nrm_b, idx_b))
        primitives.append({
            'attributes': {'POSITION': acc_pos, 'NORMAL': acc_nrm},
            'indices': acc_idx,
            'material': p.mat_idx,
        })
        total_verts += len(p.verts)
        total_tris += len(p.idx) // 3

    bin_blob = b''.join(bin_chunks)
    gltf = {
        'asset': {'version': '2.0', 'generator': 'wit-stage-onescene build_ep003_glb_library.py'},
        'scene': 0,
        'scenes': [{'nodes': [0]}],
        'nodes': [{'mesh': 0, 'name': name}],
        'materials': materials,
        'meshes': [{'name': f'{name}Mesh', 'primitives': primitives}],
        'bufferViews': buffer_views,
        'accessors': accessors,
        'buffers': [{'byteLength': len(bin_blob)}],
    }
    json_bytes = _pad4(json.dumps(gltf, separators=(',', ':')).encode('utf-8'), b' ')
    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open('wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total_len))
        f.write(struct.pack('<II', len(json_bytes), 0x4E4F534A))
        f.write(json_bytes)
        f.write(struct.pack('<II', len(bin_blob), 0x004E4942))
        f.write(bin_blob)
    print(f'wrote {out_path.name} ({total_len} bytes, {total_verts} verts, {total_tris} tris)')
    return {
        'sizeBytes': total_len,
        'verts': total_verts,
        'tris': total_tris,
        'defaultHeightM': normalize_h,
        'rawDims': [round(max_x - min_x, 4), round(raw_h, 4), round(max_z - min_z, 4)],
        'anchors': norm_anchors,
    }


def _mat(name, rgba, emissive=None, double_sided=False):
    m = {
        'name': name,
        'pbrMetallicRoughness': {'baseColorFactor': [*rgba, 1.0], 'metallicFactor': 0.15, 'roughnessFactor': 0.65},
    }
    if emissive:
        m['emissiveFactor'] = list(emissive)
    if double_sided:
        m['doubleSided'] = True
    return m


def _build_phone(out_path: Path, name: str, case_rgb, screen_rgb, screen_emit, add_eyelet=False, rugged=False):
    mats = [
        _mat('Case', case_rgb),
        _mat('Bezel', (0.09, 0.12, 0.15)),
        _mat('Screen', screen_rgb, emissive=screen_emit),
        _mat('Accent', (0.28, 0.34, 0.38)),
    ]
    case = PartBuilder(0)
    bezel = PartBuilder(1)
    scr = PartBuilder(2)
    acc = PartBuilder(3)

    w, h, d = (0.082, 0.164, 0.015) if rugged else (0.076, 0.158, 0.011)
    # Upright standing slightly tilted back for gallery clarity; flat mode rotated via scene.json rotation [-pi/2, 0, 0]
    case.add_box(w, h, d, 0, h * 0.5, 0)
    if rugged:
        for sx in (-1, 1):
            for sy in (-1, 1):
                acc.add_box(0.018, 0.022, d + 0.004, sx * (w * 0.5 - 0.006), h * 0.5 + sy * (h * 0.5 - 0.009), 0)
    # Screen front (+Z)
    bezel.add_box(w - 0.008, h - 0.008, 0.002, 0, h * 0.5, d * 0.5 + 0.0005)
    scr.add_box(w - 0.014, h - 0.024, 0.002, 0, h * 0.5 + 0.002, d * 0.5 + 0.002)
    # Earpiece slot & bottom home pill
    acc.add_box(0.018, 0.003, 0.002, 0, h - 0.009, d * 0.5 + 0.003)
    # Rear camera island (-Z)
    bezel.add_box(0.028, 0.032, 0.004, -w * 0.22, h - 0.028, -d * 0.5 - 0.001)
    acc.add_cyl(0.007, 0.007, 0.005, 10, -w * 0.22, h - 0.021, -d * 0.5 - 0.003, rx=math.pi / 2)
    acc.add_cyl(0.006, 0.006, 0.005, 10, -w * 0.22, h - 0.036, -d * 0.5 - 0.003, rx=math.pi / 2)
    # Side power button
    acc.add_box(0.004, 0.018, 0.005, w * 0.5 + 0.0015, h * 0.65, 0)
    anchors = {'screenCenter': (0.0, h * 0.5 + 0.002, d * 0.5 + 0.003), 'topEdge': (0.0, h, 0.0)}
    if add_eyelet:
        acc.add_torus(0.009, 0.003, 12, 6, -w * 0.28, -0.006, 0.0, rx=math.pi / 2)
        anchors['lanyardLoop'] = (-w * 0.28, -0.006, 0.0)
    return _write_glb(out_path, name, mats, [case, bezel, scr, acc], 0.16, anchors)


def build_padlock_chain(out_path: Path):
    mats = [
        _mat('BrassLock', (0.83, 0.64, 0.19)),
        _mat('SteelChain', (0.50, 0.57, 0.63)),
        _mat('KeyholeDark', (0.08, 0.07, 0.06)),
        _mat('SteelBright', (0.72, 0.78, 0.82)),
    ]
    brass = PartBuilder(0)
    steel = PartBuilder(1)
    dark = PartBuilder(2)
    shk = PartBuilder(3)

    # Lock body centered at y=0.06
    brass.add_box(0.092, 0.098, 0.038, 0, 0.049, 0)
    # Chamfer collar strip on top & bottom
    brass.add_box(0.096, 0.012, 0.042, 0, 0.092, 0)
    brass.add_box(0.096, 0.010, 0.042, 0, 0.008, 0)
    # Keyhole recess on front (+Z) & back (-Z)
    for sz in (1, -1):
        dark.add_cyl(0.009, 0.009, 0.006, 10, 0, 0.056, sz * 0.019, rx=math.pi / 2)
        dark.add_box(0.007, 0.022, 0.006, 0, 0.041, sz * 0.019)
    # Heavy U-shackle
    shk_pts = [
        (-0.028, 0.094, 0.0, 0.009),
        (-0.028, 0.136, 0.0, 0.009),
        (-0.020, 0.156, 0.0, 0.009),
        (0.0, 0.164, 0.0, 0.009),
        (0.020, 0.156, 0.0, 0.009),
        (0.028, 0.136, 0.0, 0.009),
        (0.028, 0.094, 0.0, 0.009),
    ]
    shk.add_tube(shk_pts, segs=10)
    # 6 interlocking steel chain links extending both sides from shackle
    for side in (-1, 1):
        for k in range(3):
            x = side * (0.048 + k * 0.046)
            y = 0.138 - k * 0.014
            rx = math.pi / 2 if k % 2 == 0 else 0.0
            steel.add_torus(0.024, 0.0075, 14, 7, x, y, 0.0, rx=rx, rz=side * 0.22)
    return _write_glb(out_path, 'PadlockChain', mats, [brass, steel, dark, shk], 0.17, {
        'keyhole': (0.0, 0.050, 0.022),
        'shackleTop': (0.0, 0.164, 0.0),
    })


def build_small_gate_key(out_path: Path):
    mats = [
        _mat('BrassKey', (0.87, 0.70, 0.23)),
        _mat('SteelRing', (0.68, 0.73, 0.78)),
    ]
    brass = PartBuilder(0)
    ring = PartBuilder(1)
    # Split keyring at top
    ring.add_torus(0.024, 0.004, 16, 6, 0, 0.132, 0, rx=math.pi / 2)
    # Key bow (circular brass ring + collar)
    brass.add_torus(0.022, 0.007, 16, 8, 0, 0.094, 0, rx=math.pi / 2)
    brass.add_box(0.018, 0.012, 0.009, 0, 0.072, 0)
    # Blade shaft + notches
    brass.add_box(0.013, 0.070, 0.007, 0, 0.036, 0)
    brass.add_box(0.016, 0.009, 0.007, 0.010, 0.022, 0)
    brass.add_box(0.012, 0.008, 0.007, 0.008, 0.009, 0)
    brass.add_box(0.014, 0.007, 0.007, 0.009, 0.034, 0)
    return _write_glb(out_path, 'SmallGateKey', mats, [brass, ring], 0.10, {
        'ringHole': (0.0, 0.132, 0.0),
        'bladeTip': (0.0, 0.002, 0.0),
    })


def build_lunchbox_spoon(out_path: Path):
    mats = [
        _mat('BrushedSteel', (0.72, 0.78, 0.82)),
        _mat('DarkSteel', (0.48, 0.54, 0.59)),
        _mat('BrightSpoon', (0.86, 0.90, 0.94)),
        _mat('ThaiCurry', (0.84, 0.48, 0.14)),
    ]
    body = PartBuilder(0)
    clasp = PartBuilder(1)
    spoon = PartBuilder(2)
    rim = PartBuilder(3)

    # Classic oval-ish Thai steel lunchbox ("กล่องข้าวสเตนเลส")
    body.add_box(0.185, 0.068, 0.125, 0, 0.034, 0)
    body.add_box(0.194, 0.016, 0.134, 0, 0.074, 0)  # Rolled lid lip
    rim.add_box(0.172, 0.005, 0.112, 0, 0.083, 0)   # Recessed label/rubber rim warm hint
    body.add_box(0.162, 0.010, 0.102, 0, 0.088, 0)  # Raised steel lid dome
    # Side clasp latches
    for sx in (-1, 1):
        clasp.add_box(0.012, 0.042, 0.028, sx * 0.098, 0.056, 0)
        clasp.add_box(0.016, 0.008, 0.032, sx * 0.100, 0.036, 0)
    # Resting stainless steel spoon angled across the lid
    spoon.add_box(0.012, 0.004, 0.128, 0.022, 0.096, 0.010, ry=0.45, rz=-0.04)
    spoon.add_cyl(0.022, 0.020, 0.006, 12, -0.012, 0.098, -0.050, rx=0.04, ry=0.45)
    return _write_glb(out_path, 'LunchboxSpoon', mats, [body, clasp, spoon, rim], 0.10, {
        'lidCenter': (0.0, 0.094, 0.0),
        'spoonTip': (-0.012, 0.100, -0.050),
    })


def build_factory_cardboard_box(out_path: Path):
    mats = [
        _mat('KraftOuter', (0.72, 0.54, 0.33), double_sided=True),
        _mat('KraftInner', (0.58, 0.42, 0.25), double_sided=True),
        _mat('PackingTape', (0.86, 0.77, 0.56), double_sided=True),
        _mat('BarcodeSticker', (0.91, 0.93, 0.95)),
    ]
    outer = PartBuilder(0)
    inner = PartBuilder(1)
    tape = PartBuilder(2)
    label = PartBuilder(3)

    w, h, d, t = 0.46, 0.32, 0.34, 0.014
    # Hollow 5-sided open-top shipping box (outer & inner thickness walls!)
    outer.add_box(w, t, d, 0, t * 0.5, 0)  # Bottom slab
    inner.add_box(w - t * 2, 0.004, d - t * 2, 0, t + 0.002, 0)  # Inside bottom lining
    # Front/back walls
    outer.add_box(w, h, t, 0, h * 0.5, d * 0.5 - t * 0.5)
    outer.add_box(w, h, t, 0, h * 0.5, -d * 0.5 + t * 0.5)
    # Left/right walls
    outer.add_box(t, h, d - t * 2, -w * 0.5 + t * 0.5, h * 0.5, 0)
    outer.add_box(t, h, d - t * 2, w * 0.5 - t * 0.5, h * 0.5, 0)
    # 4 angled open top flaps
    flap_len = 0.14
    outer.add_box(w, t * 0.7, flap_len, 0, h + 0.036, d * 0.5 + 0.048, rx=0.58)
    outer.add_box(w, t * 0.7, flap_len, 0, h + 0.042, -d * 0.5 - 0.042, rx=-0.46)
    outer.add_box(flap_len, t * 0.7, d - 0.02, -w * 0.5 - 0.044, h + 0.038, 0, rz=0.54)
    outer.add_box(flap_len, t * 0.7, d - 0.02, w * 0.5 + 0.040, h + 0.045, 0, rz=-0.45)
    # Tan packing tape strip wrapping front/sides
    tape.add_box(w + 0.004, 0.048, 0.004, 0, h - 0.06, d * 0.5 + 0.002)
    tape.add_box(w + 0.004, 0.048, 0.004, 0, h - 0.06, -d * 0.5 - 0.002)
    tape.add_box(0.056, 0.11, 0.004, 0, h * 0.5, d * 0.5 + 0.003)
    # White barcode shipping label on front right
    label.add_box(0.11, 0.072, 0.004, 0.125, h * 0.42, d * 0.5 + 0.003)
    return _write_glb(out_path, 'FactoryCardboardBox', mats, [outer, inner, tape, label], 0.36, {
        'insideFloor': (0.0, t + 0.012, 0.0),
        'snagCorner': (w * 0.5, 0.02, d * 0.5),
    })


def build_walkie_talkie(out_path: Path):
    mats = [
        _mat('RadioBody', (0.18, 0.22, 0.27)),
        _mat('RubberGrip', (0.10, 0.12, 0.15)),
        _mat('PTTAmber', (0.90, 0.45, 0.12)),
        _mat('LEDGreen', (0.20, 0.94, 0.46), emissive=(0.12, 0.75, 0.34)),
    ]
    body = PartBuilder(0)
    grip = PartBuilder(1)
    ptt = PartBuilder(2)
    led = PartBuilder(3)

    body.add_box(0.062, 0.132, 0.036, 0, 0.066, 0)
    grip.add_box(0.068, 0.074, 0.028, 0, 0.046, 0)  # Side rubber grip
    # Whip antenna + channel knob
    grip.add_cyl(0.0045, 0.007, 0.105, 8, -0.018, 0.182, 0)
    body.add_cyl(0.010, 0.011, 0.018, 10, 0.018, 0.141, 0)
    # Speaker grille slots on front (+Z)
    for k in range(4):
        grip.add_box(0.042, 0.005, 0.004, 0, 0.088 + k * 0.009, 0.019)
    # Red/amber PTT push button on left side (-X)
    ptt.add_box(0.008, 0.036, 0.018, -0.035, 0.088, 0)
    # Glowing TX/RX green LED indicator on top
    led.add_cyl(0.005, 0.005, 0.008, 8, 0.0, 0.135, 0.008)
    return _write_glb(out_path, 'WalkieTalkie', mats, [body, grip, ptt, led], 0.24, {
        'antennaTip': (-0.018, 0.234, 0.0),
        'pttButton': (-0.039, 0.088, 0.0),
    })


def build_staff_lanyard_badge(out_path: Path):
    mats = [
        _mat('CardHolder', (0.83, 0.88, 0.91)),
        _mat('CardBlueStripe', (0.11, 0.36, 0.62)),
        _mat('CardPhotoDark', (0.28, 0.40, 0.50)),
        _mat('LanyardStrap', (0.15, 0.21, 0.26), double_sided=True),
        _mat('YellowTape', (0.96, 0.79, 0.15), emissive=(0.24, 0.18, 0.02)),
    ]
    holder = PartBuilder(0)
    stripe = PartBuilder(1)
    photo = PartBuilder(2)
    strap = PartBuilder(3)
    tape = PartBuilder(4)

    # Vertical plastic badge holder + card
    holder.add_box(0.072, 0.106, 0.008, 0, 0.053, 0)
    stripe.add_box(0.064, 0.020, 0.003, 0, 0.090, 0.004)  # Blue header bar
    photo.add_box(0.028, 0.034, 0.003, 0, 0.056, 0.004)   # Portrait square
    stripe.add_box(0.048, 0.006, 0.003, 0, 0.028, 0.004)  # Name bar
    photo.add_box(0.038, 0.005, 0.003, 0, 0.018, 0.004)   # ID number bar
    # Metal clip ring
    photo.add_box(0.018, 0.016, 0.010, 0, 0.112, 0)
    # Iconic bright YELLOW TAPE wrapped around strap right above clip (G03 continuity clue!)
    tape.add_box(0.024, 0.034, 0.014, 0, 0.136, 0)
    # Lanyard strap V-loop rising upward
    strap.add_tube([
        (-0.006, 0.148, 0.0, 0.0055),
        (-0.046, 0.255, 0.0, 0.0055),
        (-0.058, 0.340, 0.0, 0.0055),
        (0.0, 0.368, 0.0, 0.0055),
        (0.058, 0.340, 0.0, 0.0055),
        (0.046, 0.255, 0.0, 0.0055),
        (0.006, 0.148, 0.0, 0.0055),
    ], segs=6)
    return _write_glb(out_path, 'StaffLanyardBadge', mats, [holder, stripe, photo, strap, tape], 0.36, {
        'cardCenter': (0.0, 0.053, 0.006),
        'tapeMark': (0.0, 0.136, 0.008),
    })


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    props = {}
    props['phone_light'] = {
        'path': 'assets/ep003/phone_light.glb',
        'label': 'มือถือเครื่องสีอ่อน (EP003 Q13–22)',
        **_build_phone(OUT_DIR / 'phone_light.glb', 'PhoneLight', (0.86, 0.91, 0.89), (0.84, 0.95, 1.0), (0.38, 0.56, 0.68)),
    }
    props['phone_red_case'] = {
        'path': 'assets/ep003/phone_red_case.glb',
        'label': 'มือถือเคสแดงล่อซอมบี้ (EP003 Q24–32)',
        **_build_phone(OUT_DIR / 'phone_red_case.glb', 'PhoneRedCase', (0.85, 0.16, 0.18), (1.0, 0.90, 0.64), (0.72, 0.52, 0.18), add_eyelet=True),
    }
    props['phone_dark_guard'] = {
        'path': 'assets/ep003/phone_dark_guard.glb',
        'label': 'มือถือเครื่องสีเข้มของยาม (EP003 Q35)',
        **_build_phone(OUT_DIR / 'phone_dark_guard.glb', 'PhoneDarkGuard', (0.19, 0.23, 0.27), (0.50, 0.68, 0.78), (0.20, 0.34, 0.42), rugged=True),
    }
    props['padlock_chain'] = {
        'path': 'assets/ep003/padlock_chain.glb',
        'label': 'แม่กุญแจทองเหลืองและโซ่เหล็ก (EP003 Q01/Q07/Q33–34)',
        **build_padlock_chain(OUT_DIR / 'padlock_chain.glb'),
    }
    props['small_gate_key'] = {
        'path': 'assets/ep003/small_gate_key.glb',
        'label': 'กุญแจดอกเล็กประตูคนเดิน (EP003 Q01/Q34)',
        **build_small_gate_key(OUT_DIR / 'small_gate_key.glb'),
    }
    props['lunchbox_spoon'] = {
        'path': 'assets/ep003/lunchbox_spoon.glb',
        'label': 'กล่องข้าวสเตนเลสพร้อมช้อน (EP003 Q21)',
        **build_lunchbox_spoon(OUT_DIR / 'lunchbox_spoon.glb'),
    }
    props['factory_cardboard_box'] = {
        'path': 'assets/ep003/factory_cardboard_box.glb',
        'label': 'กล่องพัสดุเปิดฝาแบบกลวง (EP003 Q11/Q24–31)',
        **build_factory_cardboard_box(OUT_DIR / 'factory_cardboard_box.glb'),
    }
    props['walkie_talkie'] = {
        'path': 'assets/ep003/walkie_talkie.glb',
        'label': 'วิทยุสื่อสารพี่ยาม (EP003 Q07)',
        **build_walkie_talkie(OUT_DIR / 'walkie_talkie.glb'),
    }
    props['staff_lanyard_badge'] = {
        'path': 'assets/ep003/staff_lanyard_badge.glb',
        'label': 'บัตรพนักงานคล้องเทปเหลือง G03 (EP001–003)',
        **build_staff_lanyard_badge(OUT_DIR / 'staff_lanyard_badge.glb'),
    }

    catalog = {
        'version': 1,
        'generator': 'scripts/build_ep003_glb_library.py',
        'note': 'Paths resolve automatically via onescene.py resolve_asset() against SKILL_DIR.',
        'packs': {
            'factory_line': {'module': 'packs/pack_factory_ep003.js', 'builder': 'createFactoryLine3D', 'enclosure': 'indoor', 'refs': ['T47', 'T48', 'N02', 'P02', 'SCAN']},
            'factory_gatehouse': {'module': 'packs/pack_factory_ep003.js', 'builder': 'createFactoryGatehouse3D', 'enclosure': 'outdoor', 'refs': ['N01']},
            'night_shuttle': {'module': 'packs/pack_factory_ep003.js', 'builder': 'createNightShuttleBus3D', 'enclosure': 'transit', 'refs': ['N03', 'P01']},
            'factory_props_kit': {'module': 'packs/pack_factory_ep003.js', 'builder': 'createFactoryPropsKit3D', 'enclosure': 'any', 'refs': ['P02', 'T47']},
        },
        'props': props,
        'externalDemoProps': {
            'thai_kettle': {
                'path': 'creative/stage_onescene_demo/tea_room_demo/assets/thai_kettle.glb',
                'label': 'กาน้ำชาอลูมิเนียมไทย (Demo #3)',
                'defaultHeightM': 0.26,
                'anchors': {'spoutTip': [-0.163, 0.169, 0.0]},
            }
        },
    }
    CATALOG_PATH.write_text(json.dumps(catalog, indent=2, ensure_ascii=False), encoding='utf8')
    print(f'wrote catalog -> {CATALOG_PATH} ({len(props)} EP003 GLB props)')


if __name__ == '__main__':
    main()
