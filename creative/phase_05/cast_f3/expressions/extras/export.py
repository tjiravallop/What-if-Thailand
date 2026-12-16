"""Verify the standalone selector and write transparent PNGs with Chromium."""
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
    page.set_viewport_size({'width': 360, 'height': 780})
    page.locator('#people button').last.click()
    page.locator('#outfit').select_option('1')
    page.locator('#faces button').nth(1).click()
    page.locator('#angle').fill('12')
    assert page.evaluate("filename(active,'layer')") == 'F3_C10_01_cry_layer_12deg'
    assert page.evaluate('document.documentElement.scrollWidth') <= 360
    page.locator('#vertical').check()
    assert page.locator('#preview canvas').get_attribute('width') == '1080'
    page.locator('#mix').click()
    assert page.evaluate('new Set(state.map(s=>s.r)).size') == 5
    page.locator('#reset').click()
    assert page.evaluate("filename(active,'full')") == 'F3_C01_14_fear_full'
    page.set_viewport_size({'width': 1140, 'height': 950})
    issues = page.evaluate("""() => {
      const issues=[]
      const alpha=(cv,h)=>cv.getContext('2d').getImageData(0,0,400,h).data
      const body=bases.map(cv=>alpha(cv,400))
      for(let i=0;i<10;i++)for(let r=0;r<5;r++)for(const a of [0,12]){
        for(let b=-1;b<10;b++){
          const data=alpha(actor(i,b<0?'head':'layer',{r,b:Math.max(b,0),a}),400)
          let area=0,edge=0,joint=0
          for(let n=3;n<data.length;n+=4){
            if(data[n]<80)continue
            const x=(n>>2)%400,y=Math.floor((n>>2)/400)
            area++
            if(!x||!y||x===399||y===399)edge++
            if(b>=0 && body[b][n]>80)joint++
          }
          if(area<6500||edge||(b>=0&&joint<100))issues.push([code(i),b,r,a,area,edge,joint])
        }
      }
      return issues
    }""")
    print('Edge, area and neck overlap checks',len(issues),issues[:10],flush=True)
    return issues


def export(page):
    for i in range(10):
        num = page.evaluate(f'outfits[{i}].id')
        save(page,f'bases[{i}]',f'Bodies/F3_{num}_base.png')
        for row,key in enumerate(['shock','cry','fear','anger','worry']):
            prefix = f'F3_C{i+1:02d}'
            save(page,f"actor({i},'head',{{r:{row},b:{i},a:0}})",f'Heads/{prefix}_{key}_head.png')
            for b,suit in enumerate(page.evaluate('outfits.map(p=>p.id)')):
                save(page,f"actor({i},'layer',{{r:{row},b:{b},a:0}})",
                     f'Layers/{suit}/{prefix}_{suit}_{key}_layer.png')
    for i in (0,5):
        save(page,f'catalog({i})',f'Sheets/C{i+1:02d}-{i+5:02d}.png')
    for vertical,ratio in [('true','9x16'),('false','16x9')]:
        for clear,kind in [('true','cutout'),('false','scene')]:
            save(page,f'scene({vertical},{clear})',f'Scenes/F3_{kind}_{ratio}.png')


def main():
    with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=out)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser = pw.chromium.launch(executable_path=which('chromium'),args=['--disable-gpu'])
        page = browser.new_page()
        page.on('pageerror',lambda err: print(err,flush=True))
        page.on('console',lambda msg: print(msg.text,flush=True) if msg.type=='error' else None)
        page.goto(f'http://127.0.0.1:{server.server_port}/F3_Crowd.html')
        page.wait_for_function('window.ready',timeout=20000)
        if 'review' in argv:
            for vertical in ('true','false'):
                save(page,f'scene({vertical})',f'/tmp/extras-{vertical}.png')
            save(page,"""(() => {
              const grid=canvas(1500,1500),ctx=grid.getContext('2d')
              ctx.fillStyle='#eadcbb';ctx.fillRect(0,0,1500,1500)
              for(let i=0;i<10;i++)outfits.forEach((p,b)=>{
                const cv=actor(i,'full',{r:b%5,b,a:0})
                ctx.drawImage(cv,200-p.cx+p.ear[0]-105,32+p.ear[1]-120,226,226,b*150,i*150,150,150)
              })
              return grid
            })()""",'/tmp/extras-grid.png')
        issues = check(page)
        if 'review' in argv:
            page.screenshot(path='/tmp/extras-ui.jpg')
        elif not issues:
            export(page)
        browser.close()
        server.shutdown()
    assert not issues,issues[:20]
    print('Verified 50 heads and 500 outfit combinations at both pitch limits.')


if __name__ == '__main__':
    main()
