"""Build contact sheets and silent P6 review clips from the offline player."""
import base64
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
out = root/'output'
scenes = json.loads((root/'p6_scenes.json').read_text())
with sync_playwright() as api:
    browser = api.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':390,'height':844})
    errors = []
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((out/'F3_P6.html').read_text())
    page.evaluate('window.ready')
    assert not errors, errors
    if 'qa' in sys.argv:
        stats = page.evaluate("""()=>{
          if(document.documentElement.scrollWidth>390)throw Error('mobile overflow')
          for(const k in SCENES){
            load(k)
            for(const f of [0,.24,.5,.84,.99]){
              $('mirror').checked=false;render(f*duration)
              $('mirror').checked=true;render(f*duration)
            }
          }
          for(const preset of ['standard','steep','shallow']){
            $('bones').checked=true
            load('C','03/03A',preset);render(2.92)
          }
          $('bones').checked=false
          for(const opt of $('motion').options){
            $('motion').value=opt.value
            refresh(true)
            render(duration*.42)
          }
          for(const row of CATALOG){
            $('catalog').value=row.code;cue()
            if(row.status!=='deferred')$('cue').click()
          }
          let frames=0
          for(const i of [11,12,13,14,15]){
            const a=W.bind('W'+i,'T13')
            const seq=R.sequence({timeline:SCENES.A.actors[1].timeline,duration:8},a.options)
            for(const t of [1,3.65,6.59,7.62])for(const flip of [false,true])for(const face of W.expressions){
              a.draw(canvas.getContext('2d'),seq.sample(t).m,face,{x:540,y:1400,flip})
              frames++
            }
          }
          $('mirror').checked=false
          const start=performance.now()
          load('A');for(let i=0;i<192;i++)render(i/24)
          const swap=performance.now()
          load('A','03/03A');$('mirror').checked=true
          for(let i=0;i<192;i++)render(i/24)
          return {frames,first_ms:swap-start,recast_ms:performance.now()-swap}
        }""")
        assert not errors,errors
        print(stats)
        page.evaluate('render(0)')
        page.check('#slow')
        page.click('#play')
        page.wait_for_timeout(300)
        page.click('#play')
        assert 0 < page.evaluate('time') < 1
        page.click('#next')
        page.click('#prev')
        assert not errors, errors
        browser.close()
        sys.exit()
    def jpeg(t):
        data = page.evaluate("t=>{render(t);return canvas.toDataURL('image/jpeg',.96).split(',')[1]}", t)
        return base64.b64decode(data)
    for key, row in scenes.items():
        if 'pack' in sys.argv or (len(sys.argv)>2 and key not in sys.argv[2:]):
            continue
        page.select_option('#scene',key)
        n = row['duration']*24
        if 'movie' in sys.argv:
            with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','24','-vcodec','mjpeg','-i','-','-pix_fmt','yuv420p','-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-movflags','+faststart',str(out/f'P6{key}.mp4')],stdin=subprocess.PIPE) as enc:
                for i in range(n):
                    enc.stdin.write(jpeg(i/24))
                enc.stdin.close()
                assert enc.wait()==0
        sheet = Image.new('RGB',(1080,320))
        for i in range(6):
            frame = Image.open(io.BytesIO(jpeg((n-1)*i/120)))
            sheet.paste(frame.resize((180,320)),(i*180,0))
        sheet.save(out/f'P6{key}.jpg',quality=92)
        print(key,flush=True)
    assert not errors,errors
    browser.close()

if ('movie' in sys.argv and len(sys.argv)==2) or 'pack' in sys.argv:
    def ff(*args):
        subprocess.run(['ffmpeg','-v','error','-y',*args],cwd=out,check=True)

    (out/'P6list.txt').write_text(''.join(f"file 'P6{k}.mp4'\n" for k in scenes))
    ff('-f','concat','-safe','0','-i','P6list.txt','-c','copy','-movflags','+faststart','F3_P6_Review.mp4')
    ff('-i','P6A.mp4','-vf','scale=720:1280,setpts=4*PTS','-r','6','-c:v','libx264',
       '-crf','17','-preset','fast','-threads','3','-movflags','+faststart','P6A_Slow.mp4')
    turn = '+'.join(f'eq(n,{i})' for i in (102,114,125,136,142,149,157,167))
    ff('-i','P6A.mp4','-vf',f"select='{turn}',scale=360:640,tile=4x2",
       '-frames:v','1','-q:v','2','P6A_Turn.jpg')
