"""Shared utility helpers for P8 Hybrid Master Timeline Assembler."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
RENDER_CACHE_DIR = REPO_ROOT / "render_cache"
EXPORTS_DIR = REPO_ROOT / "exports"
APPROVED_MEDIA_DIR = REPO_ROOT / "approved_media"
POSE_RIG_DIR = REPO_ROOT / "creative" / "pose_rig"
THAI_FONT_PATH = REPO_ROOT / "creative" / "phase_05" / "f3_v3" / "art" / "Thai.ttf"


def resolve_path(p: str | Path, base: Path | None = None) -> Path:
    path = Path(p)
    if path.is_absolute():
        return path
    if base is not None:
        cand = (base / path).resolve()
        if cand.exists():
            return cand
    return (REPO_ROOT / path).resolve()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_json(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


# The merged work tree includes the approved P6 V2. Keep the earlier P5
# comparison visible in reports so the baseline change is auditable.
def git_info(baseline_ref: str = "429c3ebaf00658ede7ed9a25655ba7568cdc7071") -> dict[str, Any]:
    def _run(*args: str) -> str:
        try:
            return subprocess.check_output(["git", *args], cwd=REPO_ROOT, stderr=subprocess.DEVNULL).decode().strip()
        except Exception:
            return ""

    head = _run("rev-parse", "--short", "HEAD")
    branch = _run("branch", "--show-current")
    dirty = [ln for ln in _run("status", "--short").splitlines() if ln.strip()]
    core_paths = ["creative/pose_rig/", "creative/phase_05/", "creative/environments/"]
    valid_ref = bool(_run("rev-parse", "--verify", baseline_ref + "^{commit}"))
    diff_core = [
        ln for ln in _run("diff", "--name-only", baseline_ref, "--", *core_paths).splitlines() if ln.strip()
    ]
    return {
        "head": head or "unknown",
        "branch": branch or "unknown",
        "dirty_count": len(dirty),
        "baseline_ref": baseline_ref,
        "core_engine_touched": not valid_ref or bool(diff_core),
        "baseline_available": valid_ref,
        "changes_since_2763fd1": _run("diff","--name-only","2763fd1","--",*core_paths).splitlines(),
        "core_engine_diff_files": diff_core,
    }


def find_chromium() -> str | None:
    for cand in [os.getenv("CHROME"), shutil.which("chromium"), shutil.which("chromium-browser")]:
        if cand and Path(cand).exists():
            return cand
    return None


def ffprobe_media(path: Path, count_frames: bool = True) -> dict[str, Any]:
    cmd = ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json"]
    if count_frames:
        cmd.append("-count_frames")
    cmd.append(str(path))
    out = subprocess.check_output(cmd).decode("utf-8")
    return json.loads(out)


def verify_null_decode(path: Path) -> tuple[bool, str]:
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    return proc.returncode == 0, proc.stderr.strip()


def intermediate_ext(codec: str) -> str:
    if codec == "ffv1":
        return ".mkv"
    if codec in ("h264_444_crf12", "h264_420_crf14"):
        return ".mp4"
    raise ValueError(f"Unsupported intermediate codec: {codec}")


def intermediate_ffmpeg_args(codec: str, fps: int, width: int, height: int) -> list[str]:
    """Return FFmpeg output args for standardized silent shot intermediate artifacts."""
    if codec == "ffv1":
        # True mathematically lossless RGB/BGR0 or YUV444P intermediate (no chroma loss, no generation loss)
        return [
            "-an",
            "-vf", f"scale={width}:{height}:flags=lanczos,fps={fps}",
            "-c:v", "ffv1",
            "-level", "3",
            "-coder", "0",
            "-slices", "4",
            "-threads", "2",
            "-slicecrc", "1",
            "-pix_fmt", "bgr0",
            "-r", f"{fps}/1",
        ]
    if codec == "h264_444_crf12":
        # High444 CRF12 (NOTE: lossy — benchmarked in AT10 against lossless FFV1)
        return [
            "-an",
            "-vf",
            f"scale={width}:{height}:flags=lanczos:out_color_matrix=bt709:in_range=full:out_range=tv,fps={fps},format=yuv444p",
            "-c:v", "libx264",
            "-profile:v", "high444",
            "-crf", "12",
            "-preset", "fast",
            "-colorspace", "bt709",
            "-color_primaries", "bt709",
            "-color_trc", "bt709",
            "-color_range", "tv",
            "-r", f"{fps}/1",
            "-movflags", "+faststart",
        ]
    if codec == "h264_420_crf14":
        return [
            "-an",
            "-vf",
            f"scale={width}:{height}:flags=lanczos:out_color_matrix=bt709:in_range=full:out_range=tv,fps={fps},format=yuv420p",
            "-c:v", "libx264",
            "-profile:v", "high",
            "-crf", "14",
            "-preset", "fast",
            "-colorspace", "bt709",
            "-color_primaries", "bt709",
            "-color_trc", "bt709",
            "-color_range", "tv",
            "-r", f"{fps}/1",
            "-movflags", "+faststart",
        ]
    raise ValueError(f"Unsupported intermediate codec: {codec}")
