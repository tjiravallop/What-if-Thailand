from build import *
from PIL import Image
import numpy as np
import hashlib
qa=out/'QA'
qa.mkdir(exist_ok=True)
def validate_movies():
    media=[]
    board=Image.new('RGB',(6*225,400*4),'#132438')
    for i,name in enumerate(movies):
        file=out/(name+'.mp4')
        info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))['streams']
        assert len(info)==1
        s=info[0]
        frames=288 if i==3 else 144
        assert s['codec_name']=='h264' and s['pix_fmt']=='yuv420p'
        assert (s['width'],s['height'],s['r_frame_rate'])==(1080,1920,'24/1')
        assert float(s['duration'])==frames/24 and int(s['nb_frames'])==frames
        data=file.read_bytes()
        assert 0<data.index(b'moov')<data.index(b'mdat')
        raw=sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(file),'-vf','scale=225:400','-pix_fmt','rgb24','-f','rawvideo','-'])
        img=np.frombuffer(raw,np.uint8).reshape(-1,400,225,3)
        assert len(img)==frames
        deltas=np.abs(np.diff(img.astype(np.int16),axis=0)).mean((1,2,3))
        assert np.min(deltas)>0.1
        for j,f in enumerate(([0,13,34,71,103,139],[0,16,49,69,113,141],[0,12,33,75,107,143],[123,135,139,143,148,158])[i]):
            board.paste(Image.fromarray(img[f]),(225*j,i*400))
        media.append(dict(file=file.name,frames=frames,seconds=frames/24,sha256=hashlib.sha256(data).hexdigest(),
                          min_delta=float(min(deltas)),peak_delta=float(max(deltas)),peak_at=int(deltas.argmax()+1)))
    board.save(qa/'frames.jpg',quality=93)
    return media

def browser_qa():
    errors=[]
    with sync_playwright() as p:
        page=open_page(p)
        page.on('pageerror',lambda e:errors.append(str(e)))
        assert page.evaluate('!!window.ready')
        for w,h in [(1366,930),(375,812)]:
            page.set_viewport_size({'width':w,'height':h})
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            page.screenshot(path=str(qa/f'review-{w}.jpg'),full_page=True)
            for i,btn in enumerate(page.locator('nav button').all()):
                btn.click()
                page.locator('#next').click()
                assert page.evaluate('frame')==(1 if i<4 else 73)
                page.locator('#prev').click()
                page.locator('#bar').evaluate("e=>{e.value=58;e.dispatchEvent(new Event('input'))}")
                assert page.evaluate('frame')==58
        for i in range(page.locator('nav button').count()):
            page.locator('nav button').nth(i).click()
            page.evaluate("()=>{for(const b of toggles)b.checked=false;update()}")
            assert page.evaluate("()=>!c.getImageData(0,0,1080,1920).data.some(v=>v)")
            for name in ['person','near','mid','far']:
                # A moving foreground may be outside the frame. Select a crossing.
                f=[27,27,21,21,72,72][i]
                assert page.evaluate("""([name,f])=>{
                    frame=f;for(const b of toggles)b.checked=b.id===name;update()
                    return c.getImageData(0,0,1080,1920).data.some(v=>v)
                }""",[name,f]),(i,name)
            page.evaluate('()=>{for(const b of toggles)b.checked=true;update()}')
        page.locator('#play').click()
        page.wait_for_function('frame>0 && playing')
        page.locator('#play').click()
        assert not page.evaluate('playing')
        assert not errors,errors
        result=page.evaluate("""()=>{
          let slip=0,samples=0,lock=[null,null],peak=0
          for(let f=0;f<288;f++){
            let t=f/cfg.fps,u=t/period%1,m=F3Rig.sample('run',u)
            for(let j=0;j<2;j++){
              let toe=m.leg[j].toe,world=speed*t+toe.x
              if((u+j*.5)%1<=.34){
                if(lock[j]!=null)slip=max(slip,abs(world-lock[j]))
                lock[j]=world;samples++
                peak=max(peak,abs(toe.y))
              }else lock[j]=null
            }
          }
          return {samples,slip,peak,period,speed}
        }""")
        assert result['slip']<.001 and result['peak']<.001
        return result
if __name__=='__main__':
    assert '/*STILLS*/[]' not in (out/'review.html').read_text()
    report=dict(media=validate_movies(),rig=browser_qa(),viewports=[375,1366],
            pending=['2026 reference verification','location and rights','owner visual approval'])
    (qa/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
