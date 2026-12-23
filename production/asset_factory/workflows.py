"""Comfy native API graphs. No UI node IDs or remote inference."""

import io
import json
import math
import os
import shutil
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

from common import COMFY, HOME, LOCK, atomic, digest, require, weight
from provision import verify_code, verify_weights

METHODS = ("sdxl", "hidream")
CUT = {"PROPS", "NEAR", "MID", "FX"}


def graph(row, method, seed, ref, layout):
    cut = row["category"] in CUT
    prop = row["category"] == "PROPS"
    width, height = row["width"], row["height"]
    ratio = min(1536 / max(width, height), 1024 / math.sqrt(width * height))
    size = {
        "width": max(64, round(width * ratio / 32) * 32),
        "height": max(64, round(height * ratio / 32) * 32),
        "batch_size": 1,
    }
    preset = row.get("preset", {})
    cat, aid = row["category"], row["asset_id"]
    layer = (
        "Single centered intact object on a plain backdrop"
        if prop
        else "Foreground occluder on a contrasting background"
        if cut
        else "Empty clean background plate"
    )
    layer = preset.get("layers", {}).get(cat, layer)
    if aid == "F3_SOI_NEAR" and method == "sdxl":
        layer += " Picturing only the awning and downpipe as one solid dark silhouette on a uniform light studio matte, no street, no scenery."
    style = preset.get(
        "positive",
        "Thai graphic cartoon, clean dark outlines, flat cel colors, soft directional shadows, no lettering, no people",
    )
    prompt = ". ".join((row["description"], row["camera"], layer, style))

    def text(value):
        return ", ".join(value) if isinstance(value, list) else value

    negative = ", ".join(
        filter(
            None,
            map(
                text,
                [
                    preset.get(
                        "negative",
                        "photorealism, watermark, letters, crowd, text, noise"
                        if method == "sdxl"
                        else "",
                    ),
                    preset.get("negative_by_category", {}).get(cat, ""),
                    preset.get("negative_by_asset", {}).get(aid, ""),
                ],
            ),
        )
    )
    use_ref = method == "sdxl" or preset.get(
        "hidream_style_reference_by_asset", {}
    ).get(aid, aid not in ("F3_RACK", "F3_SEDAN"))
    if method == "hidream":
        # Choose the closest native O1 training bucket rather than SDXL's 1 MP latent.
        shapes = [
            (2048, 2048),
            (2304, 1728),
            (2560, 1440),
            (2496, 1664),
            (3104, 1312),
            (2304, 1792),
        ]
        size["width"], size["height"] = min(
            shapes + [(h, w) for w, h in shapes],
            key=lambda x: abs(math.log(x[0] / x[1] * height / width)),
        )
        if use_ref:
            prompt += (
                " Use image one only for palette and stroke, do not copy its objects."
            )
        if layout:
            prompt += " Follow the geometry of image " + ("two." if use_ref else "one.")
    g = {}

    def node(kind, **inputs):
        key = str(len(g) + 1)
        g[key] = {"class_type": kind, "inputs": inputs}
        return [key, 0]

    ck = node("CheckpointLoaderSimple", ckpt_name=weight(method).name)
    clip, vae = [ck[0], 1], [ck[0], 2]
    pos = node("CLIPTextEncode", clip=clip, text=prompt)
    neg = node("CLIPTextEncode", clip=clip, text=negative)
    image = node("LoadImage", image=ref) if use_ref else None
    guide = node("LoadImage", image=layout) if layout else None
    if method == "sdxl":
        ip = node("IPAdapterModelLoader", ipadapter_file=weight("ip").name)
        vision = node("CLIPVisionLoader", clip_name=weight("vision").name)
        model = node(
            "IPAdapterAdvanced",
            model=ck,
            ipadapter=ip,
            clip_vision=vision,
            image=image,
            weight=float(
                preset.get("ip_adapter_weight_by_category", {}).get(
                    cat, {"PROPS": 0.3, "NEAR": 0.35}.get(cat, 0.55)
                )
            ),
            weight_type="style transfer",
            combine_embeds="concat",
            start_at=0.0,
            end_at=0.8,
            embeds_scaling="V only",
        )
        if guide:
            cn = node("ControlNetLoader", control_net_name=weight("union").name)
            cn = node(
                "SetUnionControlNetType",
                control_net=cn,
                type="canny/lineart/anime_lineart/mlsd",
            )
            pos = node(
                "ControlNetApplyAdvanced",
                positive=pos,
                negative=neg,
                control_net=cn,
                image=guide,
                strength=0.7,
                start_percent=0.0,
                end_percent=0.8,
                vae=vae,
            )
            neg = [pos[0], 1]
        latent = node("EmptyLatentImage", **size)
        samples = node(
            "KSampler",
            model=model,
            seed=seed,
            steps=28,
            cfg=6.0,
            sampler_name="dpmpp_2m",
            scheduler="karras",
            positive=pos,
            negative=neg,
            latent_image=latent,
            denoise=1.0,
        )
    else:
        model = node("ModelNoiseScale", model=ck, noise_scale=7.6)
        refs = {
            f"images.image_{i}": v
            for i, v in enumerate(filter(None, (image, guide)), 1)
        }
        if refs:
            pos = node("HiDreamO1ReferenceImages", positive=pos, negative=neg, **refs)
            neg = [pos[0], 1]
        sigmas = node(
            "BasicScheduler", model=model, scheduler="normal", steps=28, denoise=1.0
        )
        sampler = node("SamplerLCM", s_noise=1.0, s_noise_end=1.0, noise_clip_std=2.5)
        latent = node("EmptyHiDreamO1LatentImage", **size)
        samples = node(
            "SamplerCustom",
            model=model,
            add_noise=True,
            noise_seed=seed,
            cfg=1.0,
            positive=pos,
            negative=neg,
            sampler=sampler,
            sigmas=sigmas,
            latent_image=latent,
        )
    output = node("VAEDecode", samples=samples, vae=vae)
    if cut:
        bg = node("LoadBackgroundRemovalModel", bg_removal_name=weight("biref").name)
        mask = node(
            "RemoveBackground", bg_removal_model=bg, image=output, resolution=1024
        )
        if aid.startswith("F3_"):
            node("SaveImage", images=output, filename_prefix="F3/raw_rgb")
            node(
                "SaveImage",
                images=node("MaskToImage", mask=mask),
                filename_prefix="F3/mask_raw",
            )
        # Comfy masks represent transparency, BiRefNet returns foreground opacity.
        output = node(
            "JoinImageWithAlpha", image=output, alpha=node("InvertMask", mask=mask)
        )
    node(
        "SaveImage",
        images=output,
        filename_prefix="F3/" + row["asset_id"] + "_" + method + "_" + str(seed),
    )
    return g


