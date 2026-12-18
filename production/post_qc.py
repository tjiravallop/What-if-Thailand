"""Read-only Reels review for a rendered master, independent of the P8 version."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

SCRIPTS = Path(__file__).resolve().parents[1] / ".agents/skills/ffmpeg-skill/scripts"


def run_tool(name, source, *args):
    result = subprocess.run(
        [sys.executable, str(SCRIPTS / f"{name}.py"), str(source), *args, "--json"],
        capture_output=True, text=True, timeout=600,
    )
    if not result.stdout.strip():
        raise RuntimeError(result.stderr[-800:] or f"{name} returned no JSON")
    data = json.loads(result.stdout)
    # check.py also exits nonzero for measured delivery defects.
    if result.returncode and not (name == "check" and data.get("checks")):
        raise RuntimeError(result.stderr[-800:] or str(data.get("error")))
    return data


def frame_events(source, result, shots, video):
    """Use the existing detectors without truncating their human-readable summaries."""
    cuts = [s["start_frame"] for s in shots if s["start_frame"]]
    script = SCRIPTS.parents[1] / "night-shift-cartoon-reel/scripts/verify_flicker.py"
    proc = subprocess.run([sys.executable, str(script), str(source), "--json", "--cuts",
                           ",".join(map(str, cuts))], capture_output=True, text=True, timeout=600)
    if proc.returncode:
        raise RuntimeError(proc.stderr[-800:] or "Flicker detection failed")
    data = json.loads(proc.stdout)
    if video.get("nb_frames") is not None and data["frames"] != video["nb_frames"]:
        raise RuntimeError("Incomplete flicker scan")
    events = []
    for kind, rows in (("flash", ((i,) for i in result["flash_frames"] or [])),
                       ("spike", data["spikes"]), ("pair", data["pairs"])):
        for frame, *values in rows:
            shot = next((s for s in shots if s["start_frame"] <= frame < s["end_frame"]), None)
            events.append(dict(kind=kind, frame=frame, seconds=round(frame / video["fps"], 6),
                               shot_id=shot["shot_id"] if shot else None,
                               local_frame=frame-shot["start_frame"] if shot else None,
                               values=values))
    return sorted(events, key=lambda event: event["frame"])


def review(master, expected_frames=None, expected_fps=None, *, content=False, shots=()):
    source = Path(master).resolve()
    report = {"source": str(source), "status": "error", "errors": []}
    try:
        if not source.is_file():
            raise FileNotFoundError(source)
        folder = Path(tempfile.mkdtemp(prefix="post_qc_", dir=source.parent))
        report["report_path"] = str(folder / "review.json")
        probe = report["probe"] = run_tool("probe", source)
        video = probe["video"]
        mismatches = report["mismatches"] = {}
        for key, expected in (("nb_frames", expected_frames), ("fps", expected_fps)):
            if expected is not None and video.get(key) != expected:
                mismatches[key] = {"expected": expected, "actual": video.get(key)}
        result = run_tool("check", source, "--platform", "reels", *(["--content"] if content else []))
        checks = report["checks"] = result["checks"]
        report["warnings"] = [r["check"] for r in checks if r["status"] == "WARN"]
        report["failures"] = [r["check"] for r in checks if r["status"] == "FAIL"]
        if content:
            report["content_spans"] = result["content_spans"]
            report["events"] = frame_events(source, result, shots, video)
            report["event_count"] = len(report["events"])
            if report["events"]:
                report["warnings"].append("frame events")
            if result["flash_frames"] is None:
                raise RuntimeError("Flash detection unavailable")
        sheet = folder / "safe_area.png"
        run_tool("look", source, "--safe", "reels", "--tiles", "3x2", "--width", "1200",
                 "-o", str(sheet))
        if not sheet.is_file():
            raise RuntimeError("Missing safe-area image")
        report["sheet"] = str(sheet)
        report["status"] = "review" if mismatches or report["warnings"] or any(
            row["status"] != "PASS" for row in checks
        ) else "pass"
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError, RuntimeError, subprocess.TimeoutExpired) as exc:
        report["errors"].append(str(exc))
    if "report_path" in report:
        try:
            Path(report["report_path"]).write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        except OSError as exc:
            report["status"] = "error"
            report["errors"].append(str(exc))
    return {k: v for k, v in report.items() if k not in ("probe", "checks", "events", "content_spans")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master", type=Path)
    parser.add_argument("--frames", type=int)
    parser.add_argument("--fps", type=float)
    parser.add_argument("--content", action="store_true")
    parser.add_argument("--build-report", type=Path, help="Use matching shot boundaries")
    args = parser.parse_args()
    shots = []
    if args.build_report:
        import hashlib
        build = json.loads(args.build_report.read_text())
        with args.master.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != build["outputs"]["master_mp4_sha256"]:
                parser.error("Master does not match build report")
        shots = build["shots"]
        args.frames = args.frames or build["total_frames"]
        args.fps = args.fps or build["fps"]
    summary = review(args.master, args.frames, args.fps, content=args.content, shots=shots)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    sys.exit({"pass": 0, "review": 2, "error": 1}[summary["status"]])
