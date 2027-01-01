#!/usr/bin/env python3
"""Render EP002 Hospital H01 TRUE F3 3D Demo (4-angle sheet + 5s 24fps MP4)."""
from __future__ import annotations

import functools
import http.server
import socketserver
import subprocess as sp
import threading
import time
from pathlib import Path

from PIL import Image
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


def main() -> int:
    t0 = time.time()
    httpd, port = start_server()
    url = f"http://127.0.0.1:{port}/creative/ep002_h01_f3_3d/index.html?w=540&h=960"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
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
            errs = []
            page.on("pageerror", lambda e: errs.append(str(e)))
            page.goto(url, wait_until="load", timeout=60000)
            page.wait_for_function("() => window.DEMO_READY === true", timeout=60000)

            # 1) Capture 4 EP002 camera presets from the exact same 3D F3 set
            shots = ["S23", "S25", "S27", "S45"]
            paths = []
            for s in shots:
                page.evaluate("(c) => window.renderPreset(c)", s)
                sp_out = OUT / f"h01_{s}.png"
                page.screenshot(path=str(sp_out))
                paths.append(sp_out)

            grid = Image.new("RGB", (540 * 2 + 12, 960 * 2 + 12), (24, 46, 52))
            for im_p, (gx, gy) in zip(paths, [(0, 0), (552, 0), (0, 972), (552, 972)]):
                grid.paste(Image.open(im_p).convert("RGB"), (gx, gy))
            grid.save(OUT / "h01_f3_4angles_sheet.png")

            # 2) Render 120-frame (5.0s @ 24fps) showcase MP4
            mp4 = OUT / "ep002_h01_f3_3d_540p.mp4"
            ff = sp.Popen(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-f", "image2pipe", "-vcodec", "png", "-framerate", "24", "-i", "-",
                    "-c:v", "libx264", "-preset", "fast", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                    str(mp4),
                ],
                stdin=sp.PIPE,
            )
            rt0 = time.time()
            for f in range(120):
                page.evaluate("(n) => window.seekTo(n)", f)
                ff.stdin.write(page.screenshot(type="png"))
            ff.stdin.close()
            if ff.wait() != 0:
                raise RuntimeError("ffmpeg failed")
            rsec = time.time() - rt0
            browser.close()
            if errs:
                print("PAGE ERRORS:", errs)
                return 1
            print(f"[OK] 4-angle sheet: {OUT / 'h01_f3_4angles_sheet.png'}")
            print(f"[OK] 5s MP4 ({120/rsec:.2f} fps): {mp4} ({mp4.stat().st_size/1024:.1f} KB) | total={time.time()-t0:.1f}s")
    finally:
        httpd.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
