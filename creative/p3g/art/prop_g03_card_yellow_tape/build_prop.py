#!/usr/bin/env python3
"""Offline deterministic builder for EP001 P3-G Hero Prop: prop_g03_card_yellow_tape.

Outputs inside creative/p3g/art/prop_g03_card_yellow_tape/:
  - prop_g03_card_yellow_tape.glb   (Binary glTF 2.0, OneSceneGLB.parseGLB compatible, 1:1 metres)
  - prop_g03_card_yellow_tape.json  (Import manifest, scale, W16 buckle F2940, local vs world coords)
  - sprites/front.png & back.png    (Two-sided straight-alpha 512x1024 reference/billboard sprites)
  - flip_check_sheet.png            (3D GLB projection proof: Front, Back, 135 deg, Flip FAIL, W16 F2940)

Zero external 3D dependencies, zero paid APIs, internal only (ORIGINAL_PENDING_REVIEW).
"""
from __future__ import annotations

import hashlib
import json
import math
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PROP_DIR = Path(__file__).resolve().parent
SPRITES_DIR = PROP_DIR / "sprites"
SPRITES_DIR.mkdir(parents=True, exist_ok=True)

THAI_FONT = Path("/usr/share/fonts/opentype/tlwg/Loma.otf")
THAI_BOLD = Path("/usr/share/fonts/opentype/tlwg/Loma-Bold.otf")

# Exact TRUE F3 / PROP_CONTINUITY_SPEC.json palette
HEX = {
    "sleeve": "#D8E2E6",
    "front_base": "#F3EFE4",
    "header_blue": "#2A4B7C",
    "header_light": "#B5CCE8",
    "photo_bg": "#A8BDC9",
    "photo_head": "#5F7685",
    "photo_shirt": "#11918E",
    "text_dark": "#4E5B66",
    "text_muted": "#8C99A3",
    "ink": "#0B1C29",
    "back_base": "#E7E2D6",
    "mag_stripe": "#232A31",
    "back_lines": "#9CA5AB",
    "clip": "#3B4652",
    "clip_rivet": "#1A2229",
    "clip_spring": "#637382",
    "lanyard": "#1D2B3D",
    "tape_main": "#F2C92E",
    "tape_hi": "#FFF1A8",
    "tape_crease": "#C79A18",
}

SYMBOL_FALLBACK = {"→": "->", "←": "<-", "↑": "^", "↓": "v", "≤": "<=", "≥": ">="}


def clean(txt: str) -> str:
    for k, v in SYMBOL_FALLBACK.items():
        txt = txt.replace(k, v)
    return txt


def hex_to_linear_rgba(h: str) -> list[float]:
    """Convert sRGB hex to linear RGBA for glTF baseColorFactor (so Three.js toon reads accurately)."""
    h = h.lstrip("#")
    rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    # OneScene glb_loader passes baseColorFactor straight into new THREE.Color(r,g,b)
    # without sRGB->linear conversion, matching build_ep003_glb_library.py conventions.
    return [round(rgb[0], 4), round(rgb[1], 4), round(rgb[2], 4), 1.0]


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


def _dot3(a, b) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


class SolidPart:
    """Closed solid mesh builder (FrontSide CCW outward normals, zero doubleSided)."""

    def __init__(self, mat_idx: int, name: str):
        self.mat_idx = mat_idx
        self.name = name
        self.verts: list[tuple[float, float, float]] = []
        self.norms: list[tuple[float, float, float]] = []
        self.idx: list[int] = []

    def add_tri(self, p0, p1, p2, nrm=None) -> None:
        if nrm is None:
            nrm = _norm3(*_cross3(_sub3(p1, p0), _sub3(p2, p0)))
        base = len(self.verts)
        for p in (p0, p1, p2):
            self.verts.append(p)
            self.norms.append(nrm)
        self.idx.extend((base, base + 1, base + 2))

    def add_quad(self, p0, p1, p2, p3, nrm=None) -> None:
        if nrm is None:
            nrm = _norm3(*_cross3(_sub3(p1, p0), _sub3(p2, p0)))
        base = len(self.verts)
        for p in (p0, p1, p2, p3):
            self.verts.append(p)
            self.norms.append(nrm)
        self.idx.extend((base, base + 1, base + 2, base, base + 2, base + 3))

    def add_box(self, x0: float, y0: float, z0: float, x1: float, y1: float, z1: float) -> None:
        # Enforce x0<x1, y0<y1, z0<z1 so CCW winding always faces outward
        x0, x1 = min(x0, x1), max(x0, x1)
        y0, y1 = min(y0, y1), max(y0, y1)
        z0, z1 = min(z0, z1), max(z0, z1)
        # +Z front
        self.add_quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0.0, 0.0, 1.0))
        # -Z back
        self.add_quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (0.0, 0.0, -1.0))
        # +X right
        self.add_quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (1.0, 0.0, 0.0))
        # -X left
        self.add_quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (-1.0, 0.0, 0.0))
        # +Y top
        self.add_quad((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), (0.0, 1.0, 0.0))
        # -Y bottom
        self.add_quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (0.0, -1.0, 0.0))

    def add_extruded_poly_z(self, pts_xy: list[tuple[float, float]], z0: float, z1: float) -> None:
        """Extrude a CCW convex polygon in XY along Z from z0 (back) to z1 (front)."""
        z0, z1 = min(z0, z1), max(z0, z1)
        # Ensure CCW in XY (positive signed area)
        area = 0.0
        n = len(pts_xy)
        for i in range(n):
            x_a, y_a = pts_xy[i]
            x_b, y_b = pts_xy[(i + 1) % n]
            area += x_a * y_b - x_b * y_a
        if area < 0:
            pts_xy = list(reversed(pts_xy))
        # Front face (+Z, CCW)
        for i in range(1, n - 1):
            self.add_tri(
                (pts_xy[0][0], pts_xy[0][1], z1),
                (pts_xy[i][0], pts_xy[i][1], z1),
                (pts_xy[i + 1][0], pts_xy[i + 1][1], z1),
                (0.0, 0.0, 1.0),
            )
        # Back face (-Z, reversed winding so normal faces -Z)
        for i in range(1, n - 1):
            self.add_tri(
                (pts_xy[0][0], pts_xy[0][1], z0),
                (pts_xy[i + 1][0], pts_xy[i + 1][1], z0),
                (pts_xy[i][0], pts_xy[i][1], z0),
                (0.0, 0.0, -1.0),
            )
        # Side walls (outward normal)
        for i in range(n):
            xa, ya = pts_xy[i]
            xb, yb = pts_xy[(i + 1) % n]
            nx, ny, _ = _norm3(yb - ya, -(xb - xa), 0.0)
            self.add_quad((xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1), (nx, ny, 0.0))

    def add_ribbon_path(self, centerline: list[tuple[float, float, float]], width: float, thick: float) -> None:
        """Build a closed flat strap ribbon along a 3D centerline in the XY plane (width along normal in XY, thick along Z)."""
        hw = width * 0.5
        ht = thick * 0.5
        rings = []
        n = len(centerline)
        for i, (px, py, pz) in enumerate(centerline):
            if i == 0:
                tx, ty = centerline[1][0] - px, centerline[1][1] - py
            elif i == n - 1:
                tx, ty = px - centerline[i - 1][0], py - centerline[i - 1][1]
            else:
                tx, ty = centerline[i + 1][0] - centerline[i - 1][0], centerline[i + 1][1] - centerline[i - 1][1]
            ln = max(1e-8, math.hypot(tx, ty))
            tx, ty = tx / ln, ty / ln
            # Perpendicular in XY (to right of tangent)
            nx, ny = ty, -tx
            rings.append((
                (px - nx * hw, py - ny * hw, pz + ht),  # 0: left-front
                (px + nx * hw, py + ny * hw, pz + ht),  # 1: right-front
                (px + nx * hw, py + ny * hw, pz - ht),  # 2: right-back
                (px - nx * hw, py - ny * hw, pz - ht),  # 3: left-back
            ))
        # Connect segments with outward normals
        for i in range(n - 1):
            a = rings[i]
            b = rings[i + 1]
            # Front (+Z)
            self.add_quad(a[0], a[1], b[1], b[0], (0.0, 0.0, 1.0))
            # Back (-Z)
            self.add_quad(a[2], a[3], b[3], b[2], (0.0, 0.0, -1.0))
            # Right side
            self.add_quad(a[1], a[2], b[2], b[1])
            # Left side
            self.add_quad(a[3], a[0], b[0], b[3])
        # End caps
        self.add_quad(rings[0][3], rings[0][2], rings[0][1], rings[0][0])
        self.add_quad(rings[-1][0], rings[-1][1], rings[-1][2], rings[-1][3])


