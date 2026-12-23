import json
import tempfile
import time
import unittest
import zipfile
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw

import props as p


class PropsTests(unittest.TestCase):
    def setUp(self):
        self.jobs = list(p.plan("test.safetensors"))
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        im = Image.new("RGBA", (120, 90))
        d = ImageDraw.Draw(im)
        d.rectangle((10, 10, 100, 70), fill="red", outline="black", width=3)
        self.png = p.assets.png(im)

    def test_matrix(self):
        self.assertEqual(len(self.jobs), 18)
        pairs = set()
        for i in range(0, 18, 3):
            block = self.jobs[i : i + 3]
            self.assertEqual(len({j[1] for j in block}), 1)
            self.assertEqual(tuple(j[2] for j in block), p.COLS)
            for row, seed, w, g in block:
                aid = row["asset_id"]
                pairs.add((aid, seed))
                nodes = {n["class_type"]: n["inputs"] for n in g.values()}
                self.assertFalse(
                    any("ControlNet" in k or "IPAdapter" in k for k in nodes)
                )
                self.assertEqual(nodes["KSampler"]["seed"], seed)
                prompt = g[nodes["KSampler"]["positive"][0]]["inputs"]["text"]
                self.assertTrue(prompt.startswith(p.SUBJECTS[aid][0]))
                self.assertIn("f3signal", prompt)
                self.assertEqual(nodes.get("LoraLoader", {}).get("strength_model"), w)
                self.assertTrue(
                    {"RemoveBackground", "InvertMask", "JoinImageWithAlpha"}
                    <= nodes.keys()
                )
        self.assertEqual(len(pairs), 6)

    def test_alpha(self):
        row = self.jobs[-1][0]
        path = self.root / "alpha.png"
        for fill, flag in [
            (None, "missing or small subject"),
            ("white", "possible background"),
        ]:
            Image.new("RGBA", (1600, 1920), fill).save(path)
            q = p.inspect(path, row)
            self.assertIn("alpha", q["errors"])
            self.assertIn(flag, q["warnings"])

    def test_resume_and_export(self):
        with (
            patch.object(p, "comfy", return_value=nullcontext()) as server,
            patch.object(p.L, "render", side_effect=[self.png, p.Limit()]) as render,
        ):

            def run():
                return p.run(self.root, self.jobs, 1, 1, 30)

            self.assertFalse(run())
            render.side_effect = None
            render.return_value = self.png
            self.assertTrue(run())
            self.assertEqual(render.call_count, 19)
            self.assertTrue(run())
            self.assertEqual(server.call_count, 2)
            path = self.root / "props.zip"
            self.assertLess(path.stat().st_size, 30_000_000)
            with zipfile.ZipFile(path) as z:
                self.assertIsNone(z.testzip())
                self.assertIn("contact.jpg", z.namelist())
                self.assertEqual(json.loads(z.read("cost.json"))["cache_hits"], 18)
                self.assertEqual(json.loads(z.read("qc_summary.json"))["completed"], 18)

    def test_cap(self):
        with (
            patch.object(p, "comfy", return_value=nullcontext()),
            patch.object(p.L, "render", side_effect=lambda _: time.sleep(1)),
        ):
            self.assertFalse(p.run(self.root, self.jobs, 1, 0.00001, 30))
            self.assertEqual(
                json.loads((self.root / "cost.json").read_text())["generated"], 0
            )
            with self.assertRaises(ValueError):
                p.run(self.root, self.jobs, 1, float("nan"), 30)
