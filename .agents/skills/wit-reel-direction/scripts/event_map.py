"""Map cue-local events onto a CFR edit and warn about same-lane collisions."""
import argparse
import csv
from fractions import Fraction
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from cues import parse

FIELDS = ["id", "cue", "track", "offset", "frames", "detail"]


def timeline(sheet, path, fps, rate):
    if rate <= 0:
        raise ValueError("sample rate must be positive")
    cues = [dict(zip(sheet[0], row)) for row in sheet[1:]]
    spans = {r["cue"]: (int(r["start"]), int(r["end"])) for r in cues}
    total = int(cues[-1]["end"])
    seen, events = set(), []
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError("event columns must be " + ",".join(FIELDS))
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"malformed row at line {reader.line_num}")
            name, cue, track, offset, duration, detail = (row[k].strip() for k in FIELDS)
            if not name or name in seen or not track or cue not in spans:
                raise ValueError(f"invalid or duplicate event or unknown cue at line {reader.line_num}")
            seen.add(name)
            if not offset.isdecimal() or not duration.isdecimal() or int(duration) < 1:
                raise ValueError(f"invalid local timing for {name}")
            base, boundary = spans[cue]
            start = base + int(offset)
            end = start + int(duration)
            if start >= boundary or end > total:
                raise ValueError(f"outside cue start range or project duration: {name}")
            events.append((start, end, name, cue, track, detail))
    if not events:
        raise ValueError("no events")

    def sample(f):
        # Round absolute boundaries to nearest sample, ties up. Never sum rounded durations.
        return int(Fraction(f * rate, 1) / fps + Fraction(1, 2))

    result = [["id", "cue", "track", "start", "end", "sample_start", "sample_end",
               "crosses_cut", "overlap_with", "detail"]]
    active = {}
    for start, end, name, cue, track, detail in sorted(events):
        lane = [(stop, other) for stop, other in active.get(track, []) if stop > start]
        overlap = " ".join(other for _, other in lane)
        active[track] = lane + [(end, name)]
        result.append([name, cue, track, start, end, sample(start), sample(end),
                       int(end > spans[cue][1]), overlap, detail])
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("script", type=Path)
    cli.add_argument("events", type=Path)
    cli.add_argument("--fps", required=True)
    cli.add_argument("--sample-rate", type=int, required=True)
    cli.add_argument("--format", choices=["auto", "csv", "wit"], default="auto")
    args = cli.parse_args()
    try:
        fps = Fraction(args.fps)
        sheet = parse(args.script, fps, args.format, None)
        table = timeline(sheet, args.events, fps, args.sample_rate)
    except (OSError, ValueError, ZeroDivisionError, OverflowError, csv.Error) as error:
        cli.error(str(error))
    sys.stdout.reconfigure(encoding="utf-8", newline="")
    csv.writer(sys.stdout).writerows(table)
    if any(row[8] for row in table[1:]):
        print("Review overlapping events on the same track (overlap_with)", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
