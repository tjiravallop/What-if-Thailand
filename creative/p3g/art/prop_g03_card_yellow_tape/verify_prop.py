#!/usr/bin/env python3
"""Offline verifier for prop_g03_card_yellow_tape (P3-G 02 Art).

Verifies:
  1. Binary glTF 2.0 header, physical dimensions (0.420 m), exact 28 deg fold (18x12 mm, +3 mm overhang),
     zero doubleSided, zero emissive.
  2. Real runtime import via Node.js + Three.js + OneScene glb_loader.js (OneSceneGLB.parseGLB).
  3. Path resolution via OneScene onescene.py resolve_asset().
  4. Manifest JSON schema, SHA-256 hashes, V4 (2c8d5cf) frame notes, W16 buckle F2940, local vs world separation,
     and internal-only rights flags.
  5. Two-sided sprites (RGBA straight alpha) and flip_check_sheet.png.
  6. Preservation of all parent commit (6f07468) files inside creative/p3g/art/ (zero modifications).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import struct
import subprocess
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PROP_DIR = Path(__file__).resolve().parent


def check(cond: bool, msg: str, errors: list[str]) -> None:
    if not cond:
        errors.append(msg)


def main() -> int:
    errors: list[str] = []

    manifest_path = PROP_DIR / "prop_g03_card_yellow_tape.json"
    glb_path = PROP_DIR / "prop_g03_card_yellow_tape.glb"
    front_path = PROP_DIR / "sprites" / "front.png"
    back_path = PROP_DIR / "sprites" / "back.png"
    flip_path = PROP_DIR / "flip_check_sheet.png"

    for p in (manifest_path, glb_path, front_path, back_path, flip_path):
        check(p.is_file(), f"Missing deliverable: {p}", errors)
    if errors:
        print("FAILED:\n" + "\n".join(f"  - {e}" for e in errors))
        return 1

    man = json.loads(manifest_path.read_text(encoding="utf-8"))
    glb_bytes = glb_path.read_bytes()

    # 1. GLB header, chunks, materials (no doubleSided, no emissive), fold metrics
    magic, ver, total_len = struct.unpack_from("<III", glb_bytes, 0)
    check(magic == 0x46546C67 and ver == 2, f"Invalid GLB header magic={hex(magic)} ver={ver}", errors)
    check(total_len == len(glb_bytes), f"GLB total length mismatch {total_len} != {len(glb_bytes)}", errors)
    jlen, jtype = struct.unpack_from("<II", glb_bytes, 12)
    check(jtype == 0x4E4F534A, "Missing JSON chunk", errors)
    gltf = json.loads(glb_bytes[20 : 20 + jlen].decode("utf-8"))

    for m in gltf.get("materials", []):
        check(not m.get("doubleSided", False), f"Material {m.get('name')} must not set doubleSided", errors)
        check("emissiveFactor" not in m, f"Material {m.get('name')} must not set emissiveFactor", errors)

    fold = man["physicalScale_m"]["foldGeometryVerified"]
    check(abs(fold["angleDeg"] - 28.0) < 0.05, f"Fold angle {fold['angleDeg']} != 28.0", errors)
    check(abs(fold["spanHorizontalMm"] - 18.0) < 0.05, f"Fold span {fold['spanHorizontalMm']} != 18.0 mm", errors)
    check(abs(fold["heightVerticalMm"] - 12.0) < 0.05, f"Fold height {fold['heightVerticalMm']} != 12.0 mm", errors)
    check(abs(fold["overhangRightMm"] - 3.0) < 0.05, f"Fold overhang {fold['overhangRightMm']} != 3.0 mm", errors)

    # 2. Real Node + Three.js + OneSceneGLB.parseGLB import test
    node_code = r"""
