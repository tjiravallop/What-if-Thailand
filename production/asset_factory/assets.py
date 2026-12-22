"""Input contract, geometry-only SVG, transparent layer finishing and offline QC."""

import csv
import io
import json
import re
from pathlib import Path

import cairosvg
import cv2
import numpy as np
from defusedxml import ElementTree
from PIL import Image, ImageDraw, ImageOps

from common import HOME, LOCK, ROOT, atomic, digest, require, save, sha
from workflows import CUT, METHODS, graph

FIELDS = [
    "asset_id",
    "category",
    "series",
    "episode",
    "camera",
    "description",
    "reference",
    "width",
    "height",
    "variants",
]
SIZES = {"SKY": (2400, 1920), "FAR": (1600, 1920), "NEAR": (1600, 1920)}
LIB = ROOT / "creative/environments/handoff"


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def inventory():
    ids = set()
    files = set()
    for scene in read(LIB / "HANDOFF_INDEX.json")["scenes"]:
        ids.add(scene["id"].lower())
        p = LIB / scene["path"]
        for layer in read(p)["layers"]:
            files.add(p.parent / layer["path"])
    for prop in read(LIB / "props_library/manifest.json")["props"]:
        path = LIB / "props_library" / prop["file"]
        ids.add(path.stem.lower())
        files.add(path)
    files.update(LIB.rglob("*.png"))
    return ids, {sha(p) for p in files}


def png(im):
    b = io.BytesIO()
    im.save(b, format="PNG")
    return b.getvalue()


def raster(path):
    if path.suffix.lower() != ".svg":
        with Image.open(path) as im:
            require(im.width * im.height <= 25000000, "oversized reference")
            return ImageOps.exif_transpose(im).convert("RGBA")
    data = path.read_bytes()
    require(len(data) <= 1000000, "oversized SVG")
    root = ElementTree.fromstring(data)
    for el in root.iter():
        require(
            el.tag.split("}")[-1]
            in (
                "svg",
                "g",
                "rect",
                "path",
                "polygon",
                "line",
                "circle",
                "ellipse",
                "polyline",
                "title",
                "desc",
            ),
            "SVG geometry only",
        )
        for k, v in el.attrib.items():
            require(
                not k.lower().endswith(("href", "style", "base"))
                and not re.search(r"url|@|\\", v, re.IGNORECASE),
                "external SVG content",
            )
    return Image.open(
        io.BytesIO(cairosvg.svg2png(bytestring=data, output_width=1024))
    ).convert("RGBA")


def inputs(job):
    result = {}
    for kind, info in job["sources"].items():
        p = ROOT / info["path"]
        require(sha(p) == info["sha256"], "Source changed: re-plan " + str(p))
        im = raster(p)
        if kind == "layout":
            # 02 supplies white strokes on a transparent canvas. Preserve their thickness.
            if im.getchannel("A").getextrema()[0] == 0:
                edges = np.asarray(
                    Image.alpha_composite(
                        Image.new("RGBA", im.size, "black"), im
                    ).convert("L")
                )
            else:
                edges = cv2.Canny(np.array(im.convert("RGB")), 40, 120)
            require(edges.any(), "Empty layout")
            im = Image.fromarray(edges).convert("RGB")
        else:
            im.thumbnail((1024, 1024))
        result[info["name"]] = png(im)
    return result


