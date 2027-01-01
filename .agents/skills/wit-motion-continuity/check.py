"""EP001 V5.1 checks for 540x960 review cuts. Usage in SKILL.md."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np


def require(condition, label):
    if not condition:
        raise ValueError(label)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def timeline(path):
    shots = json.loads(path.read_text())["shots"]
    require(len(shots) == 49, "expected EP001 V5.1")
    start = 0
    for i, row in enumerate(shots, 1):
        require(row["id"] == f"S{i:02}" and row["f0"] == start and
                row["frames"] > 0 and row["f1"] + 1 == start + row["frames"], row["id"])
        start += row["frames"]
    require(start == 3240, "timeline")
    return shots


def provenance(folder):
    data = {}
    for n in range(1, 50):
        path = folder / f"S{n:02}.mp4"
        data[n] = json.loads(path.with_suffix(".json").read_text())
        require(data[n]["sha256"] == digest(path), f"stale S{n:02}")
    for child, parent in {1:13, 2:13, 22:3, 23:3, 27:29, 47:14}.items():
        require(data[child].get("source") == data[parent]["sha256"],
                f"rebuild S{child:02} from S{parent:02}")
    for n in (3, 9, 10, 11, 13, 29, 30, 32):
        guard = {k for k in data[n]["cast"] if k.startswith("05/")}
        require(guard == ({"05/Z05"} if n < 29 else {"05/05A"}), f"S{n:02} guard")
    require(data[12]["cast"] == {"02/02A":[600,623], "26/26A":[624,647]}, "S12 pickup")
    require(data[13]["cast"].get("26/26A") == [648,707], "S13 G01")
    require(data[14]["cast"] == {k:[708,767] for k in ("W05/T05","W08/T08","26/26A")},
            "S14 cast must be G03, G02 and G01")
    require({n for n in data if data[n].get("source") == "orig.mp4"} ==
            {19,21,45,46,48,49}, "unexpected inherited cut")
    print("PASS 49 hashes, six source links, critical cast and inherited shots")


def layout(work, shots):
    """Regression check for the actual Lab review set, independent of the master."""
    report = json.loads((work / "readcheck.json").read_text())
    labels = {22, 23, 24, 27, 36, 38}
    checked = labels | {20, 41, 42, 43}
    feeds = {22:(3,42), 23:(3,42), 27:(29,68)}
    for n in sorted(checked | {3,29}):
        key = f"S{n:02}"
        clip = work / "clips" / (key + ".mp4")
        meta = json.loads(clip.with_suffix(".json").read_text())
        require(meta["sha256"] == digest(clip), "stale " + key)
        # A disappearing character must never count as resolving the overlap.
        if n in (20,41,42,43):
            expected = {"03/03A","W05/T05"} if n==20 else {"13/13A","02/02A","W05/T05"}
            row = shots[n-1]
            require(all(meta["cast"].get(pair)==[row["f0"],row["f1"]] for pair in expected),
                    "missing actor " + key)
        if n not in checked:
            continue
        count = shots[n-1]["frames"]
        require(report["coverage"].get(key) == count, "incomplete " + key)
        if n in labels:
            data = report["labelCoverage"].get(str(n), {})
            require(data.get("frames") == count and data.get("texts", 0) >= count, "labels " + key)
            if n in (22,27,36,38):
                require(data.get("thumbFrames") == count, "thumb " + key)
        if n in feeds:
            parent, frame = feeds[n]
            name = f"S{parent:02}.mp4"
            sha = digest(work / "clips" / name)
            require(report["phoneFeeds"].get(key) == dict(source=name,frame=frame,sha256=sha)
                    and meta.get("source") == sha, "phone source " + key)
    failures = [i for i in report["issues"] if i["shot"] in checked]
    require(not failures, "layout warnings: " + str(failures))
    print("PASS 10 layout shots, 12 clip hashes and three phone source links")


def decode(path, first, count, crop=None):
    vf = (crop + "," if crop else "") + "scale=135:240:flags=area,format=gray"
    raw = subprocess.check_output(["ffmpeg","-v","error","-xerror","-threads","2","-ss",
        str(first/24),"-i",path,"-frames:v",str(count),"-vf",vf,"-f","rawvideo","-"])
    return np.frombuffer(raw, np.uint8).reshape(count,240,135).astype(np.float32)


def opening(path):
    """Visual regressions for the approved geometry of the Pass 04 review edit."""
    def rgb(first, count):
        raw = subprocess.check_output(["ffmpeg","-v","error","-xerror","-threads","2","-ss",
            str(first/24),"-i",path,"-frames:v",str(count),"-vf",
            "scale=270:480:flags=area,format=rgb24","-f","rawvideo","-"])
        return np.frombuffer(raw,np.uint8).reshape(count,480,270,3).astype(np.int16)

    hand = rgb(0,24)[:,301:376,11:68]
    skin = ((hand[...,0]-hand[...,2] > 56) & (hand[...,0] > 145)).sum((1,2))
    # This checks presence in the calibrated rail region, not knuckle anatomy.
    held = int(skin[:19].min())
    clear = int(skin[21:].max())
    cuts = []
    for f in (288,360):
        pair = rgb(f-1,2)
        cuts.append(float(np.abs(pair[1]-pair[0]).mean()))
    # Once the camera stops tilting, track two strips across the train windows.
    # Match by horizontal translation in half-resolution pixels.
    train = rgb(406,14).mean(-1)
    motion = []
    for y in (66,90):
        band = train[:,y:y+18]
        error = np.array([np.abs(band[:-1,:,25+d:245+d] -
                                 band[1:,:,25:245]).mean((1,2)) for d in range(-19,21)])
        motion.append(error.argmin(0)-19)
    shifts = np.array(motion)
    print(f"S01 grip region held={held} cleared={clear} | S06/07/08 RGB deltas "
          f"{cuts[0]:.2f}, {cuts[1]:.2f} | S08 leftward px/frame {shifts.min()}..{shifts.max()}")
    failures = []
    if held < 700 or clear > 150:
        failures.append("S01 grip/release")
    if max(cuts) > 5:
        failures.append("bus stop cut jumps")
    if shifts.min() < 11 or shifts.max() > 18 or np.ptp(shifts) > 3:
        failures.append("S08 train tracking")
    require(not failures, ", ".join(failures))


def review(path):
    streams = json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams",
        "-of","json",path]))["streams"]
    v, a = streams
    require((v["width"],v["height"],v["avg_frame_rate"],int(v["nb_frames"])) ==
            (540,960,"24/1",3240), "picture format")
    require(a["channels"] == 2 and int(a["sample_rate"]) == 48000 and
            all(abs(float(s["duration"])-135) < .025 for s in streams), "A/V length or format")
    end = decode(path,3024,48)
    error = {
        "S02 vs S13": (decode(path,36,12), decode(path,684,12,"crop=154:274:208:380")),
        "S47 vs S14": (end[:7], decode(path,736,7)),
        "S47 hold": (end[7:], end[6]),
    }
    failures = []
    for name, (actual, ref) in error.items():
        peak = float(np.abs(actual-ref).mean(axis=(1,2)).max())
        print(f"{name} max per-frame mean luma error = {peak:.3f}/255")
        if peak > (1.5 if "hold" in name else 4):
            failures.append(name)
    if decode(path,3239,1).max() > 3:
        failures.append("last frame must be black")
    pcm = subprocess.check_output(["ffmpeg","-v","error","-xerror","-i",path,
        "-map","0:a:0","-f","f32le","-"])
    samples = np.frombuffer(pcm,np.float32)
    require(abs(len(samples)//2 - 6480000) < 2000, "audio samples")
    require(np.max(np.abs(samples)) < 1 and np.max(np.abs(samples[:12960000][-4000:])) < .001,
            "clipping or missing final silence")
    require(not failures, ", ".join(failures))
    print("PASS replay, hold, format, black and silent last frame. Manual review still required.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("shotlist", type=Path)
    cli.add_argument("--clips", type=Path)
    cli.add_argument("--layout", type=Path, help="Lab folder with readcheck.json and clips/")
    cli.add_argument("--video", type=Path)
    cli.add_argument("--opening", action="store_true", help="Pass 04 rail, bus stop and train framing")
    args = cli.parse_args()
    if args.opening and not args.video:
        cli.error("--opening requires --video")
    if not (args.video or args.clips or args.layout):
        cli.error("provide --video, --clips or --layout")
    shots = timeline(args.shotlist)
    if args.layout:
        layout(args.layout, shots)
    if args.clips:
        provenance(args.clips)
    if args.video:
        if args.opening:
            opening(args.video)
        review(args.video)
