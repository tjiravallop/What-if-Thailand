// Run after build.mjs. No DOM needed. Frame numbers use the first frame as zero.
const assert=require('node:assert/strict')
const fs=require('node:fs')
const P=require('./p6.js'),R=require('./output/f3-rig.js'),W=require('./output/f3-wardrobe.js')
const catalog=require('./p6_catalog.json')
const pairs=['02/02A','01/01A','09/09A','04/04A','03/03A','W13/T13']
const p4=['stop','startle','retreat','trip','catch','balance']
const dist=(p,q)=>Math.hypot(p.x-q.x,p.y-q.y)
assert.equal(catalog.length,75)
catalog.forEach((row,i)=>{
 assert.equal(row.code,'M'+String(i+26).padStart(3,'0'))
 assert.equal(row.domain,i+26>=86?'zombie':'human')
 for(const id of row.src)assert(row.domain==='zombie'?R.zombieActions[id]:R.actions[id]||p4.includes(id),id)
 if(row.status==='preview'){
  const [a,b]=row.range
  assert(row.entry&&row.exit&&row.support&&row.contact&&row.src.length&&a>=0&&b>a&&b<=P.scenes[row.scene].duration)
 }else assert(['deferred','library'].includes(row.status)&&row.note)
})
function finite(m){
 for(const p of [m.ear,m.neck,m.hip,...m.leg.flatMap(l=>[l.knee,l.ankle,l.heel,l.toe]),...m.arm.flatMap(a=>[a.shoulder,a.elbow,a.wrist])])
  assert(Number.isFinite(p.x)&&Number.isFinite(p.y),m.id)
}
for(const pair of [...pairs,'23/Z23','05/Z05']){
 const actor=W.bind(...pair.split('/'))
 const actions=actor.zombie?R.zombieActions:R.actions
 for(const [name,k] of Object.entries(actions)){
  const count=Math.ceil(k.seconds*24)
  for(let i=0;i<=count*(k.loop?3:1);i++){
   const m=actor.sample(name,i===count&&!k.loop?1:(i%count)/count)
   assert.equal(m.profileSpec.id,actor.options.profile)
   finite(m)
  }
 }
}
for(const name of ['walk','run','stairUp','stairDown'])for(let i=0;i<=72;i++)
 finite(R.sample(name,i/72,{profile:'R07'}))
assert.throws(()=>P.build('A',{pair:'23/Z23'}))
assert.throws(()=>P.build('C',{stairs:'wrong'}))
const rows=['scene,stairs,cast,first_profile,frames,contact_checks,max_contact_px,contact_frame,max_toe_delta_px,toe_frame,hip_delta_px,technical,owner']
const fps=24
for(const [id,spec] of Object.entries(P.scenes)){
 const options=new Set([spec.actors[0].pair,...pairs])
 for(const pair of options)for(const stairs of id==='C'?Object.keys(R.stairPresets):['standard']){
  const scene=P.build(id,{pair,stairs}),prev=new Map(),owners=new Set()
  let maxContact=0,maxToe=0,maxHip=0,ct=0,cf=0,tf=0
  const n=scene.duration*fps
  for(let i=0;i<n;i++){
   const f=scene.sample(i/fps)
   assert.equal(f.cast.length,spec.actors.length)
   function check(a,target,measured=P.contact(a)){
    const err=dist(measured,target)
    ct++
    if(err>maxContact){maxContact=err;cf=i}
    assert(err<.01*500*a.scale,[id,pair,i,err].join(' '))
   }
   if(f.phone)check(f.cast[2],f.phone)
   if(f.glass&&f.dt>=0&&f.dt<=.046)check(f.cast[0],f.glass)
   if(f.grip===1)check(f.cast[0],f.rail)
   if(f.radio){
    owners.add(f.radio.owner)
    if(f.radio.owner==='hand')check(f.cast[1],f.radio)
    if(i===66)check(f.cast[1],f.floor)
    if(['floor','ground'].includes(f.radio.owner))assert(Math.abs(f.radio.y-f.floor.y)<.01)
    if(i/fps>=spec.radio.bite&&i/fps<=spec.radio.release){
     check(f.cast[0],f.forearm,f.mouth)
     assert.equal(f.radio.owner==='hand',false)
    }
    if(i>=138&&i<=176)assert.equal(f.cast[1].emotion,'shock')
   }
   if(f.fall){
    const {support,pivot,brace}=f.fall,front=f.cast[1]
    const toe=front.m.leg[support].toe
    assert(dist(toe,{x:pivot,y:0})<.001)
    assert(front.m.leg.every(l=>l.knee.y<0))
    if(i>=98&&i<119)check(front,P.world(front,brace))
    if(i===100)assert(front.m.leg[support].knee.y>-29)
    if(i===166)assert(front.m.lean<.32)
   }
   if(f.fall||f.radio){
    for(const {m} of f.cast)for(const l of m.leg){
     assert(Math.abs(dist(m.hip,l.knee)-m.bones.thigh)<.01)
     assert(Math.abs(dist(l.knee,l.ankle)-m.bones.shin)<.01)
    }
   }
   for(const [index,a] of f.cast.entries()){
    const m=a.m
    finite(m)
    assert(a.actor.zombie?a.emotion==='infected':W.expressions.includes(a.emotion))
    const hip=P.world(a,m.hip),old=prev.get(index)
    if(old)maxHip=Math.max(maxHip,dist(hip,old))
    prev.set(index,hip)
    // Only compare consecutive frames with a grounded toe on the same plane.
    // Turns project the skeleton and are covered separately by test_p4.
    for(const [side,l] of m.leg.entries()){
     const key=index+'/'+side,rise=m.props.stairs?.rise||1000,q=P.world(a,l.toe)
     q.x+=f.pan||0
     const grounded=m.face===undefined&&Math.abs(l.toe.y%rise)<1e-4
     const prior=prev.get(key)
     if(grounded&&prior&&Math.abs(prior.y-q.y)<.001){
      const dx=Math.abs(prior.x-q.x)
      if(dx>maxToe){maxToe=dx;tf=i}
     }
     prev.set(key,grounded?q:null)
    }
   }
  }
  if(id==='B2')assert.deepEqual([...owners],['belt','air','floor','hand','fall','ground'])
  if(id==='C'){
   const x=t=>scene.sample(t).cast[1].m.hip.x
   for(let t=3.35;t<4.06;t+=1/24)assert(x(t+1/24)>x(t),'pause before stumble')
   assert.equal(ct,21)
  }
  if(id==='B1')assert(ct>=5)
  if(id==='D3'||id==='D4')assert(ct>=44)
  if(id==='A')assert.equal(scene.sample(5.7).cast[1].dir,-1)
  assert(maxHip<85,[id,pair,maxHip])
  assert.deepEqual(scene.sample(.32),scene.sample(.32))
  assert(maxToe<=5*spec.actors[0].scale,[id,pair,maxToe])
  const check='sampled'
  rows.push([id,id==='C'?stairs:'',scene.actors.map(a=>a.pair).join(' '),scene.actors[0].actor.options.profile,
   n,ct,maxContact.toFixed(3),cf,maxToe.toFixed(3),tf,maxHip.toFixed(2),check,'pending'].join(','))
 }
}
const report=rows.join('\n')+'\n'
if(process.argv.includes('--report'))fs.writeFileSync('p6_review.csv',report)
else assert.equal(report,fs.readFileSync('p6_review.csv','utf8'))
console.log('P6',rows.length-1,'scene configurations, 75 codes, 96 standalone actions')
