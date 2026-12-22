"""Isolated F3 style training and paired Comfy evaluation."""

import csv
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import urlencode

from PIL import Image, ImageOps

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
from workflows import api, empty

CSV = ROOT / "creative/environments/f3_reference/lora.csv"
BASE = HOME / "style-lora"
RIGHTS = BASE / "training-rights.json"
OUT = BASE / "output"
FINAL = OUT / "f3signal.safetensors"
SEED = 314159
EPOCHS = 24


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
        require(sha(FINAL) == (BASE / "complete.sha").read_text(), "Unverified adapter")
        compare(hold)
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
