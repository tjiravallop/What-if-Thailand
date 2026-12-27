"""Phase B R2 selection and private audit bundle."""

import json
import sqlite3
import zipfile
from contextlib import closing

from PIL import Image, ImageDraw, ImageOps

from common import HOME, lock, require, sha

PAIRS = [
    ("F3_" + name, m)
    for m, names in [
        ("hidream", "SOI HOME RACK SEDAN"),
        ("sdxl", "BTS SEDAN RACK SOI_NEAR"),
    ]
    for name in names.split()
]


def entries(root):
    with closing(
        sqlite3.connect((root / "queue.sqlite").as_uri() + "?mode=ro", uri=True)
    ) as db:
        for key, spec, choice, state, h in db.execute(
            "select key,spec,choice,state,hash from jobs"
        ):
            job = json.loads(spec)
            pair = (job["row"]["asset_id"], job["method"])
            if pair in PAIRS:
                yield pair, (job, root / choice / key, state, h)


def select(jobs, previous=None):
    index = {(j["row"]["asset_id"], j["method"]): j for j in jobs}
    chosen = [index[p] for p in PAIRS]
    if previous:
        old = dict(entries(previous))
        for p, j in zip(PAIRS, chosen):
            require(j["seed"] == old[p][0]["seed"], "R1 seed mismatch " + str(p))
    return chosen


def bundle(parent):
    old, new = parent / "phaseB_01", parent / "phaseB_02"
    canvas = Image.new("RGB", (800, 8 * 300), "#202630")
    pen = ImageDraw.Draw(canvas)
    tmp = new / "audit.tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for col, root in enumerate((old, new)):
            rows = dict(entries(root))
            for i, pair in enumerate(PAIRS):
                job, path, state, h = rows[pair]
                x, y = 400 * col, 300 * i
                label = f"R{col + 1} {' '.join(pair)} {state} {job['key'][:8]}"
                pen.text((x + 6, y + 5), label, fill="white", font_size=14)
                if (path / "image.png").exists():
                    require(sha(path / "image.png") == h, "Image hash mismatch")
                    with Image.open(path / "image.png") as im:
                        thumb = ImageOps.contain(im.convert("RGBA"), (385, 260))
                        canvas.paste(
                            thumb, (x + (400 - thumb.width) // 2, y + 30), thumb
                        )
                for name in (
                    "image.png",
                    "workflow.json",
                    "raw_rgb.png",
                    "mask_raw.png",
                    "mask_applied.png",
                    "final_rgba.png",
                    "coverage.json",
                ):
                    if (path / name).is_file():
                        z.write(path / name, f"R{col + 1}/{'_'.join(pair)}/{name}")
                z.writestr(
                    f"R{col + 1}/{'_'.join(pair)}/summary.json",
                    json.dumps(
                        {
                            "seed": job["seed"],
                            "key": job["key"],
                            "state": state,
                            "sha256": h,
                            "qc": json.loads((path / "record.json").read_text())["qc"]
                            if (path / "record.json").exists()
                            else {},
                        }
                    ),
                )
        canvas.save(new / "comparison.png")
        z.write(new / "comparison.png", "comparison.png")
        for name in ("cost.json", "decisions.json"):
            if (new / name).exists():
                z.write(new / name, name)
    tmp.replace(new / "phaseB_02_audit.zip")
    print(new / "phaseB_02_audit.zip")


if __name__ == "__main__":
    with lock(HOME):
        bundle(HOME / "gpu")
