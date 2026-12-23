"""F3 Asset Factory Production Batch runner (Background Preset R4 + Reviewer/Watchdog compatible)."""

import argparse
import csv
import io
import json
import math
import os
import re
import signal
import socket
import sqlite3
import subprocess
import time
import uuid
import zipfile
from collections import Counter
from contextlib import closing, contextmanager
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

import color_benchmark as cb
import lora as L
from common import COMFY, HOME, LOCK, ROOT, WEIGHTS, atomic, digest, lock, require, save, sha, weight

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
FIELDS_WITH_COLOR = FIELDS + ["color_preset"]
SIZES = {"SKY": (2400, 1920), "FAR": (1600, 1920), "NEAR": (1600, 1920), "MID": (1600, 1920)}
DEFAULT_CSV = ROOT / "creative/environments/f3_reference/batch_01.csv"
ZIP_MAX_BYTES = 30 * 1024 * 1024


def _png_bytes(im):
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def _jpeg_bytes(im, max_dim=1600, quality=86):
    rgb = im.convert("RGB")
    rgb.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    rgb.save(buf, format="JPEG", quality=quality, optimize=True)
    return buf.getvalue()


def _existing_library_ids():
    lib = ROOT / "creative/environments/handoff"
    ids = set()
    idx = lib / "HANDOFF_INDEX.json"
    if idx.is_file():
        for s in json.loads(idx.read_text(encoding="utf-8-sig"))["scenes"]:
            ids.add(s["id"].lower())
    pm = lib / "props_library/manifest.json"
    if pm.is_file():
        for p in json.loads(pm.read_text(encoding="utf-8-sig"))["props"]:
            ids.add(Path(p["file"]).stem.lower())
    return ids


def prod_seed(asset_id, slot):
    return int(digest([asset_id, "prod_r4", int(slot)])[:12], 16)


