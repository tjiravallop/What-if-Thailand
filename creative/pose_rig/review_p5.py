"""QA the packed artifact in Chromium. Write the pair matrix only after all checks pass."""
from pathlib import Path
import csv
import shutil
import json
import sys
from playwright.sync_api import sync_playwright

out=Path(__file__).resolve().parent/'output'
with sync_playwright() as api:
    browser=api.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
    p=browser.new_page(viewport={'width':1280,'height':900})
    errors=[]
    p.on('pageerror',lambda err:errors.append(str(err)))
    p.set_content((out/'F3_P5.html').read_text())
    p.evaluate('window.ready')
    assert not errors,errors
    p.screenshot(path=out/'P5_desktop.png')
    p.select_option('#suit','14')
    p.select_option('#head','C03')
    p.locator('#faces button').nth(6).click()
    p.select_option('#action','fall')
    p.evaluate('phase=.326;paint()')
    p.click('#flip')
    for name in ('recipe','png'):
        with p.expect_download() as event:
            p.click('#'+name)
        data=event.value.path().read_bytes()
        if name=='recipe':
            assert json.loads(data)==dict(outfit='14',head='C03',expression='happy',motion='fall',phase=.326,flip=True,zoom=False)
        else:
            assert data[:4]==b'\x89PNG' and len(data)>5000
    p.click('#trip')
    p.select_option('#suit','W16')
    assert p.input_value('#head')=='T16'
    p.click('#zoom')
    p.click('#bones')
    p.set_viewport_size({'width':375,'height':812})
    p.screenshot(path=out/'P5_mobile.png',full_page=True)
    assert p.evaluate('document.documentElement.scrollWidth<=375')
    p.click('#infected')
    assert not p.is_visible('#faces') and p.locator('#action option').count()==18
    p.select_option('#suit','30')
    p.select_option('#action','zRunChase')
    p.click('#toggle')
    p.wait_for_function('phase>.1')
    p.click('#toggle')
    p.click('#city')
    assert p.locator('#faces button').count()==9
    assert not errors,errors
    print('Offline UI, swaps, mobile, playback and PNG/JSON OK',flush=True)
    if 'quick' in sys.argv:
        browser.close()
        sys.exit()
    p.evaluate("""()=>{
      const cv=document.createElement('canvas')
      cv.width=340;cv.height=320
      const g=cv.getContext('2d',{willReadFrequently:true})
      window.checkPair=({outfit,head})=>{
        const a=W.bind(outfit,head),expr=a.zombie?['infected']:W.expressions
        const motions=a.zombie?Object.keys(R.zombieActions):['idleBreath','run']
        const hashes=new Set()
        let frames=0
        for(const id of motions){
          const m=a.sample(id,id==='run'?.44:.24)
          const scale=.48
          for(const e of expr){
            for(const flip of [false,true]){
              const x=170-(flip?-1:1)*m.hip.x*scale,y=282
              g.clearRect(0,0,340,320)
              a.draw(g,m,e,{x,y,scale,flip,shadow:false})
              const data=g.getImageData(0,0,340,320).data
              const where=[outfit,head,e,id,flip].join('/')
              const alpha=(x,y)=>data[4*(340*y+x)+3]
              for(const q of [m.hip,m.neck,m.ear,...m.arm.flatMap(v=>[v.shoulder,v.elbow,v.wrist]),...m.leg.flatMap(v=>[v.knee,v.ankle])]){
                const xx=Math.round(x+(flip?-1:1)*q.x*scale),yy=Math.min(y-1,Math.round(y+q.y*scale))
                if(![0,1,-1].some(j=>alpha(xx+j,yy)>30||alpha(xx,yy+j)>30))throw Error('Gap '+where+' '+JSON.stringify(q))
              }
              for(let j=0;j<340;j++)if(alpha(j,0)||alpha(j,319))throw Error('Vertical clipping '+where)
              for(let j=0;j<320;j++)if(alpha(0,j)||alpha(339,j))throw Error('Horizontal clipping '+where)
              if(id==='idleBreath'&&!flip){
                let hash=0
                for(let j=0;j<data.length;j+=4)hash=(Math.imul(hash,31)+data[j]+256*data[j+1])|0
                hashes.add(hash)
              }
              frames++
            }
          }
        }
        if(!a.zombie&&hashes.size!==9)throw Error('Missing face '+head)
        return [outfit,head,a.options.profile,a.options.baseProfile||'',expr.join(' '),motions.join(' '),frames,'rendered']
      }
    }""")
    rows=[]
    for i in range(0,290,10):
        rows.extend(p.evaluate('i=>W.pairs.concat(W.undead).slice(i,i+10).map(checkPair)',i))
        print(i+10,'pairs',flush=True)
    assert not errors,errors
    assert sum(row[-2] for row in rows)==10440
    with (out/'P5_pairs.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['outfit','head','profile','base_profile','expressions','motions','frames_both_directions','technical_status'])
        writer.writerows(rows)
    browser.close()
