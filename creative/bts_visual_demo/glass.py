"""Inspect a stationary P9 behind the closed doors from both sides."""
import base64
import json
import os
from pathlib import Path
import shutil
import sys

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / '.agents/skills/wit-production/scripts'))
import stage_25d as stage
from validate_stage_25d import validate_episode

ep = json.loads((HERE / 'episode.json').read_text())
validate_episode(ep)
with sync_playwright() as pw:
    browser = pw.chromium.launch(args=stage.FLAGS, executable_path=os.getenv('CHROME') or shutil.which('chromium'))
    page = browser.new_page()
    page.route('**/*', lambda route: route.abort())
    for lib in (stage.THREE, *stage.PLANNERS):
        page.add_script_tag(path=str(lib))
    for name in ('rig', 'wardrobe', 'scenes'):
        page.add_script_tag(path=str(ROOT / f'creative/pose_rig/output/f3-{name}.js'))
    # Independent probes only. Never write a camera key into the pilot.
    from copy import deepcopy
    from PIL import Image
    import io
    sheet = Image.new('RGB',(1080,960))
    for i,(eye,x,yaw) in enumerate([(-1.08,2.35,270),(4.1,.48,90)]):
        q = deepcopy(ep['shots'][0])
        q['actors'] = [q['actors'][0]]
        q['actors'][0].update(at=[x,0,.35], yaw=yaw)
        q['frames'] = 2
        q['stage']['camera'] = [dict(f=f,eye=[eye,1.47,.35],target=[x,1.31,.35],fovY=43) for f in [0,1]]
        validate_episode(dict(ep,shots=[q]))
        stage.load_bts(page, q)
        page.evaluate(stage.SCRIPT.read_text(),dict(shot=q,series=ep['series'],width=540))
        result = page.evaluate('frameAt(0)')
        sheet.paste(Image.open(io.BytesIO(base64.b64decode(result['png']))),(540*i,0))
        page.evaluate("window.dispatchEvent(new Event('pagehide'))")
    sheet.save(HERE/'glass.jpg',quality=95)
    browser.close()
