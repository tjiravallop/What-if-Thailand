"""Manifest loader, integer-frame timeline calculator, Canon & Release preflight validator."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .utils import APPROVED_MEDIA_DIR, REPO_ROOT, resolve_path

ALLOWED_PRODUCERS = {"f3_rig", "custom_html", "media_asset"}
ALLOWED_BUILD_MODES = {"draft", "release"}
CLEARED_PROVENANCE = {"APPROVED", "CLEARED", "OWN_ORIGINAL"}
DRAFT_PERMITTED_PROVENANCE = {"APPROVED", "CLEARED", "OWN_ORIGINAL", "DRAFT_ONLY", "DRAFT_PLACEHOLDER"}
HUMAN_EXPRESSIONS = {"shock", "fear", "anger", "worry", "cry", "smirk", "happy", "laugh", "strain"}


@dataclass
class ValidationResult:
    ok: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    total_frames: int = 0
    duration_seconds: float = 0.0
    normalized_manifest: dict[str, Any] = field(default_factory=dict)

    def add_error(self, msg: str) -> None:
        self.ok = False
        self.errors.append(msg)

    def add_warning(self, msg: str) -> None:
        self.warnings.append(msg)


def load_canon(canon_path: Path | None = None) -> dict[str, Any]:
    path = canon_path or (REPO_ROOT / "production" / "canon" / "season_01.json")
    return json.loads(path.read_text(encoding="utf-8"))


def _check_provenance(
    item_label: str,
    prov: dict[str, Any] | None,
    build_mode: str,
    res: ValidationResult,
) -> None:
    if not prov or not isinstance(prov, dict):
        if build_mode == "release":
            res.add_error(f"[RELEASE-PREFLIGHT] {item_label}: missing provenance metadata (fail-closed)")
        else:
            res.add_warning(f"[DRAFT-PREFLIGHT] {item_label}: missing provenance metadata")
        return
    status = str(prov.get("status", "UNKNOWN")).upper()
    if build_mode == "release":
        if status not in CLEARED_PROVENANCE:
            res.add_error(
                f"[RELEASE-PREFLIGHT] {item_label}: provenance status '{status}' is not cleared for release "
                f"(allowed: {sorted(CLEARED_PROVENANCE)})"
            )
    else:
        if status in {"UNVERIFIED", "UNKNOWN", "MISSING", "PROHIBITED"}:
            res.add_error(
                f"[DRAFT-PREFLIGHT] {item_label}: provenance status '{status}' is blocked even in draft "
                "(replace with permitted placeholder or cleared asset)"
            )
        elif status not in CLEARED_PROVENANCE:
            res.add_warning(f"[DRAFT-PREFLIGHT] {item_label}: using non-release asset ({status})")


def _validate_canon_shot(shot: dict[str, Any], canon: dict[str, Any], res: ValidationResult) -> None:
    sid = shot.get("shot_id", "<unknown>")
    checks = canon.get("machine_checks", {})
    banned_actions = set(checks.get("zombie_banned_actions", []))
    banned_tags = set(checks.get("zombie_banned_tags", []))
    imagination = bool(shot.get("imagination", False))
    tags = set(shot.get("canon_tags", []))

    for tag in sorted(tags & banned_tags):
        if imagination:
            res.add_warning(f"[CANON-IMAGINATION] {sid}: tag '{tag}' flagged inside imagination shot (visual review required)")
        else:
            res.add_error(f"[CANON] {sid}: prohibited Season 01 tag '{tag}' in real-story shot (Bible v1.8 ZR-01/03/09)")

    if shot.get("producer") == "f3_rig":
        params = shot.get("params", {})
        actors = list(params.get("actors", []))
        crowd = params.get("crowd")
        if isinstance(crowd, dict):
            # Validate zombie actions configured on crowd too
            if crowd.get("zombies"):
                actors.extend(crowd["zombies"])
            if crowd.get("zombie_action"):
                act = crowd["zombie_action"]
                if act in banned_actions:
                    if imagination:
                        res.add_warning(f"[CANON-IMAGINATION] {sid}: crowd zombie_action '{act}' in imagination shot")
                    else:
                        res.add_error(f"[CANON] {sid}: crowd zombie_action '{act}' violates ZR-01 (no running zombies in S01)")

        for idx, actor in enumerate(actors):
            head = str(actor.get("head", ""))
            is_zombie = bool(actor.get("zombie", False)) or head.startswith("Z")
            if not is_zombie:
                # Human running and optional lip_sync are explicitly allowed
                continue
            motions_used: list[str] = []
            if actor.get("action"):
                motions_used.append(str(actor["action"]))
            seq = actor.get("sequence")
            if isinstance(seq, dict):
                for ev in seq.get("timeline", []):
                    if ev.get("motion"):
                        motions_used.append(str(ev["motion"]))
                    if ev.get("upper") and ev["upper"] != "none":
                        motions_used.append(str(ev["upper"]))
            for m in motions_used:
                if m in banned_actions:
                    if imagination:
                        res.add_warning(
                            f"[CANON-IMAGINATION] {sid} actor[{idx}]: zombie action '{m}' inside imagination shot"
                        )
                    else:
                        res.add_error(
                            f"[CANON] {sid} actor[{idx}]: zombie action '{m}' violates Season 01 ZR-01 (classic slow zombie only)"
                        )


def load_and_validate_manifest(
    manifest_path: str | Path,
    mode_override: str | None = None,
    canon_path: Path | None = None,
) -> ValidationResult:
    res = ValidationResult()
    mpath = Path(manifest_path).resolve()
    if not mpath.exists():
        res.add_error(f"Manifest not found: {mpath}")
        return res

    raw = json.loads(mpath.read_text(encoding="utf-8"))
    manifest = json.loads(json.dumps(raw))  # deep copy
    base_dir = mpath.parent

    # Basic metadata (strictly data-driven; ZERO hardcoded episode duration limits)
    fps = manifest.get("fps", 24)
    if not isinstance(fps, int) or fps <= 0:
        res.add_error(f"fps must be a positive integer, got {fps!r}")
        return res

    resolution = manifest.get("resolution", [1080, 1920])
    if (
        not isinstance(resolution, list)
        or len(resolution) != 2
        or not all(isinstance(v, int) and v > 0 for v in resolution)
    ):
        res.add_error(f"resolution must be [width, height] positive ints, got {resolution!r}")
        return res

    build_mode = mode_override or manifest.get("build_mode", "draft")
    if build_mode not in ALLOWED_BUILD_MODES:
        res.add_error(f"build_mode must be one of {sorted(ALLOWED_BUILD_MODES)}, got {build_mode!r}")
        return res
    manifest["build_mode"] = build_mode

    shots = manifest.get("shots")
    if not isinstance(shots, list) or len(shots) == 0:
        res.add_error("manifest.shots must be a non-empty list")
        return res

    canon = load_canon(canon_path)
    seen_ids: set[str] = set()
    cursor = 0
    shot_map: dict[str, dict[str, Any]] = {}

    for idx, shot in enumerate(shots):
        sid = shot.get("shot_id")
        if not sid or not isinstance(sid, str):
            res.add_error(f"shots[{idx}]: missing string shot_id")
            continue
        if sid in seen_ids:
            res.add_error(f"Duplicate shot_id: {sid}")
            continue
        seen_ids.add(sid)

        producer = shot.get("producer")
        if producer not in ALLOWED_PRODUCERS:
            res.add_error(f"{sid}: unsupported producer {producer!r} (allowed: {sorted(ALLOWED_PRODUCERS)})")

        dur = shot.get("duration_frames")
        if not isinstance(dur, int) or dur <= 0:
            res.add_error(f"{sid}: duration_frames must be a positive integer, got {dur!r}")
            continue

        # Enforce half-open integer frame intervals [start_frame, end_frame)
        if "start_frame" in shot and shot["start_frame"] != cursor:
            res.add_error(f"{sid}: declared start_frame={shot['start_frame']} != cumulative cursor={cursor}")
        if "end_frame" in shot and shot["end_frame"] != cursor + dur:
            res.add_error(f"{sid}: declared end_frame={shot['end_frame']} != expected {cursor + dur}")

        shot["start_frame"] = cursor
        shot["end_frame"] = cursor + dur
        cursor += dur
        shot_map[sid] = shot

        # Provenance check for shot + nested assets
        _check_provenance(f"shot {sid}", shot.get("provenance"), build_mode, res)
        params = shot.get("params", {})
        if isinstance(params.get("scene"), dict) and params["scene"].get("provenance"):
            _check_provenance(f"shot {sid} scene", params["scene"]["provenance"], build_mode, res)
        for a_idx, asset_prov in enumerate(shot.get("asset_provenance", [])):
            _check_provenance(f"shot {sid} asset[{a_idx}]", asset_prov, build_mode, res)

        # Producer-specific static checks
        if producer == "custom_html":
            html_rel = params.get("html")
            if not html_rel:
                res.add_error(f"{sid}: custom_html requires params.html")
            else:
                hp = resolve_path(html_rel, base_dir)
                if not hp.exists():
                    res.add_error(f"{sid}: custom_html file not found: {hp}")
        elif producer == "media_asset":
            source_type = params.get("source_type", "still")
            if source_type == "approved_footage":
                if not params.get("asset_id") or not params.get("version"):
                    res.add_error(f"{sid}: approved_footage requires params.asset_id and params.version")
            elif source_type in {"still", "video", "image_sequence"}:
                src = params.get("path")
                if not src:
                    res.add_error(f"{sid}: media_asset ({source_type}) requires params.path")
                else:
                    sp = resolve_path(src, base_dir)
                    if not sp.exists():
                        res.add_error(f"{sid}: media_asset path not found: {sp}")
            else:
                res.add_error(f"{sid}: unsupported media_asset source_type {source_type!r}")

        # Canon validation
        _validate_canon_shot(shot, canon, res)

    # Validate audio cues reference valid frames/shots and provenance
    audio_cfg = manifest.get("audio", {})
    for c_idx, cue in enumerate(audio_cfg.get("cues", [])):
        if "shot_id" in cue:
            ref_shot = shot_map.get(cue["shot_id"])
            if not ref_shot:
                res.add_error(f"audio.cues[{c_idx}]: unknown shot_id {cue['shot_id']!r}")
            else:
                offset = int(cue.get("offset_frames", 0))
                cue["resolved_start_frame"] = ref_shot["start_frame"] + offset
        else:
            cue["resolved_start_frame"] = int(cue.get("start_frame", 0))
        if cue["resolved_start_frame"] < 0 or cue["resolved_start_frame"] >= max(1, cursor):
            res.add_error(
                f"audio.cues[{c_idx}]: resolved_start_frame={cue['resolved_start_frame']} outside [0, {cursor})"
            )
        if cue.get("provenance"):
            _check_provenance(f"audio cue {cue.get('id', c_idx)}", cue["provenance"], build_mode, res)
        elif build_mode == "release":
            res.add_error(f"[RELEASE-PREFLIGHT] audio cue {cue.get('id', c_idx)}: missing provenance")

    # Validate global overlays / fonts provenance in release mode
    overlay_cfg = manifest.get("overlays", {})
    if overlay_cfg.get("font_provenance"):
        _check_provenance("overlay font", overlay_cfg["font_provenance"], build_mode, res)
    elif build_mode == "release":
        res.add_warning("[RELEASE-PREFLIGHT] overlay font_provenance not explicitly attached (verify Thai.ttf license)")

    # Validate subtitles bounds
    for s_idx, sub in enumerate(manifest.get("subtitles", [])):
        if "shot_id" in sub and sub["shot_id"] in shot_map:
            ref = shot_map[sub["shot_id"]]
            sf = ref["start_frame"] + int(sub.get("offset_frames", 0))
            ef = sub.get("end_frame")
            if ef is None:
                ef = min(ref["end_frame"], sf + int(sub.get("duration_frames", ref["duration_frames"])))
            sub["start_frame"] = sf
            sub["end_frame"] = ef
        sf, ef = sub.get("start_frame"), sub.get("end_frame")
        if not isinstance(sf, int) or not isinstance(ef, int) or sf < 0 or ef <= sf or ef > cursor:
            res.add_error(f"subtitles[{s_idx}]: invalid frame range [{sf}, {ef}) for total_frames={cursor}")

    # Validate QC intentional black / fade ranges
    qc_cfg = manifest.get("qc", {})
    for r_idx, rng in enumerate(qc_cfg.get("intentional_black_ranges", [])):
        sf, ef = rng.get("start_frame"), rng.get("end_frame")
        if not isinstance(sf, int) or not isinstance(ef, int) or sf < 0 or ef <= sf or ef > cursor:
            res.add_error(f"qc.intentional_black_ranges[{r_idx}]: invalid range [{sf}, {ef})")
        if not rng.get("reason"):
            res.add_error(f"qc.intentional_black_ranges[{r_idx}]: must specify non-empty 'reason'")

    manifest["total_frames"] = cursor
    manifest["duration_seconds"] = cursor / fps
    manifest["_manifest_path"] = str(mpath)
    manifest["_base_dir"] = str(base_dir)
    res.total_frames = cursor
    res.duration_seconds = cursor / fps
    res.normalized_manifest = manifest
    return res
