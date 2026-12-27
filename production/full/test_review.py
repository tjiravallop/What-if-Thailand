"""Check the standalone R02 review in Chromium with networking disabled."""
from playwright.sync_api import sync_playwright
from production.lib.utils import find_chromium
from .check import test_review
from .master import CP2
from .director import save


def check():
    errors = []
    with sync_playwright() as api:
        browser = api.chromium.launch(executable_path=find_chromium(), args=['--disable-gpu'])
        page = browser.new_page(viewport={'width':1280,'height':900}, offline=True)
        page.set_default_timeout(90000)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('requestfailed',lambda r:errors.append(r.url[:100]))
        page.set_content((CP2/'P8_Review_R02.html').read_text())
        page.evaluate('ready')
        page.wait_for_function("studio.track.readyState>=2")
        assert page.evaluate('studio.track.duration') == 48
        page.evaluate('studio.seek(8)')
        assert not page.is_visible('#caption')
        page.click('#compare')
        assert page.is_visible('#caption') and page.evaluate('studio.track.muted')
        page.click('#compare')
        assert not page.is_visible('#caption')
        page.uncheck('#sound')
        assert page.evaluate('studio.track.muted')
        page.check('#sound')
        assert not page.evaluate('studio.track.muted')
        page.evaluate('studio.seek(138)')
        page.click('#play')
        page.wait_for_function("document.querySelector('#meta').textContent.startsWith('S02')")
        page.wait_for_function("studio.track.currentTime>6.2")
        page.click('#play')
        assert page.evaluate('studio.track.paused')
        page.evaluate('studio.choose(7)')
        page.evaluate('studio.seek(65)')
        page.screenshot(path=CP2/'review_desktop.png')
        page.set_viewport_size({'width':375,'height':812})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=CP2/'review_mobile.png',full_page=True)
        page.set_viewport_size({'width':1280,'height':900})
        page.evaluate('studio.seek(137)')
        page.click('#play')
        page.wait_for_function("studio.track.paused && document.querySelector('#scrub').value==='143'")
        page.evaluate('studio.choose(0)')
        test_review(page)
        browser.close()
    if errors:
        raise RuntimeError(errors)
    save(CP2/'review_qa.json',dict(offline=True, widths=[375,1280], seconds=48, errors=errors,
         checks=['timed subtitles','toggle R01/R02','mute','next shot','last frame',
                 'pin','JSON round trip','revision mismatch','0.25x / 0.5x / 1x / 2x']))
    print('R02 review OK')


if __name__=='__main__':
    check()
