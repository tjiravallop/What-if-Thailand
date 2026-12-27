"""F3 Color Benchmark: 6 Color Presets x 3 Batch-01 scenes (18 images) with Style/Color separation."""

import argparse
import csv
import io
import json
import math
import os
import re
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

DEFAULT_BATCH_CSV = ROOT / "creative/environments/f3_reference/batch_01.csv"
DEFAULT_COLOR_PRESETS = ROOT / "creative/environments/f3_reference/color_presets.json"
DEFAULT_PRESET_JSON = ROOT / "creative/environments/f3_reference/preset.json"
TARGET_SCENES = (
    "B01_EP02_SOI_RAIN",
    "B01_EP02_TOWNHOUSE_ENTRY",
    "B01_SHD_OFFICE_LOBBY",
)
EXPECTED_PRESETS = ("NATURAL", "WARM", "VIBRANT", "DRAMA", "NIGHT", "THRILLER")
LORA_WEIGHT = 0.8
ZIP_MAX_BYTES = 30 * 1024 * 1024

# Style-only prompt: preserves TRUE F3 linework & cel shading WITHOUT hardcoded teal/amber/color terms.
COLOR_NEUTRAL_STYLE = (
    "f3signal, detailed Thai urban environment, "
    "stylized 2D graphic novel illustration, "
    "confident dark navy ink outlines, "
    "architectural details, believable proportions, "
    "layered environmental storytelling, "
    "rich midtone variation, "
    "crisp graphic shapes, controlled cel shading, "
    "cinematic depth, readable spatial composition, "
    "distinctive Thai architectural features, "
    "clean professional animation background"
)

# Regex patterns to strip hardcoded color/time/lighting clauses from Batch 01 subjects for this benchmark only.
_COLOR_LIGHT_CLAUSE_PATTERNS = (
    r"\b(?:warm|cool|muted|dark|golden)\s+(?:amber|teal|cyan|navy|blue|orange)[^,]*",
    r"\b(?:amber|teal)\b[^,]*",
    r"\b(?:at\s+dusk|at\s+night|at\s+evening|at\s+dawn|in\s+morning|at\s+late\s+afternoon)\b",
    r"\b(?:streetlamp|interior|architectural|porch|lobby)\s+(?:illumination|glow|lighting|shadow|shadows|lamps)[^,]*",
)


def strip_fixed_color_terms(text):
    """Remove hardcoded teal/amber/time/lighting clauses while keeping architectural subject & clean plate."""
    parts = []
    for raw in text.split(","):
        seg = raw.strip()
        for pat in _COLOR_LIGHT_CLAUSE_PATTERNS:
            seg = re.sub(pat, "", seg, flags=re.IGNORECASE)
        seg = re.sub(r"\band\s*$", "", seg, flags=re.IGNORECASE)
        seg = re.sub(r"^\s*and\b", "", seg, flags=re.IGNORECASE)
        seg = re.sub(r"\s{2,}", " ", seg).strip(" ,.-")
        if seg:
            parts.append(seg)
    return ", ".join(parts)


