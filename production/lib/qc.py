"""Technical QC validator for P8 final master & intermediates (frame count, sync, scoped black/static detection)."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import numpy as np

from .utils import ffprobe_media, verify_null_decode


def _in_ranges(frame_idx: int, ranges: list[dict[str, Any]]) -> bool:
    for r in ranges:
        if int(r["start_frame"]) <= frame_idx < int(r["end_frame"]):
            return True
    return False


def _compress_indices(indices: list[int]) -> list[list[int]]:
    if not indices:
        return []
    out: list[list[int]] = []
    start = prev = indices[0]
    for x in indices[1:]:
        if x == prev + 1:
            prev = x
        else:
            out.append([start, prev + 1])
            start = prev = x
    out.append([start, prev + 1])
    return out


def run_master_qc(
    mp4_path: Path,
    manifest: dict[str, Any],
    audio_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run comprehensive decoded-frame QC on the final MP4 without disabling checks globally."""
    fps = int(manifest["fps"])
    expected_frames = int(manifest["total_frames"])
    expected_w, expected_h = manifest["resolution"]
    qc_cfg = manifest.get("qc", {})
    intentional_black = list(qc_cfg.get("intentional_black_ranges", []))
    allow_static = list(qc_cfg.get("allow_static_ranges", []))
    static_run_limit = int(qc_cfg.get("max_undeclared_static_run", 18))

    defects: list[str] = []
    warnings: list[str] = []

    # 1. ffprobe -count_frames
    probe = ffprobe_media(mp4_path, count_frames=True)
    vstreams = [s for s in probe.get("streams", []) if s.get("codec_type") == "video"]
    astreams = [s for s in probe.get("streams", []) if s.get("codec_type") == "audio"]

    if len(vstreams) != 1:
        defects.append(f"Expected 1 video stream, found {len(vstreams)}")
        return {"passed": False, "defects": defects, "warnings": warnings, "probe": probe}

    vs = vstreams[0]
    read_frames = int(vs.get("nb_read_frames") or vs.get("nb_frames") or 0)
    width = int(vs.get("width", 0))
    height = int(vs.get("height", 0))
    r_fps = str(vs.get("r_frame_rate", ""))
    avg_fps = str(vs.get("avg_frame_rate", ""))
    pix_fmt = str(vs.get("pix_fmt", ""))
    color_space = str(vs.get("color_space", ""))
    color_range = str(vs.get("color_range", ""))

    if read_frames != expected_frames:
        defects.append(f"Frame count mismatch: decoded={read_frames} != expected={expected_frames}")
    if (width, height) != (expected_w, expected_h):
        defects.append(f"Resolution mismatch: {width}x{height} != {expected_w}x{expected_h}")
    if r_fps != f"{fps}/1" or avg_fps != f"{fps}/1":
        defects.append(f"Non-CFR frame rate: r_frame_rate={r_fps}, avg_frame_rate={avg_fps}, expected {fps}/1")
    if pix_fmt != "yuv420p":
        defects.append(f"Master pix_fmt={pix_fmt}, expected yuv420p")
    if color_space != "bt709":
        warnings.append(f"Video color_space={color_space} (expected bt709)")
    if color_range != "tv":
        warnings.append(f"Video color_range={color_range} (expected tv)")

    # 2. Null decode integrity check
    null_ok, null_err = verify_null_decode(mp4_path)
    if not null_ok:
        defects.append(f"FFmpeg null decode failed: {null_err}")

    # 3. Audio stream & sync check
    video_dur = expected_frames / float(fps)
    audio_summary: dict[str, Any] = {"present": len(astreams) > 0}
    if len(astreams) != 1:
        defects.append(f"Expected 1 audio stream in master MP4, found {len(astreams)}")
    else:
        a = astreams[0]
        a_sr = int(a.get("sample_rate", 0))
        a_dur = float(a.get("duration", probe.get("format", {}).get("duration", 0.0)))
        a_start = float(a.get("start_time", 0.0))
        sync_delta_ms = (a_dur - video_dur) * 1000.0
        one_frame_ms = 1000.0 / float(fps)
        audio_summary.update(
            {
                "codec_name": a.get("codec_name"),
                "sample_rate": a_sr,
                "channels": int(a.get("channels", 0)),
                "duration_seconds": round(a_dur, 6),
                "start_time_seconds": round(a_start, 6),
                "video_duration_seconds": round(video_dur, 6),
                "duration_delta_ms": round(sync_delta_ms, 2),
                "one_frame_ms": round(one_frame_ms, 2),
                "within_one_frame": abs(sync_delta_ms) <= one_frame_ms + 5.0,
                "pre_encode_samples_per_channel": audio_info.get("total_samples_per_channel") if audio_info else None,
            }
        )
        if a_sr != 48000:
            defects.append(f"Audio sample_rate={a_sr}, expected 48000")
        # Allow tiny AAC priming/frame-size padding (<= 1 frame + 5ms = 46.7ms)
        if abs(sync_delta_ms) > one_frame_ms + 5.0:
            defects.append(
                f"Audio/video duration drift exceeds 1 frame: delta={sync_delta_ms:.2f}ms (limit {one_frame_ms:.2f}ms)"
            )

    # 4. Per-frame decoded pixel analysis (90x160 RGB24 thumbnail stream)
    tw, th = 90, 160
    proc = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(mp4_path),
            "-vf",
            f"scale={tw}:{th}:flags=area",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ],
        capture_output=True,
        check=True,
    )
    frame_bytes = tw * th * 3
    n_decoded = len(proc.stdout) // frame_bytes
    if n_decoded != expected_frames:
        defects.append(f"Raw RGB decoded frame count {n_decoded} != {expected_frames}")

    frames = np.frombuffer(proc.stdout[: n_decoded * frame_bytes], dtype=np.uint8).reshape(n_decoded, th, tw, 3)

    # Black frame detection (scoped: intentional_black_ranges allowed ONLY)
    means = frames.mean(axis=(1, 2, 3))
    p95s = np.percentile(frames, 95, axis=(1, 2, 3))
    black_indices = [int(i) for i in range(n_decoded) if means[i] < 4.5 and p95s[i] < 12.0]
    unexpected_black = [i for i in black_indices if not _in_ranges(i, intentional_black)]
    if unexpected_black:
        defects.append(f"Undeclared black frame(s) detected at ranges: {_compress_indices(unexpected_black)}")

    # Static / stuck frame detection (scoped: intentional_black_ranges & allow_static_ranges allowed)
    unexpected_static_runs: list[list[int]] = []
    if n_decoded > 1:
        diffs = np.abs(frames[1:].astype(np.int16) - frames[:-1].astype(np.int16)).mean(axis=(1, 2, 3))
        run_start: int | None = None
        for idx, d in enumerate(diffs):
            f_idx = idx + 1
            is_static = d < 0.08
            allowed = _in_ranges(f_idx, intentional_black) or _in_ranges(f_idx, allow_static)
            if is_static and not allowed:
                if run_start is None:
                    run_start = idx
            else:
                if run_start is not None:
                    run_len = f_idx - run_start
                    if run_len >= static_run_limit:
                        unexpected_static_runs.append([run_start, f_idx])
                    run_start = None
        if run_start is not None:
            run_len = n_decoded - run_start
            if run_len >= static_run_limit:
                unexpected_static_runs.append([run_start, n_decoded])

    if unexpected_static_runs:
        defects.append(
            f"Unexpected static/stuck frame run(s) (>={static_run_limit} frames) at ranges: {unexpected_static_runs}"
        )

    return {
        "passed": len(defects) == 0,
        "defects": defects,
        "warnings": warnings,
        "video": {
            "decoded_frames": read_frames,
            "expected_frames": expected_frames,
            "width": width,
            "height": height,
            "r_frame_rate": r_fps,
            "avg_frame_rate": avg_fps,
            "pix_fmt": pix_fmt,
            "color_space": color_space,
            "color_range": color_range,
            "null_decode_ok": null_ok,
        },
        "audio": audio_summary,
        "black_frame_ranges_detected": _compress_indices(black_indices),
        "unexpected_black_ranges": _compress_indices(unexpected_black),
        "unexpected_static_runs": unexpected_static_runs,
    }