def plan_batch(
    csv_path,
    lora_name,
    lora_sha,
    categories=("FAR",),
    seeds=3,
    color_presets_path=cb.DEFAULT_COLOR_PRESETS,
):
    """Validate CSV schema & references, then build deterministic Preset R4 (or Color Preset) jobs."""
    csv_path = Path(csv_path)
    if not csv_path.is_absolute():
        csv_path = (ROOT / csv_path).resolve()
    require(csv_path.is_file(), "Missing input CSV: " + str(csv_path))
    require(1 <= int(seeds) <= 8, "seeds must be between 1 and 8")
    cats = tuple(c.strip().upper() for c in categories if c.strip())
    require(cats and set(cats) <= {"FAR", "MID", "NEAR", "SKY", "PROPS", "FX"}, f"Invalid categories: {cats}")

    base = csv_path.parent
    preset = json.loads((base / "preset.json").read_text(encoding="utf-8-sig")) if (base / "preset.json").is_file() else {}

    def read_csv_table(name):
        p = base / name
        if not p.is_file():
            return []
        with p.open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    holdouts = {r["sha256"] for r in read_csv_table("lora.csv") if r.get("split") == "holdout"}
    refs_map = {r["path"]: r for r in read_csv_table("references.csv")}
    existing_ids = _existing_library_ids()

    with csv_path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        require(
            reader.fieldnames in (FIELDS, FIELDS_WITH_COLOR),
            f"Invalid CSV header: {reader.fieldnames}",
        )
        has_color = reader.fieldnames == FIELDS_WITH_COLOR
        raw_rows = list(reader)
    require(0 < len(raw_rows) <= 100, f"Expected 1..100 rows in CSV, got {len(raw_rows)}")

    color_presets_map = {}
    color_presets_sha = None
    if has_color:
        _, color_presets_map, color_presets_sha = cb.load_color_presets(color_presets_path)

    seen_ids = set()
    seen_sigs = set()
    jobs = []
    paused_categories = Counter()
    active_assets = []

    for row in raw_rows:
        require(
            None not in row and all(v and v.strip() == v for v in row.values()),
            "Malformed CSV row: " + str(row),
        )
        aid = row["asset_id"]
        require(
            re.fullmatch(r"[A-Za-z0-9_-]{1,80}", aid)
            and aid.lower() not in existing_ids
            and aid.lower() not in seen_ids,
            "Duplicate or invalid asset_id: " + aid,
        )
        seen_ids.add(aid.lower())

        cat = row["category"]
        require(cat in {"FAR", "MID", "NEAR", "SKY", "PROPS", "FX"}, "Unknown category: " + cat)
        for k in ("width", "height", "variants"):
            row[k] = int(row[k])
        w, h = row["width"], row["height"]
        require(
            32 <= min(w, h) <= max(w, h) <= 4096
            and SIZES.get(cat, (w, h)) == (w, h)
            and 1 <= row["variants"] <= 8,
            f"Invalid dimensions or variants for {aid}",
        )

        color_name = None
        if has_color:
            color_name = row["color_preset"].strip().upper()
            require(
                color_name in color_presets_map,
                f"Unknown color_preset '{color_name}' for {aid}; expected one of {sorted(color_presets_map)}",
            )
            row["color_preset"] = color_name

        ref_rel = row["reference"]
        ref_p = Path(ref_rel)
        require(not ref_p.is_absolute() and ".." not in ref_p.parts, "Relative reference required: " + ref_rel)
        abs_ref = (ROOT / ref_p).resolve()
        require(abs_ref.is_relative_to(ROOT) and abs_ref.is_file(), "Missing reference file: " + ref_rel)
        ref_sha = sha(abs_ref)
        require(ref_sha not in holdouts, "Holdout reference forbidden: " + ref_rel)
        if refs_map:
            require(
                ref_rel in refs_map
                and refs_map[ref_rel]["clearance"] != "NO_INPUT"
                and refs_map[ref_rel]["sha256"] == ref_sha,
                "Reference not cleared or hash mismatch in references.csv: " + ref_rel,
            )

        sig_parts = [cat, row["camera"].casefold(), row["description"].casefold(), ref_sha]
        if color_name is not None:
            sig_parts.append(color_name)
        sig = digest(sig_parts)
        require(sig not in seen_sigs, "Duplicate brief signature: " + aid)
        seen_sigs.add(sig)

        if cat not in cats:
            paused_categories[cat] += 1
            continue

        active_assets.append(row)
        sources = {
            "reference": {
                "path": ref_rel,
                "sha256": ref_sha,
                "name": f"f3_reference_{ref_sha}.png",
                "rights": {
                    "source": ref_rel,
                    "sha256": ref_sha,
                    "license": refs_map.get(ref_rel, {}).get("clearance", "INTERNAL_STYLE_ONLY"),
                    "allowed": True,
                },
            }
        }
        for slot in range(1, int(seeds) + 1):
            seed = prod_seed(aid, slot)
            if color_name is not None:
                cpreset = color_presets_map[color_name]
                pos_text, neg_text, clean_subj = cb.compose_color_prompts(row, preset, cpreset)
                g = L.graph_r2(
                    row,
                    preset,
                    seed,
                    lora_name=lora_name,
                    lora_weight=L.R3_LORA_WEIGHT,
                    layout=None,
                    style_prompt=cb.COLOR_NEUTRAL_STYLE,
                    controlnet_strength=None,
                )
                clips = [n for n in g.values() if n["class_type"] == "CLIPTextEncode"]
                clips[0]["inputs"]["text"] = pos_text
                clips[1]["inputs"]["text"] = neg_text
                spec = {
                    "row": dict(row),
                    "sources": sources,
                    "method": "sdxl_r4",
                    "variant": slot - 1,
                    "version": 1,
                    "seed": seed,
                    "seed_slot": slot,
                    "lora_name": lora_name,
                    "lora_sha256": lora_sha,
                    "lora_weight": L.R3_LORA_WEIGHT,
                    "color_preset": color_name,
                    "color_presets_sha256": color_presets_sha,
                    "color_palette": cpreset["palette"],
                    "clean_subject": clean_subj,
                    "graph": g,
                    "models": LOCK,
                    "workflow": "F3-R4-COLOR-PROD",
                }
            else:
                # Locked Background Preset R4: SDXL + f3signal LoRA 0.8 + R3 Positive Style + CN OFF + IP OFF
                g = L.graph_r2(
                    row,
                    preset,
                    seed,
                    lora_name=lora_name,
                    lora_weight=L.R3_LORA_WEIGHT,
                    layout=None,
                    style_prompt=L.R3_POSITIVE_STYLE,
                    controlnet_strength=None,
                )
                spec = {
                    "row": dict(row),
                    "sources": sources,
                    "method": "sdxl_r4",
                    "variant": slot - 1,
                    "version": 1,
                    "seed": seed,
                    "seed_slot": slot,
                    "lora_name": lora_name,
                    "lora_sha256": lora_sha,
                    "lora_weight": L.R3_LORA_WEIGHT,
                    "graph": g,
                    "models": LOCK,
                    "workflow": "F3-R4-PROD",
                }
            jobs.append(dict(spec, key=digest(spec)))

    require(jobs, f"No jobs matched categories {cats}")
    return jobs, active_assets, dict(paused_categories)


