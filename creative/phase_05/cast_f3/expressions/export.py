"""Run after node pack.mjs. Chromium renders the app and all PNGs offline."""
from base64 import b64decode
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from shutil import which
from sys import argv
from playwright.sync_api import sync_playwright

out = Path(__file__).resolve().parent / 'output'
for folder in ['Heads', 'Layers', 'Bodies', 'Sheets']:
    (out / folder).mkdir(exist_ok=True)


def save(page, expr, name):
    data = page.evaluate('() => (' + expr + ').toDataURL()')
    (out / (name + '.png')).write_bytes(b64decode(data.split(',')[1]))


def check(page):
    page.set_viewport_size({'width': 360, 'height': 820})
    page.locator('#people button').last.click()
    page.locator('#faces button').nth(2).click()
    page.locator('#angle').fill('10')
    assert page.locator('#feeling').inner_text() == 'กลัว'
    assert page.locator('#degree').inner_text() == '10°'
    assert page.evaluate('document.documentElement.scrollWidth') <= 360
    page.locator('#reset').click()
    assert page.locator('#degree').inner_text() == '0°'
    page.set_viewport_size({'width': 1200, 'height': 990})
    issues = page.evaluate("""() => {
      const issues=[]
      for(const v of ['a','b'])for(let i=0;i<5;i++){
        const p=people[i]
        for(let r=0;r<5;r++)for(const a of [0,12]){
          for(const kind of ['head','layer']){
            const img=render(i,v,r,kind,a)
            const data=img.getContext('2d').getImageData(0,0,img.width,img.height).data
            let area=0,edge=0,bottom=0
            for(let n=3;n<data.length;n+=4){
              if(data[n]<80)continue
              const x=(n>>2)%img.width,y=Math.floor((n>>2)/img.width)
              area++;bottom=y
              if(!x||!y||x===img.width-1||y===img.height-1)edge++
            }
            if(area<6500||edge||(kind==='layer'&&bottom>p.ear[1]+150)){
              issues.push([idFor(i,v),keys[r],a,kind,area,edge,bottom])
            }
          }
        }
      }
      return issues
    }""")
    if issues:
        print('Check edges and area', issues, flush=True)
    return issues


def export(page, n):
    for v in ['a','b']:
        save(page, f"sheet('{v}')", f'Sheets/F3_{n:02d}{v.upper()}')
        for i in range(5):
            number = (n-1)*5+i+1
            if v == 'a':
                save(page, f'base({i})', f'Bodies/F3_{number:02d}_base')
            for r, key in enumerate(['shock','cry','fear','anger','worry']):
                for folder, kind in [('Heads','head'), ('Layers','layer')]:
                    save(page,f"render({i},'{v}',{r},'{kind}')",
                         f'{folder}/F3_{number:02d}{v.upper()}_{key}_{kind}')


def main():
    errors = []
    with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=out)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever,daemon=True).start()
        browser = pw.chromium.launch(executable_path=which('chromium'), args=['--disable-gpu'])
        for n in range(1, 7):
            page = browser.new_page(viewport={'width': 1200, 'height': 990})
            page.on('pageerror', lambda error: print(error,flush=True))
            page.on('console', lambda msg: print(msg.text,flush=True) if msg.type=='error' else None)
            page.goto(f'http://127.0.0.1:{server.server_port}/F3_Expressions_{n:02d}.html')
            page.wait_for_function('window.ready',timeout=25000)
            print(n,'loaded',flush=True)
            if 'review' in argv:
                if n==1:
                    page.screenshot(path='/tmp/headui.jpg',quality=95)
                save(page, """(() => {
                  const cv=canvas(1500,164),c=cv.getContext('2d')
                  c.fillStyle='#fbf0d4';c.fillRect(0,0,1500,164)
                  for(const v of ['a','b'])people.forEach((p,i)=>{
                    const x=(i+(v==='a'?0:5))*150
                    c.drawImage(render(i,v,0),200-p.cx+p.ear[0]-98,32+p.ear[1]-123,222,242,x,0,150,164)
                  })
                  return cv
                })()""",f'/tmp/faces{n}')
            errors.extend(check(page))
            if 'review' not in argv:
                export(page,n)
            page.close()
        browser.close()
        server.shutdown()
    assert not errors, errors
    print('Verified six offline pages and 300 expressions at both pitch limits.')


if __name__ == '__main__':
    main()
