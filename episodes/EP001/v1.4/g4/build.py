"""Compile stills in a single writer. Run from any directory after F3 build."""
import base64,csv,json,os,shutil,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
R=D.parents[3]
H=R/'creative/environments/handoff'
F=R/'creative/pose_rig/output'
C=D/'.cache'
C.mkdir(exist_ok=True)
def data(p):
    return 'data:image/'+('svg+xml' if p.suffix=='.svg' else p.suffix[1:])+';base64,'+base64.b64encode(p.read_bytes()).decode()
def page():
    p=b.new_page()
    p.on('pageerror',lambda e:print(e))
    p.set_content('<style>@font-face{font-family:F3;src:url('+data(R/'creative/phase_05/f3_v3/art/Thai.ttf')+');font-weight:100 900}</style>')
    p.evaluate("document.fonts.load('700 50px F3')")
    p.add_script_tag(path=str(F/'f3-rig.js'))
    return p
def plates():
    for name,nums,files in [('pilots',[15,17],['draw','train','rear','player','still']),('library',[18],['../pilots/draw','paint','river','station','render'])]:
        p=page()
        p.add_script_tag(content='const CONFIG='+(H/'pilots/motion.json').read_text())
        for f in files:
            src=(H/name/(f+'.js')).read_text()
            if f=='player':src=src.split('// Static pan')[0]
            p.add_script_tag(content=src)
        for i in nums:
            for k in ['far','mid','near']:
                dest=C/f'T{i}-{k}.png'
                if not dest.exists():
                    v=p.evaluate('a=>still(...a)' if i!=18 else 'paint',[nums.index(i) if i!=18 else i,k])
                    dest.write_bytes(base64.b64decode(v))
        p.close()
def source(id,k):
    if id in ['T15','T17','T18']:return C/f'{id}-{k}.png'
    a=H/'b01/revision3/r2'/id/(k+'.png')
    return a if a.exists() else H/'b01/work'/id/(k+'.png')
rows=list(csv.DictReader((D.parent/'EP001_shot_plan_v1.4.csv').open(encoding='utf-8-sig')))
timing=json.loads((D.parent/'boards/timing.json').read_text())
def generate(nums):
    p=page()
    for f in [F/'f3-wardrobe.js',D/'p0/stage.js',D/'art.js']:
        p.add_script_tag(path=str(f))
    p.evaluate('Promise.all([F3Rig.ready,F3Wardrobe.ready])')
    loaded=set()
    props=H/'props_library'
    for name,path in {'car1':'T19_HighAngle_Front/t19_front_hatchback_white.png','car2':'T19_HighAngle_Front/t19_front_sedan_maroon.png','car3':'T19_HighAngle_Front/t19_front_taxi_pink.png','ambulance':'T19_HighAngle_Front/t19_front_ambulance_rescue.png','bin':'Thai_Props_BTS/bts_trash_bin.png'}.items():
        p.evaluate('loadImage',[name,data(props/path)])
    for name in ['record','guides','focus']:
        p.evaluate('loadImage',['ui_'+name,data(D/'camera-ui'/f'{name}.svg')])
    for i in nums:
        r=rows[i-1];key=r['shot_id'][-9:]
        if i in [15,16,17]:continue
        bg=r['bg_plan'].split('-D')[0]
        if i==12:bg='T09'
        if bg in ['T09','T15','T17','T18','T10','T12'] and bg not in loaded:
            for k in ['far','mid','near']+(['traffic_mixed'] if bg=='T12' else []):
                p.evaluate('loadImage',[bg+k,data(source(bg,k))])
            loaded.add(bg)
        if i==33:p.evaluate('loadImage',['pov',data(D/'p0/FAH-POV.jpg')])
        info=p.evaluate('drawShot',[i,bg])
        dest=D/'shots'/key
        dest.mkdir(exist_ok=True,parents=True)
        for part in info['layers']:
            img=p.evaluate('pack',part['id'])
            for k in ['x','y','w','h']:part[k]=img[k]
            part['file']=part['id']+('.png' if part['id'].startswith('vehicle_') else '.webp')
            (dest/part['file']).write_bytes(base64.b64decode(img['data']))
        p.evaluate('flush')
        (dest/'stack.json').write_text(json.dumps(dict(id='EP001-G4-'+key,start=timing[i-1]['start'],endExclusive=timing[i-1]['end'],fps=24,canvas=[1080,1920],**info),indent=2)+'\n')
        print(key,len(info['layers']),flush=True)
    p.close()
if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(headless=True,args=['--disable-gpu'],executable_path=os.getenv('CHROME') or shutil.which('chromium'))
        plates()
        if '--plates' not in sys.argv:generate(list(map(int,sys.argv[1:])) or range(1,39))
        b.close()
