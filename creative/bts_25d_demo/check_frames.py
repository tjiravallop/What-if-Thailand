"""Preflight the whole shot, then inspect only selected frames offline."""
import base64
import json
import os
from pathlib import Path
import shutil
import sys
import time

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / '.agents/skills/wit-production/scripts'))
import stage_25d as stage
from validate_stage_25d import validate_episode

ep = json.loads((HERE / 'episode.json').read_text())
validate_episode(ep)
out = HERE / 'output/check'
out.mkdir(exist_ok=True, parents=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(args=stage.FLAGS, executable_path=os.getenv('CHROME') or shutil.which('chromium'))
    page = browser.new_page()
    page.route('**/*', lambda route: route.abort())
    for lib in (stage.THREE, *stage.PLANNERS):
        page.add_script_tag(path=str(lib))
    stage.load_bts(page)
    for name in ('rig', 'wardrobe', 'scenes'):
        page.add_script_tag(path=str(ROOT / f'creative/pose_rig/output/f3-{name}.js'))
    for shot, frames in zip(ep['shots'], [(0, 70), (0, 5, 9, 12, 13, 14, 17, 49, 67, 71), (0, 16, 27, 47, 49, 89), (0, 50)]):
        page.evaluate(stage.SCRIPT.read_text(), dict(shot=shot, series=ep['series'], width=540))
        for f in frames:
            start = time.monotonic()
            result = page.evaluate('f=>frameAt(f)', f)
            name = f"{shot['id']}_{f:02}"
            (out / (name+'.png')).write_bytes(base64.b64decode(result['png']))
            print(name, page.evaluate('btsDrawCalls'), 'calls', round(time.monotonic()-start, 3), 's',flush=True)
        page.evaluate("window.dispatchEvent(new Event('pagehide'))")
    browser.close()
