"""Per-shot motion workprint. Run via stills.py motion [shot numbers]."""
import subprocess,base64,os,json,hashlib

def render(p,here,root,rows,locked,frames,args):
 lab=os.environ.get('WIT_LAB')
 options=json.loads(lab or '{}')
 dest=root/('production_lab/clips' if lab else 'motion_pass04')
 if 'variant' in options:
  import re
  if not re.fullmatch('variant-[a-z0-9_]+',options['variant']):raise ValueError('Invalid variant')
  dest=root/'production_lab'/options['variant']/'clips'
 if options.get('studio'):
  if 'variant' not in options:raise ValueError('Studio tests require isolated output')
  p.add_script_tag(content=(here.parents[3]/'.agents/skills/wit-production/scripts/explainer/studio.js').read_text())
 # Run label and face probes with the existing dry pass as well as standalone QA.
 p.evaluate('o=>window.labOptions=o',dict(options,readcheck=True) if options.get('dry') else options)
 dest.mkdir(parents=True,exist_ok=True)
 lib=root/'input/creative/library'
 terrain=subprocess.check_output(['git','show','ba19f6cd8a1ffb466824b275fde8d96dbcafd986:creative/library/terrain/terrain_adapter.js'],cwd=here,text=True)
 for source in [(lib/'motion/adapter.js').read_text(),terrain,(lib/'expression/expression.js').read_text()]:
  p.add_script_tag(content=source)
 p.evaluate('s=>{const module={exports:{}};Function("module","require",s)(module,{});window.flow=module.exports}',(lib/'motion/interaction2/flow.cjs').read_text())
 if options.get('dry'):
  p.add_script_tag(content=(here.parents[3]/'.agents/skills/wit-production/scripts/explainer/readcheck.js').read_text())
 script='\n'.join((here/file).read_text() for file in ('stage.js','grip.js','motion.js','opening.js','lab.js'))
 p.evaluate('(s)=>{window.movie=Function(s+";window.stats=()=>({issues:Array.from(issues.values()),joints,labelCoverage,faceMasks});return movieFrame")()}',script)
 order=list(map(int,args)) if args else list(range(1,50))
 # Feed inserts use frames from this same pass.
 for n in [29,3,14,13]:
  if n in order:order.remove(n);order.insert(0,n)
 if options.get('probe'):
  from lab import benchmark
  benchmark(p,frames)
  return
 if options.get('dry'):
  coverage={}
  for n in order:
   if n in locked or n in (2,47):continue
   row=rows[n-1]
   last=24 if n==1 else row['f1']+1
   p.evaluate('window.castSeen={}')
   p.evaluate('([i,f,e,r])=>{for(;f<e;f++)movie(i,f,r)}',[n,row['f0'],last,frames[n-1]])
   coverage[row['id']]=last-row['f0']
  report=p.evaluate('stats()')
  report['coverage']=coverage
  report['skipped']=[rows[i-1]['id'] for i in order if rows[i-1]['id'] not in coverage]
  name='readcheck.json' if options.get('readcheck') else 'preflight.json'
  (dest.parent/name).write_text(json.dumps(report,indent=2))
  print('preflight',sum(coverage.values()),report['joints'],len(report['issues']))
  return
 for n in order:
  shot=rows[n-1]
  start,end=shot['f0'],shot['f1']+1
  target=dest/f'S{n:02}.mp4'
  tmp=dest/f'.S{n:02}.{os.getpid()}.mp4'

  p.evaluate('window.castSeen={}')
  print('start',n,flush=True)
  encode=['-an','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-threads','2',str(tmp)]
  cmd=['ffmpeg','-loglevel','error','-y']
  dependency={1:13,2:13,47:14,22:3,23:3,27:29}.get(n)
  if dependency:
   source=dest/f'S{dependency:02}.mp4'
   digest=hashlib.sha256(source.read_bytes()).hexdigest()
  if n in (2,47):
   # 36..47 use the actual contact in 684..695. Slip, catch, then scrub back.
   if n==2:
    vf=("trim=start_frame=36:end_frame=60,setpts=PTS-STARTPTS,"
        "split=2[full][back];[back]reverse,trim=end_frame=12,setpts=PTS-STARTPTS[rev];"
        "[full][rev]concat=n=2:v=1:a=0,crop=154:274:208:'380+130*min(1,max(0,(n-11)/10))',scale=540:960,fps=24")
    subprocess.run(cmd+['-i',str(source),'-vf',vf,'-frames:v',str(end-start)]+encode,check=True)
   else:
    # Repeat the actual final decoded frame. Filter timestamps can duplicate F741 instead.
    raw=cmd+['-ss',str(28/24),'-i',source,'-frames:v','7','-pix_fmt','yuvj420p','-f','rawvideo','-']
    frames7=subprocess.check_output(raw)
    size=540*960*3//2
    if len(frames7)!=7*size:raise ValueError('short S14 replay')
    subprocess.run(cmd+['-f','rawvideo','-pix_fmt','yuvj420p','-s','540x960','-r','24','-i','-']+encode,
                   input=frames7+frames7[-size:]*41,check=True)
  elif n in locked:
   subprocess.run(cmd+['-ss',str(start/24),'-i',str(root/'input/orig.mp4'),'-frames:v',str(end-start)]+encode,check=True)
  else:
   if n in [22,23,27]:
    key,index=('guard',68) if n==27 else ('drop',42)
    data=subprocess.check_output(cmd+['-ss',str(index/24),'-i',source,'-frames:v','1','-f','image2pipe','-vcodec','png','-'])
    p.evaluate('async ([k,s])=>{let a=img[k]=new Image();a.src="data:image/png;base64,"+s;await a.decode()}',[key,base64.b64encode(data).decode()])
   enc=subprocess.Popen(cmd+['-framerate','24','-f','image2pipe','-vcodec','mjpeg','-i','-']+encode,stdin=subprocess.PIPE)
   try:
    for f in range(start,24 if n==1 else end,6):
     chunk=p.evaluate('([i,f,l,r])=>Array.from({length:l},(_,k)=>movie(i,f+k,r))',[n,f,min(end-f,6),frames[n-1]])
     for data in chunk:
      raw=base64.b64decode(data)
      enc.stdin.write(raw)
    if n==1:
     # Finish the whip on the twelve frames leading directly into S02.
     enc.stdin.flush()
     subprocess.run(cmd+['-ss','1','-i',source,'-frames:v','12','-vf','crop=404:718:68:126,scale=540:960','-f','image2pipe','-vcodec','mjpeg','-q:v','2','-'],stdout=enc.stdin,check=True)
   finally:
    enc.stdin.close()
    if enc.wait():raise RuntimeError('encode failed')
  meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames,avg_frame_rate,duration','-of','json',tmp]))['streams'][0]
  if int(meta['nb_frames'])!=end-start or meta['avg_frame_rate']!='24/1' or abs(float(meta['duration'])*24-(end-start))>.01:
   raise ValueError((n,meta,end-start))
  tmp.replace(target)
  provenance={'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'cast':p.evaluate('window.castSeen')}
  if dependency:provenance['source']=digest
  elif n in locked:provenance['source']='orig.mp4'
  target.with_suffix('.json').write_text(json.dumps(provenance))
  print('done',n,flush=True)
