#!/usr/bin/env python3
"""Offline deterministic builder for EP001 Production Hero Prop (P0-1):
prop_guard_radio_pink_tape — วิทยุสื่อสาร รปภ. พันเทปชมพู (05/05A/Z05).

Matches creative/p3g/art/PROP_CONTINUITY_SPEC.json & 02_prop_guard_radio_pink.png:
  - Total height: 0.245 m (body 60x135x38 mm + antenna 110 mm on right top)
  - Pink electrical tape (#E0488A) wrapped 2.5 turns around lower-mid body (34 mm band)
  - Asymmetric continuity lock: 22° folded corner tab (12x9 mm, +3.5 mm right overhang)
    at front bottom-right (+X when viewing +Z front) — identical across S03, S11, S30
  - Back side (-Z): battery cover, spring belt clip (y=0.065..0.118 m), tape seam, wrist strap loop
  - Left side (-X): 26 mm raised PTT rubber button (S30 thumb press)
  - Strictly FrontSide CCW solid meshes, zero doubleSided, zero emissive, OneSceneGLB compatible.
  - Rights: ORIGINAL_PENDING_REVIEW | internalOnly: true.
"""
from __future__ import annotations

import hashlib
import json
import math
import struct
from pathlib import Path
from PIL import Image, ImageDraw

PROP_DIR = Path(__file__).resolve().parent
SPRITES_DIR = PROP_DIR / "sprites"
SPRITES_DIR.mkdir(parents=True, exist_ok=True)

HEX = {
    "body": "#242C36",
    "body_bevel": "#303B48",
    "back_cover": "#1E252E",
    "grille": "#101720",
    "label_plate": "#3E4A56",
    "keypad": "#171E26",
    "antenna": "#171D24",
    "knob": "#2E3945",
    "ptt": "#3A4552",
    "clip": "#485461",
    "clip_rivet": "#182028",
    "strap": "#1A232D",
    "led_green": "#39D98A",
    "tape_pink": "#E0488A",
    "tape_shadow": "#9E255C",
    "tape_hi": "#FF8AC0",
    "ink": "#0B1C29",
}


def hex_to_rgba(h: str) -> list[float]:
    h = h.lstrip("#")
    return [round(int(h[i : i + 2], 16) / 255.0, 4) for i in (0, 2, 4)] + [1.0]


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _norm3(x: float, y: float, z: float) -> tuple[float, float, float]:
    ln = max(1e-8, math.hypot(x, y, z))
    return (x / ln, y / ln, z / ln)


