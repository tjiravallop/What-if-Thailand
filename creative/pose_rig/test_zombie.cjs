const assert=require('node:assert/strict')
const R=require('./output/f3-rig.js')

const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
const near=(a,b,eps=1e-4)=>assert(Math.abs(a-b)<=eps,`${a} != ${b} (diff ${Math.abs(a-b)})`)

const zombieIds=[
 'zIdleHunch','zIdleTwitch','zAlertTurn','zIdleStop',
 'zWalkDrag','zWalkReach','zWalkLurch','zRunChase','zRunStagger','zCrawlDrag',
 'zAttackClaw','zAttackDouble','zBiteLunge','zCrowdPush',
 'zHurtRecoil','zDeathBack','zDeathForward','zRiseUnnatural'
]
const loopIds=[
 'zIdleHunch','zIdleTwitch',
 'zWalkDrag','zWalkReach','zWalkLurch','zRunChase','zRunStagger','zCrawlDrag',
 'zCrowdPush'
]

// 1. Strict separation between Human R.actions (78) and Zombie R.zombieActions (18)
const humanKeys=Object.keys(R.actions)
const zKeys=Object.keys(R.zombieActions)
assert.equal(humanKeys.length,78,`Expected 78 human actions untouched, got ${humanKeys.length}`)
assert.equal(zKeys.length,18,`Expected 18 zombie actions, got ${zKeys.length}`)
for(const zid of zombieIds){
 assert(Object.hasOwn(R.zombieActions,zid),`Missing zombie action: ${zid}`)
 assert(!Object.hasOwn(R.actions,zid),`Separation violated: ${zid} leaked into human R.actions!`)
}
assert.throws(()=>R.sample('zWalkDrag',0.5),/Unknown F3 pose/)
assert.throws(()=>R.sampleZombie('walk',0.5),/Unknown F3 zombie pose/)
assert.throws(()=>R.sampleZombie('zWalkReach',NaN),/Invalid phase/)

function checkHands(m,B,handEps=1e-3){
 const hasProfile=Boolean(m.profile)
 const handS=hasProfile?Math.min(1.12,Math.max(0.72,B.fore/78)):1
 for(const a of m.arm){
  if(a.fist||!a.palm)continue
  const hs=a.palm.scale||handS
  const {digits,thumb,press,drop}=a.palm
  assert.equal(digits.length,4)
  const r=a.hand+Math.PI/2,c=Math.cos(r),s=Math.sin(r)
  const world=q=>({x:a.wrist.x+c*q.x-s*q.y,y:a.wrist.y+s*q.x+c*q.y})
  for(const [i,path] of [...digits,thumb].entries()){
   assert.equal(path.length,4)
   const rad=([5.7,5.6,5,4.5,7.2][i]/2)*hs
   for(const pt of path){
    assert(world(pt).y+rad<=handEps,`Zombie finger below floor (${m.profile||'base'} ${m.id} u=${m.u.toFixed(3)} y=${world(pt).y+rad})`)
   }
  }
  const base=world({x:12*hs,y:(8+press*0.8)*hs+drop}).y+1.2*hs
  assert(base<=handEps,`Zombie palm below floor (${m.profile||'base'} ${m.id} u=${m.u.toFixed(3)} base=${base})`)
 }
}

function checkActor(m,B,hipR,eps,ctx){
 assert.equal(m.infected,true,`${ctx}: m.infected must be true`)
 assert.equal(m.domain,'zombie',`${ctx}: m.domain must be 'zombie'`)
 const handS=m.profile?Math.min(1.12,Math.max(0.72,B.fore/78)):1
 const elbowR=16*(B.fore/78),wristR=10*handS,kneeR=19*(B.shin/122)
 near(dist(m.hip,m.neck),B.collar,1e-4)
 near(dist(m.neck,m.ear),B.neck,1e-4)
 assert(m.hip.y+hipR<=eps,`${ctx}: hip below floor ${m.hip.y+hipR}`)
 for(let j=0;j<2;j++){
  const a=m.arm[j],l=m.leg[j]
  near(dist(l.hip,l.knee),B.thigh,1e-4)
  near(dist(l.knee,l.ankle),B.shin,1e-4)
  near(dist(a.shoulder,a.elbow),B.upper,1e-4)
  near(dist(a.elbow,a.wrist),B.fore,1e-4)
  assert(Math.max(l.heel.y,l.toe.y,l.knee.y+kneeR)<=eps,`${ctx} leg${j} floor pen: heel=${l.heel.y} toe=${l.toe.y} knee=${l.knee.y+kneeR}`)
  assert(Math.max(a.elbow.y+elbowR,a.wrist.y+wristR)<=eps,`${ctx} arm${j} floor pen: elbow=${a.elbow.y+elbowR} wrist=${a.wrist.y+wristR}`)
 }
}

