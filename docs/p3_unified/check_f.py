"""Offline P3-F handoff check for the BTS cut and the E.1 loader pin."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / ".agents/skills/wit-production/scripts"
sys.path.insert(0, str(SCRIPTS))
import bts_visual
import unified_audio


class Integration(unittest.TestCase):
    def test_loader(self):
        options = dict(version="P3-E.1", glb=dict(
            path=bts_visual.KETTLE, sha256=bts_visual.PIN, at=[.2, 0, .4], yaw=90))
        payload = bts_visual.bundle(options, pixels=True)
        self.assertIn("OneSceneGLB", payload["source"])
        self.assertEqual(payload["loader"], bts_visual.LOADER_PIN)
        options["glb"]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            bts_visual.bundle(options)

    def test_cut_contacts(self):
        # SH03/04 have explicit stride lengths. SH02 needs a live rig.
        ep = json.loads((ROOT / "creative/bts_unified_demo/episode.json").read_text())
        data = subprocess.check_output(["node", "-e", """
const motion = require('./.agents/skills/wit-production/scripts/world_motion.js')
const {shots} = require('./creative/bts_unified_demo/episode.json')
const rows = []
let base = 0
for (const q of shots) {
  if (['SH03','SH04'].includes(q.id)) {
    const actor = q.actors.find(a => a.id === 'A')
    const sample = motion.compile({frames:q.frames, actors:[actor]})
    for (let i = 0; i < q.frames; i++) {
      const {at,phase,contacts} = sample(i)[0]
      rows.push({frame:base+i, at, phase, contacts:contacts.map(c =>
        ({...c, shot:q.id, localFrame:i, frame:base+i}))})
    }
  }
  base += q.frames
}
console.log(JSON.stringify(rows))
"""], cwd=ROOT)
        rows = json.loads(data)
        by_frame = {r["frame"]: r for r in rows}
        for field in ("at", "phase"):
            self.assertEqual(by_frame[239][field], by_frame[240][field])
        contacts = [c for r in rows for c in r["contacts"]]
        self.assertTrue(contacts)
        total = sum(q["frames"] for q in ep["shots"])
        ep["foley"] = {"cues": []}
        events = list(unified_audio.events(ep, contacts + contacts, total))
        self.assertEqual([e["f0"] for e in events], [c["frame"] for c in contacts])
        print("A SH03/04 steps", [e["f0"] for e in events])
        print("A positions f231-248", len({tuple(by_frame[i]["at"]) for i in range(231,249)}))


if __name__ == "__main__":
    unittest.main()
