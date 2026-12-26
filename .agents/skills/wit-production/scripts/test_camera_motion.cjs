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
