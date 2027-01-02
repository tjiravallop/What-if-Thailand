#!/usr/bin/env python3
"""
Render 6 EP002 V4 Factory Gate & Night Shift anchor shots (S48–S53) to 540x960 PNGs
and build a 3x2 Contact Sheet for visual QA.
"""
import http.server
import os
import socketserver
import threading
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = Path(__file__).resolve().parent / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SHOTS = ["S48", "S49", "S50", "S51", "S52", "S53"]
W, H = 540, 960


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(REPO_ROOT), **kwargs)

    def log_message(self, fmt, *args):
        pass


def start_server():
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def main():
    t0 = time.time()
    httpd, port = start_server()
    url = f"http://127.0.0.1:{port}/episodes/EP002/sets/factory_gate_s48_s53/scene.html?w={W}&h={H}&shot=S48"

    shot_paths = []
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-unsafe-swiftshader",
                "--ignore-gpu-blocklist",
            ],
        )
        page = browser.new_page(viewport={"width": W, "height": H})
        page.on("pageerror", lambda err: print(f"[PAGEERROR] {err}"))
        page.goto(url, wait_until="networkidle")
        page.wait_for_function("window.BLOCKING_READY === true", timeout=30000)

        for sid in SHOTS:
            page.evaluate(f"window.showShot('{sid}')")
            page.wait_for_timeout(120)
            out_path = OUT_DIR / f"ep002_factory_{sid.lower()}.png"
            page.screenshot(path=str(out_path))
            shot_paths.append(out_path)

        # Also capture open-door verification diagnostic still!
        page.evaluate("window.showShot('TEST_DOORS_OPEN')")
        page.wait_for_timeout(120)
        page.screenshot(path=str(OUT_DIR / "ep002_factory_test_doors_open.png"))

        browser.close()
    httpd.shutdown()

    # Compose 3x2 Contact Sheet with clean dark industrial gutter
    cols, rows = 3, 2
    gap = 14
    sheet = Image.new("RGB", (cols * W + (cols + 1) * gap, rows * H + (rows + 1) * gap), (14, 30, 38))
    for idx, sp in enumerate(shot_paths):
        im = Image.open(sp)
        c, r = idx % cols, idx // cols
        sheet.paste(im, (gap + c * (W + gap), gap + r * (H + gap)))

    sheet_path = OUT_DIR / "ep002_factory_gate_6shots_blocking.png"
    sheet.save(sheet_path)
    print(f"[OK] Rendered 6-shot Factory Gate blocking sheet in {time.time() - t0:.1f}s -> {sheet_path}")


if __name__ == "__main__":
    main()
