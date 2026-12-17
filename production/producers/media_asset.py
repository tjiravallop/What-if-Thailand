"""PRODUCER 3: media_asset — Still, image sequence, pre-rendered video & pinned approved_footage normalizer."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from ..lib.utils import (
    APPROVED_MEDIA_DIR,
    REPO_ROOT,
    ffprobe_media,
    intermediate_ffmpeg_args,
    resolve_path,
    sha256_file,
)


def resolve_approved_footage(asset_id: str, version: str, expected_sha256: str | None = None) -> tuple[Path, dict[str, Any]]:
    reg_path = APPROVED_MEDIA_DIR / "registry.json"
    if not reg_path.exists():
        raise FileNotFoundError(f"Approved media registry missing: {reg_path}")
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    entry = next(
        (a for a in reg.get("artifacts", []) if a.get("asset_id") == asset_id and a.get("version") == version),
        None,
    )
    if not entry:
        raise KeyError(f"Approved footage not found in registry: {asset_id}@{version}")
    media_path = resolve_path(entry["path"], REPO_ROOT)
    if not media_path.exists():
        raise FileNotFoundError(f"Approved footage file missing on disk: {media_path}")
    actual_sha = sha256_file(media_path)
    reg_sha = str(entry.get("sha256", ""))
    if not reg_sha or actual_sha != reg_sha:
        raise ValueError(
            f"Approved footage SHA-256 mismatch for {asset_id}@{version}: actual={actual_sha} != registry={reg_sha}"
        )
    if expected_sha256 and actual_sha != expected_sha256:
        raise ValueError(
            f"Approved footage SHA-256 mismatch vs manifest pin for {asset_id}@{version}: "
            f"actual={actual_sha} != expected={expected_sha256}"
        )
    return media_path, entry


def _scale_pad_filter(width: int, height: int, fit_mode: str = "cover") -> str:
    if fit_mode == "contain":
        return (
            f"scale={width}:{height}:force_original_aspect_ratio=decrease:flags=lanczos,"
            f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=#0b161e"
        )
    # Default: cover (crop cleanly to fill 1080x1920)
    return (
        f"scale={width}:{height}:force_original_aspect_ratio=increase:flags=lanczos,"
        f"crop={width}:{height}"
    )


def render_media_asset_shot(
    shot: dict[str, Any],
    manifest: dict[str, Any],
    out_path: Path,
    codec: str,
) -> dict[str, Any]:
    """Normalize media_asset into an exact-frame, silent (-an), 1080x1920 CFR intermediate."""
    fps = int(manifest["fps"])
    width, height = manifest["resolution"]
    duration_frames = int(shot["duration_frames"])
    base_dir = Path(manifest["_base_dir"])
    params = shot.get("params", {})
    source_type = params.get("source_type", "still")
    fit_mode = params.get("fit_mode", "cover")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    # Build base codec args (strip its -vf so we can compose cleanly with source filters)
    raw_args = intermediate_ffmpeg_args(codec, fps, width, height)
    vf_idx = raw_args.index("-vf")
    base_vf = raw_args[vf_idx + 1]
    out_args = raw_args[:vf_idx] + raw_args[vf_idx + 2 :]

    meta_extra: dict[str, Any] = {"source_type": source_type}

    if source_type == "still":
        src = resolve_path(params["path"], base_dir)
        if not src.exists():
            raise FileNotFoundError(f"media_asset still not found: {src}")
        # Optional subtle motion (pan/zoom) so still placeholders aren't accidentally static unless intended
        motion = params.get("motion", "none")
        if motion == "slow_zoom":
            # Render via zoompan for exact duration_frames
            vf = (
                f"{_scale_pad_filter(width, height, fit_mode)},"
                f"zoompan=z='1+0.04*on/{max(1, duration_frames - 1)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                f"d={duration_frames}:s={width}x{height}:fps={fps},{base_vf}"
            )
            cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", vf, "-frames:v", str(duration_frames), *out_args, str(out_path)]
        else:
            vf = f"{_scale_pad_filter(width, height, fit_mode)},{base_vf}"
            cmd = [
                "ffmpeg", "-y", "-v", "error",
                "-loop", "1", "-framerate", str(fps), "-i", str(src),
                "-vf", vf,
                "-frames:v", str(duration_frames),
                *out_args,
                str(out_path),
            ]
        meta_extra["source_path"] = str(src)

    elif source_type == "image_sequence":
        seq_dir = resolve_path(params["path"], base_dir)
        pattern = params.get("pattern", "frame_%04d.png")
        start_num = int(params.get("start_number", 0))
        vf = f"{_scale_pad_filter(width, height, fit_mode)},{base_vf}"
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-framerate", str(fps), "-start_number", str(start_num),
            "-i", str(seq_dir / pattern),
            "-vf", vf,
            "-frames:v", str(duration_frames),
            *out_args,
            str(out_path),
        ]
        meta_extra["source_dir"] = str(seq_dir)

    elif source_type in {"video", "approved_footage"}:
        if source_type == "approved_footage":
            src, reg_entry = resolve_approved_footage(
                params["asset_id"], params["version"], params.get("expected_sha256")
            )
            meta_extra["approved_entry"] = {
                "asset_id": reg_entry["asset_id"],
                "version": reg_entry["version"],
                "sha256": reg_entry["sha256"],
            }
        else:
            src = resolve_path(params["path"], base_dir)
            if not src.exists():
                raise FileNotFoundError(f"media_asset video not found: {src}")

        probe = ffprobe_media(src, count_frames=True)
        vstreams = [s for s in probe.get("streams", []) if s.get("codec_type") == "video"]
        astreams = [s for s in probe.get("streams", []) if s.get("codec_type") == "audio"]
        if not vstreams:
            raise ValueError(f"media_asset video has no video stream: {src}")
        src_frames = int(vstreams[0].get("nb_read_frames") or vstreams[0].get("nb_frames") or 0)
        trim_in = int(params.get("trim_in_frames", 0))
        allow_loop = bool(params.get("allow_loop", False))

        # NEVER silently pad/stretch short source footage unless explicit allow_loop is declared
        if not allow_loop and src_frames < trim_in + duration_frames:
            raise ValueError(
                f"media_asset {shot['shot_id']} source has {src_frames} frames, fewer than required "
                f"trim_in({trim_in}) + duration_frames({duration_frames})={trim_in + duration_frames}"
            )

        meta_extra["source_path"] = str(src)
        meta_extra["source_had_audio_streams"] = len(astreams)
        meta_extra["audio_stripped_an"] = True

        # Exact frame selection + ALWAYS strip audio (-an is already in out_args!)
        input_args = ["-stream_loop", "-1"] if allow_loop else []
        trim_filter = f"trim=start_frame={trim_in}:end_frame={trim_in + duration_frames},setpts=PTS-STARTPTS,"
        pre_rgb = "format=rgb24," if codec != "ffv1" else ""
        vf = f"{trim_filter}{_scale_pad_filter(width, height, fit_mode)},{pre_rgb}{base_vf}"
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            *input_args,
            "-i", str(src),
            "-an",
            "-vf", vf,
            "-frames:v", str(duration_frames),
            *out_args,
            str(out_path),
        ]
    else:
        raise ValueError(f"Unsupported media_asset source_type: {source_type!r}")

    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg failed for media_asset {shot['shot_id']}: {proc.stderr}")

    return meta_extra
