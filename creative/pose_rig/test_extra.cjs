const assert=require('node:assert/strict')
const R=require('./output/f3-rig.js')

const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
const near=(a,b,eps=1e-4)=>assert(Math.abs(a-b)<=eps,`${a} != ${b} (diff ${Math.abs(a-b)})`)

const extraIds=[
 'idleBreath','walkSlow','walkBrisk','walkHeavy','jogLight','runPanic',
 'jumpHop','jumpArc','leapVault','vaultOver','stealthWalk','crawlLow',
 'martialStance','punchCombo','uppercut','roundKick','lowSweep','flyKick','flyKnee',
 'heavyCleave','spearThrust','spearThrow','pushForce','hurtStagger','koCollapse',
 'getUp','slideDash','pickupLow','pantExhaust','waveCall'
]
const loopIds=[
 'idleBreath','walkSlow','walkBrisk','walkHeavy','jogLight','runPanic',
 'stealthWalk','crawlLow','martialStance','pantExhaust','waveCall'
]
const walkLike=[
 ['walkSlow',0.64],['walkBrisk',0.54],['walkHeavy',0.62],['stealthWalk',0.60]
]
const runLike=[
 ['jogLight',0.39],['runPanic',0.30]
]

// 1. All 30 Extra Motions registered (61 total) & default base sample omits profile metadata
assert.equal(Object.keys(R.actions).length,61,`Expected 61 actions, got ${Object.keys(R.actions).length}`)
for(const id of extraIds){
 assert(Object.hasOwn(R.actions,id),`Missing Extra Motion: ${id}`)
 const bm=R.sample(id,0.5)
 assert.equal(bm.profile,undefined,`Baseline ${id} unexpectedly leaked profile metadata`)
}

const configs=[
 ...Object.keys(R.profiles).map(id=>({label:id,opts:{profile:id}})),
 {label:'R08(R04)',opts:{profile:'R08',baseProfile:'R04'}},
 {label:'R08(R05)',opts:{profile:'R08',baseProfile:'R05'}},
]

for(const cfg of configs){
 const P=R.resolveProfile(cfg.opts.profile,cfg.opts)
 const B=P.bones
 const legS=(B.thigh+B.shin)/246

 // 2. Exact loop closure for all 11 looping Extra Motions
 for(const lid of loopIds){
  const m0=R.sample(lid,0,cfg.opts),m1=R.sample(lid,1,cfg.opts)
  near(dist(m0.hip,m1.hip),0,1e-3)
  for(let j=0;j<2;j++){
   near(dist(m0.leg[j].ankle,m1.leg[j].ankle),0,1e-3)
   near(dist(m0.arm[j].wrist,m1.arm[j].wrist),0,1e-3)
  }
 }

 // 3. Zero world foot slide for looping walk/stealth variants
 for(const [wid,stanceEnd] of walkLike){
  const lock=[null,null]
  for(let i=0;i<=120;i++){
   const u=i/120,m=R.sample(wid,u,cfg.opts)
   for(let j=0;j<2;j++){
    const s=(u+j*0.5)%1,l=m.leg[j],hx=l.heel.x+m.groundOffset
    if(s>=0.11&&s<=0.36){
     near(l.heel.y,0,1e-3);near(l.toe.y,0,1e-3)
     if(lock[j]!==null&&Math.abs(s-0.11)>0.015)near(hx,lock[j],1e-2)
     lock[j]=hx
    }else lock[j]=null
   }
  }
 }

 // 4. Zero world toe slide + airborne frames on jogLight & runPanic
 for(const [rid,stanceEnd] of runLike){
  let air=0,toeLock=[null,null]
  for(let i=0;i<=120;i++){
   const u=i/120,m=R.sample(rid,u,cfg.opts)
   const clr=Math.min(-Math.max(m.leg[0].toe.y,m.leg[0].heel.y),-Math.max(m.leg[1].toe.y,m.leg[1].heel.y))
   if(clr>(rid==='jogLight'?(P.infected?2.5:5):12)*legS)air++
   for(let j=0;j<2;j++){
    const s=(u+j*0.5)%1,l=m.leg[j],wx=l.toe.x+m.groundOffset
    if(s>=0.01&&s<=stanceEnd-0.01){
     near(l.toe.y,0,1e-3)
     if(toeLock[j]!==null&&s>0.025)near(wx,toeLock[j],1e-2)
     toeLock[j]=wx
    }else toeLock[j]=null
   }
  }
  assert(air>=(rid==='jogLight'?(P.infected?6:10):20),`${cfg.label} ${rid} airborne frames low: ${air}`)
 }

 // 5. True airborne flight across jumps, vault & flying attacks
 for(const [jid,minFrac] of [['jumpHop',16],['jumpArc',24],['leapVault',26],['vaultOver',22],['flyKick',22],['flyKnee',24]]){
  let peakClr=0
  for(let i=0;i<=100;i++){
   const m=R.sample(jid,i/100,cfg.opts)
   const clr=Math.min(-Math.max(m.leg[0].toe.y,m.leg[0].heel.y),-Math.max(m.leg[1].toe.y,m.leg[1].heel.y))
   peakClr=Math.max(peakClr,clr)
  }
  assert(peakClr>=minFrac*legS,`${cfg.label} ${jid} peak airborne clearance low: ${peakClr}`)
 }

 // 6. Vault barrier prop & clearance + Pole weapon prop checks
 const vPeak=R.sample('vaultOver',0.48,cfg.opts)
 assert(vPeak.props.vault&&vPeak.props.vault.height>0,`${cfg.label} vaultOver missing vault prop`)
 assert(Math.max(vPeak.leg[0].ankle.y,vPeak.leg[1].ankle.y)<-vPeak.props.vault.height*0.85,`${cfg.label} vaultOver legs failed to clear barrier`)
 assert(R.sample('heavyCleave',0.48,cfg.opts).props.pole.tip==='blade')
 assert(R.sample('spearThrust',0.44,cfg.opts).props.pole.tip==='spear')
 assert(R.sample('spearThrow',0.75,cfg.opts).props.pole.tip==='spear')

 // 7. KO supine + closed eyes at u=1 & GetUp floor-to-standing recovery
 const koEnd=R.sample('koCollapse',1,cfg.opts)
 assert.equal(koEnd.supine,true,`${cfg.label} koCollapse not supine`)
 near(koEnd.closed,1,1e-4)
 assert(koEnd.hip.y>-75,`${cfg.label} koCollapse hip not near ground`)
 const gu0=R.sample('getUp',0,cfg.opts),gu1=R.sample('getUp',1,cfg.opts)
 assert(gu0.hip.y>-195*legS&&gu1.hip.y<-170*legS&&gu1.hip.y<gu0.hip.y-40,`${cfg.label} getUp did not rise from floor`)
}

console.log(`Pre-P6 Extra Motions OK: ${configs.length} profile configs x 30 Extra Motions (61 total) verified!`)
