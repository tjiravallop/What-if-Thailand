"""Internal EP001 experiment. Does not publish, synthesize speech or update approvals."""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
# Catalog, setup and standalone previews also work without the EP001 asset tree.
if __name__=='__main__' and sys.argv[1:2]==['explainer']:
    bridge=Path(__file__).resolve().parents[4]/'.agents/skills/wit-production/scripts/explainer/bridge.py'
    raise SystemExit(subprocess.call([sys.executable,bridge,*sys.argv[2:]]))

import numpy as np
from rig_guard import scripts, stamp, ORIGINAL, verify
from stills import root, here, rows, art, mot, plan, rig, lib, engine

work=root/'production_lab'
clips=work/'clips'
base=root/'motion_pass04'
approved=root/'shared/downloads/EP001_V51_MotionPass04_Guide.mp4'
parents={1:13,2:13,47:14,22:3,23:3,27:29}
def save(path,obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2))
    tmp.replace(path)

def hashof(data):
    if isinstance(data,Path):
        return hashlib.sha256(data.read_bytes()).hexdigest()
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()

def benchmark(page,frames):
    report=page.evaluate("""async ref=>{
      const gl=renderer.getContext(), debug=gl.getExtension('WEBGL_debug_renderer_info')
      const device=debug?gl.getParameter(debug.UNMASKED_RENDERER_WEBGL):'unknown'
      const config={codec:'vp8',width:540,height:960,bitrate:4000000,framerate:24}
      const result={device,webcodecs:false,hardwareVerified:false}
      if(!window.VideoEncoder||!(await VideoEncoder.isConfigSupported(config)).supported)return result
      let chunks=[], decoded=0
      const fail=e=>{throw e}
      const enc=new VideoEncoder({output:c=>chunks.push(c),error:fail})
      enc.configure(config)
      window.castSeen={}
      const samples=[]
      for(let f=2616;f<2640;f++)samples.push(await createImageBitmap(movie(41,f,ref)))
      let start=performance.now()
      for(let i=0;i<24;i++){
        const frame=new VideoFrame(samples[i],{timestamp:Math.round(i*1e6/24)})
        enc.encode(frame,{keyFrame:i===0});frame.close()
      }
      await enc.flush(); enc.close()
      const ms=performance.now()-start
      const dec=new VideoDecoder({output:v=>{decoded++; v.close()},error:fail})
      dec.configure({codec:'vp8'})
      for(const c of chunks)dec.decode(c)
      await dec.flush();dec.close()
      const box=document.createElement('canvas');box.width=540;box.height=960
      const ctx=box.getContext('2d')
      for(const [i,key] of [[0,'first'],[23,'last']]){
        ctx.drawImage(samples[i],0,0)
        result[key]=box.toDataURL('image/png').split(',')[1]
      }
      samples.forEach(s=>s.close())
      return {...result,webcodecs:true,decoded,ms,bytes:chunks.reduce((n,c)=>n+c.byteLength,0)}
    }""",frames[40])
    import base64
    for k in ['first','last']:
        if k in report:(work/(k+'.png')).write_bytes(base64.b64decode(report.pop(k)))
    save(work/'probe.json',report)
    print(report)

def browser(options,shots=()):
    subprocess.run([sys.executable,here/'stills.py','motion',*map(str,shots)],
                   env=dict(os.environ,WIT_LAB=json.dumps(options)),check=True)

