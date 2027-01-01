#!/usr/bin/env python3
"""Offline renderer for creative/cutaway_ibl_demo (Playwright + FFmpeg + Pillow).

Produces:
  - output/ab_ibl_compare.png      (Side-by-side NO_IBL vs ACES+PMREM IBL at F060)
  - output/contact_sheet_4up.png   (4 keyframes: F000, F040, F072, F110 with IBL + Rig F)
  - output/room404_cutaway_ibl_rigf_540p.mp4 (5.0s @ 24fps, 120 frames, H.264)
"""
from __future__ import annotations

import functools
import os
import shutil
import http.server
import socketserver
import subprocess as sp
import threading
import time
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
OUT = HERE / "output"
OUT.mkdir(parents=True, exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


def start_server():
    handler = functools.partial(QuietHandler, directory=str(REPO_ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def capture_still(page, url: str, frame: int, out_path: Path) -> dict:
    page.goto(url, wait_until="load", timeout=60000)
    page.wait_for_function("() => window.DEMO_READY === true", timeout=60000)
    info = page.evaluate("(f) => window.seekTo(f)", frame)
    page.screenshot(path=str(out_path))
    return info


def main() -> int:
    t0 = time.time()
    httpd, port = start_server()
    base = f"http://127.0.0.1:{port}/creative/cutaway_ibl_demo/index.html"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                executable_path=os.getenv("CHROME") or shutil.which("chromium"),
                args=[
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--enable-webgl",
                    "--ignore-gpu-blocklist",
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-unsafe-swiftshader",
                ],
            )
            ctx = browser.new_context(viewport={"width": 540, "height": 960})
            page = ctx.new_page()
            console_errors = []
            page.on("pageerror", lambda e: console_errors.append(str(e)))

            # 1) A/B Comparison at F060 (NO_IBL vs ACES + PMREM IBL)
            p_no = OUT / "frame_060_no_ibl.png"
            p_yes = OUT / "frame_060_ibl.png"
            info_no = capture_still(page, f"{base}?ibl=0&pair=02/02A&w=540&h=960", 60, p_no)
            info_yes = capture_still(page, f"{base}?ibl=1&pair=02/02A&w=540&h=960", 60, p_yes)
            print("A/B info:", info_yes)

            im_no = Image.open(p_no).convert("RGB")
            im_yes = Image.open(p_yes).convert("RGB")
            ab = Image.new("RGB", (540 * 2 + 12, 960), (14, 22, 34))
            ab.paste(im_no, (0, 0))
            ab.paste(im_yes, (552, 0))
            ab.save(OUT / "ab_ibl_compare.png")

            # 2) Render 120 frames (5.0s @ 24fps) directly piped to FFmpeg + save 4 keyframes
            key_frames = {0, 40, 72, 110}
            saved_keys = {}
            mp4_path = OUT / "room404_cutaway_ibl_rigf_540p.mp4"
            ff = sp.Popen(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-f", "image2pipe", "-vcodec", "png", "-framerate", "24", "-i", "-",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    str(mp4_path),
                ],
                stdin=sp.PIPE,
            )
            render_t0 = time.time()
            for f in range(120):
                page.evaluate("(n) => window.seekTo(n)", f)
                png_bytes = page.screenshot(type="png")
                ff.stdin.write(png_bytes)
                if f in key_frames:
                    kp = OUT / f"key_f{f:03d}.png"
                    kp.write_bytes(png_bytes)
                    saved_keys[f] = kp
            ff.stdin.close()
            rc = ff.wait()
            render_sec = time.time() - render_t0
            if rc != 0:
                raise RuntimeError(f"FFmpeg failed with rc={rc}")

            # 3) Build 4-up contact sheet
            grid = Image.new("RGB", (540 * 2 + 12, 960 * 2 + 12), (10, 16, 26))
            order = [0, 40, 72, 110]
            coords = [(0, 0), (552, 0), (0, 972), (552, 972)]
            for f, (gx, gy) in zip(order, coords):
                grid.paste(Image.open(saved_keys[f]).convert("RGB"), (gx, gy))
            grid.thumbnail((1092, 1932), Image.Resampling.LANCZOS)
            grid.save(OUT / "contact_sheet_4up.png")

            browser.close()
            if console_errors:
                print("PAGE ERRORS:", console_errors)
                return 1
            print(f"[OK] Rendered 120 frames in {render_sec:.2f}s ({120/render_sec:.2f} fps) | total={time.time()-t0:.2f}s")
            print(f"[OK] Video: {mp4_path} ({mp4_path.stat().st_size/1024:.1f} KB)")
            print(f"[OK] A/B  : {OUT / 'ab_ibl_compare.png'}")
            print(f"[OK] Grid : {OUT / 'contact_sheet_4up.png'}")
    finally:
        httpd.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
