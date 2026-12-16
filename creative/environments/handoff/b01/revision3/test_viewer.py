"""Offline integration tests for our local HTML build only."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import json,shutil,base64,os
root=Path(__file__).resolve().parent/'output/F3_B01_R3'
qa=root/'QA'
qa.mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium'),args=['--no-sandbox','--disable-gpu'])
    page=browser.new_page(viewport={'width':1366,'height':940})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    page.route('http**://**',lambda r:r.abort())
    page.set_content((root/'F3_B01_R3.html').read_text())
    if errors:raise RuntimeError(errors)
    page.wait_for_function("ready",timeout=12000)
    stats={}
    for idx in range(5):
        t='T%02d'%(9+idx)
        page.evaluate('i=>choose(i)',idx)
        assert page.evaluate('ready')
        page.set_viewport_size({'width':1366,'height':940})
        if idx==0:page.screenshot(path=str(qa/'desktop.jpg'))
        page.set_viewport_size({'width':375,'height':812})
        assert page.evaluate('document.documentElement.scrollWidth<=375')
        if idx==0:page.screenshot(path=str(qa/'mobile.jpg'),full_page=True)
        for i,key in enumerate(['before','after']):
            url=page.evaluate("i=>canvas[i].toDataURL('image/jpeg',.95)",i)
            (qa/f'{t}_{key}.jpg').write_bytes(base64.b64decode(url.split(',')[1]))
        page.evaluate("""()=>{
          by('mode').value='rig'; by('pos').value=52; draw()
        }""")
        url=page.evaluate("canvas[1].toDataURL('image/jpeg',.95)")
        (qa/f'{t}_P3.jpg').write_bytes(base64.b64decode(url.split(',')[1]))
        stats[t]=page.evaluate("""()=>{
          const s=scenes[idx].pair[1]
          const q=document.createElement('canvas');q.width=540;q.height=960
          const c=q.getContext('2d',{willReadFrequently:true});c.scale(.5,.5)
          function alpha(key,pan){
            c.clearRect(0,0,1080,1920)
            c.drawImage(images[s.pic[key]],-260-pan*s.travel[key==='mid'?1:2],0)
            return c.getImageData(0,0,540,960).data
          }
          const res={}
          by('compare').checked=false
          for(const pan of [-1,0,1]){
            by('pan').value=pan*100
            const front=alpha('near',pan),mid=alpha('mid',pan)
            for(const mode of ['depth','rig']){
              by('mode').value=mode
              let worst=0,midMax=0,edge=0,min=1e9
              for(let n=0;n<=100;n++){
                c.clearRect(0,0,1080,1920)
                actor(c,s,n/100,pan)
                const a=c.getImageData(0,0,540,960).data
                let count=0,hit=0,behind=0
                for(let j=3;j<a.length;j+=4)if(a[j]>210){
                  count++;if(front[j]>128)hit++;if(mid[j]>128)behind++
                  const col=(j-3)/4%540;if(col===0||col===539)edge++
                }
                min=Math.min(count,min)
                worst=Math.max(worst,hit/count);midMax=Math.max(midMax,behind/count)
              }
              res[mode+pan]={near:+(worst*100).toFixed(2),mid:+(midMax*100).toFixed(2),edge,min}
              by('pos').value=64;draw()
            }
            for(const el of ['compare','mid','near','shop','boat']){
              by(el).checked=false;draw();by(el).checked=true;draw()
            }
            if(idx===3)for(const opt of by('cars').options){by('cars').value=opt.value;draw()}
          }
          return res
        }""")
        print(t,stats[t],flush=True)
        assert all(r['min']>0 and not r['edge'] for r in stats[t].values())
        if t=='T09':assert all(r['near']==0 for r in stats[t].values())
    assert not errors,errors
    (qa/'checks.json').write_text(json.dumps(stats,indent=2))
    browser.close()
