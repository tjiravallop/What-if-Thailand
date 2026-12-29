"""Check offline skill routes and phase 2 regression bounds without a render."""
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent


def search(*args):
    result = subprocess.check_output([sys.executable, root / "find.py", "--detail", *args])
    return [json.loads(line) for line in result.splitlines()]


expected = set("freeze flinch retreat glance stop flee escape cover".split())
adapted = search("--route", "adapter")
assert {r["id"] for r in adapted} == expected
assert all(r["status"] == "READY" and r["adapter"]["clip"] == r["id"]
           and "oneScene" not in r for r in adapted)
native = search("--route", "native")
assert len(native) == 26 and all("adapter" not in r for r in native)
assert len(search("--status", "MISSING")) == 12
assert len(search("--status", "ADAPT")) == 187
assert search("stop")[0]["id"] == "stop"
assert any(r["id"] == "retreat" for r in search("ถอย", "--domain", "human"))
assert [r["id"] for r in search("M095")] == ["f3.zWalkReach"]
qa = json.loads((root / "phase2-qa.json").read_text())
assert len(qa) == 24
for pair in ["02/02A", "07/07A", "W05/T05"]:
    rows = [r for r in qa if r["pair"] == pair]
    assert {r["id"] for r in rows} == expected
    assert rows[0]["first"] == 0 and rows[-1]["end"] == 534
    assert all(a["end"] == b["first"] == b["action"] - 8 for a, b in zip(rows, rows[1:]))
# Regression limits for this fixture, not production approval thresholds.
assert all(r["slip"] < .000001 and r["otherSlip"] < .017 and
           r["seam"] < .095 and r["acc"] < .275 for r in qa)
print("OK: 233 records, 8 adapter routes, 3 casts, 21 transitions")