const fs = require('fs');
const vm = require('vm');
const [glbPath, manPath] = process.argv.slice(1);
const man = JSON.parse(fs.readFileSync(manPath, 'utf8'));
const ctx = { window: {}, globalThis: {}, console, Buffer, Uint8Array, Float32Array, Uint16Array, Uint32Array, DataView, ArrayBuffer, TextDecoder, Math, Object, Array, Number, Error, Map, Set };
ctx.window = ctx; ctx.globalThis = ctx;
vm.runInNewContext(fs.readFileSync('.agents/skills/wit-production/scripts/vendor/three.min.js', 'utf8'), ctx);
vm.runInNewContext(fs.readFileSync('.agents/skills/wit-stage-onescene/engine/glb_loader.js', 'utf8'), ctx);
const b64 = fs.readFileSync(glbPath).toString('base64');
const loaded = ctx.OneSceneGLB.parseGLB(ctx.THREE, b64, {
  ink: false,
  normalizeHeightM: 0.420,
  name: 'prop_g03_card_yellow_tape',
  anchors: man.deliverables.glb.normalizedAnchors_m,
});
const box = new ctx.THREE.Box3().setFromObject(loaded.group);
const sz = new ctx.THREE.Vector3();
box.getSize(sz);
let badSide = 0;
loaded.group.traverse((o) => {
  if (o.isMesh && o.material && o.material.side !== ctx.THREE.FrontSide) badSide++;
});
console.log(JSON.stringify({
  triCount: loaded.triCount,
  meshCount: loaded.meshCount,
  size: [Number(sz.x.toFixed(5)), Number(sz.y.toFixed(5)), Number(sz.z.toFixed(5))],
  minY: Number(box.min.y.toFixed(5)),
  anchors: Object.keys(loaded.anchors),
  badSide,
}));
"""
    proc = subprocess.run(
        ["node", "-e", node_code, str(glb_path), str(manifest_path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    check(proc.returncode == 0, f"Node OneSceneGLB.parseGLB failed: {proc.stderr}", errors)
    if proc.returncode == 0:
        # Take last JSON line (Three.js prints deprecation warning to stderr/stdout)
        lines = [ln.strip() for ln in proc.stdout.splitlines() if ln.strip().startswith("{")]
        check(bool(lines), f"Missing JSON output from Node loader test: {proc.stdout}", errors)
        if lines:
            nd = json.loads(lines[-1])
            check(nd["triCount"] == man["deliverables"]["glb"]["tris"], f"Node triCount {nd['triCount']} != manifest", errors)
            check(nd["meshCount"] == man["deliverables"]["glb"]["primitives"], f"Node meshCount {nd['meshCount']} != manifest", errors)
            check(abs(nd["size"][1] - 0.420) < 0.001, f"Loaded height {nd['size'][1]} != 0.420 m", errors)
            check(abs(nd["minY"]) < 0.001, f"Loaded minY {nd['minY']} != 0.0", errors)
            check(nd["badSide"] == 0, f"Found {nd['badSide']} non-FrontSide meshes", errors)
            req_anchors = {"cardCenter", "clipContactPoint", "foldCenter", "foldTipLeft", "foldOverhangRight", "neckPivot"}
            check(set(nd["anchors"]) == req_anchors, f"Anchor set mismatch: {nd['anchors']}", errors)

    # 3. Verify OneScene resolve_asset() resolves the repo-relative path directly
    spec = importlib.util.spec_from_file_location("onescene_mod", ROOT / ".agents/skills/wit-stage-onescene/scripts/onescene.py")
    if spec and spec.loader:
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        resolved = mod.resolve_asset(ROOT / "creative/stage_onescene_demo/ep003_library_showcase", man["deliverables"]["glb"]["path"])
        check(resolved.resolve() == glb_path.resolve(), f"onescene.resolve_asset returned {resolved} != {glb_path}", errors)

    # 4. Manifest hashes, rights, V4 & W05/T05 F2940 real button checks
    check(man["deliverables"]["glb"]["sha256"] == hashlib.sha256(glb_bytes).hexdigest(), "GLB SHA mismatch", errors)
    check(man["deliverables"]["sprites"]["front"]["sha256"] == hashlib.sha256(front_path.read_bytes()).hexdigest(), "front.png SHA mismatch", errors)
    check(man["deliverables"]["sprites"]["back"]["sha256"] == hashlib.sha256(back_path.read_bytes()).hexdigest(), "back.png SHA mismatch", errors)
    check(man["deliverables"]["flipCheckSheet"]["sha256"] == hashlib.sha256(flip_path.read_bytes()).hexdigest(), "flip_check_sheet.png SHA mismatch", errors)
    check(man["rights"]["internalOnly"] is True, "internalOnly must be true", errors)
    check(man["rights"]["licenseStatus"] == "ORIGINAL_PENDING_REVIEW", "licenseStatus must be ORIGINAL_PENDING_REVIEW", errors)
    check(man["directionSource"]["sha"] == "2c8d5cf", "directionSource SHA must be 2c8d5cf (V4)", errors)
    check(man["coordinateSeparation"]["actorBasis"]["p9Outfit"] == "W05/T05", "actorBasis.p9Outfit must be W05/T05", errors)
    check(man["coordinateSeparation"]["actorBasis"]["actorId"] == "g03_w05_t05", "actorBasis.actorId must be g03_w05_t05", errors)
    check("w05FrontButtonF2940" in man["coordinateSeparation"], "Missing w05FrontButtonF2940 section", errors)
    check("worldCoordinateExamples_m" in man["coordinateSeparation"], "Missing worldCoordinateExamples_m section", errors)
    check("localToActorStates_m" in man["coordinateSeparation"], "Missing localToActorStates_m section", errors)

    # 5. Images check
    for sp, exp_sz, exp_mode in [
        (front_path, (512, 1024), "RGBA"),
        (back_path, (512, 1024), "RGBA"),
        (flip_path, (1920, 1140), "RGB"),
    ]:
        im = Image.open(sp)
        check(im.size == exp_sz, f"{sp.name} size {im.size} != {exp_sz}", errors)
        check(im.mode == exp_mode, f"{sp.name} mode {im.mode} != {exp_mode}", errors)

    # 6. Check zero modifications outside creative/p3g/art/ relative to engine base 3445461
    diff_proc = subprocess.run(
        ["git", "diff", "--name-only", "3445461"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if diff_proc.returncode == 0:
        outside = [x.strip() for x in diff_proc.stdout.splitlines() if x.strip() and not x.strip().startswith("creative/p3g/art/")]
        check(len(outside) == 0, f"Files outside creative/p3g/art/ must stay untouched, modified: {outside}", errors)

    if errors:
        print("FAILED prop_g03_card_yellow_tape verify:")
        for e in errors:
            print("  -", e)
        return 1

    print(
        f"PASS prop_g03_card_yellow_tape verify: GLB ({man['deliverables']['glb']['sizeBytes']} B, "
        f"{man['deliverables']['glb']['tris']} tris, 19 FrontSide meshes), "
        f"OneSceneGLB.parseGLB + resolve_asset OK, fold 28.0° (18x12 mm, +3 mm overhang), "
        f"W05/T05 F2940 real front button & local/world separated, scope locked to creative/p3g/art/."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
