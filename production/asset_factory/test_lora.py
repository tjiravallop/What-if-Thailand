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
