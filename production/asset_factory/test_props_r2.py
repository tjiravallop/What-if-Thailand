import io
import json
import tempfile
import time
import unittest
import zipfile
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PIL import Image, ImageDraw

import props_r2 as pr2


class PropsR2Tests(unittest.TestCase):
    def setUp(self):
        self.jobs, self.skipped, self.used_refs = pr2.plan_r2("test.safetensors")
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        im = Image.new("RGBA", (180, 90), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((20, 15, 160, 75), fill=(210, 190, 150, 255), outline=(20, 23, 36, 255), width=4)
        self.png = pr2._png_bytes(im)

    def test_plan_sedan_only_skips_rack_and_blocks_chair(self):
        # F3_RACK has no valid 3-tier shoe rack reference -> skipped; F3_SOI_NEAR paused -> 6 jobs for F3_SEDAN.
        self.assertEqual(len(self.jobs), 6)
        self.assertIn("F3_RACK", self.skipped)
        self.assertNotIn("F3_SOI_NEAR", {j[0]["asset_id"] for j in self.jobs})
        self.assertIn("F3_SEDAN", self.used_refs)
        self.assertFalse(self.used_refs["F3_SEDAN"]["flip_x"])

        for i in range(0, 6, 3):
            block = self.jobs[i : i + 3]
            self.assertEqual(len({j[1] for j in block}), 1)  # same seed across 3 CN cols
            self.assertEqual(tuple(j[2] for j in block), pr2.CN_COLS)
            for row, seed, cn, g, edge_name, _ in block:
                self.assertEqual(row["asset_id"], "F3_SEDAN")
                nodes = {n["class_type"]: n["inputs"] for n in g.values()}
                self.assertFalse(any("IPAdapter" in k for k in nodes))
                self.assertEqual(nodes["LoraLoader"]["strength_model"], 0.5)
                self.assertEqual(nodes["LoraLoader"]["strength_clip"], 0.0)
                self.assertEqual(nodes["ControlNetApplyAdvanced"]["strength"], cn)
                self.assertEqual(nodes["LoadImage"]["image"], edge_name)
                self.assertEqual(nodes["KSampler"]["seed"], seed)
                self.assertTrue(
                    {"RemoveBackground", "InvertMask", "JoinImageWithAlpha"} <= nodes.keys()
                )
                clips = [n["inputs"]["text"] for n in g.values() if n["class_type"] == "CLIPTextEncode"]
                self.assertTrue(clips[0].startswith(pr2.SUBJECTS["F3_SEDAN"][0]))
                self.assertIn("f3signal", clips[0])
                self.assertIn("taxi sign", clips[1])

        # Guard: chair reference for F3_RACK must be rejected
        bad_refs = dict(
            pr2.REFS_R2,
            F3_RACK={
                "path": "creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_wood_chair.png",
                "flip_x": False,
            },
        )
        with self.assertRaisesRegex(ValueError, "Forbidden non-rack"):
            pr2.plan_r2("test.safetensors", refs=bad_refs)

    def test_edge_guide_flip_x_behavior(self):
        ref = pr2.ROOT / pr2.REFS_R2["F3_SEDAN"]["path"]
        raw_normal = pr2.make_edge_guide(ref, (1152, 512), flip_x=False)
        raw_flipped = pr2.make_edge_guide(ref, (1152, 512), flip_x=True)
        with Image.open(io.BytesIO(raw_normal)) as a, Image.open(io.BytesIO(raw_flipped)) as b:
            self.assertEqual(a.size, (1152, 512))
            self.assertEqual(b.size, (1152, 512))
            self.assertNotEqual(raw_normal, raw_flipped)
            self.assertGreater(np.asarray(a).sum(), 0)

    def test_resume_cache_zip_and_cap(self):
        staged = []
        with (
            patch.object(pr2, "comfy", return_value=nullcontext()) as server,
            patch.object(pr2.L, "render", side_effect=[self.png, pr2.Limit()]) as render,
        ):
            def run():
                return pr2.run_r2(
                    self.root,
                    self.jobs,
                    self.skipped,
                    self.used_refs,
                    1,
                    1,
                    30,
                    stage_edge_fn=lambda n, d: staged.append((n, len(d))),
                )

            self.assertFalse(run())
            render.side_effect = None
            render.return_value = self.png
            self.assertTrue(run())
            self.assertEqual(render.call_count, 7)  # 1 + 1(Limit) + 5 remaining
            self.assertTrue(run())  # 100% cache hit
            self.assertEqual(server.call_count, 2)
            self.assertGreaterEqual(len(staged), 1)

            zpath = self.root / "props_r2.zip"
            self.assertLess(zpath.stat().st_size, 30_000_000)
            with zipfile.ZipFile(zpath) as z:
                self.assertIsNone(z.testzip())
                self.assertIn("contact.jpg", z.namelist())
                cost = json.loads(z.read("cost.json"))
                summary = json.loads(z.read("qc_summary.json"))
                self.assertEqual(cost["cache_hits"], 6)
                self.assertEqual(summary["completed"], 6)
                self.assertIn("F3_RACK", summary["skipped"])
                self.assertIn("F3_SEDAN", summary["references"])

        # Cap check
        with (
            patch.object(pr2, "comfy", return_value=nullcontext()),
            patch.object(pr2.L, "render", side_effect=lambda _: time.sleep(1)),
        ):
            cap_dir = self.root / "cap_test"
            self.assertFalse(
                pr2.run_r2(
                    cap_dir,
                    self.jobs,
                    self.skipped,
                    self.used_refs,
                    1,
                    0.00001,
                    30,
                    stage_edge_fn=lambda n, d: None,
                )
            )
            self.assertEqual(json.loads((cap_dir / "cost.json").read_text())["generated"], 0)
            with self.assertRaises(ValueError):
                pr2.run_r2(cap_dir, self.jobs, self.skipped, self.used_refs, 1, float("nan"), 30)
