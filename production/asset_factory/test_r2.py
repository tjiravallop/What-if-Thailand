import tempfile
import unittest
from pathlib import Path

from PIL import Image

import assets
import r2
import workflows as wf
from common import ROOT


class R2(unittest.TestCase):
    def test_selection(self):
        jobs = r2.select(
            assets.plan(
                ROOT / "creative/environments/f3_reference/smoke.csv", smoke=True
            )
        )
        self.assertEqual(len(jobs), 8)
        for job in jobs:
            row = job["row"]
            nodes = list(job["graph"].values())
            types = [n["class_type"] for n in nodes]
            self.assertTrue(nodes[1]["inputs"]["text"].startswith(row["description"]))
            if job["method"] == "hidream":
                self.assertNotIn("IPAdapterAdvanced", types)
                self.assertEqual(
                    "LoadImage" in types, row["asset_id"] not in ("F3_RACK", "F3_SEDAN")
                )
            elif "layout" in job["sources"]:
                self.assertIn("ControlNetApplyAdvanced", types)

    def test_override(self):
        row = {
            "category": "FAR",
            "asset_id": "a",
            "width": 1600,
            "height": 1920,
            "description": "d",
            "camera": "c",
            "preset": {
                "negative": "old",
                "negative_by_category": {"FAR": ["x"]},
                "negative_by_asset": {"a": "y"},
                "ip_adapter_weight_by_category": {"FAR": 0.21},
                "hidream_style_reference_by_asset": {"a": False},
            },
        }
        g = wf.graph(row, "sdxl", 12, "ref", "layout")
        self.assertEqual(g["3"]["inputs"]["text"], "old, x, y")
        self.assertEqual(
            next(n for n in g.values() if n["class_type"] == "IPAdapterAdvanced")[
                "inputs"
            ]["weight"],
            0.21,
        )
        g = wf.graph(row, "hidream", 12, "ref", "layout")
        self.assertEqual(
            [
                n["inputs"]["image"]
                for n in g.values()
                if n["class_type"] == "LoadImage"
            ],
            ["layout"],
        )

    def test_invalid(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder)
            row = {
                "category": "NEAR",
                "width": 1600,
                "height": 1920,
                "asset_id": "F3_SOI_NEAR",
            }
            im = Image.new("RGBA", (96, 112), (40, 50, 60, 0))
            im.info.update(
                raw_rgb=assets.png(im.convert("RGB")),
                mask_raw=assets.png(im.getchannel("A")),
            )
            out = assets.finish(im, row)
            out.save(p / "image.png")
            checks = assets.qc(p / "image.png", {"row": row}, p / "ref.png")
            assets.diagnostics(p, im, out, checks)
            self.assertEqual(checks["errors"], ["alpha", "blank"])
            for name in ("raw_rgb", "mask_raw", "mask_applied", "final_rgba"):
                self.assertTrue((p / (name + ".png")).exists())
            for key in ("raw_coverage", "before_resize", "after_resize"):
                self.assertEqual(checks[key], 0)
