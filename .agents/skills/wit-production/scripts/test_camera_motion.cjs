const {test}=require('node:test')
const assert=require('node:assert/strict')
const C=require('./camera_motion.js')
const World=require('./world_motion.js')
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-7,a+' != '+b)
const people=[
  {id:'hero',height:1.65,at:[0,0,0]},
  {id:'friend',height:1.72,at:[0,0,2]}
]
function plan(opts,sample=()=>people) {
  return C.compile({frames:73,camera:{target:'hero',...opts}},sample)
}
function safety(result) {
  const {head,eyePx}=result
  assert.ok(head.x0>=119.999 && head.x1<=900.001)
  assert.ok(head.y0>=179.999 && head.y1<=1020.001)
  assert.ok(eyePx[1]>=580 && eyePx[1]<=720)
  assert.ok(result.key.eye[1]>0)
}

test('dolly in/out and full-body protection at extreme distances',()=>{
  for(const [from,to] of [[1.5,.2],[.2,1.5]]){
    const at=plan({preset:'dolly',from,to,framing:'full',shake:'run'})
    assert.equal(at(0).pixelsPerMetre<at(72).pixelsPerMetre,from>to)
    for(let f=0;f<=72;f++){
      safety(at(f))
      assert.ok(C.project(at(f).key,[0,0,0])[1]<=1860.001)
    }
  }
})
test('tracking follows Phase 3A waypoints in world space without mutating motion',()=>{
  const move=World.compile({frames:73,actors:[{...people[0],motion:'walk',strideM:1,
    waypoints:[{f:32,at:[1,0,2]},{f:72,at:[2,0,1]}]}]})
  const at=plan({preset:'tracking',side:'left'},f=>[{...move(f)[0],height:1.65}])
  const first=at(0).key.eye
  for(let f=72;f>=0;f--){
    const root=move(f)[0].at
    const result=at(f)
    safety(result)
    near(result.key.eye[0]-first[0],root[0])
    near(result.key.eye[2]-first[2],root[2])
    near(C.project(result.key,[root[0],1.65*.91,root[2]])[0],395)
  }
})
test('orbit passes signed 90 degrees and returns after a full revolution',()=>{
  const at=plan({preset:'orbit',arc:-360})
  const start=at(0).key, end=at(72).key
  start.eye.forEach((n,i)=>near(n,end.eye[i]))
  near(at(36).key.eye[2],-start.eye[2])
  near(plan({preset:'orbit',arc:-90})(72).key.eye[0],-start.eye[2])
})
test('two OTS sides keep near actor at edge even for a diagonal pair',()=>{
  const nearActor={...people[1],at:[1.5,0,1]}
  for(const side of ['left','right']){
    const at=plan({preset:'ots',side,shoulder:'friend',shake:'walk'},()=>[people[0],nearActor])
    for(let f=0;f<=72;f++){
      safety(at(f))
      const projected=C.project(at(f).key,nearActor.at)
      near(projected[0],side==='left'?-80:1160)
    }
  }
})
test('closeup tracks measured eyes and protects head during surprise impulse',()=>{
  const at=plan({preset:'closeup',shake:'shock',trigger:9,side:'right'},
    f=>[{...people[0],eyes:[.1,1.5-f*.005,.07]}])
  for(let f=0;f<=72;f++){
    const res=at(f)
    safety(res)
    const p=C.project(res.key,[.1,1.5-f*.005,.07])
    near(p[0],res.eyePx[0]); near(p[1],res.eyePx[1])
  }
  assert.ok(at(9).adjusted)
  assert.notEqual(at(11).eyePx[1],at(0).eyePx[1])
})
test('safe framing agrees with independent Three.js projection and reverse seeks',()=>{
  // Only the test uses the already vendored math library. No WebGL context.
  const T=require('./vendor/three.min.js')
  for(const height of [1.05,1.63,2.02]) for(const preset of ['tracking','dolly','orbit','closeup']){
    for(const shake of ['steady','walk','run','shock']){
      const at=plan({preset,shake,side:'right',yaw:320,arc:180,from:1.8,to:.3},
        ()=>[{...people[0],height}])
      const seq=Array.from({length:73},(_,f)=>at(f))
      for(let f=72;f>=0;f--){
        const result=at(f)
        assert.deepEqual(result,seq[f])
        safety(result)
        const {key}=result
        const camera=new T.PerspectiveCamera(key.fovY,9/16,.05,100)
        camera.position.set(...key.eye)
        camera.lookAt(...key.target)
        camera.updateMatrixWorld()
        const p=new T.Vector3(0,height*.91,0).project(camera)
        near((1+p.x)*540,result.eyePx[0])
        near((1-p.y)*960,result.eyePx[1])
      }
    }
  }
})
test('bad config, ambiguous actor, impossible OTS and bad frames fail closed',()=>{
  for(const bad of [{preset:'pan'},{preset:'ots'},{preset:'orbit',arc:Infinity},
    {preset:'dolly',to:0},{preset:'tracking',shake:'oops'},{preset:'tracking',fovY:180}])
    assert.throws(()=>plan(bad),RangeError)
  const at=plan({preset:'tracking'})
  for(const f of [-1,.2,73]) assert.throws(()=>at(f),RangeError)
  for(const cast of [[],[people[0],people[0]],[{...people[0],height:0}]])
    assert.throws(()=>plan({preset:'tracking'},()=>cast)(0),RangeError)
  assert.throws(()=>plan({preset:'ots',side:'right',shoulder:'friend'},
    ()=>[people[0],{...people[1],at:[0,0,0]}])(0),/separated actors/)
})

