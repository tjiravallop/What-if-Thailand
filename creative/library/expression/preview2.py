from render import setup, sync_playwright, out, sp, json, Path, base64
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu'])
    p=setup(b)
    for file in ['expression.js','demo.js','adaptive.js','compare2.js','adaptive-test.js']:
        p.add_script_tag(path=file)
    records=[]
    tests=p.evaluate('testFX')
    (out/'AdaptiveChecks.json').write_text(json.dumps(tests['checks'],indent=2)+'\n')
    proc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','24','-vcodec','mjpeg','-i','-','-an','-c:v','libx264','-preset','veryfast','-threads','2','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'Adaptive.mp4')],stdin=sp.PIPE)
    for j in range(18):
        rec=p.evaluate('phase2.start',j)
        records.append(rec)
        print(j,rec['panels'][3],flush=True)
        for f in range(0,60,10):
            for n,s in enumerate(p.evaluate('([j,f])=>Array.from({length:10},(_,i)=>phase2.frame(j,f+i))',[j,f])):
                data=base64.b64decode(s)
                if f+n==25 and j in [0,7,16]:
                    (out/f'Panel{j}.jpg').write_bytes(data)
                proc.stdin.write(data)
    proc.stdin.close()
    assert proc.wait()==0
    (out/'Decisions.json').write_text(json.dumps(records,indent=2)+'\n')
    from board import board
    board(p)
    b.close()
