"""PRODUCER 2: custom_html — Deterministic frame-index-driven HTML5 Canvas/SVG shot renderer."""
from __future__ import annotations

import base64
import subprocess
import uuid
from pathlib import Path
from typing import Any

from ..lib.utils import REPO_ROOT, intermediate_ffmpeg_args, resolve_path


def render_custom_html_shot(
    shot: dict[str, Any],
    manifest: dict[str, Any],
    out_path: Path,
    codec: str,
    browser: Any,
    server: Any,
) -> dict[str, Any]:
    """
    Render a custom HTML shot deterministically.
    Contract required on target HTML:
      - window.SHOT_READY (Promise resolving ONLY after document.fonts.ready + all img.decode() finish)
      - window.renderFrame(frameIdx, totalFrames, params) -> draws onto <canvas id="stage"> (fast raw RGBA pipe) or DOM
    Fails fast on HTTP >= 400, failed requests, console/page errors, or SHOT_READY rejection.
    """
    fps = int(manifest["fps"])
    width, height = manifest["resolution"]
    duration_frames = int(shot["duration_frames"])
    base_dir = Path(manifest["_base_dir"])
    params = shot.get("params", {})

    html_path = resolve_path(params["html"], base_dir)
    if not html_path.exists():
        raise FileNotFoundError(f"custom_html file not found: {html_path}")
    rel_url = html_path.relative_to(REPO_ROOT).as_posix()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    page = browser.new_page(viewport={"width": width, "height": height})
    page_errors: list[str] = []
    bad_responses: list[str] = []
    failed_reqs: list[str] = []

    page.on("pageerror", lambda exc: page_errors.append(str(exc)))
    page.on("requestfailed", lambda req: failed_reqs.append(f"{req.url}: {req.failure}"))
    page.on(
        "response",
        lambda resp: bad_responses.append(f"HTTP {resp.status} {resp.url}") if resp.status >= 400 else None,
    )

    try:
        query = params.get("query", "")
        url = f"{server.url}/{rel_url}" + (f"?{query}" if query else "")
        page.goto(url, wait_until="load", timeout=20000)

        ready_status = page.evaluate(
            """async (p) => {
              if (window.initCustomShot) await window.initCustomShot(p);
              if (window.SHOT_READY) await window.SHOT_READY;
              await document.fonts.ready;
              const imgs = [...document.querySelectorAll('img')];
              for (const img of imgs) {
                if (!img.complete || img.naturalWidth === 0) {
                  throw new Error('Image failed to load: ' + img.src);
                }
                await img.decode();
              }
              const cv = document.getElementById('stage') || document.querySelector('canvas');
              return {
                fonts: document.fonts.size,
                images: imgs.length,
                hasRenderFrame: typeof window.renderFrame === 'function',
                hasFullCanvas: Boolean(cv && cv.width === p.width && cv.height === p.height)
              };
            }""",
            {"fps": fps, "width": width, "height": height, "duration_frames": duration_frames, "seed": shot.get("seed", 0), **params},
        )
        if bad_responses or failed_reqs or page_errors:
            raise RuntimeError(
                f"custom_html preload failed for {shot['shot_id']}: "
                f"bad_responses={bad_responses}, failed_reqs={failed_reqs}, page_errors={page_errors}"
            )
        if not ready_status.get("hasRenderFrame"):
            raise RuntimeError(f"custom_html {html_path} must define window.renderFrame(frameIdx, totalFrames, params)")

        render_params = {"fps": fps, "width": width, "height": height, "seed": shot.get("seed", 0), **params}

        ffmpeg_cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "image2pipe", "-vcodec", "png", "-framerate", str(fps), "-i", "-",
            *intermediate_ffmpeg_args(codec, fps, width, height),
            str(out_path),
        ]
        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdin is not None
        try:
            for f_idx in range(duration_frames):
                res = page.evaluate(
                    """async ([i, tot, p]) => {
                      const out = await window.renderFrame(i, tot, p);
                      if (typeof out === 'string' && out.startsWith('data:image/png')) return out;
                      const cv = document.getElementById('stage') || document.querySelector('canvas');
                      if (cv) return cv.toDataURL('image/png');
                      return null;
                    }""",
                    [f_idx, duration_frames, render_params],
                )
                if res:
                    png_bytes = base64.b64decode(res.split(",", 1)[1])
                else:
                    png_bytes = page.screenshot(type="png")
                proc.stdin.write(png_bytes)
        finally:
            proc.stdin.close()

        stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg failed encoding custom_html shot {shot['shot_id']} (rc={rc}): {stderr}")
        if page_errors or bad_responses:
            raise RuntimeError(
                f"custom_html runtime errors for {shot['shot_id']}: page_errors={page_errors}, bad_responses={bad_responses}"
            )
        return {"preload": ready_status}
    finally:
        page.close()
