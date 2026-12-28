"""Offline shot contract. No render, catalog, assets or network required."""
import argparse
import json
import math
import re
import subprocess
from pathlib import Path


FACES = ('shock', 'fear', 'anger', 'worry', 'cry', 'smirk', 'happy', 'laugh', 'strain', 'infected')
PRESETS = ('street_d7_chaos', 'street_rush_hour', 'office_d1', 'bts_platform_asok', 'bts_interior', 'clean_neutral')


def require(ok, path):
    if not ok:
        raise ValueError(path)


def fields(obj, path, required, optional=""):
    require(isinstance(obj, dict), path)
    missing = set(required.split()) - obj.keys()
    extra = obj.keys() - set((required + " " + optional).split())
    require(not missing and not extra, f"{path}: missing {sorted(missing)}, unknown {sorted(extra)}")


def number(v):
    return type(v) in (int, float) and math.isfinite(v)


def vector(v, path):
    require(isinstance(v, list) and len(v) == 3 and all(map(number, v)), path)


def token(v, path, pattern=r"[A-Za-z0-9_-]+"):
    require(isinstance(v, str) and re.fullmatch(pattern, v), path)


def camera_preset(c, n, ids):
    fields(c, "camera", "preset target", "framing yaw fovY side shake trigger arc from to shoulder roll")
    kind = c["preset"]
    require(kind in ("tracking", "dolly", "orbit", "ots", "closeup", "fps", "3ps"), "camera.preset")
    token(c["target"], "camera.target")
    require(c["target"] in ids, "camera.target")
    require(c.get("framing", "medium") in ("full", "medium", "close"), "camera.framing")
    side = c.get("side", "center")
    require(side in ("center", "left", "right") or (kind == "tracking" and side == "auto"), "camera.side")
    if kind == "ots":
        token(c.get("shoulder"), "camera.shoulder")
        require(side != "center" and c["shoulder"] in ids - {c["target"]}, "camera.shoulder/side")
    require(c.get("shake", "steady") in ("steady", "walk", "run", "shock", "gait"), "camera.shake")
    trigger = c.get("trigger", 0)
    require(type(trigger) is int and 0 <= trigger < n, "camera.trigger")
    for key in ("fovY", "yaw", "arc", "from", "to", "roll"):
        require(number(c.get(key, 0)), "camera." + key)
    require(20 <= c.get("fovY", 40) <= 75 and abs(c.get("roll", 0)) <= 45, "camera.fovY/roll")
    require(abs(c.get("arc", 0)) <= 360 and min(c.get("from", 1), c.get("to", 1)) > 0, "camera.arc/from/to")


# Runtime subset of the portable schema. Keep 2D F3/P9 routes explicit.
IN_PLACE = ('idle', 'look', 'lookBack', 'walk', 'run', 'sprint')
TRAVEL = ('walk', 'run')


def hits_box(start, end, bounds):
    """Intersect a root segment with a closed XZ rectangle, including endpoints."""
    lo, hi = 0., 1.
    for axis, (left, right) in zip((0, 2), bounds):
        origin = start[axis]
        delta = end[axis] - origin
        if not delta:
            if not left <= origin <= right:
                return False
            continue
        enter, leave = sorted(((left-origin)/delta, (right-origin)/delta))
        lo, hi = max(lo, enter), min(hi, leave)
        if lo > hi:
            return False
    return True


def check_corridor(actor, label):
    # corridor_v1 only: visible floor, wall rails and orange seat row in stage_25d.js.
    # This is a root-path check, not a swept-body or actor/actor collision solver.
    previous = actor['at']
    for current in [previous] + [k['at'] for k in actor.get('waypoints', [])]:
        x, _, z = current
        require(abs(x) < 2.70 and -20 < z < 8, label + ' outside corridor_v1 walkable floor')
        require(not hits_box(previous, current, ((-2.73, -2.15), (-2.025, -.255))),
                label + ' crosses corridor_v1 waiting chairs')
        previous = current


def validate_path(a, n, ids, p):
    if "faceTarget" in a:
        token(a["faceTarget"], p + ".faceTarget")
        require(a["faceTarget"] in ids - {a["id"]}, p + ".faceTarget")
    if "waypoints" not in a:
        require("strideM" not in a, p + ".strideM needs waypoints")
        return
    require(a["rig"] == "p9" and "/Z" not in a["pair"] and a["motion"] in TRAVEL,
            p + ".motion: waypoints require human P9 walk/run")
    require(isinstance(a["waypoints"], list), p + ".waypoints")
    stride = a.get("strideM", 1)
    require(number(stride) and stride > 0, p + ".strideM")
    prev, pos, total = 0, a["at"], 0
    for key in a["waypoints"]:
        fields(key, p + ".waypoints", "f at")
        f, at = key["f"], key["at"]
        require(type(f) is int and prev < f < n, p + ".waypoints.f")
        vector(at, p + ".waypoints.at")
        require(at[1] == 0, p + ".waypoints.floor")
        distance = math.dist(pos, at)
        if "strideM" in a:
            limit = .42 if a["motion"] == "walk" else .34
            require(distance / (f - prev) / stride < limit, p + ".undersampled gait")
        total += distance
        prev, pos = f, at
    require(math.isfinite(total) and total > 0, p + ".travel")


