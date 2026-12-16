const assert=require('node:assert/strict')
const R=require('./output/f3-rig.js')

const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
const near=(a,b,eps=1e-4)=>assert(Math.abs(a-b)<=eps,`${a} != ${b} (diff ${Math.abs(a-b)})`)

// 1. Stair presets & validation
assert.deepEqual(Object.keys(R.stairPresets),['standard','shallow','steep'])
assert.throws(()=>R.sample('stairUp',0.5,{stairs:'unknown'}))
assert.throws(()=>R.sample('stairUp',0.5,{stairs:{tread:10,rise:44,steps:4}}))
assert.throws(()=>R.sample('stairUp',0.5,{stairs:{tread:72,rise:95,steps:4}}))

// Default baseline P3 behavior stays free of profile metadata
const baseRun=R.sample('run',0.35)
assert.equal(baseRun.profile,undefined)
assert.equal(Math.round(dist(baseRun.hip,baseRun.neck)),163)

const profileIds=Object.keys(R.profiles)
const configs=[
 ...profileIds.map(id=>({label:id,opts:{profile:id}})),
 {label:'R08(R04)',opts:{profile:'R08',baseProfile:'R04'}},
 {label:'R08(R05)',opts:{profile:'R08',baseProfile:'R05'}},
]

function checkBones(m,B){
 near(dist(m.hip,m.neck),B.collar,1e-4)
 near(dist(m.neck,m.ear),B.neck,1e-4)
 for(let j=0;j<2;j++){
  const l=m.leg[j],a=m.arm[j]
  near(dist(l.hip,l.knee),B.thigh,1e-4)
  near(dist(l.knee,l.ankle),B.shin,1e-4)
  near(dist(a.shoulder,a.elbow),B.upper,1e-4)
  near(dist(a.elbow,a.wrist),B.fore,1e-4)
 }
}