class LocalOnly(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise ValueError("Comfy redirects disabled")


def api(route, data=None, raw=False):
    port = int(os.getenv("F3_PORT", "8188"))
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/" + route,
        data=None if data is None else json.dumps(data).encode(),
        headers={"Content-Type": "application/json"},
    )
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}), LocalOnly())
    with client.open(req, timeout=12) as r:
        body = r.read()
    return body if raw else json.loads(body or b"{}")


def gpu():
    out = subprocess.check_output(
        [
            "nvidia-smi",
            "--query-gpu=utilization.gpu,memory.used,memory.total",
            "--format=csv,noheader,nounits",
        ],
        text=True,
        timeout=10,
    )
    values = [list(map(int, line.split(","))) for line in out.splitlines()]
    return (
        max(v[0] for v in values),
        sum(v[1] for v in values),
        max(v[2] for v in values),
    )


def empty():
    q = api("queue")
    return not q["queue_running"] and not q["queue_pending"]


def check(recover_ticket=None):
    print(subprocess.check_output(["nvidia-smi", "-L"], text=True))
    print("GPU % / used MiB / largest GPU MiB", gpu())
    free = shutil.disk_usage(HOME).free
    print("Free GiB", round(free / 2**30, 1))
    require(free > 5 * 2**30, "Low disk")
    require(
        json.loads((HOME / "accepted.json").read_text())["lock"] == digest(LOCK),
        "License lock changed",
    )
    verify_code()
    verify_weights()
    stats = api("system_stats")
    require(any(d["type"] == "cuda" for d in stats["devices"]), "ComfyUI must use CUDA")
    require(
        stats["system"]["comfyui_version"] == LOCK["code"]["comfy"]["version"],
        "Comfy version",
    )
    schema = api("object_info")
    for method in METHODS:
        sample = graph(
            {
                "category": "PROPS",
                "width": 800,
                "height": 960,
                "asset_id": "probe",
                "camera": "",
                "description": "",
            },
            method,
            1,
            "ref.png",
            "guide.png",
        )
        for n in sample.values():
            name = n["class_type"]
            require(name in schema, "Missing node " + name)
            for key, value in schema[name]["input"].get("required", {}).items():
                if name == "HiDreamO1ReferenceImages" and key == "images":
                    continue
                require(key in n["inputs"], name + " missing " + key)
                choices = (
                    value[0]
                    if isinstance(value[0], list)
                    else value[1].get("options")
                    if len(value) > 1
                    else None
                )
                if choices is not None and name != "LoadImage":
                    require(n["inputs"][key] in choices, f"{name}: unavailable {key}")
    q = api("queue")
    require(
        all(
            recover_ticket and entry[1] == recover_ticket
            for entry in q["queue_running"] + q["queue_pending"]
        ),
        "Comfy queue occupied",
    )