def plan(path, methods=METHODS, smoke=False):
    existing, hashes = inventory()
    base = path.parent
    rights = read(base / "rights.json") if (base / "rights.json").exists() else {}
    overrides = read(HOME / "rights.json") if (HOME / "rights.json").exists() else {}
    preset = read(base / "preset.json") if (base / "preset.json").exists() else {}
    scenes = read(base / "scenes.json") if (base / "scenes.json").exists() else {}

    def table(name):
        if not (base / name).is_file():
            return []
        with (base / name).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    exclude = {r["sha256"] for r in table("lora.csv") if r["split"] == "holdout"}
    for r in table("references.csv"):
        if r["clearance"] == "NO_INPUT":
            exclude.add(r["sha256"])
        rights[r["path"]] = {
            "source": r["path"],
            "sha256": r["sha256"],
            "license": r["clearance"],
            "allowed": False,
        }
    for r in table("inventory.csv"):
        require(
            r["sha256"] in hashes and sha(ROOT / r["path"]) == r["sha256"],
            "Inventory mismatch " + r["path"],
        )
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        require(reader.fieldnames == FIELDS, "Invalid CSV header")
        rows = list(reader)
    require(
        0 < len(rows) <= 100 and (not smoke or len(rows) == 6),
        "Expected six briefs for smoke or 1–100 for batch",
    )
    jobs = []
    seen = set()
    for row in rows:
        require(
            None not in row and all(v and v.strip() == v for v in row.values()),
            "Malformed CSV row",
        )
        aid = row["asset_id"]
        require(
            re.fullmatch(r"[A-Za-z0-9_-]{1,80}", aid) and aid.lower() not in existing,
            "Duplicate/invalid ID " + aid,
        )
        existing.add(aid.lower())
        cat = row["category"]
        require(cat in {"FAR", "SKY"} | CUT, "Unknown category")
        for k in ("width", "height", "variants"):
            row[k] = int(row[k])
        w, h = row["width"], row["height"]
        require(
            32 <= min(w, h) <= max(w, h) <= 4096
            and max(w, h) / min(w, h) <= 8
            and SIZES.get(cat, (w, h)) == (w, h),
            "Wrong dimensions " + aid,
        )
        require(
            1 <= row["variants"] <= 8 and (not smoke or row["variants"] == 1),
            "Bad variants",
        )
        ref = Path(row["reference"])
        require(
            not ref.is_absolute() and ".." not in ref.parts,
            "Relative reference required",
        )
        if preset:
            row["preset"] = preset
        sources = {}
        layout = path.parent / "layouts" / (aid + ".svg")
        for kind, p in [("reference", ROOT / ref), ("layout", layout)]:
            if kind == "layout" and not p.exists():
                continue
            relative = p.resolve().relative_to(ROOT).as_posix()
            value = sha(p)
            if kind == "layout" and scenes:
                scene = ElementTree.parse(p).getroot().attrib["data-scene"]
                row["scene"] = dict(id=scene, **scenes[scene])
                rights[relative] = {
                    "source": relative,
                    "license": "internal layout pending confirmation",
                    "sha256": value,
                    "allowed": False,
                }
            require(value not in exclude, "Holdout or forbidden input: " + relative)
            evidence = overrides.get(relative, rights.get(relative, {}))
            require(
                evidence.get("allowed") in (True, False)
                and evidence.get("sha256") == value
                and evidence.get("license")
                and evidence.get("source"),
                "Missing rights/hash " + relative,
            )
            sources[kind] = {
                "path": relative,
                "sha256": value,
                "name": "f3_" + kind + "_" + value + ".png",
                "rights": evidence,
            }
        signature = digest(
            [
                cat,
                row["camera"].casefold(),
                row["description"].casefold(),
                [s["sha256"] for s in sources.values()],
            ]
        )
        require(signature not in seen, "Duplicate brief hash " + aid)
        seen.add(signature)
        for n in range(row["variants"]):
            for method in methods:
                job = make_job(row, sources, method, n, 1)
                if n == 0 and method == methods[0]:
                    inputs(job)
                jobs.append(job)
    require(len(jobs) <= 100, "Batch cap 100")
    return sorted(jobs, key=lambda j: methods.index(j["method"]))


def cleared(job):
    for info in job["sources"].values():
        evidence = info["rights"]
        if evidence.get("allowed") is not True:
            return False
        if not info["path"].startswith(
            "production/asset_factory/mock/"
        ) and not evidence.get("holder"):
            return False
    return True


def make_job(row, sources, method, variant, version):
    seed = int(digest([row["asset_id"], variant, version])[:12], 16)
    g = graph(
        row,
        method,
        seed,
        sources["reference"]["name"],
        sources.get("layout", {}).get("name"),
    )
    spec = {
        "row": row,
        "sources": sources,
        "method": method,
        "variant": variant,
        "version": version,
        "seed": seed,
        "graph": g,
        "models": LOCK,
        "workflow": "F3-1.1",
    }
    return dict(spec, key=digest(spec))


def mock(job):
    # Geometric fixture only, deliberately distinguish method and revision.
    rng = np.random.default_rng(job["seed"] + METHODS.index(job["method"]))
    cut = job["row"]["category"] in CUT
    im = Image.new("RGBA", (512, 512), (0, 0, 0, 0) if cut else "#efd794")
    draw = ImageDraw.Draw(im)
    for i in range(7):
        x, y = map(int, rng.integers(50, 325, 2))
        draw.rounded_rectangle(
            (x, y, x + 130, y + 145),
            12,
            tuple(map(int, rng.integers(30, 221, 3))),
            outline="#223342",
            width=5,
        )
    return im


