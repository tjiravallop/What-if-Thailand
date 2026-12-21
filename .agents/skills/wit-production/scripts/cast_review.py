"""Render a reusable pivot atlas per identity and audit all compatible bindings."""
import base64,json,shutil,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from bundle import S,rig
out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=False)
assets=S/'assets' if (S/'assets').exists() else rig/'output'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=shutil.which('chromium'))
    page=b.new_page()
    for f in [assets/'f3-rig.js',assets/'f3-wardrobe.js',S/'scripts/angle.js']:
        page.add_script_tag(path=str(f))
    page.evaluate('F3Wardrobe.ready')
    result=page.evaluate("""()=>{
      const pairs=[...F3Wardrobe.pairs,...F3Wardrobe.undead]
      const sheet=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c.getContext('2d')}
      const scratch=sheet(640,640), grid=sheet(2412,620), tile=sheet(268,530)
      const seen=new Set(),first=[]
      for(const {head,outfit} of pairs){
        const pair=outfit+'/'+head
        for(let angle=0;angle<360;angle+=45){
          scratch.save();scratch.translate(320,544);scratch.scale(.2,.2)
          P9.draw(scratch,{pair,angle,motion:'run'},.12,.1)
          scratch.restore()
        }
        if(!seen.has(head)&&(head[0]!=='T'||head.slice(1)===outfit.slice(1))){
          first.push(pair);seen.add(head)
        }
      }
      first.sort((a,b)=>{
        const order=id=>{const h=id.split('/')[1];return (/^[0-9]/.test(h)?'A':h[0])+h}
        return order(a).localeCompare(order(b))
      })
      window.renderPair=(pair,row)=>{
        const atlas=sheet(3200,6000), views={}, close=sheet(6*288,288)
        const text=(x,y,label,col='#133139',size=24)=>{
          grid.fillStyle=col;grid.font='bold '+size+'px sans-serif';grid.textAlign='center';grid.fillText(label,x,y)
        }
        const [outfit,head]=pair.split('/')
        grid.fillStyle='#f4efdf';grid.fillRect(0,0,2412,620)
        grid.fillStyle='#18373a';grid.fillRect(0,0,268,620)
        text(134,59,head,'#fff1cb',46)
        text(134,112,'SUIT   /   '+outfit,'#80d4bc',23)
        grid.save();grid.translate(134,305);grid.scale(4.8,4.8)
        F3Wardrobe.sheetHead(grid,head,'worry');grid.restore()
        text(134,523,'P5   /   SOURCE','#fff1cb',24)
        text(134,566,'F3     •     HEAD R3','#80d4bc',20)
        close.fillStyle='#18373a';close.fillRect(0,0,288,288)
        close.save();close.translate(144,119);close.scale(3.58,3.58)
        F3Wardrobe.sheetHead(close,head,'worry');close.restore()
        close.fillStyle='#ffda95';close.textAlign='center';close.font='bold 25px sans-serif'
        close.fillText(head+'   /   Original P5',144,263)
        for(let col=0;col<8;col++){
          const angle=col*45, a={pair,angle,motion:'idle'}
          if(col<=4){
            const {face}=P9.pose(a,0,0)
            close.save();close.translate((col+1)*288,0)
            close.beginPath();close.rect(0,0,288,288);close.clip()
            close.fillStyle=col%2?'#ebe6d5':'#f5efdf';close.fillRect(0,0,288,288)
            close.translate(144,160);close.scale(3.58,3.58);close.translate(-face[0],-face[1])
            P9.draw(close,a,0,0);close.restore()
          }
          const X=(col+1)*268
          const zombie=head.startsWith('Z')
          const dx=zombie?-48*Math.sin(angle*Math.PI/180):0
          tile.save();tile.fillStyle=col%2?'#ebe6d5':'#f5efdf';tile.fillRect(0,0,268,530)
          tile.translate(134+dx,506)
          tile.fillStyle='#1935321a';tile.beginPath();tile.ellipse(0,0,77,9,0,0,7);tile.fill()
          tile.scale(1.9,1.9)
          P9.draw(tile,a,0,0);tile.restore()
          grid.drawImage(tile.canvas,X,0)
          text(X+134,581,angle+'°','#25484a',28)
          scratch.clearRect(0,0,640,640);scratch.save();scratch.translate(320,544);scratch.scale(2,2)
          const layers=views[angle]=[]
          P9.draw(scratch,a,0,0,(id,j)=>{
            const x=Math.round(320+j[0]*2),y=Math.round(544+j[1]*2)
            const X=col*400,Y=layers.length*400, ay=id==='torso'?188:id==='head'?128:64
            atlas.drawImage(scratch.canvas,x-200,y-ay,400,400,X,Y,400,400)
            layers.push({id,x:X,y:Y,anchor:[200,ay],pivot:[x,y]})
            scratch.save();scratch.resetTransform();scratch.clearRect(0,0,640,640);scratch.restore()
          })
          scratch.restore()
        }
        return {views,heads:close.canvas.toDataURL('image/jpeg',.97).split(',')[1],png:atlas.canvas.toDataURL().split(',')[1],sheet:grid.canvas.toDataURL('image/jpeg',.96).split(',')[1]}
      }
      return {first,pairs}
    }""")
    assert len(result['first'])==120 and len(result['pairs'])==290
    (out/'catalog.json').write_text(json.dumps(result,indent=2))
    for n,pair in enumerate(result['first']):
        item=page.evaluate('p=>renderPair(...p)',[pair,n%10])
        name=pair.replace('/','-')
        (out/(name+'.png')).write_bytes(base64.b64decode(item['png']))
        (out/(name+'.json')).write_text(json.dumps(dict(pair=pair,root=[320,544],cell=400,views=item['views'])))
        (out/('head-%03d.jpg'%(n+1))).write_bytes(base64.b64decode(item['heads']))
        if item['sheet']:
            (out/('sheet-%03d.jpg'%(n+1))).write_bytes(base64.b64decode(item['sheet']))
            if n%10==9: print(n+1,flush=True)
    b.close()
