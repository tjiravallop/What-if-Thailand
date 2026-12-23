import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import lora as L


class StyleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.train, cls.hold = L.dataset()

    def test_permissions(self):
        rows = self.train
        a = L.template(rows)
        with self.assertRaisesRegex(ValueError, "24 missing"):
            L.authorize(rows, a)
        for item in a.values():
            item.update(
                train_allowed=True,
                holder="fixture",
                training_license="fixture",
                evidence="fixture",
            )
        L.authorize(rows, a)
        a[rows[0]["path"]]["sha256"] = "x"
        with self.assertRaises(ValueError):
            L.authorize(rows, a)
        with self.assertRaises(ValueError):
            L.authorize(self.hold, a)

    def test_training_only(self):
        with tempfile.TemporaryDirectory() as root:
            data = Path(root) / "1_f3signal"
            L.stage(self.train, data)
            self.assertEqual(len(list(data.glob("*.png"))), 24)
            self.assertEqual(
                {p.read_text() for p in data.glob("*.txt")},
                {r["caption"] for r in self.train},
            )
            with self.assertRaises(ValueError):
                L.stage(self.hold, Path(root) / "hold")
            args = L.command(root)
            self.assertIn(str(L.weight("sdxl")), args)
            self.assertIn("--network_train_unet_only", args)
            self.assertIn("--save_state", args)

    def test_resume(self):
        with tempfile.TemporaryDirectory() as root:
            d = Path(root)
            (d / "f3signal-000008-state").mkdir()
            with self.assertRaises(ValueError):
                L.resume_args(d)
            p = d / "f3signal-000004-state"
            p.mkdir()
            for file in (
                "optimizer.bin",
                "scheduler.bin",
                "random_states_0.pkl",
                "model.safetensors",
            ):
                (p / file).write_bytes(b"x")
            L.save(p / "train_state.json", {"current_epoch": 4})
            self.assertEqual(
                L.resume_args(d), ["--resume", str(p), "--initial_epoch", "5"]
            )

    def test_pairs(self):
        buf = io.BytesIO()
        Image.new("RGB", (16, 16)).save(buf, "PNG")

        def inputs(g, k):
            return [n["inputs"] for n in g.values() if n["class_type"] == k]

        with (
            tempfile.TemporaryDirectory() as root,
            patch.object(L, "render", return_value=buf.getvalue()) as render,
        ):
            folder = Path(root)
            L.benchmark(self.hold, "style.safetensors", folder)
            self.assertEqual(render.call_count, 12)
            for i, r in enumerate(self.hold, 1):
                a, b = [
                    json.loads((folder / f"{i}-{r['group']}-{mode}.json").read_text())
                    for mode in ("before", "after")
                ]
                self.assertFalse(inputs(a, "LoraLoader"))
                self.assertEqual(inputs(b, "LoraLoader")[0]["strength_model"], 0.8)
                for g in (a, b):
                    self.assertEqual(
                        inputs(g, "CLIPTextEncode")[0]["text"], r["caption"]
                    )
                    self.assertEqual(inputs(g, "KSampler")[0]["seed"], L.SEED + i - 1)
                    self.assertFalse(inputs(g, "LoadImage"))
            self.assertTrue((folder / "comparison.png").is_file())


