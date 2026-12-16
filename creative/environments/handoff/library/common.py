import base64, json, os, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
os.chdir(Path(__file__).resolve().parent)
out=Path('output')
new=[16,14,18,19,20,21,22,23,24]
names=[line.split('|')[2] for line in Path('../bulk/shots.txt').read_text().splitlines() if '|' in line and not line.startswith('#')]
layers=['far','mid','near']
def tag(i):return f'T{i:02}'
def read(f):return json.loads(Path(f).read_text())
def write(f,data):Path(f).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
def b64(data):return base64.b64encode(data).decode()
def page_for(p):
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-gpu'])
    page=browser.new_page()
    page.route('http**://**',lambda route:route.abort())
    page.on('pageerror',lambda err:print('JS error',err))
    return page
