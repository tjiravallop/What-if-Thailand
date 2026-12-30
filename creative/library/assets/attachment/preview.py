"""Use existing P9 build sources in memory. No writes to the rig."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,subprocess as sp,base64,os
os.chdir(Path(__file__).resolve().parent)
rig=Path('../../../pose_rig')
root=Path('../../../..')
def setup(pw):
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu'])
    p=b.new_page()
    p.on('pageerror',lambda e:print('JS',e))
    code=(rig/'build.mjs').read_text()
    src="const fs=require('fs');\n"+code[code.index('const read='):code.index("fs.writeFileSync('output/f3-rig")]+code[code.index('const sheets='):code.index("fs.writeFileSync('output/f3-wardrobe")]
    src+="process.stdout.write(code+'\\n;'+wardrobe.replace('/*P9*/[]',()=>JSON.stringify(portraits)).replace('/*FRONT*/{}',()=>JSON.stringify(front)))"
    bundle=sp.check_output(['node','-e',src],cwd=rig)
    p.route('http://localhost/**',lambda r:r.fulfill(body=bundle,content_type='text/javascript') if r.request.url.endswith('bundle.js') else r.fulfill(body='<script src="/bundle.js"></script>',content_type='text/html'))
    p.goto('http://localhost/')
    p.evaluate('F3Wardrobe.ready')
    for file in ['../../.agents/skills/wit-production/scripts/angle.js','p9/hands/hands.js','p9/motion/motion.js','p9/scenes/catalog.js','p9/scenes/actions.js','p9/scenes/drawing.js','p9/scenes/props.js']:
        p.add_script_tag(path=str(rig/file))
    return b,p

def media(p):
    import struct
    cat=json.loads((root/'.agents/skills/wit-stage-onescene/assets/catalog.json').read_text())
    assets={}
    for key in ['walkie_talkie','staff_lanyard_badge']:
        path=root/'.agents/skills/wit-stage-onescene'/cat['props'][key]['path']
        data=path.read_bytes()
        n=struct.unpack_from('<I',data,12)[0]
        gl=json.loads(data[20:20+n])
        def read(i):
            a=gl['accessors'][i]
            v=gl['bufferViews'][a['bufferView']]
            assert 'byteStride' not in v
            fmt={5123:'H',5125:'I',5126:'fff'}[a['componentType']]
            return struct.unpack_from('<'+fmt*a['count'],data,28+n+v.get('byteOffset',0)+a.get('byteOffset',0))
        meshes=[]
        for m in gl['meshes']:
            for prim in m['primitives']:
                col=gl['materials'][prim['material']]['pbrMetallicRoughness']['baseColorFactor']
                meshes.append([read(prim['attributes']['POSITION']),read(prim['indices']),'#'+''.join('%02x'%round(c**.45*255) for c in col[:3])])
        assets[key]=meshes
    bag=root/'episodes/EP001/v1.4/g4/p0/SC06_SH02/DAN_bag.png'
    p.evaluate("""async ([meshes,url])=>{window.meshes=meshes;window.bag=new Image();bag.src=url;await bag.decode()}""",[assets,'data:image/png;base64,'+base64.b64encode(bag.read_bytes()).decode()])

def reload(p):
    p.evaluate('(a)=>window.example=a',json.loads(Path('example.json').read_text()))
    for f in ['attachment.js','proof.js']:
        p.add_script_tag(path=f)

def render(p):
    import math
    pipes=[sp.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','24','-vcodec','mjpeg','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',name+'.mp4'],stdin=sp.PIPE) for name in ['preview','slow']]
    p.evaluate("""()=>{window.sheet=document.createElement('canvas');sheet.width=1296;sheet.height=2304}""")
    report=[]
    for i in range(3):
        for j in range(12):
            s=min(j,4)
            angle=None if j<4 else (j-4)*45
            frames=[]
            key=[36,34,31,36][j] if j<4 else 6
            for start in range(0,72 if j<4 else 24,12):
                batch=p.evaluate("""([i,s,a,n,key,t])=>Array.from({length:12},(_,k)=>{
                    let row=Proof.draw(i,s,n+k,a)
                    if(n+k===key)sheet.getContext('2d').drawImage(Proof.canvas,t%6*216,Math.floor(t/6)*384,216,384)
                    return [row,Proof.jpeg()]
                })""",[i,s,angle,start,key,i*12+j])
                for row,jpg in batch:
                    frames.append(row)
                    if row['f']==key: ref=jpg
                    data=base64.b64decode(jpg)
                    for repeat,pipe in enumerate(pipes,1):pipe.stdin.write(data*repeat)
            assert ref==p.evaluate('a=>{Proof.draw(...a);return Proof.jpeg()}',[i,s,key,angle])
            peak=max((round(math.dist(a['pos'],b['pos']),3),b['f']) for a,b in zip(frames,frames[1:]))
            report.append(dict(pair=row['pair'],motion=row['id'],angle=row['view'],count=len(frames),peakStepAndFrame=peak,
             maxOffset=round(max(r['delta'] or 0 for r in frames),3),
             maxContactError=round(max((r['contact'] for r in frames if r['contact']!=None),default=-1),3),
             face=[r['f'] for r in frames if r['faceRisk']],torso=[r['f'] for r in frames if r['torsoRisk']],
             phoneDrawErrors=[r['f'] for r in frames if s!=3 and r['draws']!=int(r['visible'])]))
        print('done',i,flush=True)
    for pipe in pipes:
        pipe.stdin.close()
        assert pipe.wait()==0
    Path('contact.jpg').write_bytes(base64.b64decode(p.evaluate("sheet.toDataURL('image/jpeg',.95).split(',')[1]")))
    Path('metrics.json').write_text(json.dumps(report,indent=1)+'\n')

if __name__=='__main__':
    with sync_playwright() as pw:
        b,p=setup(pw)
        media(p)
        reload(p)
        render(p)
        b.close()