test('tracking leads the projected travel, with explicit overrides and yaw fallback',()=>{
  for(const dir of [-1,1]){
    const sample=f=>[{...people[0],at:[dir*f/24,0,0]}]
    const at=plan({preset:'tracking'},sample)
    for(const f of [0,24,72]){
      const x=540-dir*129.6
      near(at(f).eyePx[0],x)
      near(C.project(at(f).key,[dir*f/24,1.65*.91,0])[0],x)
    }
    near(plan({preset:'tracking',yaw:180},sample)(24).eyePx[0],540+dir*129.6)
    near(plan({preset:'tracking',side:'center'},sample)(24).eyePx[0],510)
    const facing=plan({preset:'tracking'},()=>[{...people[0],yaw:90*dir}])
    near(facing(0).eyePx[0],540-dir*129.6)
  }
  const turn=plan({preset:'tracking'},f=>[{...people[0],at:[-Math.abs(f-36),0,0]}])
  near(turn(36).eyePx[0],510)
  for(let f=33;f<=40;f++){
    const delta=turn(f).eyePx[0]-turn(f-1).eyePx[0]
    assert.ok(delta>0 && delta<=40)
  }
})

test('FPS uses eye position and actor heading, 3PS follows from behind',()=>{
  for(const yaw of [0,45,90,135,180,225,270,315]){
    const read=f=>[{...people[0],yaw,eyes:[0,1.5,0]}]
    const fps=plan({preset:'fps'},read)(0)
    assert.equal(fps.hideActor,'hero')
    assert.equal(fps.head,null)
    near(fps.key.eye[1],1.5)
    const a=yaw*Math.PI/180
    near(fps.key.target[0],Math.sin(a))
    near(fps.key.target[2],Math.cos(a))
    const follow=plan({preset:'3ps'},read)(0)
    near(follow.eyePx[0],1080*.34)
    near(follow.eyePx[1],700)
    assert.ok(follow.key.eye[0]*Math.sin(a)+follow.key.eye[2]*Math.cos(a)<0)
    safety(follow)
  }
})

test('phase-driven bob uses distance, pauses, delayed wrap and random seeks',()=>{
  const move=World.compile({frames:73,actors:[{id:'hero',motion:'walk',strideM:1,
    at:[0,0,0],waypoints:[{f:48,at:[0,0,2]}]}]})
  const read=f=>[{...move(f)[0],height:1.7}]
  const fps=plan({preset:'fps',shake:'gait'},read)
  const third=plan({preset:'3ps',shake:'walk'},read)
  near(fps(6).effects.rollDeg,2.1)
  near(fps(18).effects.rollDeg,-2.1)
  near(fps(60).effects.rollDeg,0)
  near(third(28).effects.rollDeg,Math.sin((28-3.84)*Math.PI/12))
  near(third(60).effects.rollDeg,0)
  const seq=Array.from({length:73},(_,i)=>third(i))
  for(let f=72;f>=0;f--){
    assert.deepEqual(third(f),seq[f])
    assert.ok(Math.abs(seq[f].effects.rollDeg)<=1.000001)
    safety(seq[f])
  }
  assert.throws(()=>plan({preset:'tracking',shake:'gait'})(1),/phase/)
})

test('rolled screen corners have overscan and projected faces remain on mark',()=>{
  for(let roll=-45;roll<=45;roll++){
    const r=plan({preset:'tracking',side:roll>0?'left':'right',roll,framing:'full'})(0)
    const {minZoom,rollDeg}=r.effects
    const a=roll*Math.PI/180
    for(const x of [-540,540]) for(const y of [-960,960]){
      assert.ok(Math.abs(x*Math.cos(a)+y*Math.sin(a))<=540*minZoom+1e-7)
      assert.ok(Math.abs(y*Math.cos(a)-x*Math.sin(a))<=960*minZoom+1e-7)
    }
    if(roll) assert.ok(minZoom>=(Math.abs(roll)>=30?1.45:1.12))
    const p=C.project(r.key,[0,.91*1.65,0],rollDeg)
    near(p[0],r.eyePx[0]); near(p[1],r.eyePx[1])
    const foot=C.project(r.key,people[0].at,rollDeg)
    assert.ok(foot[0]>=59.99 && foot[0]<=1020.01 && foot[1]<=1860.01)
    safety(r)
  }
})

test('transition cues cover the cut, switch plates, overshoot and blink',()=>{
  const read=()=>[{...people[0],yaw:0}]
  const run=(type,dir=1)=>plan({preset:'fps',transition:{type,cut:36,dir}},read)
  for(const dir of [-1,1]){
    const wipe=run('wipe',dir), whip=run('whip',dir), impact=run('impact',dir)
    assert.equal(wipe(30).effects.transition,null)
    near(wipe(36).effects.transition.x,540)
    assert.ok(wipe(36).effects.transition.width>=1080)
    assert.ok((wipe(31).effects.transition.x-wipe(41).effects.transition.x)*dir>2200)
    assert.equal(whip(35).effects.transition.plate,'outgoing')
    assert.equal(whip(36).effects.transition.plate,'incoming')
    assert.equal(whip(35).effects.extraX,354)
    assert.equal(whip(37).effects.transition.yawDelta,dir*186)
    assert.equal(whip(38).effects.transition.yawDelta,dir*180)
    assert.equal(whip(39).effects.transition,null)
    near(impact(35).effects.rollDeg,38*dir)
    assert.ok(impact(35).effects.minZoom>=1.45)
    assert.deepEqual([34,35,36,37].map(i=>impact(i).effects.transition.blink),[false,true,true,false])
  }
  assert.throws(()=>plan({preset:'fps',transition:{type:'wipe',cut:0}}),/cut/)
  assert.throws(()=>plan({preset:'tracking',roll:46}),/roll/)
})
