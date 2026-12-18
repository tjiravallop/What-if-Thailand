"""Exercise the self-contained reviewer and capture the Checkpoint 1 proof only."""
import base64
import json
from production.lib.utils import find_chromium
import subprocess
from playwright.sync_api import sync_playwright
from .director import OUT, read, save

STARTS = [57, 58, 35, 57, 14, 33, 36, 43]


def frame(page, i):
    return base64.b64decode(page.evaluate("""i=>{
      studio.seek(i)
      return stageCanvas.toDataURL('image/jpeg',.94).split(',')[1]
    }""", i))


def test_review(page):
    page.locator('#next').click()
    page.locator('#stage').click(position={'x':100,'y':165})
    page.fill('#note','ตรวจมุมกล้อง')
    page.click('#add')
    page.locator('.ticks button').nth(1).click()
    page.click('#all')
    with page.expect_download() as download:
        page.click('#save')
    path = download.value.path()
    data = read(path)
    r = data['shots'][0]
    assert r['decision']==2 and data['shots'][1]['decision']==1
    note = r['notes'][0]
    assert note['frame']==1 and 0<note['pin']['x']<1
    page.locator('#notes button').last.click()
    page.set_input_files('#file', path)
    page.wait_for_function("document.getElementById('status').textContent.includes('นำเข้าคอมเมนต์แล้ว')")
    page.click('#next')
    page.locator('#notes button').first.click()
    assert page.input_value('#scrub')=='1' and page.is_visible('#pin')
    r['revision']='wrong revision'
    assert page.evaluate('d=>{try{studio.restore(d)}catch(e){return true}return false}',data)
    page.check('#cc')
    page.evaluate('studio.seek(50)')
    assert page.is_visible('#caption')
    page.uncheck('#cc')
    for rate in ['0.25×','0.5×','1×','2×']:
        page.select_option('#rate',rate)
        page.evaluate('studio.seek(1)')
        page.click('#play')
        page.wait_for_function("Number(document.getElementById('scrub').value)>1")
        page.click('#play')
    page.set_viewport_size({'width':375,'height':812})
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    page.set_viewport_size({'width':1280,'height':900})


def capture(page, errors):
    out=OUT/'frames'
    out.mkdir(exist_ok=True)
    page.set_content((OUT/'P8_Review.html').read_text(),timeout=90000)
    page.evaluate('ready')
    page.screenshot(path=OUT/'review.png')
    test_review(page)
    print('Review controls OK',flush=True)
    clip=OUT/'P8_motion.mp4'
    args=['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','24','-vcodec','mjpeg',
          '-i','-','-vf','scale=1080:1920:in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
          '-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-threads','4','-preset','veryfast',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(clip)]
    samples=[]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as encoder:
        for i,(b,start) in enumerate(zip(read(OUT/'board.json'),STARTS,strict=True)):
            page.evaluate('i=>studio.choose(i)',i)
            if i==2:
                assert page.evaluate('__SHOT.actors.length+__SHOT.crowdActors.length')==21
            for n in [0,72,143]:
                img=frame(page,n)
                (out/f"{b['id']}_{n:03}.jpg").write_bytes(img)
            assert frame(page,72)==(out/f"{b['id']}_072.jpg").read_bytes(), b['id']
            for n in range(start,start+24):
                encoder.stdin.write(frame(page,n))
            samples.append(dict(shot=b['id'],first=start,last=start+23))
            print(b['id'],'OK',flush=True)
    assert encoder.returncode==0 and not errors, errors
    stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',clip]))['streams'][0]
    assert (stream['width'],stream['height'],stream['nb_frames'],stream['r_frame_rate'])==(1080,1920,'192','24/1')
    save(OUT/'proof.json',dict(samples=samples,frames=24,clip_frames=192,replay='PASS',review='PASS',errors=errors))


if __name__=='__main__':
    with sync_playwright() as api:
        browser=api.chromium.launch(headless=True, executable_path=find_chromium(),args=['--disable-gpu'])
        page=browser.new_page(viewport={'width':1280,'height':900},offline=True)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('requestfailed',lambda r:errors.append(r.url[:120]))
        capture(page,errors)
        browser.close()
