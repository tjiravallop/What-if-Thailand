"""Render selected global frames as uncaptioned, silent plates for review."""
import argparse, base64, csv, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
root=here.parents[3]
parser=argparse.ArgumentParser()
parser.add_argument('out',type=Path)
parser.add_argument('frames',nargs='*',type=int)
parser.add_argument('--width',type=int,choices=[540,1080],default=540)
parser.add_argument('--audit',action='store_true')
parser.add_argument('--all-f3',action='store_true')
args=parser.parse_args()
args.out.mkdir(parents=True,exist_ok=True)
with (here.parent/'board.csv').open() as file:
    cast={s['id']:s['cast'].split() for s in csv.DictReader(file) if s['route']=='F3'}
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-gpu'])
    page=browser.new_page()
    page.set_content('<img src="data:image/png;base64,'+base64.b64encode((root/'creative/environments/handoff/T37/far.png').read_bytes()).decode()+'">')
    page.evaluate('''async w=>{window.bg=document.images[0]; await bg.decode()
    window.canvas=document.createElement('canvas'); canvas.width=w; canvas.height=w*16/9}''',args.width)
    for js in ['creative/pose_rig/output/f3-rig.js','creative/pose_rig/output/f3-wardrobe.js','.agents/skills/wit-production/scripts/angle.js']:
        url='https://local.invalid/'+js
        page.route(url,lambda route:route.fulfill(path=str(root/js),content_type='application/javascript'))
        page.add_script_tag(url=url)
    page.evaluate('async data=>{window.cast=data; await F3Wardrobe.ready}',cast)
    page.add_script_tag(path=str(here/'visual.js'))
    if args.audit:
        page.add_script_tag(path=str(here/'checks.js'))
        print(page.evaluate("auditF3()"),flush=True)
    frames = [*range(72),*range(144,576)] if args.all_f3 else args.frames
    for f in frames or [0,44,71,144,179,187,188,209,239,240,299,300,344,383,384,430,483,503,504,530,531,549,570,575]:
        shot,data=page.evaluate('f=>[paint(f),canvas.toDataURL()]',f)
        (args.out/f'{shot}-{f:03}.png').write_bytes(base64.b64decode(data.split(',')[1]))
    browser.close()
