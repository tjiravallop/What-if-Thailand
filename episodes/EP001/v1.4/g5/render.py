"""EP001 G5 worker. Absolute frame ranges, no shared cache or server."""
import argparse, base64, json, os, shutil, subprocess, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

D = Path(__file__).resolve().parent
A = D.parent / 'g4'
R = D.parents[3] / 'creative/pose_rig/output'
P = D / 'p0/review'
cuts = json.loads((A/'index.json').read_text())
timing = json.loads((D.parent/'boards/timing.json').read_text())
pilot = P/'EP001-G5-P0-1224-1464.mp4'
phone = P/'FAH-POV-1320-1371.mp4'


def data(path):
    kind = {'svg':'image/svg+xml','mp4':'video/mp4'}.get(path.suffix[1:], 'image/'+path.suffix[1:])
    return 'data:'+kind+';base64,'+base64.b64encode(path.read_bytes()).decode()


def plan():
    assert len(cuts)==len(timing)==38
    cursor=0
    for i,(r,c) in enumerate(zip(cuts,timing),1):
        assert c['shot'].endswith(r['key']) and c['start']==cursor==r['start']
        cursor=c['end']
        assert cursor==r['endExclusive']
        if r['p0']:
            assert 15<=i<=17 and pilot.is_file()
            continue
        file=A/r['stack']
        s=json.loads(file.read_text())
        assert (s['start'],s['endExclusive'],s['fps'])==(c['start'],cursor,24)
        if i in (4,6):
            # Keep waiting commuters on the pavement in both street views.
            queue=([(892,1150),(937,1228),(972,1306),(1000,1395),(1034,1490)]
                   if i==4 else [(944,963),(986,1048),(1030,1138)])
            for n,(x,y) in enumerate(queue,1):
                s['actors'][f'P7_{n}'].update(x=x,y=y)
        if i==29:
            s['actors']['BYSTANDER']['scale']=2.19
        if i==37:
            # A second commuter crosses after the red backpack clears the shot.
            s['actors']['BYSTANDER']['pair']='W05/T05'
        # The fully open door files in SH03 are edge-cropped. Start from
        # SH02's complete leaves and slide them to the approved SH03 positions.
        if i in (27,28):
            opened=A/cuts[27]['stack']
            if i==27:
                stage=json.loads(opened.read_text())
                s['layers']=stage['layers']
                s['actors']=stage['actors']
            closed=A/cuts[26]['stack']
            previous=json.loads(closed.read_text())
            # Carry the passengers on both sides of the glass across the cut.
            for name in ('FOCUS','G02','passenger','BYSTANDER'):
                s['actors'][name]=previous['actors'][name]
            del s['actors']['WAIT']
            waiting=next(l for l in previous['layers'] if l['id']=='BYSTANDER')
            s['layers']=[waiting if l['id']=='WAIT' else l for l in s['layers']]
            index=next(j for j,l in enumerate(s['layers']) if l['id']=='door_L')
            s['layers'][index:index]=[l for l in previous['layers'] if l['id'] in ('FOCUS','G02')]
            doors={l['id']:l for l in previous['layers']
                   if l['id'].startswith(('door_', 'platform_gate_'))}
            s['layers']=[doors.get(l['id'],l) for l in s['layers']]
            if i==27:
                gate=next(j for j,l in enumerate(s['layers']) if l['id']=='platform_gate_R')
                s['layers'].insert(gate+1,next(l for l in previous['layers'] if l['id']=='glass_tap'))
        assets={}
        for l in s['layers']:
            k=l['id']
            folder=file.parent
            if i in (27,28):
                folder=closed.parent if k in doors or k=='glass_tap' else opened.parent
            path=folder/l['file']
            if i==6 and k in ('far','traffic_mixed'):
                # The close crop cuts off the pavement. Reframe the same street from shot 04.
                street=A/cuts[3]['stack']
                path=street.parent/next(l['file'] for l in json.loads(street.read_text())['layers'] if l['id']==k)
                if k=='traffic_mixed':
                    l.update(x=-177,y=363,w=1122,h=1485)
            if k.startswith('camera_ui_'):
                path=A/'camera-ui'/(k[10:]+'.svg')
            if k.removesuffix('_back').removesuffix('_front') not in s['actors'] or i==21:
                assert path.is_file(),path
                assets[k]=path
        yield i,s,assets
    assert cursor==3480 and phone.is_file()


