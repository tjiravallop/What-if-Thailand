"""F3 isolated cutout comparison. No training or model provisioning."""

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

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import assets
import lora as L
from common import COMFY, WEIGHTS, atomic, digest, lock, require, save, sha, weight

SUBJECTS = {
    "F3_SEDAN": (
        "Ivory compact sedan facing right, true side elevation, full car from rear bumper to front bumper, both wheels visible, centered with clear margins",
        "left facing, front view, taxi sign, road, cropped wheels",
    ),
    "F3_RACK": (
        "Empty teak shoe rack, exactly three horizontal slatted wooden shelves, three quarter view, all legs visible, centered with clear margins",
        "shoes, footwear, chair, cushions, clutter, extra shelves",
    ),
    "F3_SOI_NEAR": (
        "Scalloped rain awning at upper left connected to one continuous vertical downpipe extending down the left edge, open center, dark solid silhouette",
        "broken pipe, detached pieces, building, shutter, padlock",
    ),
}
COLS = (None, 0.5, 0.8)
STYLE = "f3signal, bold angular navy ink outlines, flat fills, hard two-tone cel shading, geometric 2D cutout, limited teal and amber accents"


def plan(name):
    rows, _ = L.r2_rows()
    for row in rows:
        aid = row["asset_id"]
        if aid not in SUBJECTS:
            continue
        subject, exclude = SUBJECTS[aid]
        for slot in (0, 1):
            seed = int(digest([aid, slot, 1])[:12], 16)
            for w in COLS:
                g = L.graph_r2(
                    row, {}, seed, name, w, layout=None, controlnet_strength=None
                )
                sampler = next(
                    n["inputs"] for n in g.values() if n["class_type"] == "KSampler"
                )
                for k, p in (
                    (
                        "positive",
                        f"{subject}. Single isolated object on uniform contrasting gray matte. {STYLE}",
                    ),
                    (
                        "negative",
                        f"{exclude}, scenery, cast shadow, cropped, multiple objects, checkerboard, {L.R2_NEGATIVE_STYLE}",
                    ),
                ):
                    g[sampler[k][0]]["inputs"]["text"] = p
                yield row, seed, w, g


