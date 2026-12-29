"""Validate with 04's unchanged selector and catalog extracted from the pinned ref."""
import json
from pathlib import Path
import sys

src = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(src))
from motion_audio_selector import resolve_timeline

data = json.loads(Path(sys.argv[2]).read_text())
events = data["events"]
assert all(0 <= e["frame"] < 534 and len(e["at_m"]) == 3 for e in events)
assert len({(e["frame"], e["actor"]) for e in events}) == len(events)
report = resolve_timeline(events, hold_windows=data["hold_windows"])
assert data["fps"] == report["fps"] == 24
assert not report["rejected"], report["rejected"]
assert len(events) == report["accepted_count"]
for e, cue in zip(events, report["accepted"]):
    assert e["frame"] == cue["frame"] and e["type"] == cue["type"]
    print(e["frame"], e["type"], e["part"], cue["sound_id"])
