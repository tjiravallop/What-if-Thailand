"""Integration check against a running lab.py live URL (local only)."""
import io
import json
import shutil
import sys
from urllib.request import urlopen
from urllib.error import HTTPError
from PIL import Image
from playwright.sync_api import sync_playwright


def run(url):
    def read(path):
        with urlopen(url+path, timeout=35) as response:
            return response.read()

    shots = json.loads(read('shots'))
    assert len(shots) == 49 and shots[-1]['end'] == 3239
    for path in ['frame/-1', 'frame/3240', 'frame/1.png', 'live.py', 'shots/../motion.py']:
        try:
            read(path)
        except HTTPError as error:
            assert error.code == 404
        else:
            raise AssertionError(path)
    # Cross the plate change in both directions using distinct (uncached) frames.
    import numpy as np
    def pixels(f):
        return np.asarray(Image.open(io.BytesIO(read(f'frame/{f}'))), dtype=float)
    left, right, back, forward = map(pixels, (620, 626, 621, 627))
    distance = np.abs(left-right).mean()
    assert distance > 10
    assert np.abs(left-back).mean() < distance/2
    assert np.abs(right-forward).mean() < distance/2
    assert np.abs(pixels(3040)-pixels(3071)).mean() < 2
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'))
        for width, height in [(390,844), (1280,800), (320,568)]:
            p = browser.new_page(viewport=dict(width=width, height=height), has_touch=width<780)
            errors = []
            p.on('pageerror', lambda error: errors.append(str(error)))
            p.goto(url+'?f=623')
            def wait(f):
                p.wait_for_function("f=>document.getElementById('frame').textContent==='F'+f",arg=f)
            wait(623)
            assert p.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
            p.click('#next')
            wait(624)
            p.click('#prev')
            wait(623)
            if width < 780:
                p.select_option('#jump','5')
            else:
                p.locator('#list button').nth(5).click()
            wait(216)
            p.click('#forward')
            wait(288)
            p.click('#back')
            wait(216)
            p.evaluate("""() => {
                const el = document.querySelector('#seek')
                for(const n of [1199, 2064, 2222, 248, 244]){
                  el.value=n;el.dispatchEvent(new Event('input'))
                }
            }""")
            wait(244)
            assert "ข้อต่อ" in p.inner_text("#rigCheck")
            p.screenshot(path=f'/tmp/ep001-{width}.png')
            p.click('#play')
            p.wait_for_function("parseInt(document.querySelector('#seek').value)>244")
            p.click('#play')
            p.wait_for_timeout(550)
            before=p.input_value('#seek')
            p.wait_for_timeout(300)
            assert p.input_value('#seek')==before
            p.click('#loop')
            p.evaluate("""() => {
                const el=document.getElementById('seek')
                el.value=287;el.dispatchEvent(new Event('input'))
            }""")
            wait(287)
            p.click('#play')
            p.wait_for_function("Number(document.querySelector('#seek').value)<287")
            p.click('#play')
            assert not errors, errors
            print(width,'PASS', flush=True)
            p.close()
        browser.close()
    for s in shots:
        for f in (s['start'],s['end']):
            with Image.open(io.BytesIO(read(f'frame/{f}'))) as image:
                assert image.size == (540,960)
                image.verify()
    print('49 shot boundaries PASS')


if __name__ == '__main__':
    run(sys.argv[1].rstrip('/')+'/')
