"""Offline shot contract. No render, catalog, assets or network required."""
import argparse
import json
import math
import re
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


def validate_shot(q):
    """Validate one expanded stage shot. studio.py owns common cue semantics."""
    fields(q, "shot", "id frames mode stage actors",
           "text speech tts_text speaker character emotion style lines captions")
    token(q["id"], "id")
    n = q["frames"]
    require(type(n) is int and n >= 2, "frames")
    require(q["mode"] == "stage_25d", "mode")
    s = q["stage"]
    fields(s, "stage", "preset camera style fog", "colorPreset shake")
    require(s.get("colorPreset", "clean_neutral") in PRESETS, "stage.colorPreset")
    require(s.get("shake", "steady") in ("steady", "fps", "3ps"), "stage.shake")
    require(s["preset"] == "corridor_v1", "stage.preset")
    require(s["style"] == {"material": "unlit", "ink": "#0B1C29"}, "stage.style")
    fog = s["fog"]
    fields(fog, "fog", "near far color")
    token(fog["color"], "fog.color", r"#[0-9A-Fa-f]{6}")
    require(number(fog["near"]) and number(fog["far"]) and
            0 <= fog["near"] < fog["far"], "fog.near/far")
    keys = s["camera"]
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
        fields(a, p, "id pair rig motion at yaw height", "face phase0")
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


def validate_episode(ep):
    require(isinstance(ep, dict) and isinstance(ep.get("shots"), list) and ep["shots"], "shots")
    count = 0
    for i, q in enumerate(ep["shots"]):
        require(isinstance(q, dict), f"shots[{i}]")
        if q.get("mode") != "stage_25d":
            require("stage" not in q, f"shots[{i}].mode missing or invalid")
            continue
        try:
            validate_shot(q)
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
    group.add_argument("--self-test", action="store_true")
    group.add_argument("episode", nargs="?", type=Path)
    args = cli.parse_args()
    try:
        if args.self_test:
            self_test()
            print("PASS stage_25d self-test")
        else:
            data = json.loads(args.episode.read_text(encoding="utf-8-sig"))
            print(f"PASS stage_25d shots: {validate_episode(data)}")
    except (ValueError, OSError, OverflowError) as err:
        cli.error(str(err))
