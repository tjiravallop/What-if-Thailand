"""Pure-Python valid Binary glTF 2.0 (.glb) generator for a Vintage Thai Metal Tea Kettle.

Used to prove offline glb_loader.js ingestion in Demo #3 and as a reusable template
for generating crisp lightweight 3D props without external CDN dependencies.
"""
import argparse
import json
import math
from pathlib import Path
import struct


def _add_lathe(verts, norms, idx, profile_ry, segs=16, cx=0.0, cy=0.0, cz=0.0):
    base = len(verts)
    for r, y in profile_ry:
        for s in range(segs):
            ang = (s / segs) * math.tau
            ca, sa = math.cos(ang), math.sin(ang)
            verts.append((cx + ca * r, cy + y, cz + sa * r))
            norms.append((ca, 0.25, sa))
    for i in range(len(profile_ry) - 1):
        for s in range(segs):
            s2 = (s + 1) % segs
            a = base + i * segs + s
            b = base + i * segs + s2
            c = base + (i + 1) * segs + s
            d = base + (i + 1) * segs + s2
            idx.extend((a, c, b, b, c, d))


def _add_tube(verts, norms, idx, points_rr, segs=10):
    base = len(verts)
    for i, (px, py, pz, r) in enumerate(points_rr):
        if i < len(points_rr) - 1:
            nx, ny, nz, _ = points_rr[i + 1]
            tx, ty, tz = nx - px, ny - py, nz - pz
        else:
            ox, oy, oz, _ = points_rr[i - 1]
            tx, ty, tz = px - ox, py - oy, pz - oz
        tl = max(1e-6, math.hypot(tx, ty, tz))
        tx, ty, tz = tx / tl, ty / tl, tz / tl
        # Perpendicular frame using Z axis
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
            verts.append((px + rx * r, py + ry * r, pz + rz * r))
            norms.append((rx, ry, rz))
    for i in range(len(points_rr) - 1):
        for s in range(segs):
            s2 = (s + 1) % segs
            a = base + i * segs + s
            b = base + i * segs + s2
            c = base + (i + 1) * segs + s
            d = base + (i + 1) * segs + s2
            idx.extend((a, b, c, b, d, c))


def build_kettle_glb(out_path: Path):
    verts, norms, idx = [], [], []
    # Main tapered Thai aluminum tea kettle body + domed lid + finial knob
    profile = [
        (0.002, 0.00), (0.095, 0.00), (0.108, 0.04), (0.104, 0.14),
        (0.088, 0.19), (0.094, 0.20), (0.080, 0.21), (0.072, 0.23),
        (0.024, 0.245), (0.014, 0.255), (0.024, 0.268), (0.002, 0.275),
    ]
    _add_lathe(verts, norms, idx, profile, segs=18)

    # Graceful curved pouring spout pointing -X (toward tea glass on counter!)
    spout = [
        (-0.082, 0.055, 0.0, 0.028),
        (-0.125, 0.095, 0.0, 0.022),
        (-0.162, 0.155, 0.0, 0.017),
        (-0.195, 0.185, 0.0, 0.013),
    ]
    _add_tube(verts, norms, idx, spout, segs=10)

    # Classic rear curved handle on +X side
    handle = [
        (0.088, 0.17, 0.0, 0.014),
        (0.145, 0.18, 0.0, 0.015),
        (0.162, 0.12, 0.0, 0.015),
        (0.135, 0.06, 0.0, 0.014),
        (0.098, 0.05, 0.0, 0.013),
    ]
    _add_tube(verts, norms, idx, handle, segs=10)

    # Normalize normals
    norm_f = []
    for nx, ny, nz in norms:
        ln = max(1e-6, math.hypot(nx, ny, nz))
        norm_f.extend((nx / ln, ny / ln, nz / ln))

    pos_f = [c for v in verts for c in v]
    xs, ys, zs = [v[0] for v in verts], [v[1] for v in verts], [v[2] for v in verts]

    pos_bytes = struct.pack(f'<{len(pos_f)}f', *pos_f)
    nrm_bytes = struct.pack(f'<{len(norm_f)}f', *norm_f)
    idx_bytes = struct.pack(f'<{len(idx)}H', *idx)

    # Pad each view to 4 bytes
    def pad4(b: bytes, fill: bytes = b'\x00') -> bytes:
        rem = len(b) % 4
        return b if rem == 0 else b + fill * (4 - rem)

    pos_b = pad4(pos_bytes)
    nrm_b = pad4(nrm_bytes)
    idx_b = pad4(idx_bytes)
    bin_chunk = pos_b + nrm_b + idx_b

    gltf = {
        'asset': {'version': '2.0', 'generator': 'wit-stage-onescene make_sample_glb.py'},
        'scene': 0,
        'scenes': [{'nodes': [0]}],
        'nodes': [{'mesh': 0, 'name': 'ThaiKettle'}],
        'materials': [{
            'name': 'AgedAluminumKettle',
            'pbrMetallicRoughness': {'baseColorFactor': [0.76, 0.80, 0.82, 1.0], 'metallicFactor': 0.7, 'roughnessFactor': 0.35},
        }],
        'meshes': [{
            'name': 'ThaiKettleMesh',
            'primitives': [{
                'attributes': {'POSITION': 0, 'NORMAL': 1},
                'indices': 2,
                'material': 0,
            }],
        }],
        'bufferViews': [
            {'buffer': 0, 'byteOffset': 0, 'byteLength': len(pos_bytes), 'target': 34962},
            {'buffer': 0, 'byteOffset': len(pos_b), 'byteLength': len(nrm_bytes), 'target': 34962},
            {'buffer': 0, 'byteOffset': len(pos_b) + len(nrm_b), 'byteLength': len(idx_bytes), 'target': 34963},
        ],
        'accessors': [
            {'bufferView': 0, 'componentType': 5126, 'count': len(verts), 'type': 'VEC3',
             'min': [min(xs), min(ys), min(zs)], 'max': [max(xs), max(ys), max(zs)]},
            {'bufferView': 1, 'componentType': 5126, 'count': len(verts), 'type': 'VEC3'},
            {'bufferView': 2, 'componentType': 5123, 'count': len(idx), 'type': 'SCALAR'},
        ],
        'buffers': [{'byteLength': len(bin_chunk)}],
    }
    json_bytes = pad4(json.dumps(gltf, separators=(',', ':')).encode('utf-8'), b' ')
    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_chunk)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open('wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, total_len))
        f.write(struct.pack('<II', len(json_bytes), 0x4E4F534A))
        f.write(json_bytes)
        f.write(struct.pack('<II', len(bin_chunk), 0x004E4942))
        f.write(bin_chunk)
    print(f'wrote {out_path} ({total_len} bytes, {len(verts)} verts, {len(idx)//3} tris)')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    build_kettle_glb(args.out)