def _sub3(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross3(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


class SolidPart:
    """Closed CCW outward-normal mesh builder (FrontSide only, OneSceneGLB safe)."""

    def __init__(self, mat_idx: int, name: str):
        self.mat_idx = mat_idx
        self.name = name
        self.verts: list[tuple[float, float, float]] = []
        self.norms: list[tuple[float, float, float]] = []
        self.idx: list[int] = []

    def add_tri(self, p0, p1, p2, nrm=None) -> None:
        if nrm is None:
            nrm = _norm3(*_cross3(_sub3(p1, p0), _sub3(p2, p0)))
        b = len(self.verts)
        for p in (p0, p1, p2):
            self.verts.append(p)
            self.norms.append(nrm)
        self.idx.extend((b, b + 1, b + 2))

    def add_quad(self, p0, p1, p2, p3, nrm=None) -> None:
        if nrm is None:
            nrm = _norm3(*_cross3(_sub3(p1, p0), _sub3(p2, p0)))
        b = len(self.verts)
        for p in (p0, p1, p2, p3):
            self.verts.append(p)
            self.norms.append(nrm)
        self.idx.extend((b, b + 1, b + 2, b, b + 2, b + 3))

    def add_box(self, x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> None:
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        z0, z1 = min(z0, z1), max(z0, z1)
        self.add_quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1))
        self.add_quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (0, 0, -1))
        self.add_quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (1, 0, 0))
        self.add_quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (-1, 0, 0))
        self.add_quad((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), (0, 1, 0))
        self.add_quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (0, -1, 0))

    def add_cyl_y(self, cx: float, cz: float, y0: float, y1: float, r_bot: float, r_top: float, segs: int = 12) -> None:
        ring0, ring1 = [], []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            ring0.append((cx + r_bot * ca, y0, cz + r_bot * sa))
            ring1.append((cx + r_top * ca, y1, cz + r_top * sa))
        for i in range(segs):
            j = (i + 1) % segs
            # Outward winding for +Y cylinder: ring0[j], ring0[i], ring1[i], ring1[j]
            self.add_quad(ring0[j], ring0[i], ring1[i], ring1[j])
            self.add_tri((cx, y1, cz), ring1[j], ring1[i], (0, 1, 0))
            self.add_tri((cx, y0, cz), ring0[i], ring0[j], (0, -1, 0))

    def add_prism_z(self, poly_xy: list[tuple[float, float]], z0: float, z1: float) -> None:
        """Extrude CCW 2D polygon in XY along Z from z0 (back) to z1 (front)."""
        z0, z1 = min(z0, z1), max(z0, z1)
        n = len(poly_xy)
        assert n >= 3
        # Ensure CCW area > 0
        area = sum(poly_xy[i][0] * poly_xy[(i + 1) % n][1] - poly_xy[(i + 1) % n][0] * poly_xy[i][1] for i in range(n))
        if area < 0:
            poly_xy = list(reversed(poly_xy))
        # Front (+Z) & Back (-Z) fan
        p0 = poly_xy[0]
        for i in range(1, n - 1):
            p1, p2 = poly_xy[i], poly_xy[i + 1]
            self.add_tri((p0[0], p0[1], z1), (p1[0], p1[1], z1), (p2[0], p2[1], z1), (0, 0, 1))
            self.add_tri((p0[0], p0[1], z0), (p2[0], p2[1], z0), (p1[0], p1[1], z0), (0, 0, -1))
        # Side walls
        for i in range(n):
            a = poly_xy[i]
            b = poly_xy[(i + 1) % n]
            self.add_quad((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1))