BTS = ("bts_interior_v1", "bts_door_v1", "bts_platform_v1")


def door_tracks(tracks, frames):
    fields(tracks, "doors", "", "trainL trainR barrierL barrierR")
    for name, keys in tracks.items():
        require(isinstance(keys, list) and keys, name)
        prev = -1
        for key in keys:
            fields(key, name, "f open")
            f, u = key["f"], key["open"]
            require(type(f) is int and prev < f < frames and (prev >= 0 or f == 0), name + ".f")
            require(number(u) and 0 <= u <= 1, name + ".open")
            prev = f


def validate_shot(q):
    """Validate one expanded stage shot. studio.py owns common cue semantics."""
    fields(q, "shot", "id frames mode stage actors",
           "text speech tts_text speaker character emotion style lines captions")
    token(q["id"], "id")
    n = q["frames"]
    require(type(n) is int and n >= 2, "frames")
    require(q["mode"] == "stage_25d", "mode")
    s = q["stage"]
    bts = isinstance(s, dict) and s.get("preset") in BTS
    fields(s, "stage", "preset camera style fog", "colorPreset shake" + (" doors materials visual" if bts else ""))
    if bts:
        require(s.get("materials", "P3-C.1") == "P3-C.1", "stage.materials")
        door_tracks(s.get("doors", {}), n)
        if "visual" in s:
            from bts_visual import bundle
            bundle(s["visual"])
    require(s.get("colorPreset", "clean_neutral") in PRESETS, "stage.colorPreset")
    require(s.get("shake", "steady") in ("steady", "fps", "3ps"), "stage.shake")
    require(bts or s["preset"] == "corridor_v1", "stage.preset")
    require(s["style"] == {"material": "unlit", "ink": "#0B1C29"}, "stage.style")
    fog = s["fog"]
    fields(fog, "fog", "near far color")
    token(fog["color"], "fog.color", r"#[0-9A-Fa-f]{6}")
    require(number(fog["near"]) and number(fog["far"]) and
            0 <= fog["near"] < fog["far"], "fog.near/far")
    keys = s["camera"]
    if not isinstance(keys, dict):
        require(isinstance(keys, list) and len(keys) >= 2, "camera")
        prev = -1
        for i, key in enumerate(keys):
            p = f"camera[{i}]"
            fields(key, p, "f eye target fovY", "ease")
            require(key.get("ease", "smoothstep") in ("linear", "smoothstep"), p + ".ease")
            f = key["f"]
            require(type(f) is int and prev < f < n and (i or f == 0), p + ".f")
            prev = f
            vector(key["eye"], p + ".eye")
            vector(key["target"], p + ".target")
            require(key["eye"][1] > 0 and key["eye"][::2] != key["target"][::2], p + ".eye")
            require(number(key["fovY"]) and 0 < key["fovY"] < 180, p + ".fovY")
        require(prev == n - 1, "camera last frame")
    require(isinstance(q["actors"], list), "actors")
    ids = set()
    for i, a in enumerate(q["actors"]):
        p = f"actors[{i}]"
        fields(a, p, "id pair rig motion at yaw height", "face phase0 faceTarget waypoints strideM" +
               (" radius luggage" if bts else ""))
        if bts:
            r, bag = a.get("radius", .26), a.get("luggage", 0)
            require(number(r) and r > 0 and number(bag) and bag >= 0, p + ".radius/luggage")
        require(a.get("face", "worry") in FACES, p + ".face")
        phase = a.get("phase0", 0)
        require(number(phase) and 0 <= phase < 1, p + ".phase0")
        token(a["id"], p + ".id")
        require(a["id"] not in ids, p + ".id duplicate")
        ids.add(a["id"])
        token(a["pair"], p + ".pair", r"[A-Za-z0-9_-]+/[A-Za-z0-9_-]+")
        token(a["motion"], p + ".motion", r"[A-Za-z0-9_][A-Za-z0-9_.-]*")
        require(a["rig"] in ("master", "p9", "scenes"), p + ".rig")
        vector(a["at"], p + ".at")
        require(a["at"][1] == 0, p + ".at floor")
        require(number(a["yaw"]) and 0 <= a["yaw"] < 360, p + ".yaw")
        require(number(a["height"]) and a["height"] > 0, p + ".height")
    for i, a in enumerate(q["actors"]):
        validate_path(a, n, ids, f"actors[{i}]")
    if isinstance(keys, dict):
        require(s.get("shake", "steady") == "steady", "use camera.shake")
        camera_preset(keys, n, ids)


