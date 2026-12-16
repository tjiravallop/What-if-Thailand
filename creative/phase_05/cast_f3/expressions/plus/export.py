"""Build each standalone editor, then check and export the four extra expressions."""
from argparse import ArgumentParser
from base64 import b64decode
from contextlib import closing
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import which
from subprocess import run
from threading import Thread

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
out = root / 'plus' / 'output'
pages = {str(n): (root, f'F3_Expressions_{n:02d}.html') for n in range(1, 7)}
pages['C'] = (root / 'extras', 'F3_Crowd.html')
pages['T'] = (root / 'tourists', 'F3_Tourists.html')


def save(page, expr, target):
    target.parent.mkdir(exist_ok=True, parents=True)
    data = page.evaluate('() => (' + expr + ').toDataURL()')
    target.write_bytes(b64decode(data.split(',')[1]))


# Use each editor's existing rendering path, including the original body masks.
SETUP = """crowd => {
  window.lib = crowd ? looks.map((_,i)=>({
    id:code(i), bodies:outfits.map((_,b)=>b).filter(b=>compatible(i,b)),
    body:b=>bases[b], suit:b=>outfits[b].id, pivot:outfits[i],
    paint:(r,b,kind,a=0)=>actor(i,kind,{r,b,a})
  })) : ['a','b'].flatMap(v=>people.map((p,i)=>({
    id:idFor(i,v), bodies:[i], body:()=>base(i), suit:()=>p.id, pivot:p,
    paint:(r,b,kind,a=0)=>render(i,v,r,kind,a)
  })))
  window.table = j=>extraCatalog(crowd?j:(j?'b':'a'))
  window.review = () => {
    const grid=canvas(4*154,lib.length*152),c=grid.getContext('2d')
    c.fillStyle='#f2e7d1';c.fillRect(0,0,grid.width,grid.height)
    lib.forEach(({pivot:p,paint},j)=>{
      for(let r=5;r<9;r++){
        const a=paint(r,crowd?j:j%5,'full')
        c.drawImage(a,200-p.cx+p.ear[0]+p.offset[0]-109,32+p.ear[1]+p.offset[1]-121,
          236,236,(r-5)*154,j*152,152,152)
      }
    })
    return grid
  }
  return lib.map(l=>({id:l.id,suits:l.bodies.map(b=>[b,l.suit(b)])}))
}"""

CHECK = """() => {
  const faults=[]
  const alpha=(cv,h)=>cv.getContext('2d').getImageData(0,0,400,h).data
  for(const {id,bodies,body,paint} of lib){
    const bs=bodies.map(b=>alpha(body(b),640))
    for(let r=5;r<9;r++)for(const a of [0,12]){
      for(let n=-1;n<bodies.length;n++){
        const h=n<0?400:640
        const data=alpha(paint(r,bodies[Math.max(0,n)],n<0?'head':'layer',a),h)
        let area=0,edge=0,overlap=0
        for(let k=3;k<data.length;k+=4){
          if(data[k]<80)continue
          const x=(k>>2)%400,y=Math.floor((k>>2)/400)
          area++
          if(!x||!y||x===399||y===h-1)edge++
          if(n>=0&&bs[n][k]>80)overlap++
        }
        if(area<6000||edge||(n>=0&&overlap<80))
          faults.push([id,keys[r],a,n,area,edge,overlap])
      }
    }
  }
  return faults
}"""


def controls(page, crowd):
    page.set_viewport_size({'width': 360, 'height': 810})
    page.locator('#people button').last.click()
    assert page.locator('#faces button').count() == 9
    page.locator('#angle').fill('12')
    for r in range(5, 9):
        btn = page.locator('#faces button').nth(r)
        btn.click()
        assert btn.get_attribute('aria-pressed') == 'true'
        assert page.evaluate('document.documentElement.scrollWidth') <= 360
    with page.expect_download() as download:
        page.locator('#head').click()
    assert '_strain_head_12deg.png' in download.value.suggested_filename
    if crowd:
        page.locator('#mixMore').click()
        assert page.evaluate('new Set(groups[groupIndex()].map(i=>state[i].r)).size===4 && groups[groupIndex()].every(i=>state[i].r>=5)')
        page.locator('#mix').click()
        assert page.evaluate('groups[groupIndex()].every(i=>state[i].r<5)')
    page.locator('#reset').click()
    page.set_viewport_size({'width': 1200, 'height': 1000})


def export(page, cards, batch):
    keys = page.evaluate('keys.slice(5)')
    for j, card in enumerate(cards):
        who = card['id']
        if j % 5 == 0:
            name = who + '-' + cards[j+4]['id']
            save(page, f'table({j})', out / 'Sheets' / f'F3_{name}.png')
        for r, key in enumerate(keys, 5):
            b = card['suits'][0][0]
            save(page, f"lib[{j}].paint({r},{b},'head')", out / 'Heads' / f'F3_{who}_{key}_head.png')
            for b, suit in card['suits']:
                stem = who + ('_'+suit if batch in ('C','T') else '')
                save(page, f"lib[{j}].paint({r},{b},'layer')",
                     out / 'Layers' / suit / f'F3_{stem}_{key}_layer.png')
        for b, suit in card['suits']:
            if j == 0 or all(suit not in [s for _,s in prev['suits']] for prev in cards[:j]):
                save(page, f'lib[{j}].body({b})', out / 'Bodies' / f'F3_{suit}_base.png')


def process(browser, url, batch, preview):
    cwd, file = pages[batch]
    cmd = ['node', 'pack.mjs']
    if batch.isdigit():
        cmd.append(batch)
    run(cmd, cwd=cwd, check=True)
    with closing(browser.new_page()) as page:
        page.on('pageerror', lambda err: print(err, flush=True))
        page.on('console', lambda msg: print(msg.text, flush=True) if msg.type == 'error' else None)
        path = cwd / 'output' / file
        page.goto(url + path.relative_to(root).as_posix())
        page.wait_for_function("window.ready || !document.querySelector('#loading').textContent.startsWith('กำลัง')", timeout=45000)
        assert page.evaluate('!!window.ready'), page.locator('#loading').inner_text()
        crowd = batch in ('C', 'T')
        cards = page.evaluate(SETUP, crowd)
        controls(page, crowd)
        save(page, 'review()', out / 'Review' / f'{batch}.png')
        faults = page.evaluate(CHECK)
        if faults:
            raise ValueError(f'{batch} [id, expression, angle, outfit index, area, edges, overlap] {faults[:25]}')
        if not preview:
            export(page, cards, batch)
        print(batch, len(cards)*4, 'heads,', sum(len(c['suits'])*4 for c in cards),
              'layers passed both pitch limits', flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('groups', nargs='*', help='1 to 6, C or T. Default all groups.')
    parser.add_argument('--review', action='store_true', help='Check only, without individual PNG exports.')
    args = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=root)) as srv, sync_playwright() as pw:
        Thread(target=srv.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=which('chromium'), args=['--disable-gpu'])
        for batch in (args.groups or pages):
            process(browser, f'http://127.0.0.1:{srv.server_port}/', batch, args.review)
        browser.close()
        srv.shutdown()


if __name__ == '__main__':
    main()
