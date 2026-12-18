#!/usr/bin/env python3
"""P8 — Thin Hybrid Master Timeline Assembler CLI (f3_rig + custom_html + media_asset).

Principles:
- ENGINE-FIRST, NOT ENGINE-ONLY
- DATA-DRIVEN, NOT HARDCODED (zero hardcoded episode durations or -shortest)
- Dependency-aware SHA-256 Shot Cache (silent normalized intermediates)
- Sample-exact 48 kHz audio + HarfBuzz Thai Master Overlays + Scoped Technical QC
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from pathlib import Path
from typing import Any

# Allow running both as `python3 production/p8.py` and `python3 -m production.p8`
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from production.lib.parallel import render_parallel, renderer
from production.lib.shots import produce, shot_report
from production.lib.safety import exclusive, staged, publish_bytes
from production.lib.audio import mix_master_audio
from production.lib.cache import cache_artifact_paths, check_cache_hit, compute_shot_cache_key
from production.lib.manifest import load_and_validate_manifest
from production.lib.overlay import render_overlay_segments, write_srt
from production.lib.qc import run_master_qc
from production.post_qc import review
from production.lib.utils import EXPORTS_DIR, RENDER_CACHE_DIR, REPO_ROOT, find_chromium, git_info, sha256_file
from production.producers.custom_html import render_custom_html_shot
from production.producers.f3_rig import render_f3_rig_shot
from production.producers.media_asset import render_media_asset_shot

DEFAULT_INTERMEDIATE_CODEC = "ffv1"  # Benchmarked & locked via AT10 (lossless RGB/BGR0)


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        return


class _LocalRepoServer:
    def __init__(self, root: Path, delay_rules: dict[str, float] | None = None) -> None:
        self.root = root
        self.delay_rules = delay_rules or {}
        self.sinks: dict[str, Any] = {}
        self._httpd: socketserver.TCPServer | None = None
        self._thread: threading.Thread | None = None
        self.url: str = ""

    def register_sink(self, token: str, pipe_stdin: Any) -> None:
        self.sinks[token] = pipe_stdin

    def unregister_sink(self, token: str) -> None:
        self.sinks.pop(token, None)

    def __enter__(self) -> "_LocalRepoServer":
        delay_rules = self.delay_rules
        sinks = self.sinks
        root_str = str(self.root)

        class DelayableHandler(_QuietHandler):
            def do_GET(self) -> None:
                for substr, sec in delay_rules.items():
                    if substr in self.path:
                        time.sleep(sec)
                super().do_GET()

            def do_POST(self) -> None:
                if self.path.startswith("/_frame_sink/"):
                    token = self.path.split("/_frame_sink/", 1)[1].split("?", 1)[0]
                    pipe = sinks.get(token)
                    length = int(self.headers.get("Content-Length", "0"))
                    body = self.rfile.read(length) if length > 0 else b""
                    if pipe is None:
                        self.send_response(404)
                        self.end_headers()
                        return
                    pipe.write(body)
                    self.send_response(204)
                    self.end_headers()
                    return
                self.send_response(404)
                self.end_headers()

        handler = functools.partial(DelayableHandler, directory=root_str)

        class ReuseThreadingServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
            allow_reuse_address = True
            daemon_threads = True

        self._httpd = ReuseThreadingServer(("127.0.0.1", 0), handler)
        port = self._httpd.server_address[1]
        self.url = f"http://127.0.0.1:{port}"
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *args: Any) -> None:
        if self._httpd:
            self._httpd.shutdown()
            self._httpd.server_close()


def _assemble_master_video(
    manifest: dict[str, Any],
    shot_paths: list[Path],
    overlay_segments: list[dict[str, Any]],
    master_wav: Path,
    out_mp4: Path,
    codec: str,
    work_dir: Path,
    crf: int = 18,
    preset: str = "fast",
) -> dict[str, Any]:
    fps = int(manifest["fps"])
    total_frames = int(manifest["total_frames"])
    work_dir.mkdir(parents=True, exist_ok=True)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    # 1. Concat silent normalized shot intermediates (exact frame stitching)
    concat_txt = work_dir / "shots_concat.txt"
    lines = [f"file '{p.resolve().as_posix()}'" for p in shot_paths]
    concat_txt.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 2. Build ONE exact integer-frame RGBA overlay stream via loop+concat (1x overlay filter total!)
    png_to_input_idx: dict[str, int] = {}
    overlay_inputs: list[Path] = []
    for seg in overlay_segments:
        p = seg["png_path"]
        if p not in png_to_input_idx:
            # Input 0 = concat video, Input 1 = master WAV, Input 2+ = unique overlay PNGs
            png_to_input_idx[p] = 2 + len(overlay_inputs)
            overlay_inputs.append(Path(p))

    filter_lines: list[str] = []
    if codec == "ffv1":
        filter_lines.append("[0:v]format=gbrp[v0]")
    else:
        filter_lines.append("[0:v]scale=in_color_matrix=bt709:in_range=tv:out_range=full,format=gbrp[v0]")

    seg_labels: list[str] = []
    for idx, seg in enumerate(overlay_segments):
        inp_idx = png_to_input_idx[seg["png_path"]]
        dur = int(seg["end_frame"]) - int(seg["start_frame"])
        lbl = f"os{idx}"
        # loop=dur-1 on a 1-frame PNG produces EXACT dur integer frames with zero float drift
        filter_lines.append(f"[{inp_idx}:v]format=gbrap,loop=loop={dur - 1}:size=1:start=0,setpts=N/({fps}*TB)[{lbl}]")
        seg_labels.append(f"[{lbl}]")

    if len(seg_labels) == 1:
        ov_label = "os0"
    else:
        filter_lines.append(f"{''.join(seg_labels)}concat=n={len(seg_labels)}:v=1:a=0[ov_all]")
        ov_label = "ov_all"

    filter_lines.append(f"[v0][{ov_label}]overlay=0:0:format=rgb:shortest=0[v_ov]")
    cur = "v_ov"
    step = 0

    # Apply explicit intentional fades (e.g. fade to black on [264, 288))
    fades = list(manifest.get("fades", []))
    for rng in manifest.get("qc", {}).get("intentional_black_ranges", []):
        if rng.get("apply_fade") and not any(
            f.get("start_frame") == rng["start_frame"] and f.get("nb_frames") == (rng["end_frame"] - rng["start_frame"])
            for f in fades
        ):
            fades.append(
                {
                    "type": rng.get("fade_type", "out"),
                    "start_frame": int(rng["start_frame"]),
                    "nb_frames": int(rng["end_frame"]) - int(rng["start_frame"]),
                }
            )

    for fd in fades:
        nxt = f"vf{step + 1}"
        ftype = fd.get("type", "out")
        sf = int(fd["start_frame"])
        nf = int(fd["nb_frames"])
        filter_lines.append(f"[{cur}]fade=t={ftype}:start_frame={sf}:nb_frames={nf}:color=black[{nxt}]")
        cur = nxt
        step += 1

    # Final single RGB -> actual BT.709 TV range YUV420P conversion
    filter_lines.append(
        f"[{cur}]scale=out_color_matrix=bt709:in_range=full:out_range=tv,format=yuv420p[vout]"
    )

    fc_script = work_dir / "master_filter.txt"
    fc_script.write_text(";\n".join(filter_lines) + "\n", encoding="utf-8")

    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_txt),
        "-i",
        str(master_wav),
    ]
    for ov_png in overlay_inputs:
        cmd.extend(["-i", str(ov_png)])

    cmd.extend(
        [
            "-filter_complex_script",
            str(fc_script),
            "-map",
            "[vout]",
            "-map",
            "1:a",
            "-frames:v",
            str(total_frames),
            "-r",
            f"{fps}/1",
            "-vsync",
            "cfr",
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-crf",
            str(crf),
            "-preset",
            preset,
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_range",
            "tv",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-movflags",
            "+faststart",
            str(out_mp4),
        ]
    )

    t0 = time.perf_counter()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    if proc.returncode != 0:
        raise RuntimeError(f"Master FFmpeg assembly failed: {proc.stderr}")

    return {
        "out_mp4": str(out_mp4),
        "assembly_ms": round(elapsed_ms, 2),
        "overlay_unique_pngs": len(overlay_inputs),
        "overlay_segments": len(overlay_segments),
    }


def _render_mobile_preview(master_mp4: Path, mobile_mp4: Path) -> dict[str, Any]:
    t0 = time.perf_counter()
    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-i",
        str(master_mp4),
        "-vf",
        "scale=540:960:flags=lanczos",
        "-c:v",
        "libx264",
        "-profile:v",
        "high",
        "-crf",
        "22",
        "-preset",
        "fast",
        "-pix_fmt",
        "yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_range",
        "tv",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-movflags",
        "+faststart",
        str(mobile_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Mobile preview encode failed: {proc.stderr}")
    return {
        "mobile_mp4": str(mobile_mp4),
        "encode_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "size_bytes": mobile_mp4.stat().st_size,
    }


def build_episode(
    manifest_path: str | Path,
    codec: str = DEFAULT_INTERMEDIATE_CODEC,
    mode_override: str | None = None,
    out_dir: Path | None = None,
    cache_dir: Path | None = None,
    make_mobile: bool = True,
    delay_rules: dict[str, float] | None = None,
    jobs: int = 1,
    build_id: str | None = None,
) -> dict[str, Any]:
    """Validate, render (with Shot Cache), mix audio, composite overlays, QC, and emit build_report.json."""
    if type(jobs) is not int or jobs < 1:
        raise ValueError("jobs must be a positive integer")
    t_total_start = time.perf_counter()
    val = load_and_validate_manifest(manifest_path, mode_override=mode_override)
    if not val.ok:
        raise ValueError("Manifest validation failed:\n  - " + "\n  - ".join(val.errors))

    manifest = val.normalized_manifest
    ep_id = manifest.get("episode_id", Path(manifest_path).stem)
    export_dir = (out_dir or (EXPORTS_DIR / ep_id)).resolve()
    export_dir.mkdir(parents=True, exist_ok=True)
    with exclusive(export_dir / "build_report.json", wait=False):
        return _build(manifest_path, val, export_dir, cache_dir, codec, make_mobile,
                      delay_rules, t_total_start, jobs, build_id)


def _build(manifest_path, val, export_dir, cache_dir, codec, make_mobile,
           delay_rules, t_total_start, jobs, build_id):
    manifest = val.normalized_manifest
    ep_id = manifest.get("episode_id", Path(manifest_path).stem)
    cdir = (cache_dir or RENDER_CACHE_DIR).resolve()
    (cdir / "work").mkdir(parents=True, exist_ok=True)
    work_dir = Path(tempfile.mkdtemp(dir=cdir / "work", prefix="build-"))

    # Compute cache status for every shot up front
    plan: list[dict[str, Any]] = []
    for shot in manifest["shots"]:
        ckey, deps = compute_shot_cache_key(shot, manifest, codec)
        media, _ = cache_artifact_paths(shot["shot_id"], ckey, codec, cdir)
        with exclusive(media):
            hit, mpath, meta_path, _ = check_cache_hit(
                shot, ckey, codec, manifest["fps"], manifest["resolution"], cache_dir=cdir
            )
        plan.append(
            {
                "shot": shot,
                "cache_key": ckey,
                "deps": deps,
                "hit": hit,
                "media_path": mpath,
                "meta_path": meta_path,
            }
        )

    if jobs > 1:
        shots_report = render_parallel(plan, manifest, codec, jobs, delay_rules)
    with renderer(delay_rules) as (browser, srv):
        if jobs == 1:
            shots_report = [shot_report(item) if item["hit"] else
                            produce(item, manifest, codec, browser, srv) for item in plan]
        overlay_segments = render_overlay_segments(manifest, browser, cache_dir=cdir)
    cache_hits = sum(row["cache_status"] == "HIT" for row in shots_report)
    cache_misses = len(plan) - cache_hits

    out_srt = write_srt(manifest, export_dir / f"{ep_id}.srt")

    # 3. Sample-exact 48 kHz Audio Mix
    master_wav = work_dir / f"{ep_id}_master_48k.wav"
    audio_info = mix_master_audio(manifest, master_wav)

    # 4. Assemble Master MP4
    shot_paths = [item["media_path"] for item in plan]
    out_mp4 = export_dir / f"{ep_id}_master.mp4"
    enc_preset = "veryfast" if manifest["build_mode"] == "draft" else "medium"
    with staged(out_mp4) as temp_mp4:
        asm_info = _assemble_master_video(
            manifest, shot_paths, overlay_segments, master_wav, temp_mp4, codec, work_dir, preset=enc_preset
        )

    asm_info["out_mp4"] = str(out_mp4)
    mobile_info = None
    if make_mobile:
        mobile = export_dir / f"{ep_id}_mobile_540x960.mp4"
        with staged(mobile) as temp_mobile:
            mobile_info = _render_mobile_preview(out_mp4, temp_mobile)
        mobile_info["mobile_mp4"] = str(mobile)

    # 5. Technical QC on final decoded MP4
    qc_result = run_master_qc(out_mp4, manifest, audio_info=audio_info)

    total_ms = (time.perf_counter() - t_total_start) * 1000.0
    ginfo = git_info()
    producer_counts = dict(Counter(s["producer"] for s in manifest["shots"]))

    report = {
        "episode_id": ep_id,
        "jobs": jobs,
        "build_id": build_id or work_dir.name,
        "manifest_path": str(Path(manifest_path).resolve()),
        "build_mode": manifest["build_mode"],
        "intermediate_codec": codec,
        "fps": manifest["fps"],
        "resolution": manifest["resolution"],
        "total_frames": manifest["total_frames"],
        "duration_seconds": round(manifest["duration_seconds"], 6),
        "git": ginfo,
        "core_engine_touched": ginfo["core_engine_touched"],
        "validation_warnings": val.warnings,
        "producer_counts": producer_counts,
        "cache": {
            "hits": cache_hits,
            "misses": cache_misses,
            "hit_rate": round(cache_hits / max(1, cache_hits + cache_misses), 4),
        },
        "shots": shots_report,
        "audio": audio_info,
        "assembly": asm_info,
        "mobile_preview": mobile_info,
        "outputs": {
            "master_mp4": str(out_mp4),
            "master_mp4_sha256": sha256_file(out_mp4),
            "master_mp4_bytes": out_mp4.stat().st_size,
            "srt": str(out_srt),
            "master_wav": str(master_wav),
        },
        "qc": qc_result,
        "timings": {
            "total_wall_ms": round(total_ms, 2),
        },
        # Honest KPI tracking — unmeasured external metrics explicitly null (NEVER fabricated)
        "kpi": {
            "wall_clock_seconds": round(total_ms / 1000.0, 3),
            "cache_hits": cache_hits,
            "cache_misses": cache_misses,
            "core_engine_touched": ginfo["core_engine_touched"],
            "human_active_time_seconds": None,
            "ai_quota_consumption": None,
            "monetary_cost_usd": None,
        },
    }

    report_path = export_dir / "build_report.json"
    publish_bytes(report_path, (json.dumps(report, indent=2, ensure_ascii=False) + "\n").encode())
    report["report_path"] = str(report_path)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="P8 Thin Hybrid Master Timeline Assembler")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate", help="Validate manifest, canon, and draft/release preflight")
    p_val.add_argument("manifest", help="Path to episode manifest JSON")
    p_val.add_argument("--mode", choices=["draft", "release"], default=None)

    p_build = sub.add_parser("build", help="Render cached shots, mix audio, assemble MP4, and run QC")
    p_build.add_argument("manifest", help="Path to episode manifest JSON")
    p_build.add_argument("--codec", choices=["ffv1", "h264_444_crf12", "h264_420_crf14"], default=DEFAULT_INTERMEDIATE_CODEC)
    p_build.add_argument("--mode", choices=["draft", "release"], default=None)
    p_build.add_argument("--jobs", type=int, default=1)
    p_build.add_argument("--out-dir", default=None)
    p_build.add_argument("--no-mobile", action="store_true")
    p_build.add_argument("--content", action="store_true")
    p_build.add_argument("--no-post-qc", action="store_true", help="Skip extra Reels review")

    args = parser.parse_args()

    if args.cmd == "validate":
        res = load_and_validate_manifest(args.manifest, mode_override=args.mode)
        print(
            json.dumps(
                {
                    "ok": res.ok,
                    "total_frames": res.total_frames,
                    "duration_seconds": res.duration_seconds,
                    "errors": res.errors,
                    "warnings": res.warnings,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0 if res.ok else 1

    if args.cmd == "build":
        rep = build_episode(
            args.manifest,
            codec=args.codec,
            jobs=args.jobs,
            mode_override=args.mode,
            out_dir=Path(args.out_dir) if args.out_dir else None,
            make_mobile=not args.no_mobile,
        )
        post = {"status": "skipped"} if args.no_post_qc else review(
            rep["outputs"]["master_mp4"], rep["total_frames"], rep["fps"], content=args.content, shots=rep["shots"])
        print(
            json.dumps(
                {
                    "episode_id": rep["episode_id"],
                    "total_frames": rep["total_frames"],
                    "duration_seconds": rep["duration_seconds"],
                    "cache": rep["cache"],
                    "qc_passed": rep["qc"]["passed"],
                    "post_qc": post,
                    "qc_defects": rep["qc"]["defects"],
                    "master_mp4": rep["outputs"]["master_mp4"],
                    "report_path": rep["report_path"],
                    "total_wall_ms": rep["timings"]["total_wall_ms"],
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0 if rep["qc"]["passed"] else 2

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
