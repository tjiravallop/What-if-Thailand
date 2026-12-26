"""Offline Stage extension checks. --pixels adds real SwiftShader seek tests."""
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

import stage_25d as stage
import studio
from validate_stage_25d import validate_shot

ROOT = Path(__file__).resolve().parents[4]
DEMO = ROOT / "creative/stage_motion_demo"
PIXELS = "--pixels" in sys.argv


class StageMotionTest(unittest.TestCase):
    def setUp(self):
        self.ep = json.loads((DEMO / "episode.json").read_text())
        self.shots = self.ep["shots"]

    def examples(self):
        yield from self.shots
        for preset in ("orbit", "fps", "3ps"):
            q = copy.deepcopy(self.shots[0])
            q["stage"]["camera"] = dict(target="visitor", preset=preset, shake="gait")
            yield q

    def test_contract(self):
        for q in self.examples():
            validate_shot(q)
        for bad in (dict(strideM=0), dict(faceTarget="visitor"), dict(faceTarget="none"),
                    dict(waypoints=[]), dict(motion="idle"), dict(pair="01/Z01"),
                    dict(waypoints=[dict(f=48, at=[0, 0, 1])]),
                    dict(waypoints=[dict(f=1, at=[0, 1, 1])]),
                    dict(waypoints=[dict(f=1, at=[0, 0, 1])]*2)):
            q = copy.deepcopy(self.shots[0])
            q["actors"][0].update(bad)
            with self.assertRaises(ValueError, msg=str(bad)):
                validate_shot(q)
        for bad in (dict(side="center"), dict(shoulder="visitor"), dict(target="none"),
                    dict(roll=50), dict(trigger=-1), dict(shake="jolt"), dict(preset="fly")):
            q = copy.deepcopy(self.shots[2])
            q["stage"]["camera"].update(bad)
            with self.assertRaises(ValueError, msg=str(bad)):
                validate_shot(q)

    def test_motion_cache(self):
        q = self.shots[0]
        with patch.object(stage, "runtime_key", return_value=["fixture"]):
            def movie():
                return studio.movie_name(hashlib.sha256(), {}, [q], DEMO, None)
            base = movie()
            q["actors"][0]["waypoints"][0]["f"] -= 1
            changed = movie()
            self.assertNotEqual(base, changed)
            q["stage"]["camera"]["yaw"] += 1
            self.assertNotEqual(changed, movie())

    def test_fps_range_cache(self):
        q = copy.deepcopy(self.shots[0])
        q["stage"]["camera"] = dict(target="visitor", preset="fps")
        with tempfile.TemporaryDirectory() as folder, patch.object(studio, "verify"):
            prefix = Path(folder) / "tracking-fixture"
            prefix.with_suffix(".mp4").touch()
            prefix.with_suffix(".contacts.json").write_text("[]")
            prefix.with_suffix(".qa.json").write_text(json.dumps([
                dict(localFrame=11, heads=[], poses=[])]))
            job = (str(DEMO), folder, None, [], q, self.ep["series"], 540, 960, 11, 12, "fixture")
            with patch.object(studio, "resolve_shot_assets", side_effect=AssertionError):
                self.assertTrue(studio._render_worker(job)[-1])

    @unittest.skipUnless(PIXELS, "use --pixels for the offline browser")
    def test_seek(self):
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.launch(args=stage.FLAGS, executable_path=os.getenv("CHROME") or shutil.which("chromium"))
            page = browser.new_page()
            page.route("**/*", lambda route: route.abort())
            for path in (stage.THREE, *stage.PLANNERS):
                page.add_script_tag(path=str(path))
            for name in ("rig", "wardrobe", "scenes"):
                page.add_script_tag(path=str(ROOT / f"creative/pose_rig/output/f3-{name}.js"))
            for q in self.examples():
                preset = q["stage"]["camera"]["preset"]
                page.evaluate(stage.SCRIPT.read_text(), dict(shot=q, series=self.ep["series"], width=270))
                first = page.evaluate("frameAt(11)")
                last = page.evaluate("frameAt(" + str(q["frames"]-1) + ")")
                self.assertEqual(first, page.evaluate("frameAt(11)"), preset)
                count = len(q["actors"]) - int(preset == "fps")
                self.assertEqual(len(first["qa"]["heads"]), count)
                self.assertEqual(len(first["qa"]["poses"]), count)
                if q["actors"][0].get("waypoints"):
                    self.assertNotEqual(first["png"], last["png"])
                    self.assertEqual(first["contacts"], [dict(frame=11, actor="visitor", leg=1, fx="step")])
                page.evaluate("window.dispatchEvent(new Event('pagehide'))")
                print("seek OK", preset, flush=True)
            browser.close()


if __name__ == "__main__":
    unittest.main(argv=[sys.argv[0]])
