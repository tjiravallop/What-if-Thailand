"""Run on the render node from repo root. Offline pilot only, never synthesize."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
PLAN = Path("episodes/EP001/onescene_v1/production")
VOICE = "d7eae10dbfa78a265c3d1937d1a091dd6ed22faf"
PILOT = ("V51_S02", "V51_S34", "V51_S48")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=ROOT / PLAN / "V51/voice")
    args = parser.parse_args()
    print("HEAD", git("rev-parse", "HEAD").decode().strip(), "Python", sys.version.split()[0])
    print("GEMINI_API_KEY configured", bool(os.getenv("GEMINI_API_KEY")))
    if args.cache.is_dir():
        files = sorted(p.name for p in args.cache.glob("V51_S*.wav") if p.is_file())
        print("WAV candidates (unverified)", len(files), files)
    else:
        print("Cache directory unavailable. Supply --cache PATH on VM.")
    with TemporaryDirectory() as tmp:
        work = Path(tmp) / "V51"
        work.mkdir()
        for name in ("episode.json", "voice_profiles.json"):
            (work / name).write_bytes(git("show", f"{VOICE}:{PLAN}/V51/{name}"))
        takes = json.loads((ROOT / PLAN / "EP001_V5_1.json").read_bytes())["takes"]
        shots = json.loads((work / "episode.json").read_bytes())["shots"]
        for t, s in zip(takes, shots, strict=True):
            if (t["id"], t["f0"], t["f1"]+1, t["spokenText"]) != (
                s["id"], s["target_start_frame"], s["target_end_frame_exclusive"], s.get("speech") or ""
            ):
                sys.exit("Voice plan mismatch " + t["id"])
        print("Isolated dry-run ignores VM cache. HOLD.", flush=True)
        cmd = [sys.executable, ".agents/skills/wit-production/scripts/studio.py",
               "tts", str(work), "--dry-run"]
        for cue in PILOT:
            cmd.extend(["--cue", cue])
        subprocess.run(cmd, cwd=ROOT, check=True,
                       env={k:v for k,v in os.environ.items() if k not in ("GEMINI_API_KEY","GOOGLE_API_KEY")})


if __name__ == "__main__":
    main()
