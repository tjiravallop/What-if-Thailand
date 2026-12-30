import base64,json,sys,subprocess as sp,os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
root=Path(os.environ.get('WORK',here.parents[4]))
src=root/'input'
rig=root/'scratch/f/creative/pose_rig'
out=root/'output'
out.mkdir(exist_ok=True)
replay=out/'0098.jpg'
motion=src/'episodes/EP001/onescene_v1/production/motion'
art=src/'episodes/EP001/art_production'
bg=src/'creative/environments/handoff'
images={str(i):bg/f'T{i}/far.png' for i in range(14,26)}
for key,name in dict(cart='thai_grill_skewer_cart',taxi='t19_side_taxi_green_yellow',pink='t19_side_taxi_pink',bus='t19_side_bus_bmta_cream_red',bike='t19_side_scooter_red',gate='bts_fare_gate_unit').items():
 images[key]=next(bg.rglob(name+'.png'))
images.update({p.stem:p for p in art.rglob('*.png') if not 'contact_sheet' in str(p)})
if replay.exists(): images["replay"]=replay
plan=json.loads((motion/'motion-manifest.json').read_text())
shots=plan['shots']
reuse=[14,19,20,21,45,46,47,48,49]
def render():
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-gpu'])
  p=b.new_page()
  from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
  import threading
  class Files(SimpleHTTPRequestHandler):
   def log_message(self,*a):pass
   def translate_path(self,path):return assets.get(path,'/dev/null')
   def guess_type(self,path):return 'application/javascript' if str(path).endswith('.mjs') else super().guess_type(str(path))
  srv=ThreadingHTTPServer(('127.0.0.1',0),Files);assets={}
  threading.Thread(target=srv.serve_forever,daemon=True).start()
  p.on('pageerror',lambda e:print(e,flush=True))
  def url(v):
   name='/'+str(len(assets))+v.suffix;assets[name]=str(v);return 'http://127.0.0.1:'+str(srv.server_port)+name
  p.goto(url(here/'stage.html'))
  for js in [rig/'output/f3-rig.js',rig/'output/f3-wardrobe.js',here.parents[3]/'.agents/skills/wit-production/scripts/angle.js',rig/'p9/hands/hands.js',rig/'p9/motion/motion.js',here/'film.js']:
   p.add_script_tag(url=url(js))
  p.evaluate('async ([imgs,path,plan])=>{window.sample=(await import(path)).prepare(plan).sample;await init(imgs)}',[{k:url(v) for k,v in images.items()},url(motion/'onescene.mjs'),plan])
  if sys.argv[1]=='test':
   for f in map(int,sys.argv[2:]):
    (out/f'f{f}.jpg').write_bytes(base64.b64decode(p.evaluate('f=>frame(f)',f)))
   return
  for n in map(int,sys.argv[1:]):
   if n in reuse: continue
   s=shots[n-1]
   print(n,flush=True)
   for j in range(s['start'],s['end'],6):
    a=p.evaluate('([i,m])=>Array.from({length:m},(_,k)=>frame(i+k))',[j,min(6,s['end']-j)])
    for k,x in enumerate(a):(out/f'{j+k:04}.jpg').write_bytes(base64.b64decode(x))
  b.close()
if __name__=='__main__':render()