def finish(im, row):
    size = row["width"], row["height"]
    if row["category"] not in CUT:
        return ImageOps.fit(im.convert("RGB"), size, method=Image.Resampling.LANCZOS)
    require("A" in im.getbands(), "Expected RGBA")
    if row["category"] == "PROPS":
        im = ImageOps.pad(im, size, method=Image.Resampling.LANCZOS, color=(0, 0, 0, 0))
    elif row["asset_id"] == "F3_SOI_NEAR":
        # Keep left and top anchors even if the latent aspect differs by a few pixels.
        im = ImageOps.fit(im, size, method=Image.Resampling.LANCZOS, centering=(0, 0))
    else:
        im = ImageOps.fit(im, size, method=Image.Resampling.LANCZOS)
    arr = np.array(im)
    a = arr[:, :, 3]
    edge = (a > 0) & (a < 245)
    if edge.any():
        core = (a >= 245).astype(np.float32)
        nearby = cv2.GaussianBlur(core, (9, 9), 2)
        rgb = arr[:, :, :3].astype(np.float32)
        inside = cv2.GaussianBlur(rgb * core[:, :, None], (9, 9), 2) / np.maximum(
            nearby[:, :, None], 1e-5
        )
        fix = edge & (nearby > 0.05) & (np.max(abs(inside - rgb), axis=2) > 35)
        arr[fix, :3] = inside[fix].clip(0, 255)
    return Image.fromarray(arr)


def qc(path, job, reference):
    errors, warnings = [], []
    result = {"errors": errors, "warnings": warnings}
    try:
        with Image.open(path) as im:
            im.load()
            row = job["row"]
            if im.format != "PNG" or im.size != (row["width"], row["height"]):
                errors.append("format/size")
            rgba = np.asarray(im.convert("RGBA"))
            mask = rgba[:, :, 3] > 16
            coverage = float(mask.mean())
            result["coverage"] = coverage
            if row["category"] in CUT:
                if "A" not in im.getbands() or not 0.001 < coverage < 0.999:
                    errors.append("alpha")
            elif coverage < 1:
                errors.append("opacity")
            visible = rgba[mask, :3]
            if not len(visible) or np.max(visible.std(axis=0)) < 1:
                errors.append("blank")
            elif reference.exists():
                with Image.open(reference) as ref:
                    distance = float(
                        np.linalg.norm(
                            visible.mean(axis=0)
                            - np.array(ref.convert("RGB")).mean(axis=(0, 1))
                        )
                    )
                result["color_distance"] = round(distance, 2)
                if distance > 80:
                    warnings.append("palette")
            gray = cv2.cvtColor(rgba, cv2.COLOR_RGBA2GRAY)
            result["sharpness"] = round(cv2.Laplacian(gray, cv2.CV_32F).var().item(), 2)
            if result["sharpness"] < 12:
                warnings.append("soft")
    except (ValueError, OSError, cv2.error) as e:
        errors.append("decode " + str(e))
    return result


def proofs(im, path):
    layer = im.convert("RGBA")
    if layer.height == 1920 and layer.width >= 1080:
        left = (layer.width - 1080) // 2
        layer = layer.crop((left, 0, left + 1080, 1920))
    else:
        layer.thumbnail((1080, 1920))
    for name, color in [
        ("black", "black"),
        ("white", "white"),
        ("alpha", (0, 0, 0, 0)),
    ]:
        bg = Image.new("RGBA", (1080, 1920), color)
        bg.alpha_composite(
            layer, ((1080 - layer.width) // 2, (1920 - layer.height) // 2)
        )
        atomic(path / (name + ".png"), png(bg))


def diagnostics(path, im, out, checks):
    if "A" not in im.getbands() or "A" not in out.getbands():
        return

    def coverage(mask):
        return float((np.asarray(mask) > 16).mean())

    alpha = im.getchannel("A")
    checks.update(
        before_resize=coverage(alpha), after_resize=coverage(out.getchannel("A"))
    )
    if "mask_raw" in im.info:
        with Image.open(io.BytesIO(im.info["mask_raw"])) as raw:
            checks["raw_coverage"] = coverage(raw.convert("L"))
    if checks["errors"]:
        for name in ("raw_rgb", "mask_raw"):
            if name in im.info:
                atomic(path / (name + ".png"), im.info[name])
        atomic(path / "mask_applied.png", png(alpha))
        atomic(path / "final_rgba.png", png(out))
    save(
        path / "coverage.json",
        {
            k: v
            for k, v in checks.items()
            if k in ("before_resize", "after_resize", "raw_coverage")
        },
    )
