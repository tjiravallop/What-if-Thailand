"""Export P9 front sprites, proof rows and check every compatible human outfit."""
import base64
import json
import os
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright
from bundle import S, rig

def export(out):
    assets = S/'assets' if (S/'assets').exists() else rig/'output'
    out.mkdir(parents=True,exist_ok=False)
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.getenv('CHROME') or shutil.which('chromium'),
                               headless=True,args=['--disable-gpu'])
        page = b.new_page()
        for file in [assets/'f3-rig.js',assets/'f3-wardrobe.js',S/'scripts/angle.js']:
            page.add_script_tag(path=str(file))
        page.evaluate('F3Wardrobe.ready')
        meta = page.evaluate("""()=>{
          const W=F3Wardrobe
          const canvas=(width,height)=>{
            const c=document.createElement('canvas')
            c.width=width;c.height=height
            return c.getContext('2d',{willReadFrequently:true})
          }
          const g=canvas(256,256),proof=canvas(2560,256)
          const raw=ctx=>ctx.canvas.toDataURL().split(',')[1]
          const seen=new Set()
          window.exportFront=id=>{
            const art={}
            proof.fillStyle='#15373b';proof.fillRect(0,0,2560,256)
            proof.textAlign='center';proof.fillStyle='#ffd686';proof.font='bold 42px sans-serif'
            proof.fillText(id,128,145)
            for(const [col,face] of W.expressions.entries()){
              g.clearRect(0,0,256,256)
              g.save();g.translate(128,163);g.scale(4.3,4.3)
              W.portrait(g,id,0,face);g.restore()
              const data=g.getImageData(0,0,256,256).data
              let area=0
              for(let i=3;i<data.length;i+=4)if(data[i]>96){
                const n=(i-3)/4,x=n%256,y=Math.floor(n/256)
                if(x<3||x>=253||y<3||y>=253)throw Error('Clipped '+id+' '+face)
                area++
              }
              const key=raw(g)
              if(area<11000||seen.has(key))throw Error('Missing or repeated '+id+' '+face)
              seen.add(key);art[face]=key
              const x=(col+1)*256
              proof.fillStyle=col%2?'#eee8d7':'#f8f3e6';proof.fillRect(x,0,256,256)
              proof.drawImage(g.canvas,x,0)
            }
            return {art,row:proof.canvas.toDataURL('image/jpeg',.95).split(',')[1]}
          }
          // Verify the head layer from the production renderer, independent of
          // costume and pivot. The emitted pixels must match the requested key.
          window.verify=()=>{
            const actual=canvas(96,96),target=canvas(96,96)
            let count=0
            for(const {outfit,head} of W.pairs){
              const pair=outfit+'/'+head
              for(const face of W.expressions){
                const a={pair,face,angle:0,motion:'idle'}
                const p=P9.pose(a,0,0)
                actual.save();actual.translate(48-p.face[0],54-p.face[1])
                let found=false
                P9.draw(actual,a,0,0,(id)=>{
                  if(id==='head')found=true
                  else actual.clearRect(-500,-500,1000,1000)
                })
                actual.restore()
                target.save();target.translate(48-p.face[0],54-p.face[1])
                target.translate(p.face[0],p.face[1]);target.rotate(p.m.tilt||0)
                const k=p.m.headScale||1
                target.scale(k,k);target.imageSmoothingQuality='high'
                W.portrait(target,head,0,face);target.restore()
                if(!found||raw(actual)!==raw(target))throw Error('Wrong front '+pair+' '+face)
                actual.clearRect(0,0,96,96);target.clearRect(0,0,96,96)
                count++
              }
            }
            return count
          }
          return {heads:W.heads,expressions:W.expressions,view:0,anchor:[128,163],size:256,scale:4.3}
        }""")
        assert len(meta['heads'])==90 and len(meta['expressions'])==9
        for head in meta['heads']:
            item=page.evaluate('h=>exportFront(h)',head)
            dest=out/head
            dest.mkdir()
            for face,png in item['art'].items():
                (dest/(face+'.png')).write_bytes(base64.b64decode(png))
            (out/(head+'.jpg')).write_bytes(base64.b64decode(item['row']))
        count=page.evaluate('verify()')
        assert count==2340
        (out/'catalog.json').write_text(json.dumps(meta,indent=2))
        print('810 front sprites,',count,'outfit and expression combinations checked')
        b.close()

def booklet(out,path):
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    meta=json.loads((out/'catalog.json').read_text())
    book=Canvas(str(path),pagesize=(1360,1024))
    book.setTitle('P9 | Front expressions | Pending review')
    for start in range(0,90,6):
        group=meta['heads'][start:start+6]
        key='p'+str(start)
        book.bookmarkPage(key)
        book.addOutlineEntry(' / '.join(group),key)
        book.setFillColor(HexColor('#102c30'))
        book.rect(0,0,1360,1024,fill=1,stroke=0)
        book.setFillColor(HexColor('#ffdc91'))
        book.setFont('Helvetica-Bold',22)
        book.drawString(40,967,'WHAT IF THAILAND    /    P9    +    FRONT EXPRESSIONS    /    0°')
        book.drawRightString(1320,967,'PENDING REVIEW     %02d / 15'%(start//6+1))
        book.setFont('Helvetica-Bold',17)
        for col,name in enumerate(['HEAD']+meta['expressions']):
            book.drawCentredString(104+col*128,903,name.upper())
        for row,head in enumerate(group):
            book.drawImage(str(out/(head+'.jpg')),40,751-row*140,1280,128)
        book.showPage()
    book.save()

if __name__=='__main__':
    out=Path(sys.argv[1])
    export(out)
    if len(sys.argv)>2:
        booklet(out,Path(sys.argv[2]))