// 2. Baseline 2001-sample sweep across all 18 zombie actions
for(const zid of zombieIds){
 const bm=R.sampleZombie(zid,0.5)
 assert.equal(bm.profile,undefined,`Baseline ${zid} leaked profile`)
 let prev=null,maxStep=0
 for(let i=0;i<=2000;i++){
  const u=i/2000,m=R.sampleZombie(zid,u)
  checkActor(m,R.bones,24,1e-6,`base ${zid} u=${u.toFixed(4)}`)
  checkHands(m,R.bones,1e-6)
  if(prev){
   const stepMax=Math.max(
    dist(m.hip,prev.hip),dist(m.neck,prev.neck),dist(m.ear,prev.ear),
    ...[0,1].flatMap(j=>[
     dist(m.leg[j].knee,prev.leg[j].knee),dist(m.leg[j].ankle,prev.leg[j].ankle),
     dist(m.arm[j].elbow,prev.arm[j].elbow),dist(m.arm[j].wrist,prev.arm[j].wrist)
    ])
   )
   if(stepMax>maxStep)maxStep=stepMax
   assert(stepMax<3.5,`Discontinuity in baseline ${zid} at u=${u.toFixed(4)}: step=${stepMax}`)
  }
  prev=m
 }
}

// 3. All 8 infected R08 configurations x 18 zombie actions x 401 samples + biomechanics
const configs=[
 {label:'R08',opts:{profile:'R08'}},
 ...['R01','R02','R03','R04','R05','R06','R07'].map(bp=>({label:`R08(${bp})`,opts:{profile:'R08',baseProfile:bp}}))
]

