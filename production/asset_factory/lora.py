"""Isolated F3 style training and paired Comfy evaluation."""

import csv
import io
import json
import math
import os
import socket
import subprocess
import sys
import tempfile
import time
import zipfile
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from common import (
    COMFY,
    HOME,
    ROOT,
    WEIGHTS,
    atomic,
    digest,
    lock,
    require,
    save,
    sha,
    weight,
)
from workflows import CUT, api, empty

CSV = ROOT / "creative/environments/f3_reference/lora.csv"
SMOKE_CSV = ROOT / "creative/environments/f3_reference/smoke.csv"
PRESET_JSON = ROOT / "creative/environments/f3_reference/preset.json"
LAYOUTS_DIR = ROOT / "creative/environments/f3_reference/layouts"
BASE = HOME / "style-lora"
RIGHTS = BASE / "training-rights.json"
OUT = BASE / "output"
FINAL = OUT / "f3signal.safetensors"
SEED = 314159
EPOCHS = 24

R2_ASSETS = ("F3_SOI", "F3_HOME", "F3_BTS", "F3_SEDAN", "F3_RACK", "F3_SOI_NEAR")
R2_WEIGHTS = (None, 0.8, 1.0, 1.2, 1.4)
R2_POSITIVE_STYLE = (
    "f3signal, bold angular dark navy outlines, "
    "flat graphic novel illustration, "
    "hard two-tone cel shading, "
    "simplified geometric shapes, "
    "limited color palette, "
    "sharp ink contours, "
    "muted slate teal and warm amber palette, "
    "strong silhouette, clean flat color fills, "
    "stylized 2D cutout animation artwork"
)
R2_NEGATIVE_STYLE = (
    "photorealistic, photograph, realistic texture, "
    "3D render, CGI, glossy surfaces, "
    "soft gradients, painterly, watercolor, "
    "blur, bloom, excessive detail, "
    "text, watermark, logo, floating symbols"
)

R3_ASSETS = ("F3_SOI", "F3_HOME", "F3_BTS")
R3_LORA_WEIGHT = 0.8
R3_POSITIVE_STYLE = (
    "f3signal, detailed Thai urban environment, "
    "stylized 2D graphic novel illustration, "
    "confident dark navy ink outlines, "
    "architectural details, believable proportions, "
    "layered environmental storytelling, "
    "rich midtone variation, "
    "muted teal shadows, warm amber illumination, "
    "crisp graphic shapes, controlled cel shading, "
    "cinematic depth, readable spatial composition, "
    "distinctive Thai architectural features, "
    "clean professional animation background"
)
R3_COLUMNS = (
    ("colA_r2_cn07", "A: R2 Prompt + CN 0.7 (Cached)", "r2_cache", 0.7),
    ("colB_r3_cn07", "B: R3 Prompt + CN 0.7", "r3", 0.7),
    ("colC_r3_cn035", "C: R3 Prompt + CN 0.35", "r3", 0.35),
    ("colD_r3_cnoff", "D: R3 Prompt + CN OFF", "r3", None),
)
R3_ZIP_MAX_BYTES = 30 * 1024 * 1024

R4_SEED_SLOTS = (1, 2, 3, 4)
R4_SUBJECTS = {
    "F3_SOI": (
        "Bangkok residential soi lane after rain at dusk, low terraced Thai homes, "
        "damp concrete lane with open drain on left, clear empty footpath on right, "
        "clean plate, empty floor, no people, no vehicles, no text, no furniture"
    ),
    "F3_HOME": (
        "Thai townhouse ground-level front entry looking inward, "
        "completely flat flush tiled threshold at street level with no stairs and no steps, "
        "louvred wood screen, warm evening interior glow, "
        "clean plate, empty floor, no people, no vehicles, no text, no furniture"
    ),
    "F3_BTS": (
        "outdoor street-level Bangkok BTS skytrain station entrance at evening, "
        "elevated concrete skytrain viaduct and heavy concrete support columns overhead, "
        "open roadside footpath with yellow tactile paving and empty street curb, "
        "open sky and street air, exterior street view not an indoor corridor, "
        "clean plate, empty walkway, no people, no vehicles, no text, no furniture"
    ),
}


def dataset():
    with CSV.open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    train = [r for r in rows if r["split"] == "candidate"]
    hold = [r for r in rows if r["split"] == "holdout"]
    require(
        len(rows) == 30
        and len(train) == 24
        and len(hold) == 6
        and len({r["sha256"] for r in rows}) == 30,
        "Expected 24 unique candidates + 6 disjoint holdouts",
    )
    for r in rows:
        p = ROOT / r["path"]
        require(
            p.resolve().is_relative_to(ROOT)
            and sha(p) == r["sha256"]
            and (ROOT / r["provenance"]).is_file()
            and r["caption"].startswith("f3signal,"),
            r["path"],
        )
    return train, hold


def template(rows):
    return {
        r["path"]: {
            "sha256": r["sha256"],
            "provenance": r["provenance"],
            "holder": "",
            "training_license": "",
            "evidence": "",
            "train_allowed": False,
        }
        for r in rows
    }


def authorize(rows, approvals):
    denied = []
    for r in rows:
        a = approvals.get(r["path"], {})
        if not (
            r["split"] == "candidate"
            and (r["training_rights"], r["train_allowed"])
            in {("PENDING_TRAINING_PERMISSION", "NO"), ("APPROVED", "YES")}
            and a.get("train_allowed") is True
            and a.get("sha256") == r["sha256"]
            and a.get("provenance") == r["provenance"]
            and all(
                isinstance(a.get(k), str) and a[k].strip()
                for k in ("holder", "training_license", "evidence")
            )
        ):
            denied.append(r["path"])
    require(
        not denied,
        f"Training blocked: {len(denied)} missing permissions in {RIGHTS}\n"
        + "\n".join(denied),
    )


def stage(rows, folder):
    folder.mkdir()
    for i, r in enumerate(rows):
        require(r["split"] == "candidate", "holdout leakage")
        with Image.open(ROOT / r["path"]) as src:
            img = ImageOps.exif_transpose(src).convert("RGBA")
            bg = Image.new("RGB", img.size, "white")
            bg.paste(img, mask=img.getchannel("A"))
            bg.save(folder / f"{i:02}.png")
        (folder / f"{i:02}.txt").write_text(r["caption"], encoding="utf8")


def resume_args(out):
    for p in sorted(out.glob("f3signal-??????-state"), reverse=True):
        epoch = int(p.name.split("-")[1])
        if not (
            0 < epoch < EPOCHS
            and all(
                (p / f).is_file() and (p / f).stat().st_size
                for f in (
                    "train_state.json",
                    "optimizer.bin",
                    "scheduler.bin",
                    "random_states_0.pkl",
                    "model.safetensors",
                )
            )
        ):
            continue
        if json.loads((p / "train_state.json").read_text())["current_epoch"] == epoch:
            return ["--resume", str(p), "--initial_epoch", str(epoch + 1)]
    raise ValueError("No complete epoch checkpoint to resume")


