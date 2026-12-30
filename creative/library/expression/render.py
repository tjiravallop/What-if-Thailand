from pathlib import Path
import os, subprocess as sp, base64, json, sys
from playwright.sync_api import sync_playwright
os.chdir(Path(__file__).resolve().parent)
rig=Path('../../pose_rig')
out=Path('review')
out.mkdir(exist_ok=True)

def setup(browser):
    p=browser.new_page()
    p.on('pageerror',lambda e:print('JS',e))
    # Reuse just the rig and wardrobe bundling steps in memory.
    code=(rig/'build.mjs').read_text()
    src="const fs=require('fs');\n"+code[code.index('const read='):code.index("fs.writeFileSync('output/f3-rig")]+code[code.index('const sheets='):code.index("fs.writeFileSync('output/f3-wardrobe")]
    src+="process.stdout.write(code+'\\n;'+wardrobe.replace('/*P9*/[]',()=>JSON.stringify(portraits)).replace('/*FRONT*/{}',()=>JSON.stringify(front)))"
    bundle=sp.check_output(['node','-e',src],cwd=rig)
    p.route('http://localhost/**',lambda r:r.fulfill(body=bundle,content_type='text/javascript') if r.request.url.endswith('bundle.js') else r.fulfill(body='<script src="/bundle.js"></script>',content_type='text/html'))
    p.goto('http://localhost/')
    p.evaluate('F3Wardrobe.ready')
    p.add_script_tag(path='../../../.agents/skills/wit-production/scripts/angle.js')
    return p

if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu'])
        p=setup(b)
        for file in ['expression.js','demo.js']:
            p.add_script_tag(path=file)
        for name in ['Faces','FX','Angles']:
            (out/(name+'.jpg')).write_bytes(base64.b64decode(p.evaluate('demo.gallery',name)))
        print(p.evaluate("demo.shot('W05/T05',2,'D',0,18)"))
        p.evaluate("""()=>{window.stats={count:0,lost:[],outside:[],noFace:[]};
        const old=WitExpression.draw
        WitExpression.draw=(c,a,q,f,t,u,m)=>{
          const r=old(c,a,q,f,t,u,m)
          stats.count++
          if(m!=='A'&&!r.painted)stats.noFace.push(stats.count)
          if(m==='D'&&q.emotionFX.length&&f>0&&f<35&&!r.placed.length)stats.lost.push(stats.count)
          for(const {x,y,n} of r.placed){
           if(Math.min(x,y,432-x,768-y)<n/2||Math.max(Math.abs(x-r.box.x),Math.abs(y-r.box.y))<n/2+r.box.r)stats.outside.push(stats.count)
          }
          return r
        }}""")
        def movie(name,total,continuous):
            dest=out/(name+'.mp4')
            proc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','24','-vcodec','mjpeg','-i','-','-an','-c:v','libx264','-preset','veryfast','-threads','2','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],stdin=sp.PIPE)
            for i in range(0,total,12):
                for data in p.evaluate('([n,flow])=>Array.from({length:12},(_,i)=>demo.play(n+i,flow))',[i,continuous]):
                    proc.stdin.write(base64.b64decode(data))
            proc.stdin.close()
            assert proc.wait()==0
        movie('Transition',252,True)
        movie('Silent',5184,False)
        qa=p.evaluate('stats')
        print({k:len(v) if isinstance(v,list) else v for k,v in qa.items()})
        (out/'checks.json').write_text(json.dumps(qa))
        trials=p.evaluate('Array.from({length:36},(_,i)=>{let t=demo.trial(i*144);return [t.pair,demo.names[t.i],demo.motions[t.i]]})')
        with (out/'AnswerKey.csv').open('w',encoding='utf-8-sig') as fh:
            print('trial,startSeconds,shot,pair,emotion,P9motion',file=fh)
            for j,(pair,name,motion) in enumerate(trials):
                print(j+1,j*6,['Close','Medium','Full'][j//12],pair,name,motion,sep=',',file=fh)
        b.close()
