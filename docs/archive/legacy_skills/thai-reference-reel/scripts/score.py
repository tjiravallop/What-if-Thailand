"""Summarize a completed human review. Missing evidence cannot pass."""
import argparse
import json
import sys
from pathlib import Path

WEIGHTS = {
    "visual": 15,
    "animation": 15,
    "motion": 10,
    "effects": 10,
    "narration": 15,
    "typography": 10,
    "thai": 10,
    "story": 15,
}
CHECKS = {"facts", "readability", "sync", "speaker_endings"}


def assess(review):
    scores = review["scores"]
    verified = review["verified"]
    if set(scores) != set(WEIGHTS) or set(verified) != CHECKS:
        raise ValueError("Every score and verification field must be present.")
    for name, points in scores.items():
        if points is not None and (type(points) is not int or not 0 <= points <= WEIGHTS[name]):
            raise ValueError(f"Invalid score for {name}: expected 0–{WEIGHTS[name]} or null.")
    if any(value is not None and type(value) is not bool for value in verified.values()):
        raise ValueError("Verification must be true, false, or null.")

    missing = [name for name, points in scores.items() if points is None]
    missing.extend(name for name, value in verified.items() if value is None)
    failed = [name for name, value in verified.items() if value is False]
    score = None if missing else sum(scores.values())
    return {
        "score": score,
        "missing": missing,
        "failed": failed,
        "passes": not missing and not failed and score >= 90,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review", type=Path)
    args = parser.parse_args()
    try:
        result = assess(json.loads(args.review.read_text(encoding="utf-8")))
    except (ValueError, KeyError, TypeError, OSError) as error:
        sys.exit(f"Invalid review: {error}")
    print(json.dumps(result, ensure_ascii=False))
    sys.exit(0 if result["passes"] else 1)