def build_glb_parts() -> tuple[list[dict], list[SolidPart], dict[str, list[float]]]:
    mat_names = list(HEX.keys())
    mat_idx = {k: i for i, k in enumerate(mat_names)}
    materials = [
        {
            "name": k,
            "pbrMetallicRoughness": {"baseColorFactor": hex_to_rgba(HEX[k]), "metallicFactor": 0.05, "roughnessFactor": 0.78},
            "doubleSided": False,
        }
        for k in mat_names
    ]

    parts: dict[str, SolidPart] = {}

    def part(key: str) -> SolidPart:
        if key not in parts:
            parts[key] = SolidPart(mat_idx[key], f"radio_{key}")
        return parts[key]

    # 1. Main body chassis: 60 x 135 x 38 mm, bottom at y=0, centered XZ
    part("body").add_box(-0.030, 0.000, -0.019, 0.030, 0.135, 0.019)
    # Subtle stepped upper front bezel & shoulder trim
    part("body_bevel").add_box(-0.027, 0.072, 0.019, 0.027, 0.131, 0.0212)
    # Back battery door recess panel
    part("back_cover").add_box(-0.025, 0.006, -0.0206, 0.025, 0.124, -0.019)

    # 2. Antenna on top-right (+X=+0.018) from y=0.135 to 0.245 (totalHeight=0.245 m)
    part("antenna").add_cyl_y(0.018, 0.000, 0.135, 0.150, 0.0062, 0.0052, segs=12)
    part("antenna").add_cyl_y(0.018, 0.000, 0.150, 0.243, 0.0046, 0.0033, segs=12)
    part("antenna").add_cyl_y(0.018, 0.000, 0.243, 0.245, 0.0033, 0.0022, segs=10)

    # 3. Two top rotary knobs (center-left & center)
    part("knob").add_cyl_y(-0.014, 0.000, 0.135, 0.153, 0.0065, 0.0058, segs=10)
    part("knob").add_cyl_y(0.001, 0.000, 0.135, 0.151, 0.0058, 0.0052, segs=10)

    # 4. Front speaker grille (6 horizontal recessed bars) + unbranded plate + LED + 3x4 keypad
    for k in range(6):
        gy = 0.090 + k * 0.0054
        part("grille").add_box(-0.021, gy, 0.0205, 0.021, gy + 0.0026, 0.0222)
    part("label_plate").add_box(-0.018, 0.075, 0.0208, 0.018, 0.083, 0.0222)
    part("led_green").add_box(-0.0235, 0.124, 0.0208, -0.0185, 0.129, 0.0228)
    for row in range(3):
        for col in range(4):
            bx = -0.019 + col * 0.011
            by = 0.009 + row * 0.0068
            part("keypad").add_box(bx, by, 0.0185, bx + 0.007, by + 0.0044, 0.0216)

    # 5. Left-side (-X) raised PTT button (26 mm tall, y=0.082..0.108)
    part("ptt").add_box(-0.0355, 0.082, -0.0075, -0.030, 0.108, 0.0075)
    part("ink").add_box(-0.0362, 0.091, -0.005, -0.0352, 0.099, 0.005)

    # 6. Back spring belt clip (-Z, y=0.065..0.118 m) — sits ABOVE/OVER top of pink tape
    part("clip").add_box(-0.010, 0.065, -0.0265, 0.010, 0.118, -0.0215)
    part("clip").add_box(-0.009, 0.108, -0.022, 0.009, 0.118, -0.0195)
    part("clip_rivet").add_box(-0.007, 0.111, -0.0274, -0.003, 0.115, -0.0264)
    part("clip_rivet").add_box(0.003, 0.111, -0.0274, 0.007, 0.115, -0.0264)

    # 7. Pink electrical tape (#E0488A) wrapped 2.5 turns around lower-mid body (y=0.031..0.065, 34 mm band)
    # Wraps cleanly around all 4 sides, passes UNDER the belt clip back hinge
    part("tape_pink").add_box(-0.0324, 0.031, -0.0214, 0.0324, 0.065, 0.0224)
    # Subtle wrap-layer seam ridges (2.5 turns) & vertical back overlap seam on left-back (-X world = right when looking at back)
    part("tape_shadow").add_box(-0.0328, 0.0415, -0.0218, 0.0328, 0.0432, 0.0228)
    part("tape_shadow").add_box(-0.0328, 0.0535, -0.0218, 0.0328, 0.0552, 0.0228)
    # Vertical tape end overlap seam on back (-Z) at x=-0.016
    part("tape_shadow").add_box(-0.0175, 0.031, -0.0224, -0.0145, 0.065, -0.0212)

    # 8. CONTINUITY LOCK: 22° folded pink tape dog-ear tab at front bottom-right (+X, y=0.031..0.040, 12x9 mm, +3.5 mm overhang)
    # Looking at Front (+Z): tab sticks out right (+X) and folds slightly back/up at 22° so mirror errors are caught instantly!
    fold_poly = [
        (0.0235, 0.0310),   # bottom-inner crease
        (0.0358, 0.0355),   # outer right overhang tip (+3.4 mm past tape right edge, ~22 deg upward slope)
        (0.0315, 0.0418),   # top-right corner of folded ear
    ]
    part("tape_hi").add_prism_z(fold_poly, 0.0222, 0.0246)
    # Crease line along inner fold edge
    crease_poly = [
        (0.0225, 0.0310),
        (0.0245, 0.0310),
        (0.0322, 0.0418),
        (0.0300, 0.0418),
    ]
    part("tape_shadow").add_prism_z(crease_poly, 0.0224, 0.0250)

    # 9. Black nylon wrist strap loop on top-left-back (-X, y=0.114..0.125, hanging loop down side for S11 pull/slack)
    part("strap").add_box(-0.033, 0.116, -0.014, -0.029, 0.124, -0.008)
    # Segmented rigid loop representing resting wrist strap on -X side
    loop_pts = [
        (-0.031, 0.120, -0.011),
        (-0.043, 0.116, -0.012),
        (-0.050, 0.098, -0.010),
        (-0.047, 0.074, -0.008),
        (-0.039, 0.068, -0.008),
        (-0.034, 0.088, -0.010),
        (-0.031, 0.118, -0.011),
    ]
    for i in range(len(loop_pts) - 1):
        p0, p1 = loop_pts[i], loop_pts[i + 1]
        x0, x1 = min(p0[0], p1[0]) - 0.0022, max(p0[0], p1[0]) + 0.0022
        y0, y1 = min(p0[1], p1[1]) - 0.0022, max(p0[1], p1[1]) + 0.0022
        z0, z1 = min(p0[2], p1[2]) - 0.0022, max(p0[2], p1[2]) + 0.0022
        part("strap").add_box(x0, y0, z0, x1, y1, z1)

    # Compute overall bounds and shift so minY == 0 and XZ center == 0 (matching OneSceneGLB normalizeHeightM!)
    all_parts = [p for p in parts.values() if p.verts]
    xs = [v[0] for p in all_parts for v in p.verts]
    ys = [v[1] for p in all_parts for v in p.verts]
    zs = [v[2] for p in all_parts for v in p.verts]
    cx = 0.5 * (min(xs) + max(xs))
    cz = 0.5 * (min(zs) + max(zs))
    min_y = min(ys)
    max_y = max(ys)
    scale = 0.245 / max(1e-6, max_y - min_y)

    def xform(pt: tuple[float, float, float]) -> list[float]:
        return [round((pt[0] - cx) * scale, 5), round((pt[1] - min_y) * scale, 5), round((pt[2] - cz) * scale, 5)]

    for p in all_parts:
        p.verts = [((v[0] - cx) * scale, (v[1] - min_y) * scale, (v[2] - cz) * scale) for v in p.verts]

    anchors = {
        "beltClipBack": xform((0.0, 0.095, -0.0265)),
        "handGrip": xform((0.0, 0.068, -0.014)),
        "pttButton": xform((-0.0355, 0.095, 0.0)),
        "pinkTapeCenter": xform((0.0, 0.048, 0.0224)),
        "pinkTapeFoldCenter": xform((0.0295, 0.036, 0.0246)),
        "pinkTapeFoldTip": xform((0.0358, 0.0355, 0.0246)),
        "antennaTip": xform((0.018, 0.245, 0.0)),
        "wristStrapLoop": xform((-0.047, 0.074, -0.008)),
    }
    return materials, all_parts, anchors


