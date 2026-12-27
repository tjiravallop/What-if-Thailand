"""F3 Props Reference Benchmark R2: ControlNet Union edge-guided SDXL + LoRA 0.5."""

import io
import json
import math
import os
import signal
import socket
import subprocess
import time
import zipfile
from contextlib import contextmanager
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

import lora as L
from common import COMFY, ROOT, WEIGHTS, atomic, digest, lock, require, save, sha, weight

TARGET_ASSETS = ("F3_SEDAN", "F3_RACK")
CN_COLS = (0.45, 0.70, 0.90)
LORA_WEIGHT = 0.5
STYLE = (
    "f3signal, bold angular navy ink outlines, flat fills, "
    "hard two-tone cel shading, geometric 2D cutout, limited teal and amber accents"
)
SUBJECTS = {
    "F3_SEDAN": (
        "Ivory compact sedan facing right, true side elevation, "
        "full car from rear bumper to front bumper, both wheels visible, centered with clear margins",
        "left facing, front view, taxi sign, road, cropped wheels, building, background",
    ),
    "F3_RACK": (
        "Empty teak shoe rack, exactly three horizontal slatted wooden shelves, "
        "no shoes, three quarter view, all legs visible, centered with clear margins",
        "shoes, footwear, chair, stool, bench, cushions, clutter, extra shelves",
    ),
}
FORBIDDEN_RACK_TOKENS = ("chair", "stool", "sofa", "bench", "table")

# Visually audited repo references (2026-12-22):
# - F3_SEDAN: t19_side_sedan_maroon.png already faces RIGHT (headlight/hood on right,
#   taillight/trunk on left; no taxi roof sign) -> flip_x=False.
# - F3_RACK: NO 3-tier empty shoe rack exists in props_library/manifest.json (166 props);
#   chair references (e.g. furn_pajim_wood_chair.png) are forbidden -> skipped & reported.
REFS_R2 = {
    "F3_SEDAN": {
        "path": "creative/environments/handoff/props_library/T19_HighAngle_Side/t19_side_sedan_maroon.png",
        "sha256": "f9407b61554bbbd90d8062b54a690dcdae83794353766827187aae0618794c6a",
        "flip_x": False,
        "note": "Visually verified: unmarked side sedan already faces right; no horizontal flip needed",
    },
    "F3_RACK": None,
}
SKIP_REASONS = {
    "F3_RACK": (
        "No matching 3-tier empty wooden shoe rack reference in repo "
        "(audited all 166 props in props_library/manifest.json); chair references forbidden"
    ),
}


