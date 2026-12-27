from playwright.sync_api import sync_playwright
from pathlib import Path
import subprocess as sp,base64
import sys,shutil
from bundle import S,rig
assets=S/'assets' if (S/'assets').exists() else rig/'output'
out=Path(sys.argv[1])
out.mkdir(exist_ok=True,parents=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=shutil.which('chromium'))
 p=b.new_page()
 for item in [assets/'f3-rig.js',assets/'f3-wardrobe.js',S/'scripts/angle.js']:
  p.add_script_tag(path=str(item))
 p.evaluate('F3Wardrobe.ready')
 p.evaluate("""()=>{
 const canvas=document.createElement('canvas'),g=canvas.getContext('2d')
 canvas.width=1440;canvas.height=810
 window.f=i=>{
 const pair=['07/07A','01/01A','20/20A','23/Z23'][Math.floor(i/60)]
 g.fillStyle='#123337';g.fillRect(0,0,1440,810)
 g.fillStyle='#f8e5b5';g.font='bold 27px monospace'
 g.fillText('F3   /   P9 HEAD   03       +       '+pair,36,49)
 g.fillStyle='#7cd3c1';g.fillText('REVIEW    /    RUN',1100,49)
 for(let j=0;j<4;j++){
 const angle=[0,45,135,180][j]
 g.save();g.translate(j*360+180,695)
 g.fillStyle=j%2?'#ebe6d5':'#f5efdf';g.fillRect(-177,-617,354,640)
 g.fillStyle='#f8e5b5';g.fillText(angle+'°',-27,79)
 g.fillStyle='#10293822';g.beginPath();g.ellipse(0,-2,103,11,0,0,7);g.fill()
 g.scale(1.86,1.86);if(pair.includes('/Z'))g.translate(-40*Math.sin(angle*Math.PI/180),0);P9.draw(g,{pair,angle,motion:'run'},i%60/24,i%60/60)
 g.restore()
 }
 return canvas.toDataURL('image/jpeg',.96).split(',')[1]
 }
}""")
 with sp.Popen(['ffmpeg','-v','error','-n','-f','image2pipe','-framerate','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','16','-movflags','faststart',out/'P9-head-R3.mp4'],stdin=sp.PIPE) as enc:
  for i in range(240):enc.stdin.write(base64.b64decode(p.evaluate('n=>f(n)',i)))
 if enc.returncode:raise SystemExit(enc.returncode)