for(const cfg of configs){
 const P=R.resolveProfile(cfg.opts.profile,cfg.opts)
 const B=P.bones

 // 2. WALK: zero world slide during planted stance, double-support overlap, exact loop closure
 {
  const N=400
  const m0=R.sample('walk',0,cfg.opts),m1=R.sample('walk',1,cfg.opts)
  near(m0.hip.y,m1.hip.y,1e-4)
  near(m0.leg[0].ankle.y,m1.leg[0].ankle.y,1e-4)
  let doubleSupport=0
  const toeLock=[null,null],flatLock=[null,null]
  for(let i=0;i<=N;i++){
   const u=i/N,m=R.sample('walk',u,cfg.opts)
   checkBones(m,B)
   let grounded=0
   for(let j=0;j<2;j++){
    const l=m.leg[j],s=(u+j*0.5)%1
    const wx=l.toe.x+m.groundOffset
    const hx=l.heel.x+m.groundOffset
    if(Math.max(l.toe.y,l.heel.y)>=-0.02)grounded++
    if(s>=0.095&&s<=0.405){
     near(l.toe.y,0,1e-3);near(l.heel.y,0,1e-3)
     if(flatLock[j]!==null&&Math.abs(s-0.095)>0.01)near(hx,flatLock[j],1e-3)
     flatLock[j]=hx
    }else flatLock[j]=null
    if(s>=0.415&&s<=0.555){
     near(l.toe.y,0,1e-3)
     if(toeLock[j]!==null&&Math.abs(s-0.415)>0.01)near(wx,toeLock[j],1e-3)
     toeLock[j]=wx
    }else toeLock[j]=null
   }
   if(grounded===2)doubleSupport++
  }
  assert(doubleSupport>15,`${cfg.label} walk missing double-support`)
 }

 // 3. RUN (V2 chase port): airborne flight, toe push-off roll, zero world toe slide, hip bounce, sprint lean
 {
  const N=400
  const m0=R.sample('run',0,cfg.opts),m1=R.sample('run',1,cfg.opts)
  near(m0.hip.y,m1.hip.y,1e-4)
  near(m0.leg[0].ankle.y,m1.leg[0].ankle.y,1e-4)
  const legS=(B.thigh+B.shin)/246
  let airborne=0,maxRoll=0,minHipY=Infinity,maxHipY=-Infinity,minLean=Infinity
  const stanceToe=[null,null]
  for(let i=0;i<=N;i++){
   const u=i/N,m=R.sample('run',u,cfg.opts)
   checkBones(m,B)
   minHipY=Math.min(minHipY,m.hip.y);maxHipY=Math.max(maxHipY,m.hip.y)
   minLean=Math.min(minLean,m.lean-P.leanBias*0.85)
   let minClear=Infinity
   for(let j=0;j<2;j++){
    const l=m.leg[j],s=(u+j*0.5)%1
    const wx=l.toe.x+m.groundOffset
    minClear=Math.min(minClear,-Math.max(l.toe.y,l.heel.y))
    if(s>=0.005&&s<=0.34){
     near(l.toe.y,0,1e-3)
     maxRoll=Math.max(maxRoll,l.angle)
     if(stanceToe[j]!==null&&s>0.015)near(wx,stanceToe[j],1e-3)
     stanceToe[j]=wx
    }else stanceToe[j]=null
   }
   if(minClear>(P.infected?6:16)*legS)airborne++
  }
  assert(airborne>=(P.infected?16:30),`${cfg.label} run missing airborne flight frames (${airborne})`)
  assert(maxRoll>0.46,`${cfg.label} run push-off roll too small (${maxRoll})`)
  assert(maxHipY-minHipY>10&&maxHipY-minHipY<28,`${cfg.label} run hip bounce unexpected: ${maxHipY-minHipY}`)
  assert(minLean>0.21,`${cfg.label} run sprint lean too upright: ${minLean}`)
 }

 // 4. BRAKE: zero foot slide after plant, backward lean recoil, upright recovery
 {
  let leadX=null,trailX=null,minRelLean=Infinity
  for(let i=0;i<=200;i++){
   const u=i/200,m=R.sample('brake',u,cfg.opts)
   checkBones(m,B)
   minRelLean=Math.min(minRelLean,m.lean-P.leanBias)
   if(u>=0.48){
    near(m.leg[0].heel.y,0,1e-3);near(m.leg[0].toe.y,0,1e-3)
    if(leadX!==null)near(m.leg[0].ankle.x,leadX,1e-3)
    leadX=m.leg[0].ankle.x
   }
   if(u>=0.58){
    near(m.leg[1].heel.y,0,1e-3);near(m.leg[1].toe.y,0,1e-3)
    if(trailX!==null)near(m.leg[1].ankle.x,trailX,1e-3)
    trailX=m.leg[1].ankle.x
   }
  }
  assert(minRelLean<-0.15,`${cfg.label} brake missing backward recoil lean: ${minRelLean}`)
  const endBrake=R.sample('brake',1,cfg.opts)
  assert(Math.abs(endBrake.lean-P.leanBias)<0.12,`${cfg.label} brake not upright at u=1`)
 }

 // 5. TURN: head look crosses 0 significantly before torso face, ends rotated 180 deg
 {
  let uLookZero=null,uFaceZero=null
  for(let i=0;i<=200;i++){
   const u=i/200,m=R.sample('turn',u,cfg.opts)
   checkBones(m,B)
   if(uLookZero===null&&m.look<=0)uLookZero=u
   if(uFaceZero===null&&m.face<=0)uFaceZero=u
  }
  assert(uLookZero!==null&&uFaceZero!==null)
  assert(uFaceZero-uLookZero>=0.08,`${cfg.label} turn head did not lead body enough (${uLookZero} vs ${uFaceZero})`)
  const endTurn=R.sample('turn',1,cfg.opts)
  near(endTurn.face,-1,1e-6);near(endTurn.look,-1,1e-6)
 }

 // 6. STAIRS (standard, shallow, steep) x UP & DOWN: exact landing contacts, zero slide, smooth steps
 for(const preset of Object.keys(R.stairPresets)){
  const st=R.stairPresets[preset]
  for(const act of ['stairUp','stairDown']){
   const opts={...cfg.opts,stairs:preset}
   let prev=null
   const prevPlanted=[null,null]
   for(let i=0;i<=200;i++){
    const u=i/200,m=R.sample(act,u,opts)
    checkBones(m,B)
    for(let j=0;j<2;j++){
     const l=m.leg[j]
     assert(Math.max(l.heel.y,l.toe.y,l.knee.y+19*(B.shin/122))<=1e-3,`stair floor ${cfg.label} ${preset} ${act} u=${u}`)
     const flat=Math.abs(l.angle)<1e-4&&Math.abs(l.toe.y-l.heel.y)<1e-3
     if(flat){
      if(prevPlanted[j]&&Math.abs(l.ankle.y-prevPlanted[j].y)<1e-3){
       near(l.ankle.x,prevPlanted[j].x,1e-3)
      }
      prevPlanted[j]={x:l.ankle.x,y:l.ankle.y}
     }else prevPlanted[j]=null
    }
    const joints=[m.hip,m.ear,...m.leg.flatMap(l=>[l.knee,l.ankle])]
    if(prev)joints.forEach((q,k)=>assert(dist(q,prev[k])<26,`stair jump ${cfg.label} ${preset} ${act} i=${i} pt=${k} d=${dist(q,prev[k])}`))
    prev=joints
   }
   const endS=R.sample(act,1,opts)
   const targetY=act==='stairUp'?-st.steps*st.rise:0
   for(const l of endS.leg){near(l.toe.y,targetY,1e-3);near(l.heel.y,targetY,1e-3)}
  }
 }
}

console.log(`Locomotion P3 OK: ${configs.length} profile configs x (walk, run V2, brake, turn, 3 stair sizes x up/down) verified`)
