"""Render exactly what the offline reviewer shows, at reproducible sample times."""
import base64
from pathlib import Path
import shutil
import subprocess
import sys
from playwright.sync_api import sync_playwright

out = Path(__file__).resolve().parent / 'output'
with sync_playwright() as api:
    browser = api.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width': 1240, 'height': 900})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((out/'F3_P4.html').read_text())
    page.evaluate('window.ready')
    assert not errors, errors
    def frame(t):
        return base64.b64decode(page.evaluate("""t=>{
          render(t)
          return document.querySelector('canvas').toDataURL('image/jpeg',.94).split(',')[1]
        }""",t))
    for name in ('escape','fall','carry'):
        page.select_option('#preset',name)
        dur = page.evaluate('seq.duration')
        if 'movie' in sys.argv:
            cmd=['ffmpeg','-v','error','-y','-f','image2pipe','-vcodec','mjpeg','-framerate','24','-i','-',
                 '-an','-c:v','libx264','-threads','3','-crf','17','-preset','veryfast','-pix_fmt','yuv420p',
                 '-movflags','+faststart',str(out/f'P4_{name}.mp4')]
            with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
                for i in range(round(dur*24)):
                    proc.stdin.write(frame(i/24))
            assert proc.returncode==0
        times={'escape':[0,1.25,2.44,3.55,4.86,5.3,5.97,6.4,7.4,8.55,9.65,10.25,10.71,11.9],
               'fall':[1,2,3.4,4.42,5.32,6.2,6.87,7.19,7.47,7.8,8.7,9.7],
               'carry':[0,.95,2.26,3.7,4.98,5.9]}
        for i,t in enumerate(times[name]):
            (out/f'{name}{i:02}.jpg').write_bytes(frame(t))
    page.select_option('#preset','escape')
    for profile in page.locator('#profile option').all_text_contents():
        page.select_option('#profile',profile)
        for t in [1,3.5,5.99,8.2,10.42]:
            page.evaluate('render',t)
    for cid in [f'0{i}{v}' for i in range(1,6) for v in 'AB']+['hero']:
        page.select_option('#who',cid)
        page.locator('#mirror').click()
        page.evaluate('render',3.6)
    page.evaluate("load(presets.carry)")
    page.evaluate("render(3.7)")
    before = page.evaluate("shot.toDataURL()")
    page.locator("#lag").click()
    assert before != page.evaluate("shot.toDataURL()")
    page.locator("#lag").click()
    page.select_option("#preset","fall")
    page.select_option("#preset","escape")
    page.evaluate("""()=>{
      const raf=window.requestAnimationFrame
      try {
        window.requestAnimationFrame=()=>{}
        for(const speed of ['1','.25']){
          $('rate').value=speed
          seek(5.67)
          play(true)
          for(let i=0;i<24;i++)tick(last+1000/24)
          if(Math.abs(t-5.67-Number(speed))>1e-6)throw Error('Playback rate')
        }
      } finally {
        window.requestAnimationFrame=raf
        play(false)
        $('rate').value='1'
        seek(0)
      }
    }""")
    page.set_viewport_size({'width':375,'height':812})
    assert page.evaluate('document.documentElement.scrollWidth<=375')
    page.click('#next')
    page.click('#back')
    page.screenshot(path=out/'p4_mobile.png')
    assert not errors,errors
    print('Three sequences, eight profiles, both directions and mobile OK')
    browser.close()