def launch(pw):
    b=pw.chromium.launch(headless=True,args=['--disable-gpu'],executable_path=os.getenv('CHROME') or shutil.which('chromium'))
    page=b.new_page()
    for f in [R/'f3-rig.js',R/'f3-wardrobe.js',D/'full.js']:
        page.add_script_tag(path=str(f))
    return b,page


def frames(page,i,s,assets,nums,test):
    page.evaluate('async p=>{window.paint=await prepare(p)}',dict(i=i,s=s,assets={k:data(v) for k,v in assets.items()}))
    # Decode just the reaction crop. Bundled Chromium need not support H.264.
    with tempfile.TemporaryDirectory() as scratch:
        if i==33:
            subprocess.run(['ffmpeg','-v','error','-i',str(phone),'-vf',
                            'format=rgb24,crop=504:896:0:243','-threads','1',
                            '-start_number','0',scratch+'/%d.png'],check=True)
        for n in nums:
            if i==33:
                idx=min(50,max(0,n-s['start']-10))
                page.evaluate("""async src=>{window.clip=new Image();clip.src=src;
                                await clip.decode()}""",data(Path(scratch)/f'{idx}.png'))
            yield base64.b64decode(page.evaluate('([f,t])=>paint(f,t)',[n,test]))


def encode(path,imgs):
    cmd=['ffmpeg','-v','error','-f','image2pipe','-framerate','24','-c:v','png','-i','pipe:0',
         '-an','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264',
         '-crf','16','-preset','fast','-threads','2','-colorspace','bt709','-color_primaries','bt709',
         '-color_trc','bt709','-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
        for image in imgs:
            enc.stdin.write(image)
        enc.stdin.close()
        if enc.wait(): raise RuntimeError(path)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--start',type=int,default=0)
    parser.add_argument('--end',type=int,default=3480)
    parser.add_argument('--dev',action='store_true')
    parser.add_argument('--join',action='store_true')
    parser.add_argument('--output',type=Path,default=D/'output')
    args=parser.parse_args()
    assert 0<=args.start<args.end<=3480
    shots=list(plan())
    out=args.output.resolve()
    out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out) as work:
        tmp=Path(work)
        if args.join:
            parts=[]
            for i,r in enumerate(cuts,1):
                if i in (16,17):continue
                file=pilot if i==15 else out/f"{r['start']}-{r['endExclusive']}.mp4"
                count=240 if i==15 else r['endExclusive']-r['start']
                check(file,count)
                parts.append("file '"+str(file).replace("'","'\\''")+"'")
            manifest=tmp/'parts.txt'
            manifest.write_text('\n'.join(parts))
            name='EP001-G5.mp4'
            subprocess.run(['ffmpeg','-v','error','-f','concat','-safe','0','-i',str(manifest),
                            '-c','copy','-movflags','+faststart',str(tmp/name)],check=True)
            check(tmp/name,3480)
            os.replace(tmp/name,out/name)
            return
        with sync_playwright() as pw:
            browser,page=launch(pw)
            for i,s,assets in shots:
                a=max(args.start,s['start']);b=min(args.end,s['endExclusive'])
                if a>=b:continue
                print(i,a,b,flush=True)
                if args.dev:
                    nums=sorted({a,(a+b)//2,b-1})
                    for n,img in zip(nums,frames(page,i,s,assets,nums,True),strict=True):
                        f=f'{i:02}-{n:04}.jpg'
                        (tmp/f).write_bytes(img)
                        os.replace(tmp/f,out/f)
                else:
                    name=f'{a}-{b}.mp4'
                    encode(tmp/name,frames(page,i,s,assets,range(a,b),False))
                    check(tmp/name,b-a)
                    os.replace(tmp/name,out/name)
            browser.close()


def check(path,count):
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
        'stream=width,height,avg_frame_rate,nb_frames','-of','json',str(path)]))
    v,=meta['streams']
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1080,1920,'24/1',count),path


if __name__=='__main__':
    main()