def validate_episode(ep, *, schema_only=False):
    require(isinstance(ep, dict) and isinstance(ep.get("shots"), list) and ep["shots"], "shots")
    count = 0
    for i, q in enumerate(ep["shots"]):
        require(isinstance(q, dict), f"shots[{i}]")
        if q.get("mode") != "stage_25d":
            require("stage" not in q, f"shots[{i}].mode missing or invalid")
            continue
        try:
            validate_shot(q)
            if not schema_only:
                for actor in q['actors']:
                    label = f"{q['id']} / {actor['id']}"
                    require(actor['rig'] == 'p9', label + ': stage requires p9')
                    require(actor['motion'] in IN_PLACE,
                            f"{label}: {actor['motion']} unsupported on Stage. Plan a separate 2D shot.")
                    if q["stage"]["preset"] == "corridor_v1":
                        check_corridor(actor, label)
                if q["stage"]["preset"] in BTS:
                    job = subprocess.run(["node", str(Path(__file__).with_name("bts_preflight.cjs"))],
                                         input=json.dumps(q), text=True, capture_output=True)
                    require(job.returncode == 0, job.stderr.strip())
        except ValueError as exc:
            raise ValueError(f"shots[{i}].{exc}") from exc
        count += 1
    if count:
        series = ep.get("series", {})
        require(isinstance(series, dict), "expand series before checking")
        for name, val in (("width", 1080), ("height", 1920), ("fps", 24)):
            for src in (series, ep):
                require(src.get(name, val) == val, name)
        ids = [q.get("id") for q in ep["shots"]]
        require(all(isinstance(k, str) for k in ids) and len(set(ids)) == len(ids), "shot ids")
    return count


def self_test():
    # Exercise the actual spec fixture so examples cannot silently drift.
    spec = Path(__file__).resolve().parents[4] / "docs/STAGE_25D_SPEC.md"
    sample = spec.read_text(encoding="utf-8").split("```json\n", 1)[1].split("```", 1)[0]
    ep = json.loads(sample)
    require(validate_episode(ep) == 1, "mixed episode")
    require(validate_episode({"shots": ep["shots"][:1]}) == 0, "legacy")
    for path, bad in [
        ("actors.0.face", "sad"), ("actors.0.phase0", 1), ("actors.0.phase0", -0.01),
        ("stage.shake", "jolt"), ("stage.camera.0.ease", "quad"), ("stage.colorPreset", "missing"),
        ("mode", "stage25d"), ("frames", True), ("stage.preset", "../file"),
        ("stage.style.material", "glossy"), ("stage.style.ink", "#FFFFFF"),
        ("stage.fog.far", 0), ("stage.camera.0.f", 1), ("stage.camera.1.f", 0),
        ("stage.camera.1.f", 48), ("stage.camera.0.fovY", 180),
        ("stage.camera.0.eye", [0, 1, 0]), ("actors.0.at", [1, .1, 2]),
        ("actors.0.height", float("nan")), ("actors.0.yaw", 360),
        ("actors.0.rig", "mesh"), ("actors.0.x", 42), ("actors", ep["shots"][1]["actors"] * 2),
        ("id", ep["shots"][0]["id"]), ("series.fps", 30), ("series.width", 540)
    ]:
        trial = json.loads(sample)
        node = trial if path.startswith("series.") else trial["shots"][1]
        *parts, last = path.split(".")
        for part in parts:
            node = node[int(part)] if isinstance(node, list) else node[part]
        node[last] = bad
        try:
            validate_episode(trial)
        except ValueError:
            continue
        raise AssertionError(f"accepted invalid {path}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group(required=True)
    cli.add_argument("--schema-only", action="store_true", help="Allow future adapters, skip runtime checks")
    group.add_argument("--capabilities", action="store_true")
    group.add_argument("--self-test", action="store_true")
    group.add_argument("episode", nargs="?", type=Path)
    args = cli.parse_args()
    try:
        if args.capabilities:
            print(json.dumps(dict(stage="corridor_v1", presets=["corridor_v1", *BTS], rig="p9", in_place=IN_PLACE,
                                  human_waypoints=TRAVEL, props=False), indent=2))
        elif args.self_test:
            self_test()
            print("PASS stage_25d self-test")
        else:
            data = json.loads(args.episode.read_text(encoding="utf-8-sig"))
            scope = "schema only" if args.schema_only else "runtime preflight without catalog"
            print(f"PASS stage_25d shots: {validate_episode(data, schema_only=args.schema_only)} ({scope})")
    except (ValueError, OSError, OverflowError) as err:
        cli.error(str(err))
