"""Render selected stills only. Usage: python stills.py 1 3 13 or python stills.py all."""
from pathlib import Path
import os,sys,json,base64,shutil,threading,time,traceback,subprocess
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
root=Path(os.environ.get('WORK',here.parents[4]))
src=root/'input'
rig=root/'scratch/f/creative/pose_rig'
skills=root/'scratch/f/.agents/skills'
lib=skills/'wit-production/scripts'
engine=skills/'wit-stage-onescene/engine'
art=src/'episodes/EP001/art_production'
mot=src/'episodes/EP001/onescene_v1/production/motion'
out=root/'previews'
out.mkdir(exist_ok=True)
plan=json.loads((mot/'motion-manifest.json').read_text())
rows=json.loads((here.parent/'production/EP001_V5_1.json').read_text())['shots']
frames=[17,43,103,160,193,249,319,391,458,509,570,631,691,742,801,858,896,967,1084,1127,1205,1257,1344,1447,1495,1552,1648,1683,1796,1824,1912,1981,2005,2072,2160,2252,2336,2417,2474,2601,2687,2732,2800,2873,2934,2972,3049,3168,3227]
locked={19,21,45,46,48,49}
assets={}
class Files(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def translate_path(self,path):return assets.get(path,'/dev/null')
 def guess_type(self,path):return 'application/javascript' if str(path).endswith('.mjs') else super().guess_type(str(path))
def url(v):
 name='/'+str(len(assets))+v.suffix
 assert v.is_file(),v
 assets[name]=str(v)
 return 'http://127.0.0.1:'+str(server.server_port)+name
def run(args):
 p.evaluate('(s)=>{window.board=Function("return (async()=>{"+s+";return draw})()")()}',(here/'stage.js').read_text()+(here/'grip.js').read_text())
 order=list(range(1,50)) if 'all' in args else list(map(int,args))
 if 29 in order and 27 in order:order.remove(29);order.insert(order.index(27),29)
 for n in order:
  f=frames[n-1];s=rows[n-1]
  assert s['f0']<=f<=s['f1']
  path=out/f'S{n:02}.png'
  if n==47:
   data=p.evaluate('async ()=> (await window.board)(14,742)')
   path.write_bytes(base64.b64decode(data.split(',')[1]))
  elif n in locked:
   subprocess.run(['ffmpeg','-v','error','-y','-ss',str(f/24),'-i',str(src/'orig.mp4'),'-frames:v','1',str(path)],check=True)
  else:
   if n in (22,23,27):
    k,source=('guard',29) if n==27 else ('drop',3)
    p.evaluate('async ([k,v])=>{let el=img[k]=new Image();el.src=v;await el.decode()}',[k,url(out/f'S{source:02}.png')])
   data=p.evaluate('async ([n,f])=>(await window.board)(n,f)',[n,f])
   path.write_bytes(base64.b64decode(data.split(',')[1]))
  print(n,flush=True)
if __name__=='__main__':
 server=ThreadingHTTPServer(('127.0.0.1',0),Files)
 threading.Thread(target=server.serve_forever,daemon=True).start()
 with sync_playwright() as pw:
  hardware=os.getenv('WIT_LAB') and os.getenv('WIT_GPU')=='1'
  b=pw.chromium.launch(executable_path=os.getenv('CHROME') or shutil.which('chromium'),args=['--enable-gpu'] if hardware else ['--disable-accelerated-2d-canvas','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  p=b.new_page()
  p.on('pageerror',lambda e:print(e,flush=True))
  p.goto(url(here/'index.html'))
  for js in [lib/'vendor/three.min.js',rig/'output/f3-rig.js',rig/'output/f3-wardrobe.js',here.parents[3]/'.agents/skills/wit-production/scripts/angle.js',rig/'p9/hands/hands.js',here.parents[3]/'creative/pose_rig/p9/motion/motion.js',lib/'bts_layout.js',lib/'bts_stage.js',engine/'glb_loader.js',art/'sets/asok_stairs_ep001_kit.js']:
   p.add_script_tag(url=url(js))
  images={v.stem:url(v) for v in art.rglob('*.png') if 'contact_sheet' not in str(v)}
  for k,i in [("drop",3),("guard",29)]:
   if (out/f"S{i:02}.png").exists():images[k]=url(out/f"S{i:02}.png")
  radio=base64.b64encode(next(art.rglob('*.glb')).read_bytes()).decode()
  mat=json.loads((rig.parent/'environments/stage_25d_art/p3/MATERIAL_LIBRARY.json').read_text())
  p.evaluate("""async ([img,r,m,s,plan])=>{window.sample=(await import(s)).prepare(plan).sample;window.img={};window.radioData=r;window.library=m; await Promise.all([F3Rig.ready,F3Wardrobe.ready,...Object.entries(img).map(([k,v])=>{let el=window.img[k]=new Image();el.src=v;return el.decode()})]);window.renderer=new THREE.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true});renderer.setSize(540,960);renderer.outputColorSpace=THREE.SRGBColorSpace}""",[images,radio,mat,url(mot/'onescene.mjs'),plan])
  print('READY',flush=True)
  if sys.argv[1]=='motion':
   from motion import render
   render(p,here,root,rows,locked,frames,sys.argv[2:])
  elif sys.argv[1]=='review':
   while True:
    req=out/'request'
    if not req.exists():time.sleep(.25);continue
    args=req.read_text().split();req.unlink()
    if args==['quit']:break
    try:run(args)
    except Exception:traceback.print_exc()
    print('DONE',flush=True)
  else:run(sys.argv[1:])
