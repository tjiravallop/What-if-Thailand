"""Bundle the same browser artwork for offline review, layer export and MP4."""
import os, base64, json, subprocess as sp, sys, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
os.chdir(Path(__file__).resolve().parent)
out=Path('output/F3_Pilots')
out.mkdir(exist_ok=True, parents=True)
art=Path('../../../phase_05/f3_v3/art')
rig=Path('../../../pose_rig/output/f3-rig.js')
movies=['01_T15_right','02_T15_left','03_T17_follow','04_T17_T15']
if Path('shared/f3-rig.js').is_file():
    rig=Path('shared/f3-rig.js')
    art=Path('shared')
def bundle(studies=None):
    font=base64.b64encode((art/'Thai.ttf').read_bytes()).decode()
    license=(art/'Noto_font_license.txt').read_text()
    src=[rig.read_text(),'const CONFIG='+Path('motion.json').read_text()]
    src.extend(Path(f+'.js').read_text() for f in ['draw','train','rear','player'])
    if studies:
        src[-1]=src[-1].replace('/*STILLS*/[]',json.dumps(studies))
    html=Path('viewer.html').read_text().replace('FONTDATA',font).replace('/*SOURCES*/','\n;\n'.join(src))
    (out/'review.html').write_text(html+'\n<!--\n'+license+'\n-->')
def open_page(p):
    browser=p.chromium.launch(executable_path=shutil.which('chromium'),args=['--disable-gpu'])
    page=browser.new_page(viewport={'width':1366,'height':930})
    page.on('pageerror',lambda e:print('JS',e,flush=True))
    page.set_content((out/'review.html').read_text())
    page.evaluate('window.ready')
    return page
def get(page,i,f):
    return base64.b64decode(page.evaluate("([i,f])=>{render(i,f);return screenCanvas.toDataURL('image/jpeg',.957).split(',')[1]}",[i,f]))
def mobile(i):
    source=out.parent/(movies[i]+'.full.mp4')
    target=out/(movies[i]+'.mp4')
    sp.run(['ffmpeg','-v','error','-y','-i',str(source),'-an','-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-vcodec','libx264','-preset','fast','-crf','20','-maxrate','10M','-bufsize','14M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-movflags','+faststart',str(target)],check=True)
    print(target,flush=True)
def movie(page,i):
    frames=288 if i==3 else 144
    cmd=['ffmpeg','-loglevel','error','-y','-f','image2pipe','-vcodec','mjpeg','-framerate','24','-i','-','-an','-vcodec','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(out.parent/(movies[i]+'.full.mp4'))]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for f in range(frames):
            proc.stdin.write(get(page,i,f))
        proc.stdin.close()
        assert proc.wait()==0
    mobile(i)
if __name__=='__main__':
    bundle()
    with sync_playwright() as p:
        page=open_page(p)
        if 'test' in sys.argv:
            for i,frames in enumerate([[0,16,27,58,76,112,142],[0,49],[0,3,5,7,9,13,49,112,143],[128,136,140,144,148,154]]):
                for f in frames:
                    (out.parent/f'{i}_{f:03}.jpg').write_bytes(get(page,i,f))
        else:
            for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(4)):
                movie(page,i)
