#!/usr/bin/env python3
"""Render 8-shot Anchor Blocking Contact Sheet (4x2) for EP002 V4 Taxi A/B & Sukhumvit Asok."""
import functools
import http.server
import socketserver
import threading
import time
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[4]
OUT_DIR = Path(__file__).resolve().parent / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SHOTS = ["S01", "S03", "S05", "S10", "S22", "S31", "S34", "S38"]


def main():
    t0 = time.time()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    errors = []
    shots_imgs = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-webgl",
                    "--ignore-gpu-blocklist",
                ],
            )
            page = browser.new_page(viewport={"width": 540, "height": 960}, device_scale_factor=1)
            page.on("pageerror", lambda err: errors.append(f"PAGEERROR: {err}"))
            page.on("console", lambda m: errors.append(f"CONSOLE {m.type}: {m.text}") if m.type == "error" else None)

            page.goto(f"http://127.0.0.1:{port}/episodes/EP002/sets/taxi_asok_s01_s38/scene.html?w=540&h=960&shot=S01", wait_until="domcontentloaded")
            page.wait_for_function("window.BLOCKING_READY === true", timeout=30000)

            for sid in SHOTS:
                page.evaluate("(id) => window.showShot(id)", sid)
                page.wait_for_timeout(120)
                shot_path = OUT_DIR / f"ep002_taxi_{sid.lower()}.png"
                page.screenshot(path=str(shot_path))
                shots_imgs.append(Image.open(shot_path))

            browser.close()
    finally:
        httpd.shutdown()

    if errors:
        print("[WARN] Browser errors:")
        for e in errors:
            print("  ", e)

    tw, th = 405, 720
    pad = 12
    sheet = Image.new("RGB", (tw * 4 + pad * 5, th * 2 + pad * 3), (16, 32, 38))
    for i, img in enumerate(shots_imgs):
        col, row = i % 4, i // 4
        tile = img.resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(tile, (pad + col * (tw + pad), pad + row * (th + pad)))

    sheet_path = OUT_DIR / "ep002_taxi_8shots_blocking.png"
    sheet.save(sheet_path)
    print(f"[OK] Rendered 8-shot Taxi & Asok blocking sheet in {time.time() - t0:.1f}s -> {sheet_path}")


if __name__ == "__main__":
    main()