def timings(folder,groups):
    result={}
    for key,take in plan['takes'].items():
        if not take['spokenText']:continue
        path=folder/(key+'.wav')
        if not path.exists():
            result[key]={'status':'missing'}
            continue
        words=groups.get(key,take['spokenText'].split())
        if not words or any(not w.strip() for w in words) or ''.join(''.join(words).split())!=''.join(take['spokenText'].split()):
            raise ValueError('text differs '+key)
        raw=subprocess.check_output(['ffmpeg','-v','error','-i',path,'-ac','1','-ar','24000','-f','f32le','-'])
        samples=np.frombuffer(raw,np.float32)
        energy=np.sqrt(np.mean(np.pad(samples,(0,-len(samples)%240)).reshape(-1,240)**2,axis=1))
        activity=np.flatnonzero(energy>max(.001,energy.max()*.065))
        if not len(activity):
            result[key]={'status':'silent'}
            continue
        weights=np.cumsum([len(w) for w in words])
        cuts=[0]
        gaps=np.flatnonzero(np.diff(activity)>=8)+1
        # Map each pause to its nearest boundary once. Reserve marked silences.
        aims=[round(len(activity)*w/weights[-1]) for w in weights[:-1]]
        anchors={}
        for g in gaps if aims else []:
            j=min(range(len(aims)),key=lambda j:abs(aims[j]-g))
            if abs(aims[j]-g)<len(activity)*.18 and abs(aims[j]-g)<abs(anchors.get(j,-len(activity))-aims[j]):
                anchors[j]=int(g)
        for j,w in enumerate(words[1:]):
            if (key,w.startswith('บางจาก'),w.startswith('คุณ')) in [('V51_S34',True,False),('V51_S48',False,True)] and len(gaps):
                anchors[j]=int(max(gaps,key=lambda g:activity[g]-activity[g-1]))
        for j,weight in enumerate(weights[:-1]):
            aim=round(len(activity)*weight/weights[-1])
            cuts.append(max(cuts[-1],anchors.get(j,aim)))
        cuts.append(len(activity))
        def frame(i):return take['f0']+round(i*.24)
        spans=[dict(text=w,start=frame(activity[a]),end=frame(activity[b-1]+1),
                    onset='pause' if a in gaps else 'estimate') for w,a,b in zip(words,cuts,cuts[1:]) if b>a]
        result[key]=dict(status='listen',frames=len(samples)/1000,groups=spans,
                         overflow=len(samples)>1000*(take['f1']-take['f0']+1),sha256=hashof(path))
        if key in ('V51_S34','V51_S48'):
            word,goal=('บางจาก',2064) if key.endswith('34') else ('คุณ',3132)
            onset=next((s['start'] for s in spans if s['text'].startswith(word)),None)
            result[key]['estimatedOffset']=None if onset is None else onset-goal
            if goal==3132:
                result[key]['pauseClear']=len(samples)>=60000 and not np.any((activity>=200)&(activity<250))
    save(work/'timing.json',result)
    return result

def closure(ids):
    return set(ids)|{i for i,p in parents.items() if p in ids}

def catalog(options,voice):
    arts=json.loads((art/'ep001_shot_asset_manifest.json').read_text())['shots']
    files=[here/name for name in ('stage.js','grip.js','motion.js','lab.js','motion.py','stills.py')]
    scripts(rig)
    verify(root/'input/orig.mp4', ORIGINAL)
    files+=[mot/'onescene.mjs',rig/'output/f3-rig.js',rig/'output/f3-wardrobe.js',here.parents[3]/'.agents/skills/wit-production/scripts/angle.js',
            lib/'bts_layout.js',lib/'bts_stage.js',engine/'glb_loader.js',lib/'vendor/three.min.js',
            rig/'p9/hands/hands.js',here.parents[3]/'creative/pose_rig/p9/motion/motion.js',rig.parent/'environments/stage_25d_art/p3/MATERIAL_LIBRARY.json']
    files+=[root/'input/creative/library'/f for f in ('motion/adapter.js','expression/expression.js','motion/interaction2/flow.cjs')]
    files.extend(sorted(p for p in art.rglob('*') if p.suffix in ('.png','.glb','.js')))
    common=hashof([hashof(p) for p in files]+[os.getenv('WIT_GPU','0')])
    scene=hashof(here/'opening.js')
    from stills import locked,frames
    legacy=hashof(root/'input/orig.mp4')
    film={'fps':24,'internalOnly':True,'commercialLicenseApproved':False,'shots':{}}
    shots=film['shots']
    if len(arts)!=len(rows) or len(rows)!=len(plan['shots']):raise ValueError('shot count')
    for i,(r,m,a) in enumerate(zip(rows,plan['shots'],arts),1):
        if not (r['id']==a['shotId']==m['id']==f'S{i:02}' and a['codeRange']==[m['start'],m['end']]==[r['f0'],r['f1']+1]):
            raise ValueError('timeline mismatch '+str(i))
        key=r['takeId']
        visuals={k:v for k,v in m.items() if k not in ('audioEvents','sfx')}
        signature=hashof([common,visuals,a,frames[i-1],options,scene if i in (1,6,7,8) else None,legacy if i in locked else None])
        shots[i]=dict(id=r['id'],frames=a['codeRange'],camera=r['camera'],visual=r['visual'],
            art=a,tracks=m['actors'],channels=m['channels'],audio=m['audioEvents'],take=key,
            speech=voice.get(key,{}),source=parents.get(i),visualKey=signature,
            approvedReference='3be4ec4' if i in (1,6,7,8) else None)
    for i,p in parents.items():
        shots[i]['visualKey']=hashof([shots[i]['visualKey'],shots[p]['visualKey']])
    save(work/'film.json',film)
    return shots