def connect_db(root):
    root.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(root / "queue.sqlite")
    db.row_factory = sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS jobs(
      key TEXT PRIMARY KEY, spec TEXT NOT NULL, state TEXT DEFAULT 'queued',
      attempts INTEGER DEFAULT 0, ticket TEXT, hash TEXT, checks TEXT,
      choice TEXT DEFAULT 'Generated', minutes REAL DEFAULT 0, leakage TEXT DEFAULT '', parent TEXT);
    CREATE TABLE IF NOT EXISTS attempts(
      ticket TEXT PRIMARY KEY,key TEXT,start REAL,seconds REAL,rate REAL,
      vram_mib INTEGER,ram_mib INTEGER,error TEXT);
    CREATE TABLE IF NOT EXISTS history(key TEXT,previous TEXT,child TEXT);
    CREATE TABLE IF NOT EXISTS config(name TEXT PRIMARY KEY,value TEXT);
    """)
    return db


def enqueue_batch(db, jobs):
    signature = digest(["prod_r4", [j["key"] for j in jobs]])
    with db:
        db.execute("insert or ignore into config values('signature',?)", (signature,))
        require(
            db.execute("select value from config where name='signature'").fetchone()[0] == signature,
            "Different manifest for existing --batch: choose a new --batch name",
        )
        db.execute("insert or ignore into config values('smoke','0')")
        db.executemany(
            "insert or ignore into jobs(key,spec) values(?,?)",
            [(j["key"], json.dumps(j)) for j in jobs],
        )


def _records(db):
    data = []
    for r in db.execute("select * from jobs order by rowid"):
        j = json.loads(r["spec"])
        rec = {
            "key": r["key"],
            "asset_id": j["row"]["asset_id"],
            "method": j["method"],
            "version": j["version"],
            "variant": j["variant"],
            "description": j["row"]["description"],
            "seed": j["seed"],
            "sha256": r["hash"],
            "state": r["state"],
            "choice": r["choice"],
            "minutes": r["minutes"],
            "leakage": r["leakage"],
            "qc": json.loads(r["checks"] or "{}"),
        }
        if j.get("color_preset"):
            rec["color_preset"] = j["color_preset"]
        data.append(rec)
    return data


def _write_proofs(img_bytes, ref_rel, dest_dir):
    with Image.open(io.BytesIO(img_bytes)) as src:
        layer = src.convert("RGBA")
        if layer.height == 1920 and layer.width >= 1080:
            left = (layer.width - 1080) // 2
            layer = layer.crop((left, 0, left + 1080, 1920))
        else:
            layer.thumbnail((1080, 1920))
        for name, color in (("black", "black"), ("white", "white"), ("alpha", (0, 0, 0, 0))):
            bg = Image.new("RGBA", (1080, 1920), color)
            bg.alpha_composite(layer, ((1080 - layer.width) // 2, (1920 - layer.height) // 2))
            atomic(dest_dir / f"{name}.png", _png_bytes(bg))
    ref_p = ROOT / ref_rel
    if ref_p.is_file():
        with Image.open(ref_p) as ref:
            r = ref.convert("RGB")
            r.thumbnail((512, 512))
            atomic(dest_dir / "reference.png", _png_bytes(r))


def build_contact_sheets(db, root):
    """Build per-asset contact sheets (1xN seeds) and a master contact.png for watchdog/reviewer."""
    items = _records(db)
    by_asset = {}
    for it in items:
        by_asset.setdefault(it["asset_id"], []).append(it)

    sheets_dir = root / "contact_sheets"
    sheets_dir.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default(size=18)
    per_asset_paths = []

    for aid, group in by_asset.items():
        cols = len(group)
        cw, ch, hh = 360, 440, 46
        canvas = Image.new("RGB", (cols * cw, hh + ch), "#181d26")
        draw = ImageDraw.Draw(canvas)
        cp = group[0].get("color_preset")
        hdr = f"{aid}  |  Color: {cp} (LoRA 0.8, CN OFF)" if cp else f"{aid}  |  Preset R4 (LoRA 0.8, CN OFF, IP OFF)"
        draw.text((12, 12), hdr, fill="#ffae4a", font=font)
        for idx, it in enumerate(group):
            x = idx * cw
            status = (
                "PENDING"
                if it["state"] not in ("done", "invalid")
                else "FAIL"
                if it["qc"].get("errors")
                else "WARN"
                if it["qc"].get("warnings")
                else "OK"
            )
            col = "#7df4da" if status == "OK" else "#ffae4a" if status == "WARN" else "#f15635"
            draw.text((x + 10, hh + 6), f"S{it['variant'] + 1} | {it['seed']} | {status}", fill=col, font=font)
            img_p = root / it["choice"] / it["key"] / "image.png"
            if img_p.is_file():
                with Image.open(img_p) as im:
                    thumb = ImageOps.contain(im.convert("RGB"), (cw - 20, ch - 44))
                    canvas.paste(thumb, (x + (cw - thumb.width) // 2, hh + 34 + (ch - 44 - thumb.height) // 2))
        out_p = sheets_dir / f"{aid}.jpg"
        atomic(out_p, _jpeg_bytes(canvas, max_dim=1600, quality=88))
        per_asset_paths.append(out_p)

    # Master overview contact.png (required by complete.json & watchdog.py)
    done_rows = [it for it in items if it["state"] in ("done", "invalid")]
    grid_cols = 6
    grid_rows = max(1, math.ceil(max(1, len(done_rows)) / grid_cols))
    tw, th = 220, 270
    master = Image.new("RGB", (grid_cols * tw, grid_rows * th), "#181d26")
    mdraw = ImageDraw.Draw(master)
    small = ImageFont.load_default(size=12)
    for idx, it in enumerate(done_rows):
        x, y = (idx % grid_cols) * tw, (idx // grid_cols) * th
        img_p = root / it["choice"] / it["key"] / "image.png"
        if img_p.is_file():
            with Image.open(img_p) as im:
                thumb = ImageOps.contain(im.convert("RGB"), (tw - 12, th - 32))
                master.paste(thumb, (x + (tw - thumb.width) // 2, y + 6))
        mdraw.text((x + 6, y + th - 22), f"{it['asset_id'][:18]} S{it['variant'] + 1}", fill="white", font=small)
    atomic(root / "contact.png", _png_bytes(master))
    return per_asset_paths


def export_batch(db, root, batch_name, lora_sha, cost_meta, paused_categories):
    items = _records(db)
    save(root / "decisions.json", items)

    attempts = [dict(x) for x in db.execute("select * from attempts")]
    total_cost = sum((x["seconds"] or 0) * x["rate"] / 3600 for x in attempts)
    approved = [x for x in items if x["choice"] == "Approved" and x["state"] == "done"]
    completed = sum(1 for x in items if x["state"] == "done")
    invalid = sum(1 for x in items if x["state"] == "invalid")
    passed = sum(1 for x in items if x["state"] == "done" and not x["qc"].get("warnings"))
    warned = sum(1 for x in items if x["state"] == "done" and x["qc"].get("warnings"))

    cost_obj = {
        "benchmark": "production-batch",
        "batch": batch_name,
        "lora_sha256": lora_sha,
        "lora_weight": L.R3_LORA_WEIGHT,
        "attempts": attempts,
        "estimated_cost": round(total_cost, 6),
        "approved": len(approved),
        "initial_count": len(items),
        "completed": completed,
        "invalid": invalid,
        "unsettled": sum(x["seconds"] is None for x in attempts),
        "paused_categories": paused_categories,
        **cost_meta,
    }
    save(root / "cost.json", cost_obj)

    qc_summary = {
        "benchmark": "production-batch",
        "batch": batch_name,
        "lora_sha256": lora_sha,
        "lora_weight": L.R3_LORA_WEIGHT,
        "planned": len(items),
        "completed": completed,
        "passed": passed,
        "warned": warned,
        "failed": invalid,
        "paused_categories": paused_categories,
        "stopped_reason": cost_meta.get("stopped_reason"),
        "items": items,
    }
    save(root / "qc_summary.json", qc_summary)

    # Maintain Approved/registry.json for Reviewer + Watchdog
    registry = []
    for x in approved:
        rec_p = root / "Approved" / x["key"] / "record.json"
        if rec_p.is_file():
            record = json.loads(rec_p.read_text(encoding="utf-8"))
            registry.append(
                dict(
                    **x,
                    provenance=record["job"]["sources"],
                    models=record["job"]["models"],
                    mock=record.get("mock", False),
                )
            )
    save(root / "Approved" / "registry.json", registry)

    per_asset_paths = build_contact_sheets(db, root)

    # Watchdog complete.json marker
    marker_files = ("cost.json", "decisions.json", "contact.png", "Approved/registry.json")
    if all((root / f).is_file() for f in marker_files):
        save(root / "complete.json", {f: sha(root / f) for f in marker_files})

    # Overview Audit ZIP <= 30MB (full PNGs stay on VM; ZIP ships per-asset contact sheets + overview + JSONs)
    zip_path = root / f"{batch_name}_overview.zip"
    for max_dim, qual in ((1600, 86), (1200, 80), (900, 72)):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
            for fname in ("cost.json", "qc_summary.json", "decisions.json"):
                z.write(root / fname, fname)
            with Image.open(root / "contact.png") as master_im:
                z.writestr("contact_overview.jpg", _jpeg_bytes(master_im, max_dim=max_dim, quality=qual))
            for sp in per_asset_paths:
                with Image.open(sp) as sim:
                    z.writestr(f"contact_sheets/{sp.name}", _jpeg_bytes(sim, max_dim=max_dim, quality=qual))
        if buf.tell() < ZIP_MAX_BYTES:
            atomic(zip_path, buf.getvalue())
            cost_obj["overview_zip_bytes"] = buf.tell()
            save(root / "cost.json", cost_obj)
            # Re-seal complete.json after updating cost.json
            save(root / "complete.json", {f: sha(root / f) for f in marker_files})
            return zip_path, cost_obj, qc_summary
    raise ValueError("Overview ZIP exceeds 30MB cap")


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


def run_batch(
    root,
    batch_name,
    jobs,
    lora_sha,
    paused_categories,
    hourly,
    budget,
    minutes,
):
    require(
        all(math.isfinite(n) and n > 0 for n in (hourly, budget, minutes)),
        "Specify positive hourly rate, budget, and minutes",
    )
    db = connect_db(root)
    try:
        enqueue_batch(db, jobs)
        rows = list(db.execute("select * from jobs order by rowid"))

        # Check cache hits
        pending = []
        cache_hits = 0
        for rec in rows:
            img_p = root / rec["choice"] / rec["key"] / "image.png"
            if rec["state"] == "done" and img_p.is_file() and sha(img_p) == rec["hash"]:
                cache_hits += 1
                continue
            pending.append(rec)

        start = time.monotonic()
        limit = min(60.0 * minutes, 3600.0 * budget / hourly)
        reason = None
        generated = 0

        def stop(*_):
            raise Limit()

        old = signal.signal(signal.SIGALRM, stop)
        try:
            if pending:
                signal.setitimer(signal.ITIMER_REAL, limit)
                with comfy():
                    for rec in pending:
                        job = json.loads(rec["spec"])
                        key = rec["key"]
                        ticket = uuid.uuid4().hex
                        t0 = time.monotonic()
                        with db:
                            db.execute(
                                "insert into attempts(ticket,key,start,seconds,rate,vram_mib,ram_mib,error) "
                                "values(?,?,?,NULL,?,0,0,'')",
                                (ticket, key, time.time(), hourly),
                            )
                        err_msg = ""
                        try:
                            raw = L.render(job["graph"])
                            finished = L.r2_finish(raw, job["row"])
                            dest = root / rec["choice"] / key
                            dest.mkdir(parents=True, exist_ok=True)
                            img_path = dest / "image.png"
                            atomic(img_path, finished)
                            save(dest / "workflow.json", job["graph"])
                            color_report = None
                            if job.get("color_preset"):
                                qc_res, color_report = cb.technical_qc_and_color_report(
                                    img_path, job["row"], {"palette": job["color_palette"]}
                                )
                            else:
                                qc_res = L.r2_qc(img_path, job["row"])
                            img_sha = sha(img_path)
                            state = "invalid" if qc_res.get("errors") else "done"
                            rec_payload = {
                                "job": job,
                                "qc": qc_res,
                                "sha256": img_sha,
                                "mock": False,
                            }
                            if color_report is not None:
                                rec_payload["color_report"] = color_report
                            save(dest / "record.json", rec_payload)
                            _write_proofs(finished, job["row"]["reference"], dest)
                            with db:
                                db.execute(
                                    "update jobs set state=?,attempts=attempts+1,ticket=?,hash=?,checks=? where key=?",
                                    (state, ticket, img_sha, json.dumps(qc_res), key),
                                )
                            generated += 1
                        except BaseException as exc:
                            err_msg = type(exc).__name__ + ": " + str(exc)
                            raise
                        finally:
                            sec = round(time.monotonic() - t0, 3)
                            with db:
                                db.execute(
                                    "update attempts set seconds=?,error=? where ticket=?",
                                    (sec, err_msg, ticket),
                                )
                    signal.setitimer(signal.ITIMER_REAL, 0)
        except Limit:
            reason = "budget/time cap"
        except BaseException:
            reason = "interrupted or failed"
            raise
        finally:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, old)
            elapsed = round(time.monotonic() - start, 3)
            cost_meta = {
                "hourly_usd": hourly,
                "budget_usd": budget,
                "limit_seconds": round(limit, 3),
                "session_seconds": elapsed,
                "estimated_session_usd": round(elapsed * hourly / 3600.0, 6),
                "cache_hits": cache_hits,
                "generated": generated,
                "stopped_reason": reason,
            }
            zip_path, cost_obj, qc_summary = export_batch(
                db, root, batch_name, lora_sha, cost_meta, paused_categories
            )
            print(zip_path, {k: v for k, v in cost_obj.items() if k != "attempts"})
        all_done = db.execute("select count(*) from jobs where state!='done'").fetchone()[0] == 0
        return reason is None and all_done
    finally:
        db.close()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=DEFAULT_CSV)
    p.add_argument("--batch", default=None)
    p.add_argument("--categories", default="FAR")
    p.add_argument("--seeds", type=int, default=3)
    p.add_argument("--color-presets", type=Path, default=cb.DEFAULT_COLOR_PRESETS)
    p.add_argument("--minutes", type=float, default=float(os.getenv("F3_MINUTES", "90")))
    p.add_argument("--hourly", type=float, default=None)
    p.add_argument("--budget", type=float, default=None)
    p.add_argument("--plan", action="store_true")
    args = p.parse_args(argv)

    batch_name = args.batch or args.input.stem
    require(re.fullmatch(r"[A-Za-z0-9_-]+", batch_name), "Invalid --batch name: " + batch_name)
    cats = tuple(c.strip().upper() for c in args.categories.split(",") if c.strip())

    if args.plan:
        jobs, active_assets, paused = plan_batch(
            args.input,
            "f3signal-plan.safetensors",
            "0" * 64,
            categories=cats,
            seeds=args.seeds,
            color_presets_path=args.color_presets,
        )
        colors = dict(Counter(a["color_preset"] for a in active_assets if a.get("color_preset")))
        print(
            f"PLAN OK: batch={batch_name} assets={len(active_assets)} seeds={args.seeds} "
            f"jobs={len(jobs)} categories={cats} paused={paused} colors={colors}"
        )
        return

    L.main("check")
    require(sha(weight("sdxl")) == WEIGHTS["sdxl"]["sha256"], "SDXL hash mismatch")
    require(L.FINAL.is_file(), "Missing trained f3signal.safetensors")
    checksum = sha(L.FINAL)
    require(checksum == (L.BASE / "complete.sha").read_text().strip(), "Unverified adapter")

    name = f"f3signal-{checksum[:16]}.safetensors"
    jobs, active_assets, paused = plan_batch(
        args.input,
        name,
        checksum,
        categories=cats,
        seeds=args.seeds,
        color_presets_path=args.color_presets,
    )
    print(
        f"QUEUE READY: batch={batch_name} assets={len(active_assets)} x {args.seeds} seeds = "
        f"{len(jobs)} jobs | paused={paused}"
    )

    hourly = args.hourly if args.hourly is not None else float(os.environ["F3_HOURLY"])
    budget = args.budget if args.budget is not None else float(os.environ["F3_BUDGET"])
    atomic(COMFY / "models/loras" / name, L.FINAL.read_bytes())

    root = HOME / "gpu" / batch_name
    with lock(HOME):
        ok = run_batch(
            root,
            batch_name,
            jobs,
            checksum,
            paused,
            hourly=hourly,
            budget=budget,
            minutes=args.minutes,
        )
    if not ok:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
