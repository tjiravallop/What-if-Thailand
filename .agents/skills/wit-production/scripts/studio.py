"""Local WIT episode tools. Run with --help."""
import argparse,base64,hashlib,json,mimetypes,os,re,shutil,subprocess as sp,tempfile
from pathlib import Path
from bundle import S,scenes,g4,rig,catalog
A=S/'assets'
def required(ok,msg):
    if not ok: raise ValueError(msg)
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))['streams']
def verify(path,n,w,final=False):
    streams=probe(path)
    v,=[q for q in streams if q['codec_type']=='video']
    required((v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(w,w*16//9,'24/1',n),path)
    if final:
        a,=[q for q in streams if q['codec_type']=='audio']
        required(a['channels']==2 and abs(float(a['duration'])-n/24)<.045,'audio duration or channels')
    sp.run(['ffmpeg','-v','error','-xerror','-i',path,'-f','null','-'],check=True)
def stamp(f):
    t=round(f*1000/24)
    return f'{t//3600000:02}:{t//60000%60:02}:{t//1000%60:02},{t%1000:03}'
def local(name):
    p=(D/name).resolve()
    required(p.is_relative_to(D) and p.is_file(),name)
    return p
def picture(k):
    if k in scenes:return A/(k+'.webp') if A.exists() else g4/(scenes[k]+'.webp')
    return local(k)
def write(name,text):
    p=T/name
    p.write_text(text,encoding='utf-8')
    p.replace(O/name)
def validate():
    required(ep['fps']==24 and shots,'24 fps, non-empty shots required')
    cat=json.loads((A/'catalog.json').read_bytes() if A.exists() else catalog())
    ids=set();f=0;subs=[];voices=[];timeline=[]
    for q in shots:
        k=q['id'];n=q['frames']
        required(re.fullmatch('[A-Za-z0-9_-]+',k) and k not in ids and type(n)==int and n>=2,k)
        ids.add(k)
        for key in ['bg','front']:
            if key in q:required(picture(q[key]).is_file(),q[key])
        for a in q['actors']:
            if a.get('rig')=='p9':
                infected=a.get('zombie') or '/Z' in a.get('pair','') or a['motion'] in ('chase','stagger','lunge')
                if 'face' in a:
                    required(a['face'] in (['infected'] if infected else cat['faces']),a)
                if a.get('pair') and '/Z' not in a['pair']:
                    required(not a.get('zombie') and a['motion'] not in ('chase','stagger','lunge'),'Use a Z head for infected motion')
                required((a['pair'] in cat['pairs'] if a.get('pair') else a['head'] in ('nok','fon','chai') and a['outfit'] in ('crew','office','win')) and a['motion'] in 'idle look walk run sprint turn stop lookBack trip fall crawl rise stagger chase lunge'.split(),a)
                required(a['scale']>0 and a.get('depth',1)>0 and all(isinstance(a[k],(int,float)) for k in ('angle','x','y')),a)
                required(a.get('camera','fixed') in ('fixed','front','follow','side','shoulder','pov'),a)
                continue
            required(a['pair'] in cat['pairs'] and a['motion'] in cat['motions'] and a['face'] in cat['faces']+['infected'],a)
            required(a['scale']>0 and all(isinstance(a[key],(float,int)) for key in ['x','y']),a)
        text=q.get('text','')
        if text:
            voices.append(f"{k}.wav / {q['speaker']} / {n/24:.2f} s\nStyle instructions\n{q.get('style','')}\nText\n{text}")
        cc=q.get('captions',[[0,n,text]] if text else [])
        end=0
        for start,stop,line in cc:
            required(type(start)==type(stop)==int and end<=start<stop<=n and line.strip() and len(line.splitlines())<=2 and '\n\n' not in line and not any(c in line for c in '{}\\'),k+' subtitle')
            subs.append(f'{len(subs)+1}\n{stamp(f+start)} --> {stamp(f+stop)}\n{line}\n\n')
            end=stop
        timeline.append(dict(id=k,start=f,end=f+n));f+=n
    for track in ep.get('tracks',[]):
        required(type(track['at'])==int and 0<=track['at']<f and sum(k in track for k in ['file','beep','fx'])==1,track)
        if 'beep' in track:required(type(track['beep'])==int and 0<track['beep']<=f-track['at'],track)
    write('captions.srt',''.join(subs))
    write('voices.txt','\n\n'.join(voices))
    write('timeline.json',json.dumps(timeline,indent=2))
    print(len(shots),'shots',f,'frames',f/24,'seconds',len(voices),'voice cues')
    return f
def video():
    from playwright.sync_api import sync_playwright
    js=S/'scripts/stage.js'
    libs=[(A if A.exists() else rig/'output')/k for k in ['f3-rig.js','f3-wardrobe.js']]
    libs.append(S/'scripts/angle.js')
    h=hashlib.sha256()
    for file in libs+[js]:h.update(file.read_bytes())
    with sync_playwright() as pw:
        browser=pw.chromium.launch(headless=True,args=['--disable-gpu'],executable_path=os.getenv('CHROME') or shutil.which('chromium'))
        page=browser.new_page()
        for file in libs:page.add_script_tag(path=str(file))
        offset=0;clips=[]
        for q in shots:
            n=q['frames'];lo=max(0,args.start-offset);hi=min(n,args.end-offset);offset+=n
            if hi<=lo:continue
            images={}
            for k in [q['bg']]+([q['front']] if 'front' in q else []):
                file=picture(k)
                images[k]='data:'+mimetypes.guess_type(file)[0]+';base64,'+base64.b64encode(file.read_bytes()).decode()
            vis={k:q[k] for k in ['frames','actors','bg','front','zoom','focus','pan'] if k in q}
            digest=h.copy();digest.update(json.dumps([vis,images,w,lo,hi],sort_keys=True).encode())
            name=q['id']+'-'+digest.hexdigest()[:20]+'.mp4'
            cache=O/name;clips.append(name)
            if cache.exists():
                try:verify(cache,hi-lo,w);print('reuse',name);continue
                except (ValueError,sp.CalledProcessError,KeyError):pass
            print('render',name,flush=True)
            page.evaluate(js.read_text(),dict(shot=q,images=images,width=w))
            with sp.Popen(['ffmpeg','-v','error','-framerate','24','-f','image2pipe','-c:v','png','-i','-','-an','-c:v','libx264','-threads','2','-crf','16','-preset','fast','-pix_fmt','yuv420p',T/name],stdin=sp.PIPE) as enc:
                for i in range(lo,hi):enc.stdin.write(base64.b64decode(page.evaluate('(n)=>frameAt(n)',i)))
                enc.stdin.close();required(enc.wait()==0,name)
            verify(T/name,hi-lo,w);(T/name).replace(cache)
        browser.close()
    (T/'parts').write_text(''.join("file '../"+c+"'\n" for c in clips))
    dest=movie if args.start==0 and args.end==total else f'part-{args.start}-{args.end}.mp4'
    sp.run(['ffmpeg','-v','error','-f','concat','-safe','0','-i',T/'parts','-c','copy',T/dest],check=True)
    verify(T/dest,args.end-args.start,w);(T/dest).replace(O/dest)
def finish():
    from sound import assemble
    verify(O/movie,total,w)
    assemble(D,ep,local,T/'mix.wav',total,args.guide)
    vf=[]
    if (O/'captions.srt').stat().st_size:
        required('Noto Sans Thai' in sp.check_output(['fc-list',':lang=th','family'],text=True),'Install Noto Sans Thai')
        vf=['-vf',"subtitles=captions.srt:force_style='FontName=Noto Sans Thai,FontSize=12,Bold=-1,Outline=1,Shadow=0,MarginV=52,MarginL=12,MarginR=12'"]
    sp.run(['ffmpeg','-v','error','-i',movie,'-i',T/'mix.wav',*vf,'-c:v','libx264','-crf','17','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-movflags','faststart',T/review],cwd=O,check=True)
    verify(T/review,total,w,True)
    (T/'mix.wav').replace(O/('guide.wav' if args.guide else 'mix.wav'))
    (T/review).replace(O/review)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('command',choices=['init','plan','video','finish','qc'])
    p.add_argument('directory',type=Path)
    p.add_argument('--guide',action='store_true',help='skip all speech for a guide with music or tracks')
    p.add_argument('--full',action='store_true')
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--end',type=int)
    args=p.parse_args()
    review='guide.mp4' if args.guide else 'review.mp4'
    D=args.directory.resolve()
    if args.command=='init':
        D.mkdir(parents=True,exist_ok=False)
        shutil.copy(S/'templates/episode.json',D)
        (D/'voice').mkdir()
    ep=json.loads((D/'episode.json').read_text(encoding='utf-8-sig'))
    shots=ep['shots'];w=1080 if args.full else 540
    O=D/'output'/str(w);O.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=O) as tmp:
        T=Path(tmp)
        total=validate()
        args.end=total if args.end is None else args.end
        required(0<=args.start<args.end<=total,'invalid frame range')
        key=hashlib.sha256((S/'scripts/stage.js').read_bytes())
        key.update((S/'scripts/angle.js').read_bytes())
        for lib in ['f3-rig.js','f3-wardrobe.js']:
            key.update(((A if A.exists() else rig/'output')/lib).read_bytes())
        for q in shots:
            key.update(json.dumps({k:q[k] for k in ['frames','actors','bg','front','zoom','focus','pan'] if k in q},sort_keys=True).encode())
            for k in ['bg','front']:
                if k in q:key.update(picture(q[k]).read_bytes())
        movie='silent-'+key.hexdigest()[:16]+'.mp4'
        if args.command=='video':video()
        if args.command=='finish':finish()
        if args.command=='qc':
            verify(O/review,total,w,True)
            sp.run(['ffmpeg','-hide_banner','-nostats','-i',O/review,'-vn','-af','ebur128=peak=true','-f','null','-'],check=True,stderr=(T/'levels.txt').open('w'))
            print((T/'levels.txt').read_text().split('Summary:')[-1])
        print(O)
