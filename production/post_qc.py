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


def review(master, expected_frames=None, expected_fps=None):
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
        checks = report["checks"] = run_tool("check", source, "--platform", "reels")["checks"]
        sheet = folder / "safe_area.png"
        run_tool("look", source, "--safe", "reels", "--tiles", "3x2", "--width", "1200",
                 "-o", str(sheet))
        if not sheet.is_file():
            raise RuntimeError("Missing safe-area image")
        report["sheet"] = str(sheet)
        report["status"] = "review" if mismatches or any(
            row["status"] != "PASS" for row in checks
        ) else "pass"
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.TimeoutExpired) as exc:
        report["errors"].append(str(exc))
    if "report_path" in report:
        try:
            Path(report["report_path"]).write_text(
                json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        except OSError as exc:
            report["status"] = "error"
            report["errors"].append(str(exc))
    return {k: v for k, v in report.items() if k not in ("probe", "checks")}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("master", type=Path)
    parser.add_argument("--frames", type=int)
    parser.add_argument("--fps", type=float)
    args = parser.parse_args()
    summary = review(args.master, args.frames, args.fps)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    sys.exit({"pass": 0, "review": 2, "error": 1}[summary["status"]])