class BenchmarkR2Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.preset = L.r2_rows()

    @staticmethod
    def _nodes(g, kind):
        return [n["inputs"] for n in g.values() if n["class_type"] == kind]

    @staticmethod
    def _mock_render(g):
        # Return RGBA with partial opaque box when alpha nodes are present, else RGB.
        has_alpha = any(n["class_type"] == "JoinImageWithAlpha" for n in g.values())
        buf = io.BytesIO()
        if has_alpha:
            im = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            for x in range(16, 48):
                for y in range(16, 48):
                    im.putpixel((x, y), ((x * 5) % 255, (y * 7) % 255, 140, 255))
        else:
            im = Image.new("RGB", (64, 64), (30, 50, 70))
            for x in range(10, 54):
                for y in range(10, 54):
                    im.putpixel((x, y), ((x * 4) % 255, (y * 6) % 255, 120))
        im.save(buf, "PNG")
        return buf.getvalue()

    def test_benchmark_r2_graph_and_prompts(self):
        self.assertEqual(tuple(r["asset_id"] for r in self.rows), L.R2_ASSETS)
        for row in self.rows:
            aid = row["asset_id"]
            cat = row["category"]
            seed = L.r2_seed(row)
            has_layout = (L.LAYOUTS_DIR / f"{aid}.svg").is_file()
            layout_name = f"f3_layout_{aid}.png" if has_layout else None
            seen_samplers = []
            for w in L.R2_WEIGHTS:
                g = L.graph_r2(
                    row,
                    self.preset,
                    seed,
                    lora_name="f3signal-test.safetensors" if w is not None else None,
                    lora_weight=w,
                    layout=layout_name,
                )
                # No IP-Adapter anywhere
                self.assertFalse(self._nodes(g, "IPAdapterModelLoader"))
                self.assertFalse(self._nodes(g, "CLIPVisionLoader"))
                self.assertFalse(self._nodes(g, "IPAdapterAdvanced"))
                # LoRA check
                loras = self._nodes(g, "LoraLoader")
                if w is None:
                    self.assertFalse(loras)
                else:
                    self.assertEqual(len(loras), 1)
                    self.assertEqual(loras[0]["strength_model"], w)
                    self.assertEqual(loras[0]["strength_clip"], 0.0)
                # Prompt check (subject-first + R2 positive + combined negatives)
                clips = self._nodes(g, "CLIPTextEncode")
                pos_text, neg_text = clips[0]["text"], clips[1]["text"]
                self.assertTrue(pos_text.startswith(row["description"]))
                self.assertTrue(pos_text.endswith(L.R2_POSITIVE_STYLE))
                self.assertIn("photorealistic", neg_text)
                self.assertIn("floating symbols", neg_text)
                cat_neg_first = self.preset["negative_by_category"][cat].split(",")[0].strip()
                asset_neg_first = self.preset["negative_by_asset"][aid].split(",")[0].strip()
                self.assertIn(cat_neg_first, neg_text)
                self.assertIn(asset_neg_first, neg_text)
                # ControlNet check
                cns = self._nodes(g, "ControlNetApplyAdvanced")
                self.assertEqual(bool(cns), has_layout)
                self.assertEqual(len(self._nodes(g, "LoadImage")), 1 if has_layout else 0)
                # Alpha check for PROPS / NEAR
                alphas = self._nodes(g, "JoinImageWithAlpha")
                self.assertEqual(bool(alphas), cat in L.CUT)
                # Consistent sampler params across all 5 columns
                ks = self._nodes(g, "KSampler")[0]
                seen_samplers.append(
                    (ks["seed"], ks["steps"], ks["cfg"], ks["sampler_name"], ks["scheduler"])
                )
            self.assertEqual(len(set(seen_samplers)), 1)
            self.assertEqual(seen_samplers[0], (seed, 28, 6.0, "dpmpp_2m", "karras"))

    def test_benchmark_r2_run_cache_resume_and_zip(self):
        import zipfile

        staged = []
        with (
            tempfile.TemporaryDirectory() as root,
            patch.object(L, "render", side_effect=self._mock_render) as render_mock,
        ):
            folder = Path(root) / "benchmark-r2-deadbeef"
            res1 = L.benchmark_r2(
                self.rows,
                self.preset,
                "f3signal-deadbeef.safetensors",
                "deadbeef" * 8,
                folder,
                max_minutes=30.0,
                hourly=1.0,
                budget=5.0,
                stage_layout_fn=lambda p, n: staged.append((p.name, n)),
            )
            self.assertEqual(render_mock.call_count, 30)
            self.assertEqual(len(staged), 4)  # 4 scenes have layouts
            self.assertEqual(res1["cost"]["generated"], 30)
            self.assertEqual(res1["cost"]["cached"], 0)
            self.assertEqual(res1["cost"]["completed"], 30)
            self.assertIsNone(res1["cost"]["stopped_reason"])
            self.assertEqual(res1["qc_summary"]["failed"], 0)
            self.assertTrue(res1["sheet"].is_file())
            self.assertTrue(res1["zip"].is_file())

            with zipfile.ZipFile(res1["zip"]) as z:
                names = set(z.namelist())
                self.assertIn("contact_sheet_6x5.png", names)
                self.assertIn("cost.json", names)
                self.assertIn("qc_summary.json", names)
                self.assertEqual(len([n for n in names if n.endswith("/image.png")]), 30)
                self.assertEqual(len([n for n in names if n.endswith("/workflow.json")]), 30)
                self.assertEqual(len([n for n in names if n.endswith("/record.json")]), 30)

            # Second run should hit 100% cache (0 new renders)
            render_mock.reset_mock()
            res2 = L.benchmark_r2(
                self.rows,
                self.preset,
                "f3signal-deadbeef.safetensors",
                "deadbeef" * 8,
                folder,
                max_minutes=30.0,
                hourly=1.0,
                budget=5.0,
                stage_layout_fn=lambda p, n: staged.append((p.name, n)),
            )
            self.assertEqual(render_mock.call_count, 0)
            self.assertEqual(res2["cost"]["generated"], 0)
            self.assertEqual(res2["cost"]["cached"], 30)
            self.assertEqual(res2["cost"]["completed"], 30)

    def test_benchmark_r2_time_cap_and_resume(self):
        # Advance monotonic clock by 60s per call so a 2-minute cap stops after 2 items,
        # then a subsequent run resumes and completes all 30 items.
        clock = {"t": 1000.0}

        def fake_mono():
            val = clock["t"]
            clock["t"] += 30.0
            return val

        with (
            tempfile.TemporaryDirectory() as root,
            patch.object(L, "render", side_effect=self._mock_render) as render_mock,
            patch.object(L.time, "monotonic", side_effect=fake_mono),
        ):
            folder = Path(root) / "benchmark-r2-cap"
            res_partial = L.benchmark_r2(
                self.rows,
                self.preset,
                "f3signal-deadbeef.safetensors",
                "deadbeef" * 8,
                folder,
                max_minutes=2.0,
                hourly=1.0,
                budget=10.0,
                stage_layout_fn=lambda p, n: None,
            )
            self.assertIsNotNone(res_partial["cost"]["stopped_reason"])
            self.assertIn("time_cap_reached", res_partial["cost"]["stopped_reason"])
            partial_done = res_partial["cost"]["completed"]
            self.assertGreater(partial_done, 0)
            self.assertLess(partial_done, 30)
            self.assertTrue(res_partial["zip"].is_file())

            # Resume with plenty of time cap
            render_mock.reset_mock()
            res_full = L.benchmark_r2(
                self.rows,
                self.preset,
                "f3signal-deadbeef.safetensors",
                "deadbeef" * 8,
                folder,
                max_minutes=500.0,
                hourly=1.0,
                budget=100.0,
                stage_layout_fn=lambda p, n: None,
            )
            self.assertIsNone(res_full["cost"]["stopped_reason"])
            self.assertEqual(res_full["cost"]["cached"], partial_done)
            self.assertEqual(res_full["cost"]["generated"], 30 - partial_done)
            self.assertEqual(render_mock.call_count, 30 - partial_done)
            self.assertEqual(res_full["cost"]["completed"], 30)


