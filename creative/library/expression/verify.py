from render import setup, sync_playwright, out, sp, json, Path
import jsonschema

schema=json.loads(Path('schema.json').read_text())
jsonschema.Draft202012Validator.check_schema(schema)
jsonschema.validate(json.loads(Path('example.json').read_text()),schema)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-gpu'])
    p=setup(b)
    for file in ['expression.js','demo.js']:
        p.add_script_tag(path=file)
    tests=p.evaluate("""()=>{
      const E=WitExpression, d=demo
      function ok(test,msg){if(!test)throw Error(msg)}
      function still(...args){d.shot(...args);return d.canvas.toDataURL()}
      let count=0, projections=0
      for(const pair of d.cast){
        const variants=new Set()
        for(let i=0;i<12;i++){
          const draw=f=>still(pair,i,'B',0,f)
          const a=draw(17)
          variants.add(a);draw(32);draw(2)
          ok(draw(17)===a,'seek '+i)
          ok(a!==still(pair,i,'A',0,17),'no expression '+i)
          const q=d.cue(i);q.emotionFX=[]
          ok(a===still(pair,i,'B',0,17,0,q),'B includes FX')
          count++
        }
        ok(variants.size===12,'collision')
        for(const view of [0,45,90,135,180,225,270,315]){
          const result=d.shot(pair,2,'D',1,16,view)
          ok(result.painted===(view===0),'face routing')
          if([135,180,225].includes(view))ok(!result.placed.length,'back')
          projections++
        }
      }
      for(const name of Object.keys(E.paths)){
        let q=d.cue(1);q.emotionFX=[{enabled:true,name,duration:22,color:'#FFE630'}]
        ok(d.shot(d.cast[0],1,'D',0,15,0,q).placed.length===1,name)
        ok(d.shot(d.cast[0],1,'D',0,22,0,q).placed.length===0,'duration')
        q.emotionFX[0].enabled=false
        ok(!d.shot(d.cast[0],1,'D',0,15,0,q).placed.length,'toggle')
      }
      const base=still(d.cast[0],0,'B',0,10)
      for(const key of ['mouth','sideGlance','tremble','browRaise','widen','squint','blink','gazeTarget']){
        const q=d.cue(0);q.micro={[key]:1}
        if(key==='blink')q.blink=[10]
        if(key==='gazeTarget')q.gazeTarget=[1,0]
        ok(still(d.cast[0],0,'B',0,10,0,q)!==base,key)
      }
      return {seekCases:count,views:projections,fxToggles:12,micro:8}
    }""")
    b.close()
print(tests)
for name,frames in [('Silent',5184),('Transition',252)]:
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out/(name+'.mp4'))]))['streams']
    assert len(streams)==1
    v=streams[0]
    assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(432,768,'24/1',frames)
    print(name,v['duration'])
checks=json.loads((out/'checks.json').read_text())
assert checks['count']==5436 and not checks['outside'] and not checks['noFace']
print('FX suppressed',len(checks['lost']))
