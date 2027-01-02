#!/usr/bin/env python3
"""
Render 4 EP002 V4 Expressway Bottleneck & Commuter Van blocking shots (S14, S14_VAN, S20, S20_GROUND)
to 540x960 PNGs and build a crisp 4-across Contact Sheet for visual QA.
"""
import http.server
import socketserver
import threading
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = Path(__file__).resolve().parent / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SHOTS = ["S14", "S14_VAN", "S20", "S20_GROUND"]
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
    url = f"http://127.0.0.1:{port}/episodes/EP002/sets/expressway_van_s14_s20/scene.html?w={W}&h={H}&shot=S14"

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
            out_path = OUT_DIR / f"ep002_expy_{sid.lower()}.png"
            page.screenshot(path=str(out_path))
            shot_paths.append(out_path)

        browser.close()
    httpd.shutdown()

    gap = 14
    sheet = Image.new("RGB", (len(SHOTS) * W + (len(SHOTS) + 1) * gap, H + 2 * gap), (16, 32, 38))
    for idx, sp in enumerate(shot_paths):
        im = Image.open(sp)
        sheet.paste(im, (gap + idx * (W + gap), gap))

    sheet_path = OUT_DIR / "ep002_expressway_van_4shots_blocking.png"
    sheet.save(sheet_path)
    print(f"[OK] Rendered 4-shot Expressway Van blocking sheet in {time.time() - t0:.1f}s -> {sheet_path}")


if __name__ == "__main__":
    main()
