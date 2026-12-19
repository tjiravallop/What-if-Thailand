"""Recompose from saved layers, compare timing and publish review material locally."""
from build import *
from PIL import Image
import hashlib,html
from urllib.parse import urlsplit
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
entries=[]
partial='--partial' in sys.argv
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--disable-gpu'],executable_path=os.getenv('CHROME') or shutil.which('chromium'))
    p=browser.new_page()
    def route(r):
        path=(D/urlsplit(r.request.url).path.lstrip('/')).resolve()
        if path.is_relative_to(D) and path.is_file():r.fulfill(path=str(path))
        else:r.fulfill(content_type='text/html',body='<meta charset=utf-8>')
    p.route('http://localhost/**',route)
    p.goto('http://localhost/')
    p.add_script_tag(content="""
    async function photo(src){let im=new Image;im.src=src;await im.decode();return im}
    async function rebuild([folder,layers]){
      let c=document.createElement('canvas');c.width=1080;c.height=1920
      const g=c.getContext('2d')
      for(let a of layers){
        let im=await photo(folder+'/'+a.file)
        if(im.width!==a.w||im.height!==a.h)throw Error(a.file)
        g.drawImage(im,a.x,a.y)
      }
      const pixels=g.getImageData(0,0,1080,1920).data
      for(let j=3;j<pixels.length;j+=4)if(pixels[j]<255)throw Error(folder+' alpha')
      return c.toDataURL('image/jpeg',.95).split(',')[1]
    }
    async function sheet([items,cols,w]){
      const h=w*16/9,c=document.createElement('canvas')
      c.width=cols*(w+10)+10;c.height=Math.ceil(items.length/cols)*(h+40)+10
      let g=c.getContext('2d')
      g.fillStyle='#101d2a';g.fillRect(0,0,c.width,c.height);g.imageSmoothingQuality='high'
      for(let [j,item] of items.entries()){
        let x=j%cols*(w+10)+10,y=Math.floor(j/cols)*(h+40)+10
        g.drawImage(await photo(item.preview),x,y,w,h)
        g.font='bold 14px monospace';g.fillStyle=item.p0?'#ffbb60':'#9befe5'
        g.fillText(item.key.replace('_','  '),x+3,y+h+21)
      }
      return c.toDataURL('image/jpeg',.94).split(',')[1]
    }""")
    for i,(row,t) in enumerate(zip(rows,timing),1):
        key=row['shot_id'][-9:];p0=i in (15,16,17)
        folder=('p0/' if p0 else 'shots/')+key
        f=D/folder/'stack.json'
        if not f.exists() and partial:continue
        a=json.loads(f.read_text())
        assert t['shot']==row['shot_id'] and (a['start'],a['endExclusive'])==(t['start'],t['end'])
        prev='p0/'+key+'.jpg' if p0 else folder+'/frame.jpg'
        if not p0:
            files=[j['file'] for j in a['layers']]
            assert len(files)==len(set(files)) and len(a['actors'])<=21
            if not partial:assert sorted(files)==sorted(z.name for z in f.parent.iterdir() if z.suffix in ('.webp','.png')),folder
            if not (D/prev).exists() or f.stat().st_mtime>(D/prev).stat().st_mtime or (not partial and '--changed' not in sys.argv):
                (D/prev).write_bytes(base64.b64decode(p.evaluate('rebuild',[folder,a['layers']])))
        assert Image.open(D/prev).size==(1080,1920)
        entries.append(dict(key=key,id=a['id'],preview=prev,stack=folder+'/stack.json',p0=p0,sha256=digest(D/prev),start=t['start'],endExclusive=t['end'],layers=len(a['layers']),plan=row['bg_plan'],cast=row['cast'],action=row['visual']))
    print(len(entries),sum(e['layers'] for e in entries))
    if not partial:
        assert len(entries)==len(timing)==len(rows)==38 and entries[0]['start']==0 and entries[-1]['endExclusive']==3480 and all(a['endExclusive']==b['start'] for a,b in zip(entries,entries[1:]))
        (D/'index.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2)+'\n')
        (D/'overview.jpg').write_bytes(base64.b64decode(p.evaluate('sheet',[entries,6,288])))
        # Inspect the three SVGs at native size over the identical reaction crop.
        stack=json.loads((D/entries[32]['stack']).read_text())
        parts=[x for x in stack['layers'] if x['id'].startswith('POV_')]
        pic=p.evaluate('''async parts=>{
          const c=document.createElement('canvas');c.width=1080;c.height=1920
          const g=c.getContext('2d')
          for(const a of parts)g.drawImage(await photo('shots/SC11_SH01/'+a.file),(a.x-315)*2.4,(a.y-566)*2.4,a.w*2.4,a.h*2.4)
          for(const id of ['guides','focus','record'])g.drawImage(await photo('camera-ui/'+id+'.svg'),0,0)
          return c.toDataURL('image/jpeg',.95).split(',')[1]
        }''',parts)
        (D/'camera-ui/preview.jpg').write_bytes(base64.b64decode(pic))
        changed=[entries[j] for j in (0,1,2,9,32)]+[dict(key='FAH POV  /  UI',preview='camera-ui/preview.jpg')]
        (D/'revision.jpg').write_bytes(base64.b64decode(p.evaluate('sheet',[changed,3,432])))
    for i in range(0,len(entries),10):
        (C/f'review{i}.jpg').write_bytes(base64.b64decode(p.evaluate('sheet',[entries[i:i+10],5,216])))
    browser.close()
