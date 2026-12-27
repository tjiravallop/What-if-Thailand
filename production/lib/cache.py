"""Dependency-aware SHA-256 Shot Cache for P8."""
from __future__ import annotations

import json
from fractions import Fraction
from pathlib import Path
from typing import Any

from .utils import (
    APPROVED_MEDIA_DIR,
    POSE_RIG_DIR,
    RENDER_CACHE_DIR,
    REPO_ROOT,
    THAI_FONT_PATH,
    ffprobe_media,
    intermediate_ext,
    resolve_path,
    sha256_file,
    sha256_json,
)

PRODUCER_MODULES = {
    "f3_rig": REPO_ROOT / "production" / "producers" / "f3_rig.py",
    "custom_html": REPO_ROOT / "production" / "producers" / "custom_html.py",
    "media_asset": REPO_ROOT / "production" / "producers" / "media_asset.py",
}


def collect_shot_dependencies(shot: dict[str, Any], manifest: dict[str, Any]) -> dict[str, str]:
    """Return deterministic map of dependency label -> sha256 covering every visual input to a shot."""
    deps: dict[str, str] = {}
    base_dir = Path(manifest["_base_dir"])
    producer = shot["producer"]
    params = shot.get("params", {})

    # 1. Producer code + shared utils
    pmod = PRODUCER_MODULES[producer]
    if pmod.exists():
        deps[f"producer:{producer}"] = sha256_file(pmod)
    utils_py = REPO_ROOT / "production" / "lib" / "utils.py"
    if utils_py.exists():
        deps["lib:utils"] = sha256_file(utils_py)

    # 2. Explicit extra dependencies listed on shot
    for dep_rel in shot.get("dependencies", []):
        p = resolve_path(dep_rel, base_dir)
        deps[f"dep:{dep_rel}"] = sha256_file(p) if p.exists() else "MISSING"

    # 3. Producer-specific engine & asset dependencies
    if producer == "f3_rig":
        for fname in ("f3-rig.js", "f3-wardrobe.js"):
            fp = POSE_RIG_DIR / "output" / fname
            deps[f"engine:{fname}"] = sha256_file(fp) if fp.exists() else "MISSING"
        scene = params.get("scene", {})
        if isinstance(scene, dict):
            if scene.get("library"):
                deps["camera"] = sha256_file(REPO_ROOT / "production/full/camera.js")
            for layer_key in ("far", "mid", "near", "image", "extra", "pole"):
                if scene.get(layer_key):
                    lp = resolve_path(scene[layer_key], base_dir)
                    deps[f"scene:{layer_key}"] = sha256_file(lp) if lp.exists() else "MISSING"
        if THAI_FONT_PATH.exists():
            deps["font:Thai.ttf"] = sha256_file(THAI_FONT_PATH)

    elif producer == "custom_html":
        hp = resolve_path(params["html"], base_dir)
        deps[f"html:{params['html']}"] = sha256_file(hp) if hp.exists() else "MISSING"
        for asset_rel in params.get("assets", []):
            ap = resolve_path(asset_rel, base_dir)
            deps[f"asset:{asset_rel}"] = sha256_file(ap) if ap.exists() else "MISSING"
        if params.get("font"):
            fp = resolve_path(params["font"], base_dir)
            deps[f"font:{params['font']}"] = sha256_file(fp) if fp.exists() else "MISSING"
        elif THAI_FONT_PATH.exists():
            deps["font:Thai.ttf"] = sha256_file(THAI_FONT_PATH)

    elif producer == "media_asset":
        stype = params.get("source_type", "still")
        if stype == "approved_footage":
            reg_path = APPROVED_MEDIA_DIR / "registry.json"
            if reg_path.exists():
                reg = json.loads(reg_path.read_text(encoding="utf-8"))
                match = next(
                    (
                        a
                        for a in reg.get("artifacts", [])
                        if a.get("asset_id") == params.get("asset_id") and a.get("version") == params.get("version")
                    ),
                    None,
                )
                if match:
                    deps["approved_registry_sha256"] = str(match.get("sha256", ""))
                    ap = resolve_path(match["path"], REPO_ROOT)
                    deps["approved_file_sha256"] = sha256_file(ap) if ap.exists() else "MISSING"
                else:
                    deps["approved_registry_sha256"] = "NOT_FOUND"
        elif stype in {"still", "video"}:
            sp = resolve_path(params["path"], base_dir)
            deps[f"media:{params['path']}"] = sha256_file(sp) if sp.exists() else "MISSING"
        elif stype == "image_sequence":
            seq_dir = resolve_path(params["path"], base_dir)
            if seq_dir.is_dir():
                files = sorted(seq_dir.glob(params.get("glob", "*.png")))
                deps["seq_files"] = sha256_json([(f.name, sha256_file(f)) for f in files])
            else:
                deps["seq_files"] = "MISSING"

    return deps


