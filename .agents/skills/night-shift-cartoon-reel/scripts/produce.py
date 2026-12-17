#!/usr/bin/env python3
"""Generate one narration and build an illustrated reel."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from narrate import synthesize


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("scenes", "atlas", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--voice", type=Path, help="Reuse a narrated WAV with adjacent marks JSON")
    parser.add_argument("--watermark", default="")
    parser.add_argument("--columns", type=int, default=3)
    parser.add_argument("--rows", type=int, default=2)
    args = parser.parse_args()
    if args.columns < 1 or args.rows < 1:
        parser.error("Atlas grid dimensions must be positive")
    scenes = json.loads(args.scenes.read_text())
    paragraphs = [scene["narration"] for scene in scenes]
    if not 2 <= len(paragraphs) <= min(21, args.columns * args.rows):
        parser.error("Provide 2–21 scenes with one atlas panel per scene")
    if any(not isinstance(p, str) or not 28 <= len(p) <= 260 for p in paragraphs):
        parser.error("Every narration paragraph should have 28–260 characters")
    voice = args.voice
    if voice is None:
        voice = args.output.with_suffix(".voice.wav")
        voice.parent.mkdir(parents=True, exist_ok=True)
        starts, _ = synthesize(voice, paragraphs)
        voice.with_suffix(".marks.json").write_text(json.dumps(starts) + "\n")
    renderer = Path(__file__).with_name("render.py")
    subprocess.run([
        sys.executable, str(renderer), str(args.scenes), str(args.atlas),
        str(voice), str(args.output), "--columns", str(args.columns), "--rows",
        str(args.rows), "--watermark", args.watermark,
    ], check=True)


if __name__ == "__main__":
    main()