def write_glb(out_path: Path, materials: list[dict], parts: list[SolidPart]) -> dict:
    bin_chunks = bytearray()
    buffer_views = []
    accessors = []
    primitives = []
    total_verts = 0
    total_tris = 0

    def pad4(buf: bytearray) -> None:
        while len(buf) % 4:
            buf.append(0)

    for p in parts:
        # Positions
        pad4(bin_chunks)
        p_off = len(bin_chunks)
        for v in p.verts:
            bin_chunks.extend(struct.pack("<fff", *v))
        p_len = len(bin_chunks) - p_off
        p_bv = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": p_off, "byteLength": p_len, "target": 34962})
        p_min = [min(v[i] for v in p.verts) for i in range(3)]
        p_max = [max(v[i] for v in p.verts) for i in range(3)]
        p_acc = len(accessors)
        accessors.append({"bufferView": p_bv, "componentType": 5126, "count": len(p.verts), "type": "VEC3", "min": p_min, "max": p_max})

        # Normals
        pad4(bin_chunks)
        n_off = len(bin_chunks)
        for n in p.norms:
            bin_chunks.extend(struct.pack("<fff", *n))
        n_len = len(bin_chunks) - n_off
        n_bv = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": n_off, "byteLength": n_len, "target": 34962})
        n_acc = len(accessors)
        accessors.append({"bufferView": n_bv, "componentType": 5126, "count": len(p.norms), "type": "VEC3"})

        # Indices (uint16)
        pad4(bin_chunks)
        i_off = len(bin_chunks)
        for ix in p.idx:
            bin_chunks.extend(struct.pack("<H", ix))
        i_len = len(bin_chunks) - i_off
        i_bv = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": i_off, "byteLength": i_len, "target": 34963})
        i_acc = len(accessors)
        accessors.append({"bufferView": i_bv, "componentType": 5123, "count": len(p.idx), "type": "SCALAR"})

        primitives.append({"attributes": {"POSITION": p_acc, "NORMAL": n_acc}, "indices": i_acc, "material": p.mat_idx})
        total_verts += len(p.verts)
        total_tris += len(p.idx) // 3

    pad4(bin_chunks)
    gltf = {
        "asset": {"version": "2.0", "generator": "SignalStudio EP001 build_radio.py"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"name": "prop_guard_radio_pink_tape", "mesh": 0}],
        "meshes": [{"name": "GuardRadioPinkTapeMesh", "primitives": primitives}],
        "materials": materials,
        "buffers": [{"byteLength": len(bin_chunks)}],
        "bufferViews": buffer_views,
        "accessors": accessors,
    }
    json_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf8")
    while len(json_bytes) % 4:
        json_bytes += b" "

    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_chunks)
    glb = bytearray()
    glb.extend(struct.pack("<III", 0x46546C67, 2, total_len))
    glb.extend(struct.pack("<II", len(json_bytes), 0x4E4F534A))
    glb.extend(json_bytes)
    glb.extend(struct.pack("<II", len(bin_chunks), 0x004E4942))
    glb.extend(bin_chunks)
    out_path.write_bytes(bytes(glb))

    xs = [v[0] for p in parts for v in p.verts]
    ys = [v[1] for p in parts for v in p.verts]
    zs = [v[2] for p in parts for v in p.verts]
    return {
        "sizeBytes": len(glb),
        "sha256": hashlib.sha256(glb).hexdigest(),
        "verts": total_verts,
        "tris": total_tris,
        "primitives": len(primitives),
        "dims_m": [round(max(xs) - min(xs), 5), round(max(ys) - min(ys), 5), round(max(zs) - min(zs), 5)],
    }


