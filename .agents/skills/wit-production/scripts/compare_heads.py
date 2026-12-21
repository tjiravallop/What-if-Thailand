"""Make same-scale before/after sheets from a saved angle.js and a cast export."""
import base64
import json
import shutil
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
from bundle import S, rig

previous, cast, out = map(Path, sys.argv[1:])
out.mkdir(parents=True, exist_ok=True)
assets = S/'assets' if (S/'assets').exists() else rig/'output'
pairs = json.loads((cast/'catalog.json').read_text())['first']
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
    page = browser.new_page()
    for f in [assets/'f3-rig.js', assets/'f3-wardrobe.js', previous.resolve()]:
        page.add_script_tag(path=str(f))
    page.evaluate("()=>{window.before=P9}")
    page.add_script_tag(path=str(S/'scripts/angle.js'))
    page.evaluate("F3Wardrobe.ready")
    page.evaluate("""()=>{
      const cell=192, top=92, band=2*cell+8
      const canvas=document.createElement('canvas')
      canvas.width=10*cell;canvas.height=top+5*band
      const g=canvas.getContext('2d')
      function label(x,y,s,color='#ffe0a0',size=24){
        g.font='bold '+size+'px sans-serif';g.textAlign='center'
        g.fillStyle=color;g.fillText(s,x,y)
      }
      window.render=(pairs)=>{
        g.fillStyle='#112d30';g.fillRect(0,0,canvas.width,canvas.height)
        label(240,34,'F3    /    P9     +     HEAD STUDY')
        label(1700,34,'PENDING REVIEW','#96d1b8')
        const keys=['ID','Original P5',...Array.from({length:8},(_,i)=>i*45+'°')]
        keys.forEach((s,i)=>label(cell*(i+.5),74,s,'#fff3d8',22))
        for(const [row,pair] of pairs.entries()){
          const head=pair.split('/')[1],y=top+row*band
          label(cell/2,y+cell,head,'#fff3d8',36)
          g.save();g.translate(1.5*cell,y+cell);g.scale(2.12,2.12)
          F3Wardrobe.sheetHead(g,head);g.restore()
          for(const [r,engine] of [before,P9].entries()){
            const Y=y+cell*r
            label(cell/2,Y+cell/2,r?'R3':'R2',r?'#ffcc6a':'#96d1b8')
            for(let i=0;i<8;i++){
              const a={pair,angle:45*i,motion:'idle'}
              const {face}=engine.pose(a,0,0)
              const x=(i+2)*cell
              g.save();g.beginPath();g.rect(x,Y,cell,cell);g.clip()
              g.fillStyle=i%2?'#ebe6d5':'#f5efdf';g.fillRect(x,Y,cell,cell)
              g.translate(x+cell/2,Y+cell*.57);g.scale(2.12,2.12)
              g.translate(-face[0],-face[1]);engine.draw(g,a,0,0);g.restore()
            }
          }
        }
        return canvas.toDataURL('image/webp',.90).split(',')[1]
      }
    }""")
    for offset in range(0,len(pairs),5):
        image=page.evaluate("pairs=>render(pairs)",pairs[offset:offset+5])
        (out/f'{offset//5+1:02d}.webp').write_bytes(base64.b64decode(image))
    browser.close()
