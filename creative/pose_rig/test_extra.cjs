const assert=require('node:assert/strict')
const R=require('./output/f3-rig.js')

const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
const near=(a,b,eps=1e-4)=>assert(Math.abs(a-b)<=eps,`${a} != ${b} (diff ${Math.abs(a-b)})`)

const extraIds=[
 'idleBreath','walkSlow','walkBrisk','walkHeavy','jogLight','runPanic','runClassic','slopeWalk',
 'jumpHop','jumpArc','leapVault','vaultOver','stealthWalk','crawlLow','ladderClimb','bellyCrawl','diveDodge',
 'martialStance','punchCombo','uppercut','roundKick','lowSweep','flyKick','flyKnee','axeKick',
 'heavyCleave','spearThrust','spearThrow','swordSlash','knifeStab','pushForce','hurtStagger','shotKnockback','koCollapse',
 'getUp','slideDash','pickupLow','pantExhaust','waveCall',
 'pistolAim','pistolCrouch','pistolWalk','rifleFire','proneSnipe','rpgFire','bowShoot','grenadeThrow'
]
const loopIds=[
 'idleBreath','walkSlow','walkBrisk','walkHeavy','jogLight','runPanic','runClassic','slopeWalk',
 'stealthWalk','crawlLow','ladderClimb','bellyCrawl','martialStance','pantExhaust','waveCall','pistolWalk'
]
const walkLike=[
 ['walkSlow',0.64],['walkBrisk',0.54],['walkHeavy',0.62],['stealthWalk',0.60],['pistolWalk',0.60]
]
const runLike=[
 ['jogLight',0.39],['runPanic',0.30],['runClassic',0.35]
]

