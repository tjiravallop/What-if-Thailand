"""Export P9 posed layered directional sprites with anatomical pivots."""
import argparse,base64,json,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

def export(out,actor):
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=shutil.which('chromium'))
        page=browser.new_page()
        from bundle import rig,S
        assets=S/"assets" if (S/"assets").exists() else rig/"output"
        for lib in ("f3-rig.js","f3-wardrobe.js"):
            page.add_script_tag(path=str(assets/lib))
        page.add_script_tag(path=str(Path(__file__).with_name('angle.js')))
        page.evaluate("F3Wardrobe.ready")
        data=page.evaluate("""a=>{
          const canvas=document.createElement('canvas'), c=canvas.getContext('2d')
          canvas.width=640;canvas.height=640;c.translate(320,544);c.scale(2,2)
          const views={}
          for(let angle=0;angle<360;angle+=45){
            let layers=[]
            P9.draw(c,{...a,angle,motion:'idle'},0,0,(id,j,shift)=>{
              layers.push({id,pivot:[320+j[0]*2,544+(j[1]+shift)*2],png:canvas.toDataURL().split(',')[1]})
              c.save();c.resetTransform();c.clearRect(0,0,640,640);c.restore()
            })
            views[angle]=layers
          }
          return views
        }""",actor)
        browser.close()
    out.mkdir(parents=True,exist_ok=False)
    for angle,layers in data.items():
        assert len({l['id'] for l in layers})==15
        for layer in layers:
            layer['file']=angle+'_'+layer['id']+'.png'
            (out/layer['file']).write_bytes(base64.b64decode(layer.pop('png')))
    (out/'rig.json').write_text(json.dumps(dict(actor=actor,root=[320,544],views=data),indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    p.add_argument('--pair')
    p.add_argument('--face',help='P5 expression name, e.g. fear or laugh')
    p.add_argument('--head',default='nok')
    p.add_argument('--outfit',default='win')
    p.add_argument('--zombie',action='store_true')
    args=vars(p.parse_args())
    export(args.pop('out'),args)
