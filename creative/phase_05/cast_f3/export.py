"""Export the offline page using Playwright with Chromium. Run node pack.mjs first."""
from base64 import b64decode
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import which
from threading import Thread

from playwright.sync_api import sync_playwright

out = Path(__file__).resolve().parent / 'output'


def verify(page):
    page.set_viewport_size({'width': 360, 'height': 820})
    slider = page.locator('#item2 input')
    slider.fill('9')
    assert page.locator('#item2 .png').inner_text().endswith('03B_9deg')
    page.locator('#item2 .figure').click()
    assert page.locator('#item2 .png').inner_text().endswith('03Z')
    page.locator('#item2 .figure').click()
    page.locator('#sets button').nth(1).click()
    selected = page.locator('.btns button[aria-pressed=true]')
    assert selected.all_text_contents() == ['B'] * 5
    page.locator('#sets button').first.click()
    assert selected.all_text_contents() == ['B'] * 5
    assert slider.input_value() == '9'
    slider.fill('0')
    assert page.evaluate('document.documentElement.scrollWidth') <= 360
    results = page.evaluate("""() => cast.map(p=>{
      const pixels=b=>character(p,b).getContext('2d').getImageData(0,0,400,1080).data
      const a=pixels(false),b=pixels(true)
      const z=pixels('Z')
      let changed=0,edges=0,bottom=0,area=0,foot=0
      for(let i=0;i<a.length;i+=4){
        const x=(i>>2)%400,y=Math.floor(i/1600)
        if(z[i+3]>80){area++;foot=y}
        if(a[i+3]>80||b[i+3]>80||z[i+3]>80)if(x===0||x===399||y===0||y===1079)edges++
        if(a[i]!==b[i]||a[i+1]!==b[i+1]||a[i+2]!==b[i+2]||a[i+3]!==b[i+3]){
          bottom=y;changed++
        }
      }
      return {id:p.id,bottom,limit:p.ear[1]+125,changed,edges,area,foot}
    })""")
    assert len(results) == 30
    for r in results:
        assert r['area'] > 60000 and abs(r['foot'] - 1032) <= 2, r
        assert r['changed'] > 8500 and not r['edges'] and r['bottom'] < r['limit'], r


def export(page):
    def png(expression, name):
        data = page.evaluate('() => (' + expression + ').toDataURL()')
        (out / (name + '.png')).write_bytes(b64decode(data.split(',')[1]))

    study = (out.parent / 'angle-study.js').read_text(encoding='utf8')
    png('(' + study + ')()', 'F3_Angles')
    png('overview()', 'F3_Asok_60')
    png('overview(true)', 'F3_Asok_AZ')
    for button, size, count in [('portrait', '9x16', 8), ('wide', '16x9', 20)]:
        page.locator('#' + button).click()
        assert page.locator('#castlist').inner_text().startswith(str(count) + ' คน')
        for mode, suffix in [('human', ''), ('mixed', 'Mixed_'), ('outbreak', 'Z_')]:
            page.locator('#' + mode).click()
            assert page.locator('#' + mode).get_attribute('aria-pressed') == 'true'
            ids = page.locator('#castlist').inner_text()
            assert ('Z' in ids) == (mode != 'human')
            assert ('A' in ids) == (mode != 'outbreak')
            png("el('crowd')", 'F3_Asok_' + suffix + size)
    for group in reversed(range(6)):
        page.locator('#sets button').nth(group).click()
        for letter in ['Z', 'A', 'B']:
            page.locator('#all' + letter).click()
            assert page.locator('.btns button[aria-pressed=true]').all_text_contents() == [letter] * 5
            png("(() => {let cv=document.createElement('canvas');drawSheet(cv,state,active);return cv})()",
                f'F3_Cast_{group+1:02d}{letter}')
            for i in range(group*5, group*5+5):
                png(f'character(cast[{i}],state[{i}])', f'F3_{i+1:02d}{letter}')
    verify(page)


if __name__ == '__main__':
    handler = partial(SimpleHTTPRequestHandler, directory=out)
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(executable_path=which('chromium'), args=['--disable-gpu'])
        page = browser.new_page(viewport={'width': 1280, 'height': 1000})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(f'http://127.0.0.1:{server.server_port}/F3_Cast_90.html')
        page.wait_for_function('window.ready', timeout=60000)
        export(page)
        assert not errors, errors
        browser.close()
        server.shutdown()
        print('Verified 90 cutouts, 18 sheets, 6 scenes, two overviews and mobile controls.')
