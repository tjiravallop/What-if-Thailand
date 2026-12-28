"""Run from any directory in the P3-D checkout, using only Python 3 stdlib."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import struct
import subprocess

here = Path(__file__).resolve().parent
root = here.parents[3]


def read(name):
    return json.loads((here / name).read_text(encoding="utf8"))


def unique(rows, key, count):
    index = {row[key]: row for row in rows}
    assert len(index) == len(rows) == count, key
    return index


c = read("MATERIAL_CONTRACT.json")
m = read(c["manifest"])
assert (c["manifestVersion"], c["assets"], c["options"]) == (m["version"], m["assets"], m["options"])
a = unique(c["assets"], "assetId", 19)
assert len({x["materialId"] for x in a.values()}) == 12
audit = read("../p3/ASSET_AUDIT.json")
limits = c["maxMapByKit"]
assert limits == {x["id"]: x["maxMap"] for x in audit["kits"]} and len(limits) == 20
registry = read("REGISTRY.json")
sources = unique(registry["sources"], "id", 239)
materials = unique(registry["materialAssets"], "id", 19)
assert materials.keys() == a.keys() and not sources.keys() & materials.keys()
assert {k: v["path"] for k, v in sources.items()} == {x["id"]: x["path"] for x in audit["files"]}
paths = set(subprocess.check_output(["git", "ls-tree", "-rz", "--name-only", c["base"]], cwd=root).decode().split("\0"))
hashes = defaultdict(list)
for key, s in sources.items():
    assert s["path"] in paths and s["category"] and s["rightsFlag"]
    hashes[s["sha256"]].append(key)
    if key.startswith("T09"):
        assert s["rightsFlag"] == "RIGHTS_PENDING"
assert [sorted(v) for v in hashes.values() if len(v) > 1] == [["T34.near", "prop_t34_rolling_shutter"]]
pages = {}
regions = set()
for key, x in a.items():
    path = (here / c["assetRoot"] / x["path"]).resolve()
    r = materials[key]
    assert str(path.relative_to(root)) == r["path"] in paths
    if path not in pages:
        raw = path.read_bytes()
        pages[path] = sha256(raw).hexdigest(), list(struct.unpack(">II", raw[16:24]))
    assert pages[path] == (x["sha256"], x["dimensions"]) == (r["sha256"], r["px"])
    assert x["licenseStatus"] == r["sourceStatus"] and r["rightsFlag"] == "RIGHTS_PENDING"
    rect = x["atlasRect"]
    assert r["rect"] == rect
    regions.add((path, tuple(rect or [])))
    if rect:
        w, h = x["dimensions"]
        l, t, right, b = rect
        assert 0 <= l < right <= w and 0 <= t < b <= h and x["wrap"] == "CC"
        assert x["uvScale"] == [(right-l)/w, (b-t)/h]
        assert x["uvOffset"] == [l/w, 1-b/h]
assert len(pages) == 13 and len(regions) == 19
expected = []
for line in (here / "../../../bts_visual_demo/BINDINGS.md").read_text().splitlines():
    if line.startswith("| ") and line.count("|") == 6 and not line.startswith("| Material"):
        expected.append([v.strip() for v in line.strip("|").split("|")])
rows = c["bindings"]
assert len(rows) == len({tuple(r[k] for k in c["lookup"]) for r in rows}) == 39
assert set(limits) - {r["kitId"] for r in rows} == {"stairs"}
for row, target in zip(rows, expected, strict=True):
    kit, asset = row["kitId"], a[row["assetId"]]
    assert kit in asset["compatibleKitIds"] and row["materialId"] == asset["materialId"]
    assert max(asset["dimensions"]) <= row["maxMap"] == limits[kit]
    assert [row[k] for k in ("materialId","assetId","kitId","part")] == target[:4]
    assert row["shots"] == (["SH01","SH02","SH03","SH04"] if target[4]=="All" else target[4].split(", "))
for n in range(1, 5):
    ids = [r["assetId"] for r in rows if f"SH0{n}" in r["shots"]]
    counts = len(ids), len(set(ids)), len({a[i]["path"] for i in ids})
    assert counts == ((38,18,12) if n < 3 else (39,19,13))
    print(f"SH0{n}", counts)
print("Static data only: 239 source records, 12 materials, 19 assets, 13 PNG, 20 kits, 39 bindings")
