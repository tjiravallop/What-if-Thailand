"""Run in creative/ep001. python render.py test, python render.py 0 27 etc."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
import shutil, threading, base64, subprocess, sys, os

root = Path(__file__).resolve().parent
out = root/'output'/'v2'
out.mkdir(parents=True,exist_ok=True)
args = sys.argv[1:]
subs = []
for line in Path('captions.txt').read_text().splitlines():
    t,caption=line.split(' ',1)
    subs.append([float(t), caption.split('|')])
def stamp(t):
    m,s=divmod(round(t*1000),60000)
    return f'00:{m:02}:{s//1000:02},{s%1000:03}'
with (out/'EP001.srt').open('w') as f:
    for i,(a,lines) in enumerate(subs):
        end=subs[i+1][0] if i+1<len(subs) else 134.93
        print(i+1,stamp(a)+' --> '+stamp(end),'\n'.join(lines),'',file=f,sep='\n')
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root.parent))) as srv,sync_playwright() as pw:
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    br=pw.chromium.launch(executable_path=os.getenv('CHROME') or shutil.which('chromium'),args=['--disable-gpu'])
    page=br.new_page()
    page.on('pageerror',lambda ex:print(ex,flush=True))
    page.goto(f'http://127.0.0.1:{srv.server_port}/phase_05/motion_15/motion.html')
    page.evaluate('ready()')
    page.evaluate('async s=>{window.subs=s;window.asok=new Image();asok.src="../f3_v3/art/Asok.png";await asok.decode();await document.fonts.load("bold 30px Thai")}',subs)
    # Isolate the sheet's 'cast' array from the original zombie atlas of the same name.
    atlas=(root.parent/'phase_05/cast_f3/cast.js').read_text()
    page.add_script_tag(content='(()=>{'+atlas+'''
    const art=sets.map(s=>{
        const load=src=>{const i=new Image();i.src='../cast_f3/'+src;return i}
        return {a:load(s.a),b:load(s.b)}
    })
    window.loadLooks=async()=>{
        await Promise.all(art.flatMap(({a,b})=>[a.decode(),b.decode()]))
        window.looks=cast.map(p=>({...p,images:[character(p,false),character(p,true)]}))
    }
    })()''')
    page.evaluate("loadLooks()")
    for name in ['world','story','cut','players']:
        if Path(name+'.js').exists():page.add_script_tag(path=str(root/(name+'.js')))
    import json
    (root/'output'/'contacts.json').write_text(json.dumps(page.evaluate('cues')))
    def capture(i):
        return base64.b64decode(page.evaluate('i=>episode(i)',i))
    if args[0]=='test':
        page.evaluate('cv.width=540;cv.height=960')
        for t in args[1:]:
            (out/f'check{float(t):06.2f}.jpg').write_bytes(capture(round(float(t)*24)))
    else:
        start,end=map(int,args)
        dest=out/f'part{start:03}-{end:03}.mp4'
        with subprocess.Popen(['ffmpeg','-v','error','-y','-threads','1','-framerate','24','-f','image2pipe','-c:v','mjpeg','-i','pipe:0','-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','3','-crf','17','-preset','veryfast','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(dest)],stdin=subprocess.PIPE) as enc:
            for i in range(start*24,end*24):
                enc.stdin.write(capture(i))
                if i%120==119:print(i+1,flush=True)
            enc.stdin.close()
            if enc.wait():raise RuntimeError('encode')
    br.close()
    srv.shutdown()
