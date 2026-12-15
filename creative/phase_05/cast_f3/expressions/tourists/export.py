"""Test and export the offline tourist editor using its own Chromium canvases."""
from base64 import b64decode
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import which
from sys import argv
from threading import Thread
from playwright.sync_api import sync_playwright

out = Path(__file__).resolve().parent / 'output'


def save(page, expr, path):
    data = page.evaluate('() => (' + expr + ').toDataURL()')
    target = out / path
    target.parent.mkdir(exist_ok=True, parents=True)
    target.write_bytes(b64decode(data.split(',')[1]))


def check(page):
    page.set_viewport_size({'width': 360, 'height': 790})
    assert page.locator('#people button').count() == 20
    page.locator('#people button').last.click()
    assert page.locator('#outfit option').count() == 5
    page.locator('#outfit').select_option('16')
    page.locator('#faces button').nth(1).click()
    page.locator('#angle').fill('12')
    assert page.evaluate("filename(active,'layer')") == 'F3_T20_W17_cry_layer_12deg'
    assert page.evaluate('document.documentElement.scrollWidth') <= 360
    page.locator('#vertical').check()
    assert page.locator('#preview canvas').get_attribute('width') == '1080'
    page.locator('#mix').click()
    assert page.evaluate('new Set(groups[1].map(i=>state[i].r)).size') == 5
    page.locator('#next').click()
    assert page.evaluate('groupIndex()===0 && new Set(groups.flat()).size===20')
    page.locator('#reset').click()
    assert page.evaluate("filename(active,'full')") == 'F3_T01_W01_fear_full'
    page.set_viewport_size({'width': 1180, 'height': 1000})
    issues = page.evaluate("""() => {
      const issues=[]
      const alpha=cv=>cv.getContext('2d').getImageData(0,0,400,400).data
      const body=bases.map(alpha)
      for(let i=0;i<20;i++)for(let r=0;r<5;r++)for(const a of [0,12]){
        for(let b=-1;b<20;b++){
          if(b>=0&&!compatible(i,b))continue
          const data=alpha(actor(i,b<0?'head':'layer',{r,b:b<0?i:b,a}))
          let area=0,edge=0,joint=0
          for(let n=3;n<data.length;n+=4){
            if(data[n]<80)continue
            const x=(n>>2)%400,y=Math.floor((n>>2)/400)
            area++
            if(!x||!y||x===399||y===399)edge++
            if(b>=0 && body[b][n]>80)joint++
          }
          if(area<6500||edge||(b>=0&&joint<140))issues.push([code(i),b,r,a,area,edge,joint])
        }
      }
      return issues
    }""")
    print('Edge, area and neck overlap issues',len(issues),issues[:20],flush=True)
    return issues


def review(page):
    save(page,"""(() => {
      const grid=canvas(1500,1500),ctx=grid.getContext('2d')
      ctx.fillStyle='#eadcbb';ctx.fillRect(0,0,1500,1500)
      for(let i=0;i<20;i++)outfits.forEach((p,b)=>{
        if(!compatible(i,b))return
        const cv=actor(i,'full',{r:b%5,b,a:0})
        ctx.drawImage(cv,p.ear[0]-110,p.ear[1]-127,242,242,(b%5+5*Math.floor(i/10))*150,(i%10)*150,150,150)
      })
      return grid
    })()""",'/tmp/tour-grid.png')
    for g in (0,1):
        for vert in ('true','false'):
            save(page,f'scene({vert},false,{g})',f'/tmp/tour-{g}-{vert}.png')
        save(page,f'lineup({10*g})',f'/tmp/tour-rows{g}.png')


def export(page):
    for i in range(20):
        print('Exporting',i+1,flush=True)
        suit=f'W{i+1:02d}'
        save(page,f'bases[{i}]',f'Bodies/F3_{suit}_base.png')
        for row,key in enumerate(['shock','cry','fear','anger','worry']):
            prefix = f'F3_T{i+1:02d}'
            for kind,folder in [('head','Heads'),('full','Full')]:
                filename=page.evaluate(f"filename({i},'{kind}',{{r:{row},b:{i},a:0}})")
                save(page,f"actor({i},'{kind}',{{r:{row},b:{i},a:0}})",f'{folder}/{filename}.png')
            for b in range((i//5)*5,(i//5)*5+5):
                w=f'W{b+1:02d}'
                save(page,f"actor({i},'layer',{{r:{row},b:{b},a:0}})",
                     f'Layers/{w}/{prefix}_{w}_{key}_layer.png')
    for i in range(0,20,5):
        save(page,f'catalog({i})',f'Sheets/T{i+1:02d}-{i+5:02d}.png')
    for g in (0,1):
        save(page,f'lineup({10*g})',f'Sheets/Lineup_{g+1}.png')
        for vertical,ratio in [('true','9x16'),('false','16x9')]:
            for clear,kind in [('true','cutout'),('false','scene')]:
                save(page,f'scene({vertical},{clear},{g})',f'Scenes/F3_tourists_{g+1}_{kind}_{ratio}.png')


def main():
    with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=out)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser=pw.chromium.launch(executable_path=which('chromium'),args=['--disable-gpu'])
        page=browser.new_page()
        page.on('pageerror',lambda err: print(err,flush=True))
        page.on('console',lambda msg: print(msg.text,flush=True) if msg.type=='error' else None)
        page.goto(f'http://127.0.0.1:{server.server_port}/F3_Tourists.html')
        page.wait_for_function('window.ready',timeout=20000)
        if 'review' in argv:
            review(page)
        issues=check(page)
        if 'review' in argv:
            page.evaluate('window.scrollTo(0,0)')
            page.screenshot(path='/tmp/tour-ui.jpg')
        elif not issues:
            export(page)
        browser.close()
        server.shutdown()
    assert not issues,issues[:20]
    print('Verified 100 heads and 500 outfit combinations at both pitch limits.')


if __name__ == '__main__':
    main()