def _png_bytes(im):
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def make_edge_guide(ref_path, target_size, flip_x=False):
    """Extract clean Canny edges on a padded canvas matching target_size."""
    with Image.open(ref_path) as src:
        im = ImageOps.exif_transpose(src).convert("RGBA")
    if flip_x:
        im = ImageOps.mirror(im)

    w, h = int(target_size[0]), int(target_size[1])
    inner_w, inner_h = max(32, int(w * 0.84)), max(32, int(h * 0.84))
    fitted = ImageOps.contain(im, (inner_w, inner_h), method=Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    canvas.alpha_composite(fitted, ((w - fitted.width) // 2, (h - fitted.height) // 2))
    rgb = canvas.convert("RGB")

    try:
        import cv2

        edges = cv2.Canny(np.array(rgb), 50, 150)
    except ImportError:
        gray = np.asarray(rgb.convert("L"), dtype=np.float32)
        gx = np.abs(gray[:, 2:] - gray[:, :-2])
        gy = np.abs(gray[2:, :] - gray[:-2, :])
        mag = np.zeros_like(gray)
        mag[1:-1, 1:-1] = np.hypot(gx[1:-1, :], gy[:, 1:-1])
        edges = ((mag > 32).astype(np.uint8)) * 255

    require(edges.any(), "Empty edge guide: " + str(ref_path))
    return _png_bytes(Image.fromarray(edges).convert("RGB"))


def validate_ref(aid, info):
    """Verify reference exists, matches SHA, and obeys asset type guards."""
    if info is None:
        return None
    rel = info["path"]
    if aid == "F3_RACK":
        low = Path(rel).name.lower()
        require(
            not any(tok in low for tok in FORBIDDEN_RACK_TOKENS),
            f"Forbidden non-rack reference for F3_RACK: {rel}",
        )
    p = ROOT / rel
    require(p.is_file(), "Missing reference file: " + rel)
    actual_sha = sha(p)
    if info.get("sha256"):
        require(actual_sha == info["sha256"], f"Reference SHA mismatch for {aid}: {rel}")
    return {
        "path": rel,
        "abs_path": p,
        "sha256": actual_sha,
        "flip_x": bool(info.get("flip_x", False)),
        "note": info.get("note", ""),
    }


def plan_r2(lora_name, refs=None):
    """Build up to 12 edge-guided ControlNet jobs for SEDAN and RACK (skipping missing refs)."""
    refs = REFS_R2 if refs is None else refs
    all_rows, _ = L.r2_rows()
    by_id = {r["asset_id"]: r for r in all_rows}
    jobs = []
    skipped = {}
    used_refs = {}

    for aid in TARGET_ASSETS:
        row = by_id[aid]
        info = validate_ref(aid, refs.get(aid))
        if info is None:
            skipped[aid] = SKIP_REASONS.get(aid, "No verified reference matching asset type/angle")
            continue
        edge_bytes = make_edge_guide(
            info["abs_path"], (int(row["width"]), int(row["height"])), flip_x=info["flip_x"]
        )
        edge_sha = digest([info["sha256"], row["width"], row["height"], info["flip_x"]])[:16]
        edge_name = f"f3_prop_edge_{aid.lower()}_{edge_sha}.png"
        used_refs[aid] = {
            "path": info["path"],
            "sha256": info["sha256"],
            "flip_x": info["flip_x"],
            "note": info["note"],
            "edge_name": edge_name,
            "edge_sha256": edge_sha,
            "edge_bytes": edge_bytes,
        }
        subject, exclude = SUBJECTS[aid]
        for slot in (0, 1):
            seed = int(digest([aid, slot, 1])[:12], 16)
            for cn in CN_COLS:
                g = L.graph_r2(
                    row,
                    {},
                    seed,
                    lora_name=lora_name,
                    lora_weight=LORA_WEIGHT,
                    layout=edge_name,
                    controlnet_strength=cn,
                )
                sampler = next(
                    n["inputs"] for n in g.values() if n["class_type"] == "KSampler"
                )
                # Override positive/negative on the CLIPTextEncode nodes feeding ControlNet
                clips = [n for n in g.values() if n["class_type"] == "CLIPTextEncode"]
                clips[0]["inputs"]["text"] = (
                    f"{subject}. Single isolated object on uniform contrasting gray matte. {STYLE}"
                )
                clips[1]["inputs"]["text"] = (
                    f"{exclude}, scenery, cast shadow, cropped, multiple objects, "
                    f"checkerboard, {L.R2_NEGATIVE_STYLE}"
                )
                jobs.append((row, seed, cn, g, edge_name, edge_sha))
    require(len(jobs) <= 12, "Props R2 cap is 12 jobs")
    return jobs, skipped, used_refs


def inspect_prop(path, row):
    try:
        import props as P

        return P.inspect(path, row)
    except ImportError:
        result = L.r2_qc(path, row)
        with Image.open(path) as im:
            a = np.array(im.getchannel("A"))
        mask = a > 16
        edges = [mask[0], mask[-1], mask[:, 0], mask[:, -1]]
        touches = [
            k
            for k, e in zip(("top", "bottom", "left", "right"), edges)
            if e.any()
        ]
        soft = float(((a > 16) & (a < 240)).sum() / max(1, int(mask.sum())))
        result.update(touches=touches, soft_fraction=round(soft, 4))
        if touches:
            result["warnings"].append("possible clipping")
        if soft > 0.15:
            result["warnings"].append("soft alpha / possible halo")
        if mask.mean() > 0.85:
            result["warnings"].append("possible background")
        return result


def sheet(folder, records, skipped):
    rows_count = max(1, (len(records) + 2) // 3)
    w, h = 544, 374
    footer_h = 44 if skipped else 0
    img = Image.new("RGB", (3 * w, rows_count * h + 44 + footer_h), "#152232")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=18)
    for col, cn in enumerate(CN_COLS):
        draw.text(
            (col * w + 12, 11),
            f"LoRA {LORA_WEIGHT:.1f} | CN {cn:.2f} | IP OFF",
            fill="#ffae4a",
            font=font,
        )
    y, x = np.indices((h - 42, w - 12))
    tile = Image.fromarray(
        (165 + 64 * ((x // 16 + y // 16) % 2)).astype("uint8")
    ).convert("RGB")
    for rec in records:
        i = rec["index"]
        left, top = i % 3 * w + 6, i // 3 * h + 44
        state = "INVALID" if rec["errors"] else "CHECK" if rec["warnings"] else "OK"
        draw.text(
            (left, top),
            f"{rec['asset']}   {rec['seed']}   CN {rec['cn']:.2f}   {state}",
            fill="#7df4da" if state == "OK" else "#f15635",
            font=font,
        )
        cell = tile.copy()
        with Image.open(folder / rec["file"]) as im:
            im.thumbnail(tile.size)
            cell.paste(
                im, ((cell.width - im.width) // 2, (cell.height - im.height) // 2), im
            )
        img.paste(cell, (left, top + 30))
    if skipped:
        msg = "SKIPPED: " + " | ".join(f"{k} ({v})" for k, v in skipped.items())
        draw.text((12, rows_count * h + 52), msg[:145], fill="#ffae4a", font=font)
    img.save(folder / "contact.jpg", quality=92, subsampling=0)


def export(folder, records, cost, planned, skipped, used_refs):
    save(folder / "cost.json", cost)
    sheet(folder, records, skipped)
    clean_refs = {
        k: {rk: rv for rk, rv in v.items() if rk != "edge_bytes"}
        for k, v in used_refs.items()
    }
    for size in (None, 960, 512):
        summary = {
            "benchmark": "props-r2",
            "lora_weight": LORA_WEIGHT,
            "controlnet_strengths": list(CN_COLS),
            "planned": planned,
            "completed": len(records),
            "invalid": sum(bool(r["errors"]) for r in records),
            "skipped": skipped,
            "references": clean_refs,
            "zip_max_side": size,
            "images": records,
        }
        save(folder / "qc_summary.json", summary)
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for file in ("cost.json", "qc_summary.json", "contact.jpg"):
                z.write(folder / file, file)
            for rec in records:
                file = rec["file"]
                if size is None:
                    z.write(folder / file, file)
                else:
                    with Image.open(folder / file) as im:
                        im.thumbnail((size, size))
                        z.writestr(file, _png_bytes(im))
        if buf.tell() < 30_000_000:
            atomic(folder / "props_r2.zip", buf.getvalue())
            return
    raise ValueError("ZIP exceeds 30MB cap")


@contextmanager
def comfy():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        os.environ["F3_PORT"] = str(sock.getsockname()[1])
    proc = subprocess.Popen(["bash", "comfy.sh"])
    try:
        for _ in range(120):
            time.sleep(1)
            require(proc.poll() is None, "Comfy failed")
            try:
                L.api("system_stats")
            except OSError:
                continue
            require(L.empty(), "Comfy busy")
            yield
            return
        raise TimeoutError("Comfy startup")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


class Limit(Exception):
    pass


def run_r2(folder, jobs, skipped, used_refs, hourly, budget, minutes, stage_edge_fn=None):
    require(
        all(math.isfinite(n) and n > 0 for n in (hourly, budget, minutes)),
        "Invalid limits",
    )
    folder.mkdir(parents=True, exist_ok=True)
    if stage_edge_fn is None:
        stage_edge_fn = lambda name, data: atomic(COMFY / "input" / name, data)

    records = []
    pending = []
    hits = 0
    for i, (row, seed, cn, g, edge_name, edge_sha) in enumerate(jobs):
        file = f"{row['asset_id']}_{seed}_cn{int(round(cn * 100)):02d}.png"
        path = folder / file
        meta = path.with_suffix(".json")
        key = digest(
            [
                g,
                row["width"],
                row["height"],
                edge_sha,
                WEIGHTS["biref"]["sha256"],
                WEIGHTS["sdxl"]["sha256"],
                WEIGHTS["union"]["sha256"],
            ]
        )
        cached = (
            path.exists()
            and meta.exists()
            and json.loads(meta.read_text()) == [key, sha(path)]
        )
        hits += int(cached)
        pending.append((cached, path, meta, key, g, row, edge_name))
        records.append(
            {
                "index": i,
                "asset": row["asset_id"],
                "seed": seed,
                "lora_weight": LORA_WEIGHT,
                "cn": cn,
                "file": file,
                "cache": cached,
                "graph": g,
            }
        )

    start = time.monotonic()
    limit = min(60 * minutes, 3600 * budget / hourly)
    reason = None

    def stop(*_):
        raise Limit()

    old = signal.signal(signal.SIGALRM, stop)
    staged = set()
    try:
        if hits < len(jobs):
            signal.setitimer(signal.ITIMER_REAL, limit)
            with comfy():
                for cached, path, meta, key, g, row, edge_name in pending:
                    if cached:
                        continue
                    aid = row["asset_id"]
                    if edge_name not in staged:
                        stage_edge_fn(edge_name, used_refs[aid]["edge_bytes"])
                        staged.add(edge_name)
                    raw = L.render(g)
                    atomic(path, L.r2_finish(raw, row))
                    save(meta, [key, sha(path)])
                signal.setitimer(signal.ITIMER_REAL, 0)
    except Limit:
        reason = "budget/time cap"
    except BaseException:
        reason = "interrupted or failed"
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)
        elapsed = time.monotonic() - start
        done = []
        for rec, (_, path, meta, key, _, row, _) in zip(records, pending):
            if (
                path.exists()
                and meta.exists()
                and json.loads(meta.read_text()) == [key, sha(path)]
            ):
                rec.update(inspect_prop(path, row))
                done.append(rec)
        cost = {
            "benchmark": "props-r2",
            "hourly_usd": hourly,
            "budget_usd": budget,
            "limit_seconds": limit,
            "session_seconds": elapsed,
            "estimated_session_usd": elapsed * hourly / 3600,
            "planned": len(jobs),
            "cache_hits": hits,
            "generated": len(done) - hits,
            "skipped": skipped,
            "stopped_reason": reason,
        }
        previous = folder / "cost.json"
        prior = json.loads(previous.read_text()) if previous.exists() else {}
        cost["estimated_total_usd"] = (
            prior.get("estimated_total_usd", 0) + cost["estimated_session_usd"]
        )
        export(folder, done, cost, len(jobs), skipped, used_refs)
        print(folder / "props_r2.zip", cost)
    return reason is None and len(done) == len(jobs)


def main():
    L.main("check")
    for model in ("sdxl", "union", "biref"):
        require(sha(weight(model)) == WEIGHTS[model]["sha256"], model + " mismatch")
    checksum = sha(L.FINAL)
    require(
        checksum == (L.BASE / "complete.sha").read_text().strip(), "Unverified adapter"
    )
    name = f"f3signal-{checksum[:16]}.safetensors"
    atomic(COMFY / "models/loras" / name, L.FINAL.read_bytes())
    jobs, skipped, used_refs = plan_r2(name)
    if skipped:
        for aid, reason in skipped.items():
            print(f"SKIPPED {aid}: {reason}")
    require(0 < len(jobs) <= 12, f"Expected 1..12 jobs, got {len(jobs)}")
    sig_jobs = [(r["asset_id"], s, cn, g) for r, s, cn, g, _, _ in jobs]
    folder = L.BASE / ("benchmark-props-r2-" + digest([checksum, sig_jobs])[:16])
    if not run_r2(
        folder,
        jobs,
        skipped,
        used_refs,
        float(os.environ["F3_HOURLY"]),
        float(os.environ["F3_BUDGET"]),
        float(os.getenv("F3_MINUTES", "30")),
    ):
        raise SystemExit(2)


if __name__ == "__main__":
    with lock(L.BASE):
        main()
