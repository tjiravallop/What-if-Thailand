"""Read catalog data only. No checkout, fetch or execution of team code."""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = {
    "assets": "6d97fc602bf71b1cbd5a38e6f7258efb4c355646",
    "camera": "5390d9bb6a1c7fa3a53899ac8bbe8c07801bd892",
    "motion": "f73f74d6a6c944b87d3f652fe861531ab861d5f1",
    "audio": "13e86663e76974576f0bd546aa5738298aafcb01",
    "terrain": "27b1d12b0b0705013c882a6b474384b3fa0f8418",
}


def load(team, name):
    spec = f"{PINS[team]}:creative/library/{team}/{name}"
    data = subprocess.check_output(["git", "show", spec], cwd=HERE)
    if name.endswith("jsonl"):
        return [json.loads(line) for line in data.splitlines()]
    return json.loads(data)


class Catalog:
    def __init__(self):
        self.pins = dict(PINS)
        self.patterns = {p["id"]: p for c in json.loads((HERE/"catalog.json").read_text())["categories"]
                         for p in c["patterns"]}
        self.records = {"direction": self.patterns}
        for kind, team, name, key, field in [
            ("motion", "motion", "motions", "motions", "id"),
            ("camera", "camera", "cameras", "presets", "id"),
            ("recipe", "camera", "recipes", "recipes", "id"),
            ("sound", "audio", "CATALOG", "items", "sound_id"),
        ]:
            self.records[kind] = {r[field]: r for r in load(team, name+".json")[key]}
        index = load("assets","search_index.json")["entries"]
        self.asset = {x["id"]: x for x in load("assets","assets.jsonl")}
        for kind, categories in {"character": ["character"], "prop": ["prop_2d","prop_3d"],
                                 "environment": ["environment_3d","scene_plate"]}.items():
            self.records[kind] = {k: dict(r, status=self.asset[k]["status"])
                                  for k,r in index.items() if r["category"] in categories
                                  and (kind != "character" or k.startswith("actor:"))}
        self.guard = load("assets","cast_collision_rules.json")
        try:
            cases = load("terrain","manifest.json")["matrixResults"]
        except subprocess.CalledProcessError:
            cases = {}
            self.pins["terrain"] = None
        self.records["terrain"] = {k: {"status":"ADAPT"} for k in cases}

    def ref(self, kind, key):
        r = self.records[kind].get(key)
        if r is None:
            return dict(id=None, need=key, status="MISSING", rights="UNVERIFIED")
        status = r.get("status","READY")
        if status not in ("READY","MISSING"):
            status = "ADAPT"
        rights = r.get("rightsTier") or r.get("license") or "INTERNAL_REVIEW"
        if r.get("blocked"):
            rights = "BLOCKED"
        return dict(id=key, need=key, status=status, rights=rights)

    def cast_errors(self, cast):
        seen = {}
        reserved = self.guard["reservedPairs"]
        for role, ref in cast.items():
            key = ref["id"]
            if key not in self.records["character"]:
                continue
            pair = key.split(":")[1]
            outfit, head = pair.split("/")
            for feature in ("pair:"+pair, "head:"+head, "outfit:"+outfit):
                if feature in seen:
                    yield f"CAST_COLLISION {role}/{seen[feature]} {feature}"
                seen[feature] = role
            for item in reserved:
                if role not in item["actors"] and (item["pair"] == pair or item["head"] == head):
                    yield f"CAST_RESERVED {role} {pair} {item['actors']}"
            for lock in self.guard["pendingRecastLocks"]:
                if role == lock["actor_code"] and pair != lock["locked_pair_for_ep001"]:
                    yield f"CAST_LOCK {role}"
            if pair == "01/01A" and "actor:09/09A" in [v["id"] for v in cast.values()]:
                yield "CAST_COLLISION special 01/01A + 09/09A"
