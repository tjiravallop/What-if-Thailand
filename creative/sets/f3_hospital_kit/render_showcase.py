#!/usr/bin/env python3
"""Render 3-panel visual QA sheet for the Modular TRUE F3 Hospital 3D Kit."""
from __future__ import annotations

import functools
import http.server
import socketserver
import threading
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
OUT = HERE / "output"
OUT.mkdir(parents=True, exist_ok=True)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass


def main() -> int:
    t0 = time.time()
    httpd = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(REPO_ROOT)))
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{port}/creative/sets/f3_hospital_kit/showcase.html?w=540&h=960"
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
            page = browser.new_page(viewport={"width": 540, "height": 960})
            errs = []
            page.on("pageerror", lambda e: errs.append(str(e)))
            page.goto(url, wait_until="load", timeout=60000)
            page.wait_for_function("() => window.KIT_READY === true", timeout=60000)

            modes = ["waiting", "exam", "catalog"]
            imgs = []
            for m in modes:
                page.evaluate("(k) => window.showMode(k)", m)
                out_p = OUT / f"kit_{m}.png"
                page.screenshot(path=str(out_p))
                imgs.append(Image.open(out_p).convert("RGB"))
            browser.close()
            if errs:
                print("PAGE ERRORS:", errs)
                return 1

            strip = Image.new("RGB", (540 * 3 + 24, 960), (20, 42, 48))
            for i, im in enumerate(imgs):
                strip.paste(im, (i * 552, 0))
            sheet_p = OUT / "f3_hospital_kit_3up.png"
            strip.save(sheet_p)
            print(f"[OK] Rendered 3-panel kit showcase in {time.time()-t0:.1f}s -> {sheet_p}")
    finally:
        httpd.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
