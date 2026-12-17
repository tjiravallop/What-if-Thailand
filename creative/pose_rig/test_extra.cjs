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

 // 6c. heavyCleave: overhead windup, deep chop (> 1.85 rad), 2-hand grip aligned on pole axis, slash arc & zero foot slide
 const hcWup=R.sample('heavyCleave',0.26,cfg.opts),hcPeak=R.sample('heavyCleave',0.48,cfg.opts),hcArc=R.sample('heavyCleave',0.42,cfg.opts)
 assert(hcWup.props.pole.angle<-0.8,`${cfg.label} heavyCleave missing overhead windup: ${hcWup.props.pole.angle}`)
 assert(hcPeak.props.pole.tip==='blade'&&hcPeak.props.pole.angle>1.85&&hcArc.props.pole.arc>0.3,
  `${cfg.label} heavyCleave peak/arc wrong: ang=${hcPeak.props.pole.angle} arc=${hcArc.props.pole.arc}`)
 for(const chkU of [0.26,0.45,0.60]){
  const hm=R.sample('heavyCleave',chkU,cfg.opts),pol=hm.props.pole
  const ax=Math.sin(pol.angle),ay=-Math.cos(pol.angle),nx=Math.cos(pol.angle),ny=Math.sin(pol.angle)
  const wScale=Math.min(1.12,Math.max(0.72,B.fore/78))
  const fg=a=>({x:a.wrist.x+3*wScale*Math.cos(a.hand)-5*wScale*Math.sin(a.hand),y:a.wrist.y+3*wScale*Math.sin(a.hand)+5*wScale*Math.cos(a.hand)})
  const g0=fg(hm.arm[0]),g1=fg(hm.arm[1])
  const perp=Math.abs((g1.x-pol.grip.x)*nx+(g1.y-pol.grip.y)*ny),along=(g1.x-pol.grip.x)*ax+(g1.y-pol.grip.y)*ay
  assert(Math.hypot(g0.x-pol.grip.x,g0.y-pol.grip.y)<1.5&&perp<2&&along<0&&along>-pol.tail,
   `${cfg.label} heavyCleave hands off pole at u=${chkU}: perp=${perp} along=${along}`)
 }
 {
  const lx=R.sample('heavyCleave',0.40,cfg.opts).leg[0].heel.x
  for(const cu of [0.48,0.56,0.68])near(R.sample('heavyCleave',cu,cfg.opts).leg[0].heel.x,lx,0.5)
 }

 // 6d. spearThrust: wide 2-hand shaft lock below neck, long thrust + zero slide; spearThrow: true OVERHEAD whip + forward ballistic flight
 const stStart=R.sample('spearThrust',0.22,cfg.opts),stEnd=R.sample('spearThrust',0.44,cfg.opts)
 assert(stEnd.props.pole.tip==='spear'&&stEnd.props.pole.thrust>0.3,`${cfg.label} spearThrust missing thrust FX`)
 assert(stEnd.props.pole.grip.y>stEnd.neck.y+12*standS,`${cfg.label} spearThrust shaft too high near neck`)
 assert(stEnd.props.pole.grip.x-stStart.props.pole.grip.x>90*(B.upper+B.fore)/164,
  `${cfg.label} spearThrust stroke short: ${stEnd.props.pole.grip.x-stStart.props.pole.grip.x}`)
 {
  const wScale=Math.min(1.12,Math.max(0.72,B.fore/78)),armS=(B.upper+B.fore)/164
  const fg=a=>({x:a.wrist.x+3*wScale*Math.cos(a.hand)-5*wScale*Math.sin(a.hand),y:a.wrist.y+3*wScale*Math.sin(a.hand)+5*wScale*Math.cos(a.hand)})
  const pol=stEnd.props.pole,nx=Math.cos(pol.angle),ny=Math.sin(pol.angle)
  const g0=fg(stEnd.arm[0]),g1=fg(stEnd.arm[1])
  assert(dist(stEnd.arm[0].wrist,stEnd.arm[1].wrist)>=60*armS,`${cfg.label} spearThrust hands too close`)
  assert(Math.abs((g1.x-pol.grip.x)*nx+(g1.y-pol.grip.y)*ny)<2&&dist(g0,pol.grip)<1.5,`${cfg.label} spearThrust 2-hand axis drift`)
  const lx=R.sample('spearThrust',0.40,cfg.opts).leg[0].heel.x
  for(const cu of [0.48,0.56,0.64])near(R.sample('spearThrust',cu,cfg.opts).leg[0].heel.x,lx,0.5)
 }
 const thWup=R.sample('spearThrow',0.28,cfg.opts),thWhip=R.sample('spearThrow',0.40,cfg.opts)
 const stRel=R.sample('spearThrow',0.50,cfg.opts),stFly=R.sample('spearThrow',0.86,cfg.opts)
 assert(thWup.arm[0].wrist.y<thWup.arm[0].shoulder.y-18*standS,`${cfg.label} spearThrow windup not high`)
 assert(thWhip.arm[0].wrist.y<thWhip.arm[0].shoulder.y-55*standS,`${cfg.label} spearThrow whip dropped underhand: wrY=${thWhip.arm[0].wrist.y} shY=${thWhip.arm[0].shoulder.y}`)
 assert(stRel.arm[0].wrist.y<stRel.arm[0].shoulder.y-18*standS,`${cfg.label} spearThrow release not overhead`)
 assert(thWup.arm[1].wrist.x>thWup.arm[1].shoulder.x+60*(B.upper+B.fore)/164,`${cfg.label} spearThrow off-hand not aiming`)
 assert(stFly.props.pole.tip==='spear'&&stFly.props.pole.grip.x>stRel.props.pole.grip.x+120*xScale&&stFly.props.pole.thrust>0.2,
  `${cfg.label} spearThrow spear did not fly forward: rel=${stRel.props.pole.grip.x} vs fly=${stFly.props.pole.grip.x}`)

 // 6e. jumpHop, jumpArc, leapVault arms swing FORWARD-UP (not backward behind torso!)
 for(const [jid,tu] of [['jumpHop',0.34],['jumpArc',0.34],['leapVault',0.48]]){
  const m=R.sample(jid,tu,cfg.opts)
  assert(m.arm[0].wrist.x>m.arm[0].shoulder.x+10*xScale,
   `${cfg.label} ${jid} arm[0] swung backward at u=${tu}: wr=${m.arm[0].wrist.x} vs sh=${m.arm[0].shoulder.x}`)
 }

 // 6f. Sword 2-hit cleave+uppercut, Knife tactical CQC lunge, Ladder, Ranged weapons & projectiles
 assert(R.sample('ladderClimb',0.50,cfg.opts).props.ladder.rungStep>0)
 const swWup=R.sample('swordSlash',0.16,cfg.opts),swH1=R.sample('swordSlash',0.33,cfg.opts),swLo=R.sample('swordSlash',0.50,cfg.opts),swH2=R.sample('swordSlash',0.70,cfg.opts)
 assert(swWup.props.weapon.kind==='sword'&&swWup.props.weapon.angle<-0.7&&swH1.props.weapon.arc>0.5,
  `${cfg.label} swordSlash hit1 windup/arc wrong: ang=${swWup.props.weapon.angle} arc=${swH1.props.weapon.arc}`)
 assert(R.sample('swordSlash',0.36,cfg.opts).props.weapon.angle>2.0&&swLo.props.weapon.angle>2.2,`${cfg.label} swordSlash hit1 follow-through shallow`)
 assert(swH2.props.weapon.angle<0.2&&R.sample('swordSlash',0.67,cfg.opts).props.weapon.arc<-0.5,`${cfg.label} swordSlash hit2 reverse arc wrong`)
 assert(swH2.arm[0].wrist.y<R.sample('swordSlash',0.36,cfg.opts).arm[0].wrist.y-70*(B.upper+B.fore)/164,`${cfg.label} swordSlash hit2 failed to rise`)
 const knWup=R.sample('knifeStab',0.22,cfg.opts),knHit=R.sample('knifeStab',0.44,cfg.opts)
 assert(knHit.props.weapon.kind==='knife'&&knHit.props.weapon.thrust>0.3,`${cfg.label} knifeStab missing thrust FX`)
 assert(knHit.arm[0].wrist.x-knWup.arm[0].wrist.x>125*(B.upper+B.fore)/164,`${cfg.label} knifeStab thrust stroke short`)
 assert((knWup.arm[1].wrist.x-knWup.arm[1].shoulder.x)-(knHit.arm[1].wrist.x-knHit.arm[1].shoulder.x)>70*(B.upper+B.fore)/164,`${cfg.label} knifeStab off-hand check failed`)
 {
  const lx=R.sample('knifeStab',0.38,cfg.opts).leg[0].heel.x
  for(const cu of [0.46,0.54,0.64])near(R.sample('knifeStab',cu,cfg.opts).leg[0].heel.x,lx,0.5)
 }
 // Ranged review: test the motion, not only the presence of the prop.
 const ranged=(id,t)=>R.sample(id,t,cfg.opts)
 for(const t of [.35,.45,.60,.70]){
  near(ranged('pistolCrouch',t).leg[1].knee.y,-19*B.shin/122,.2)
 }
 for(const [key,count] of [['pistolAim',2],['pistolCrouch',1],['rifleFire',3],['proneSnipe',1],['rpgFire',1]]){
  let flashes=0,lit=false
  for(let j=0;j<=100;j++){
   const m=ranged(key,j/100),w=m.props.weapon
   near(dist(m.arm[0].wrist,w.grip),0)
   if(w.flash>.05&&!lit)flashes++
   lit=w.flash>.05
  }
  assert.equal(flashes,count,key)
 }
 const walkY=Array.from({length:41},(_,j)=>ranged('pistolWalk',j/40).props.weapon.grip.y)
 assert(Math.max(...walkY)-Math.min(...walkY)<5)
 const wind=ranged('grenadeThrow',.455)
 assert(wind.arm[0].wrist.y<wind.ear.y)
 near(dist(ranged('grenadeThrow',.52).props.weapon.grip,ranged('grenadeThrow',.520001).props.weapon.proj),0,.01)
 near(ranged('bowShoot',.66).props.weapon.stringReturn,1)
 const rocketAt=t=>ranged('rpgFire',t).props.weapon.proj
 near(dist(rocketAt(.45),rocketAt(.55)),dist(rocketAt(.55),rocketAt(.65)))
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
