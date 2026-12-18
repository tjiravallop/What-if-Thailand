"""EP001 V2. Render one interval, test frames, or the six assembly parts."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
import shutil, threading, base64, subprocess, sys, os, json

root = Path(__file__).resolve().parent
out = root/'output'/'v2'
out.mkdir(parents=True,exist_ok=True)
args = sys.argv[1:]

# Boundaries in seconds, matching the part names consumed by assemble.sh.
if args[:1] == ['--jobs']:
    if len(args) < 2:
        sys.exit('usage: render.py --jobs N [START CUT ... END]')
    jobs = int(args[1])
    cuts = list(map(int, args[2:])) if args[2:] else [0, 27, 31, 65, 84, 127, 135]
    if (jobs < 1 or len(cuts) < 2 or cuts[0] < 0 or cuts[-1] > 135
            or any(a >= b for a, b in zip(cuts, cuts[1:]))):
        sys.exit('Use positive jobs and increasing whole seconds within 0..135')

    def render_part(start, end):
        subprocess.run([sys.executable, str(root/'render.py'), str(start), str(end)], check=True)

    with ThreadPoolExecutor(max_workers=min(jobs, len(cuts)-1)) as pool:
        # Consume results so any failed process fails the batch.
        list(pool.map(render_part, cuts, cuts[1:]))
    sys.exit(0)

if not args or (args[0] != 'test' and len(args) != 2):
    sys.exit('usage: render.py START END | test [SECONDS ...] | --jobs N [START CUT ... END]')
if args[0] != 'test':
    start, end = map(int, args)
    if not 0 <= start < end <= 135:
        sys.exit('Expected 0 <= START < END <= 135')

@contextmanager
def atomic_output(target):
    """Keep partial files private and rename on the same filesystem after success."""
    with TemporaryDirectory(dir=target.parent) as folder:
        temp = Path(folder)/target.name
        yield temp
        temp.replace(target)

subs = []
for line in (root/'captions.txt').read_text(encoding='utf-8').splitlines():
    t,caption=line.split(' ',1)
    subs.append([float(t), caption.split('|')])
def stamp(t):
    m,s=divmod(round(t*1000),60000)
    return f'00:{m:02}:{s//1000:02},{s%1000:03}'
with atomic_output(out/'EP001.srt') as tmp, tmp.open('w', encoding='utf-8') as f:
    for i,(a,lines) in enumerate(subs):
        cue_end=subs[i+1][0] if i+1<len(subs) else 134.93
        print(i+1,stamp(a)+' --> '+stamp(cue_end),'\n'.join(lines),'',file=f,sep='\n')
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
with ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root.parent))) as srv,sync_playwright() as pw:
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    br=pw.chromium.launch(headless=True, executable_path=os.getenv('CHROME') or shutil.which('chromium'),args=['--disable-gpu'])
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
        if (root/(name+'.js')).exists():page.add_script_tag(path=str(root/(name+'.js')))
    with atomic_output(root/'output'/'contacts.json') as tmp:
        tmp.write_text(json.dumps(page.evaluate('cues')), encoding='utf-8')
    def capture(i):
        return base64.b64decode(page.evaluate('i=>episode(i)',i))
    if args[0]=='test':
        page.evaluate('cv.width=540;cv.height=960')
        for t in args[1:]:
            with atomic_output(out/f'check{float(t):06.2f}.jpg') as tmp:
                tmp.write_bytes(capture(round(float(t)*24)))
    else:
        dest=out/f'part{start:03}-{end:03}.mp4'
        with atomic_output(dest) as tmp, subprocess.Popen(['ffmpeg','-v','error','-y','-threads','1','-framerate','24','-f','image2pipe','-c:v','mjpeg','-i','pipe:0','-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','3','-crf','17','-preset','veryfast','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(tmp)],stdin=subprocess.PIPE) as enc:
            for i in range(start*24,end*24):
                enc.stdin.write(capture(i))
                if i%120==119:print(i+1,flush=True)
            enc.stdin.close()
            if enc.wait():raise RuntimeError('encode')
    br.close()
    srv.shutdown()