def reusable(n,key):
    file=clips/f'S{n:02}.mp4'
    meta=file.with_suffix('.json')
    if not file.exists() or not meta.exists():return False
    data=json.loads(meta.read_text())
    if not stamp(n).items() <= data.items():return False
    if data.get('key')!=key or data['sha256']!=hashof(file):return False
    if n in parents:
        parent=clips/f'S{parents[n]:02}.mp4'
        if not parent.exists() or data['source']!=hashof(parent):return False
    return True

def render(shots,options,dirty,workers):
    # Dynamic queue. Each browser receives only independent jobs in a wave.
    def batch(ids):
        start=time.monotonic()
        browser(options,ids)
        for n in ids:
            path=clips/f'S{n:02}.json'
            meta=json.loads(path.read_text())
            meta['key']=shots[n]['visualKey']
            save(path,meta)
        return dict(shots=ids,seconds=round(time.monotonic()-start,2))
    log=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for wave in [dirty-set(parents),dirty&set(parents)]:
            order=sorted(wave,key=lambda i:(-rows[i-1]['frames'],i))
            size=max(1,min(6,len(order)//workers))
            log+=list(pool.map(batch,[order[i:i+size] for i in range(0,len(order),size)]))
    save(work/'jobs.json',log)

def prepare_live():
    if hashof(root/'input/orig.mp4') != ORIGINAL:
        raise ValueError('Unexpected original cut')
    options = dict(lod=False, minute=None, variant='variant-live')
    shots = catalog(options, {})
    # Only transitions, replays and phone source clips require a video encoder.
    required = {1, 2, 47} | set(parents.values())
    dirty = closure({i for i in required if not reusable(i, shots[i]['visualKey'])}) & required
    if dirty:
        render(shots, options, dirty, 1)
    for i in required:
        if not reusable(i, shots[i]['visualKey']):
            raise ValueError(f'Invalid live source S{i:02}')
    browser(dict(options, live=True))


def preview(path):
    for label,start,end in [('hook',0,216),('contact',480,768),('reveal',2892,3240)]:
        target=work/(label+'.mp4')
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(start/24),'-i',path,
            '-t',str((end-start)/24),'-c:v','libx264','-preset','veryfast','-threads','2',
            '-crf','16','-c:a','aac','-movflags','+faststart',target],check=True)
        from assemble import probe
        v,a=probe(target,True)
        if int(v['nb_read_frames'])!=end-start:raise ValueError(label)

def partition(ids,nodes):
    # Keep each replay and its source together on the same VM.
    buckets=[set() for _ in range(nodes)]
    groups={}
    for i in sorted(ids):
        groups.setdefault(parents.get(i,i),set()).add(i)
    def cost(group):return sum(rows[i-1]['frames'] for i in group)
    for group in sorted(groups.values(),key=cost,reverse=True):
        min(buckets,key=cost).update(group)
    return buckets

def check_insert(folder,ids):
    from assemble import probe
    from stills import locked
    folder=folder.resolve()
    job=json.loads((folder/'job.json').read_text())
    video=folder/'video.mp4'
    n=next((i for i in ids if rows[i-1]['id']==job.get('shot')),None)
    if n is None or n in locked or n in parents or n in parents.values() or n in (6,7,8):
        raise ValueError('Choose a matching non-reference shot without replay dependencies')
    row=rows[n-1]
    qa=json.loads((folder/'readcheck.json').read_text())
    if job.get('source')=='wit-route' and job.get('cue',{}).get('keys')!=plan['shots'][n-1]['channels'].get('fingerStop'):
        raise ValueError('Stale station cue')
    if (job.get('action')!='preview' or not qa.get('passed') or not qa.get('aspects',{}).get('9:16',{}).get('passed') or
        job.get('target')!=qa.get('target') or job.get('fps')!=24 or
        job.get('sha256')!=hashof(video) or job.get('aspect')!='9:16' or
        job.get('start')!=row['f0'] or job.get('frames')!=row['frames']):
        raise ValueError('Mismatched insert, QA or digest')
    v,=probe(video,True)
    if (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_read_frames']))!=(
            'h264',540,960,'24/1',row['frames']):
        raise ValueError('Use a silent 540x960 Lab preview at 24 fps')
    return n,video


def trial(ids):
    from assemble import probe
    from guide import guide
    guide(clips)
    first,last=min(ids),max(ids)
    listing=clips/'trial.txt'
    listing.write_text(''.join(f"file 'S{i:02}.mp4'\n" for i in range(first,last+1)))
    target=work/f'trial-{first:02}-{last:02}.mp4'
    start=rows[first-1]['f0']
    count=rows[last-1]['f1']+1-start
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','1','-i',listing,
        '-ss',str(start/24),'-i',clips/'effects.wav','-t',str(count/24),'-c:v','copy',
        '-c:a','aac','-movflags','+faststart',target],check=True)
    v,a=probe(target,True)
    if int(v['nb_read_frames'])!=count or abs(float(a['duration'])-count/24)>.025:raise ValueError(target)
    print(target,count)