def command(data):
    return [
        str(BASE / "venv/bin/python"),
        str(BASE / "sd-scripts/sdxl_train_network.py"),
        "--pretrained_model_name_or_path",
        str(weight("sdxl")),
        "--train_data_dir",
        str(data),
        "--output_dir",
        str(OUT),
        "--output_name=f3signal",
        "--save_model_as=safetensors",
        "--network_module=networks.lora",
        "--network_dim=16",
        "--network_alpha=8",
        "--network_train_unet_only",
        "--resolution=1024,1024",
        "--enable_bucket",
        "--min_bucket_reso=512",
        "--max_bucket_reso=2048",
        "--bucket_reso_steps=64",
        "--tokenizer_cache_dir",
        str(BASE / "tokenizers"),
        "--caption_extension=.txt",
        "--train_batch_size=1",
        "--max_data_loader_n_workers=0",
        "--mixed_precision=bf16",
        "--save_precision=fp16",
        "--no_half_vae",
        "--sdpa",
        "--cache_latents",
        "--cache_text_encoder_outputs",
        "--gradient_checkpointing",
        "--optimizer_type=AdamW",
        "--learning_rate=0.00008",
        "--lr_scheduler=constant",
        f"--max_train_epochs={EPOCHS}",
        f"--seed={SEED}",
        "--save_every_n_epochs=4",
        "--save_state",
        "--save_last_n_epochs_state=8",
    ]


def graph(prompt, seed, lora=None):
    g = {}

    def add(kind, **inputs):
        key = str(len(g) + 1)
        g[key] = {"class_type": kind, "inputs": inputs}
        return [key, 0]

    model = add("CheckpointLoaderSimple", ckpt_name=weight("sdxl").name)
    clip = ["1", 1]
    if lora:
        model = add(
            "LoraLoader",
            model=model,
            clip=clip,
            lora_name=lora,
            strength_model=0.8,
            strength_clip=0.0,
        )
        clip = [model[0], 1]
    pos = add("CLIPTextEncode", clip=clip, text=prompt)
    neg = add("CLIPTextEncode", clip=clip, text="watermark, text, logo")
    latent = add("EmptyLatentImage", width=1024, height=1024, batch_size=1)
    samples = add(
        "KSampler",
        model=model,
        positive=pos,
        negative=neg,
        latent_image=latent,
        seed=seed,
        steps=28,
        cfg=6.0,
        sampler_name="dpmpp_2m",
        scheduler="karras",
        denoise=1.0,
    )
    img = add("VAEDecode", samples=samples, vae=["1", 2])
    add("PreviewImage", images=img)
    return g


def render(g):
    ticket = api("prompt", {"prompt": g})["prompt_id"]
    for _ in range(600):
        time.sleep(1)
        result = api("history/" + ticket).get(ticket)
        if result:
            require(result["status"]["status_str"] == "success", str(result["status"]))
            ref = result["outputs"][str(len(g))]["images"][0]
            return api("view?" + urlencode(ref), raw=True)
    raise TimeoutError(ticket)


def benchmark(rows, name, folder):
    folder.mkdir(exist_ok=True)
    sheet = Image.new("RGB", (1024, 512 * len(rows)))
    for i, r in enumerate(rows):
        for col, mode in enumerate(("before", "after")):
            g = graph(r["caption"], SEED + i, name if col else None)
            path = folder / f"{i + 1}-{r['group']}-{mode}.png"
            save(path.with_suffix(".json"), g)
            atomic(path, render(g))
            with Image.open(path) as im:
                sheet.paste(im.resize((512, 512)), (col * 512, i * 512))
    sheet.save(folder / "comparison.png")
    print(folder / "comparison.png")


def compare(rows):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        os.environ["F3_PORT"] = str(sock.getsockname()[1])
    name = "f3signal-" + sha(FINAL)[:16] + ".safetensors"
    atomic(COMFY / "models/loras" / name, FINAL.read_bytes())
    with subprocess.Popen(["bash", "comfy.sh"]) as proc:
        try:
            for _ in range(120):
                time.sleep(1)
                require(proc.poll() is None, "Comfy failed")
                try:
                    api("system_stats")
                except OSError:
                    continue
                # Do not submit against another service already bound to the port.
                time.sleep(2)
                require(proc.poll() is None and empty(), "Use an unused F3_PORT")
                benchmark(rows, name, BASE / Path(name).stem)
                return
            raise TimeoutError("Comfy startup")
        finally:
            proc.terminate()


def r2_col_meta(w):
    if w is None:
        return "base", "SDXL Base (No LoRA)"
    return f"lora_{w:.1f}", f"LoRA {w:.1f}"


def r2_seed(row):
    return int(digest([row["asset_id"], 0, 1])[:12], 16)


def r2_rows():
    preset = json.loads(PRESET_JSON.read_text(encoding="utf-8-sig"))
    with SMOKE_CSV.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("width", "height", "variants"):
            r[k] = int(r[k])
    ids = tuple(r["asset_id"] for r in rows)
    require(ids == R2_ASSETS, f"Expected Phase B smoke assets {R2_ASSETS}, got {ids}")
    return rows, preset


def r2_prompts(row, preset, style_prompt=R2_POSITIVE_STYLE):
    cat, aid = row["category"], row["asset_id"]
    cut = cat in CUT
    prop = cat == "PROPS"
    layer = (
        "Single centered intact object on a plain backdrop"
        if prop
        else "Foreground occluder on a contrasting background"
        if cut
        else "Empty clean background plate"
    )
    layer = preset.get("layers", {}).get(cat, layer)
    if aid == "F3_SOI_NEAR":
        layer += " Picturing only the awning and downpipe as one solid dark silhouette on a uniform light studio matte, no street, no scenery."
    positive = ". ".join((row["description"], row["camera"], layer, style_prompt))

    def text(value):
        return ", ".join(value) if isinstance(value, list) else value

    raw_parts = [
        R2_NEGATIVE_STYLE,
        text(preset.get("negative", "")),
        text(preset.get("negative_by_category", {}).get(cat, "")),
        text(preset.get("negative_by_asset", {}).get(aid, "")),
    ]
    seen = set()
    terms = []
    for part in raw_parts:
        for token in part.split(","):
            clean = token.strip()
            key = clean.casefold()
            if clean and key not in seen:
                seen.add(key)
                terms.append(clean)
    return positive, ", ".join(terms)


def graph_r2(
    row,
    preset,
    seed,
    lora_name=None,
    lora_weight=None,
    layout=None,
    style_prompt=R2_POSITIVE_STYLE,
    controlnet_strength=0.7,
):
    cut = row["category"] in CUT
    width, height = int(row["width"]), int(row["height"])
    ratio = min(1536 / max(width, height), 1024 / math.sqrt(width * height))
    size = {
        "width": max(64, round(width * ratio / 32) * 32),
        "height": max(64, round(height * ratio / 32) * 32),
        "batch_size": 1,
    }
    positive, negative = r2_prompts(row, preset, style_prompt=style_prompt)
    g = {}

    def add(kind, **inputs):
        key = str(len(g) + 1)
        g[key] = {"class_type": kind, "inputs": inputs}
        return [key, 0]

    ck = add("CheckpointLoaderSimple", ckpt_name=weight("sdxl").name)
    model, clip, vae = ck, [ck[0], 1], [ck[0], 2]
    if lora_weight is not None:
        require(lora_name, "Missing LoRA filename")
        model = add(
            "LoraLoader",
            model=model,
            clip=clip,
            lora_name=lora_name,
            strength_model=float(lora_weight),
            strength_clip=0.0,
        )
        clip = [model[0], 1]
    pos = add("CLIPTextEncode", clip=clip, text=positive)
    neg = add("CLIPTextEncode", clip=clip, text=negative)
    if layout and controlnet_strength is not None:
        guide = add("LoadImage", image=layout)
        cn = add("ControlNetLoader", control_net_name=weight("union").name)
        cn = add(
            "SetUnionControlNetType",
            control_net=cn,
            type="canny/lineart/anime_lineart/mlsd",
        )
        pos = add(
            "ControlNetApplyAdvanced",
            positive=pos,
            negative=neg,
            control_net=cn,
            image=guide,
            strength=float(controlnet_strength),
            start_percent=0.0,
            end_percent=0.8,
            vae=vae,
        )
        neg = [pos[0], 1]
    latent = add("EmptyLatentImage", **size)
    samples = add(
        "KSampler",
        model=model,
        positive=pos,
        negative=neg,
        latent_image=latent,
        seed=seed,
        steps=28,
        cfg=6.0,
        sampler_name="dpmpp_2m",
        scheduler="karras",
        denoise=1.0,
    )
    output = add("VAEDecode", samples=samples, vae=vae)
    if cut:
        bg = add("LoadBackgroundRemovalModel", bg_removal_name=weight("biref").name)
        mask = add(
            "RemoveBackground", bg_removal_model=bg, image=output, resolution=1024
        )
        output = add(
            "JoinImageWithAlpha", image=output, alpha=add("InvertMask", mask=mask)
        )
    add("PreviewImage", images=output)
    return g


