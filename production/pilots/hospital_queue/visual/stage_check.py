"""Render only the HQ02 test insert with per-frame limb QA."""
import argparse
import base64
import json
from pathlib import Path
import os
import shutil
import sys
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
root = here.parents[3]
sys.path.insert(0, str(root/'.agents/skills/wit-production/scripts'))
import stage_25d as stage

parser = argparse.ArgumentParser()
parser.add_argument('bundle', type=Path)
parser.add_argument('out', type=Path)
args = parser.parse_args()
args.out.mkdir(exist_ok=True, parents=True)
ep = json.loads((args.bundle/'HQ02/episode.json').read_text())
shot, = ep['shots']
assert shot['id']=='HQ02' and shot['frames']==72
with sync_playwright() as pw:
    browser = pw.chromium.launch(args=stage.FLAGS, executable_path=os.getenv('CHROME') or shutil.which('chromium'))
    page = browser.new_page()
    page.route('**/*',lambda r:r.abort())
    for path in (stage.THREE,*stage.PLANNERS,here/'checks.js'):
        page.add_script_tag(path=str(path))
    for name in ('rig','wardrobe','scenes'):
        page.add_script_tag(path=str(root/f'creative/pose_rig/output/f3-{name}.js'))
    page.evaluate(stage.SCRIPT.read_text(),dict(shot=shot,series=ep['series'],width=540))
    page.evaluate("""()=>{
      const original=inspectStage
      let tested=false
      window.inspectStage=q=>{
        original(q)
        if(!tested){
          reject(()=>original({...q,x:2.69}),'wall')
          reject(()=>original({...q,x:-2.43,z:-1}),'seats')
          reject(()=>original({...q,head:{...q.head,x0:-1}}),'head')
          tested=true
        }
      }
      window.checked=()=>tested
    }""")
    for f in range(72):
        png = page.evaluate('f=>frameAt(f).png',f)
        (args.out/f'HQ02-{72+f:03}.png').write_bytes(base64.b64decode(png))
    assert page.evaluate('checked()')
    browser.close()
print('HQ02 72 frames, 3 negative checks PASS')