for(const cfg of configs){
 const P=R.resolveProfile(cfg.opts.profile,cfg.opts)
 const B=P.bones,F=P.foot
 const legS=(B.thigh+B.shin)/246
 const standS=(B.thigh+B.shin+F.height)/265
 const armS=(B.upper+B.fore)/164
 const xScale=Math.min(P.stride,legS*1.03)
 const N=400

 for(const zid of zombieIds){
  let prev=null
  for(let i=0;i<=N;i++){
   const u=i/N,m=R.sampleZombie(zid,u,cfg.opts)
   assert.equal(m.profile,'R08')
   assert.equal(m.baseProfile,P.baseId)
   checkActor(m,B,P.hipRadius,1e-3,`${cfg.label} ${zid} u=${u.toFixed(3)}`)
   checkHands(m,B,1e-3)
   if(prev){
    const stepMax=Math.max(
     dist(m.hip,prev.hip),dist(m.neck,prev.neck),dist(m.ear,prev.ear),
     ...[0,1].flatMap(j=>[
      dist(m.leg[j].knee,prev.leg[j].knee),dist(m.leg[j].ankle,prev.leg[j].ankle),
      dist(m.arm[j].elbow,prev.arm[j].elbow),dist(m.arm[j].wrist,prev.arm[j].wrist)
     ])
    )
    assert(stepMax<18,`Discontinuity in ${cfg.label} ${zid} at u=${u.toFixed(3)}: step=${stepMax}`)
   }
   prev=m
  }
 }

 // 3a. Exact loop closure for all 9 looping zombie motions
 for(const lid of loopIds){
  const m0=R.sampleZombie(lid,0,cfg.opts),m1=R.sampleZombie(lid,1,cfg.opts)
  near(dist(m0.hip,m1.hip),0,1e-3)
  for(let j=0;j<2;j++){
   near(dist(m0.leg[j].ankle,m1.leg[j].ankle),0,1e-3)
   near(dist(m0.arm[j].wrist,m1.arm[j].wrist),0,1e-3)
  }
 }

 // 3b. Zero world foot slide in flat stance on zWalkDrag, zWalkReach, zWalkLurch
 for(const wid of ['zWalkDrag','zWalkReach','zWalkLurch']){
  const lock=[null,null]
  for(let i=0;i<=120;i++){
   const u=i/120,m=R.sampleZombie(wid,u,cfg.opts)
   for(let j=0;j<2;j++){
    const phase=(u+j*0.5)%1,s=phase/0.56,l=m.leg[j],hx=l.heel.x+m.groundOffset
    if(s>=0.26&&s<=0.62){
     near(l.heel.y,0,1e-3);near(l.toe.y,0,1e-3)
     if(lock[j]!==null&&Math.abs(s-0.26)>0.03)near(hx,lock[j],1e-2)
     lock[j]=hx
    }else lock[j]=null
   }
  }
 }

 // 3c. zWalkDrag asymmetric limp: damaged leg[1] lifts noticeably less than leg[0]
 {
  let max0=0,max1=0
  for(let i=0;i<=80;i++){
   const m=R.sampleZombie('zWalkDrag',i/80,cfg.opts)
   max0=Math.max(max0,-Math.max(m.leg[0].toe.y,m.leg[0].heel.y))
   max1=Math.max(max1,-Math.max(m.leg[1].toe.y,m.leg[1].heel.y))
  }
  assert(max0>8*legS&&max1<max0*0.55,`${cfg.label} zWalkDrag not limping enough: leg0=${max0} leg1=${max1}`)
 }

 // 3d. zWalkReach both wrists reach far ahead of shoulders
 {
  const m=R.sampleZombie('zWalkReach',0.25,cfg.opts)
  for(const j of [0,1]){
   assert(m.arm[j].wrist.x>m.arm[j].shoulder.x+58*armS,`${cfg.label} zWalkReach arm${j} not extended ahead`)
  }
 }

 // 3e. zRunChase airborne frames + forward lunge lean + toe slide check on run stance
 for(const rid of ['zRunChase','zRunStagger']){
  let air=0,toeLock=[null,null]
  const stEnd=rid==='zRunChase'?0.38:0.41
  for(let i=0;i<=120;i++){
   const u=i/120,m=R.sampleZombie(rid,u,cfg.opts)
   if(rid==='zRunChase'&&u===0.25)assert(m.lean>0.40&&m.flightRatio>0.08)
   const clr=Math.min(-Math.max(m.leg[0].toe.y,m.leg[0].heel.y),-Math.max(m.leg[1].toe.y,m.leg[1].heel.y))
   if(clr>3*legS)air++
   for(let j=0;j<2;j++){
    const phase=(u+j*0.5)%1,l=m.leg[j],tx=l.toe.x+m.groundOffset
    if(phase>0.12&&phase<stEnd*0.92){
     if(toeLock[j]!==null)near(tx,toeLock[j],0.25)
     toeLock[j]=tx
    }else toeLock[j]=null
   }
  }
  assert(air>=6,`${cfg.label} ${rid} lacked airborne phase: air=${air}`)
 }

 // 3f. zCrawlDrag: body low along floor + alternating pull hands
 {
  const mA=R.sampleZombie('zCrawlDrag',0.25,cfg.opts),mB=R.sampleZombie('zCrawlDrag',0.75,cfg.opts)
  assert(mA.hip.y>-105*standS,`${cfg.label} zCrawlDrag hip too high: ${mA.hip.y}`)
  assert(mA.arm[0].wrist.x>mB.arm[0].wrist.x+35*armS,`${cfg.label} zCrawlDrag arm0 not alternating pull`)
 }

 // 3g. zAttackClaw & zAttackDouble active claw smear at strike u=0.48
 for(const aid of ['zAttackClaw','zAttackDouble']){
  const m=R.sampleZombie(aid,0.48,cfg.opts)
  assert(m.props.claw&&m.props.claw.alpha>0.4,`${cfg.label} ${aid} missing claw swipe at strike`)
 }

 // 3h. zBiteLunge wide jaw & forward bite at u=0.52..0.56
 {
  const mOpen=R.sampleZombie('zBiteLunge',0.50,cfg.opts),mBite=R.sampleZombie('zBiteLunge',0.56,cfg.opts)
  assert(mOpen.chew>0.7,`${cfg.label} zBiteLunge jaw not open wide`)
  assert(mBite.ear.x>mBite.hip.x+60*standS,`${cfg.label} zBiteLunge head not lunging forward`)
 }

 // 3i. zDeathBack (supine end), zDeathForward (kneel drop mid + prone end), zRiseUnnatural (prone -> standing)
 {
  const dbEnd=R.sampleZombie('zDeathBack',1,cfg.opts)
  assert(dbEnd.supine===true&&dbEnd.lean<-1.1,`${cfg.label} zDeathBack did not end supine: lean=${dbEnd.lean}`)

  const dfMid=R.sampleZombie('zDeathForward',0.35,cfg.opts),dfEnd=R.sampleZombie('zDeathForward',1,cfg.opts)
  assert(dfMid.hip.y>-(B.thigh+72*standS),`${cfg.label} zDeathForward did not drop to knees mid-motion: hip=${dfMid.hip.y}`)
  assert(dfEnd.lean>1.15&&dfEnd.ear.y>-110*standS,`${cfg.label} zDeathForward did not end prone flat: lean=${dfEnd.lean} earY=${dfEnd.ear.y}`)

  const r0=R.sampleZombie('zRiseUnnatural',0,cfg.opts),r1=R.sampleZombie('zRiseUnnatural',1,cfg.opts)
  assert(r0.hip.y>-105*standS&&r1.hip.y<-195*standS,`${cfg.label} zRiseUnnatural rise check failed: start=${r0.hip.y} end=${r1.hip.y}`)
 }
}

console.log('Zombie Motion Rig OK: strict human/zombie separation + 18 zombie actions x 2001 baseline + 8 R08 infected configs x biomechanics verified!')
