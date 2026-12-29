const {T}=require('./setup.cjs')
const {actor,pairs}=require('./test.cjs')
const assert=require('node:assert/strict')
const fixture=require('./pilot-fixture.cjs')
const {collect,forAudio04}=require('./contacts.cjs')
const opts={actor:'G03',surface:'landing_tile'}
const A=WitMotion
F3Wardrobe.ready.then(()=>{
 for(const pair of pairs){
  const cfg={...fixture(pair),id:'G03',type:'p9'}
  const track=A.compile(cfg),data=collect(track,opts)
  assert.equal(track.end,216)
  let locked=0
  const poses=track.path.map(({support:k,contacts},i)=>{
   if(k>=0){
    locked++
    const prev=track.path[i-1].contacts[k]
    assert(Math.hypot(...contacts[k].map((x,j)=>x-prev[j]))<1e-9)
   }
   return A.joints(track.pose(i).p).map(v=>[...v])
  })
  assert(locked>100)
  for(let i=215;i>=0;i--)assert.deepEqual(A.joints(track.pose(i).p),poses[i])
  assert.deepEqual(collect(track,opts),data)
  const steps=data.events.filter(e=>e.type==='foot_contact')
  for(const id of ['f3.walk','f3.run'])assert(steps.some(e=>e.motion===id))
  assert(steps.every((e,i)=>!i||e.frame-steps[i-1].frame>=4))
  assert.equal(data.events.filter(e=>e.type==='brake_stop').length,1)
  assert.deepEqual(data.events.filter(e=>e.type==='turn_pivot').map(e=>[e.frame,e.part]),[[162,'R.toe']])
  console.log(pair,locked,data.events.length)
  if(pair!==pairs[0])continue
  const rig=F3Wardrobe.bind(...pair.split('/'))
  for(const s of track.samples.slice(24,30)){
   const explicit={...s,m:{...s.m,cycleTravel:rig.sample('walk',0).cycleTravel}}
   assert.deepEqual(A.joints(A.projectMaster(rig,s,90)),A.joints(A.projectMaster(rig,explicit,90)))
   for(const bad of [NaN,Infinity]){
    assert.throws(()=>A.projectMaster(rig,{...s,m:{...s.m,cycleTravel:bad}},90),/cycleTravel/)
    assert.throws(()=>A.projectMaster(rig,{...s,m:{...s.m,hip:{...s.m.hip,x:bad}}},90),/Invalid/)
   }
  }
  const {facade,payload}=A.prepare({scene:{actors:[cfg]}})
  const active=payload.scene.actors[0],bound=facade.bindActor(T,new T.Scene(),active)
  function draw(f){
   const st=OneSceneCore.evalActorPath(active.waypoints,f,24)
   bound.update(f,[st.at[0],1,5],st)
   const buf=bound.mat.map.image.toBuffer('image/png')
   assert(buf.length>5000)
   return buf
  }
  const before=draw(24)
  for(const f of [25,26,27,28,29,162,215])draw(f)
  assert.deepEqual(draw(24),before)
  const other=fixture(pair,30)
  other.motionTrack.clips[4].frames=40
  const pivots=collect(A.compile(other),opts).events.filter(e=>e.type==='turn_pivot')
  assert.equal(pivots.length,1)
  assert(pivots[0].frame>192)
  console.log('retimed',pivots[0].frame)
  const legacy=collect(A.compile(actor(pair)),opts)
  assert.deepEqual(JSON.parse(JSON.stringify({pair,...legacy})),require('./events-04.json'))
  assert.equal(legacy.events.length,32)
  assert.equal(forAudio04(data).events.at(-1).type,'scuff')
  assert.equal(data.events.at(-1).type,'turn_pivot')
  if(process.argv[2])require('node:fs').writeFileSync(process.argv[2],JSON.stringify(data,null,2)+'\n')
  else assert.deepEqual(JSON.parse(JSON.stringify(data)),require('./events-f3.json'))
 }
})
