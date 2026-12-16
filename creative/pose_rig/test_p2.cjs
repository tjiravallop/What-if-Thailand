const assert=require('node:assert/strict')
const R=require('./output/f3-rig.js')

const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
const near=(a,b,eps=1e-4)=>assert(Math.abs(a-b)<=eps,`${a} != ${b} (diff ${Math.abs(a-b)})`)

const profileIds=Object.keys(R.profiles)
assert.deepEqual(profileIds,['R01','R02','R03','R04','R05','R06','R07','R08'])
assert.throws(()=>R.resolveProfile('R99'))
assert.throws(()=>R.resolveProfile('R08',{baseProfile:'R99'}))

const r08Child=R.resolveProfile('R08',{baseProfile:'R04'})
assert.equal(r08Child.id,'R08')
assert.equal(r08Child.baseId,'R04')
assert.equal(r08Child.infected,true)
assert.deepEqual(r08Child.bones,R.profiles.R04.bones)
assert(r08Child.leanBias>R.profiles.R04.leanBias)

const configs=[
 ...profileIds.map(id=>({label:id,opts:{profile:id}})),
 {label:'R08(R04)',opts:{profile:'R08',baseProfile:'R04'}},
 {label:'R08(R05)',opts:{profile:'R08',baseProfile:'R05'}},
]

function checkHands(m,B,isPartner=false){
 const handS=isPartner?1:Math.min(1.12,Math.max(0.72,B.fore/78))
 const tips=[]
 for(const a of m.arm){
  if(m.id==='ride'&&!isPartner){
   assert.equal(a.palm,undefined)
   near(a.hand,-1.35,1e-6)
   continue
  }
  if(a.fist||!a.palm)continue
  const hs=a.palm.scale||handS
  const {digits,thumb,press,drop}=a.palm
  assert.equal(digits.length,4)
  const r=a.hand+Math.PI/2,c=Math.cos(r),s=Math.sin(r)
  const world=q=>({x:a.wrist.x+c*q.x-s*q.y,y:a.wrist.y+s*q.x+c*q.y})
  const paths=[...digits,thumb]
  for(const [i,path] of paths.entries()){
   assert.equal(path.length,4)
   const radius=([5.7,5.6,5,4.5,7.2][i]/2)*hs
   for(const pt of path){
    assert(world(pt).y+radius<=1e-3,`finger below floor (${m.profile||''} ${m.id} u=${m.u.toFixed(3)} y=${world(pt).y+radius})`)
   }
   tips.push(world(path[3]))
  }
  const base=world({x:12*hs,y:(8+press*0.8)*hs+drop}).y+1.2*hs
  assert(base<=1e-3,`palm below floor (${m.profile||''} ${m.id} base=${base})`)
 }
 return tips
}

function checkActor(m,B,hipR,ctxLabel){
 const handS=Math.min(1.12,Math.max(0.72,B.fore/78))
 const elbowR=16*(B.fore/78),wristR=10*handS,kneeR=19*(B.shin/122)
 near(dist(m.hip,m.neck),B.collar,1e-4)
 near(dist(m.neck,m.ear),B.neck,1e-4)
 assert(m.hip.y+hipR<=1e-3,`hip below floor ${ctxLabel}: ${m.hip.y+hipR}`)
 for(let j=0;j<2;j++){
  const a=m.arm[j],l=m.leg[j]
  near(dist(l.hip,l.knee),B.thigh,1e-4)
  near(dist(l.knee,l.ankle),B.shin,1e-4)
  near(dist(a.shoulder,a.elbow),B.upper,1e-4)
  near(dist(a.elbow,a.wrist),B.fore,1e-4)
  assert(Math.max(l.heel.y,l.toe.y,l.knee.y+kneeR)<=1e-3,`leg floor ${ctxLabel}`)
  assert(Math.max(a.elbow.y+elbowR,a.wrist.y+wristR)<=1e-3,`arm floor ${ctxLabel}: elbow=${a.elbow.y+elbowR} wrist=${a.wrist.y+wristR}`)
 }
}