// 1. All 47 Extra Motions registered (78 total) & default base sample omits profile metadata
assert.equal(Object.keys(R.actions).length,78,`Expected 78 actions, got ${Object.keys(R.actions).length}`)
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
 const B=P.bones,F=P.foot
 const legS=(B.thigh+B.shin)/246
 const standS=(B.thigh+B.shin+F.height)/265
 const handS=Math.min(1.12,Math.max(0.72,B.fore/78))
 const xScale=Math.min(P.stride,legS*1.03)
 const maxLeg=B.thigh+B.shin

 // 2. Exact loop closure for all 16 looping Extra Motions
 for(const lid of loopIds){
  const m0=R.sample(lid,0,cfg.opts),m1=R.sample(lid,1,cfg.opts)
  near(dist(m0.hip,m1.hip),0,1e-3)
  for(let j=0;j<2;j++){
   near(dist(m0.leg[j].ankle,m1.leg[j].ankle),0,1e-3)
   near(dist(m0.arm[j].wrist,m1.arm[j].wrist),0,1e-3)
  }
 }

 // 3. Zero world foot slide for looping walk/stealth/pistolWalk variants
 for(const [wid] of walkLike){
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

 // 3b. SlopeWalk foot flush on angled ramp without penetrating below ramp surface
 {
  const lock=[null,null]
  for(let i=0;i<=120;i++){
   const u=i/120,m=R.sample('slopeWalk',u,cfg.opts),rm=m.props.ramp
   assert(rm&&rm.slope>0.2,`${cfg.label} slopeWalk missing ramp prop`)
   for(let j=0;j<2;j++){
    const l=m.leg[j]
    assert(l.toe.y<=(rm.y0-rm.slope*l.toe.x)+1e-2,`${cfg.label} slopeWalk toe penetrated ramp`)
    assert(l.heel.y<=(rm.y0-rm.slope*l.heel.x)+1e-2,`${cfg.label} slopeWalk heel penetrated ramp`)
    const s=(u+j*0.5)%1,hx=l.heel.x+m.groundOffset
    if(s>=0.10&&s<=0.34){
     if(lock[j]!==null&&Math.abs(s-0.10)>0.015)near(hx,lock[j],1e-2)
     lock[j]=hx
    }else lock[j]=null
   }
  }
 }

 // 4. Zero world toe slide + airborne frames on jogLight, runPanic, runClassic
 for(const [rid,stanceEnd] of runLike){
  let air=0,toeLock=[null,null]
  for(let i=0;i<=120;i++){
   const u=i/120,m=R.sample(rid,u,cfg.opts)
   const clr=Math.min(-Math.max(m.leg[0].toe.y,m.leg[0].heel.y),-Math.max(m.leg[1].toe.y,m.leg[1].heel.y))
   if(clr>(rid==='jogLight'?(P.infected?2.5:5):(rid==='runClassic'?7:12))*legS)air++
   for(let j=0;j<2;j++){
    const s=(u+j*0.5)%1,l=m.leg[j],wx=l.toe.x+m.groundOffset
    if(s>=0.01&&s<=stanceEnd-0.01){
     near(l.toe.y,0,1e-3)
     if(toeLock[j]!==null&&s>0.025)near(wx,toeLock[j],1e-2)
     toeLock[j]=wx
    }else toeLock[j]=null
   }
  }
  const minAir=rid==='jogLight'?(P.infected?6:10):(rid==='runClassic'?(P.infected?8:14):20)
  assert(air>=minAir,`${cfg.label} ${rid} airborne frames low: ${air}`)
 }

 // 5. True airborne flight across jumps, vault, diveDodge, flying strikes, and shotKnockback
 for(const [jid,minFrac] of [['jumpHop',16],['jumpArc',24],['leapVault',26],['vaultOver',22],['flyKick',22],['flyKnee',24],['shotKnockback',14]]){
  let peakClr=0
  for(let i=0;i<=100;i++){
   const m=R.sample(jid,i/100,cfg.opts)
   const clr=Math.min(-Math.max(m.leg[0].toe.y,m.leg[0].heel.y),-Math.max(m.leg[1].toe.y,m.leg[1].heel.y))
   peakClr=Math.max(peakClr,clr)
  }
  assert(peakClr>=minFrac*legS,`${cfg.label} ${jid} peak airborne clearance low: ${peakClr}`)
 }

 // 6. Strict physical contact & direction quality checks (anti-"ไม่เนียน" guards)
 // 6a. vaultOver: BOTH palms physically planted ON barrier top at u=0.40 & ankles clear barrier at peak
 const vPlant=R.sample('vaultOver',0.40,cfg.opts),vPeak=R.sample('vaultOver',0.48,cfg.opts)
 assert(vPeak.props.vault&&vPeak.props.vault.height>0,`${cfg.label} vaultOver missing vault prop`)
 for(let i=0;i<2;i++){
  assert(Math.abs(vPlant.arm[i].wrist.y-(-vPlant.props.vault.height-12*handS))<=16*standS,
   `${cfg.label} vaultOver arm[${i}] floating above barrier: wrY=${vPlant.arm[i].wrist.y} vs -vh=${-vPlant.props.vault.height}`)
 }
 assert(Math.max(vPeak.leg[0].ankle.y,vPeak.leg[1].ankle.y)<-vPeak.props.vault.height*0.85,
  `${cfg.label} vaultOver legs failed to clear barrier`)

 // 6b. lowSweep & slideDash: rear palm braced near floor & lead leg cleanly extended
 for(const lid of ['lowSweep','slideDash']){
  const m=R.sample(lid,0.46,cfg.opts)
  assert(m.arm[1].wrist.y>=-26*handS,`${cfg.label} ${lid} rear wrist floating too high: ${m.arm[1].wrist.y}`)
  assert(dist(m.hip,m.leg[0].ankle)>=0.88*maxLeg,`${cfg.label} ${lid} lead leg not extended cleanly`)
 }

 // 6c. heavyCleave: blade chops forward-downward (> 1.2 rad), NOT backward!
 const hcPeak=R.sample('heavyCleave',0.48,cfg.opts)
 assert(hcPeak.props.pole.tip==='blade'&&hcPeak.props.pole.angle>1.2,
  `${cfg.label} heavyCleave pole angle wrong: ${hcPeak.props.pole.angle}`)

 // 6d. spearThrust horizontal & spearThrow flies forward after u=0.50!
 assert(R.sample('spearThrust',0.44,cfg.opts).props.pole.tip==='spear')
 const stRel=R.sample('spearThrow',0.50,cfg.opts),stFly=R.sample('spearThrow',0.86,cfg.opts)
 assert(stFly.props.pole.tip==='spear'&&stFly.props.pole.grip.x>stRel.props.pole.grip.x+120*xScale,
  `${cfg.label} spearThrow spear did not fly forward: rel=${stRel.props.pole.grip.x} vs fly=${stFly.props.pole.grip.x}`)

 // 6e. jumpHop, jumpArc, leapVault arms swing FORWARD-UP (not backward behind torso!)
 for(const [jid,tu] of [['jumpHop',0.34],['jumpArc',0.34],['leapVault',0.48]]){
  const m=R.sample(jid,tu,cfg.opts)
  assert(m.arm[0].wrist.x>m.arm[0].shoulder.x+10*xScale,
   `${cfg.label} ${jid} arm[0] swung backward at u=${tu}: wr=${m.arm[0].wrist.x} vs sh=${m.arm[0].shoulder.x}`)
 }

 // 6f. New weapons, ladder, bow arrow & grenade projectile flight + knockback/KO supine
 assert(R.sample('ladderClimb',0.50,cfg.opts).props.ladder.rungStep>0)
 assert.equal(R.sample('swordSlash',0.34,cfg.opts).props.weapon.kind,'sword')
 assert.equal(R.sample('knifeStab',0.44,cfg.opts).props.weapon.kind,'knife')
 assert.equal(R.sample('pistolAim',0.34,cfg.opts).props.weapon.kind,'pistol')
 assert.equal(R.sample('pistolCrouch',0.45,cfg.opts).props.weapon.kind,'pistol')
 assert.equal(R.sample('rifleFire',0.45,cfg.opts).props.weapon.kind,'rifle')
 assert.equal(R.sample('proneSnipe',0.48,cfg.opts).props.weapon.scope,true)
 assert(R.sample('rpgFire',0.60,cfg.opts).props.weapon.proj.kind==='rocket')
 const bowRel=R.sample('bowShoot',0.62,cfg.opts),bowFly=R.sample('bowShoot',0.90,cfg.opts)
 assert(bowFly.props.weapon.proj.x>bowRel.props.weapon.proj.x+120*xScale)
 const grRel=R.sample('grenadeThrow',0.56,cfg.opts),grFly=R.sample('grenadeThrow',0.88,cfg.opts)
 assert(grFly.props.weapon.proj.x>grRel.props.weapon.proj.x+120*xScale)

 // 7. Supine KO/Knockback & GetUp standing recovery
 for(const kid of ['koCollapse','shotKnockback']){
  const koEnd=R.sample(kid,1,cfg.opts)
  assert.equal(koEnd.supine,true,`${cfg.label} ${kid} not supine`)
  near(koEnd.closed,1,1e-4)
  assert(koEnd.hip.y>-75,`${cfg.label} ${kid} hip not near ground`)
 }
 const gu0=R.sample('getUp',0,cfg.opts),gu1=R.sample('getUp',1,cfg.opts)
 assert(gu0.hip.y>-195*legS&&gu1.hip.y<-170*legS&&gu1.hip.y<gu0.hip.y-40,`${cfg.label} getUp did not rise from floor`)
}

console.log(`Pre-P6 Extra Motions OK: ${configs.length} profile configs x 47 Extra Motions (78 total) + strict contact guards verified!`)