class BenchmarkR3Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.preset = L.r3_rows()

    @staticmethod
    def _nodes(g, kind):
        return [n["inputs"] for n in g.values() if n["class_type"] == kind]

    @staticmethod
    def _mock_render(g):
        buf = io.BytesIO()
        im = Image.new("RGB", (64, 64), (30, 50, 70))
        for x in range(10, 54):
            for y in range(10, 54):
                im.putpixel((x, y), ((x * 4) % 255, (y * 6) % 255, 120))
        im.save(buf, "PNG")
        return buf.getvalue()

    def _seed_r2_cache(self, r2_folder):
        for row in self.rows:
            aid = row["asset_id"]
            cdir = r2_folder / "cases" / f"{aid}__lora_0.8"
            cdir.mkdir(parents=True, exist_ok=True)
            img_path = cdir / "image.png"
            raw = self._mock_render({})
            finished = L.r2_finish(raw, row)
            L.atomic(img_path, finished)
            g = L.graph_r2(
                row,
                self.preset,
                L.r2_seed(row),
                lora_name="f3signal-deadbeef.safetensors",
                lora_weight=0.8,
                layout=f"f3_layout_{aid}.png",
            )
            L.save(cdir / "workflow.json", g)
            L.save(
                cdir / "record.json",
                {
                    "asset_id": aid,
                    "category": row["category"],
                    "column": "lora_0.8",
                    "label": "LoRA 0.8",
                    "lora_weight": 0.8,
                    "strength_clip": 0.0,
                    "seed": L.r2_seed(row),
                    "layout": f"f3_layout_{aid}.png",
                    "cache_key": "r2-cached-" + aid,
                    "image_sha256": L.sha(img_path),
                    "elapsed_s": 1.23,
                    "cached": False,
                    "qc": {"errors": [], "warnings": []},
                },
            )

    def test_r3_missing_r2_cache_blocks_before_render(self):
        with (
            tempfile.TemporaryDirectory() as root,
            patch.object(L, "render", side_effect=self._mock_render) as render_mock,
        ):
            r2_dir = Path(root) / "benchmark-r2-missing"
            r3_dir = Path(root) / "benchmark-r3-out"
            with self.assertRaisesRegex(ValueError, "R2 cache missing"):
                L.benchmark_r3(
                    self.rows,
                    self.preset,
                    "f3signal-deadbeef.safetensors",
                    "deadbeef" * 8,
                    r2_dir,
                    r3_dir,
                    max_minutes=30.0,
                    hourly=1.0,
                    budget=5.0,
                    stage_layout_fn=lambda p, n: None,
                )
            self.assertEqual(render_mock.call_count, 0)

    def test_r3_graphs_prompts_and_controlnet(self):
        self.assertEqual(tuple(r["asset_id"] for r in self.rows), L.R3_ASSETS)
        for row in self.rows:
            aid = row["asset_id"]
            seed = L.r2_seed(row)
            _, r2_neg = L.r2_prompts(row, self.preset)
            for slug, _, mode_tag, cn_strength in L.R3_COLUMNS:
                if mode_tag == "r2_cache":
                    continue
                g = L.graph_r2(
                    row,
                    self.preset,
                    seed,
                    lora_name="f3signal-deadbeef.safetensors",
                    lora_weight=L.R3_LORA_WEIGHT,
                    layout=f"f3_layout_{aid}.png" if cn_strength is not None else None,
                    style_prompt=L.R3_POSITIVE_STYLE,
                    controlnet_strength=cn_strength,
                )
                # No IP-Adapter
                self.assertFalse(self._nodes(g, "IPAdapterAdvanced"))
                # LoRA 0.8 UNet-only
                loras = self._nodes(g, "LoraLoader")
                self.assertEqual(len(loras), 1)
                self.assertEqual(loras[0]["strength_model"], 0.8)
                self.assertEqual(loras[0]["strength_clip"], 0.0)
                # Prompt & identical negative
                clips = self._nodes(g, "CLIPTextEncode")
                self.assertTrue(clips[0]["text"].startswith(row["description"]))
                self.assertTrue(clips[0]["text"].endswith(L.R3_POSITIVE_STYLE))
                self.assertEqual(clips[1]["text"], r2_neg)
                # ControlNet 0.7 / 0.35 / OFF
                cns = self._nodes(g, "ControlNetApplyAdvanced")
                if cn_strength is None:
                    self.assertFalse(cns)
                    self.assertFalse(self._nodes(g, "LoadImage"))
                else:
                    self.assertEqual(len(cns), 1)
                    self.assertEqual(cns[0]["strength"], cn_strength)
                    self.assertEqual(len(self._nodes(g, "LoadImage")), 1)
                # Same seed & sampler as R2
                ks = self._nodes(g, "KSampler")[0]
                self.assertEqual(
                    (ks["seed"], ks["steps"], ks["cfg"], ks["sampler_name"], ks["scheduler"]),
                    (seed, 28, 6.0, "dpmpp_2m", "karras"),
                )

    def test_r3_run_reuses_colA_generates_9_zip_under_30mb_and_resumes(self):
        import zipfile

        staged = []
        with (
            tempfile.TemporaryDirectory() as root,
            patch.object(L, "render", side_effect=self._mock_render) as render_mock,
        ):
            r2_dir = Path(root) / "benchmark-r2-deadbeef"
            r3_dir = Path(root) / "benchmark-r3-deadbeef"
            self._seed_r2_cache(r2_dir)

            res1 = L.benchmark_r3(
                self.rows,
                self.preset,
                "f3signal-deadbeef.safetensors",
                "deadbeef" * 8,
                r2_dir,
                r3_dir,
                max_minutes=30.0,
                hourly=1.0,
                budget=5.0,
                stage_layout_fn=lambda p, n: staged.append((p.name, n)),
            )
            self.assertEqual(render_mock.call_count, 9)
            self.assertEqual(len(staged), 3)
            self.assertEqual(res1["cost"]["reused_r2"], 3)
            self.assertEqual(res1["cost"]["generated"], 9)
            self.assertEqual(res1["cost"]["cached"], 0)
            self.assertEqual(res1["cost"]["completed"], 12)
            self.assertIsNone(res1["cost"]["stopped_reason"])
            self.assertTrue(res1["sheet"].is_file())
            self.assertTrue(res1["zip"].is_file())
            self.assertLessEqual(res1["zip"].stat().st_size, L.R3_ZIP_MAX_BYTES)

            # Full-res PNGs stored on VM for all 9 newly generated cases
            vm_pngs = list((r3_dir / "cases").glob("*/image.png"))
            self.assertEqual(len(vm_pngs), 9)

            with zipfile.ZipFile(res1["zip"]) as z:
                names = set(z.namelist())
                self.assertIn("contact_sheet_3x4.jpg", names)
                self.assertIn("cost.json", names)
                self.assertIn("qc_summary.json", names)
                self.assertEqual(len([n for n in names if n.endswith("/preview.jpg")]), 12)
                self.assertEqual(len([n for n in names if n.endswith("/workflow.json")]), 12)
                self.assertEqual(len([n for n in names if n.endswith("/record.json")]), 12)
                self.assertFalse([n for n in names if n.endswith(".png")])

            # Second run should hit 100% cache (0 new renders, 3 R2 reused + 9 R3 cached)
            render_mock.reset_mock()
            res2 = L.benchmark_r3(
                self.rows,
                self.preset,
                "f3signal-deadbeef.safetensors",
                "deadbeef" * 8,
                r2_dir,
                r3_dir,
                max_minutes=30.0,
                hourly=1.0,
                budget=5.0,
                stage_layout_fn=lambda p, n: staged.append((p.name, n)),
            )
            self.assertEqual(render_mock.call_count, 0)
            self.assertEqual(res2["cost"]["reused_r2"], 3)
            self.assertEqual(res2["cost"]["cached"], 9)
            self.assertEqual(res2["cost"]["generated"], 0)
            self.assertEqual(res2["cost"]["completed"], 12)


