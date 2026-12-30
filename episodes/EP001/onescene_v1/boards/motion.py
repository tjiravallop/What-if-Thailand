"""Per-shot motion workprint. Run via stills.py motion [shot numbers]."""
import subprocess,base64,os

def render(p,here,root,rows,locked,frames,args):
 dest=root/'motion_pass'
 dest.mkdir(exist_ok=True)
 script='\n'.join((here/file).read_text() for file in ('stage.js','grip.js','motion.js'))
 p.evaluate('(s)=>{window.movie=Function(s+";return movieFrame")()}',script)
 order=list(map(int,args)) if args else list(range(1,50))
 # Feed inserts use frames from this same pass.
 for n in [29,3]:
  if n in order:order.remove(n);order.insert(0,n)
 for n in order:
  shot=rows[n-1]
  start,end=shot['f0'],shot['f1']+1
  target=dest/f'S{n:02}.mp4'
  tmp=dest/f'.S{n:02}.{os.getpid()}.mp4'
  if target.exists() and not args:continue
  print('start',n,flush=True)
  encode=['-an','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-threads','2',str(tmp)]
  cmd=['ffmpeg','-loglevel','error','-y']
  if n in locked:
   subprocess.run(cmd+['-ss',str(start/24),'-i',str(root/'input/orig.mp4'),'-frames:v',str(end-start)]+encode,check=True)
  else:
   for key,i in [('guard',29),('drop',3)]:
    path=dest/(key+'.jpg')
    if n in [22,23,27] and path.exists():
     p.evaluate('async ([k,s])=>{let a=img[k]=new Image();a.src="data:image/jpeg;base64,"+s;await a.decode()}',[key,base64.b64encode(path.read_bytes()).decode()])
   enc=subprocess.Popen(cmd+['-framerate','24','-f','image2pipe','-vcodec','mjpeg','-i','-']+encode,stdin=subprocess.PIPE)
   try:
    for f in range(start,end,6):
     chunk=p.evaluate('([i,f,l,r])=>Array.from({length:l},(_,k)=>movie(i,f+k,r))',[n,f,min(end-f,6),frames[n-1]])
     for j,data in enumerate(chunk):
      raw=base64.b64decode(data)
      enc.stdin.write(raw)
      if n in [3,29] and f+j==frames[n-1]:
       (dest/('drop.jpg' if n==3 else 'guard.jpg')).write_bytes(raw)
   finally:
    enc.stdin.close()
    if enc.wait():raise RuntimeError('encode failed')
  tmp.replace(target)
  print('done',n,flush=True)
