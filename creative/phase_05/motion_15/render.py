"""Local F3 acting study. Start a loopback-only static server for the canvas."""
import argparse
import base64
import os
import shutil
import subprocess
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import json
from playwright.sync_api import sync_playwright
from sound import mix

ROOT = Path(__file__).resolve().parent
FPS, FRAMES = 24, 360


def render(head_scale, frames, small, chase):
    chrome = os.environ.get('CHROME') or shutil.which('chromium')
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT.parent))
    with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(('127.0.0.1', 0), handler) as server, sync_playwright() as pw:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        audio = Path(tmp) / 'mix.wav'
        browser = pw.chromium.launch(executable_path=chrome, args=['--disable-gpu'])
        page = browser.new_page()
        page.goto(f'http://127.0.0.1:{server.server_port}/motion_15/motion.html')
        page.evaluate('ready()')
        page.evaluate('scale => { window.heroHeadScale = scale }', head_scale)

        page.add_script_tag(path=str(ROOT / "check.js"))
        if not frames:
            report = page.evaluate("checkMotion()")
            output = ROOT / 'output'
            output.mkdir(exist_ok=True)
            (output / 'checks.json').write_text(json.dumps(report, indent=2))
            if any(a['clips'] or a['drift'] > .01 or a['delta'] > .01 or a['floorError'] > .01 for a in report):
                raise RuntimeError('Motion check failed. Inspect output/checks.json')
            if os.environ.get("CHECK_ONLY"):
                browser.close()
                server.shutdown()
                return

        def capture(i):
            return base64.b64decode(page.evaluate('i => frame(i)', i))

        folder = ROOT / 'output'
        folder.mkdir(exist_ok=True)
        name = 'F3_Run_v2' if chase else 'F3_Motion_15_v2'
        if small:
            page.evaluate('cv.width=540;cv.height=960')
            name += '_Mobile'
        if frames:
            for i in frames:
                (folder / f'{name}_{i:03d}.jpg').write_bytes(capture(i))
            browser.close()
            server.shutdown()
            return
        mix(audio, page.evaluate('cues'))
        dest = folder / f'{name}.mp4'
        cmd = ['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(FPS),
               '-c:v','mjpeg','-i','pipe:0','-ss','10' if chase else '0','-i',str(audio),'-vf',
               'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p',
               '-c:v','libx264','-crf','17','-preset','veryfast','-color_range','tv',
               '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
               '-c:a','aac','-b:a','160k','-movflags','+faststart',str(dest)]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as enc:
            for i in range(240 if chase else 0, FRAMES):
                enc.stdin.write(capture(i))
                if i%60 == 59:
                    print(f"{i+1}/{FRAMES}", flush=True)
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError('Video encoding failed')
        browser.close()
        server.shutdown()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--head-scale', type=float, default=.93, help='V3 = 1.00, V3.1 = 0.93')
    parser.add_argument('--frames', nargs='+', type=int, help='Only draw selected frames (0–359) to output/')
    parser.add_argument('--small', action='store_true')
    parser.add_argument('--chase', action='store_true', help='Render only 10–15 s for run review')
    args = parser.parse_args()
    if not 0 < args.head_scale <= 2:
        parser.error('Expected 0 < head scale <= 2')
    if args.frames and any(i not in range(FRAMES) for i in args.frames):
        parser.error('Frame out of range (0–359)')
    render(args.head_scale, args.frames, args.small, args.chase)