def _pad4(b: bytes, fill: bytes = b"\x00") -> bytes:
    rem = len(b) % 4
    return b if rem == 0 else b + fill * (4 - rem)


def build_prop_geometry() -> tuple[list[dict], list[SolidPart], dict[str, tuple[float, float, float]], dict]:
    """Construct prop_g03_card_yellow_tape at exact 1:1 physical metres (+Y up, +Z front, +X right).

    Dimensions strictly follow creative/p3g/art/PROP_CONTINUITY_SPEC.json:
      - Sleeve: 0.068 x 0.102 x 0.005 m  (y = 0.000 .. 0.102)
      - Card:   0.054 x 0.086 m          (y = 0.006 .. 0.092)
      - Clip:   0.018 x 0.028 m          (y = 0.098 .. 0.126)
      - Tape:   0.022 x 0.030 m          (y = 0.110 .. 0.140, +8mm..+38mm above sleeve top)
      - Fold:   28.00 deg down-left triangular dog-ear, 18mm x 12mm, +3mm overhang on +X (front-right / back-left)
      - Lanyard strap: 15mm flat navy ribbon rising to neck loop top at y = 0.420 m
    """
    mat_specs = [
        ("CardSleeve", HEX["sleeve"]),           # 0
        ("CardFrontBase", HEX["front_base"]),    # 1
        ("CardHeaderBlue", HEX["header_blue"]),  # 2
        ("CardHeaderLight", HEX["header_light"]),# 3
        ("CardPhotoBg", HEX["photo_bg"]),        # 4
        ("CardPhotoHead", HEX["photo_head"]),    # 5
        ("CardPhotoShirt", HEX["photo_shirt"]),  # 6
        ("CardTextDark", HEX["text_dark"]),      # 7
        ("CardInkBarcode", HEX["ink"]),          # 8
        ("CardBackBase", HEX["back_base"]),      # 9
        ("CardMagStripe", HEX["mag_stripe"]),    # 10
        ("CardBackLines", HEX["back_lines"]),    # 11
        ("PlasticClip", HEX["clip"]),            # 12
        ("ClipRivetFront", HEX["clip_rivet"]),   # 13
        ("ClipSpringBack", HEX["clip_spring"]),  # 14
        ("LanyardNavy", HEX["lanyard"]),         # 15
        ("YellowTapeMain", HEX["tape_main"]),    # 16
        ("YellowTapeFoldHi", HEX["tape_hi"]),    # 17
        ("YellowTapeCrease", HEX["tape_crease"]),# 18
    ]

    materials = [
        {
            "name": name,
            "pbrMetallicRoughness": {
                "baseColorFactor": hex_to_linear_rgba(hx),
                "metallicFactor": 0.0,
                "roughnessFactor": 0.85,
            },
            # Explicitly no doubleSided, no emissive -> safe in both OneScene and Stage 2.5D unlit
        }
        for name, hx in mat_specs
    ]
    parts = [SolidPart(i, name) for i, (name, _) in enumerate(mat_specs)]
    P = {p.name: p for p in parts}

    # 1. Clear plastic sleeve (68 x 102 x 5 mm): built around slot punch at top so slot is real
    # Bottom + main body: y=0.000..0.094
    P["CardSleeve"].add_box(-0.034, 0.000, -0.0025, 0.034, 0.094, 0.0025)
    # Slot punch sides: y=0.094..0.099, gap x in [-0.010, +0.010]
    P["CardSleeve"].add_box(-0.034, 0.094, -0.0025, -0.010, 0.099, 0.0025)
    P["CardSleeve"].add_box(0.010, 0.094, -0.0025, 0.034, 0.099, 0.0025)
    # Top rim above slot: y=0.099..0.102
    P["CardSleeve"].add_box(-0.034, 0.099, -0.0025, 0.034, 0.102, 0.0025)

    # 2. Front card face (+Z only, 54 x 86 mm: x=-0.027..+0.027, y=0.006..0.092)
    P["CardFrontBase"].add_box(-0.027, 0.006, 0.0025, 0.027, 0.092, 0.0033)
    # Blue factory header strip (y=0.076..0.092)
    P["CardHeaderBlue"].add_box(-0.027, 0.076, 0.0033, 0.027, 0.092, 0.0039)
    P["CardHeaderLight"].add_box(-0.019, 0.082, 0.0039, 0.019, 0.086, 0.0043)
    # Portrait photo frame (28 x 32 mm: x=-0.014..+0.014, y=0.038..0.070)
    P["CardPhotoBg"].add_box(-0.014, 0.038, 0.0033, 0.014, 0.070, 0.0039)
    P["CardPhotoHead"].add_box(-0.0055, 0.052, 0.0039, 0.0055, 0.064, 0.0044)
    P["CardPhotoShirt"].add_box(-0.0105, 0.038, 0.0039, 0.0105, 0.051, 0.0044)
    # Name / ID bars
    P["CardTextDark"].add_box(-0.019, 0.028, 0.0033, 0.019, 0.032, 0.0039)
    P["CardBackLines"].add_box(-0.014, 0.021, 0.0033, 0.014, 0.024, 0.0038)
    # Barcode (7 distinct crisp vertical bars along bottom, asymmetric spacing for flip clarity)
    barcode_x = [(-0.020, -0.017), (-0.015, -0.013), (-0.010, -0.006), (-0.003, -0.001), (0.002, 0.006), (0.009, 0.011), (0.014, 0.020)]
    for bx0, bx1 in barcode_x:
        P["CardInkBarcode"].add_box(bx0, 0.009, 0.0033, bx1, 0.017, 0.0039)

    # 3. Back card face (-Z only, 54 x 86 mm: distinct back details!)
    P["CardBackBase"].add_box(-0.027, 0.006, -0.0033, 0.027, 0.092, -0.0025)
    # Black magnetic stripe near top back (y=0.068..0.080)
    P["CardMagStripe"].add_box(-0.027, 0.068, -0.0040, 0.027, 0.080, -0.0033)
    # Back notice lines (3 horizontal strips)
    for ly in (0.048, 0.040, 0.032):
        P["CardBackLines"].add_box(-0.018, ly, -0.0038, 0.018, ly + 0.003, -0.0033)

    # 4. Plastic clip (18 x 28 mm, y=0.098..0.126, bridges sleeve slot and strap)
    P["PlasticClip"].add_box(-0.009, 0.098, -0.0045, 0.009, 0.126, 0.0045)
    # Front rivet dot (+Z)
    P["ClipRivetFront"].add_box(-0.003, 0.103, 0.0045, 0.003, 0.109, 0.0054)
    # Back spring lever (-Z) -> physical contact point against W16 strap buckle at F2940!
    P["ClipSpringBack"].add_box(-0.0045, 0.105, -0.0072, 0.0045, 0.122, -0.0045)

    # 5. Yellow tape band wrapping strap above clip (22 x 30 mm, y=0.110..0.140, +8mm..+38mm above sleeve top 0.102)
    P["YellowTapeMain"].add_box(-0.011, 0.110, -0.0055, 0.011, 0.140, 0.0055)

    # 6. CONTINUITY LOCK: Exact 28.00 deg triangular dog-ear fold on Front (+Z), 18 x 12 mm, +3mm right overhang
    tan28 = math.tan(math.radians(28.0))
    fold_dx = 0.0180                      # 18.0 mm horizontal span from x=+0.0110 to x=-0.0070
    fold_dy_slope = fold_dx * tan28       # 9.5708 mm vertical drop at 28 deg
    p0_xy = (0.0110, 0.1370)              # Top-right hinge corner on tape edge
    p1_xy = (0.0110 - fold_dx, 0.1370 - fold_dy_slope)  # (-0.0070, 0.12743) pointing down-left!
    p2_xy = (0.0140, 0.1250)              # Bottom-right overhang (+3mm past +0.011 -> +0.014, total height 12.0mm!)

    # Fold shadow/crease wedge directly under the folded flap (+Z = 0.0055..0.0064)
    P["YellowTapeCrease"].add_extruded_poly_z(
        [(p0_xy[0], p0_xy[1] - 0.0012), (p1_xy[0] - 0.0005, p1_xy[1] - 0.0016), (p2_xy[0] - 0.0005, p2_xy[1] - 0.0014)],
        0.0055,
        0.0064,
    )
    # Main raised 28-deg triangular folded flap (+Z = 0.0062..0.0080)
    P["YellowTapeFoldHi"].add_extruded_poly_z([p0_xy, p1_xy, p2_xy], 0.0062, 0.0080)
    # Overhang tab thickness bridging front-to-back (+X = +0.0110..+0.0140) so BACK (-Z) sees 3mm tip on LEFT!
    P["YellowTapeMain"].add_extruded_poly_z(
        [(0.0110, 0.1355), (0.0110, 0.1250), (0.0140, 0.1250), (0.0140, 0.1315)],
        -0.0025,
        0.0062,
    )
    # Secondary horizontal crease below fold on Front (9 mm wide, y=0.1185..0.1205)
    P["YellowTapeCrease"].add_box(-0.0050, 0.1185, 0.0055, 0.0040, 0.1205, 0.0064)
    # Back vertical tape overlap seam on BACK-LEFT (world +X = +0.0055..+0.0075, -Z face -> reads left when viewing back)
    P["YellowTapeCrease"].add_box(0.0052, 0.1102, -0.0063, 0.0072, 0.1398, -0.0055)

    # 7. Navy lanyard ribbon (15mm flat strap, twin loop rising smoothly from tape top y=0.138 to y=0.420)
    # Symmetric left/right X in [-0.056, +0.056] so overall X center stays exactly 0.0000!
    loop_pts = [
        (-0.005, 0.138, 0.0),
        (-0.022, 0.215, 0.0),
        (-0.044, 0.305, 0.0),
        (-0.052, 0.378, 0.0),
        (-0.036, 0.409, 0.0),
        (0.000, 0.4125, 0.0),  # + half width 0.0075 -> top reaches exactly y = 0.4200 m!
        (0.036, 0.409, 0.0),
        (0.052, 0.378, 0.0),
        (0.044, 0.305, 0.0),
        (0.022, 0.215, 0.0),
        (0.005, 0.138, 0.0),
    ]
    P["LanyardNavy"].add_ribbon_path(loop_pts, width=0.015, thick=0.0024)

    # Raw local anchors (in prop coordinates before GLB centering)
    raw_anchors = {
        "cardCenter": (0.0000, 0.0510, 0.0039),
        "clipContactPoint": (0.0000, 0.1140, -0.0072),
        "foldCenter": (0.0035, 0.1305, 0.0080),
        "foldTipLeft": (p1_xy[0], p1_xy[1], 0.0080),
        "foldOverhangRight": (p2_xy[0], p2_xy[1], 0.0062),
        "neckPivot": (0.0000, 0.4200, 0.0000),
    }

    fold_metrics = {
        "angleDeg": round(math.degrees(math.atan2(p0_xy[1] - p1_xy[1], p0_xy[0] - p1_xy[0])), 2),
        "spanHorizontalMm": round((p0_xy[0] - p1_xy[0]) * 1000.0, 2),
        "heightVerticalMm": round((p0_xy[1] - p2_xy[1]) * 1000.0, 2),
        "overhangRightMm": round((p2_xy[0] - 0.0110) * 1000.0, 2),
        "p0_topRight_m": list(p0_xy),
        "p1_tipDownLeft_m": [round(p1_xy[0], 5), round(p1_xy[1], 5)],
        "p2_bottomRightOverhang_m": list(p2_xy),
    }

    return materials, parts, raw_anchors, fold_metrics