def run(job, ticket, inputs, deadline, stats, recover=False):
    if not recover:
        require(empty(), "Dedicated Comfy instance required")
        for name, data in inputs.items():
            if not any(n["inputs"].get("image") == name for n in job["graph"].values()):
                continue
            atomic(COMFY / "input" / name, data)
        require(time.monotonic() < deadline, "Run cap reached before submission")
        import copy

        prompt = copy.deepcopy(job["graph"])
        for k, n in prompt.items():
            if n["class_type"] == "SaveImage" and k != str(len(prompt)):
                n["inputs"]["filename_prefix"] += "/" + ticket
        prompt[str(len(prompt))]["inputs"]["filename_prefix"] = "F3/" + ticket
        res = api(
            "prompt", {"prompt": prompt, "prompt_id": ticket, "client_id": ticket}
        )
        require(res.get("prompt_id") == ticket, "Prompt ID mismatch")
    while time.monotonic() < deadline:
        stats["vram_mib"] = max(stats["vram_mib"], gpu()[1])
        mem = {
            x.split(":")[0]: int(x.split()[1])
            for x in Path("/proc/meminfo").read_text().splitlines()
            if x.startswith(("MemTotal:", "MemAvailable:"))
        }
        stats["ram_mib"] = max(
            stats["ram_mib"], (mem["MemTotal"] - mem["MemAvailable"]) // 1024
        )
        result = api("history/" + ticket).get(ticket)
        if result:
            require(
                result["status"]["status_str"] == "success",
                "Comfy execution failed: " + ticket,
            )
            out = result["outputs"][str(len(job["graph"]))]["images"][0]
            raw = api("view?" + urllib.parse.urlencode(out), raw=True)
            with Image.open(io.BytesIO(raw)) as im:
                joined = im.copy()
            for k, n in job["graph"].items():
                if n["class_type"] == "SaveImage" and k != str(len(job["graph"])):
                    desc = result["outputs"][k]["images"][0]
                    joined.info[n["inputs"]["filename_prefix"].split("/")[-1]] = api(
                        "view?" + urllib.parse.urlencode(desc), raw=True
                    )
            return joined
        if recover and empty():
            saved = list((COMFY / "output/F3").glob(ticket + "_*.png"))
            if len(saved) == 1:
                with Image.open(saved[0]) as im:
                    joined = im.copy()
                for name in ("raw_rgb", "mask_raw"):
                    paths = list((COMFY / "output/F3" / name).glob(ticket + "_*.png"))
                    if len(paths) == 1:
                        joined.info[name] = paths[0].read_bytes()
                return joined
            raise RuntimeError(
                "Missing prompt history, inspect Comfy output: " + ticket
            )
        time.sleep(1)
    cancel(ticket)
    raise TimeoutError(ticket)


def cancel(ticket):
    # Remove only our queued UUID and interrupt only that UUID if already running.
    api("queue", {"delete": [ticket]})
    api("interrupt", {"prompt_id": ticket})