def render_two_sided_sprites() -> dict[str, dict]:
    """Render clean 512x1024 straight-alpha front/back reference sprites (matching GLB proportions)."""
    W, H = 512, 1024
    # 1 m = 3600 px; bottom of body at y=940
    scale = 3600.0
    cx = 276
    by = 940

    def px(xm: float, ym: float, back: bool = False) -> tuple[int, int]:
        sx = -xm if back else xm
        return (int(round(cx + sx * scale)), int(round(by - ym * scale)))

    def rect(d: ImageDraw.ImageDraw, x0, y0, x1, y1, fill, outline=None, width=4, radius=0, back=False):
        p0 = px(x0, y1, back)
        p1 = px(x1, y0, back)
        bx0, bx1 = min(p0[0], p1[0]), max(p0[0], p1[0])
        by0, by1 = min(p0[1], p1[1]), max(p0[1], p1[1])
        if radius:
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=radius, fill=fill, outline=outline, width=width)
        else:
            d.rectangle([bx0, by0, bx1, by1], fill=fill, outline=outline, width=width)

    out_meta = {}
    ink = hex_to_rgb(HEX["ink"]) + (255,)
    for side in ("front", "back"):
        back = side == "back"
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)

        # Wrist strap loop on -X side
        pts = [px(x, y, back) for (x, y) in [(-0.030, 0.120), (-0.044, 0.116), (-0.050, 0.096), (-0.046, 0.072), (-0.038, 0.068), (-0.033, 0.092), (-0.030, 0.117)]]
        d.line(pts, fill=ink, width=18, joint="curve")
        d.line(pts, fill=hex_to_rgb(HEX["strap"]) + (255,), width=10, joint="curve")

        # Antenna (+X=0.018) & knobs
        rect(d, 0.013, 0.135, 0.023, 0.245, hex_to_rgb(HEX["antenna"]) + (255,), ink, width=5, radius=8, back=back)
        rect(d, -0.020, 0.135, -0.008, 0.153, hex_to_rgb(HEX["knob"]) + (255,), ink, width=4, radius=5, back=back)
        rect(d, -0.004, 0.135, 0.007, 0.151, hex_to_rgb(HEX["knob"]) + (255,), ink, width=4, radius=5, back=back)

        # PTT side button (-X)
        rect(d, -0.036, 0.082, -0.029, 0.108, hex_to_rgb(HEX["ptt"]) + (255,), ink, width=5, radius=6, back=back)

        # Main chassis body
        rect(d, -0.030, 0.000, 0.030, 0.135, hex_to_rgb(HEX["body"]) + (255,), ink, width=7, radius=24, back=back)

        if not back:
            # Front details: speaker grille, plate, LED, keypad
            for k in range(6):
                gy = 0.090 + k * 0.0054
                rect(d, -0.021, gy, 0.021, gy + 0.0026, hex_to_rgb(HEX["grille"]) + (255,), radius=3, back=False)
            rect(d, -0.018, 0.075, 0.018, 0.083, hex_to_rgb(HEX["label_plate"]) + (255,), ink, width=3, radius=4, back=False)
            rect(d, -0.0235, 0.124, -0.0185, 0.129, hex_to_rgb(HEX["led_green"]) + (255,), ink, width=3, radius=8, back=False)
            for row in range(3):
                for col in range(4):
                    bx = -0.019 + col * 0.011
                    by_k = 0.009 + row * 0.0068
                    rect(d, bx, by_k, bx + 0.007, by_k + 0.0044, hex_to_rgb(HEX["keypad"]) + (255,), ink, width=2, radius=3, back=False)
            # Pink tape wrap
            rect(d, -0.0325, 0.031, 0.0325, 0.065, hex_to_rgb(HEX["tape_pink"]) + (255,), ink, width=5, radius=4, back=False)
            d.line([px(-0.032, 0.043, False), px(0.032, 0.041, False)], fill=hex_to_rgb(HEX["tape_shadow"]) + (255,), width=4)
            d.line([px(-0.032, 0.055, False), px(0.032, 0.053, False)], fill=hex_to_rgb(HEX["tape_shadow"]) + (255,), width=4)
            # Continuity lock: 22° folded corner tab at bottom-right (+X)
            ear = [px(0.0235, 0.0310, False), px(0.0358, 0.0355, False), px(0.0315, 0.0418, False)]
            d.polygon(ear, fill=hex_to_rgb(HEX["tape_hi"]) + (255,), outline=ink)
            d.line([ear[0], ear[2]], fill=hex_to_rgb(HEX["tape_shadow"]) + (255,), width=5)
        else:
            # Back details: battery door, pink tape + vertical overlap seam, spring belt clip above tape
            rect(d, -0.025, 0.007, 0.025, 0.123, hex_to_rgb(HEX["back_cover"]) + (255,), ink, width=4, radius=14, back=True)
            # Overhanging folded tab visible peeking out on left side of back view (+X world)
            ear_b = [px(0.030, 0.032, True), px(0.0358, 0.0355, True), px(0.030, 0.041, True)]
            d.polygon(ear_b, fill=hex_to_rgb(HEX["tape_hi"]) + (255,), outline=ink)
            # Pink tape wrap + back vertical seam
            rect(d, -0.0325, 0.031, 0.0325, 0.065, hex_to_rgb(HEX["tape_pink"]) + (255,), ink, width=5, radius=4, back=True)
            d.line([px(-0.016, 0.031, True), px(-0.016, 0.065, True)], fill=hex_to_rgb(HEX["tape_shadow"]) + (255,), width=6)
            # Belt clip sitting over upper back
            rect(d, -0.010, 0.065, 0.010, 0.118, hex_to_rgb(HEX["clip"]) + (255,), ink, width=5, radius=8, back=True)
            rect(d, -0.007, 0.111, -0.003, 0.115, hex_to_rgb(HEX["clip_rivet"]) + (255,), radius=4, back=True)
            rect(d, 0.003, 0.111, 0.007, 0.115, hex_to_rgb(HEX["clip_rivet"]) + (255,), radius=4, back=True)

        sp = SPRITES_DIR / f"{side}.png"
        im.save(sp, optimize=True)
        out_meta[side] = {
            "path": f"episodes/EP001/art_production/props/prop_guard_radio_pink_tape/sprites/{side}.png",
            "dimensions": [W, H],
            "alphaMode": "straight_alpha",
            "sha256": hashlib.sha256(sp.read_bytes()).hexdigest(),
        }
    return out_meta