for(const cfg of configs){
 const P=R.resolveProfile(cfg.opts.profile,cfg.opts)
 const B=P.bones
 const handS=Math.min(1.12,Math.max(0.72,B.fore/78))
 const N=400
 for(const [aid,def] of Object.entries(R.actions)){
  let prev=null
  for(let i=0;i<=N;i++){
   const u=i/N
   const m=R.sample(aid,u,cfg.opts)
   assert.equal(m.profile,P.id)
   assert.equal(m.baseProfile,P.baseId)
   checkActor(m,B,P.hipRadius,`${cfg.label} ${aid} u=${u}`)
   const mainTips=checkHands(m,B,false)

   if(aid==='chair'&&u===1){
    near(m.hip.y+P.hipRadius,m.props.chair.top,1e-3)
    for(const l of m.leg){near(l.toe.y,0,1e-3);near(l.heel.y,0,1e-3)}
   }
   if(aid==='squat'){
    for(const l of m.leg){near(l.toe.y,0,1e-3);near(l.heel.y,0,1e-3)}
   }
   if(aid==='ride'){
    const s=m.props.bike
    near(m.hip.y+P.hipRadius,s.seat.y,1e-3)
    for(let j=0;j<2;j++){
     near(m.leg[j].toe.y,s.peg.y,1e-3)
     near(m.leg[j].heel.y,s.peg.y,1e-3)
     near(m.arm[j].wrist.x,s.grip.x+(-9+j*3)*handS,1e-3)
     near(m.arm[j].wrist.y,s.grip.y+2,1e-3)
    }
   }
   if(m.props.bat){
    for(const a of m.arm)near(dist(a.wrist,m.props.bat.grip),13*handS,0.05)
    for(const l of m.leg){near(l.toe.y,0,1e-3);near(l.heel.y,0,1e-3)}
   }
   if(m.partner){
    const z=m.partner
    assert(z.infected)
    checkActor(z,R.bones,24,`${cfg.label} partner ${aid} u=${u}`)
    checkHands(z,R.bones,true)
    const world=q=>({x:z.mirror?-q.x:q.x,y:q.y})
    if(aid==='grapple'){
     for(let j=0;j<2;j++)near(dist(m.arm[j].wrist,world(z.arm[j].wrist)),Math.hypot(9,10),1e-2)
    }else if(m.contact){
     const r=z.tilt,{mouth,target}=m.contact
     const jaw=world({x:z.ear.x+36*Math.cos(r)-23*Math.sin(r),y:z.ear.y+36*Math.sin(r)+23*Math.cos(r)})
     near(dist(jaw,mouth),0,1e-4)
     if(m.fall===undefined&&u>=0.46&&u<=0.73)assert(dist(mouth,target)<22,`${cfg.label} ${aid} bite dist=${dist(mouth,target)}`)
     if(m.fall!==undefined){
      if(m.contact.dip>0.95)assert(dist(mouth,target)<5,`${cfg.label} ${aid} feed dist=${dist(mouth,target)}`)
      if(m.fall>0&&m.fall<0.7)assert(dist(world(z.arm[0].wrist),m.arm[0].shoulder)<47,`${cfg.label} ${aid} grab`)
     }
    }
   }

   const joints=[m.hip,m.ear,...mainTips,...m.arm.flatMap(a=>[a.elbow,a.wrist]),...m.leg.flatMap(l=>[l.knee,l.ankle])]
   if(prev){
    const limit=def.group?18:7.5
    joints.forEach((q,k)=>assert(dist(q,prev[k])<limit,`jump ${cfg.label} ${aid} step=${i} pt=${k} d=${dist(q,prev[k])}`))
   }
   prev=joints
  }
 }

 // Check rush -> feed joins & loops per profile
 for(const rid of ['rushFront','rushBack']){
  const {seconds,next}=R.actions[rid]
  const end=R.sample(rid,1,cfg.opts),first=R.sample(next,0,cfg.opts),loopEnd=R.sample(next,1,cfg.opts)
  near(dist(end.hip,first.hip),0,1e-3)
  near(dist(end.partner.hip,first.partner.hip),0,1e-3)
  near(dist(first.hip,loopEnd.hip),0,1e-3)
  const atBefore=R.atTime(rid,seconds-0.001,{...cfg.opts,follow:true})
  const atAfter=R.atTime(rid,seconds+0.001,{...cfg.opts,follow:true})
  assert(dist(atBefore.hip,atAfter.hip)<1.5,`atTime join jump ${cfg.label} ${rid}`)
 }
}

// Verify default R.sample matches baseline behavior identically
const baseM=R.sample('kick',0.56)
assert.equal(baseM.profile,undefined)
assert.equal(Math.round(dist(baseM.hip,baseM.neck)),163)

console.log(`Master Rig P2 OK: ${configs.length} profile configs x ${Object.keys(R.actions).length} actions x 401 samples + contacts, joins & R08 inheritance verified`)