def inspect(path, row):
    result = L.r2_qc(path, row)
    with Image.open(path) as im:
        a = np.array(im.getchannel("A"))
    mask = a > 16
    near = row["asset_id"] == "F3_SOI_NEAR"
    edges = [mask[0], mask[-1], mask[:, 0], mask[:, -1]]
    touches = [
        k
        for k, e in zip(("top", "bottom", "left", "right"), edges, strict=True)
        if e.any()
    ]
    _, _, stats, _ = cv2.connectedComponentsWithStats((a > 127).astype("uint8"))
    areas = sorted(map(int, stats[1:, 4]), reverse=True)
    soft = float(((a > 16) & (a < 240)).sum() / max(1, int(mask.sum())))
    result.update(touches=touches, soft_fraction=round(soft, 4), components=len(areas))
    warnings = result["warnings"]
    if "right" in touches if near else touches:
        warnings.append("possible clipping")
    if not areas or areas[0] < a.size * 0.015:
        warnings.append("missing or small subject")
    if soft > 0.15:
        warnings.append("soft alpha / possible halo")
    if sum(areas[1:]) > a.size * 0.005:
        warnings.append("detached parts or residue")
    if mask.mean() > 0.85 or (near and mask[:, a.shape[1] // 2 :].mean() > 0.25):
        warnings.append("possible background")
    if near and (
        not areas
        or stats[1:, 3].max() < 0.7 * a.shape[0]
        or mask[:, : a.shape[1] // 2].any(axis=1).mean() < 0.75
    ):
        warnings.append("check pipe continuity")
    return result


def sheet(folder, records):
    w, h = 544, 374
    img = Image.new("RGB", (3 * w, 6 * h + 40), "#152232")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=18)
    for col, v in enumerate(COLS):
        draw.text((col * w + 12, 9), L.r2_col_meta(v)[1], font=font)
    y, x = np.indices((h - 42, w - 12))
    tile = Image.fromarray(
        (165 + 64 * ((x // 16 + y // 16) % 2)).astype("uint8")
    ).convert("RGB")
    for rec in records:
        i = rec["index"]
        left, top = i % 3 * w + 6, i // 3 * h + 40
        state = "INVALID" if rec["errors"] else "CHECK" if rec["warnings"] else ""
        draw.text((left, top), f"{rec['asset']}   {rec['seed']}   {state}", font=font)
        cell = tile.copy()
        with Image.open(folder / rec["file"]) as im:
            im.thumbnail(tile.size)
            cell.paste(
                im, ((cell.width - im.width) // 2, (cell.height - im.height) // 2), im
            )
        img.paste(cell, (left, top + 30))
    img.save(folder / "contact.jpg", quality=92, subsampling=0)


def export(folder, records, cost):
    save(folder / "cost.json", cost)
    sheet(folder, records)
    for size in (None, 960, 512):
        summary = {
            "planned": 18,
            "completed": len(records),
            "invalid": sum(bool(r["errors"]) for r in records),
            "zip_max_side": size,
            "visual_review": SUBJECTS,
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
                        z.writestr(file, assets.png(im))
        if buf.tell() < 30_000_000:
            atomic(folder / "props.zip", buf.getvalue())
            return
    raise ValueError("ZIP exceeds cap")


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


def run(folder, jobs, hourly, budget, minutes):
    require(
        all(math.isfinite(n) and n > 0 for n in (hourly, budget, minutes)),
        "Invalid limits",
    )
    folder.mkdir(parents=True, exist_ok=True)
    records = []
    pending = []
    hits = 0
    for i, (row, seed, w, g) in enumerate(jobs):
        file = f"{row['asset_id']}_{seed}_{L.r2_col_meta(w)[0]}.png"
        path = folder / file
        meta = path.with_suffix(".json")
        key = digest(
            [
                g,
                row["width"],
                row["height"],
                WEIGHTS["biref"]["sha256"],
                WEIGHTS["sdxl"]["sha256"],
            ]
        )
        cached = (
            path.exists()
            and meta.exists()
            and json.loads(meta.read_text()) == [key, sha(path)]
        )
        hits += int(cached)
        pending.append((cached, path, meta, key, g, row))
        records.append(
            {
                "index": i,
                "asset": row["asset_id"],
                "seed": seed,
                "weight": w,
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
    try:
        if hits < len(jobs):
            signal.setitimer(signal.ITIMER_REAL, limit)
            with comfy():
                for cached, path, meta, key, g, row in pending:
                    if cached:
                        continue
                    raw = L.render(g)
                    with Image.open(io.BytesIO(raw)) as im:
                        atomic(path, assets.png(assets.finish(im, row)))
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
        for rec, (_, path, meta, key, _, row) in zip(records, pending, strict=True):
            if (
                path.exists()
                and meta.exists()
                and json.loads(meta.read_text()) == [key, sha(path)]
            ):
                rec.update(inspect(path, row))
                done.append(rec)
        cost = {
            "hourly_usd": hourly,
            "budget_usd": budget,
            "limit_seconds": limit,
            "session_seconds": elapsed,
            "estimated_session_usd": elapsed * hourly / 3600,
            "cache_hits": hits,
            "generated": len(done) - hits,
            "stopped_reason": reason,
        }
        previous = folder / "cost.json"
        prior = json.loads(previous.read_text()) if previous.exists() else {}
        cost["estimated_total_usd"] = (
            prior.get("estimated_total_usd", 0) + cost["estimated_session_usd"]
        )
        export(folder, done, cost)
        print(folder / "props.zip", cost)
    return reason is None and len(done) == 18


def main():
    L.main("check")
    for model in ("sdxl", "biref"):
        require(sha(weight(model)) == WEIGHTS[model]["sha256"], model + " mismatch")
    checksum = sha(L.FINAL)
    require(
        checksum == (L.BASE / "complete.sha").read_text().strip(), "Unverified adapter"
    )
    name = f"f3signal-{checksum[:16]}.safetensors"
    atomic(COMFY / "models/loras" / name, L.FINAL.read_bytes())
    jobs = list(plan(name))
    require(len(jobs) == 18, "Expected 18 jobs")
    folder = L.BASE / ("benchmark-props-" + digest([checksum, jobs])[:16])
    if not run(
        folder,
        jobs,
        float(os.environ["F3_HOURLY"]),
        float(os.environ["F3_BUDGET"]),
        float(os.getenv("F3_MINUTES", "30")),
    ):
        raise SystemExit(2)


if __name__ == "__main__":
    with lock(L.BASE):
        main()