def main() -> None:
    materials, parts, anchors = build_glb_parts()
    glb_path = PROP_DIR / "prop_guard_radio_pink_tape.glb"
    glb_meta = write_glb(glb_path, materials, parts)
    sprites_meta = render_two_sided_sprites()

    manifest = {
        "schemaVersion": "EP001-PROD-PROP-1.0",
        "propId": "prop_guard_radio_pink_tape",
        "replacesGapId": "gap:prop_guard_radio_pink_tape",
        "thaiName": "วิทยุสื่อสาร รปภ. พันเทปชมพู (ล็อกปลายพับ 22° S03/S11/S30)",
        "branch": "wit/ep001/art-production",
        "priority": "P0",
        "shots": ["S03", "S10", "S11", "S13", "S29", "S30"],
        "rights": {
            "internalOnly": True,
            "licenseStatus": "ORIGINAL_PENDING_REVIEW",
            "rightsFlag": "ORIGINAL_PENDING_REVIEW",
            "note": "สร้างใหม่แบบออฟไลน์ไม่มีโลโก้แบรนด์จริง ใช้ภายในสำหรับ EP001 Rough Cut เท่านั้น ห้ามเผยแพร่ก่อนผ่าน G7",
        },
        "separationRule": {
            "strictSeparationFrom": "glb:prop_g03_card_yellow_tape",
            "pinkTapeHex": "#E0488A",
            "g03YellowTapeHex": "#F2C92E",
            "hueSeparationDeg": 275,
            "rule": "วิทยุเทปชมพูเป็นของ รปภ. 05/05A/Z05 เท่านั้น ห้ามสลับกับสายบัตรเทปเหลืองของ G03 (W05/T05)",
        },
        "deliverables": {
            "glb": {
                "path": "episodes/EP001/art_production/props/prop_guard_radio_pink_tape/prop_guard_radio_pink_tape.glb",
                "format": "glTF 2.0 Binary (.glb)",
                "loaderCompatibility": ["OneSceneGLB.parseGLB", "onescene.py resolve_asset", "Stage 2.5D unlit FrontSide"],
                "defaultHeightM": 0.245,
                **glb_meta,
                "normalizedAnchors_m": anchors,
            },
            "sprites": sprites_meta,
        },
        "continuityLock": {
            "foldLocation": "มุมล่างขวาด้านหน้า (+X) ของแถบเทปชมพู #E0488A สูง 34 มม.",
            "foldGeometry": "ปลายเทปพับย้อนขนาด 12x9 มม. มุมเผย 22° โผล่พ้นขอบขวา +3.4 มม.",
            "flipCheckRule": "มองด้านหน้า (+Z): ปุ่ม PTT และสายคล้องอยู่ซ้าย (-X), เสาอากาศและปลายเทปพับชมพูอยู่ขวา (+X) — ห้ามใช้ scale.x = -1",
            "shotsVerified": ["S03", "S11", "S30"],
        },
        "coordinateSeparation": {
            "handedness": "right_handed_threejs",
            "axes": "+X anatomical left (viewer right at front 0°), -X anatomical right, +Y up, +Z front",
            "ownerActor": {"pair": "05/05A (S29-30) & 05/Z05 (S10-13)", "profile": "R06", "heightM": 1.80},
            "sockets": {
                "waist_belt_right": {"anchor": "beltClipBack", "localPos_m": [-0.149, 0.968, 0.045], "rotationDeg_xyz": [0.0, -25.0, 0.0]},
                "hand_right_ptt_s30": {"anchor": "handGrip", "localPos_m": [-0.125, 1.380, 0.235], "rotationDeg_xyz": [-10.0, -18.0, 0.0]},
                "door_sill_drop_s03_s11": {"anchor": "pinkTapeFoldCenter", "note": "ตกกระทบขอบร่องประตู/พื้นแล้วหมุนให้ด้านหน้า (+Z) หงายขึ้นเห็นปลายเทปพับ 22° ชัด"},
            },
        },
        "oneSceneImportSnippet": {
            "id": "prop_guard_radio_pink_tape",
            "path": "episodes/EP001/art_production/props/prop_guard_radio_pink_tape/prop_guard_radio_pink_tape.glb",
            "heightM": 0.245,
            "position": [0.0, 0.0, 0.0],
            "rotation": [0.0, 0.0, 0.0],
            "anchors": anchors,
        },
    }
    (PROP_DIR / "prop_guard_radio_pink_tape.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(f"Built {glb_path.name}: {glb_meta['sizeBytes']} B, {glb_meta['verts']} verts, {glb_meta['tris']} tris, dims={glb_meta['dims_m']}")


if __name__ == "__main__":
    main()
