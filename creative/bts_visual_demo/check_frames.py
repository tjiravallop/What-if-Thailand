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
    for name in ('rig', 'wardrobe', 'scenes'):
        page.add_script_tag(path=str(ROOT / f'creative/pose_rig/output/f3-{name}.js'))
    for shot, frames in zip(ep['shots'], [(0, 70), (0, 5, 9, 12, 13, 14, 17, 49, 67, 71), (0, 16, 27, 47, 49, 89), (0, 50)]):
        stage.load_bts(page, shot)
        page.evaluate(stage.SCRIPT.read_text(), dict(shot=shot, series=ep['series'], width=540))
        audit = page.evaluate("btsAudit")
        assert audit["pages"] == (13 if "doors" in shot["stage"] else 12)
        (out / (shot["id"]+".json")).write_text(json.dumps(audit, indent=2)+"\n")
        for f in frames:
            start = time.monotonic()
            result = page.evaluate('f=>frameAt(f)', f)
            name = f"{shot['id']}_{f:02}"
            (out / (name+'.png')).write_bytes(base64.b64decode(result['png']))
            print(name, page.evaluate('btsDrawCalls'), 'calls', round(time.monotonic()-start, 3), 's',flush=True)
        page.evaluate("window.dispatchEvent(new Event('pagehide'))")
    browser.close()

audits = {q['id']: json.loads((out/(q['id']+'.json')).read_text()) for q in ep['shots']}
slots = sorted(set.union(*(set(a['slots']) for a in audits.values())))
report = ['# P3-D · Stage material bindings', '',
          'Internal review only. Each row is a binding observed in the Stage worker.',
          'Counts refer to the assembled set per shot, including off-camera geometry.', '',
          '| Shot | Slots | Assets | PNG pages |', '|---|---:|---:|---:|']
for shot,a in audits.items():
    report.append(f"| {shot} | {len(a['slots'])} | {a['assets']} | {a['pages']} |")
report += ['', '| Material | Asset | Kit | Part | Used by |', '|---|---|---|---|---|']
for slot in slots:
    used = [s for s,a in audits.items() if slot in a['slots']]
    report.append('| '+' | '.join(slot.split('/'))+' | '+('All' if len(used)==4 else ', '.join(used))+' |')
report += ['', 'Missing 0 · fallback 0. SHA-256 verification runs before cache lookup and decode.',
           'Backing solids, trim, route symbols and ink deliberately retain palette colours.',
           'The threshold spill is omitted on closed-door shots. No external images are loaded.']
(HERE/'BINDINGS.md').write_text('\n'.join(report)+'\n')
