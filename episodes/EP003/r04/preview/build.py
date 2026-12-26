"""EP003 R04/R05 • G1 visual preview only. Run with Python 3.12 and Playwright."""
import argparse
import base64
import csv
import functools
import http.server
import os
import json
import shutil
import threading
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from playwright.sync_api import sync_playwright

here = Path(__file__).resolve().parent
root = here.parents[3]
parser = argparse.ArgumentParser()
parser.add_argument('out',type=Path)
parser.add_argument('--r05',action='store_true',help='Revised action and staging over the G1 R04 story')
args = parser.parse_args()
out = args.out.resolve()
out.mkdir(parents=True,exist_ok=True)
name = 'EP003-R05' if args.r05 else 'EP003-R04'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

def save(path, data):
    path.write_bytes(base64.b64decode(data.split(',')[1]))

with (here.parent/'script.psv').open() as f:
    cues = list(csv.DictReader(f,delimiter='|'))
assert len(cues)==40
starts=[0]+[int(r['end']) for r in cues[:-1]]
assert starts[-1]==3528
for i,(s,r) in enumerate(zip(starts,cues)):
    r.update(cue=f'Q{i+1:02}',tc=f'{s//1440:02}:{s//24%60:02}+{s%24:02}')
with (here.parents[2]/'S01-story/r02/cast.csv').open(encoding='utf-8-sig') as f:
    cast={r['actor']:r['pair'] for r in csv.DictReader(f) if r['episode']=='EP003'}
cast['LINE']='13/13A'
assert cast['G03']=='W16/T16' and len(cast)==9

def build(tab):
    tab.evaluate('F3Wardrobe.ready')
    tab.add_script_tag(content=(here/'frame.js').read_text())
    tab.evaluate('([pairs,cues])=>setup(pairs,cues)',[cast,cues])
    if args.r05:
        tab.add_script_tag(content=(here/'g03.js').read_text())
        tab.add_script_tag(content=(here/'r05.js').read_text())
    export(tab)

def run():
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=root))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.getenv('CHROME') or shutil.which('chromium'),args=['--disable-gpu'])
            tab=browser.new_context().new_page()
            errors=[]
            tab.on('pageerror',lambda e:errors.append(str(e)))
            tab.goto(f'http://127.0.0.1:{srv.server_port}/episodes/EP002/motion/ep002_stage.html')
            build(tab)
            assert not errors,errors
            browser.close()
    finally:
        srv.shutdown()
        srv.server_close()

def export(tab):
    tab.evaluate('render05()' if args.r05 else 'render()')
    if args.r05:
        save(out/(name+'-G03.jpg'),tab.evaluate('wardrobeBoard()'))
        log=tab.evaluate('motionLog')
        infected=[m for m in log if m['actor']=='G03' and m['cue']!='Q04']
        assert {m['cue'] for m in infected}=={f'Q{i:02}' for i in (1,9,10,12,13,14,15,22,23,26,31)}
        assert all(m['pair']==cast[m['actor']] for m in log)
        assert all(m['master'].startswith('z') for m in infected)
        assert all(m['master']=='runPanic' and m['view']==180 for m in log if m['cue']=='Q33')
        (out/(name+'-motion.json')).write_text(json.dumps(log,ensure_ascii=False,indent=2)+'\n')
        print('G03',[(m['cue'],m['master']) for m in infected])
    contact=out/(name+'-contact.jpg')
    save(contact,tab.evaluate('sheet(Array.from({length:40},(_,j)=>j+1),8,360,"ครบ 40 คิว   /   02:29")'))
    choice=[1,2,3,9,12,14,18,23,29,30,31,34] if args.r05 else [1,3,9,11,15,18,23,28,29,31,34,38]
    save(out/(name+'-select.jpg'),tab.evaluate('numbers=>sheet(numbers,4,324,"12 จังหวะหลัก")',choice))
    frames=[]
    for i in range(40):
        frames.append(tab.evaluate("i=>thumbs[i].toDataURL('image/jpeg',.96)",i))
    with ZipFile(out/(name+'-frames.zip'),'w',ZIP_DEFLATED) as z:
        for cue,frame in zip(cues,frames):
            z.writestr(cue['cue']+'.jpg',base64.b64decode(frame.split(',')[1]))
    pages=[]
    for i,title in enumerate(['หน้ารั้วโรงงาน','เครื่องหยุด • โทรศัพท์ดัง','กล่องคาช่อง','อีกฝั่งของประตู']):
        data=tab.evaluate("([n,label])=>sheet(Array.from({length:10},(_,j)=>j+n),5,450,label)",[1+i*10,f'0{i+1}    /    '+title])
        save(out/f'{name}-sheet-{i+1}.jpg',data)
        pages.append(data)
    gallery=tab.context.new_page()
    gallery.set_content('<style>@page{size:1592px 1415px;margin:0}body{margin:0}img{display:block;width:1592px;height:1415px;break-after:page}img:last-child{break-after:auto}</style>'+''.join('<img src="'+p+'">' for p in pages))
    gallery.pdf(path=str(out/(name+'-contact.pdf')),prefer_css_page_size=True,print_background=True)
    gallery.close()

run()
