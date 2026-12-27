import io
import json
import tempfile
import unittest
import zipfile
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch

from PIL import Image

import color_benchmark as cb


def _mock_presets_file(root):
    data = {
        "order": ["NATURAL", "WARM", "VIBRANT", "DRAMA", "NIGHT", "THRILLER"],
        "presets": {
            "NATURAL": {
                "positive": "natural daylight palette, clean neutral concrete",
                "negative": "heavy teal and orange, neon purple",
                "palette": {"ink": "#141724", "primary": "#D8D3C8", "sky": "#9DC6E0"},
                "lighting": "bright natural midday sunlight from upper left",
            },
            "WARM": {
                "positive": "warm family golden afternoon palette, soft terracotta",
                "negative": "cold cyan shadows, gloomy grey",
                "palette": {"ink": "#141724", "primary": "#F2D5A7", "accent": "#E8A24B"},
                "lighting": "soft golden late-afternoon sun from upper left",
            },
            "VIBRANT": {
                "positive": "vibrant lively graphic novel palette, sunlit mango yellow",
                "negative": "dull muddy greys, grim darkness",
                "palette": {"ink": "#141724", "primary": "#F7E7C4", "accent": "#FF6B4A"},
                "lighting": "high-clarity bright tropical sun from upper left",
            },
            "DRAMA": {
                "positive": "melancholic slate blue-grey overcast palette",
                "negative": "cheerful golden sun, neon colors",
                "palette": {"ink": "#141724", "primary": "#9AA8B5", "shadow": "#2D3B4A"},
                "lighting": "diffused overcast monsoon daylight from above",
            },
            "NIGHT": {
                "positive": "deep indigo and violet night city palette",
                "negative": "daylight sky, midday sun",
                "palette": {"ink": "#141724", "primary": "#262854", "accent": "#D95BA6"},
                "lighting": "deep night ambient indigo with cool urban light",
            },
            "THRILLER": {
                "positive": "classic thriller muted slate teal and warm amber highlights",
                "negative": "bright midday sun, pastel candy colors",
                "palette": {"ink": "#141724", "primary": "#15243C", "accent": "#FFAE4A"},
                "lighting": "warm amber illumination from upper left, muted teal fill",
            },
        },
    }
    p = root / "mock_color_presets.json"
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return p


class ColorBenchmarkTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.presets_path = _mock_presets_file(self.root)
        # Bright warm/red image intentionally far from legacy teal/amber reference
        im = Image.new("RGB", (64, 64), (240, 210, 140))
        for x in range(8, 56):
            for y in range(8, 56):
                im.putpixel((x, y), ((x * 7) % 255, 200, (y * 5) % 255))
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        self.png = buf.getvalue()

    def test_style_color_separation_and_18_job_matrix(self):
        self.assertNotIn("teal", cb.COLOR_NEUTRAL_STYLE.lower())
        self.assertNotIn("amber", cb.COLOR_NEUTRAL_STYLE.lower())

        jobs, scenes, order, _, _ = cb.plan_color(
            "f3signal-test.safetensors", "a" * 64, presets_path=self.presets_path
        )
        self.assertEqual(len(scenes), 3)
        self.assertEqual(tuple(s["asset_id"] for s in scenes), cb.TARGET_SCENES)
        self.assertEqual(tuple(order), cb.EXPECTED_PRESETS)
        self.assertEqual(len(jobs), 18)

        seeds_by_scene = {}
        for j in jobs:
            aid = j["asset_id"]
            pname = j["preset_name"]
            seeds_by_scene.setdefault(aid, set()).add(j["seed"])
            # Subject stripped of hardcoded teal/amber
            self.assertNotIn("teal", j["clean_subject"].lower())
            self.assertNotIn("amber", j["clean_subject"].lower())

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
            pos_text, neg_text = clips[0], clips[1]
            self.assertIn(j["color_preset"]["positive"], pos_text)
            self.assertIn(j["color_preset"]["lighting"], pos_text)
            self.assertIn(j["color_preset"]["negative"].split(",")[0].strip(), neg_text)
            if pname != "THRILLER":
                self.assertNotIn("teal", pos_text.lower())
                self.assertNotIn("amber", pos_text.lower())

        # Same seed within each scene across all 6 presets
        self.assertTrue(all(len(s) == 1 for s in seeds_by_scene.values()))

    def test_non_blocking_color_qc_and_run_cache_zip(self):
        jobs, scenes, order, presets_map, presets_sha = cb.plan_color(
            "f3signal-test.safetensors", "a" * 64, presets_path=self.presets_path
        )
        out_dir = self.root / "benchmark-color-out"
        with (
            patch.object(cb, "comfy", return_value=nullcontext()) as server,
            patch.object(cb.L, "render", return_value=self.png) as render,
        ):
            ok1 = cb.run_color_benchmark(
                out_dir,
                jobs,
                scenes,
                order,
                presets_map,
                "f3signal-test.safetensors",
                "a" * 64,
                presets_sha,
                hourly=1.0,
                budget=5.0,
                minutes=30.0,
            )
            self.assertTrue(ok1)
            self.assertEqual(render.call_count, 18)

            summary = json.loads((out_dir / "qc_summary.json").read_text())
            self.assertTrue(summary["legacy_palette_qc_disabled"])
            self.assertEqual(summary["completed"], 18)
            self.assertEqual(summary["failed"], 0)
            self.assertEqual(len(summary["color_reports"]), 18)
            # Legacy palette distance must NOT trigger a 'palette' warning/error
            for item in summary["items"]:
                self.assertNotIn("palette", item["qc"]["warnings"])
                self.assertNotIn("palette", item["qc"]["errors"])
                self.assertIn("mean_hex", item["color_report"])
                self.assertTrue(item["color_report"]["non_blocking"])

            zip_p = out_dir / "f3_color_benchmark_aaaaaaaa.zip"
            self.assertTrue(zip_p.is_file())
            self.assertLess(zip_p.stat().st_size, cb.ZIP_MAX_BYTES)
            with zipfile.ZipFile(zip_p) as z:
                self.assertIsNone(z.testzip())
                names = set(z.namelist())
                self.assertIn("contact_sheet_3x6.jpg", names)
                self.assertIn("cost.json", names)
                self.assertIn("qc_summary.json", names)
                self.assertEqual(len([n for n in names if n.endswith("/preview.jpg")]), 18)
                self.assertEqual(len([n for n in names if n.endswith("/workflow.json")]), 18)
                self.assertEqual(len([n for n in names if n.endswith("/record.json")]), 18)

            # Second run should hit 18/18 cache without starting ComfyUI
            render.reset_mock()
            ok2 = cb.run_color_benchmark(
                out_dir,
                jobs,
                scenes,
                order,
                presets_map,
                "f3signal-test.safetensors",
                "a" * 64,
                presets_sha,
                hourly=1.0,
                budget=5.0,
                minutes=30.0,
            )
            self.assertTrue(ok2)
            self.assertEqual(render.call_count, 0)
            self.assertEqual(server.call_count, 1)
            cost = json.loads((out_dir / "cost.json").read_text())
            self.assertEqual(cost["cache_hits"], 18)
            self.assertEqual(cost["generated"], 0)
