"""Build the casting reference from the actual local F3 assets after node creative/pose_rig/build.mjs."""
import base64, shutil, csv
from pathlib import Path
from playwright.sync_api import sync_playwright
folder=Path(__file__).resolve().parent
rig=folder.parents[2]/'creative/pose_rig'
people={r['actor']:r['pair'] for r in csv.DictReader((folder/'cast.csv').open(encoding='utf-8-sig'))}
family=['NEW','GIRL','BOY','GRAND','KID']
keys=sorted(set(people)-set(family), key=lambda k:('/Z' not in people[k], k))
pairs=[(k,people[k]) for k in keys+family]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-gpu'])
    p=browser.new_page()
    for src in ['output/f3-rig.js','output/f3-wardrobe.js','../../.agents/skills/wit-production/scripts/angle.js','p9/body/study.js','p9/hands/hands.js']:
        p.add_script_tag(path=rig/src)
    p.evaluate('F3Wardrobe.ready')
    img=p.evaluate("""pairs=>{
      const cast=bodyStudy(false,{frontShoulders:true,handLibrary:F3Hands,wardrobe:P9})
      const c=document.createElement('canvas'); c.width=1800;c.height=Math.ceil(pairs.length/8)*416
      const g=c.getContext('2d')
      g.fillStyle='#ece8dd';g.fillRect(0,0,c.width,c.height)
      const valid=new Set([...F3Wardrobe.pairs,...F3Wardrobe.undead].map(a=>a.outfit+'/'+a.head))
      pairs.forEach(([id,pair],i)=>{
        if(!valid.has(pair))throw Error(pair)
        const x=112+225*(i%8),y=Math.floor(i/8)*416
        g.save();g.translate(x,y+334);g.scale(1.06,1.06);cast.draw(g,{pair,angle:0,motion:'idle'});g.restore()
        g.fillStyle='#16313c';g.fillRect(x-110,y+348,221,66)
        g.textAlign='center';g.fillStyle='#ffca59';g.font='bold 24px sans-serif';g.fillText(id,x,y+375)
        g.fillStyle='white';g.font='20px sans-serif';g.fillText(pair,x,y+401)
      })
      return c.toDataURL('image/jpeg',.93).split(',')[1]
    }""",pairs)
    (folder/'cast.jpg').write_bytes(base64.b64decode(img))
    browser.close()