def main():
    global clips,work
    cli=argparse.ArgumentParser()
    cli.add_argument('task',choices=['live','plan','render','probe','audit','readcheck','review','assemble','preview','trial'])
    cli.add_argument('--minute',type=int,choices=range(1440),metavar='0..1439')
    cli.add_argument('--insert',type=Path,help='review directory from explainer preview (trial only)')
    cli.add_argument('--studio-light',action='store_true',help='isolated ACES + PMREM trial')
    cli.add_argument('--lod',action='store_true')
    cli.add_argument('--voice',type=Path,default=work/'voice')
    cli.add_argument('--groups',type=Path)
    cli.add_argument('--workers',type=int,default=1,choices=range(1,9))
    cli.add_argument('--shots',type=int,nargs='+')
    cli.add_argument('--video',type=Path,default=approved)
    cli.add_argument('--nodes',type=int,default=1)
    cli.add_argument('--node',type=int,default=0)
    args=cli.parse_args()
    if not 0<=args.node<args.nodes<=49:cli.error('node index out of range')
    if args.nodes>1 and args.task not in ('plan','render'):cli.error('partition only plan/render')
    opts=dict(lod=args.lod,minute=args.minute)
    if args.task=='live':
        if len(sys.argv)!=2:cli.error("live accepts no render overrides")
        work=work/'variant-live'
        clips=work/'clips'
        clips.mkdir(parents=True,exist_ok=True)
        prepare_live()
        return
    if args.insert or args.studio_light:
        if not args.shots or (args.task!='trial' and (args.insert or args.task!='readcheck')):
            cli.error('use trial --shots for inserts, trial/readcheck --shots for studio lighting')
        import tempfile
        work.mkdir(parents=True,exist_ok=True)
        work=Path(tempfile.mkdtemp(prefix='variant-',dir=work))
        clips=work/'clips'
        opts.update(variant=work.name,studio=args.studio_light)
    clips.mkdir(parents=True,exist_ok=True)
    task=args.task
    if task=='readcheck':
        selected=sorted(set(args.shots or range(1,50)))
        if not set(selected)<=set(range(1,50)):cli.error('shots must be 1..49')
        browser(dict(opts,dry=True,readcheck=True),selected)
        report=json.loads((work/'readcheck.json').read_text())
        print(work/'readcheck.json','review findings' if report['issues'] else 'no findings in measured areas')
        return
    if task=='probe':return browser(dict(opts,probe=True))
    if task=='preview':return preview(args.video)
    if task=='review':
        return subprocess.run([sys.executable,here.parents[3]/'.agents/skills/wit-motion-continuity/check.py',
             here.parent/'production/EP001_V5_1.json','--video',args.video,'--opening'],check=True)
    voice=timings(args.voice,json.loads(args.groups.read_text()) if args.groups else {})
    shots=catalog(opts,voice)
    wanted=set(args.shots or shots)
    if not wanted<=shots.keys():cli.error('shots must be 1..49')
    if task=='trial' and (not args.shots or max(wanted)-min(wanted)+1!=len(wanted)):
        cli.error('trial needs consecutive --shots')
    if task=='audit':return browser(dict(opts,dry=True),sorted(wanted))
    if args.insert:
        index,video=check_insert(args.insert,wanted)
        shutil.copyfile(video,clips/f'S{index:02}.mp4')
        save(work/'insert.json',dict(shot=index,sha256=hashof(video),source=str(video),approved=False))
        shots[index]['insertReviewOnly']=True
        save(work/'film.json',dict(fps=24,internalOnly=True,commercialLicenseApproved=False,shots=shots))
    dirty=closure({i for i,s in shots.items() if not s.get("insertReviewOnly") and not reusable(i,s['visualKey'])})
    selected=closure(wanted)
    selected.update(parents[i] for i in list(selected) if i in parents)
    selected=partition(selected,args.nodes)[args.node]
    print('Pending',sorted(dirty&selected),'reusable',len(shots)-len(dirty))
    if task in ('render','trial') and dirty&selected:
        browser(dict(opts,dry=True),sorted(dirty&selected))
        render(shots,opts,dirty&selected,args.workers)
    if task=='trial':trial(wanted)
    if task=='assemble':
        if dirty:cli.error('stale clips, render first')
        from assemble import assemble
        from guide import guide
        guide(clips)
        assemble(clips,work/'lab-review.mp4')

if __name__=='__main__':main()