def write_glb(
    out_path: Path,
    materials: list[dict],
    parts: list[SolidPart],
    target_height_m: float,
    raw_anchors: dict[str, tuple[float, float, float]],
) -> dict:
    all_verts = [v for p in parts for v in p.verts]
    xs = [v[0] for v in all_verts]
    ys = [v[1] for v in all_verts]
    zs = [v[2] for v in all_verts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    min_z, max_z = min(zs), max(zs)
    cx = (min_x + max_x) * 0.5
    cz = (min_z + max_z) * 0.5
    raw_h = max(1e-6, max_y - min_y)
    sc = target_height_m / raw_h

    # Re-center geometry directly into exact normalized 1:1 metres (min_y=0, max_y=0.420, cx=0, cz=0)
    # so both raw import AND normalizeHeightM=0.420 yield identical coordinates!
    norm_anchors = {
        ak: [
            round((ax - cx) * sc, 5),
            round((ay - min_y) * sc, 5),
            round((az - cz) * sc, 5),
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
        xformed_verts = [((vx - cx) * sc, (vy - min_y) * sc, (vz - cz) * sc) for (vx, vy, vz) in p.verts]
        pos_f = [c for v in xformed_verts for c in v]
        nrm_f = [c for n in p.norms for c in n]
        pos_raw = struct.pack(f"<{len(pos_f)}f", *pos_f)
        nrm_raw = struct.pack(f"<{len(nrm_f)}f", *nrm_f)
        idx_raw = struct.pack(f"<{len(p.idx)}H", *p.idx)

        pos_b = _pad4(pos_raw)
        nrm_b = _pad4(nrm_raw)
        idx_b = _pad4(idx_raw)

        pxs = [v[0] for v in xformed_verts]
        pys = [v[1] for v in xformed_verts]
        pzs = [v[2] for v in xformed_verts]

        bv_pos = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": byte_off, "byteLength": len(pos_raw), "target": 34962})
        acc_pos = len(accessors)
        accessors.append({
            "bufferView": bv_pos,
            "componentType": 5126,
            "count": len(xformed_verts),
            "type": "VEC3",
            "min": [min(pxs), min(pys), min(pzs)],
            "max": [max(pxs), max(pys), max(pzs)],
        })
        bin_chunks.append(pos_b)
        byte_off += len(pos_b)

        bv_nrm = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": byte_off, "byteLength": len(nrm_raw), "target": 34962})
        acc_nrm = len(accessors)
        accessors.append({
            "bufferView": bv_nrm,
            "componentType": 5126,
            "count": len(p.norms),
            "type": "VEC3",
        })
        bin_chunks.append(nrm_b)
        byte_off += len(nrm_b)

        bv_idx = len(buffer_views)
        buffer_views.append({"buffer": 0, "byteOffset": byte_off, "byteLength": len(idx_raw), "target": 34963})
        acc_idx = len(accessors)
        accessors.append({
            "bufferView": bv_idx,
            "componentType": 5123,
            "count": len(p.idx),
            "type": "SCALAR",
            "min": [min(p.idx)],
            "max": [max(p.idx)],
        })
        bin_chunks.append(idx_b)
        byte_off += len(idx_b)

        primitives.append({
            "attributes": {"POSITION": acc_pos, "NORMAL": acc_nrm},
            "indices": acc_idx,
            "material": p.mat_idx,
        })
        total_verts += len(xformed_verts)
        total_tris += len(p.idx) // 3

    bin_blob = b"".join(bin_chunks)
    gltf = {
        "asset": {
            "version": "2.0",
            "generator": "SignalStudio-02Art-P3G-prop_g03_card_yellow_tape",
        },
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "PropG03CardYellowTape"}],
        "meshes": [{"name": "PropG03CardYellowTapeMesh", "primitives": primitives}],
        "materials": materials,
        "buffers": [{"byteLength": len(bin_blob)}],
        "bufferViews": buffer_views,
        "accessors": accessors,
    }
    json_bytes = _pad4(json.dumps(gltf, separators=(",", ":")).encode("utf-8"), fill=b" ")
    total_len = 12 + 8 + len(json_bytes) + 8 + len(bin_blob)
    header = struct.pack("<III", 0x46546C67, 2, total_len)
    c_json = struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    c_bin = struct.pack("<II", len(bin_blob), 0x004E4942) + bin_blob
    out_bytes = header + c_json + c_bin
    out_path.write_bytes(out_bytes)

    return {
        "sizeBytes": len(out_bytes),
        "sha256": hashlib.sha256(out_bytes).hexdigest(),
        "verts": total_verts,
        "tris": total_tris,
        "primitives": len(primitives),
        "dims_m": [round((max_x - min_x) * sc, 5), round(target_height_m, 5), round((max_z - min_z) * sc, 5)],
        "normalizedAnchors_m": norm_anchors,
    }


def render_glb_projection(
    materials: list[dict],
    parts: list[SolidPart],
    width: int,
    height: int,
    yaw_deg: float = 0.0,
    pitch_deg: float = 0.0,
    mirror_x: bool = False,
    y_min_view: float = -0.008,
    y_max_view: float = 0.435,
    bg_rgba: tuple[int, int, int, int] = (236, 232, 222, 255),
) -> Image.Image:
    """Deterministic 3D orthographic projection directly from the exact GLB geometry triangles.

    Verifies FrontSide backface culling, true 28-deg fold 3D geometry, and two-sided asymmetry.
    """
    all_verts = [v for p in parts for v in p.verts]
    cx = (min(v[0] for v in all_verts) + max(v[0] for v in all_verts)) * 0.5
    min_y = min(v[1] for v in all_verts)
    cz = (min(v[2] for v in all_verts) + max(v[2] for v in all_verts)) * 0.5
    raw_h = max(1e-6, max(v[1] for v in all_verts) - min_y)
    sc = 0.420 / raw_h

    cy_view = (y_min_view + y_max_view) * 0.5
    span_y = y_max_view - y_min_view
    px_per_m = (height * 0.92) / span_y

    ry = math.radians(yaw_deg)
    rx = math.radians(pitch_deg)
    cy_r, sy_r = math.cos(ry), math.sin(ry)
    cx_r, sx_r = math.cos(rx), math.sin(rx)

    def xform(v):
        x = (v[0] - cx) * sc
        y = (v[1] - min_y) * sc - cy_view
        z = (v[2] - cz) * sc
        # Rotate Y (yaw)
        x1 = x * cy_r + z * sy_r
        z1 = -x * sy_r + z * cy_r
        # Rotate X (pitch)
        y2 = y * cx_r - z1 * sx_r
        z2 = y * sx_r + z1 * cx_r
        if mirror_x:
            x1 = -x1
        return (x1, y2, z2)

    light_dir = _norm3(0.32, 0.45, 0.84)
    tris_to_draw = []

    for p in parts:
        bcf = materials[p.mat_idx]["pbrMetallicRoughness"]["baseColorFactor"]
        base_rgb = (int(bcf[0] * 255), int(bcf[1] * 255), int(bcf[2] * 255))
        tverts = [xform(v) for v in p.verts]
        for i in range(0, len(p.idx), 3):
            v0 = tverts[p.idx[i]]
            v1 = tverts[p.idx[i + 1]]
            v2 = tverts[p.idx[i + 2]]
            e1 = _sub3(v1, v0)
            e2 = _sub3(v2, v0)
            n = _cross3(e1, e2)
            # If mirror_x flipped handedness, flip normal sign so mirror shows true horizontal flip of rendered image
            nz = -n[2] if mirror_x else n[2]
            if nz <= 1e-10:
                continue  # FrontSide backface culling
            n_unit = _norm3(n[0], n[1], n[2])
            if mirror_x:
                n_unit = (-n_unit[0], -n_unit[1], -n_unit[2])
            # 2-step F3 toon shading
            ndotl = _dot3(n_unit, light_dir)
            shade = 1.0 if ndotl > 0.35 else (0.86 if ndotl > 0.05 else 0.72)
            col = (
                min(255, int(base_rgb[0] * shade)),
                min(255, int(base_rgb[1] * shade)),
                min(255, int(base_rgb[2] * shade)),
                255,
            )
            z_avg = (v0[2] + v1[2] + v2[2]) / 3.0
            pts2d = [
                (width * 0.5 + v[0] * px_per_m, height * 0.5 - v[1] * px_per_m)
                for v in (v0, v1, v2)
            ]
            tris_to_draw.append((z_avg, pts2d, col, p.name))

    # Exact depth ordering: front/back thin relief layers sit strictly outside the sleeve box,
    # so sorting by (hemisphere_layer_rank, z_avg) yields artifact-free 3/4 projections.
    front_view = abs(((yaw_deg + 180.0) % 360.0) - 180.0) < 90.0
    if front_view:
        rank_map = {
            "LanyardNavy": 0,
            "CardBackBase": 1,
            "CardMagStripe": 1,
            "CardBackLines": 1,
            "ClipSpringBack": 1,
            "CardSleeve": 2,
            "CardFrontBase": 3,
            "CardHeaderBlue": 4,
            "CardPhotoBg": 4,
            "CardTextDark": 4,
            "CardInkBarcode": 4,
            "CardHeaderLight": 5,
            "CardPhotoHead": 5,
            "CardPhotoShirt": 5,
            "PlasticClip": 6,
            "ClipRivetFront": 7,
            "YellowTapeMain": 8,
            "YellowTapeCrease": 9,
            "YellowTapeFoldHi": 10,
        }
    else:
        rank_map = {
            "LanyardNavy": 0,
            "CardFrontBase": 1,
            "CardHeaderBlue": 1,
            "CardHeaderLight": 1,
            "CardPhotoBg": 1,
            "CardPhotoHead": 1,
            "CardPhotoShirt": 1,
            "CardTextDark": 1,
            "CardInkBarcode": 1,
            "ClipRivetFront": 1,
            "CardSleeve": 2,
            "CardBackBase": 3,
            "CardMagStripe": 4,
            "CardBackLines": 4,
            "PlasticClip": 5,
            "YellowTapeMain": 6,
            "YellowTapeCrease": 7,
            "YellowTapeFoldHi": 7,
            "ClipSpringBack": 8,
        }
    tris_to_draw.sort(key=lambda t: (rank_map.get(t[3], 5), t[0]))

    im = Image.new("RGBA", (width, height), bg_rgba)
    d = ImageDraw.Draw(im)
    for _, pts2d, col, pname in tris_to_draw:
        d.polygon(pts2d, fill=col)

    # Add crisp F3 ink edge outline on alpha silhouette & major feature contours
    # Find alpha mask of rendered object and trace 2px ink contour for F3 readability
    if bg_rgba[3] == 0:
        alpha = im.split()[3]
        ink_rgb = hex_to_rgb(HEX["ink"])
        out_im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        # Dilate alpha by 2px for crisp F3 outer ink border
        ink_layer = Image.new("RGBA", (width, height), (*ink_rgb, 255))
        from PIL import ImageFilter
        dil = alpha.filter(ImageFilter.MaxFilter(5))
        out_im.paste(ink_layer, (0, 0), dil)
        out_im.alpha_composite(im)
        return out_im

    # For opaque backgrounds, draw clean crease outlines on tape fold, clip, sleeve
    outline_parts = {"CardSleeve", "YellowTapeMain", "YellowTapeFoldHi", "PlasticClip", "ClipSpringBack"}
    for _, pts2d, _, pname in tris_to_draw:
        if pname in outline_parts:
            # Draw subtle outer polygon edges for fold highlight so triangle reads razor-sharp
            if pname == "YellowTapeFoldHi":
                d.line([pts2d[0], pts2d[1], pts2d[2], pts2d[0]], fill=(11, 28, 41, 255), width=2)
    return im


def load_font(size: int, bold: bool = False):
    p = THAI_BOLD if bold else THAI_FONT
    if p.exists():
        return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


def draw_flip_check_sheet(
    materials: list[dict],
    parts: list[SolidPart],
    glb_info: dict,
    fold_metrics: dict,
) -> Path:
    W, H = 1920, 1140
    im = Image.new("RGB", (W, H), "#0F1E2B")
    d = ImageDraw.Draw(im)

    f_title = load_font(26, bold=True)
    f_sub = load_font(16, bold=False)
    f_h2 = load_font(19, bold=True)
    f_bold = load_font(15, bold=True)
    f_small = load_font(14, bold=False)
    f_tiny = load_font(12, bold=False)

    def txt(xy, s, font, fill):
        d.text(xy, clean(s), font=font, fill=fill)

    def ctxt(cx, y, s, font, fill):
        cs = clean(s)
        bb = d.textbbox((0, 0), cs, font=font)
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y), cs, font=font, fill=fill)

    # Header
    d.rectangle([0, 0, W, 94], fill="#0A1520")
    d.line([0, 94, W, 94], fill="#4CC3C8", width=3)
    txt((32, 15), "02 อาร์ต • หลักฐานตรวจพร็อพ 3D จริง + ตรวจการกลับด้าน: prop_g03_card_yellow_tape", f_title, "#F2EFE8")
    txt(
        (32, 54),
        f"เรนเดอร์จาก GLB จริง ({glb_info['tris']} tris, {glb_info['sizeBytes']} B) | V4 (2c8d5cf): S14 F742 / S45 F2940 / S46 / S47 (7f+41f) | INTERNAL ONLY",
        f_sub,
        "#9CB2C2",
    )
    d.rounded_rectangle([W - 320, 22, W - 28, 70], radius=8, fill="#1E384C", outline="#F2C92E", width=2)
    ctxt(W - 174, 34, "FLIP-CHECK & W05 F2940", f_bold, "#F2C92E")

    # Top row: 4 direct 3D GLB renders (Macro focus on card+clip+yellow tape fold: y=0.00..0.165 m)
    card_specs = [
        ("1. FRONT (+Z) • ถูกต้อง", "สามเหลี่ยม 28° ชี้ลงซ้าย • ปลายโผล่ขวา 3 มม.", 0.0, 0.0, False, "#84C341", "PASS"),
        ("2. BACK (-Z) • ถูกต้อง", "แถบแม่เหล็ก • ลิ้นสปริงคลิป • ปลายโผล่ซ้าย 3 มม.", 180.0, 0.0, False, "#84C341", "PASS"),
        ("3. 3/4 FRONT-RIGHT (S45–46 REF)", "มุมเฉียงเห็นความหนารอยพับ 28° + ซอง + คลิปชัด", -28.0, -6.0, False, "#4CC3C8", "REF"),
        ("4. FAIL: HORIZONTAL FLIP (-X)", "ห้ามกลับซ้ายขวา! สามเหลี่ยมชี้ขวา = ผิดทันที", 0.0, 0.0, True, "#E05A47", "FAIL"),
    ]
    cw, ch = 446, 515
    gap = 24
    x_start = 32
    y_top = 114

    for i, (title, sub, yaw, pitch, mir, col, badge) in enumerate(card_specs):
        x0 = x_start + i * (cw + gap)
        d.rounded_rectangle([x0, y_top, x0 + cw, y_top + ch], radius=10, fill="#162A3A", outline=col, width=3)
        txt((x0 + 16, y_top + 12), title, f_h2, col)
        txt((x0 + 16, y_top + 40), sub, f_tiny, "#DCE5EC")

        # Left side: Macro zoom of card+clip+tape (y=-0.005..0.155 m)
        macro_im = render_glb_projection(
            materials, parts, 260, 380, yaw_deg=yaw, pitch_deg=pitch, mirror_x=mir,
            y_min_view=-0.006, y_max_view=0.158, bg_rgba=(236, 232, 222, 255)
        ).convert("RGB")
        # Right side: Full height lanyard view (y=-0.01..0.435 m)
        full_im = render_glb_projection(
            materials, parts, 152, 380, yaw_deg=yaw, pitch_deg=pitch, mirror_x=mir,
            y_min_view=-0.010, y_max_view=0.435, bg_rgba=(225, 221, 210, 255)
        ).convert("RGB")

        im.paste(macro_im, (x0 + 14, y_top + 66))
        im.paste(full_im, (x0 + 280, y_top + 66))
        d.rectangle([x0 + 14, y_top + 66, x0 + 274, y_top + 446], outline="#0B1C29", width=2)
        d.rectangle([x0 + 280, y_top + 66, x0 + 432, y_top + 446], outline="#0B1C29", width=2)

        # Label macro vs full
        ctxt(x0 + 144, y_top + 454, "มาโครบัตร+รอยพับ (จาก GLB)", f_tiny, "#9CB2C2")
        ctxt(x0 + 356, y_top + 454, "เต็มสาย 0.42 ม.", f_tiny, "#9CB2C2")

        # Badge & flip red X if FAIL
        d.rounded_rectangle([x0 + cw - 82, y_top + 478, x0 + cw - 14, y_top + 504], radius=5, fill=col)
        ctxt(x0 + cw - 48, y_top + 482, badge, f_bold, "#0B1C29")

        if mir:
            # Red X across macro fold area + warning
            d.line([(x0 + 24, y_top + 76), (x0 + 264, y_top + 436)], fill="#E05A47", width=5)
            d.line([(x0 + 264, y_top + 76), (x0 + 24, y_top + 436)], fill="#E05A47", width=5)
            txt((x0 + 16, y_top + 480), "ตรวจพบ MIRROR: ชี้ลงขวา + บาร์โค้ดกลับ", f_tiny, "#FFB4A8")
        else:
            if i == 0:
                txt((x0 + 16, y_top + 480), f"มุมจริง {fold_metrics['angleDeg']}° | {fold_metrics['spanHorizontalMm']}×{fold_metrics['heightVerticalMm']} มม.", f_tiny, "#CFE8B4")
            elif i == 1:
                txt((x0 + 16, y_top + 480), "จุดกระทบ F2940: ลิ้นสปริงหลังคลิป (-Z)", f_tiny, "#CFE8B4")
            else:
                txt((x0 + 16, y_top + 480), "X45% Y48% ให้กล้องจัด (ไม่ bake ใน GLB)", f_tiny, "#96DCE0")

    # Bottom-left: W05/T05 Real Front Button F2940 Diagram (Local-to-Actor vs Local-to-Prop)
    by0 = 648
    bh = 460
    d.rounded_rectangle([32, by0, 960, by0 + bh], radius=10, fill="#162A3A", outline="#4CC3C8", width=2)
    txt((52, by0 + 12), "จุดยึดกับชุด W05/T05 (R02 สูง 1.68 ม.) & กระดุมหน้าจริงที่กระทบใน F2940", f_h2, "#4CC3C8")

    # Clean schematic of W05/T05 upper torso (short-sleeve blue shirt #46749D, collar, 5 front buttons, NO camera/strap)
    sx0, sy0, sx1, sy1 = 52, by0 + 50, 444, by0 + bh - 18
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=8, fill="#ECE8DE", outline="#0B1C29", width=2)
    txt((sx0 + 12, sy0 + 8), "ด้านหน้า W05/T05 (Local-to-Actor · อกโล่ง)", f_bold, "#0B1C29")

    # Torso W05 collared blue shirt (#46749D) centered with generous left/right callout margins
    cx = sx0 + 196
    d.polygon([(cx - 46, sy0 + 70), (cx + 46, sy0 + 70), (cx + 38, sy1 - 46), (cx - 38, sy1 - 46)], fill="#46749D", outline="#0B1C29")
    d.line([(cx - 46, sy0 + 70), (cx + 46, sy0 + 70), (cx + 38, sy1 - 46), (cx - 38, sy1 - 46), (cx - 46, sy0 + 70)], fill="#0B1C29", width=3)
    # Neck + collared shirt placket
    d.rectangle([cx - 13, sy0 + 44, cx + 13, sy0 + 72], fill="#F5B46B", outline="#0B1C29", width=2)
    d.polygon([(cx - 16, sy0 + 70), (cx - 26, sy0 + 88), (cx - 5, sy0 + 96), (cx, sy0 + 78)], fill="#5B8BB4", outline="#0B1C29")
    d.polygon([(cx + 16, sy0 + 70), (cx + 26, sy0 + 88), (cx + 5, sy0 + 96), (cx, sy0 + 78)], fill="#5B8BB4", outline="#0B1C29")
    d.line([(cx, sy0 + 82), (cx, sy1 - 48)], fill="#162838", width=2)
    # 5 real cream front buttons (matching angle.js R7 y=22,33,44,55,66)
    btn_ys = [sy0 + 114, sy0 + 148, sy0 + 182, sy0 + 216, sy0 + 250]
    for bi, by_pt in enumerate(btn_ys):
        is_hit = bi == 2
        r_btn = 5 if is_hit else 4
        d.ellipse([cx - r_btn, by_pt - r_btn, cx + r_btn, by_pt + r_btn], fill="#FFF0CE", outline="#E05A47" if is_hit else "#0B1C29", width=2 if is_hit else 1)
    # Arms with W05 short sleeves (sleeve=1, right arm is screen LEFT in front view)
    d.rounded_rectangle([cx - 66, sy0 + 76, cx - 48, sy1 - 54], radius=8, fill="#F5B46B", outline="#0B1C29", width=3)
    d.rounded_rectangle([cx + 48, sy0 + 76, cx + 66, sy1 - 54], radius=8, fill="#F5B46B", outline="#0B1C29", width=3)
    d.rounded_rectangle([cx - 69, sy0 + 70, cx - 44, sy0 + 164], radius=7, fill="#46749D", outline="#0B1C29", width=3)
    d.rounded_rectangle([cx + 44, sy0 + 70, cx + 69, sy0 + 164], radius=7, fill="#46749D", outline="#0B1C29", width=3)
    # Target 3rd front button (F2940 real button hit)
    bk_x, bk_y = cx, btn_ys[2]
    d.ellipse([bk_x - 16, bk_y - 16, bk_x + 16, bk_y + 16], outline="#E05A47", width=2)
    # Lanyard card pulled across chest at F2940 so back clip spring hits 3rd button
    cd_x, cd_y = cx - 10, bk_y + 8
    d.line([(cx - 10, sy0 + 68), (cd_x, cd_y - 12)], fill="#1D2B3D", width=4)
    d.line([(cx + 10, sy0 + 68), (cd_x + 2, cd_y - 12)], fill="#1D2B3D", width=3)
    d.rectangle([cd_x - 9, cd_y - 24, cd_x + 9, cd_y - 6], fill="#F2C92E", outline="#0B1C29", width=2)
    d.polygon([(cd_x + 9, cd_y - 22), (cd_x - 4, cd_y - 13), (cd_x + 11, cd_y - 12)], fill="#FFF1A8", outline="#0B1C29")
    d.rectangle([cd_x - 12, cd_y + 6, cd_x + 12, cd_y + 46], fill="#F3EFE4", outline="#0B1C29", width=2)

    # Clean non-overlapping callouts with leader lines
    txt((sx0 + 10, sy0 + 88), "แขนสั้นขวา W05\n(S45 มือซ้ายกุม)\n[+0.165, 1.240,\n +0.020] ม.", f_tiny, "#0B1C29")
    d.line([(sx0 + 108, sy0 + 122), (cx - 69, sy0 + 126)], fill="#0B1C29", width=2)

    txt((sx0 + 10, sy0 + 236), "บัตรรั้ง F2940\n[+0.008, 1.033,\n +0.104] ม.", f_tiny, "#9C6B14")
    d.line([(sx0 + 106, sy0 + 258), (cd_x - 13, cd_y + 22)], fill="#9C6B14", width=2)

    txt((cx + 76, sy0 + 96), "กระดุมจริงเม็ด 3\n(W05 หน้าอก)\n[0.000, 1.147,\n +0.096] ม.", f_tiny, "#B03A2E")
    d.line([(cx + 74, sy0 + 138), (bk_x + 15, bk_y - 4)], fill="#E05A47", width=2)

    txt((cx + 76, sy0 + 226), "อกโล่ง ไม่มีกล้อง\nไม่มีสายสะพาย\n(CR เทป 3.10:1)", f_tiny, "#1C6644")

    # Bottom caption strip cleanly below torso
    d.rounded_rectangle([sx0 + 10, sy1 - 36, sx1 - 10, sy1 - 8], radius=5, fill="#163529", outline="#4CC38A")
    ctxt((sx0 + sx1) / 2, sy1 - 31, "F2940: ลิ้นสปริงคลิป (clipContactPoint) กระทบกระดุมจริง W05", f_tiny, "#A8F0CE")

    # Coordinate Separation Table (Local-to-Prop vs Local-to-Actor vs World)
    tx = 462
    txt((tx, by0 + 52), "แยกพิกัดชัดเจน (ไม่ปะปน Local กับ World)", f_bold, "#F2C92E")
    coord_rows = [
        ("1) Local-to-Prop (ใน GLB 0.42 ม.)", "cardCenter [0, 0.051, 0.004]\nclipContactPoint [0, 0.114, -0.0076]\nfoldCenter [0.0035, 0.1305, 0.0076]\nneckPivot [0, 0.420, 0]"),
        ("2) Local-to-Actor (W05/T05 สูง 1.68 ม.)", "เท้า=(0,0,0) | +X ขวา, +Y ขึ้น, +Z หน้า\n• กระดุมจริงเม็ด 3: [0.000, 1.147, +0.096]\n• S14 พักอก: propOrigin [+0.065, 1.050, +0.105]\n• F2940 กระทบ: propOrigin [+0.008, 1.033, +0.104]\n• S46 พักหลังแกว่ง: propOrigin [+0.155, 1.025, +0.015]"),
        ("3) World (เมตร, +Y ขึ้น)", "world = actorPos + RotY(yaw) * local\n• S14 อโศก (actor [2.95, 0, -0.95] yaw +90°):\n  foldCenter ~ [3.063, 1.181, -1.019]\n• S45–47 คิววิน E5: ผูกตาม e5ActorRoot ของ 03/OneScene"),
    ]
    ry = by0 + 82
    for heading, body in coord_rows:
        nlines = body.count("\n") + 1
        bh_box = 28 + nlines * 19 + 8
        d.rounded_rectangle([tx, ry, 944, ry + bh_box], radius=6, fill="#11212F", outline="#284359")
        txt((tx + 12, ry + 6), heading, f_bold, "#4CC3C8")
        txt((tx + 12, ry + 27), body, f_tiny, "#E8EEF2")
        ry += bh_box + 8

    # Bottom-right: Existing Asset Audit + V4 Timing + Rights & Import Snippet
    rx0 = 984
    d.rounded_rectangle([rx0, by0, W - 32, by0 + bh], radius=10, fill="#162A3A", outline="#F2B643", width=2)
    txt((rx0 + 20, by0 + 12), "ผลตรวจของเดิม • อัปเดตชุด W05/T05 • บท V4 (2c8d5cf) • สิทธิ์ & นำเข้า", f_h2, "#F2B643")

    sections = [
        (
            "ตรวจของเดิมในคลัง & มติเปลี่ยนชุดเป็น W05/T05 (อนุมัติโดยเจ้าของ)",
            "• staff_lanyard_badge.glb เดิมไม่มีรอยพับ 28°/ลิ้นสปริงหลัง จึงใช้ GLB ใหม่ในโฟลเดอร์นี้\n"
            "• เปลี่ยน G03 จาก W16/T16 (มีกล้อง, แขนกุด) -> W05/T05 (เชิ้ตฟ้า #46749D แขนสั้น มีกระดุมหน้า)\n"
            "• อกโล่งไม่มีสายสะพาย คงคำว่า 'เสื้อฟ้า' ใน V4 100% และเทปเหลืองเด่นขึ้น (CR 3.10:1)",
            "#96DCE0",
        ),
        (
            "คิว V4 (2c8d5cf) เฉพาะพร็อพนี้ (ไม่ทำช็อต F742 เอง / X45% Y48% ให้กล้องจัด)",
            "• S14 (F708–767): เห็นชัด F724–743, นิ้วบัง F744, เก็บหลักฐาน F742\n"
            "• S20 (F1104–1163): แตะต้นแขนขวาแวบเดียว ซ่อนสายบัตร • S21: ซ่อนหลังไหล่\n"
            "• S45 (F2892–2951): ยกมือ F2904, แตะ F2922, ผ้าตึง F2926, คลิปกระทบกระดุมจริง F2940\n"
            "• S46 (F2952–3023): แกว่งคืนครึ่งระยะ นิ่ง >=18f • S47 (F3024–3071): เล่น F736–742 (7f)+ค้าง 41f",
            "#F2C92E",
        ),
        (
            "วิธีนำเข้า OneScene (glbProps) & สิทธิ์ใช้งาน",
            "• path: \"creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.glb\"\n"
            "• heightM: 0.420 | ไม่มี doubleSided / emissive | ผ่าน OneSceneGLB.parseGLB + resolve_asset()\n"
            "• สิทธิ์: ORIGINAL_PENDING_REVIEW • internalOnly: true (ห้ามเผยแพร่ก่อนตรวจสิทธิ์ G7)",
            "#84C341",
        ),
    ]
    sy = by0 + 50
    for head, body, hcol in sections:
        nlines = body.count("\n") + 1
        sh_box = 30 + nlines * 21 + 10
        d.rounded_rectangle([rx0 + 18, sy, W - 50, sy + sh_box], radius=6, fill="#11212F", outline="#284359")
        txt((rx0 + 30, sy + 7), head, f_bold, hcol)
        txt((rx0 + 30, sy + 29), body, f_small, "#EDE9DF")
        sy += sh_box + 10

    out = PROP_DIR / "flip_check_sheet.png"
    im.save(out, optimize=True)
    return out


