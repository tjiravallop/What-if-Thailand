"""Check handoff integrity and the offline review without starting an HTTP server."""
from build import D,R,timing,csv,json,os,shutil,sync_playwright
import hashlib,subprocess
from urllib.parse import urlsplit
from PIL import Image
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return json.loads(f.read_text())
def read_csv(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
shots=read(D/'index.json')
rights=read_csv(D/'rights.csv')
layers=read_csv(D/'layers.csv')
credits=read(D/'sources.json')['refs']
assert len(shots)==len(rights)==len(timing)==38
assert len({s['sha256'] for s in shots})==38
assert len({p['path'] for p in layers})==sum(s['layers'] for s in shots)==len(layers)
assert len([s for s in shots if s['p0']])==3
pairs={p['outfit']+'/'+p['head'] for p in read_csv(R/'creative/pose_rig/p5_pairs.csv') if p['technical_status']=='rendered'}
roles={}
for s,t,r in zip(shots,timing,rights):
    stack=read(D/s['stack'])
    assert r['asset']==s['id']==stack['id']
    assert s['key']==r['shot']==t['shot'][-9:]
    assert s['start']==stack['start']==t['start'] and s['endExclusive']==stack['endExclusive']==t['end']
    assert digest(D/s['preview'])==s['sha256']
    assert set(r['reference'].split())<=credits.keys() and 'RIGHTS_PENDING' in r['release']
    assert stack['fps']==24 and stack['canvas']==[1080,1920]
    assert len(stack['actors'])<=21
    for k,m in stack['actors'].items():
        assert m['pair'] in pairs,(s['key'],k,m['pair'])
        if k in ['TON','G01','G02','G03','Z01','FAH','DAN','YUM','JIM','ST01','ST02']:
            assert roles.setdefault(k,m['pair'])==m['pair']
        if k=='Z01':assert 'run' not in m.get('pose','').lower()
        assert m['scale']>0
    assert [p['asset'] for p in layers if p['shot']==s['key']]==[s['id']+'-'+(j if s['p0'] else j['id']) for j in stack['layers']]
assert len(roles)==11
for p in layers:
    f=D/p['path']
    assert f.is_file() and digest(f)==p['sha256']
    with Image.open(f) as im:
        assert im.size==(int(p['width']),int(p['height'])) and im.getbbox(),p['path']
for k,need in {'SC04_SH02':['door_L','door_R'],'SC07_SH03':['closed_0','closed_1'],'SC09_SH03':['door_L','door_R','platform_gate_L','platform_gate_R','Z01_back','YUM','DAN'],'SC10_SH01':['ST02_radio'],'SC10_SH02':['G01_left_forearm_wrap','G02_wrap_hand','G03_wrap_upper'],'SC10_SH03':['G01_phone','G01_wrap_forearm'],'SC11_SH01':['POV_reaction'],'SC12_SH01':['G01_phone','G01_wrap_forearm'],'SC12_SH02':['G01_wrap_forearm']}.items():
    assert set(need)<={x['id'] for x in read(D/'shots'/k/'stack.json')['layers']},k
subprocess.run(['git','diff','--exit-code','ef769ce','--',str(D/'p0')],cwd=R,check=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(headless=True,args=['--disable-gpu'],executable_path=os.getenv('CHROME') or shutil.which('chromium'))
    page=b.new_page(viewport={'width':390,'height':844})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    def serve(route):
        f=(D/urlsplit(route.request.url).path.lstrip('/')).resolve()
        assert f.is_relative_to(D) and f.is_file()
        route.fulfill(path=str(f))
    page.route('http://localhost/**',serve)
    page.goto('http://localhost/review.html')
    assert page.locator('#grid button').count()==38
    page.locator('#scenes button').nth(9).click()
    assert page.locator('#grid button').count()==4
    page.locator('#grid button').nth(2).click()
    page.wait_for_function("Array.from(document.querySelectorAll('#view img')).every(x=>x.naturalWidth>0)")
    page.locator('#list input').first.uncheck()
    assert page.locator('#view img').first.is_hidden()
    page.keyboard.press('ArrowRight')
    assert 'SC09_SH04' in page.locator('#shot').inner_text()
    page.keyboard.press('Escape')
    assert not errors,errors
    b.close()
print('PASS',len(shots),'shots',len(layers),'layers',len(roles),'principal roles, G3 0..3479, rights rows, preserved P0 and phone review UI')