class BenchmarkR4Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.preset = L.r4_rows()

    @staticmethod
    def _nodes(g, kind):
        return [n["inputs"] for n in g.values() if n["class_type"] == kind]

    @staticmethod
    def _mock_render(g):
        buf = io.BytesIO()
        im = Image.new("RGB", (64, 64), (30, 50, 70))
        for x in range(10, 54):
            for y in range(10, 54):
                im.putpixel((x, y), ((x * 4) % 255, (y * 6) % 255, 120))
        im.save(buf, "PNG")
        return buf.getvalue()

    def test_r4_graphs_subjects_and_new_seeds(self):
        self.assertEqual(tuple(r["asset_id"] for r in self.rows), L.R3_ASSETS)
        by_id = {r["asset_id"]: r for r in self.rows}
        self.assertIn("no stairs", by_id["F3_HOME"]["description"].lower())
        self.assertIn("tactile paving", by_id["F3_BTS"]["description"].lower())
        self.assertIn("not an indoor corridor", by_id["F3_BTS"]["description"].lower())
        self.assertIn("rain", by_id["F3_SOI"]["description"].lower())

        for row in self.rows:
            old_seed = L.r2_seed(row)
            _, r2_neg = L.r2_prompts(row, self.preset)
            r4_seeds = [L.r4_seed(row, s) for s in L.R4_SEED_SLOTS]
            self.assertEqual(len(set(r4_seeds)), 4)
            self.assertNotIn(old_seed, r4_seeds)
            for seed in r4_seeds:
                g = L.graph_r2(
                    row,
                    self.preset,
                    seed,
                    lora_name="f3signal-deadbeef.safetensors",
                    lora_weight=L.R3_LORA_WEIGHT,
                    layout=None,
                    style_prompt=L.R3_POSITIVE_STYLE,
                    controlnet_strength=None,
                )
                self.assertFalse(self._nodes(g, "IPAdapterAdvanced"))
                self.assertFalse(self._nodes(g, "ControlNetApplyAdvanced"))
                self.assertFalse(self._nodes(g, "LoadImage"))
                loras = self._nodes(g, "LoraLoader")
                self.assertEqual(len(loras), 1)
                self.assertEqual(loras[0]["strength_model"], 0.8)
                self.assertEqual(loras[0]["strength_clip"], 0.0)
                clips = self._nodes(g, "CLIPTextEncode")
                self.assertTrue(clips[0]["text"].startswith(row["description"]))
                self.assertTrue(clips[0]["text"].endswith(L.R3_POSITIVE_STYLE))
                self.assertEqual(clips[1]["text"], r2_neg)
                ks = self._nodes(g, "KSampler")[0]
                self.assertEqual(
                    (ks["seed"], ks["steps"], ks["cfg"], ks["sampler_name"], ks["scheduler"]),
                    (seed, 28, 6.0, "dpmpp_2m", "karras"),
                )

    def test_r4_run_12_images_zip_under_30mb_and_cache(self):
        import zipfile

        with (
            tempfile.TemporaryDirectory() as root,
            patch.object(L, "render", side_effect=self._mock_render) as render_mock,
        ):
            folder = Path(root) / "benchmark-r4-deadbeef"
            res1 = L.benchmark_r4(
                self.rows,
                self.preset,
                "f3signal-deadbeef.safetensors",
                "deadbeef" * 8,
                folder,
                max_minutes=30.0,
                hourly=1.0,
                budget=5.0,
            )
            self.assertEqual(render_mock.call_count, 12)
            self.assertEqual(res1["cost"]["generated"], 12)
            self.assertEqual(res1["cost"]["cached"], 0)
            self.assertEqual(res1["cost"]["completed"], 12)
            self.assertIsNone(res1["cost"]["stopped_reason"])
            self.assertTrue(res1["sheet"].is_file())
            self.assertTrue(res1["zip"].is_file())
            self.assertLessEqual(res1["zip"].stat().st_size, L.R3_ZIP_MAX_BYTES)
            self.assertEqual(len(list((folder / "cases").glob("*/image.png"))), 12)

            with zipfile.ZipFile(res1["zip"]) as z:
                names = set(z.namelist())
                self.assertIn("contact_sheet_3x4.jpg", names)
                self.assertIn("cost.json", names)
                self.assertIn("qc_summary.json", names)
                self.assertEqual(len([n for n in names if n.endswith("/preview.jpg")]), 12)
                self.assertEqual(len([n for n in names if n.endswith("/workflow.json")]), 12)
                self.assertEqual(len([n for n in names if n.endswith("/record.json")]), 12)

            render_mock.reset_mock()
            res2 = L.benchmark_r4(
                self.rows,
                self.preset,
                "f3signal-deadbeef.safetensors",
                "deadbeef" * 8,
                folder,
                max_minutes=30.0,
                hourly=1.0,
                budget=5.0,
            )
            self.assertEqual(render_mock.call_count, 0)
            self.assertEqual(res2["cost"]["generated"], 0)
            self.assertEqual(res2["cost"]["cached"], 12)
            self.assertEqual(res2["cost"]["completed"], 12)



