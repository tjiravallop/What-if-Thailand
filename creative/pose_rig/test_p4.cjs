// Run after node build.mjs. All distances in unscaled P4 coordinates.
const assert=require('node:assert/strict')
const R=require('./output/f3-rig.js'),demos=require('./p4.json')
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
let count=0
const peaks={}
function check(id,n,limit,where){
 assert.ok(Number.isFinite(n),id+' '+where)
 if(!(id in peaks)||n>peaks[id].n)peaks[id]={n,where,limit}
}
for(const [name,spec] of Object.entries(demos)){
 for(const profile of Object.keys(R.profiles)){
  const seq=R.sequence(spec,{profile})
  let last=null,rest=null
  function points({root,sign,m}){
   const pose=[m.hip,m.ear,...m.arm.flatMap(a=>[a.elbow,a.wrist]),...m.leg.flatMap(l=>[l.knee,l.ankle,l.toe,l.heel])]
   return pose.map(v=>({x:root+sign*(m.face??1)*v.x,y:v.y}))
  }
  for(let i=0;i<=spec.duration*120;i++){
   const t=i/120,frame=seq.sample(t),{root,sign,m,prop}=frame,B=m.bones
   const where=[name,profile,t].join(' ')
   count++
   for(const [limbs,keys,lengths] of [[m.arm,['shoulder','elbow','wrist'],[B.upper,B.fore]],[m.leg,['hip','knee','ankle'],[B.thigh,B.shin]]]){
    for(const l of limbs)lengths.forEach((length,j)=>check('length',Math.abs(dist(l[keys[j]],l[keys[j+1]])-length),.001,where))
   }
   for(const l of m.leg)check('floor',Math.max(l.toe.y,l.heel.y,l.knee.y+19*B.shin/122),.001,where)
   for(const a of m.arm)check('arms',Math.max(a.elbow.y+16*B.fore/78,a.wrist.y+9*B.fore/78),.01,where)
   const pts=points(frame)
   if(last)pts.forEach((v,j)=>{
    check(j<2?'body':j<6?'arm':'leg',dist(v,last[j]),j<2?11:j<6?19:30,where)
    if([8,9,12,13].includes(j)&&Math.abs(v.y)<.0001&&Math.abs(last[j].y)<.0001)
     check(['turn','koCollapse'].includes(frame.motion)?'pivot':'slide',Math.abs(v.x-last[j].x),.22,where)
   })
   last=pts
   if(name==='carry')assert.ok(prop?.held&&prop.kind==='bag')
   if(prop?.held)check('grip',dist(prop,pts[3+prop.hand*2]),.0001,where)
   if(name==='escape'&&t>=6){
    assert.ok(prop&&!prop.held)
    rest??=prop
    assert.deepEqual(prop,rest)
   }
  }
  for(const e of spec.timeline.slice(1)){
   const before=points(seq.sample(e.time-1e-7)),after=points(seq.sample(e.time))
   after.forEach((v,i)=>check('cut',dist(v,before[i]),.01,[name,profile,e.time,i].join(' ')))
  }
  // Ground contact alone missed the old kick backwards into a frozen sprint.
  // Measure in the facing direction, independently of camera and mirroring.
  const {time,blend}=spec.timeline.find(e=>e.motion==='run')
  const begin=seq.sample(time)
  const forward=(frame,point)=>frame.sign*(frame.root-begin.root)+point.x
  const backFoot=begin.m.leg[1]
  for(let i=0;i<=100;i++){
   const frame=seq.sample(time+blend*i/100),{m}=frame
   const context=name+' '+profile+' launch '+i
   assert.ok(forward(frame,m.hip)>=begin.m.hip.x-.001,context+' hips reversed')
   for(const joint of ['ankle','toe'])
    assert.ok(forward(frame,m.leg[1][joint])>=backFoot[joint].x-.001,context+' rear foot kicked back')
   // Allow the walking heel to settle, then keep the front toe anchored.
   if(i>=22)assert.ok(Math.abs(m.leg[0].toe.y)<.001,context+' support lost')
  }
  const finish=seq.sample(time+blend),{leg,hip,bones}=finish.m
  assert.ok(leg[1].knee.x-hip.x> .5*bones.thigh,'missing knee drive')
  assert.ok(forward(finish,hip)-begin.m.hip.x> .6*bones.thigh,'no forward push')
  const edge=time+blend
  const left=points(seq.sample(edge-1e-7)),right=points(finish)
  left.forEach((v,i)=>check('cut',dist(v,right[i]),.01,name+' '+profile+' launch end'))
  const first=seq.sample(.85)
  seq.sample(spec.duration)
  assert.deepEqual(seq.sample(.85),first)
 }
}
console.table(peaks)
for(const [id,{n,where,limit}] of Object.entries(peaks))assert.ok(n<=limit,id+' '+where)
assert.ok(peaks.slide.n<.001)
const escape=R.sequence(demos.escape)
assert.ok(escape.sample(8.5).m.look<0&&escape.sample(9.5).m.look>0)
assert.ok(escape.sample(4.9).root<escape.sample(3.7).root)
assert.ok(escape.sample(7).sign<0)
assert.ok(escape.sample(5).prop.held===false)
for(const e of [{motion:'missing'},{free:2},{time:1},{cycles:-1},{item:'drop'},{upper:'wrong'},{look:'?'}])
 assert.throws(()=>R.sequence({duration:2,timeline:[{time:0,motion:'stop',...e}]}))
console.log(count,'samples OK')
// The chest and free arm can change without disturbing a grip or the gait.
for(const profile of Object.keys(R.profiles)){
 const gait=R.sequence({duration:2,timeline:[{time:0,motion:'run',cycles:3}]},{profile})
 for(const item of ['box','bag','phone','rail','bottle','flashlight','door','weapon','umbrella']){
  const mixed=R.sequence({duration:2,timeline:[
   {time:0,motion:'run',cycles:3,upper:'waveCall',side:1},
   {time:.2,item,hand:0},{time:1.4,item:'pass'}]},{profile})
  assert.equal(mixed.sample(.21).prop.held,false)
  const f=mixed.sample(.9)
  assert.deepEqual(f.m.leg,gait.sample(.9).m.leg)
  assert.ok(Math.abs(f.prop.x-f.root-f.m.arm[0].wrist.x)<1e-6)
  assert.ok(!mixed.sample(1.6).prop)
 }
 const lock=R.sequence({duration:2,timeline:[
  {time:0,motion:'stop',item:'door',anchor:[60,-300]},
  {time:1.2,item:'put'}]},{profile})
 const p=lock.sample(.4).prop
 assert.ok(dist(p,lock.sample(1).prop)<1e-5)
 assert.ok(dist(p,lock.sample(1.8).prop)<1e-5)
}
console.log('Pickup, grip, release and layer checks OK')