def stage_r2_layout(layout_path, layout_name):
    import cv2
    from assets import png, raster

    im = raster(layout_path)
    if im.getchannel("A").getextrema()[0] == 0:
        edges = np.asarray(
            Image.alpha_composite(Image.new("RGBA", im.size, "black"), im).convert("L")
        )
    else:
        edges = cv2.Canny(np.array(im.convert("RGB")), 40, 120)
    require(edges.any(), "Empty layout: " + str(layout_path))
    atomic(COMFY / "input" / layout_name, png(Image.fromarray(edges).convert("RGB")))


def r2_finish(raw_bytes, row):
    with Image.open(io.BytesIO(raw_bytes)) as src:
        im = src.copy()
    try:
        from assets import finish

        out = finish(im, row)
    except ImportError:
        size = (int(row["width"]), int(row["height"]))
        if row["category"] not in CUT:
            out = ImageOps.fit(im.convert("RGB"), size, method=Image.Resampling.LANCZOS)
        else:
            require("A" in im.getbands(), "Expected RGBA")
            if row["category"] == "PROPS":
                out = ImageOps.pad(
                    im, size, method=Image.Resampling.LANCZOS, color=(0, 0, 0, 0)
                )
            elif row["asset_id"] == "F3_SOI_NEAR":
                out = ImageOps.fit(
                    im, size, method=Image.Resampling.LANCZOS, centering=(0, 0)
                )
            else:
                out = ImageOps.fit(im, size, method=Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    out.save(buf, format="PNG")
    return buf.getvalue()


def r2_qc(img_path, row):
    ref_path = ROOT / row["reference"]
    try:
        from assets import qc

        return qc(img_path, {"row": row}, ref_path)
    except ImportError:
        errors, warnings = [], []
        result = {"errors": errors, "warnings": warnings}
        with Image.open(img_path) as im:
            im.load()
            if im.format != "PNG" or im.size != (int(row["width"]), int(row["height"])):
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
            elif ref_path.exists():
                with Image.open(ref_path) as ref:
                    dist = float(
                        np.linalg.norm(
                            visible.mean(axis=0)
                            - np.array(ref.convert("RGB")).mean(axis=(0, 1))
                        )
                    )
                result["color_distance"] = round(dist, 2)
                if dist > 80:
                    warnings.append("palette")
            gray = np.asarray(im.convert("L"), dtype=np.float32)
            lap = (
                -4 * gray[1:-1, 1:-1]
                + gray[:-2, 1:-1]
                + gray[2:, 1:-1]
                + gray[1:-1, :-2]
                + gray[1:-1, 2:]
            )
            result["sharpness"] = round(float(lap.var()), 2)
            if result["sharpness"] < 12:
                warnings.append("soft")
        return result


def r2_contact_sheet(rows, records_by_key, out_path):
    cell_w, cell_h = 380, 420
    header_h, row_label_w = 48, 170
    cols = len(R2_WEIGHTS)
    canvas = Image.new(
        "RGB", (row_label_w + cell_w * cols, header_h + cell_h * len(rows)), "#181d26"
    )
    pen = ImageDraw.Draw(canvas)
    pen.text((12, 14), "Asset / Seed", fill="#dce6f2")
    for c, w in enumerate(R2_WEIGHTS):
        _, label = r2_col_meta(w)
        x = row_label_w + c * cell_w
        pen.rectangle((x, 0, x + cell_w - 2, header_h - 2), fill="#232b38")
        pen.text((x + 12, 14), label, fill="#ffae4a" if w is not None else "#7df4da")
    for r_idx, row in enumerate(rows):
        aid = row["asset_id"]
        y = header_h + r_idx * cell_h
        pen.rectangle((0, y, row_label_w - 2, y + cell_h - 2), fill="#1e2430")
        pen.text((10, y + 18), aid, fill="white")
        pen.text((10, y + 40), row["category"], fill="#7df4da")
        pen.text((10, y + 62), f"seed {r2_seed(row)}", fill="#9fb0c7")
        for c, w in enumerate(R2_WEIGHTS):
            slug, label = r2_col_meta(w)
            x = row_label_w + c * cell_w
            pen.rectangle((x, y, x + cell_w - 2, y + cell_h - 2), fill="#202630")
            rec = records_by_key.get((aid, slug))
            if not rec:
                pen.text((x + 12, y + 12), f"{aid} | {label} [PENDING]", fill="#f15635")
                continue
            qc_info = rec.get("qc", {})
            status = (
                "FAIL"
                if qc_info.get("errors")
                else "WARN"
                if qc_info.get("warnings")
                else "OK"
            )
            tag = f"{aid} | {label} | {status}"
            color = (
                "#f15635"
                if status == "FAIL"
                else "#ffae4a"
                if status == "WARN"
                else "#7df4da"
            )
            pen.text((x + 10, y + 8), tag, fill=color)
            img_path = Path(rec["image_path"])
            if img_path.is_file():
                with Image.open(img_path) as im:
                    thumb = ImageOps.contain(im.convert("RGBA"), (cell_w - 20, cell_h - 44))
                    px = x + (cell_w - thumb.width) // 2
                    py = y + 32 + (cell_h - 44 - thumb.height) // 2
                    canvas.paste(thumb, (px, py), thumb)
    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    atomic(out_path, buf.getvalue())


def benchmark_r2(
    rows,
    preset,
    lora_name,
    lora_sha,
    folder,
    max_minutes=45.0,
    hourly=0.0,
    budget=0.0,
    stage_layout_fn=None,
):
    require(max_minutes > 0, "max_minutes must be > 0")
    require(hourly >= 0 and budget >= 0, "hourly and budget must be >= 0")
    folder.mkdir(parents=True, exist_ok=True)
    cases_dir = folder / "cases"
    cases_dir.mkdir(exist_ok=True)
    if stage_layout_fn is None:
        stage_layout_fn = stage_r2_layout

    started = time.monotonic()
    deadline = started + max_minutes * 60.0
    staged_layouts = set()
    records = []
    records_by_key = {}
    generated = 0
    cached = 0
    stopped_reason = None

    for row in rows:
        aid = row["asset_id"]
        seed = r2_seed(row)
        layout_path = LAYOUTS_DIR / f"{aid}.svg"
        layout_name = None
        if layout_path.is_file():
            layout_name = f"f3_layout_{sha(layout_path)}.png"
        for w in R2_WEIGHTS:
            slug, label = r2_col_meta(w)
            g = graph_r2(
                row,
                preset,
                seed,
                lora_name=lora_name if w is not None else None,
                lora_weight=w,
                layout=layout_name,
            )
            cache_key = digest(
                [
                    g,
                    int(row["width"]),
                    int(row["height"]),
                    row["category"],
                    lora_sha if w is not None else "no-lora",
                ]
            )
            case_dir = cases_dir / f"{aid}__{slug}"
            img_path = case_dir / "image.png"
            wf_path = case_dir / "workflow.json"
            rec_path = case_dir / "record.json"

            if img_path.is_file() and rec_path.is_file():
                existing = json.loads(rec_path.read_text(encoding="utf-8"))
                if (
                    existing.get("cache_key") == cache_key
                    and sha(img_path) == existing.get("image_sha256")
                ):
                    rec = dict(existing, cached=True, image_path=str(img_path))
                    records.append(rec)
                    records_by_key[(aid, slug)] = rec
                    cached += 1
                    continue

            elapsed_now = time.monotonic() - started
            cost_now = (elapsed_now / 3600.0) * hourly
            if time.monotonic() >= deadline:
                stopped_reason = f"time_cap_reached ({max_minutes} min)"
                break
            if budget > 0 and cost_now >= budget:
                stopped_reason = f"budget_cap_reached ({cost_now:.4f} >= {budget:.4f})"
                break

            if layout_name and layout_name not in staged_layouts:
                stage_layout_fn(layout_path, layout_name)
                staged_layouts.add(layout_name)

            case_dir.mkdir(parents=True, exist_ok=True)
            save(wf_path, g)
            t0 = time.monotonic()
            raw = render(g)
            item_elapsed = round(time.monotonic() - t0, 3)
            finished = r2_finish(raw, row)
            atomic(img_path, finished)
            qc_res = r2_qc(img_path, row)
            rec = {
                "asset_id": aid,
                "category": row["category"],
                "column": slug,
                "label": label,
                "lora_weight": w,
                "strength_clip": 0.0 if w is not None else None,
                "seed": seed,
                "layout": layout_name,
                "cache_key": cache_key,
                "image_sha256": sha(img_path),
                "elapsed_s": item_elapsed,
                "cached": False,
                "qc": qc_res,
            }
            save(rec_path, rec)
            rec_mem = dict(rec, image_path=str(img_path))
            records.append(rec_mem)
            records_by_key[(aid, slug)] = rec_mem
            generated += 1
        if stopped_reason:
            break

    sheet_path = folder / "contact_sheet_6x5.png"
    r2_contact_sheet(rows, records_by_key, sheet_path)

    total_elapsed = round(time.monotonic() - started, 3)
    estimated_cost = round((total_elapsed / 3600.0) * hourly, 4)
    total_expected = len(rows) * len(R2_WEIGHTS)
    cost_obj = {
        "lora_name": lora_name,
        "lora_sha256": lora_sha,
        "max_minutes": max_minutes,
        "hourly": hourly,
        "budget": budget,
        "elapsed_s": total_elapsed,
        "estimated_cost": estimated_cost,
        "generated": generated,
        "cached": cached,
        "completed": len(records),
        "total": total_expected,
        "stopped_reason": stopped_reason,
        "per_item_s": {
            f"{r['asset_id']}__{r['column']}": r["elapsed_s"] for r in records
        },
    }
    save(folder / "cost.json", cost_obj)

    passed = sum(
        1 for r in records if not r["qc"].get("errors") and not r["qc"].get("warnings")
    )
    warned = sum(
        1 for r in records if not r["qc"].get("errors") and r["qc"].get("warnings")
    )
    failed = sum(1 for r in records if r["qc"].get("errors"))
    qc_summary = {
        "lora_name": lora_name,
        "lora_sha256": lora_sha,
        "total": total_expected,
        "completed": len(records),
        "passed": passed,
        "warned": warned,
        "failed": failed,
        "stopped_reason": stopped_reason,
        "items": [
            {k: v for k, v in r.items() if k != "image_path"} for r in records
        ],
    }
    save(folder / "qc_summary.json", qc_summary)

    zip_path = folder / f"f3_lora_benchmark_r2_{lora_sha[:8]}.zip"
    tmp_zip = folder / "audit.tmp"
    with zipfile.ZipFile(tmp_zip, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(sheet_path, "contact_sheet_6x5.png")
        z.write(folder / "cost.json", "cost.json")
        z.write(folder / "qc_summary.json", "qc_summary.json")
        for r in records:
            rel = f"{r['asset_id']}__{r['column']}"
            cdir = cases_dir / rel
            for fname in ("image.png", "workflow.json", "record.json"):
                fp = cdir / fname
                if fp.is_file():
                    z.write(fp, f"cases/{rel}/{fname}")
    tmp_zip.replace(zip_path)
    print(sheet_path)
    print(zip_path)
    return {
        "sheet": sheet_path,
        "zip": zip_path,
        "cost": cost_obj,
        "qc_summary": qc_summary,
    }


def compare_r2(max_minutes, hourly, budget):
    rows, preset = r2_rows()
    lora_sha = sha(FINAL)
    name = "f3signal-" + lora_sha[:16] + ".safetensors"
    atomic(COMFY / "models/loras" / name, FINAL.read_bytes())
    folder = BASE / f"benchmark-r2-{lora_sha[:16]}"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        os.environ["F3_PORT"] = str(sock.getsockname()[1])
    with subprocess.Popen(["bash", "comfy.sh"]) as proc:
        try:
            for _ in range(120):
                time.sleep(1)
                require(proc.poll() is None, "Comfy failed")
                try:
                    api("system_stats")
                except OSError:
                    continue
                time.sleep(2)
                require(proc.poll() is None and empty(), "Use an unused F3_PORT")
                res = benchmark_r2(
                    rows,
                    preset,
                    name,
                    lora_sha,
                    folder,
                    max_minutes=max_minutes,
                    hourly=hourly,
                    budget=budget,
                )
                if res["cost"]["stopped_reason"]:
                    raise SystemExit(2)
                return res
            raise TimeoutError("Comfy startup")
        finally:
            proc.terminate()


def r3_rows():
    all_rows, preset = r2_rows()
    by_id = {r["asset_id"]: r for r in all_rows}
    rows = [by_id[aid] for aid in R3_ASSETS]
    return rows, preset


def load_r3_baseline_cache(rows, r2_folder):
    baseline = {}
    missing = []
    for row in rows:
        aid = row["asset_id"]
        expected_seed = r2_seed(row)
        cdir = r2_folder / "cases" / f"{aid}__lora_0.8"
        img_path = cdir / "image.png"
        wf_path = cdir / "workflow.json"
        rec_path = cdir / "record.json"
        if not (img_path.is_file() and wf_path.is_file() and rec_path.is_file()):
            missing.append(f"{aid}: missing R2 cache files in {cdir}")
            continue
        rec = json.loads(rec_path.read_text(encoding="utf-8"))
        if sha(img_path) != rec.get("image_sha256"):
            missing.append(f"{aid}: R2 image.png hash mismatch in {cdir}")
            continue
        if rec.get("seed") != expected_seed or rec.get("lora_weight") != R3_LORA_WEIGHT:
            missing.append(
                f"{aid}: R2 record seed/weight mismatch in {cdir} "
                f"(got seed={rec.get('seed')}, weight={rec.get('lora_weight')})"
            )
            continue
        baseline[aid] = {
            "image_path": img_path,
            "workflow_path": wf_path,
            "record": rec,
        }
    require(
        not missing,
        "R2 cache missing or invalid for Column A (refusing to re-generate A):\n"
        + "\n".join(missing),
    )
    return baseline


def r3_preview_jpeg(img_path, max_dim=960, quality=85):
    with Image.open(img_path) as im:
        rgb = im.convert("RGB")
        rgb.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        rgb.save(buf, format="JPEG", quality=quality, optimize=True)
        return buf.getvalue()


def r3_contact_sheet(rows, records_by_key, out_path):
    cell_w, cell_h = 400, 440
    header_h, row_label_w = 52, 175
    cols = len(R3_COLUMNS)
    canvas = Image.new(
        "RGB", (row_label_w + cell_w * cols, header_h + cell_h * len(rows)), "#181d26"
    )
    pen = ImageDraw.Draw(canvas)
    pen.text((12, 16), "Asset / Seed", fill="#dce6f2")
    for c, (_, label, _, _) in enumerate(R3_COLUMNS):
        x = row_label_w + c * cell_w
        pen.rectangle((x, 0, x + cell_w - 2, header_h - 2), fill="#232b38")
        pen.text((x + 10, 16), label, fill="#7df4da" if c == 0 else "#ffae4a")
    for r_idx, row in enumerate(rows):
        aid = row["asset_id"]
        y = header_h + r_idx * cell_h
        pen.rectangle((0, y, row_label_w - 2, y + cell_h - 2), fill="#1e2430")
        pen.text((10, y + 18), aid, fill="white")
        pen.text((10, y + 40), f"{row['category']} | LoRA {R3_LORA_WEIGHT}", fill="#7df4da")
        pen.text((10, y + 62), f"seed {r2_seed(row)}", fill="#9fb0c7")
        for c, (slug, label, _, _) in enumerate(R3_COLUMNS):
            x = row_label_w + c * cell_w
            pen.rectangle((x, y, x + cell_w - 2, y + cell_h - 2), fill="#202630")
            rec = records_by_key.get((aid, slug))
            if not rec:
                pen.text((x + 10, y + 10), f"{aid} | {label} [PENDING]", fill="#f15635")
                continue
            qc_info = rec.get("qc", {})
            status = (
                "FAIL"
                if qc_info.get("errors")
                else "WARN"
                if qc_info.get("warnings")
                else "OK"
            )
            tag = f"{aid} | {slug} | {status}"
            color = (
                "#f15635"
                if status == "FAIL"
                else "#ffae4a"
                if status == "WARN"
                else "#7df4da"
            )
            pen.text((x + 10, y + 8), tag, fill=color)
            img_path = Path(rec["image_path"])
            if img_path.is_file():
                with Image.open(img_path) as im:
                    thumb = ImageOps.contain(im.convert("RGBA"), (cell_w - 20, cell_h - 44))
                    px = x + (cell_w - thumb.width) // 2
                    py = y + 32 + (cell_h - 44 - thumb.height) // 2
                    canvas.paste(thumb, (px, py), thumb)
    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    atomic(out_path, buf.getvalue())


def benchmark_r3(
    rows,
    preset,
    lora_name,
    lora_sha,
    r2_folder,
    folder,
    max_minutes=30.0,
    hourly=0.0,
    budget=0.0,
    stage_layout_fn=None,
):
    require(tuple(r["asset_id"] for r in rows) == R3_ASSETS, f"Expected R3 assets {R3_ASSETS}")
    require(max_minutes > 0, "max_minutes must be > 0")
    require(hourly >= 0 and budget >= 0, "hourly and budget must be >= 0")

    # Fail early before any generation if Column A R2 cache is missing or invalid.
    baseline_a = load_r3_baseline_cache(rows, r2_folder)

    folder.mkdir(parents=True, exist_ok=True)
    cases_dir = folder / "cases"
    cases_dir.mkdir(exist_ok=True)
    if stage_layout_fn is None:
        stage_layout_fn = stage_r2_layout

    started = time.monotonic()
    deadline = started + max_minutes * 60.0
    staged_layouts = set()
    records = []
    records_by_key = {}
    generated = 0
    cached = 0
    reused_r2 = 0
    stopped_reason = None

    for row in rows:
        aid = row["asset_id"]
        seed = r2_seed(row)
        layout_path = LAYOUTS_DIR / f"{aid}.svg"
        require(layout_path.is_file(), "Missing layout SVG for " + aid)
        layout_name = f"f3_layout_{sha(layout_path)}.png"

        for slug, label, mode_tag, cn_strength in R3_COLUMNS:
            case_dir = cases_dir / f"{aid}__{slug}"
            wf_path = case_dir / "workflow.json"
            rec_path = case_dir / "record.json"

            if mode_tag == "r2_cache":
                src = baseline_a[aid]
                src_rec = src["record"]
                case_dir.mkdir(parents=True, exist_ok=True)
                atomic(wf_path, src["workflow_path"].read_bytes())
                rec = {
                    "asset_id": aid,
                    "category": row["category"],
                    "column": slug,
                    "label": label,
                    "lora_weight": R3_LORA_WEIGHT,
                    "strength_clip": 0.0,
                    "controlnet_strength": cn_strength,
                    "prompt_variant": "r2",
                    "seed": seed,
                    "layout": src_rec.get("layout", layout_name),
                    "cache_key": src_rec["cache_key"],
                    "image_sha256": src_rec["image_sha256"],
                    "source_image_path": str(src["image_path"]),
                    "reused_from_r2": True,
                    "elapsed_s": 0.0,
                    "cached": True,
                    "qc": src_rec.get("qc", {}),
                }
                save(rec_path, rec)
                rec_mem = dict(rec, image_path=str(src["image_path"]))
                records.append(rec_mem)
                records_by_key[(aid, slug)] = rec_mem
                reused_r2 += 1
                continue

            g = graph_r2(
                row,
                preset,
                seed,
                lora_name=lora_name,
                lora_weight=R3_LORA_WEIGHT,
                layout=layout_name if cn_strength is not None else None,
                style_prompt=R3_POSITIVE_STYLE,
                controlnet_strength=cn_strength,
            )
            cache_key = digest(
                [
                    g,
                    int(row["width"]),
                    int(row["height"]),
                    row["category"],
                    lora_sha,
                    "r3",
                ]
            )
            img_path = case_dir / "image.png"

            if img_path.is_file() and rec_path.is_file():
                existing = json.loads(rec_path.read_text(encoding="utf-8"))
                if (
                    existing.get("cache_key") == cache_key
                    and sha(img_path) == existing.get("image_sha256")
                ):
                    rec = dict(existing, cached=True, image_path=str(img_path))
                    records.append(rec)
                    records_by_key[(aid, slug)] = rec
                    cached += 1
                    continue

            elapsed_now = time.monotonic() - started
            cost_now = (elapsed_now / 3600.0) * hourly
            if time.monotonic() >= deadline:
                stopped_reason = f"time_cap_reached ({max_minutes} min)"
                break
            if budget > 0 and cost_now >= budget:
                stopped_reason = f"budget_cap_reached ({cost_now:.4f} >= {budget:.4f})"
                break

            if cn_strength is not None and layout_name not in staged_layouts:
                stage_layout_fn(layout_path, layout_name)
                staged_layouts.add(layout_name)

            case_dir.mkdir(parents=True, exist_ok=True)
            save(wf_path, g)
            t0 = time.monotonic()
            raw = render(g)
            item_elapsed = round(time.monotonic() - t0, 3)
            finished = r2_finish(raw, row)
            atomic(img_path, finished)
            qc_res = r2_qc(img_path, row)
            rec = {
                "asset_id": aid,
                "category": row["category"],
                "column": slug,
                "label": label,
                "lora_weight": R3_LORA_WEIGHT,
                "strength_clip": 0.0,
                "controlnet_strength": cn_strength,
                "prompt_variant": "r3",
                "seed": seed,
                "layout": layout_name if cn_strength is not None else None,
                "cache_key": cache_key,
                "image_sha256": sha(img_path),
                "reused_from_r2": False,
                "elapsed_s": item_elapsed,
                "cached": False,
                "qc": qc_res,
            }
            save(rec_path, rec)
            rec_mem = dict(rec, image_path=str(img_path))
            records.append(rec_mem)
            records_by_key[(aid, slug)] = rec_mem
            generated += 1
        if stopped_reason:
            break

    sheet_path = folder / "contact_sheet_3x4.png"
    r3_contact_sheet(rows, records_by_key, sheet_path)

    total_elapsed = round(time.monotonic() - started, 3)
    estimated_cost = round((total_elapsed / 3600.0) * hourly, 4)
    total_expected = len(rows) * len(R3_COLUMNS)
    cost_obj = {
        "benchmark": "r3",
        "lora_name": lora_name,
        "lora_sha256": lora_sha,
        "lora_weight": R3_LORA_WEIGHT,
        "r2_cache_dir": str(r2_folder),
        "max_minutes": max_minutes,
        "hourly": hourly,
        "budget": budget,
        "elapsed_s": total_elapsed,
        "estimated_cost": estimated_cost,
        "generated": generated,
        "cached": cached,
        "reused_r2": reused_r2,
        "completed": len(records),
        "total": total_expected,
        "stopped_reason": stopped_reason,
        "per_item_s": {
            f"{r['asset_id']}__{r['column']}": r["elapsed_s"] for r in records
        },
    }
    save(folder / "cost.json", cost_obj)

    passed = sum(
        1 for r in records if not r["qc"].get("errors") and not r["qc"].get("warnings")
    )
    warned = sum(
        1 for r in records if not r["qc"].get("errors") and r["qc"].get("warnings")
    )
    failed = sum(1 for r in records if r["qc"].get("errors"))
    qc_summary = {
        "benchmark": "r3",
        "lora_name": lora_name,
        "lora_sha256": lora_sha,
        "lora_weight": R3_LORA_WEIGHT,
        "total": total_expected,
        "completed": len(records),
        "passed": passed,
        "warned": warned,
        "failed": failed,
        "stopped_reason": stopped_reason,
        "items": [
            {k: v for k, v in r.items() if k != "image_path"} for r in records
        ],
    }
    save(folder / "qc_summary.json", qc_summary)

    # Build Audit ZIP <= 30MB using downscaled JPEG previews while full PNGs stay on VM.
    zip_path = folder / f"f3_lora_benchmark_r3_{lora_sha[:8]}.zip"
    tmp_zip = folder / "audit.tmp"
    with zipfile.ZipFile(tmp_zip, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(
            "contact_sheet_3x4.jpg",
            r3_preview_jpeg(sheet_path, max_dim=2048, quality=88),
        )
        z.write(folder / "cost.json", "cost.json")
        z.write(folder / "qc_summary.json", "qc_summary.json")
        for r in records:
            rel = f"{r['asset_id']}__{r['column']}"
            cdir = cases_dir / rel
            img_src = Path(r["image_path"])
            if img_src.is_file():
                z.writestr(
                    f"cases/{rel}/preview.jpg",
                    r3_preview_jpeg(img_src, max_dim=960, quality=85),
                )
            for fname in ("workflow.json", "record.json"):
                fp = cdir / fname
                if fp.is_file():
                    z.write(fp, f"cases/{rel}/{fname}")
    zip_size = tmp_zip.stat().st_size
    require(
        zip_size <= R3_ZIP_MAX_BYTES,
        f"Audit ZIP exceeds 30MB limit ({zip_size} bytes)",
    )
    tmp_zip.replace(zip_path)
    cost_obj["audit_zip_bytes"] = zip_size
    save(folder / "cost.json", cost_obj)
    print(sheet_path)
    print(zip_path)
    return {
        "sheet": sheet_path,
        "zip": zip_path,
        "cost": cost_obj,
        "qc_summary": qc_summary,
    }


def compare_r3(max_minutes, hourly, budget):
    rows, preset = r3_rows()
    lora_sha = sha(FINAL)
    r2_folder = BASE / f"benchmark-r2-{lora_sha[:16]}"
    # Verify Column A R2 cache BEFORE starting ComfyUI.
    load_r3_baseline_cache(rows, r2_folder)
    name = "f3signal-" + lora_sha[:16] + ".safetensors"
    atomic(COMFY / "models/loras" / name, FINAL.read_bytes())
    folder = BASE / f"benchmark-r3-{lora_sha[:16]}"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        os.environ["F3_PORT"] = str(sock.getsockname()[1])
    with subprocess.Popen(["bash", "comfy.sh"]) as proc:
        try:
            for _ in range(120):
                time.sleep(1)
                require(proc.poll() is None, "Comfy failed")
                try:
                    api("system_stats")
                except OSError:
                    continue
                time.sleep(2)
                require(proc.poll() is None and empty(), "Use an unused F3_PORT")
                res = benchmark_r3(
                    rows,
                    preset,
                    name,
                    lora_sha,
                    r2_folder,
                    folder,
                    max_minutes=max_minutes,
                    hourly=hourly,
                    budget=budget,
                )
                if res["cost"]["stopped_reason"]:
                    raise SystemExit(2)
                return res
            raise TimeoutError("Comfy startup")
        finally:
            proc.terminate()


def r4_seed(row, slot):
    return int(digest([row["asset_id"], "r4", int(slot)])[:12], 16)


def r4_rows():
    rows, preset = r3_rows()
    updated = []
    for row in rows:
        item = dict(row)
        item["description"] = R4_SUBJECTS[item["asset_id"]]
        updated.append(item)
    return updated, preset


def r4_contact_sheet(rows, records_by_key, out_path):
    cell_w, cell_h = 400, 440
    header_h, row_label_w = 52, 175
    cols = len(R4_SEED_SLOTS)
    canvas = Image.new(
        "RGB", (row_label_w + cell_w * cols, header_h + cell_h * len(rows)), "#181d26"
    )
    pen = ImageDraw.Draw(canvas)
    pen.text((12, 16), "R4 Scene (CN OFF)", fill="#dce6f2")
    for c, slot in enumerate(R4_SEED_SLOTS):
        x = row_label_w + c * cell_w
        pen.rectangle((x, 0, x + cell_w - 2, header_h - 2), fill="#232b38")
        pen.text((x + 12, 16), f"Seed {slot} (LoRA {R3_LORA_WEIGHT} | CN OFF)", fill="#ffae4a")
    for r_idx, row in enumerate(rows):
        aid = row["asset_id"]
        y = header_h + r_idx * cell_h
        pen.rectangle((0, y, row_label_w - 2, y + cell_h - 2), fill="#1e2430")
        pen.text((10, y + 18), aid, fill="white")
        pen.text((10, y + 40), f"{row['category']} | LoRA {R3_LORA_WEIGHT}", fill="#7df4da")
        pen.text((10, y + 62), "CN OFF | IP OFF", fill="#9fb0c7")
        for c, slot in enumerate(R4_SEED_SLOTS):
            slug = f"seed_{slot}"
            x = row_label_w + c * cell_w
            pen.rectangle((x, y, x + cell_w - 2, y + cell_h - 2), fill="#202630")
            rec = records_by_key.get((aid, slug))
            if not rec:
                pen.text((x + 10, y + 10), f"{aid} | {slug} [PENDING]", fill="#f15635")
                continue
            qc_info = rec.get("qc", {})
            status = (
                "FAIL"
                if qc_info.get("errors")
                else "WARN"
                if qc_info.get("warnings")
                else "OK"
            )
            tag = f"{aid} | S{slot} ({rec['seed']}) | {status}"
            color = (
                "#f15635"
                if status == "FAIL"
                else "#ffae4a"
                if status == "WARN"
                else "#7df4da"
            )
            pen.text((x + 10, y + 8), tag, fill=color)
            img_path = Path(rec["image_path"])
            if img_path.is_file():
                with Image.open(img_path) as im:
                    thumb = ImageOps.contain(im.convert("RGBA"), (cell_w - 20, cell_h - 44))
                    px = x + (cell_w - thumb.width) // 2
                    py = y + 32 + (cell_h - 44 - thumb.height) // 2
                    canvas.paste(thumb, (px, py), thumb)
    buf = io.BytesIO()
    canvas.save(buf, format="PNG")
    atomic(out_path, buf.getvalue())


def benchmark_r4(
    rows,
    preset,
    lora_name,
    lora_sha,
    folder,
    max_minutes=30.0,
    hourly=0.0,
    budget=0.0,
):
    require(tuple(r["asset_id"] for r in rows) == R3_ASSETS, f"Expected R4 assets {R3_ASSETS}")
    require(max_minutes > 0, "max_minutes must be > 0")
    require(hourly >= 0 and budget >= 0, "hourly and budget must be >= 0")

    folder.mkdir(parents=True, exist_ok=True)
    cases_dir = folder / "cases"
    cases_dir.mkdir(exist_ok=True)

    started = time.monotonic()
    deadline = started + max_minutes * 60.0
    records = []
    records_by_key = {}
    generated = 0
    cached = 0
    stopped_reason = None

    for row in rows:
        aid = row["asset_id"]
        for slot in R4_SEED_SLOTS:
            slug = f"seed_{slot}"
            label = f"Seed {slot}"
            seed = r4_seed(row, slot)
            g = graph_r2(
                row,
                preset,
                seed,
                lora_name=lora_name,
                lora_weight=R3_LORA_WEIGHT,
                layout=None,
                style_prompt=R3_POSITIVE_STYLE,
                controlnet_strength=None,
            )
            cache_key = digest(
                [
                    g,
                    int(row["width"]),
                    int(row["height"]),
                    row["category"],
                    lora_sha,
                    "r4",
                ]
            )
            case_dir = cases_dir / f"{aid}__{slug}"
            img_path = case_dir / "image.png"
            wf_path = case_dir / "workflow.json"
            rec_path = case_dir / "record.json"

            if img_path.is_file() and rec_path.is_file():
                existing = json.loads(rec_path.read_text(encoding="utf-8"))
                if (
                    existing.get("cache_key") == cache_key
                    and sha(img_path) == existing.get("image_sha256")
                ):
                    rec = dict(existing, cached=True, image_path=str(img_path))
                    records.append(rec)
                    records_by_key[(aid, slug)] = rec
                    cached += 1
                    continue

            elapsed_now = time.monotonic() - started
            cost_now = (elapsed_now / 3600.0) * hourly
            if time.monotonic() >= deadline:
                stopped_reason = f"time_cap_reached ({max_minutes} min)"
                break
            if budget > 0 and cost_now >= budget:
                stopped_reason = f"budget_cap_reached ({cost_now:.4f} >= {budget:.4f})"
                break

            case_dir.mkdir(parents=True, exist_ok=True)
            save(wf_path, g)
            t0 = time.monotonic()
            raw = render(g)
            item_elapsed = round(time.monotonic() - t0, 3)
            finished = r2_finish(raw, row)
            atomic(img_path, finished)
            qc_res = r2_qc(img_path, row)
            rec = {
                "asset_id": aid,
                "category": row["category"],
                "column": slug,
                "label": label,
                "seed_slot": slot,
                "lora_weight": R3_LORA_WEIGHT,
                "strength_clip": 0.0,
                "controlnet_strength": None,
                "prompt_variant": "r4",
                "seed": seed,
                "layout": None,
                "cache_key": cache_key,
                "image_sha256": sha(img_path),
                "elapsed_s": item_elapsed,
                "cached": False,
                "qc": qc_res,
            }
            save(rec_path, rec)
            rec_mem = dict(rec, image_path=str(img_path))
            records.append(rec_mem)
            records_by_key[(aid, slug)] = rec_mem
            generated += 1
        if stopped_reason:
            break

    sheet_path = folder / "contact_sheet_3x4.png"
    r4_contact_sheet(rows, records_by_key, sheet_path)

    total_elapsed = round(time.monotonic() - started, 3)
    estimated_cost = round((total_elapsed / 3600.0) * hourly, 4)
    total_expected = len(rows) * len(R4_SEED_SLOTS)
    cost_obj = {
        "benchmark": "r4",
        "lora_name": lora_name,
        "lora_sha256": lora_sha,
        "lora_weight": R3_LORA_WEIGHT,
        "controlnet_strength": None,
        "max_minutes": max_minutes,
        "hourly": hourly,
        "budget": budget,
        "elapsed_s": total_elapsed,
        "estimated_cost": estimated_cost,
        "generated": generated,
        "cached": cached,
        "completed": len(records),
        "total": total_expected,
        "stopped_reason": stopped_reason,
        "per_item_s": {
            f"{r['asset_id']}__{r['column']}": r["elapsed_s"] for r in records
        },
    }
    save(folder / "cost.json", cost_obj)

    passed = sum(
        1 for r in records if not r["qc"].get("errors") and not r["qc"].get("warnings")
    )
    warned = sum(
        1 for r in records if not r["qc"].get("errors") and r["qc"].get("warnings")
    )
    failed = sum(1 for r in records if r["qc"].get("errors"))
    qc_summary = {
        "benchmark": "r4",
        "lora_name": lora_name,
        "lora_sha256": lora_sha,
        "lora_weight": R3_LORA_WEIGHT,
        "total": total_expected,
        "completed": len(records),
        "passed": passed,
        "warned": warned,
        "failed": failed,
        "stopped_reason": stopped_reason,
        "items": [
            {k: v for k, v in r.items() if k != "image_path"} for r in records
        ],
    }
    save(folder / "qc_summary.json", qc_summary)

    zip_path = folder / f"f3_lora_benchmark_r4_{lora_sha[:8]}.zip"
    tmp_zip = folder / "audit.tmp"
    with zipfile.ZipFile(tmp_zip, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(
            "contact_sheet_3x4.jpg",
            r3_preview_jpeg(sheet_path, max_dim=2048, quality=88),
        )
        z.write(folder / "cost.json", "cost.json")
        z.write(folder / "qc_summary.json", "qc_summary.json")
        for r in records:
            rel = f"{r['asset_id']}__{r['column']}"
            cdir = cases_dir / rel
            img_src = Path(r["image_path"])
            if img_src.is_file():
                z.writestr(
                    f"cases/{rel}/preview.jpg",
                    r3_preview_jpeg(img_src, max_dim=960, quality=85),
                )
            for fname in ("workflow.json", "record.json"):
                fp = cdir / fname
                if fp.is_file():
                    z.write(fp, f"cases/{rel}/{fname}")
    zip_size = tmp_zip.stat().st_size
    require(
        zip_size <= R3_ZIP_MAX_BYTES,
        f"Audit ZIP exceeds 30MB limit ({zip_size} bytes)",
    )
    tmp_zip.replace(zip_path)
    cost_obj["audit_zip_bytes"] = zip_size
    save(folder / "cost.json", cost_obj)
    print(sheet_path)
    print(zip_path)
    return {
        "sheet": sheet_path,
        "zip": zip_path,
        "cost": cost_obj,
        "qc_summary": qc_summary,
    }


def compare_r4(max_minutes, hourly, budget):
    rows, preset = r4_rows()
    lora_sha = sha(FINAL)
    name = "f3signal-" + lora_sha[:16] + ".safetensors"
    atomic(COMFY / "models/loras" / name, FINAL.read_bytes())
    folder = BASE / f"benchmark-r4-{lora_sha[:16]}"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        os.environ["F3_PORT"] = str(sock.getsockname()[1])
    with subprocess.Popen(["bash", "comfy.sh"]) as proc:
        try:
            for _ in range(120):
                time.sleep(1)
                require(proc.poll() is None, "Comfy failed")
                try:
                    api("system_stats")
                except OSError:
                    continue
                time.sleep(2)
                require(proc.poll() is None and empty(), "Use an unused F3_PORT")
                res = benchmark_r4(
                    rows,
                    preset,
                    name,
                    lora_sha,
                    folder,
                    max_minutes=max_minutes,
                    hourly=hourly,
                    budget=budget,
                )
                if res["cost"]["stopped_reason"]:
                    raise SystemExit(2)
                return res
            raise TimeoutError("Comfy startup")
        finally:
            proc.terminate()


def main(mode):
    train, hold = dataset()
    print("24 candidates / 6 holdout")
    if mode == "prepare":
        require(sha(CSV) == "4186cf143cff1a019c6331cb61401c8a2246577ecd345779b8380caeb20b512e", "Owner clearance covers only the reviewed manifest")
        approved = template(train)
        for item in approved.values():
            item.update(holder="SIGNAL STUDIO (owner declaration)",
                        training_license="Internal F3 SDXL Style LoRA V1 training only",
                        evidence="Owner confirmation recorded in creative/environments/f3_reference/LORA.md for 8587185",
                        train_allowed=True)
        authorize(train, approved)
        if RIGHTS.exists():
            existing = json.loads(RIGHTS.read_text())
            require(existing == template(train) or existing == approved,
                    "Existing local rights differ. Review before replacing.")
        save(RIGHTS, approved)
        print(RIGHTS)
        return
    authorize(train, json.loads(RIGHTS.read_text()) if RIGHTS.exists() else {})
    if mode == "check":
        print("Permissions complete")
        return
    require(sha(weight("sdxl")) == WEIGHTS["sdxl"]["sha256"], "SDXL hash mismatch")
    record = BASE / "run.json"
    signature = digest([train, hold, command("DATA"), WEIGHTS["sdxl"]["sha256"]])
    if record.exists():
        require(
            json.loads(record.read_text()) == signature, "Dataset or settings changed"
        )
    else:
        require(mode == "train" and not OUT.exists(), "No matching run")
        save(record, signature)
    if mode == "benchmark":
        require(sha(FINAL) == (BASE / "complete.sha").read_text().strip(), "Unverified adapter")
        compare(hold)
        return
    if mode == "benchmark-r2":
        require(FINAL.is_file(), "Missing trained f3signal.safetensors")
        require(sha(FINAL) == (BASE / "complete.sha").read_text().strip(), "Unverified adapter")
        require(sha(weight("union")) == WEIGHTS["union"]["sha256"], "ControlNet union hash mismatch")
        require(sha(weight("biref")) == WEIGHTS["biref"]["sha256"], "BiRefNet hash mismatch")
        max_minutes = float(os.getenv("F3_MINUTES", "45"))
        hourly = float(os.getenv("F3_HOURLY", "0"))
        budget = float(os.getenv("F3_BUDGET", "0"))
        require(max_minutes > 0, "Set F3_MINUTES > 0 before running benchmark-r2")
        require(hourly > 0 and budget > 0, "Set F3_HOURLY > 0 and F3_BUDGET > 0 before running benchmark-r2")
        compare_r2(max_minutes, hourly, budget)
        return
    if mode == "benchmark-r3":
        require(FINAL.is_file(), "Missing trained f3signal.safetensors")
        require(sha(FINAL) == (BASE / "complete.sha").read_text().strip(), "Unverified adapter")
        require(sha(weight("union")) == WEIGHTS["union"]["sha256"], "ControlNet union hash mismatch")
        max_minutes = float(os.getenv("F3_MINUTES", "30"))
        hourly = float(os.getenv("F3_HOURLY", "0"))
        budget = float(os.getenv("F3_BUDGET", "0"))
        require(max_minutes > 0, "Set F3_MINUTES > 0 before running benchmark-r3")
        require(hourly > 0 and budget > 0, "Set F3_HOURLY > 0 and F3_BUDGET > 0 before running benchmark-r3")
        compare_r3(max_minutes, hourly, budget)
        return
    if mode == "benchmark-r4":
        require(FINAL.is_file(), "Missing trained f3signal.safetensors")
        require(sha(FINAL) == (BASE / "complete.sha").read_text().strip(), "Unverified adapter")
        max_minutes = float(os.getenv("F3_MINUTES", "30"))
        hourly = float(os.getenv("F3_HOURLY", "0"))
        budget = float(os.getenv("F3_BUDGET", "0"))
        require(max_minutes > 0, "Set F3_MINUTES > 0 before running benchmark-r4")
        require(hourly > 0 and budget > 0, "Set F3_HOURLY > 0 and F3_BUDGET > 0 before running benchmark-r4")
        compare_r4(max_minutes, hourly, budget)
        return
    require(
        mode in ("train", "resume") and not FINAL.exists(),
        "Already trained or invalid mode",
    )
    extra = resume_args(OUT) if mode == "resume" else []
    require(extra or not list(OUT.glob("*-state")), "Use resume")
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        stage(train, Path(tmp) / "1_f3signal")
        subprocess.run(command(tmp) + extra, check=True, cwd=BASE / "sd-scripts")
    atomic(BASE / "complete.sha", sha(FINAL).encode())


if __name__ == "__main__":
    with lock(BASE):
        main(sys.argv[1])
