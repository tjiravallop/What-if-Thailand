from pathlib import Path
import base64
from playwright.sync_api import sync_playwright
import sys
d=Path(sys.argv[1]).resolve(); d.mkdir(exist_ok=True,parents=True)
import os,shutil
os.chdir(Path(__file__).resolve().parent)
html=Path('p9.html').read_text()
for f in ['../assets/f3-rig.js','../assets/f3-wardrobe.js','angle.js']:
 path=Path(f) if Path(f).exists() else Path(f.replace('../assets','../../../../creative/pose_rig/output'))
 html=html.replace('src="'+f+'">','>'+path.read_text())
(d/'P9-master.html').write_text(html)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=shutil.which('chromium'))
 p=b.new_page()
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_default_timeout(90000)
 p.set_content(html)
 p.evaluate('F3Wardrobe.ready')
 p.evaluate('paused=true')
 assert p.locator('#who option').count()==120
 assert p.locator('#face option').count()==9 and p.input_value('#view')=='grid'
 (d/'P9-front.png').write_bytes(base64.b64decode(p.evaluate('c.canvas.toDataURL().split(",")[1]')))
 p.evaluate('''()=>{
   const rect=c.canvas.getBoundingClientRect()
   c.canvas.dispatchEvent(new MouseEvent('click',{clientX:rect.x+rect.width/2,clientY:rect.y+rect.height/2}))
 }''')
 assert p.input_value('#view')=='0' and p.evaluate('a.face')=='cry'
 p.select_option('#face','worry')
 p.select_option('#who','Z05')
 assert p.input_value('#face')=='infected' and p.locator('#face option').count()==1
 p.select_option('#who','07A')
 assert p.evaluate('a.face')=='worry'
 p.select_option('#view','all')
 for who,suit,motion in [('T04','W05','walk'),('C01','14','sprint'),('Z20','20','chase'),('07A','07','run')]:
  p.select_option('#who',who)
  p.select_option('#suit',suit)
  p.select_option('#action',motion)
  p.click('#step')
  assert p.evaluate('a.pair')==suit+'/'+who
 p.select_option('#zoom','full')
 p.select_option('#zoom','head')
 print(p.evaluate("""()=>{
 const ctx=document.createElement('canvas').getContext('2d',{willReadFrequently:true})
 ctx.canvas.width=ctx.canvas.height=64
 ctx.translate(32,36)
 const keys=new Set()
 for(const id of [...F3Wardrobe.heads,...F3Wardrobe.undead.map(p=>p.head)]){
   for(const view of [0,45,135,180]){
     ctx.clearRect(-32,-36,64,64)
     F3Wardrobe.portrait(ctx,id,view)
     const a=ctx.getImageData(0,0,64,64).data
     let count=0
     for(let i=3;i<a.length;i+=4)if(a[i]>127)count++
     const key=ctx.canvas.toDataURL()
     if(count<600||count>2050||keys.has(key))throw Error([id,view,count])
     keys.add(key)
   }
 }
 if(keys.size!==480)throw Error(keys.size)
 return keys.size+' distinct portraits'
}"""))
 assert not errors,errors
 (d/'P9-master.png').write_bytes(base64.b64decode(p.evaluate('()=>{show(.12);return c.canvas.toDataURL().split(",")[1]}')))
 print(p.evaluate("""()=>{
 const rig=F3Wardrobe.bind('07','07A'), canvas=document.createElement('canvas')
 canvas.width=400;canvas.height=400
 const ctx=canvas.getContext('2d')
 function frame(fn){ctx.resetTransform();ctx.clearRect(0,0,400,400);ctx.translate(200,330);fn();return canvas.toDataURL()}
 let n=0
 for(const motion of ['walk','run'])for(let i=0;i<24;i++){
 const t=i/24
 const actual=frame(()=>P9.draw(ctx,{pair:'07/07A',motion,angle:90},t,t))
 const expected=frame(()=>rig.draw(ctx,rig.sample(motion,t/F3Rig.actions[motion].seconds%1),'worry',{x:0,y:0,scale:.5,flip:false,shadow:false}))
 if(actual!==expected)throw Error(motion+i)
 n++
 }
 return n
}"""))
