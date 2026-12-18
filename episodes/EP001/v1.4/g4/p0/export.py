"""Export frozen P0 poses, without changing F3."""
import base64, json, os, shutil, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
D = Path(__file__).resolve().parent
root = D.parents[4]
rig = root / 'creative/pose_rig/output'
bg = root / 'creative/environments/handoff/b01/work/T09'
cuts = json.loads((D.parents[1]/'boards/timing.json').read_text())[14:17]
assert [(r['start'],r['end']) for r in cuts] == [(1224,1320),(1320,1371),(1371,1464)]
test = '--proof' in sys.argv
out = D/'proof' if test else D
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, args=['--disable-gpu'], executable_path=os.getenv('CHROME') or shutil.which('chromium'))
    page = browser.new_page()
    for f in [rig/'f3-rig.js',rig/'f3-wardrobe.js',D/'stage.js']:
        page.add_script_tag(path=str(f))
    page.evaluate('loadT09', ['data:image/png;base64,'+base64.b64encode((bg/(i+'.png')).read_bytes()).decode() for i in ('far','mid','near')])
    for i,row in enumerate(cuts):
        key = row['shot'][-9:]
        info = page.evaluate('compose',i)
        def save(name,what):
            data=page.evaluate('encode',what)
            (out/name).write_bytes(base64.b64decode(data))
        save(key+'.jpg', 'small' if test else 'full')
        if test:
            if i==1: save("POV.jpg","povSmall")
            continue
        (out/key).mkdir(exist_ok=True)
        for name in info['layers']:
            save(key+'/'+name+'.png',name)
        (out/key/'stack.json').write_text(json.dumps(dict(id='EP001-P0-'+key,start=row['start'],endExclusive=row['end'],fps=24,canvas=[1080,1920],**info),indent=2)+'\n')
        if i==1:
            save('FAH-POV.jpg','pov')
            save('FAH-POV-shoulder.png','phoneShoulder')
    browser.close()