def load_color_presets(path):
    """Load and validate color_presets.json from 02 (supports wrapped {order,presets} or flat dict)."""
    p = Path(path)
    if not p.is_absolute():
        p = (ROOT / p).resolve()
    require(p.is_file(), f"Missing color_presets.json: {p}")
    raw = json.loads(p.read_text(encoding="utf-8-sig"))
    if isinstance(raw, dict) and "presets" in raw and isinstance(raw["presets"], dict):
        presets_map = raw["presets"]
        order = list(raw.get("order") or presets_map.keys())
    else:
        presets_map = raw
        order = list(presets_map.keys())
    require(len(order) == 6, f"Expected 6 color presets, got {len(order)}: {order}")
    validated = {}
    for name in order:
        item = presets_map.get(name)
        require(isinstance(item, dict), f"Missing preset definition: {name}")
        for k in ("positive", "negative", "lighting"):
            require(isinstance(item.get(k), str) and item[k].strip(), f"Preset {name} missing {k}")
        pal = item.get("palette")
        require(isinstance(pal, dict) and len(pal) >= 1, f"Preset {name} missing palette dict")
        for ck, hv in pal.items():
            require(
                isinstance(hv, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", hv),
                f"Invalid HEX color {name}.{ck}={hv}",
            )
        validated[name] = item
    return order, validated, sha(p)


def load_target_scenes(csv_path=DEFAULT_BATCH_CSV):
    p = Path(csv_path)
    if not p.is_absolute():
        p = (ROOT / p).resolve()
    require(p.is_file(), "Missing Batch 01 CSV: " + str(p))
    with p.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    by_id = {}
    for r in rows:
        for k in ("width", "height", "variants"):
            r[k] = int(r[k])
        by_id[r["asset_id"]] = r
    selected = []
    for aid in TARGET_SCENES:
        require(aid in by_id, f"Missing scene {aid} in {p}")
        selected.append(by_id[aid])
    return selected


def color_seed(asset_id):
    return int(digest([asset_id, "color_bench_v1"])[:12], 16)


def compose_color_prompts(row, base_preset, color_preset):
    cat, aid = row["category"], row["asset_id"]
    layer = base_preset.get("layers", {}).get(cat, "Empty clean background plate")
    clean_subject = strip_fixed_color_terms(row["description"])
    positive = ". ".join(
        (
            clean_subject,
            row["camera"],
            layer,
            COLOR_NEUTRAL_STYLE,
            color_preset["positive"],
            color_preset["lighting"],
        )
    )

    def _txt(v):
        return ", ".join(v) if isinstance(v, list) else (v or "")

    raw_neg = [
        L.R2_NEGATIVE_STYLE,
        color_preset["negative"],
        _txt(base_preset.get("negative", "")),
        _txt(base_preset.get("negative_by_category", {}).get(cat, "")),
        _txt(base_preset.get("negative_by_asset", {}).get(aid, "")),
    ]
    seen = set()
    terms = []
    for part in raw_neg:
        for tok in part.split(","):
            clean = tok.strip()
            key = clean.casefold()
            if clean and key not in seen:
                seen.add(key)
                terms.append(clean)
    return positive, ", ".join(terms), clean_subject


def plan_color(lora_name, lora_sha, presets_path=DEFAULT_COLOR_PRESETS, csv_path=DEFAULT_BATCH_CSV):
    order, presets_map, presets_sha = load_color_presets(presets_path)
    scenes = load_target_scenes(csv_path)
    base_preset = (
        json.loads(DEFAULT_PRESET_JSON.read_text(encoding="utf-8-sig"))
        if DEFAULT_PRESET_JSON.is_file()
        else {}
    )
    jobs = []
    for row in scenes:
        aid = row["asset_id"]
        seed = color_seed(aid)
        for preset_name in order:
            cpreset = presets_map[preset_name]
            pos_text, neg_text, clean_subj = compose_color_prompts(row, base_preset, cpreset)
            # Reuse L.graph_r2 (SDXL + LoRA 0.8 + CN OFF + IP OFF + R4 sampling), then inject separated prompts.
            g = L.graph_r2(
                row,
                base_preset,
                seed,
                lora_name=lora_name,
                lora_weight=LORA_WEIGHT,
                layout=None,
                style_prompt=COLOR_NEUTRAL_STYLE,
                controlnet_strength=None,
            )
            clips = [n for n in g.values() if n["class_type"] == "CLIPTextEncode"]
            clips[0]["inputs"]["text"] = pos_text
            clips[1]["inputs"]["text"] = neg_text
            jobs.append(
                {
                    "row": dict(row),
                    "asset_id": aid,
                    "preset_name": preset_name,
                    "color_preset": cpreset,
                    "clean_subject": clean_subj,
                    "seed": seed,
                    "lora_weight": LORA_WEIGHT,
                    "graph": g,
                    "cache_key": digest(
                        [g, row["width"], row["height"], lora_sha, presets_sha, preset_name]
                    ),
                }
            )
    require(len(jobs) == 18, f"Expected 6x3=18 jobs, got {len(jobs)}")
    return jobs, scenes, order, presets_map, presets_sha


def technical_qc_and_color_report(img_path, row, color_preset):
    """Technical QC only (never blocks on legacy teal/amber palette distance); reports color metrics separately."""
    errors, warnings = [], []
    qc = {"errors": errors, "warnings": warnings}
    color_report = {
        "preset_palette": color_preset["palette"],
        "non_blocking": True,
    }
    with Image.open(img_path) as im:
        im.load()
        if im.format != "PNG" or im.size != (int(row["width"]), int(row["height"])):
            errors.append("format/size")
        rgba = np.asarray(im.convert("RGBA"))
        mask = rgba[:, :, 3] > 16
        coverage = float(mask.mean())
        qc["coverage"] = coverage
        if coverage < 1.0:
            errors.append("opacity")
        visible = rgba[mask, :3]
        if not len(visible) or np.max(visible.std(axis=0)) < 1:
            errors.append("blank")
        else:
            mean_rgb = [round(float(v), 1) for v in visible.mean(axis=0)]
            color_report["mean_rgb"] = mean_rgb
            color_report["mean_hex"] = "#{:02X}{:02X}{:02X}".format(
                int(round(mean_rgb[0])), int(round(mean_rgb[1])), int(round(mean_rgb[2]))
            )
            ref_p = ROOT / row["reference"]
            if ref_p.is_file():
                with Image.open(ref_p) as ref:
                    dist = float(
                        np.linalg.norm(
                            visible.mean(axis=0) - np.array(ref.convert("RGB")).mean(axis=(0, 1))
                        )
                    )
                color_report["legacy_ref_color_distance"] = round(dist, 2)
        gray = np.asarray(im.convert("L"), dtype=np.float32)
        lap = (
            -4 * gray[1:-1, 1:-1]
            + gray[:-2, 1:-1]
            + gray[2:, 1:-1]
            + gray[1:-1, :-2]
            + gray[1:-1, 2:]
        )
        qc["sharpness"] = round(float(lap.var()), 2)
        if qc["sharpness"] < 12:
            warnings.append("soft")
    return qc, color_report


def build_contact_sheet_3x6(scenes, order, presets_map, records_by_key, out_path):
    cell_w, cell_h = 300, 360
    header_h, row_label_w = 68, 190
    cols = len(order)
    canvas = Image.new(
        "RGB", (row_label_w + cell_w * cols, header_h + cell_h * len(scenes)), "#181d26"
    )
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=16)
    small = ImageFont.load_default(size=13)
    draw.text((12, 22), "Scene / Seed", fill="#dce6f2", font=font)

    for c, pname in enumerate(order):
        x = row_label_w + c * cell_w
        draw.rectangle((x, 0, x + cell_w - 2, header_h - 2), fill="#232b38")
        draw.text((x + 10, 10), pname, fill="#ffae4a", font=font)
        # Palette swatch strip under preset name
        pal = list(presets_map[pname]["palette"].values())[:6]
        sw = max(20, (cell_w - 24) // max(1, len(pal)))
        for si, hx in enumerate(pal):
            draw.rectangle((x + 10 + si * sw, 36, x + 10 + (si + 1) * sw - 3, 56), fill=hx)

    for r_idx, row in enumerate(scenes):
        aid = row["asset_id"]
        y = header_h + r_idx * cell_h
        draw.rectangle((0, y, row_label_w - 2, y + cell_h - 2), fill="#1e2430")
        draw.text((10, y + 18), aid, fill="white", font=small)
        draw.text((10, y + 40), f"seed {color_seed(aid)}", fill="#7df4da", font=small)
        draw.text((10, y + 62), "LoRA 0.8 | CN OFF", fill="#9fb0c7", font=small)
        for c, pname in enumerate(order):
            x = row_label_w + c * cell_w
            draw.rectangle((x, y, x + cell_w - 2, y + cell_h - 2), fill="#202630")
            rec = records_by_key.get((aid, pname))
            if not rec:
                draw.text((x + 10, y + 10), f"{pname} [PENDING]", fill="#f15635", font=small)
                continue
            qc = rec["qc"]
            status = "FAIL" if qc.get("errors") else "WARN" if qc.get("warnings") else "OK"
            col = "#7df4da" if status == "OK" else "#ffae4a" if status == "WARN" else "#f15635"
            mhex = rec.get("color_report", {}).get("mean_hex", "")
            draw.text((x + 8, y + 6), f"{pname} | {status} {mhex}", fill=col, font=small)
            img_p = Path(rec["image_path"])
            if img_p.is_file():
                with Image.open(img_p) as im:
                    thumb = ImageOps.contain(im.convert("RGB"), (cell_w - 16, cell_h - 38))
                    canvas.paste(
                        thumb,
                        (x + (cell_w - thumb.width) // 2, y + 28 + (cell_h - 38 - thumb.height) // 2),
                    )
    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    atomic(out_path, buf.getvalue())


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


def run_color_benchmark(
    folder,
    jobs,
    scenes,
    order,
    presets_map,
    lora_name,
    lora_sha,
    presets_sha,
    hourly,
    budget,
    minutes,
):
    require(
        all(math.isfinite(n) and n > 0 for n in (hourly, budget, minutes)),
        "Specify positive hourly rate, budget, and minutes",
    )
    folder.mkdir(parents=True, exist_ok=True)
    cases_dir = folder / "cases"
    cases_dir.mkdir(exist_ok=True)

    records = []
    records_by_key = {}
    pending = []
    cache_hits = 0

    for j in jobs:
        aid, pname = j["asset_id"], j["preset_name"]
        cdir = cases_dir / f"{aid}__{pname}"
        img_p = cdir / "image.png"
        rec_p = cdir / "record.json"
        if img_p.is_file() and rec_p.is_file():
            existing = json.loads(rec_p.read_text(encoding="utf-8"))
            if (
                existing.get("cache_key") == j["cache_key"]
                and sha(img_p) == existing.get("image_sha256")
            ):
                rec = dict(existing, cached=True, image_path=str(img_p))
                records.append(rec)
                records_by_key[(aid, pname)] = rec
                cache_hits += 1
                continue
        pending.append(j)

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
                for j in pending:
                    aid, pname = j["asset_id"], j["preset_name"]
                    cdir = cases_dir / f"{aid}__{pname}"
                    cdir.mkdir(parents=True, exist_ok=True)
                    img_p = cdir / "image.png"
                    wf_p = cdir / "workflow.json"
                    rec_p = cdir / "record.json"
                    save(wf_p, j["graph"])
                    t0 = time.monotonic()
                    raw = L.render(j["graph"])
                    elapsed_item = round(time.monotonic() - t0, 3)
                    atomic(img_p, L.r2_finish(raw, j["row"]))
                    qc_res, color_rep = technical_qc_and_color_report(
                        img_p, j["row"], j["color_preset"]
                    )
                    rec = {
                        "asset_id": aid,
                        "preset": pname,
                        "seed": j["seed"],
                        "lora_weight": j["lora_weight"],
                        "strength_clip": 0.0,
                        "clean_subject": j["clean_subject"],
                        "cache_key": j["cache_key"],
                        "image_sha256": sha(img_p),
                        "elapsed_s": elapsed_item,
                        "cached": False,
                        "qc": qc_res,
                        "color_report": color_rep,
                    }
                    save(rec_p, rec)
                    rec_mem = dict(rec, image_path=str(img_p))
                    records.append(rec_mem)
                    records_by_key[(aid, pname)] = rec_mem
                    generated += 1
                signal.setitimer(signal.ITIMER_REAL, 0)
    except Limit:
        reason = "budget/time cap"
    except BaseException:
        reason = "interrupted or failed"
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)

        sheet_p = folder / "contact_sheet_3x6.png"
        build_contact_sheet_3x6(scenes, order, presets_map, records_by_key, sheet_p)

        elapsed = round(time.monotonic() - start, 3)
        session_usd = round(elapsed * hourly / 3600.0, 6)
        prior_cost_p = folder / "cost.json"
        prior = json.loads(prior_cost_p.read_text(encoding="utf-8")) if prior_cost_p.is_file() else {}
        cost_obj = {
            "benchmark": "color",
            "lora_name": lora_name,
            "lora_sha256": lora_sha,
            "color_presets_sha256": presets_sha,
            "lora_weight": LORA_WEIGHT,
            "hourly_usd": hourly,
            "budget_usd": budget,
            "limit_seconds": round(limit, 3),
            "session_seconds": elapsed,
            "estimated_session_usd": session_usd,
            "estimated_total_usd": round(prior.get("estimated_total_usd", 0.0) + session_usd, 6),
            "planned": len(jobs),
            "completed": len(records),
            "cache_hits": cache_hits,
            "generated": generated,
            "stopped_reason": reason,
        }
        save(folder / "cost.json", cost_obj)

        passed = sum(1 for r in records if not r["qc"].get("errors") and not r["qc"].get("warnings"))
        warned = sum(1 for r in records if not r["qc"].get("errors") and r["qc"].get("warnings"))
        failed = sum(1 for r in records if r["qc"].get("errors"))
        qc_summary = {
            "benchmark": "color",
            "lora_name": lora_name,
            "lora_sha256": lora_sha,
            "color_presets_sha256": presets_sha,
            "legacy_palette_qc_disabled": True,
            "planned": len(jobs),
            "completed": len(records),
            "passed": passed,
            "warned": warned,
            "failed": failed,
            "stopped_reason": reason,
            "color_reports": {
                f"{r['asset_id']}__{r['preset']}": r["color_report"] for r in records
            },
            "items": [{k: v for k, v in r.items() if k != "image_path"} for r in records],
        }
        save(folder / "qc_summary.json", qc_summary)

        zip_p = folder / f"f3_color_benchmark_{lora_sha[:8]}.zip"
        for max_dim, qual in ((960, 84), (720, 76)):
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr(
                    "contact_sheet_3x6.jpg",
                    L.r3_preview_jpeg(sheet_p, max_dim=2048, quality=88),
                )
                z.write(folder / "cost.json", "cost.json")
                z.write(folder / "qc_summary.json", "qc_summary.json")
                for r in records:
                    rel = f"{r['asset_id']}__{r['preset']}"
                    cdir = cases_dir / rel
                    img_src = Path(r["image_path"])
                    if img_src.is_file():
                        z.writestr(
                            f"cases/{rel}/preview.jpg",
                            L.r3_preview_jpeg(img_src, max_dim=max_dim, quality=qual),
                        )
                    for fn in ("workflow.json", "record.json"):
                        fp = cdir / fn
                        if fp.is_file():
                            z.write(fp, f"cases/{rel}/{fn}")
            if buf.tell() < ZIP_MAX_BYTES:
                atomic(zip_p, buf.getvalue())
                cost_obj["audit_zip_bytes"] = buf.tell()
                save(folder / "cost.json", cost_obj)
                break
        else:
            raise ValueError("Color benchmark ZIP exceeds 30MB cap")

        print(sheet_p)
        print(zip_p)
    return reason is None and len(records) == len(jobs)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--presets", type=Path, default=DEFAULT_COLOR_PRESETS)
    p.add_argument("--input", type=Path, default=DEFAULT_BATCH_CSV)
    p.add_argument("--minutes", type=float, default=float(os.getenv("F3_MINUTES", "45")))
    p.add_argument("--hourly", type=float, default=None)
    p.add_argument("--budget", type=float, default=None)
    p.add_argument("--plan", action="store_true")
    args = p.parse_args(argv)

    if args.plan:
        jobs, scenes, order, _, _ = plan_color(
            "f3signal-plan.safetensors", "0" * 64, presets_path=args.presets, csv_path=args.input
        )
        print(f"COLOR PLAN OK: scenes={len(scenes)} x presets={len(order)} = {len(jobs)} jobs")
        return

    L.main("check")
    require(sha(weight("sdxl")) == WEIGHTS["sdxl"]["sha256"], "SDXL hash mismatch")
    require(L.FINAL.is_file(), "Missing trained f3signal.safetensors")
    checksum = sha(L.FINAL)
    require(checksum == (L.BASE / "complete.sha").read_text().strip(), "Unverified adapter")

    name = f"f3signal-{checksum[:16]}.safetensors"
    jobs, scenes, order, presets_map, presets_sha = plan_color(
        name, checksum, presets_path=args.presets, csv_path=args.input
    )
    hourly = args.hourly if args.hourly is not None else float(os.environ["F3_HOURLY"])
    budget = args.budget if args.budget is not None else float(os.environ["F3_BUDGET"])
    atomic(COMFY / "models/loras" / name, L.FINAL.read_bytes())

    folder = L.BASE / f"benchmark-color-{digest([checksum, presets_sha])[:16]}"
    with lock(L.BASE):
        ok = run_color_benchmark(
            folder,
            jobs,
            scenes,
            order,
            presets_map,
            name,
            checksum,
            presets_sha,
            hourly=hourly,
            budget=budget,
            minutes=args.minutes,
        )
    if not ok:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
