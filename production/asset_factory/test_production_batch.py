import json
import re
import tempfile
import unittest
import zipfile
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import lora as L
import production_batch as pb
import watchdog


class ProductionBatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        im = Image.new("RGB", (64, 64), (30, 50, 70))
        for x in range(10, 54):
            for y in range(10, 54):
                im.putpixel((x, y), ((x * 4) % 255, (y * 6) % 255, 120))
        self.png = pb._png_bytes(im)

    def test_plan_batch_01_72_jobs_and_preset_r4(self):
        jobs, active_assets, paused = pb.plan_batch(
            pb.DEFAULT_CSV, "f3signal-test.safetensors", "a" * 64, categories=("FAR",), seeds=3
        )
        self.assertEqual(len(active_assets), 24)
        self.assertEqual(len(jobs), 72)
        self.assertEqual(paused, {"MID": 2, "NEAR": 4})

        # Determinism check
        jobs2, _, _ = pb.plan_batch(
            pb.DEFAULT_CSV, "f3signal-test.safetensors", "a" * 64, categories=("FAR",), seeds=3
        )
        self.assertEqual([j["key"] for j in jobs], [j["key"] for j in jobs2])

        by_asset = {}
        for j in jobs:
            self.assertRegex(j["key"], r"^[0-9a-f]{64}$")
            self.assertEqual(j["row"]["category"], "FAR")
            self.assertEqual(j["method"], "sdxl_r4")
            by_asset.setdefault(j["row"]["asset_id"], []).append(j["seed"])

            g = j["graph"]
            nodes = {n["class_type"]: n["inputs"] for n in g.values()}
            self.assertFalse(any("IPAdapter" in k or "ControlNet" in k for k in nodes))
            self.assertFalse("LoadImage" in nodes)
            self.assertEqual(nodes["LoraLoader"]["strength_model"], 0.8)
            self.assertEqual(nodes["LoraLoader"]["strength_clip"], 0.0)
            ks = nodes["KSampler"]
            self.assertEqual(
                (ks["seed"], ks["steps"], ks["cfg"], ks["sampler_name"], ks["scheduler"]),
                (j["seed"], 28, 6.0, "dpmpp_2m", "karras"),
            )
            clips = [n["inputs"]["text"] for n in g.values() if n["class_type"] == "CLIPTextEncode"]
            self.assertTrue(clips[0].startswith(j["row"]["description"]))
            self.assertTrue(clips[0].endswith(L.R3_POSITIVE_STYLE))
            self.assertIn("photorealistic", clips[1])
            self.assertIn("floating symbols", clips[1])

        self.assertEqual(len(by_asset), 24)
        self.assertTrue(all(len(set(seeds)) == 3 for seeds in by_asset.values()))

    def test_future_csv_without_code_changes_and_validation_guards(self):
        # Brand new CSV works without code edits
        csv_p = self.home / "batch_02.csv"
        csv_p.write_text(
            "asset_id,category,series,episode,camera,description,reference,width,height,variants\n"
            'B02_TEST_A,FAR,SHARED,EP004,eye_level_one_point,"Thai riverside pier at dusk, clear actor walkway, no people, no text",creative/environments/handoff/T30/far.png,1600,1920,1\n'
            'B02_TEST_B,FAR,SHARED,EP004,eye_level_one_point,"Thai night clinic exterior, clear actor sidewalk, no people, no text",creative/environments/handoff/T44/far.png,1600,1920,1\n',
            encoding="utf-8",
        )
        jobs, assets, paused = pb.plan_batch(csv_p, "f3signal-test.safetensors", "b" * 64, categories=("FAR",), seeds=3)
        self.assertEqual(len(assets), 2)
        self.assertEqual(len(jobs), 6)
        self.assertEqual(paused, {})

        # Reject duplicate ID already in HANDOFF_INDEX.json
        dup_csv = self.home / "bad_dup.csv"
        dup_csv.write_text(
            "asset_id,category,series,episode,camera,description,reference,width,height,variants\n"
            'T25,FAR,SHARED,EP004,eye_level_one_point,"Duplicate scene id test",creative/environments/handoff/T25/far.png,1600,1920,1\n',
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "Duplicate or invalid asset_id"):
            pb.plan_batch(dup_csv, "f3signal-test.safetensors", "b" * 64)

    def test_run_resume_cache_watchdog_reviewer_and_zip(self):
        jobs, _, paused = pb.plan_batch(
            pb.DEFAULT_CSV, "f3signal-test.safetensors", "a" * 64, categories=("FAR",), seeds=3
        )
        subset = jobs[:6]  # 2 assets x 3 seeds
        root = self.home / "gpu" / "batch_01_test"

        with (
            patch.object(pb, "comfy", return_value=nullcontext()) as server,
            patch.object(pb.L, "render", side_effect=[self.png, pb.Limit()]) as render,
        ):
            def run():
                return pb.run_batch(
                    root, "batch_01_test", subset, "a" * 64, paused, hourly=1.0, budget=2.0, minutes=30.0
                )

            # Run 1 stops after 1 image due to Limit
            self.assertFalse(run())
            self.assertFalse(watchdog.saved(self.home))

            # Run 2 resumes and completes remaining 5 images
            render.side_effect = None
            render.return_value = self.png
            self.assertTrue(run())
            self.assertEqual(render.call_count, 7)

            # Run 3 hits 100% cache (0 new renders, Comfy not started)
            self.assertTrue(run())
            self.assertEqual(server.call_count, 2)

            # Watchdog compatibility verified!
            self.assertTrue(watchdog.saved(self.home))

            # Reviewer files verified!
            decisions = json.loads((root / "decisions.json").read_text())
            self.assertEqual(len(decisions), 6)
            for item in decisions:
                self.assertEqual(item["state"], "done")
                cdir = root / item["choice"] / item["key"]
                for fn in ("image.png", "workflow.json", "record.json", "black.png", "white.png", "alpha.png", "reference.png"):
                    self.assertTrue((cdir / fn).is_file(), f"Missing {fn}")

            # Overview ZIP <= 30MB verified!
            zpath = root / "batch_01_test_overview.zip"
            self.assertTrue(zpath.is_file())
            self.assertLess(zpath.stat().st_size, pb.ZIP_MAX_BYTES)
            with zipfile.ZipFile(zpath) as z:
                self.assertIsNone(z.testzip())
                names = set(z.namelist())
                self.assertIn("cost.json", names)
                self.assertIn("qc_summary.json", names)
                self.assertIn("decisions.json", names)
                self.assertIn("contact_overview.jpg", names)
                sheets = [n for n in names if n.startswith("contact_sheets/") and n.endswith(".jpg")]
                self.assertEqual(len(sheets), 2)
                self.assertEqual(json.loads(z.read("cost.json"))["cache_hits"], 6)
                self.assertEqual(json.loads(z.read("qc_summary.json"))["completed"], 6)

    def test_color_preset_csv_12x3_cache_key_and_nonblocking_qc(self):
        # Mock 12-scene Batch 02 CSV exercising all 6 color presets without depending on 02's branch
        presets = ("NATURAL", "WARM", "VIBRANT", "DRAMA", "NIGHT", "THRILLER")
        lines = [
            "asset_id,category,series,episode,camera,description,reference,width,height,variants,color_preset"
        ]
        for i in range(12):
            cp = presets[i % 6]
            lines.append(
                f'B02_MOCK_{i:02d},FAR,SHARED,EP002,eye_level_one_point,'
                f'"Thai urban scene number {i}, wide clear floor for actor placement, clean plate, no text",'
                f"creative/environments/handoff/T30/far.png,1600,1920,1,{cp}"
            )
        csv_p = self.home / "mock_batch_02.csv"
        csv_p.write_text("\n".join(lines) + "\n", encoding="utf-8")

        jobs, assets, paused = pb.plan_batch(
            csv_p, "f3signal-test.safetensors", "c" * 64, categories=("FAR",), seeds=3
        )
        self.assertEqual(len(assets), 12)
        self.assertEqual(len(jobs), 36)
        self.assertEqual(paused, {})
        self.assertEqual({j["color_preset"] for j in jobs}, set(presets))

        # Verify LoRA 0.8 / CN OFF / IP OFF and compose_color_prompts applied
        for j in jobs:
            nodes = {n["class_type"]: n["inputs"] for n in j["graph"].values()}
            self.assertFalse(any("IPAdapter" in k or "ControlNet" in k for k in nodes))
            self.assertEqual(nodes["LoraLoader"]["strength_model"], 0.8)
            self.assertEqual(nodes["LoraLoader"]["strength_clip"], 0.0)
            clips = [n["inputs"]["text"] for n in j["graph"].values() if n["class_type"] == "CLIPTextEncode"]
            if j["color_preset"] != "THRILLER":
                self.assertNotIn("teal", clips[0].lower())
                self.assertNotIn("amber", clips[0].lower())

        # Cache key MUST change when color_preset changes for the same scene
        csv_changed = self.home / "mock_batch_02_changed.csv"
        csv_changed.write_text(
            csv_p.read_text(encoding="utf-8").replace(",NATURAL\n", ",NIGHT\n", 1),
            encoding="utf-8",
        )
        jobs_changed, _, _ = pb.plan_batch(
            csv_changed, "f3signal-test.safetensors", "c" * 64, categories=("FAR",), seeds=3
        )
        self.assertNotEqual(jobs[0]["key"], jobs_changed[0]["key"])
        self.assertEqual(jobs[3]["key"], jobs_changed[3]["key"])  # unaffected scene keeps same key

        # Invalid color_preset must fail before GPU
        bad_csv = self.home / "mock_bad_color.csv"
        bad_csv.write_text(
            "asset_id,category,series,episode,camera,description,reference,width,height,variants,color_preset\n"
            'B02_BAD,FAR,SHARED,EP002,eye_level_one_point,"Bad color test, no text",creative/environments/handoff/T30/far.png,1600,1920,1,NEON_FAKE\n',
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "Unknown color_preset"):
            pb.plan_batch(bad_csv, "f3signal-test.safetensors", "c" * 64)

        # End-to-end 3-job subset run: non-blocking color QC + Reviewer + Watchdog + ZIP
        subset = jobs[:3]
        root = self.home / "gpu" / "batch_02_color_test"
        with (
            patch.object(pb, "comfy", return_value=nullcontext()),
            patch.object(pb.L, "render", return_value=self.png),
        ):
            ok = pb.run_batch(
                root, "batch_02_color_test", subset, "c" * 64, {}, hourly=1.0, budget=2.0, minutes=30.0
            )
            self.assertTrue(ok)
            self.assertTrue(watchdog.saved(self.home))
            decisions = json.loads((root / "decisions.json").read_text())
            self.assertEqual(len(decisions), 3)
            for item in decisions:
                self.assertEqual(item["color_preset"], "NATURAL")
                self.assertNotIn("palette", item["qc"]["warnings"])
                rec = json.loads((root / item["choice"] / item["key"] / "record.json").read_text())
                self.assertIn("color_report", rec)
                self.assertTrue(rec["color_report"]["non_blocking"])

