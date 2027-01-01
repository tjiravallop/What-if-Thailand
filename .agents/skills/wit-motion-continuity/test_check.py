"""Small negative controls for the episode-specific render manifest."""
import json
import tempfile
from pathlib import Path
import unittest
from check import provenance, digest, layout


class RenderLogTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.folder = Path(scratch.name)
        data = {}
        for n in range(1,50):
            path = self.folder / f"S{n:02}.mp4"
            # Test the provenance layer independently of ffmpeg and the renderer.
            path.write_bytes(bytes([n]))
            data[n] = {"sha256":digest(path), "cast":{}}
        for n in (3,9,10,11,13,29,30,32):
            data[n]["cast"]["05/Z05" if n < 29 else "05/05A"] = [0,1]
        data[12]["cast"] = {"02/02A":[600,623],"26/26A":[624,647]}
        data[13]["cast"]["26/26A"] = [648,707]
        data[14]["cast"] = {key:[708,767] for key in ("W05/T05","W08/T08","26/26A")}
        for n in (19,21,45,46,48,49):
            data[n]["source"] = "orig.mp4"
        for child, parent in [(1,13),(2,13),(22,3),(23,3),(27,29),(47,14)]:
            data[child]["source"] = data[parent]["sha256"]
        for n, row in data.items():
            (self.folder / f"S{n:02}.json").write_text(json.dumps(row))

    def reject(self, n, label, **overwrite):
        path = self.folder / f"S{n:02}.json"
        row = json.loads(path.read_text())
        row.update(overwrite)
        path.write_text(json.dumps(row))
        with self.assertRaisesRegex(ValueError,label):
            provenance(self.folder)

    def test_layout(self):
        work = self.folder / "lab"
        work.mkdir()
        clips = work / "clips"
        clips.mkdir()
        for path in self.folder.glob("S*"):
            path.rename(clips / path.name)
        for n in (20,41,42,43):
            path = clips/f"S{n:02}.json"
            meta = json.loads(path.read_text())
            meta["cast"] = {pair:[0,1] for pair in ("13/13A","02/02A","W05/T05","03/03A")}
            path.write_text(json.dumps(meta))
        report = dict(issues=[], coverage={f"S{i:02}":2 for i in range(1,50)},
                      labelCoverage={str(i):dict(frames=2,texts=6,thumbFrames=2) for i in (22,23,24,27,36,38)},
                      phoneFeeds={})
        for n,parent,index in [(22,3,42),(23,3,42),(27,29,68)]:
            name = f"S{parent:02}.mp4"
            report["phoneFeeds"][f"S{n:02}"] = dict(source=name,frame=index,sha256=digest(clips/name))

        def run():
            (work/"readcheck.json").write_text(json.dumps(report))
            layout(work, [{"frames":2,"f0":0,"f1":1}]*49)

        run()
        report["issues"].append({"shot":41,"code":"faceOverlap"})
        with self.assertRaisesRegex(ValueError,"faceOverlap"):
            run()
        report["issues"].clear()
        report["phoneFeeds"]["S22"]["frame"] = 41
        with self.assertRaisesRegex(ValueError,"phone source S22"):
            run()
        report["labelCoverage"]["22"]["thumbFrames"] = 0
        with self.assertRaisesRegex(ValueError,"thumb S22"):
            run()

    def test_valid(self):
        provenance(self.folder)

    def test_shared_wrong_cast(self):
        self.reject(14,"S14 cast",cast={"02/02A":[708,767]})

    def test_stale_insert(self):
        self.reject(23,"rebuild S23",source="older export")

    def test_infected_guard_in_flashback(self):
        self.reject(30,"S30 guard",cast={"05/Z05":[1800,1871]})

    def test_missing_pickup(self):
        self.reject(12,"S12 pickup",cast={"02/02A":[600,647]})

    def test_changed_video(self):
        (self.folder / "S13.mp4").write_bytes(b"replacement")
        with self.assertRaisesRegex(ValueError,"stale S13"):
            provenance(self.folder)


if __name__ == "__main__":
    unittest.main()
