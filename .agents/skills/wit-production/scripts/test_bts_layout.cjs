const {test}=require('node:test')
const assert=require('node:assert/strict')
const B=require('./bts_layout.js')
const preflight=require('./bts_preflight.cjs')
const demo=require('../../../../creative/bts_25d_demo/episode.json')
const config=(x,z=0,extra={})=>({id:'P',at:[x,0,z],height:1.65,motion:'idle',...extra})
const tracks=(open=1)=>Object.fromEntries(['trainL','trainR','barrierL','barrierR'].map(k=>[k,[{f:0,open}]]))
const scene=(actors=[],doors=tracks())=>({id:'t',frames:25,actors,stage:{doors,camera:{}}})
test('all pilot paths and their handoff coordinates',()=>{
  demo.shots.forEach(preflight)
  const p=demo.shots[2].actors[0],q=demo.shots[3].actors[0]
  assert.deepEqual(p.waypoints.at(-1).at,q.at)
  assert.equal((p.phase0+2.25/p.strideM)%1,q.phase0)
})
test('four leaves keep world handedness and independent opening phases',()=>{
  const t=tracks(0)
  t.trainL.push({f:10,open:1})
  t.barrierR.push({f:20,open:1})
  assert.deepEqual(B.panels(t,0).map(d=>d.z),[-.375,.375,-.375,.375])
  assert.deepEqual(B.panels(t,10).map(d=>d.z),[-1.125,.375,-.375,.75])
  assert.deepEqual(B.panels(t,22).map(d=>d.z),[-1.125,.375,-.375,1.125])
})
test('neither leaf set permits early passage, including half-open and delayed barrier',()=>{
  for(const key of Object.keys(tracks())) {
    const t=tracks()
    t[key][0].open=.5
    assert.throws(()=>preflight(scene([config(1.53)],t)),/ready/)
  }
})
test('independent train and barrier sweep, including luggage outside the train envelope',()=>{
  for(const [name,x] of [['barrierL',2.02],['trainL',1.04]]) {
    const t=tracks()
    t[name].push({f:12,open:0})
    preflight(scene([config(x)],t))
    assert.throws(()=>preflight(scene([config(x,0,{luggage:.12})],t)),new RegExp(name+' sweep'))
  }
})
test('support in the gap fails, lifted foot clears',()=>{
  const a=config(1.28),foot={at:[1.44,0,0],planted:true}
  const run=()=>B.check(scene([a]),[[{...a,feet:[foot]}]],0)
  assert.throws(run,/gap/)
  foot.planted=false
  run()
  assert.throws(()=>preflight(scene([config(1.45,0,{yaw:90})])),/gap/)
})
test('body collisions, capsule clearance and swept rail crossings',()=>{
  for(const [x,z] of [[.83,1.4],[1.1,2.4],[4.65,2.4],[1.38,.77],[6.26,0]])
    assert.throws(()=>preflight(scene([config(x,z)])))
  assert.throws(()=>preflight(scene([config(0),{...config(.48),id:'Q'}])),/actor/)
  const a=config(.59,1),b=config(.59,1.8)
  assert.throws(()=>B.check(scene([a]),[[a],[b]],1),/pole/)
})
test('camera sweeps cannot tunnel through poles, doors, seats, roof or actors',()=>{
  const fly=(a,b=a)=>B.check(scene([],tracks(0)),[[],[]],1,b,a)
  assert.throws(()=>fly([.4,1.4,1.4],[1.13,1.4,1.4]),/pole/)
  assert.throws(()=>fly([1.43,1.4,0]),/train/)
  assert.throws(()=>fly([1.05,.54,2.4]),/bench/)
  assert.throws(()=>fly([0,2.26,0]),/roof/)
  const a=config(0)
  assert.throws(()=>B.check(scene([a]),[[a]],0,[0,1.5,.29]),/near clip/)
  B.check(scene([a]),[[a]],0,[0,1.5,0],undefined,'P')
})
test('two 0.26 m actors can pass in separate lanes, luggage needs a new cue',()=>{
  const a=config(.7,-.345,{motion:'walk',strideM:1.2,phase0:.25,waypoints:[{f:24,at:[2.2,0,-.345]}]})
  const b=config(2.2,.345,{id:'Q',motion:'walk',strideM:1.2,phase0:.25,waypoints:[{f:24,at:[.7,0,.345]}]})
  preflight(scene([a,b]))
  assert.throws(()=>preflight(scene([{...a,luggage:.2},b])))
})