def compute_shot_cache_key(
    shot: dict[str, Any],
    manifest: dict[str, Any],
    codec: str,
) -> tuple[str, dict[str, str]]:
    """Compute cache key excluding timeline start/end & subtitle/audio changes (pure shot visual identity)."""
    deps = collect_shot_dependencies(shot, manifest)
    # Deliberately omit start_frame/end_frame, subtitles, audio, overlays so moving/editing subs keeps hits
    visual_spec = {
        "shot_id": shot["shot_id"],
        "producer": shot["producer"],
        "duration_frames": shot["duration_frames"],
        "params": shot.get("params", {}),
        "seed": shot.get("seed", 0),
        "fps": manifest["fps"],
        "resolution": manifest["resolution"],
        "intermediate_codec": codec,
        "dependencies": deps,
    }
    return sha256_json(visual_spec), deps


def cache_artifact_paths(shot_id: str, cache_key: str, codec: str, cache_dir: Path | None = None) -> tuple[Path, Path]:
    root = (cache_dir or RENDER_CACHE_DIR) / "shots"
    root.mkdir(parents=True, exist_ok=True)
    stem = f"{shot_id}_{cache_key[:16]}"
    return root / f"{stem}{intermediate_ext(codec)}", root / f"{stem}.meta.json"


def check_cache_hit(
    shot: dict[str, Any],
    cache_key: str,
    codec: str,
    fps: int,
    resolution: list[int],
    cache_dir: Path | None = None,
) -> tuple[bool, Path, Path, dict[str, Any] | None]:
    media_path, meta_path = cache_artifact_paths(shot["shot_id"], cache_key, codec, cache_dir)
    if not media_path.exists() or not meta_path.exists():
        return False, media_path, meta_path, None
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if (meta.get("cache_key") != cache_key or meta.get("codec") != codec
                or meta.get("shot_id") != shot["shot_id"]
                or meta.get("size_bytes") != media_path.stat().st_size):
            return False, media_path, meta_path, None
        if meta.get("sha256") != sha256_file(media_path):
            return False, media_path, meta_path, None
        if int(meta.get("decoded_frames", 0)) != shot["duration_frames"]:
            return False, media_path, meta_path, None
        probe = ffprobe_media(media_path, count_frames=False)
        vstreams = [s for s in probe.get("streams", []) if s.get("codec_type") == "video"]
        astreams = [s for s in probe.get("streams", []) if s.get("codec_type") == "audio"]
        if len(vstreams) != 1 or len(astreams) != 0:
            return False, media_path, meta_path, None
        vs = vstreams[0]
        if Fraction(vs["avg_frame_rate"]) != fps or Fraction(vs["r_frame_rate"]) != fps:
            return False, media_path, meta_path, None
        if int(vs.get("width", 0)) != resolution[0] or int(vs.get("height", 0)) != resolution[1]:
            return False, media_path, meta_path, None
        return True, media_path, meta_path, meta
    except Exception:
        return False, media_path, meta_path, None


def write_cache_meta(
    media_path: Path,
    meta_path: Path,
    shot: dict[str, Any],
    cache_key: str,
    codec: str,
    deps: dict[str, str],
    render_ms: float,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    probe = ffprobe_media(media_path, count_frames=True)
    vstreams = [s for s in probe.get("streams", []) if s.get("codec_type") == "video"]
    astreams = [s for s in probe.get("streams", []) if s.get("codec_type") == "audio"]
    if len(vstreams) != 1:
        raise RuntimeError(f"Shot {shot['shot_id']} intermediate has {len(vstreams)} video streams")
    if len(astreams) != 0:
        raise RuntimeError(f"Shot {shot['shot_id']} intermediate MUST be silent (found {len(astreams)} audio streams)")
    read_frames = int(vstreams[0].get("nb_read_frames") or vstreams[0].get("nb_frames") or 0)
    if read_frames != shot["duration_frames"]:
        raise RuntimeError(
            f"Shot {shot['shot_id']} frame count mismatch: decoded={read_frames}, expected={shot['duration_frames']}"
        )
    meta = {
        "shot_id": shot["shot_id"],
        "producer": shot["producer"],
        "cache_key": cache_key,
        "codec": codec,
        "duration_frames": shot["duration_frames"],
        "decoded_frames": read_frames,
        "size_bytes": media_path.stat().st_size,
        "sha256": sha256_file(media_path),
        "render_ms": round(render_ms, 2),
        "dependencies": deps,
        "extra": extra or {},
    }
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return meta