def main() -> None:
    materials, parts, raw_anchors, fold_metrics = build_prop_geometry()
    glb_path = PROP_DIR / "prop_g03_card_yellow_tape.glb"
    glb_info = write_glb(glb_path, materials, parts, target_height_m=0.420, raw_anchors=raw_anchors)

    # Render straight-alpha two-sided sprites (512x1024) directly from the GLB geometry
    front_sprite = render_glb_projection(
        materials, parts, 512, 1024, yaw_deg=0.0, pitch_deg=0.0, mirror_x=False,
        y_min_view=-0.008, y_max_view=0.430, bg_rgba=(0, 0, 0, 0)
    )
    back_sprite = render_glb_projection(
        materials, parts, 512, 1024, yaw_deg=180.0, pitch_deg=0.0, mirror_x=False,
        y_min_view=-0.008, y_max_view=0.430, bg_rgba=(0, 0, 0, 0)
    )
    front_path = SPRITES_DIR / "front.png"
    back_path = SPRITES_DIR / "back.png"
    front_sprite.save(front_path, optimize=True)
    back_sprite.save(back_path, optimize=True)

    # Render flip-check proof sheet
    flip_path = draw_flip_check_sheet(materials, parts, glb_info, fold_metrics)

    # Compute exact S14 sample world transform (actor at [2.95, 0, -0.95], yaw = +90 deg)
    # Right-handed RotY(+90 deg): world_x = ax + local_z, world_y = ay + local_y, world_z = az - local_x
    def local_to_world_s14(loc):
        return [round(2.95 + loc[2], 4), round(0.0 + loc[1], 4), round(-0.95 - loc[0], 4)]

    s14_prop_local = [0.065, 1.050, 0.105]
    fc = glb_info["normalizedAnchors_m"]["foldCenter"]
    s14_fold_local = [round(s14_prop_local[i] + fc[i], 4) for i in range(3)]

    manifest = {
        "schemaVersion": "P3-G-PROP-1.1",
        "propId": "prop_g03_card_yellow_tape",
        "thaiName": "สายคล้องบัตรพนักงาน G03 พันเทปเหลือง (รุ่นนำเข้าเดโม P3-G · อัปเดตจุดยึด W05/T05)",
        "branch": "wit/p3/g-art",
        "parentCommitSha": "7bb6729",
        "directionSource": {
            "branch": "wit/onescene/ep001-003-revision",
            "sha": "2c8d5cf",
            "file": "episodes/EP001/onescene_v1/EP001_DIRECTION_V4.md",
            "fps": 24,
            "frameRule": "F_inclusive in docs, [start, end) in code",
        },
        "existingCatalogAudit": {
            "checkedAsset": ".agents/skills/wit-stage-onescene/assets/ep003/staff_lanyard_badge.glb",
            "reusedDirectly": False,
            "reason": "ของเดิม (156 tris, 5 meshes) มีเทปเหลืองเป็นกล่องสมมาตร ไม่มีรอยพับสามเหลี่ยม 28° ชี้ลงซ้าย 18x12 มม. ไม่มีดีเทลด้านหลัง/ลิ้นสปริงคลิปสำหรับ F2940 และสเกล/สีไม่ตรง PROP_CONTINUITY_SPEC.json จึงสร้างพร็อพชุดใหม่แยกใน creative/p3g/art/prop_g03_card_yellow_tape/ โดยไม่แก้ไฟล์ทีมอื่น",
        },
        "rights": {
            "internalOnly": True,
            "licenseStatus": "ORIGINAL_PENDING_REVIEW",
            "rightsFlag": "RIGHTS_PENDING",
            "provenance": "creative/p3g/art/prop_g03_card_yellow_tape/build_prop.py",
            "note": "ใช้ภายในสำหรับเดโมทดลอง P3-G เท่านั้น ไม่มีโลโก้หรือแบรนด์จริง ห้ามเผยแพร่ก่อนตรวจสิทธิ์ G7",
        },
        "deliverables": {
            "glb": {
                "path": "creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.glb",
                "format": "glTF 2.0 Binary (.glb)",
                "loaderCompatibility": ["OneSceneGLB.parseGLB", "onescene.py resolve_asset", "Stage 2.5D unlit (no doubleSided, no emissive)"],
                "defaultHeightM": 0.420,
                **glb_info,
            },
            "sprites": {
                "front": {
                    "path": "creative/p3g/art/prop_g03_card_yellow_tape/sprites/front.png",
                    "dimensions": [512, 1024],
                    "alphaMode": "straight_alpha",
                    "sha256": hashlib.sha256(front_path.read_bytes()).hexdigest(),
                },
                "back": {
                    "path": "creative/p3g/art/prop_g03_card_yellow_tape/sprites/back.png",
                    "dimensions": [512, 1024],
                    "alphaMode": "straight_alpha",
                    "sha256": hashlib.sha256(back_path.read_bytes()).hexdigest(),
                },
            },
            "flipCheckSheet": {
                "path": "creative/p3g/art/prop_g03_card_yellow_tape/flip_check_sheet.png",
                "dimensions": [1920, 1140],
                "sha256": hashlib.sha256(flip_path.read_bytes()).hexdigest(),
            },
        },
        "physicalScale_m": {
            "unit": "metre",
            "upAxis": "+Y",
            "frontFaceNormal": "+Z",
            "backFaceNormal": "-Z",
            "frontViewRightAxis": "+X",
            "totalHeightM": 0.420,
            "sleeveWhdM": [0.068, 0.102, 0.005],
            "cardWhM": [0.054, 0.086],
            "clipWhdM": [0.018, 0.028, 0.009],
            "yellowTapeBandWhdM": [0.022, 0.030, 0.011],
            "yellowTapeOffsetAboveSleeveTopM": [0.008, 0.038],
            "lanyardRibbonWidthM": 0.015,
            "foldGeometryVerified": fold_metrics,
        },
        "flipCheckRules": {
            "frontViewCheck": "มองเข้าด้านหน้า (+Z): สามเหลี่ยมรอยพับ 28° ชี้ลงซ้าย (-X), ปลายเทปโผล่ 3 มม. อยู่ด้านขวา (+X), แถบบาร์โค้ดหนาสุดอยู่ขวาสุด",
            "backViewCheck": "มองเข้าด้านหลัง (-Z): เห็นแถบแม่เหล็กสีดำด้านบน, ลิ้นสปริงคลิปด้านหลัง, รอยซ้อนปลายเทปแนวตั้งและปลายพับโผล่ 3 มม. อยู่ด้านซ้ายจอ (+X โลก)",
            "failCondition": "หากมองด้านหน้าแล้วสามเหลี่ยมชี้ลงขวาหรือปลายโผล่อยู่ซ้าย = เกิด horizontal flip / mirror error (ห้ามใช้ใน S14/S46/S47; บนหัว T05 กิ๊บชมพูอยู่ซ้ายของมวยผมด้วย)",
            "cameraFramingOwnership": "จุด X 45%, Y 48% บนจอ 1080x1920 ให้กล้อง (OneScene/03) เป็นผู้จัดผ่าน anchor foldCenter; พร็อพไม่ bake screen offset และไม่สร้างช็อต F742 เอง",
        },
        "coordinateSeparation": {
            "rule": "แยกพิกัด 3 ชั้นชัดเจน: (1) local-to-prop ภายใน GLB, (2) local-to-actor บนตัวละคร W05/T05, (3) world_pos_m ในฉากจริง",
            "actorBasis": {
                "actorId": "g03_w05_t05",
                "replacesActorId": "g03_w16_t16",
                "p9Outfit": "W05/T05",
                "profile": "R02",
                "sleeve": 1,
                "style": "skirt",
                "shirtHex": "#46749d",
                "pantsHex": "#f8e0b1",
                "yellowTapeContrastRatio": 3.10,
                "heightM": 1.680,
                "origin": "จุดศูนย์กลางเท้าบนพื้น [0, 0, 0]",
                "axes": "+X ขวาตัวละคร, +Y ขึ้น, +Z หน้าตัวละคร",
            },
            "w05FrontButtonF2940": {
                "purpose": "ใช้กระดุมหน้าจริงเม็ดที่ 3 (จาก 5 เม็ดใน angle.js R7 y=44/80 สี #FFF0CE) ของเสื้อเชิ้ตฟ้าแขนสั้น W05/T05 (#46749d) ตามมติเจมส์อนุมัติเปลี่ยนจาก W16/T16 ตรงตามบท V4 S45",
                "buttonIndex": 3,
                "buttonLocalToActor_m": [0.000, 1.147, 0.096],
                "allFiveButtonsLocalY_m": [1.248, 1.197, 1.147, 1.096, 1.045],
                "buttonDimensions_m": [0.011, 0.011, 0.003],
                "propClipAnchorLocalToProp_m": glb_info["normalizedAnchors_m"]["clipContactPoint"],
                "contactStateAtF2940": {
                    "frameInclusive": "F2940",
                    "propOriginLocalToActor_m": [0.008, 1.033, 0.104],
                    "propRotationDeg_xyz": [0.0, 18.0, -12.0],
                    "contactClearanceM": 0.004,
                    "audioCueNote": "คลิปพลาสติกด้านหลัง (clipContactPoint) กระทบกระดุมหน้าจริงเม็ดที่ 3 ของเสื้อเชิ้ตฟ้า W05 ที่ F2940 (ตรงบท V4 ไม่ต้องเลี่ยงเป็นตัวล็อกสาย)",
                },
                "legacyW16Note": "รุ่นก่อนหน้า (1f84135) ใช้ตัวล็อกสายสะพาย W16 [+0.138, 1.158, +0.042] แทนกระดุม; ยกเลิกแล้วหลังเจ้าของเลือก W05/T05",
            },
            "localToActorStates_m": {
                "neckCollarAnchor": [0.000, 1.385, -0.055],
                "rightUpperArmGrip_S20_S45": [0.165, 1.240, 0.020],
                "S14_restOnChest": {
                    "framesV4": "F708-767 [708,768) • เก็บหลักฐาน F742 (F-2 ก่อนนิ้วบัง F744)",
                    "propOriginLocalToActor_m": s14_prop_local,
                    "propRotationDeg_xyz": [0.0, 0.0, 0.0],
                    "foldCenterLocalToActor_m": s14_fold_local,
                },
                "S20_S21_hiddenBehindShoulder": {
                    "framesV4": "S20 F1104-1163 [1104,1164) แตะต้นแขนขวาแวบเดียวซ่อนสาย • S21 F1164-1223 [1164,1224)",
                    "propOriginLocalToActor_m": [0.055, 1.045, 0.095],
                    "propRotationDeg_xyz": [0.0, 0.0, 0.0],
                    "visibilityRule": "ซุกหน้าอกชิดลำตัว ถูกบังด้วยมุมหลัง/ไหล่",
                },
                "S45_pulledAndButtonHit_F2940": {
                    "framesV4": "F2892-2951 [2892,2952) • ยกมือ F2904, แตะแขนสั้นขวา F2922, ผ้าตึง F2926, คลิปกระทบกระดุมจริงเม็ด 3 F2940",
                    "propOriginLocalToActor_m": [0.008, 1.033, 0.104],
                    "propRotationDeg_xyz": [0.0, 18.0, -12.0],
                },
                "S46_swingRestMacro": {
                    "framesV4": "F2952-3023 [2952,3024) • แกว่งเลยจุดพักคืนครึ่งระยะ นิ่ง >=18f",
                    "propOriginLocalToActor_m": [0.155, 1.025, 0.015],
                    "propRotationDeg_xyz": [0.0, 118.0, 4.0],
                    "foldCenterLocalToActor_m": [round(0.155 + fc[0], 4), round(1.025 + fc[1], 4), round(0.015 + fc[2], 4)],
                },
                "S47_cutbackNoteV4": {
                    "framesV4": "F3024-3071 [3024,3072) • V4: เล่นฟุตเทจจริง S14 F736-742 (7f: F3024-3030) แล้วค้าง F742 อีก 41f (F3031-3071)",
                    "ownerNote": "02 อาร์ตไม่ทำช็อต F742 เอง ใช้พร็อพนี้เรนเดอร์ใน S14 จริงแล้วตัดกลับโดยไม่กลับซ้ายขวา",
                },
            },
            "worldCoordinateExamples_m": {
                "formula": "world = actorWorldPos + RotY(actorYawDeg) * localToActor",
                "S14_asokPlatform_from6f07468": {
                    "actorWorldPos_m": [2.950, 0.000, -0.950],
                    "actorYawDeg": 90.0,
                    "propOriginWorld_m": local_to_world_s14(s14_prop_local),
                    "foldCenterWorld_m": local_to_world_s14(s14_fold_local),
                    "note": "ตัวอย่างคำนวณตรงจากฐานผัง 6f07468; เมื่อ 03 มูฟขยับ actorWorldPos/yaw ให้คำนวณจาก local-to-actor",
                },
                "S45_46_e5WinQueue_referenceOrigin": {
                    "status": "WAIT_E5_WORLD_SURVEY_AND_03_ACTOR_ROOT",
                    "referenceActorRoot_m": [0.000, 0.000, 0.000],
                    "referenceActorYawDeg": 0.0,
                    "frontButton3WorldAtOrigin_m": [0.000, 1.147, 0.096],
                    "f2940PropOriginWorldAtOrigin_m": [0.008, 1.033, 0.104],
                    "s46FoldCenterWorldAtOrigin_m": [round(0.155 + fc[0], 4), round(1.025 + fc[1], 4), round(0.015 + fc[2], 4)],
                },
            },
        },
        "oneSceneImportSnippet": {
            "id": "prop_g03_card_yellow_tape",
            "path": "creative/p3g/art/prop_g03_card_yellow_tape/prop_g03_card_yellow_tape.glb",
            "heightM": 0.420,
            "position": [0.155, 1.025, 0.015],
            "rotation": [0.0, 2.0595, 0.0698],
            "anchors": glb_info["normalizedAnchors_m"],
        },
    }

    manifest_path = PROP_DIR / "prop_g03_card_yellow_tape.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"OK {glb_path.relative_to(ROOT)} ({glb_info['sizeBytes']} B, {glb_info['tris']} tris, {glb_info['primitives']} prims)")
    print(f"OK {front_path.relative_to(ROOT)} ({front_path.stat().st_size // 1024} KB)")
    print(f"OK {back_path.relative_to(ROOT)} ({back_path.stat().st_size // 1024} KB)")
    print(f"OK {flip_path.relative_to(ROOT)} ({flip_path.stat().st_size // 1024} KB)")
    print(f"OK {manifest_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
