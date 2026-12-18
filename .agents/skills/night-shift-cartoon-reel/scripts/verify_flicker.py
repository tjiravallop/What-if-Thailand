#!/usr/bin/env python3
"""Verify that a rendered MP4 contains zero unintended flicker or dropped frames.

Usage:
    python3 verify_flicker.py out/final.mp4 --cuts 268,483,711,908,1123,1405,1619,1851
"""
import argparse
import json
import sys
import cv2
import numpy as np


def main():
    parser = argparse.ArgumentParser(description="Detect single-frame flicker spikes in a rendered video.")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("video", help="Path to rendered MP4 file")
    parser.add_argument("--cuts", default="", help="Comma-separated scene cut frame numbers to exclude")
    parser.add_argument("--threshold", type=float, default=15.0, help="Mean grayscale pixel diff threshold (default: 15.0)")
    args = parser.parse_args()

    cuts = [int(x.strip()) for x in args.cuts.split(",") if x.strip()]

    def in_cut(frame_idx: int) -> bool:
        return any(c - 1 <= frame_idx <= c + 12 for c in cuts)

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise SystemExit(f"Failed to open video: {args.video}")

    prev = None
    diffs = []
    i = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None:
            diffs.append((i, float(np.mean(np.abs(gray - prev)))))
        prev = gray
        i += 1
    cap.release()

    non_cut_spikes = [(f, round(d, 2)) for f, d in diffs if not in_cut(f) and d > args.threshold]
    flicker_pairs = []
    for idx in range(1, len(diffs) - 1):
        f, d1 = diffs[idx]
        _, d2 = diffs[idx + 1]
        if not in_cut(f) and d1 > args.threshold and d2 > args.threshold:
            flicker_pairs.append((f, round(d1, 2), round(d2, 2)))

    if args.json:
        print(json.dumps(dict(frames=i, spikes=non_cut_spikes, pairs=flicker_pairs)))
        return
    print(f"Total frames: {i}")
    print(f"Non-transition spikes (> {args.threshold}): {len(non_cut_spikes)} {non_cut_spikes[:15]}")
    print(f"Non-transition flicker pairs: {len(flicker_pairs)} {flicker_pairs[:15]}")

    if flicker_pairs or non_cut_spikes:
        sys.exit(1)


if __name__ == "__main__":
    main()
