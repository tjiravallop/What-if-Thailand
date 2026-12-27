"""Read cumulative [start,end) cues from a CSV or PSV and emit a draft worksheet."""
import argparse
import csv
from fractions import Fraction
from pathlib import Path
import sys

BEFORE = ["cue", "start", "frames", "start_s", "end_s", "fps_ratio"]
AFTER = ["viewer_change", "motion_trigger", "engine_evidence", "voice_direction", "review"]
WIT = set("scene end voice caption cast assets action camera sound draw".split())


def parse(path, fps, fmt, expected):
    if fps <= 0:
        raise ValueError("fps must be positive")
    if fmt == "auto":
        fmt = "wit" if path.suffix.lower() == ".psv" else "csv"
    with path.open(encoding="utf-8-sig", newline="") as src:
        reader = csv.DictReader(src, delimiter="|" if fmt == "wit" else ",", strict=True)
        fields = reader.fieldnames or []
        required = WIT if fmt == "wit" else {"end"}
        if not required.issubset(fields) or len(set(fields)) != len(fields) or any(
                not col.strip() or col != col.strip() for col in fields):
            raise ValueError(f"expected unique column names including {sorted(required)}")
        reserved = set(fields).intersection(BEFORE + AFTER)
        if reserved:
            raise ValueError(f"input contains reserved worksheet fields: {sorted(reserved)}")
        rows = []
        start = 0
        for i, row in enumerate(reader, 1):
            cue = f"Q{i:02d}"
            if None in row or None in row.values() or not row["end"].strip().isdecimal():
                raise ValueError(f"invalid row {cue}")
            end = int(row["end"])
            if end <= start:
                raise ValueError(f"non-increasing end {cue}")
            record = [cue, start, end-start, f"{float(start/fps):.6f}",
                      f"{float(end/fps):.6f}", str(fps)]
            rows.append(record + [row[col] for col in fields] + [""] * len(AFTER))
            start = end
    if not rows or (expected is not None and start != expected):
        raise ValueError(f"unexpected length {start} frames")
    return [BEFORE + fields + AFTER, *rows]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("script", type=Path)
    parser.add_argument("--fps", required=True, help="constant rate, e.g. 25 or 30000/1001")
    parser.add_argument("--format", choices=["auto", "csv", "wit"], default="auto")
    parser.add_argument("--expect-frames", type=int)
    args = parser.parse_args()
    try:
        table = parse(args.script, Fraction(args.fps), args.format, args.expect_frames)
    except (OSError, ValueError, OverflowError, ZeroDivisionError, csv.Error) as exc:
        parser.error(str(exc))
    sys.stdout.reconfigure(encoding="utf-8", newline="")
    csv.writer(sys.stdout).writerows(table)


if __name__ == "__main__":
    main()
