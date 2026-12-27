"""Portable checks for worksheet, inventory and optional WIT timeline alignment."""
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
PSV = ROOT.parents[2] / "episodes/EP003/r04/script.psv" if len(ROOT.parents) > 2 else None


def run(script, *args):
    return subprocess.run([sys.executable, str(ROOT / "scripts" / script), *args],
                          encoding="utf8", capture_output=True)


class TestSkill(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)

    def sheet(self, path, fps, frames):
        proc = run("cues.py", str(path), "--fps", fps, "--expect-frames", str(frames))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return list(csv.DictReader(proc.stdout.splitlines()))

    def test_format_and_duration(self):
        rows = self.sheet(ROOT / "examples/demo.csv", "30", 450)
        self.assertEqual([int(r["frames"]) for r in rows], [60, 180, 150, 60])
        for rate, count, seconds in [("25", 9000, 360), ("30000/1001", 30000, 1001)]:
            path = self.tmp / "scene.csv"
            path.write_text(f'end,subject\n{count},"เสียง, ภาพ"\n', encoding="utf-8-sig")
            row = self.sheet(path, rate, count)[0]
            self.assertEqual(row["subject"], "เสียง, ภาพ")
            self.assertEqual(float(row["end_s"]), seconds)

    def test_invalid_input_has_no_partial_output(self):
        for data, rate in [("end\n1\n1","24"), ("end\n2\n1","24"),
                           ("end,start\n1,0","30"), ("end\n4","0"),
                           ("end\n1","1/0"), ("end,end\n1,2","24"),
                           ("end\n1,2","24"), ('end,text\n1,"broken',"24")]:
            path = self.tmp / "bad.csv"
            path.write_text(data, encoding="utf8")
            proc = run("cues.py", str(path), "--fps", rate)
            self.assertEqual((proc.returncode, proc.stdout), (2, ""))

    @unittest.skipUnless(shutil.which("git"), "Git not available")
    def test_inventory(self):
        repo = self.tmp / "repo"
        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        path = repo / "episodes" / "demo" / "director.js"
        path.parent.mkdir(parents=True)
        path.write_text("// demo", encoding="utf8")
        data = json.loads(run("inspect_engine.py", str(repo)).stdout)
        self.assertTrue(data["git_status_available"])
        self.assertIn("episodes/demo/director.js", data["candidates"])
        self.assertTrue(data["changes"])

    def events(self, rows=None, fps="24"):
        path = ROOT / "examples/events.csv"
        if rows is not None:
            header = path.read_text(encoding="utf8").splitlines()[0]
            path = self.tmp / "events.csv"
            path.write_text("\n".join([header, *rows]), encoding="utf8")
        return run("event_map.py", str(ROOT / "examples/counter.csv"), str(path),
                   "--fps", fps, "--sample-rate", "48000")

    def test_cut_contact_and_cross_track(self):
        proc = self.events()
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = {r["id"]: r for r in csv.DictReader(proc.stdout.splitlines())}
        self.assertEqual(len(rows), 16)
        self.assertEqual(rows["contact"]["start"], "114")
        self.assertEqual(rows["contact"]["sample_start"], "228000")
        self.assertEqual(rows["line1"]["crosses_cut"], "1")
        self.assertEqual(rows["listen"]["crosses_cut"], "0")
        self.assertEqual(rows["room"]["sample_end"], "384000")
        self.assertFalse(any(r["overlap_with"] for r in rows.values()))

    def test_overlap_and_fractional_sample_boundaries(self):
        proc = self.events(["a,Q01,vo,1,48,a", "b,Q02,vo,0,1,b", "c,Q02,vo,1,2,c"],
                           fps="30000/1001")
        self.assertEqual(proc.returncode, 2)
        rows = list(csv.DictReader(proc.stdout.splitlines()))
        self.assertEqual([r["overlap_with"] for r in rows], ["", "a", ""])
        self.assertEqual(rows[0]["sample_start"], "1602")
        self.assertEqual(rows[0]["sample_end"], "78478")
        self.assertEqual(rows[1]["sample_end"], rows[2]["sample_start"])

    def test_invalid_events(self):
        for lines in [["a,Q01,vo,48,1,a"], ["b,Q04,vo,0,37,b"], ["c,Q01,vo,0,0,c"],
                      ["d,Q00,vo,0,2,d"], ["e,Q01,vo,0,1,e","e,Q02,vo,0,1,e"]]:
            proc = self.events(lines)
            self.assertEqual((proc.returncode, proc.stdout), (2, ""))

    def test_links(self):
        for page in ROOT.rglob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf8")):
                if not link.startswith(("http:", "https:")):
                    self.assertTrue((page.parent / link).is_file(), link)

    @unittest.skipUnless(PSV and PSV.is_file(), "no EP003 R04 in this checkout")
    def test_ep003_reference(self):
        rows = self.sheet(PSV, "24", 3576)
        ref = (ROOT / "references/ep003.md").read_text(encoding="utf8")
        groups = re.findall(r"\| Q(\d+)(?:–(\d+))? (\d+)–(\d+) \|", ref)
        cue = 1
        for first, last, start, end in groups:
            self.assertEqual(cue, int(first))
            self.assertEqual(rows[cue-1]["start"], start)
            cue = int(last or first)+1
            self.assertEqual(rows[cue-2]["end"], end)
        self.assertEqual(cue-1, len(rows))
        self.assertEqual(len(rows), 40)
        self.assertEqual(int(rows[31]["end"])-int(rows[23]["start"]), 924)


if __name__ == "__main__":
    unittest.main(verbosity=2)
