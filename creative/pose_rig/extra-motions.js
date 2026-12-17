// Pre-P6 Extra Motion Pack (bundled into F3Rig via // @extraMotions).
// Adds 47 diverse reference-matched actions across 5 groups (78 total in F3Rig):
// 1) เดิน-วิ่งเสริม (8 loops: idleBreath, walkSlow, walkBrisk, walkHeavy, jogLight, runPanic, runClassic, slopeWalk)
// 2) กระโดด-ผาดโผน (9 actions: jumpHop, jumpArc, leapVault, vaultOver, stealthWalk, crawlLow, ladderClimb, bellyCrawl, diveDodge)
// 3) ต่อสู้เสริม (8 actions: martialStance, punchCombo, uppercut, roundKick, lowSweep, flyKick, flyKnee, axeKick)
// 4) อาวุธ-แอคชัน (14 actions: heavyCleave, spearThrust, spearThrow, swordSlash, knifeStab, pushForce, hurtStagger, shotKnockback, koCollapse, getUp, slideDash, pickupLow, pantExhaust, waveCall)
// 5) ปืน-ระยะไกล (8 actions: pistolAim, pistolCrouch, pistolWalk, rifleFire, proneSnipe, rpgFire, bowShoot, grenadeThrow)
Object.assign(movement,{
 // Group 1: เดิน-วิ่งเสริม (Multi-variant walk/run/slope loops + idle breathing)
 idleBreath:{...action('ยืนหายใจ (Idle • M026)','เดิน-วิ่งเสริม',2.40,.50,0,.94),loop:true},
 walkSlow:{...action('เดินช้า V2 (Slow • M029)','เดิน-วิ่งเสริม',1.48,.25,0,.94),loop:true},
 walkBrisk:{...action('เดินรีบ V3 (Brisk • M030)','เดิน-วิ่งเสริม',.82,.25,0,.94),loop:true},
 walkHeavy:{...action('เดินหนัก V4 (Heavy)','เดิน-วิ่งเสริม',1.36,.25,0,.92),loop:true},
 jogLight:{...action('วิ่งเหยาะ V1 (Jog)','เดิน-วิ่งเสริม',.74,.35,0,.90),loop:true},
 runPanic:{...action('วิ่งหนีตาย V3 (Sprint • M032)','เดิน-วิ่งเสริม',.50,.35,0,.88),loop:true},
 runClassic:{...action('วิ่งมาตรฐาน V4 (8-Frame)','เดิน-วิ่งเสริม',.66,.35,0,.88),loop:true},
 slopeWalk:{...action('เดินขึ้นทางลาด (Slope Ramp)','เดิน-วิ่งเสริม',1.14,.25,0,.82,true),loop:true},

 // Group 2: กระโดด-ผาดโผน (Multi-variant jumps, barrier vault, stealth, crawl, ladder, dive)
 jumpHop:action('กระโดดอยู่กับที่ V1 (Hop)','กระโดด-ผาดโผน',.84,.46,0,.76),
 jumpArc:action('กระโดดพุ่งโค้ง V2 (Arc)','กระโดด-ผาดโผน',1.32,.38,40,.66),
 leapVault:action('กระโดดไกล V3 (Hero Leap)','กระโดด-ผาดโผน',1.12,.48,35,.68),
 vaultOver:action('ปีนข้าม (Vault • M069)','กระโดด-ผาดโผน',1.42,.44,40,.72,true),
 stealthWalk:{...action('ย่อตัวย่อง (Stealth • M063)','กระโดด-ผาดโผน',1.34,.25,0,.90),loop:true},
 crawlLow:{...action('หมอบคลาน (Crawl • M061)','กระโดด-ผาดโผน',1.44,.25,20,.88),loop:true},
 ladderClimb:{...action('ปีนบันไดลิง (Ladder Climb)','กระโดด-ผาดโผน',1.36,.25,20,.82,true),loop:true},
 bellyCrawl:{...action('คลานราบคอมมานโด (Belly Crawl)','กระโดด-ผาดโผน',1.56,.25,0,.84),loop:true},
 diveDodge:action('พุ่งหลบลงพื้น (Dive Dodge)','กระโดด-ผาดโผน',1.34,.38,45,.74),

 // Group 3: ต่อสู้เสริม (Combat guard, boxing combos, kicks, sweep, flying strikes)
 martialStance:{...action('ตั้งท่าพร้อมสู้ (Combat)','ต่อสู้เสริม',1.40,.50,0,.90),loop:true},
 punchCombo:action('ชกหมัดชุด 1-2 (Jab-Cross)','ต่อสู้เสริม',.96,.60,20,.88),
 uppercut:action('หมัดเสยอัปเปอร์คัต (Uppercut)','ต่อสู้เสริม',.98,.48,10,.86),
 roundKick:action('เตะตวัดสูง (Roundhouse)','ต่อสู้เสริม',1.04,.45,25,.82),
 lowSweep:action('เตะกวาดพื้น (Low Sweep)','ต่อสู้เสริม',1.12,.46,30,.82),
 flyKick:action('กระโดดถีบกลางอากาศ (Fly Kick)','ต่อสู้เสริม',1.14,.48,35,.74),
 flyKnee:action('เข่าลอยกลางอากาศ (Fly Knee)','ต่อสู้เสริม',1.06,.46,20,.76),
 axeKick:action('เตะสับลงสูง (Axe Kick)','ต่อสู้เสริม',1.08,.38,30,.76),

 // Group 4: อาวุธ-แอคชัน (Pole/Sword/Knife, Push, Hurt/Knockback/KO, Get Up, Slide, Utility)
 heavyCleave:action('ฟาดอาวุธสองมือ (Cleave)','อาวุธ-แอคชัน',1.20,.46,60,.66,true),
 spearThrust:action('แทงพุ่งตัว (Thrust Lunge)','อาวุธ-แอคชัน',1.04,.44,80,.64,true),
 spearThrow:action('ขว้างสุดแรง (Throw)','อาวุธ-แอคชัน',1.12,.50,135,.60,true),
 swordSlash:action('ฟันดาบ 2 จังหวะ (Sword Slash)','อาวุธ-แอคชัน',1.16,.34,65,.68,true),
 knifeStab:action('แทงมีดระยะประชิด (Knife Stab)','อาวุธ-แอคชัน',.88,.44,45,.78,true),
 pushForce:action('ผลักสุดแรง/ดันประตู (Push • M079)','อาวุธ-แอคชัน',1.08,.48,25,.88),
 hurtStagger:action('โดนกระแทก/เซถอย (Hurt • M043)','อาวุธ-แอคชัน',1.08,.24,-45,.82),
 shotKnockback:action('โดนยิง/ระเบิดกระเด็น (Knockback)','อาวุธ-แอคชัน',1.32,.36,-70,.72),
 koCollapse:action('ล้มสลบ/น็อคเอาท์ (KO)','อาวุธ-แอคชัน',1.38,.85,-75,.74),
 getUp:action('ลุกจากพื้น (Get Up • M058)','อาวุธ-แอคชัน',1.46,.48,5,.86),
 slideDash:action('สไลด์ตัวต่ำ (Low Slide)','อาวุธ-แอคชัน',1.18,.46,30,.78),
 pickupLow:action('ก้มเก็บของ (Pick Up • M074)','อาวุธ-แอคชัน',1.26,.48,10,.90),
 pantExhaust:{...action('หอบเหนื่อย (Pant • M053)','อาวุธ-แอคชัน',1.36,.50,0,.90),loop:true},
 waveCall:{...action('โบกมือเรียก/เฮ (Wave • M072)','อาวุธ-แอคชัน',1.30,.35,0,.84),loop:true},

 // Group 5: ปืน-ระยะไกล (Firearms, Prone Sniper, RPG, Bow & Arrow, Grenade)
 pistolAim:action('ยิงปืนพกยืนเล็ง (Pistol Aim)','ปืน-ระยะไกล',1.04,.34,30,.88,true),
 pistolCrouch:action('ยิงปืนพกนั่งคุกเข่า (Pistol Kneel)','ปืน-ระยะไกล',1.10,.45,35,.88,true),
 pistolWalk:{...action('เดินเล็งปืนพก (Tactical Walk)','ปืน-ระยะไกล',1.16,.25,15,.88,true),loop:true},
 rifleFire:action('ยิงปืนไรเฟิล/ลูกซอง (Rifle Burst)','ปืน-ระยะไกล',1.08,.45,30,.84,true),
 proneSnipe:action('หมอบซุ่มยิงสไนเปอร์ (Prone Sniper)','ปืน-ระยะไกล',1.28,.48,0,.84,true),
 rpgFire:action('ยิงจรวดประทับบ่า (RPG Launcher)','ปืน-ระยะไกล',1.24,.46,155,.69,true),
 bowShoot:action('ง้างธนูยิง (Bow & Arrow)','ปืน-ระยะไกล',1.36,.48,125,.69,true),
 grenadeThrow:action('ขว้างระเบิด/ขวดเพลิง (Grenade Lob)','ปืน-ระยะไกล',1.18,.52,40,.72,true)
})

const extraMotionIds=new Set([
 'idleBreath','walkSlow','walkBrisk','walkHeavy','jogLight','runPanic','runClassic','slopeWalk',
 'jumpHop','jumpArc','leapVault','vaultOver','stealthWalk','crawlLow','ladderClimb','bellyCrawl','diveDodge',
 'martialStance','punchCombo','uppercut','roundKick','lowSweep','flyKick','flyKnee','axeKick',
 'heavyCleave','spearThrust','spearThrow','swordSlash','knifeStab','pushForce','hurtStagger','shotKnockback','koCollapse',
 'getUp','slideDash','pickupLow','pantExhaust','waveCall',
 'pistolAim','pistolCrouch','pistolWalk','rifleFire','proneSnipe','rpgFire','bowShoot','grenadeThrow'
])
function isExtraMotion(id){return extraMotionIds.has(id)}

// Build palm guaranteed above floorY for BOTH baseline (withProfile=false) and profile-scaled calls.
function buildSafePalm(style,handS,wrist,handAngle,floorY=0,withProfile=false){
 const hs=withProfile?handS:1
 const isObj=typeof style==='object'&&style!==null
 const spreadW=isObj?style.mixW:+(style==='spread')
 const styleKey=isObj?'spread':style
 const pressW=isObj?(style.press||0):+(styleKey==='flat')
 const baseSrc=isObj?(style.base?hands[style.base]:hands.loose):hands[styleKey]
 const paths=baseSrc.map((row,j)=>[0,2,4,6].map(k=>pt(
  (isObj?mix(row[k],hands.spread[j][k],spreadW):row[k])*hs,
  (isObj?mix(row[k+1],hands.spread[j][k+1],spreadW):row[k+1])*hs
 )))
 const thumb=paths.pop()
 const radii=[5.7,5.6,5,4.5,7.2].map(v=>(v/2)*hs)
 const r=handAngle+PI/2,c=cos(r),s=sin(r)
 const worldY=q=>wrist.y+s*q.x+c*q.y
 let drop=0
 const baseY=worldY(pt(12*hs,(8+pressW*0.8)*hs+drop))+1.2*hs
 if(baseY>floorY+1e-7){
  const corr=floorY-baseY
  drop+=c>0.25?corr/c:corr
 }
 let excess=0
 const check=(path,rad)=>{for(const q of path){const y=worldY(q)+rad-floorY;if(y>excess)excess=y}}
 paths.forEach((pa,j)=>check(pa,radii[j]))
 check(thumb,radii[4])
 let digits=paths,th=thumb
 if(excess>1e-6){
  const corr=excess+0.05
  digits=digits.map(pa=>pa.map(q=>pt(q.x-s*corr,q.y-c*corr)))
  th=th.map(q=>pt(q.x-s*corr,q.y-c*corr))
  if(c>0.25)drop-=corr/c
 }
 const palm={thumb:th,digits,spread:spreadW,press:pressW,drop}
 if(withProfile)palm.scale=hs
 return palm
}

function solveExtraArm(hip,lean,i,upperA,foreA,style,P,floorY=0,withProfile=false,rotOverride){
 const B=P.bones,handS=clamp(B.fore/78,0.72,1.12)
 const elbowR=16*(B.fore/78),wristR=10*handS
 const sh=locShoulder(hip,lean,i,P)
 let el=add(sh,B.upper*sin(upperA),B.upper*cos(upperA))
 let wr=add(el,B.fore*sin(foreA),B.fore*cos(foreA))
 if(el.y>floorY-elbowR){
  const target=pt(wr.x,min(wr.y,floorY-wristR))
  const res=clampElbowToFloor(sh,clampArmTarget(sh,target,B),B,elbowR,wristR)
  el=res.elbow;wr=res.wrist
 }else if(wr.y>floorY-wristR){
  const wy=floorY-wristR
  const dx=Math.sign(wr.x-el.x||1)*sqrt(max(0,B.fore*B.fore-(wy-el.y)**2))
  wr=pt(el.x+dx,wy)
 }
 const handAngle=rotOverride!==undefined?rotOverride-PI/2:atan2(wr.y-el.y,wr.x-el.x)-PI/2
 if(style==='fist')return {shoulder:sh,elbow:el,wrist:wr,hand:handAngle,fist:true}
 return {shoulder:sh,elbow:el,wrist:wr,hand:handAngle,palm:buildSafePalm(style,handS,wr,handAngle,floorY,withProfile)}
}

function solveExtraArmIK(hip,lean,i,rawTarget,style,P,floorY=0,withProfile=false,rotOverride,minWristY){
 const B=P.bones,handS=clamp(B.fore/78,0.72,1.12)
 const elbowR=16*(B.fore/78),wristR=10*handS
 const hs=withProfile?handS:1
 const safeFloorY=minWristY!==undefined?minWristY:floorY-wristR-(style==='fist'?0:2*hs)
 const sh=locShoulder(hip,lean,i,P)
 const clamped=clampArmTarget(sh,pt(rawTarget.x,min(rawTarget.y,safeFloorY)),B)
 let {elbow,wrist}=clampElbowToFloor(sh,clamped,B,elbowR,wristR)
 if(wrist.y>safeFloorY){
  const cand=clampArmTarget(sh,pt(wrist.x,safeFloorY),B)
  ;({elbow,wrist}=clampElbowToFloor(sh,cand,B,elbowR,wristR))
 }
 const natural=atan2(wrist.y-elbow.y,wrist.x-elbow.x)
 let rot=natural
 if(rotOverride&&typeof rotOverride==='object'){
  const diff=atan2(sin(rotOverride.angle-natural),cos(rotOverride.angle-natural))
  rot=natural+diff*rotOverride.weight
 }else if(rotOverride!==undefined){
  rot=rotOverride
 }
 const handAngle=rot-PI/2
 if(style==='fist')return {shoulder:sh,elbow,wrist,hand:handAngle,fist:true}
 return {shoulder:sh,elbow,wrist,hand:handAngle,palm:buildSafePalm(style,handS,wrist,handAngle,floorY,withProfile)}
}

function sampleExtraMotion(id,u,P,options={},withProfile=false){
 const B=P.bones,F=P.foot
 const legS=(B.thigh+B.shin)/246
 const standS=(B.thigh+B.shin+F.height)/265
 const xScale=min(P.stride,legS*1.03)
 const wScale=clamp(B.fore/78,0.72,1.12)
 const hs=withProfile?wScale:1
 const armS=(B.upper+B.fore)/164
 const fistGrip=a=>{const ch=cos(a.hand),sh=sin(a.hand);return pt(a.wrist.x+3*hs*ch-5*hs*sh,a.wrist.y+3*hs*sh+5*hs*ch)}
 const stepTrack=(tu,segs,rollFn)=>{
  const s=segs.find((seg,idx)=>idx===segs.length-1||tu<=seg.t1)
  if(s.x!==undefined)return {foot:locPlanted(s.x,rollFn?rollFn(tu):0,F,0),planted:true}
  const sw=clamp((tu-s.t0)/max(1e-5,s.t1-s.t0)),e=step(0,1,sw)
  const fa=locPlanted(s.x0,s.roll0||0,F,0),fb=locPlanted(s.x1,s.roll1||0,F,0)
  const ang=mix(s.roll0||0,s.roll1||0,e)-0.16*sin(PI*sw)
  const ank=pt(mix(fa.ankle.x,fb.ankle.x,e),mix(fa.ankle.y,fb.ankle.y,e)-(s.lift||28)*legS*Math.pow(sin(PI*sw),1.15))
  const f=locFootAt(ank,ang,F),pen=max(f.toe.y,f.heel.y)
  return {foot:pen>0?locFootAt(pt(ank.x,ank.y-pen),ang,F):f,planted:false}
 }
 const infQ=P.infected?0.84:1
 const kneeDrop=(P.kneeBias||0)*52
 const uprightHead=P.asym?P.asym.headCock*sin(u*PI*2+0.7)*0.45:0
 const H0=B.thigh+B.shin+F.height
 const C=(...a)=>curve(u,...a)
 const Cu=(t,...a)=>curve(t,...a)
 const wrap=(core,meta={})=>{
  const out={
   id,u,t:actions[id].seconds*u,...core,
   shock:meta.shock||0,props:meta.props||{}
  }
  if(meta.groundOffset!==undefined)out.groundOffset=meta.groundOffset
  if(meta.cycleTravel!==undefined)out.cycleTravel=meta.cycleTravel
  if(meta.rootSpeed!==undefined)out.rootSpeed=meta.rootSpeed
  if(meta.flightRatio!==undefined)out.flightRatio=meta.flightRatio
  if(meta.supine!==undefined)out.supine=meta.supine
  if(meta.closed!==undefined)out.closed=meta.closed
  if(withProfile){
   out.profile=P.id;out.baseProfile=P.baseId;out.profileSpec=P
   out.bones=B;out.foot=F;out.headScale=P.headScale
  }
  return out
 }

 const buildLoopWalk=cfg=>{
  const stepLen=cfg.stepLen*xScale,cycleTravel=2*stepLen,groundOffset=u*cycleTravel
  const hipDrop=(cfg.dropBase+cfg.dropAmp*cos(4*PI*u-cfg.dropPhase))*standS+kneeDrop
  const hipRaw=pt(cfg.hipX*xScale*sin(4*PI*u-0.4)+cfg.hipBias*xScale,-(H0-hipDrop))
  const lean=(cfg.leanBase+cfg.leanAmp*sin(4*PI*u-0.5)*infQ)+P.leanBias
  const tilt=cfg.tiltBase+cfg.tiltAmp*cos(4*PI*u)+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  const stanceEnd=cfg.stanceEnd,xStart=cfg.xStart*xScale,xEnd=xStart-cycleTravel*stanceEnd
  for(let i=0;i<2;i++){
   const s=(u+i*0.5)%1
   if(s<=stanceEnd){
    const xLoc=xStart-cycleTravel*s
    const heelIn=cfg.heelIn*(1-step(0,0.095,s))
    const toeOut=(P.infected?cfg.toeOut*0.75:cfg.toeOut)*step(cfg.rollStart,stanceEnd,s)
    feet.push(locPlanted(xLoc,heelIn+toeOut,F,0))
    plantedFlags.push(true)
   }else{
    const sw=(s-stanceEnd)/(1-stanceEnd)
    const fTake=locPlanted(xEnd,P.infected?cfg.toeOut*0.75:cfg.toeOut,F,0)
    const fLand=locPlanted(xStart,cfg.heelIn,F,0)
    const drag=P.asym?.footDrag[i]?P.asym.footDrag[i]*1.3*sin(PI*sw):0
    const ang=mix(fTake.angle,fLand.angle,step(0.06,0.92,sw))+0.08*sin(PI*sw)*(1-sw)+drag
    const lift=(P.infected?cfg.lift*0.75:cfg.lift)*legS*Math.pow(sin(PI*Math.pow(sw,0.88)),1.1)
    const ank=pt(mix(fTake.ankle.x,fLand.ankle.x,step(0.03,0.97,sw)),mix(fTake.ankle.y,fLand.ankle.y,sw)-lift)
    const f=locFootAt(ank,ang,F),pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),ang,F):f)
    plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const armSw=side*cfg.armSw*cos(2*PI*u-0.16)*infQ
   const armLag=P.asym?.armLag?P.asym.armLag[i]*0.8:0
   const upA=cfg.armBase+armSw+armLag+(i?0:-P.armClearance*0.006)
   const elbowLag=0.5+0.5*side*cos(2*PI*u-0.5)
   const foA=upA+cfg.elbowMin+cfg.elbowAmp*elbowLag
   return solveExtraArm(hip,lean,i,upA,foA,cfg.style||'loose',P,0,withProfile)
  })
  return {hip,lean,tilt,neck,ear,legs,arm,groundOffset,cycleTravel,flightRatio:0}
 }

 const buildLoopRun=cfg=>{
  const cycleTravel=cfg.cycle*xScale,groundOffset=u*cycleTravel,phase=2*PI*u
  const bounce=(cfg.bBase+cfg.bAmp*cos(2*phase-1.76))*standS+kneeDrop*0.5
  const hipRaw=pt(-5*xScale*cos(2*phase-2.2),-(H0-bounce))
  const leanScale=P.infected?0.90:1
  const lean=(cfg.leanBase+cfg.leanAmp*sin(2*phase-0.8))*leanScale+P.leanBias*0.85
  const tilt=cfg.tiltBase+0.016*sin(2*phase)+P.tiltBias*0.6+uprightHead*0.7
  const feet=[],plantedFlags=[]
  const stanceEnd=cfg.stanceEnd,leadX=cfg.leadX*xScale,pushRoll=cfg.pushRoll*infQ
  for(let i=0;i<2;i++){
   const s=(u+i*0.5)%1
   if(s<=stanceEnd){
    const xLoc=leadX-cycleTravel*s
    const roll=pushRoll*step(cfg.rollStart,stanceEnd,s)
    feet.push(locPlanted(xLoc,roll,F,0));plantedFlags.push(true)
   }else{
    const sw=(s-stanceEnd)/(1-stanceEnd)
    const [thA,shA,pitchA]=arc3(cfg.knots,sw)
    const fwd=hipRaw.x+B.thigh*sin(thA*infQ)+B.shin*sin(shA*infQ)
    const down=hipRaw.y+B.thigh*cos(thA*infQ)+B.shin*cos(shA*infQ)
    const w=step(0,0.12,sw)*(1-step(0.88,1,sw))
    const takeoff=locPlanted(leadX-cycleTravel*stanceEnd,pushRoll,F,0)
    const strike=locPlanted(leadX,0,F,0)
    const baseTarget=sw<0.5?takeoff:strike
    const pitch=mix(baseTarget.angle,pitchA*infQ,w)
    const clear=max(F.toe*sin(pitch),-F.heel*sin(pitch))+F.height*(cos(pitch)-1)
    let ank=pt(mix(baseTarget.ankle.x,fwd,w),min(-clear-F.height,mix(baseTarget.ankle.y,down,w)))
    const dx=ank.x-hipRaw.x,dy=ank.y-hipRaw.y,d=hypot(dx,dy),maxLeg=B.thigh+B.shin-0.35
    if(d>maxLeg)ank=pt(hipRaw.x+dx*(maxLeg/d),hipRaw.y+dy*(maxLeg/d))
    let f=locFootAt(ank,pitch,F),pen=max(f.toe.y,f.heel.y)
    if(pen>0)f=locFootAt(pt(ank.x,ank.y-pen),pitch,F)
    feet.push(f);plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const drive=side*cos(phase+0.28)
   const armLag=P.asym?.armLag?P.asym.armLag[i]*0.7:0
   const upA=(cfg.armBase+cfg.armAmp*drive)*infQ+armLag
   const bend=cfg.bendBase+cfg.bendAmp*drive-0.06*sin(2*phase)
   return solveExtraArm(hip,lean,i,upA,upA+bend,cfg.style||'fist',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{
   groundOffset,cycleTravel,rootSpeed:(cycleTravel/actions[id].seconds)*P.cadence,flightRatio:cfg.flight
  })
 }

 // ==================== GROUP 1: เดิน-วิ่งเสริม ====================
 // 1) IDLE BREATH
 if(id==='idleBreath'){
  const w=2*PI*u
  const hipRaw=pt(2.5*xScale*sin(w),-(H0-(5.5+1.8*sin(w))*standS+kneeDrop))
  const lean=(0.032+0.015*sin(w-0.4)*infQ)+P.leanBias
  const tilt=(0.025+0.012*cos(w-0.6))+P.tiltBias+uprightHead
  const f0=locPlanted(11*xScale,0,F,0),f1=locPlanted(-13*xScale,0,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const upA=side*0.055+0.02*sin(w-0.3)+lean*0.35+(P.asym?.armLag?P.asym.armLag[i]*0.7:0)+(i?0:-P.armClearance*0.007)
   const foA=upA+0.18+0.03*sin(w)
   return solveExtraArm(hip,lean,i,upA,foA,'loose',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 2) WALK SLOW / 3) WALK BRISK / 4) WALK HEAVY / 11) STEALTH WALK
 if(id==='walkSlow'||id==='walkBrisk'||id==='walkHeavy'||id==='stealthWalk'){
  const cfg=id==='walkSlow'?{stepLen:98,dropBase:7.5,dropAmp:4.5,dropPhase:1.2,hipX:2.5,hipBias:0,leanBase:0.035,leanAmp:0.012,tiltBase:0.01,tiltAmp:0.01,stanceEnd:0.64,xStart:54,heelIn:-0.14,toeOut:0.34,rollStart:0.46,lift:18,armBase:-0.01,armSw:0.24,elbowMin:0.14,elbowAmp:0.12}
   :id==='walkBrisk'?{stepLen:154,dropBase:11.5,dropAmp:8.0,dropPhase:1.35,hipX:4.2,hipBias:4,leanBase:0.105,leanAmp:0.024,tiltBase:-0.01,tiltAmp:0.015,stanceEnd:0.54,xStart:85,heelIn:-0.26,toeOut:0.58,rollStart:0.38,lift:32,armBase:-0.04,armSw:0.50,elbowMin:0.36,elbowAmp:0.42}
   :id==='walkHeavy'?{stepLen:112,dropBase:18,dropAmp:9.0,dropPhase:0.85,hipX:5.5,hipBias:-4,leanBase:0.115,leanAmp:0.038,tiltBase:0.06,tiltAmp:0.025,stanceEnd:0.62,xStart:62,heelIn:-0.10,toeOut:0.30,rollStart:0.44,lift:15,armBase:0.04,armSw:0.28,elbowMin:0.16,elbowAmp:0.22}
   :{stepLen:96,dropBase:76,dropAmp:8.5,dropPhase:1.1,hipX:3.5,hipBias:-6,leanBase:0.52,leanAmp:0.025,tiltBase:-0.18,tiltAmp:0.02,stanceEnd:0.60,xStart:54,heelIn:0.02,toeOut:0.32,rollStart:0.42,lift:24,armBase:0.18,armSw:0.28,elbowMin:0.95,elbowAmp:0.22}
  const w=buildLoopWalk(cfg)
  return wrap({hip:w.hip,lean:w.lean,tilt:w.tilt,neck:w.neck,ear:w.ear,leg:w.legs,arm:w.arm},{
   groundOffset:w.groundOffset,cycleTravel:w.cycleTravel,rootSpeed:(w.cycleTravel/actions[id].seconds)*P.cadence,flightRatio:0
  })
 }

 // 5) JOG LIGHT (V1) / 6) RUN PANIC (V3) / 7) RUN CLASSIC (V4 8-Frame)
 if(id==='jogLight'){
  const JOG_KNOTS=V2_RUN_KNOTS.map(([t,a,b,p])=>[t,a*0.86,b*0.94,p*0.84])
  return buildLoopRun({cycle:410,bBase:14.0,bAmp:9.5,leanBase:0.15,leanAmp:0.014,tiltBase:0.03,stanceEnd:0.39,leadX:60,pushRoll:0.50,rollStart:0.18,knots:JOG_KNOTS,armBase:-0.16,armAmp:0.42,bendBase:1.28,bendAmp:0.18,flight:0.22,style:'fist'})
 }
 if(id==='runPanic'){
  const SPRINT_KNOTS=[[0,-.52,-.56,.66],[.12,-.64,-1.36,.98],[.24,-.44,-2.02,1.24],[.42,.08,-1.84,1.00],[.58,.62,-1.10,.54],[.74,1.02,-.32,.20],[.85,.95,.12,.06],[.93,.70,.24,.02],[1,.46,.24,0]]
  return buildLoopRun({cycle:636,bBase:17.0,bAmp:12.0,leanBase:0.365,leanAmp:0.026,tiltBase:0.08,stanceEnd:0.30,leadX:84,pushRoll:0.68,rollStart:0.12,knots:SPRINT_KNOTS,armBase:-0.32,armAmp:0.72,bendBase:1.58,bendAmp:0.28,flight:0.38,style:'fist'})
 }
 if(id==='runClassic'){
  const CLASSIC_KNOTS=V2_RUN_KNOTS.map(([t,a,b,p])=>[t,a*0.96,b*1.02,p*0.92])
  return buildLoopRun({cycle:496,bBase:15.5,bAmp:10.5,leanBase:0.08,leanAmp:0.015,tiltBase:-0.01,stanceEnd:0.35,leadX:68,pushRoll:0.56,rollStart:0.15,knots:CLASSIC_KNOTS,armBase:-0.18,armAmp:0.58,bendBase:1.54,bendAmp:0.20,flight:0.28,style:'fist'})
 }

 // 8) SLOPE WALK (uphill concrete incline, zero slope-slide!)
 if(id==='slopeWalk'){
  const slope=0.268,slopeA=-Math.atan(slope),y0=-80*standS
  const rampY=x=>y0-slope*x
  const rampAnk=(x,ang)=>{
   const sole=pt(x,rampY(x))
   const f=locFootAt(add(sole,F.height*sin(slopeA),-F.height*cos(slopeA)),ang,F)
   const pen=max(f.toe.y-rampY(f.toe.x),f.heel.y-rampY(f.heel.x),f.toe.y,f.heel.y)
   return pen>0?locFootAt(pt(f.ankle.x,f.ankle.y-pen),ang,F):f
  }
  const stepLen=112*xScale,cycleTravel=2*stepLen,groundOffset=u*cycleTravel
  const stanceEnd=0.58,xStart=56*xScale,xEnd=xStart-cycleTravel*stanceEnd
  const hipDrop=(42+5*cos(4*PI*u))*standS+kneeDrop
  const hipRaw=pt(4*xScale*sin(4*PI*u-0.3)+4*xScale,-(H0-hipDrop-y0))
  const lean=(0.20+0.022*sin(4*PI*u))+P.leanBias,tilt=(-0.03+0.012*cos(4*PI*u))+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  for(let i=0;i<2;i++){
   const s=(u+i*0.5)%1
   if(s<=stanceEnd){
    const xLoc=xStart-cycleTravel*s
    const roll=slopeA+0.22*step(0.40,stanceEnd,s)
    feet.push(rampAnk(xLoc,roll))
    plantedFlags.push(true)
   }else{
    const sw=(s-stanceEnd)/(1-stanceEnd)
    const fTake=rampAnk(xEnd,slopeA+0.22),fLand=rampAnk(xStart,slopeA)
    const drag=P.asym?.footDrag[i]?P.asym.footDrag[i]*1.2*sin(PI*sw):0
    const ang=mix(fTake.angle,fLand.angle,step(0.08,0.92,sw))+0.10*sin(PI*sw)+drag
    const lift=34*legS*sin(PI*sw)
    const ank=pt(mix(fTake.ankle.x,fLand.ankle.x,step(0.04,0.96,sw)),mix(fTake.ankle.y,fLand.ankle.y,sw)-lift)
    const f=locFootAt(ank,ang,F)
    const pen=max(f.toe.y-rampY(f.toe.x),f.heel.y-rampY(f.heel.x),f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),ang,F):f)
    plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const upA=0.05+side*0.40*cos(2*PI*u-0.16)*infQ+(P.asym?.armLag?P.asym.armLag[i]*0.7:0)
   const foA=upA+0.36+0.26*(0.5+0.5*side*cos(2*PI*u-0.5))
   return solveExtraArm(hip,lean,i,upA,foA,'loose',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{
   groundOffset,cycleTravel,rootSpeed:(cycleTravel/actions[id].seconds)*P.cadence,flightRatio:0,
   props:{ramp:{slope,y0,offset:groundOffset}}
  })
 }

 // ==================== GROUP 2: กระโดด-ผาดโผน ====================
 // 9) JUMP HOP (V1: vertical spring hop with FORWARD-UP arms!)
 if(id==='jumpHop'){
  const liftY=C(0,0,.18,0,.28,38,.46,84,.64,38,.74,0,1,0)*legS
  const crouch=C(0,6,.16,48,.28,10,.46,20,.64,14,.78,46,1,6)*standS
  const hipRaw=pt(C(0,0,.16,-6,.46,4,.78,4,1,0)*xScale,-(H0-crouch+liftY)+kneeDrop*0.5)
  const lean=C(0,3,.16,18,.32,4,.48,2,.78,16,1,3)*R+P.leanBias
  const tilt=C(0,2,.16,-4,.48,-10,.78,2,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  const inAir=u>0.18&&u<0.74,sw=clamp((u-0.18)/0.56)
  for(let i=0;i<2;i++){
   const sx=(i?-12:12)*xScale
   if(inAir){
    const airTuck=C(0,0,.18,0,.46,46,.74,0,1,0)*legS
    const roll=C(0,0,.18,0,.24,.28,.46,.12,.68,-.18,.74,0,1,0)
    const ank=add(locPlanted(sx,roll,F,0).ankle,i*-4*xScale*sin(PI*sw),-liftY-airTuck)
    const f=locFootAt(ank,roll,F),pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),roll,F):f);plantedFlags.push(false)
   }else{
    feet.push(locPlanted(sx,0,F,0));plantedFlags.push(true)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const upA=C(0,side*0.08,.16,-0.82,.34,2.18,.50,1.95,.78,0.62,1,side*0.08)+(P.asym?.armLag?P.asym.armLag[i]*0.5:0)
   const foA=upA+C(0,0.22,.16,0.58,.34,0.35,.50,0.35,.78,0.58,1,0.22)
   return solveExtraArm(hip,lean,i,upA,foA,'loose',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 10) JUMP ARC (V2: 15-frame leaping arc matching image.png with forward-up swing!)
 if(id==='jumpArc'){
  const ground0=-108*xScale,ground1=148*xScale
  const airX=step(0.24,0.68,u),airY=sin(PI*clamp((u-0.24)/0.44))*104*legS
  const hipX=mix(ground0,ground1,airX)+C(0,0,.18,-10,.30,10,.68,14,.80,4,1,0)*xScale
  const hipStandY=H0-C(0,8,.18,72,.28,12,.48,18,.68,44,.78,74,1,8)*standS+kneeDrop*0.4
  const hipRaw=pt(hipX,-(hipStandY+airY))
  const lean=C(0,4,.18,44,.28,18,.48,8,.68,26,.78,34,1,4)*R+P.leanBias
  const tilt=C(0,2,.18,14,.30,-10,.50,2,.78,10,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  for(let i=0;i<2;i++){
   const off=(i?-12:12)*xScale
   if(u<=0.24){
    feet.push(locPlanted(ground0+off,C(0,0,.14,0,.24,.42)*infQ,F,0));plantedFlags.push(true)
   }else if(u>=0.68){
    feet.push(locPlanted(ground1+off,C(.68,-.28,.78,0,1,0),F,0));plantedFlags.push(true)
   }else{
    const fStart=locPlanted(ground0+off,0.42*infQ,F,0),fEnd=locPlanted(ground1+off,-0.28,F,0)
    const sw=(u-0.24)/0.44
    const pitch=mix(0.42*infQ,-0.28,step(0.2,0.92,sw))+(i?-0.18:0.08)*sin(PI*sw)
    const fold=(i?36:20)*legS*sin(PI*sw),lead=(i?-18:24)*xScale*sin(PI*sw)
    const ank=pt(mix(fStart.ankle.x,fEnd.ankle.x,sw)+lead,mix(fStart.ankle.y,fEnd.ankle.y,sw)-airY-fold)
    const f=locFootAt(ank,pitch,F),pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),pitch,F):f);plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const upA=C(0,side*0.12,.16,-0.95,.38,2.22,.52,1.85,.70,1.05,.80,0.75,1,side*0.12)+(P.asym?.armLag?P.asym.armLag[i]*0.5:0)
   const foA=upA+C(0,0.22,.16,0.32,.38,0.24,.52,0.26,.70,0.32,.80,0.38,1,0.22)
   return solveExtraArm(hip,lean,i,upA,foA,'loose',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 11) LEAP VAULT (V3: Heroic horizontal split-leg leap matching image_3.png J-04..J-08!)
 if(id==='leapVault'){
  const hipX=C(0,-125,.24,-60,.48,45,.74,145,1,155)*xScale
  const airY=sin(PI*clamp((u-0.24)/0.50))*118*legS
  const hipStandY=H0-C(0,12,.22,38,.48,22,.74,48,1,10)*standS+kneeDrop*0.4
  const hipRaw=pt(hipX,-(hipStandY+airY))
  const lean=C(0,18,.24,26,.48,16,.74,22,1,4)*R+P.leanBias
  const tilt=C(0,4,.48,-8,.74,6,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  if(u<=0.24){feet.push(locPlanted(-130*xScale,0.25*step(0.10,0.24,u),F,0));plantedFlags.push(true)}
  else if(u>=0.74){feet.push(locPlanted(170*xScale,-0.25*(1-step(0.74,0.86,u)),F,0));plantedFlags.push(true)}
  else{
   const sw=(u-0.24)/0.50,f0=locPlanted(-130*xScale,0.25,F,0),f1=locPlanted(170*xScale,-0.25,F,0)
   const ank=pt(mix(f0.ankle.x,f1.ankle.x,step(0,0.85,sw))+42*xScale*sin(PI*sw),mix(f0.ankle.y,f1.ankle.y,sw)-airY-56*legS*sin(PI*sw))
   const f=locFootAt(ank,mix(0.25,-0.25,sw)+0.25*sin(PI*sw),F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
  }
  if(u<=0.24){feet.push(locPlanted(-72*xScale,0.62*step(0.10,0.24,u)*infQ,F,0));plantedFlags.push(true)}
  else if(u>=0.74){feet.push(locPlanted(135*xScale,-0.18*(1-step(0.74,0.86,u)),F,0));plantedFlags.push(true)}
  else{
   const sw=(u-0.24)/0.50,f0=locPlanted(-72*xScale,0.62*infQ,F,0),f1=locPlanted(135*xScale,-0.18,F,0)
   const ank=pt(mix(f0.ankle.x,f1.ankle.x,step(0.28,1,sw))-48*xScale*sin(PI*sw),mix(f0.ankle.y,f1.ankle.y,sw)-airY-24*legS*sin(PI*sw))
   const f=locFootAt(ank,mix(0.62,-0.18,sw)+0.45*sin(PI*sw),F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=i===0?C(0,-0.25,.24,-0.75,.48,2.05,.74,0.85,1,0.12):C(0,0.25,.24,0.55,.48,-0.92,.74,-0.35,1,-0.10)
   const foA=upA+(i===0?C(0,0.75,.48,0.26,1,0.22):C(0,0.85,.48,0.45,1,0.22))
   return solveExtraArm(hip,lean,i,upA,foA,'loose',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 12) VAULT OVER (M069: Two-handed physical palm plant ON top of waist-high concrete barrier!)
 if(id==='vaultOver'){
  const vx=72*xScale,vw=68*xScale,vh=148*standS
  const vaultProp={x:vx,width:vw,height:vh}
  const hipX=C(0,-160,.22,-115,.36,-76,.48,-18,.70,136,1,164)*xScale
  const airH=C(0,H0-10*standS,.22,H0-44*standS,.36,vh+56*standS,.48,vh+62*standS,.70,H0-44*standS,1,H0-10*standS)+kneeDrop*0.3
  const hipRaw=pt(hipX,-airH)
  const lean=C(0,14,.22,36,.42,58,.54,48,.72,24,1,6)*R+P.leanBias
  const tilt=C(0,2,.22,-6,.44,-14,.72,4,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  for(let i=0;i<2;i++){
   const off=(i?-14:12)*xScale
   if(u<=0.22){
    feet.push(locPlanted(-156*xScale+off,0.2*step(0.12,0.22,u),F,0));plantedFlags.push(true)
   }else if(u>=0.70){
    feet.push(locPlanted(160*xScale+off,-0.22*(1-step(0.70,0.82,u)),F,0));plantedFlags.push(true)
   }else{
    const sw=(u-0.22)/0.48
    const f0=locPlanted(-156*xScale+off,0.2,F,0),f1=locPlanted(160*xScale+off,-0.22,F,0)
    const needY=-vh-18*legS-(i?14:0)*legS
    const arcY=mix(f0.ankle.y,f1.ankle.y,sw)-vh*1.12*sin(PI*sw)
    const safeY=mix(arcY,min(arcY,needY),sin(PI*sw)**1.4)
    const ank=pt(mix(f0.ankle.x,f1.ankle.x,step(0.05,0.95,sw)),safeY)
    const f=locFootAt(ank,mix(0.2,-0.22,sw)+0.42*sin(PI*sw),F),pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const plantW=step(0.22,0.34,u)*(1-step(0.50,0.66,u))
  const arm=[0,1].map(i=>{
   const freeTgt=pt(hip.x+(i?-8:28)*xScale,hip.y+88*standS)
   const barTgt=pt(vx+(i?-10:12)*xScale,-vh-12*wScale)
   const tgt=pt(mix(freeTgt.x,barTgt.x,plantW),mix(freeTgt.y,barTgt.y,plantW))
   return solveExtraArmIK(hip,lean,i,tgt,{mixW:plantW,press:plantW},P,0,withProfile,{angle:0,weight:plantW})
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{vault:vaultProp}})
 }

 // 13) CRAWL LOW (M061: true stretched 4-limbed quadruped crawl loop!)
 if(id==='crawlLow'){
  const cycleTravel=188*xScale,groundOffset=u*cycleTravel,stanceEnd=0.58,xStart=-18*xScale,xEnd=xStart-cycleTravel*stanceEnd
  const hipRaw=pt(-12*xScale+5*xScale*sin(4*PI*u),-(86*standS+4*sin(4*PI*u)))
  const lean=1.38+0.04*sin(4*PI*u)+P.leanBias*0.4
  const tilt=0.06+0.03*cos(4*PI*u)+P.tiltBias*0.4+uprightHead
  const feet=[],plantedFlags=[]
  for(let i=0;i<2;i++){
   const s=(u+i*0.5)%1
   if(s<=stanceEnd){
    const xLoc=xStart-cycleTravel*s
    feet.push(locPlanted(xLoc,0.28+0.26*step(0.35,stanceEnd,s),F,0));plantedFlags.push(true)
   }else{
    const sw=(s-stanceEnd)/(1-stanceEnd)
    const fTake=locPlanted(xEnd,0.54,F,0),fLand=locPlanted(xStart,0.28,F,0)
    const ank=pt(mix(fTake.ankle.x,fLand.ankle.x,step(0.05,0.95,sw)),mix(fTake.ankle.y,fLand.ankle.y,sw)-26*legS*sin(PI*sw))
    const f=locFootAt(ank,mix(0.54,0.28,sw),F),pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const shTest=locShoulder(hip,lean,0,P)
  const arm=[0,1].map(i=>{
   const s=(u+i*0.5+0.5)%1,plant=s<=0.58
   const handX0=shTest.x+64*xScale,handX1=shTest.x-16*xScale
   const wx=plant?mix(handX0,handX1,s/0.58):mix(handX1,handX0,step(0.05,0.95,(s-0.58)/0.42))
   const lift=plant?0:26*legS*sin(PI*(s-0.58)/0.42),plantW=1-step(0,4,lift)
   return solveExtraArmIK(hip,lean,i,pt(wx,-(12.5*wScale+lift)),{mixW:0.4*plantW,press:plantW},P,0,withProfile,0)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{groundOffset,cycleTravel,rootSpeed:(cycleTravel/actions[id].seconds)*P.cadence,flightRatio:0})
 }

 // 14) LADDER CLIMB (Contralateral vertical climb loop with exact loop closure!)
 if(id==='ladderClimb'){
  const rStep=56*min(legS,B.upper/86),cycleTravel=2*rStep,lx=48*xScale
  const hipRaw=pt(-10*xScale+3*xScale*sin(4*PI*u),-(H0-26*standS+6*standS*cos(4*PI*u))+kneeDrop*0.3)
  const lean=0.14+0.025*sin(4*PI*u)+P.leanBias*0.5,tilt=-0.10+0.02*cos(4*PI*u)+P.tiltBias*0.5+uprightHead
  const feet=[],plantedFlags=[]
  const fBaseY=-124*standS
  for(let i=0;i<2;i++){
   const s=(u+i*0.5)%1
   let yRung,xOut=0
   if(s<=0.55){
    yRung=fBaseY+cycleTravel*s
   }else{
    const sw=(s-0.55)/0.45
    yRung=mix(fBaseY+cycleTravel*0.55,fBaseY,step(0.06,0.94,sw))
    xOut=-22*xScale*sin(PI*sw)
   }
   const ank=pt(lx-14*xScale+xOut,min(-F.height-6,yRung-F.height*0.6))
   const f=locFootAt(ank,0.08,F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),0.08,F):f);plantedFlags.push(false)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const shBase=locShoulder(hip,lean,0,P)
  const arm=[0,1].map(i=>{
   const s=(u+i*0.5+0.5)%1
   const hTopY=shBase.y-92*(B.upper/86)
   let wy,wx=lx+(i?-4:4)*xScale
   if(s<=0.55){
    wy=hTopY+cycleTravel*s
   }else{
    const sw=(s-0.55)/0.45
    wy=mix(hTopY+cycleTravel*0.55,hTopY,step(0.06,0.94,sw))
    wx-=18*xScale*sin(PI*sw)
   }
   return solveExtraArmIK(hip,lean,i,pt(wx,wy),'fist',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{
   groundOffset:u*cycleTravel,cycleTravel,rootSpeed:(cycleTravel/actions[id].seconds)*P.cadence,flightRatio:0,
   props:{ladder:{x:lx,rungStep:rStep,offset:u*cycleTravel,height:540*standS}}
  })
 }

 // 15) BELLY CRAWL (Flat commando crawl on y=0 — pure periodic analytical arms, zero IK flips!)
 if(id==='bellyCrawl'){
  const maxLeg=B.thigh+B.shin
  const hipBase=max(P.hipRadius+16,52*standS)
  const hipRaw=pt(-36*xScale+5*xScale*sin(4*PI*u),-(hipBase+3*sin(4*PI*u)))
  const lean=1.34+0.025*sin(4*PI*u)+P.leanBias*0.15,tilt=0.24+0.02*cos(4*PI*u)+P.tiltBias*0.2+uprightHead
  const feet=[],plantedFlags=[]
  const cycleTravel=92*xScale
  for(let i=0;i<2;i++){
   const s=(u+i*0.5)%1,kick=sin(2*PI*s)
   const ax=hipRaw.x-(0.986-0.008*kick)*maxLeg
   const ay=-F.height-22*legS-(s>0.55?16*legS*sin(PI*(s-0.55)/0.45):0)
   const ang=0.88+0.08*kick
   const f=locFootAt(pt(ax,ay),ang,F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ax,ay-pen),ang,F):f);plantedFlags.push(false)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const ph=2*PI*((u+i*0.5+0.5)%1)
   const upA=1.16+0.24*cos(ph)
   const foA=1.66-0.14*sin(ph)
   const press=0.5+0.5*sin(ph)
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:0.45*press,press},P,0,withProfile,0)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{groundOffset:u*cycleTravel,cycleTravel,rootSpeed:(cycleTravel/actions[id].seconds)*P.cadence,flightRatio:0})
 }

 // 16) DIVE DODGE (Athletic horizontal leap into flat belly landing!)
 if(id==='diveDodge'){
  const maxLeg=B.thigh+B.shin
  const hipFloor=max(P.hipRadius+14,48*standS)
  const hipX=C(0,-145,.18,-105,.44,24,.72,62,1,66)*xScale
  const airY=sin(PI*clamp((u-0.18)/0.48))*74*legS
  const standY=C(0,H0-16*standS,.18,H0-48*standS,.45,112*standS,.70,hipFloor,1,hipFloor)
  const hipRaw=pt(hipX,-max(hipFloor,standY+airY))
  const lean=C(0,.16,.18,.48,.42,1.34,.70,1.42,1,1.44)+P.leanBias*0.2
  const tilt=C(0,.04,.18,-.08,.42,.22,.70,.24,1,.22)+P.tiltBias*0.2+uprightHead
  const feet=[],plantedFlags=[]
  for(let i=0;i<2;i++){
   const off=(i?-12:10)*xScale
   const fStart=locPlanted(-145*xScale+off,0.22*step(0.08,0.18,u),F,0)
   if(u<=0.18){feet.push(fStart);plantedFlags.push(true)}
   else{
    const tr=step(0.18,0.68,u),airA=sin(PI*clamp((u-0.18)/0.50))
    const f0=locPlanted(-145*xScale+off,0.22,F,0)
    const ax=mix(f0.ankle.x,hipRaw.x-(0.988-i*0.008)*maxLeg,tr)
    const ay=mix(f0.ankle.y,-F.height-24*legS,tr)-72*legS*airA
    const pitch=mix(0.22,0.88,tr)+0.22*airA
    const f=locFootAt(pt(ax,ay),pitch,F),pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(ax,ay-pen),pitch,F):f);plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const pressW=step(0.56,0.72,u)
  const arm=[0,1].map(i=>{
   const sh=locShoulder(hip,lean,i,P)
   const reachX=sh.x+C(0,22,.18,-28,.42,135,.72,102,1,96)*(B.upper/86)
   const reachY=C(0,sh.y+110*standS,.18,sh.y+95*standS,.42,sh.y-14*standS,.70,-12.5*wScale,1,-12.5*wScale)
   return solveExtraArmIK(hip,lean,i,pt(reachX,reachY),{mixW:pressW,press:pressW},P,0,withProfile,{angle:0,weight:pressW})
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // ==================== GROUP 3: ต่อสู้เสริม ====================
 // 17) MARTIAL STANCE
 if(id==='martialStance'){
  const w=2*PI*u,bob=7*standS*(0.5-0.5*cos(w))
  const hipRaw=pt(8*xScale*sin(w),-(H0-26*standS-bob+kneeDrop))
  const lean=0.14+0.03*sin(w)+P.leanBias,tilt=0.04+0.02*cos(w)+P.tiltBias+uprightHead
  const f0=locPlanted(54*xScale,0,F,0),f1=locPlanted(-48*xScale,0.12,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>solveExtraArm(hip,lean,i,i===0?0.36+0.05*sin(w):0.56-0.05*sin(w),i===0?2.08+0.06*cos(w):2.45-0.06*cos(w),'fist',P,0,withProfile))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 18) PUNCH COMBO (Crisp Jab u=0.28 + Power Cross u=0.60 with opposite hand tucked at cheek)
 if(id==='punchCombo'){
  const hipRaw=pt(C(0,0,.22,14,.38,8,.60,36,.82,12,1,0)*xScale,-(H0-C(0,22,.24,28,.60,34,1,20)*standS+kneeDrop))
  const lean=C(0,8,.28,18,.44,12,.60,28,.85,12,1,6)*R+P.leanBias
  const tilt=C(0,4,.60,-6,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(52*xScale+C(0,0,.60,26,1,0)*xScale,0,F,0),f1=locPlanted(-50*xScale,C(0,0,.28,.18,.60,.38,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const jab=sin(PI*clamp((u-0.12)/0.28)),cross=sin(PI*clamp((u-0.42)/0.34))
  const arm=[0,1].map(i=>{
   const atk=i===0?jab:cross,idleAtk=i===0?cross:jab
   const upA=mix(mix(0.32,0.14,idleAtk),1.48,atk)
   const foA=mix(mix(2.26,2.58,idleAtk),1.56,atk)
   return solveExtraArm(hip,lean,i,upA,foA,'fist',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 19) UPPERCUT (Deep dip -> clean chin-level rising punch without cell-top clipping)
 if(id==='uppercut'){
  const hipRaw=pt(C(0,0,.22,8,.48,26,1,0)*xScale,-(H0-C(0,20,.22,58,.48,14,1,16)*standS+kneeDrop))
  const lean=C(0,8,.22,28,.48,-8,.78,6,1,6)*R+P.leanBias,tilt=C(0,2,.22,8,.48,-10,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(44*xScale,0,F,0),f1=locPlanted(-42*xScale,C(0,0,.48,.28,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=i===0?C(0,.42,.22,-.12,.48,1.12,.78,.42,1,.38):C(0,.55,.22,.28,.48,-.28,.78,.50,1,.48)
   const foA=i===0?C(0,2.2,.22,.78,.48,2.52,.78,2.25,1,2.2):C(0,2.35,.22,1.9,.48,1.85,1,2.35)
   return solveExtraArm(hip,lean,i,upA,foA,'fist',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 20) ROUNDHOUSE KICK (Sharp high kick with extended snap)
 if(id==='roundKick'){
  const kickEnv=step(0.18,0.44,u)*(1-step(0.56,0.84,u))
  const hipRaw=pt(C(0,0,.44,-16,1,0)*xScale,-(H0-C(0,12,.22,22,.46,14,1,10)*standS+kneeDrop))
  const lean=C(0,6,.22,-10,.46,-30,.76,-4,1,4)*R+P.leanBias,tilt=C(0,2,.46,12,1,2)*R+P.tiltBias+uprightHead
  const fSupport=locPlanted(-18*xScale,0,F,0),feet=[],plantedFlags=[]
  if(u<=0.12||u>=0.88){feet.push(locPlanted(32*xScale,0,F,0),fSupport);plantedFlags.push(true,true)}
  else{
   const snap=step(0.28,0.44,u)*(1-step(0.56,0.74,u))
   const reach=mix(0.68,0.95,snap)*(B.thigh+B.shin)
   const ank=pt(mix(32*xScale,hipRaw.x+reach*0.95,kickEnv),mix(-F.height,hipRaw.y-reach*0.32,kickEnv))
   const f=locFootAt(ank,-1.24*kickEnv,F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f,fSupport);plantedFlags.push(false,true)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>solveExtraArm(hip,lean,i,mix(0.4,i?0.55:-0.45,kickEnv),mix(2.2,i?2.45:1.75,kickEnv),'fist',P,0,withProfile))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 21) AXE KICK (High overhead kick crashing straight down!)
 if(id==='axeKick'){
  const liftEnv=step(0.14,0.38,u)*(1-step(0.48,0.72,u)),chopEnv=step(0.38,0.58,u)*(1-step(0.58,0.82,u))
  const hipRaw=pt(C(0,0,.38,-14,.58,10,1,0)*xScale,-(H0-C(0,12,.18,22,.38,8,.62,24,1,12)*standS+kneeDrop))
  const lean=C(0,6,.18,4,.38,-24,.60,12,1,5)*R+P.leanBias,tilt=C(0,2,.38,10,.60,-4,1,2)*R+P.tiltBias+uprightHead
  const fSupport=locPlanted(-18*xScale,0,F,0),feet=[],plantedFlags=[]
  if(u<=0.12||u>=0.84){feet.push(locPlanted(30*xScale,0,F,0),fSupport);plantedFlags.push(true,true)}
  else{
   const ank=pt(C(.12,30*xScale,.38,hipRaw.x+124*legS,.58,74*xScale,.84,30*xScale),min(-F.height,C(.12,-F.height,.38,hipRaw.y-168*legS,.58,-F.height-14*legS,.84,-F.height)))
   const ang=C(.12,0,.38,-1.38,.58,0.22,.84,0)
   const f=locFootAt(ank,ang,F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),ang,F):f,fSupport);plantedFlags.push(false,true)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const atk=max(liftEnv,chopEnv)
  const arm=[0,1].map(i=>solveExtraArm(hip,lean,i,mix(0.4,i?0.75:-0.45,atk),mix(2.2,i?2.35:1.65,atk),'fist',P,0,withProfile))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 22) LOW SWEEP (Rear palm physically ON floor y=0, rear crouched knee up, straight leg sweep!)
 if(id==='lowSweep'){
  const swEnv=step(0.14,0.42,u)*(1-step(0.62,0.92,u))
  const hipLow=max(P.hipRadius+12,50*standS)
  const hipRaw=pt(mix(0,-48*xScale,swEnv),-(mix(H0-12*standS,hipLow,swEnv)))
  const lean=C(0,5,.44,-52,1,5)*R+P.leanBias,tilt=C(0,2,.44,20,1,2)*R+P.tiltBias+uprightHead
  const fRear=locPlanted(mix(-16,-14,swEnv)*xScale,0.25*swEnv*infQ,F,0)
  const maxExt=(B.thigh+B.shin-9)*0.96
  const sweepAnk=pt(hipRaw.x+maxExt*swEnv+24*xScale*(1-swEnv),-F.height-6*swEnv)
  const fSweepRaw=locFootAt(sweepAnk,-0.32*swEnv,F),swPen=max(fSweepRaw.toe.y,fSweepRaw.heel.y)
  const fSweep=swPen>0?locFootAt(pt(sweepAnk.x,sweepAnk.y-swPen),-0.32*swEnv,F):fSweepRaw
  const feet=[u<0.12||u>0.92?locPlanted(24*xScale,0,F,0):fSweep,fRear]
  const plantedFlags=[u<0.12||u>0.92,true]
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const sh=locShoulder(hip,lean,i,P)
   const braceTgt=i===1?pt(hip.x-42*xScale,-12.5*wScale):pt(hip.x+64*xScale,hip.y-12*standS)
   const restTgt=pt(sh.x+(i?-8:18)*xScale,sh.y+122*(B.fore/78))
   const tgt=pt(mix(restTgt.x,braceTgt.x,swEnv),mix(restTgt.y,braceTgt.y,swEnv))
   return solveExtraArmIK(hip,lean,i,tgt,{mixW:swEnv,press:i===1?swEnv:0},P,0,withProfile,{angle:0,weight:i===1?swEnv:0})
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 23) FLY KICK & 24) FLY KNEE
 if(id==='flyKick'||id==='flyKnee'){
  const isKnee=id==='flyKnee'
  const swAir=clamp((u-0.20)/0.58),airEnv=sin(PI*swAir)
  const airY=airEnv*(isKnee?118:106)*legS
  const hipX=C(0,-95,.46,35,.80,105,1,115)*xScale
  const hipRaw=pt(hipX,-(H0-C(0,14,.20,44,.48,26,.78,44,1,10)*standS+airY)+kneeDrop*0.3)
  const lean=C(0,10,.20,22,.46,isKnee?12:-34,.78,14,1,4)*R+P.leanBias
  const tilt=C(0,2,.46,isKnee?-6:20,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  if(u<=0.20){feet.push(locPlanted(-85*xScale,0,F,0),locPlanted(-110*xScale,0,F,0));plantedFlags.push(true,true)}
  else if(u>=0.78){feet.push(locPlanted(128*xScale,0,F,0),locPlanted(100*xScale,0,F,0));plantedFlags.push(true,true)}
  else{
   const atk=step(0,0.28,swAir)*(1-step(0.72,1,swAir))
   const s0=locPlanted(-85*xScale,0,F,0),e0=locPlanted(128*xScale,0,F,0)
   const s1=locPlanted(-110*xScale,0,F,0),e1=locPlanted(100*xScale,0,F,0)
   const p0x=hipRaw.x+(isKnee?8*xScale:0.97*(B.thigh+B.shin))
   const p0y=hipRaw.y+(isKnee?86:-16)*legS
   const f0=locFootAt(pt(mix(mix(s0.ankle.x,e0.ankle.x,swAir),p0x,atk),mix(mix(s0.ankle.y,e0.ankle.y,swAir)-airY,p0y,atk)),(isKnee?-0.45:-1.18)*atk,F)
   const p1x=hipRaw.x+(isKnee?-62:-50)*xScale,p1y=hipRaw.y+(isKnee?182:128)*legS
   const f1=locFootAt(pt(mix(mix(s1.ankle.x,e1.ankle.x,swAir),p1x,atk),mix(mix(s1.ankle.y,e1.ankle.y,swAir)-airY,p1y,atk)),0.52*atk,F)
   for(const f of [f0,f1]){
    const pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(f.ankle.x,f.ankle.y-pen),f.angle,F):f)
   }
   plantedFlags.push(false,false)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const atk=step(0,0.28,swAir)*(1-step(0.72,1,swAir))
   const upA=isKnee?mix(0.2,-0.65,atk)+i*0.18:mix(0.3,i?0.25:-0.85,atk)
   const foA=isKnee?upA+1.55:upA+(i?1.85:0.45)
   return solveExtraArm(hip,lean,i,upA,foA,'fist',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // ==================== GROUP 4: อาวุธ-แอคชัน ====================
 // 25) HEAVY CLEAVE (Two-handed overhead bearded axe cleave — true 2-hand grip lock & zero foot slide)
 if(id==='heavyCleave'){
  const t0=stepTrack(u,[
   {t0:0,t1:.18,x:36*xScale},{t0:.18,t1:.38,x0:36*xScale,x1:86*xScale,lift:32},
   {t0:.38,t1:.72,x:86*xScale},{t0:.72,t1:.92,x0:86*xScale,x1:36*xScale,lift:26},{t0:.92,t1:1,x:36*xScale}
  ])
  const f1=locPlanted(-52*xScale,C(0,0,.28,0,.48,0.34,.64,0.32,.86,0,1,0)*infQ,F,0)
  const hipRaw=pt(C(0,0,.26,-22,.46,58,.60,62,.82,22,1,0)*xScale,-(H0-C(0,22,.26,30,.46,66,.60,68,1,22)*standS+kneeDrop))
  const lean=C(0,8,.26,-16,.46,36,.60,38,1,8)*R+P.leanBias,tilt=C(0,2,.26,-10,.46,10,.60,10,1,2)*R+P.tiltBias+uprightHead
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[t0.foot,f1],[t0.planted,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const sh0=locShoulder(hip,lean,0,P)
  const angDes=C(0,0.48,.14,-0.22,.26,-0.96,.33,-0.90,.41,0.92,.48,2.24,.60,2.30,.80,1.25,1,0.48)
  const tgt0=pt(
   sh0.x+C(0,66,.14,58,.26,-16,.33,-10,.41,112,.48,114,.60,110,.80,78,1,66)*armS,
   sh0.y+C(0,12,.14,-48,.26,-92,.33,-96,.41,-52,.48,54,.60,62,.80,32,1,12)*armS
  )
  const tgt1=add(tgt0,-30*wScale*sin(angDes),30*wScale*cos(angDes))
  const arm=[solveExtraArmIK(hip,lean,0,tgt0,'fist',P,0,withProfile),solveExtraArmIK(hip,lean,1,tgt1,'fist',P,0,withProfile)]
  const g0=fistGrip(arm[0]),g1=fistGrip(arm[1])
  const poleAng=atan2(g0.x-g1.x,-(g0.y-g1.y))
  const arc=step(0.35,0.43,u)*(1-step(0.47,0.56,u))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{pole:{grip:g0,angle:poleAng,tail:52*(B.collar/163),head:140*(B.collar/163),scale:wScale,tip:'blade',arc}}})
 }

 // 26) SPEAR THRUST (Wide 2-hand spearman lunge at chest level — true shaft lock & thrust streaks)
 if(id==='spearThrust'){
  const t0=stepTrack(u,[
   {t0:0,t1:.18,x:38*xScale},{t0:.18,t1:.38,x0:38*xScale,x1:108*xScale,lift:30},
   {t0:.38,t1:.68,x:108*xScale},{t0:.68,t1:.90,x0:108*xScale,x1:38*xScale,lift:26},{t0:.90,t1:1,x:38*xScale}
  ])
  const f1=locPlanted(-56*xScale,C(0,0,.24,0,.44,0.42,.62,0.40,.86,0,1,0)*infQ,F,0)
  const hipRaw=pt(C(0,0,.22,-26,.44,72,.58,76,1,0)*xScale,-(H0-C(0,24,.22,34,.44,68,.58,68,1,24)*standS+kneeDrop))
  const lean=C(0,8,.22,-8,.44,34,.58,34,1,8)*R+P.leanBias,tilt=C(0,2,.22,-6,.44,8,1,2)*R+P.tiltBias+uprightHead
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[t0.foot,f1],[t0.planted,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const sh0=locShoulder(hip,lean,0,P),sh1=locShoulder(hip,lean,1,P)
  const tgtRear=pt(sh0.x+C(0,-14,.22,-58,.44,54,.58,58,.84,-4,1,-14)*armS,sh0.y+C(0,56,.22,54,.44,34,.58,34,.84,52,1,56)*armS)
  const tgtFront=pt(sh1.x+C(0,78,.22,38,.44,148,.58,150,.84,86,1,78)*armS,sh1.y+C(0,34,.22,44,.44,26,.58,26,.84,34,1,34)*armS)
  const arm=[solveExtraArmIK(hip,lean,0,tgtRear,'fist',P,0,withProfile),solveExtraArmIK(hip,lean,1,tgtFront,'fist',P,0,withProfile)]
  const gRear=fistGrip(arm[0]),gFront=fistGrip(arm[1])
  const poleAng=atan2(gFront.x-gRear.x,-(gFront.y-gRear.y))
  const thrust=step(0.34,0.42,u)*(1-step(0.47,0.56,u))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{pole:{grip:gRear,angle:poleAng,tail:58*(B.collar/163),head:232*(B.collar/163),scale:wScale,tip:'spear',thrust}}})
 }

 // 27) SPEAR THROW (True overhead javelin whip + block-step plant + center-of-balance spear flight)
 if(id==='spearThrow'){
  const poseAt=tu=>{
   const t0=stepTrack(tu,[
    {t0:0,t1:.22,x:34*xScale},{t0:.22,t1:.42,x0:34*xScale,x1:92*xScale,lift:34},
    {t0:.42,t1:.76,x:92*xScale},{t0:.76,t1:.94,x0:92*xScale,x1:34*xScale,lift:26},{t0:.94,t1:1,x:34*xScale}
   ])
   const f1=locPlanted(-52*xScale,Cu(tu,0,0,.28,0,.48,0.48,.72,0.40,.92,0,1,0)*infQ,F,0)
   const hR=pt(Cu(tu,0,-6,.28,-22,.42,16,.50,36,.68,28,1,6)*xScale,-(H0-Cu(tu,0,20,.28,32,.50,48,.70,38,1,20)*standS+kneeDrop))
   const ln=Cu(tu,0,8,.28,-20,.40,4,.50,28,.66,34,1,12)*R+P.leanBias,tl=Cu(tu,0,2,.28,-10,.40,2,.50,6,.66,8,1,2)*R+P.tiltBias+uprightHead
   const {hip,legs}=finalizeLocomotionLegs(hR,[t0.foot,f1],[t0.planted,true],[0,0],B,F,P.hipRadius)
   const neck=up(hip,B.collar,ln),ear=up(neck,B.neck,tl)
   const rel=step(0.49,0.56,tu)
   const arm=[0,1].map(i=>{
    const upA=i===0?Cu(tu,0,3.82,.28,4.55,.40,3.05,.50,2.02,.68,0.72,.88,0.45,1,0.45):Cu(tu,0,1.35,.28,1.72,.40,0.45,.50,-0.55,.68,-0.78,1,0.28)
    const foA=i===0?Cu(tu,0,1.62,.28,3.95,.40,3.95,.50,1.85,.68,0.95,.88,0.70,1,0.70):Cu(tu,0,1.65,.28,1.78,.40,0.95,.50,0.35,.68,-0.15,1,0.65)
    return solveExtraArm(hip,ln,i,upA,foA,i===0?{mixW:rel}:'fist',P,0,withProfile)
   })
   return {hip,lean:ln,tilt:tl,neck,ear,legs,arm}
  }
  const cur=poseAt(u),relPose=poseAt(0.50),relOrigin=fistGrip(relPose.arm[0])
  const fly=clamp((u-0.50)/0.50)
  const thrown=pt(relOrigin.x+280*xScale*fly,min(-24,relOrigin.y-46*fly+62*fly*fly))
  const grip=u<=0.50?fistGrip(cur.arm[0]):thrown
  const pitch=u<=0.50?C(0,1.20,.28,1.26,.40,1.36,.50,1.44):1.44+0.28*fly
  const thrust=u>0.50?clamp(fly*3.5)*(1-0.4*fly):0
  return wrap({hip:cur.hip,lean:cur.lean,tilt:cur.tilt,neck:cur.neck,ear:cur.ear,leg:cur.legs,arm:cur.arm},{props:{pole:{grip,angle:pitch,tail:92*(B.collar/163),head:114*(B.collar/163),scale:wScale,tip:'spear',thrust}}})
 }

 // 28) SWORD SLASH (2-hit diagonal cleave + rising reverse uppercut combo with bold crescent FX)
 if(id==='swordSlash'){
  const t0=stepTrack(u,[
   {t0:0,t1:.14,x:38*xScale},{t0:.14,t1:.30,x0:38*xScale,x1:76*xScale,lift:28},
   {t0:.30,t1:.50,x:76*xScale},{t0:.50,t1:.64,x0:76*xScale,x1:104*xScale,lift:26},
   {t0:.64,t1:.80,x:104*xScale},{t0:.80,t1:.96,x0:104*xScale,x1:38*xScale,lift:28},{t0:.96,t1:1,x:38*xScale}
  ])
  const t1=stepTrack(u,[
   {t0:0,t1:.48,x:-48*xScale},{t0:.48,t1:.64,x0:-48*xScale,x1:-24*xScale,lift:22},
   {t0:.64,t1:.82,x:-24*xScale},{t0:.82,t1:.96,x0:-24*xScale,x1:-48*xScale,lift:20},{t0:.96,t1:1,x:-48*xScale}
  ])
  const hipRaw=pt(C(0,0,.16,-16,.32,38,.50,24,.64,56,.74,58,1,0)*xScale,-(H0-C(0,22,.16,28,.32,54,.50,60,.62,46,.70,26,1,22)*standS+kneeDrop))
  const lean=C(0,8,.16,-14,.32,32,.50,24,.62,18,.70,8,1,8)*R+P.leanBias,tilt=C(0,2,.16,-8,.32,8,.50,10,.70,-6,1,2)*R+P.tiltBias+uprightHead
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[t0.foot,t1.foot],[t0.planted,t1.planted],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const sh0=locShoulder(hip,lean,0,P)
  const ang=C(0,0.52,.16,-0.98,.28,1.18,.36,2.42,.50,2.68,.62,1.22,.68,0.14,.78,0.08,1,0.52)
  const tgt=pt(
   sh0.x+C(0,66,.16,-20,.28,138,.36,104,.50,28,.62,138,.68,114,.78,96,1,66)*armS,
   sh0.y+C(0,14,.16,-88,.28,-28,.36,72,.50,86,.62,-10,.68,-52,.78,-62,1,14)*armS
  )
  const arm=[
   solveExtraArmIK(hip,lean,0,tgt,'fist',P,0,withProfile),
   solveExtraArm(hip,lean,1,C(0,0.2,.16,0.6,.32,-0.72,.50,0.45,.70,-0.88,1,0.2),C(0,1.4,.16,1.6,.32,0.5,.50,1.5,.70,0.2,1,1.4),'fist',P,0,withProfile)
  ]
  const arc=step(0.22,0.31,u)*(1-step(0.35,0.44,u))-step(0.56,0.65,u)*(1-step(0.69,0.78,u))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{weapon:{kind:'sword',grip:fistGrip(arm[0]),angle:ang,length:138,scale:wScale,arc}}})
 }

 // 29) KNIFE STAB (Explosive CQC off-hand check + piston lunge stab + bold tactical knife & thrust FX)
 if(id==='knifeStab'){
  const t0=stepTrack(u,[
   {t0:0,t1:.16,x:38*xScale},{t0:.16,t1:.36,x0:38*xScale,x1:92*xScale,lift:28},
   {t0:.36,t1:.68,x:92*xScale},{t0:.68,t1:.90,x0:92*xScale,x1:38*xScale,lift:24},{t0:.90,t1:1,x:38*xScale}
  ])
  const f1=locPlanted(-50*xScale,C(0,0,.22,0,.44,0.40,.58,0.38,.84,0,1,0)*infQ,F,0)
  const hipRaw=pt(C(0,0,.22,-18,.44,50,.58,52,1,0)*xScale,-(H0-C(0,26,.22,36,.44,62,.58,60,1,26)*standS+kneeDrop))
  const lean=C(0,12,.22,4,.44,34,.58,32,1,12)*R+P.leanBias,tilt=C(0,2,.22,-4,.44,8,1,2)*R+P.tiltBias+uprightHead
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[t0.foot,f1],[t0.planted,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const sh0=locShoulder(hip,lean,0,P),sh1=locShoulder(hip,lean,1,P)
  const tgt=pt(sh0.x+C(0,32,.22,-44,.44,154,.54,152,.68,54,1,32)*armS,sh0.y+C(0,52,.22,58,.44,6,.54,10,.68,62,1,52)*armS)
  const checkW=step(0.10,0.22,u)*(1-step(0.42,0.56,u))
  const chkTgt=pt(sh1.x+C(0,72,.22,124,.44,26,.68,48,1,72)*armS,sh1.y+C(0,10,.22,-14,.44,34,.68,24,1,10)*armS)
  const arm=[solveExtraArmIK(hip,lean,0,tgt,'fist',P,0,withProfile),solveExtraArmIK(hip,lean,1,chkTgt,{mixW:checkW},P,0,withProfile)]
  const ang=C(0,1.28,.22,1.42,.44,1.58,.54,1.62,.68,1.88,1,1.28)
  const thrust=step(0.34,0.42,u)*(1-step(0.47,0.56,u))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{weapon:{kind:'knife',grip:fistGrip(arm[0]),angle:ang,length:80,scale:wScale,thrust}}})
 }

 // 30) PUSH FORCE (M079: deep lean, both palms flat pressing horizontally forward!)
 if(id==='pushForce'){
  const pushW=step(0.26,0.48,u)*(1-step(0.72,0.98,u)),gatherW=step(0.05,0.26,u)*(1-step(0.26,0.48,u))
  const hipRaw=pt(C(0,0,.26,-10,.50,42,1,0)*xScale,-(H0-C(0,14,.26,38,.50,36,1,12)*standS+kneeDrop))
  const lean=C(0,6,.26,8,.50,34,1,6)*R+P.leanBias,tilt=C(0,2,.50,-8,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(C(0,24,.50,64,1,24)*xScale,0,F,0),f1=locPlanted(-48*xScale,C(0,0,.50,.34,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const sh=locShoulder(hip,lean,i,P)
   const tx=sh.x+(18+126*pushW-8*gatherW-i*10)*(B.upper/86)
   const ty=sh.y+(84-82*(gatherW+pushW)+i*6)*(B.fore/78)
   return solveExtraArmIK(hip,lean,i,pt(tx,ty),{mixW:pushW,press:pushW},P,0,withProfile,{angle:0,weight:pushW})
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 31) HURT STAGGER (M043)
 if(id==='hurtStagger'){
  const shock=sin(PI*clamp(u/0.46))
  const hipRaw=pt(C(0,0,.22,-42,.56,-98,.85,-72,1,-68)*xScale,-(H0-C(0,12,.22,26,.54,40,1,12)*standS+kneeDrop))
  const lean=C(0,4,.22,-22,.50,-12,.82,6,1,4)*R+P.leanBias,tilt=C(0,2,.22,-24,.56,8,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  if(u<=0.20){feet.push(locPlanted(14*xScale,0,F,0));plantedFlags.push(true)}
  else if(u>=0.52){feet.push(locPlanted(-58*xScale,0,F,0));plantedFlags.push(true)}
  else{
   const sw=(u-0.20)/0.32,f0=locPlanted(14*xScale,0,F,0),f1=locPlanted(-58*xScale,0,F,0)
   const ank=pt(mix(f0.ankle.x,f1.ankle.x,sw),mix(f0.ankle.y,f1.ankle.y,sw)-28*legS*sin(PI*sw))
   const f=locFootAt(ank,-0.25*sin(PI*sw),F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
  }
  if(u<=0.48){feet.push(locPlanted(-18*xScale,0,F,0));plantedFlags.push(true)}
  else if(u>=0.80){feet.push(locPlanted(-96*xScale,0,F,0));plantedFlags.push(true)}
  else{
   const sw=(u-0.48)/0.32,f0=locPlanted(-18*xScale,0,F,0),f1=locPlanted(-96*xScale,0,F,0)
   const ank=pt(mix(f0.ankle.x,f1.ankle.x,sw),mix(f0.ankle.y,f1.ankle.y,sw)-24*legS*sin(PI*sw))
   const f=locFootAt(ank,-0.2*sin(PI*sw),F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>solveExtraArm(hip,lean,i,C(0,0.1,.22,1.25,.56,0.55,1,0.1*(i?1:-1)),C(0,0.3,.22,2.15,.56,1.15,1,0.3),{mixW:shock},P,0,withProfile))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{shock})
 }

 // 32) SHOT KNOCKBACK (Airborne blast blowback flying off feet into supine crash!)
 if(id==='shotKnockback'){
  const pelvFloor=P.hipRadius+12,airArc=sin(PI*clamp((u-0.14)/0.50))
  const hipRaw=pt(C(0,0,.16,-36,.44,-118,.72,-155,1,-160)*xScale,-max(pelvFloor,H0-C(0,12,.16,28,.44,96,.72,228,1,232)*standS+airArc*54*legS))
  const lean=C(0,4,.16,-32,.44,-72,.72,-92,1,-92)*R+P.leanBias*0.2,tilt=C(0,2,.16,-24,.44,-54,.72,-84,1,-86)*R+P.tiltBias*0.2
  const feet=[],plantedFlags=[]
  for(let i=0;i<2;i++){
   const off=(i?-12:12)*xScale
   if(u<=0.14){feet.push(locPlanted(off,0,F,0));plantedFlags.push(true)}
   else{
    const tr=step(0.14,0.72,u),bnc=sin(PI*clamp((u-0.72)/0.22))*14*legS
    const x=mix(off,(i?58:112)*xScale,tr),r=-C(.14,0,.44,38,.72,72,1,i?44:74)*R
    const lift=48*legS*airArc+bnc
    const f=locPlanted(x,r,F,0)
    feet.push(lift>0.1?locFootAt(add(f.ankle,0,-lift),r,F):f);plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const a=C(0,10,.18,110,.44,142,.72,112,1,82)*R
   const sh=locShoulder(hip,lean,i,P),l=(146-i*14)*(B.fore/78)
   const tgt=add(sh,l*sin(a),min(l*cos(a),-12*wScale-sh.y))
   return solveExtraArmIK(hip,lean,i,tgt,{mixW:C(0,0,.44,1,1,0.5),press:step(0.75,1,u)},P,0,withProfile,0)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{shock:sin(PI*clamp(u/0.42)),supine:u>0.72,closed:step(0.65,0.92,u)})
 }

 // 33) KO COLLAPSE
 if(id==='koCollapse'){
  const pelvFloor=P.hipRadius+12
  const hipRaw=pt(C(0,0,.28,-48,.58,-112,.85,-140,1,-142)*xScale,-max(pelvFloor,H0-C(0,12,.30,52,.58,158,.76,225,1,232)*standS))
  const lean=C(0,4,.26,-24,.58,-48,.78,-84,1,-92)*R+P.leanBias*0.3,tilt=C(0,2,.26,-18,.58,-34,.78,-62,1,-86)*R+P.tiltBias*0.3
  const feet=[],plantedFlags=[]
  for(let i=0;i<2;i++){
   const x=C(0,i?-12:12,.36,i?-10:18,.62,i?18:62,.85,i?48:118,1,i?64:138)*xScale
   const r=-C(0,0,.24,0,.52,24,.76,66,1,i?38:76)*R,lift=C(0,0,.30,0,.56,i?4:24,.78,i?18:10,1,0)*legS
   const f=locPlanted(x,r,F,0)
   feet.push(lift>0.1?locFootAt(add(f.ankle,0,-lift),r,F):f);plantedFlags.push(lift<0.1)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const a=C(0,10,.26,55,.58,118,.82,126,1,82)*R,sh=locShoulder(hip,lean,i,P),l=(148-i*16)*(B.fore/78)
   const tgt=add(sh,l*sin(a),min(l*cos(a),-12*wScale-sh.y))
   return solveExtraArmIK(hip,lean,i,tgt,{mixW:C(0,0,.5,.9,1,0.5),press:step(0.75,1,u)},P,0,withProfile,0)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{shock:sin(PI*clamp(u/0.4)),supine:u>0.75,closed:step(0.55,0.85,u)})
 }

 // 34) GET UP (M058: firm palms press on floor u=0..0.22 then smooth stand)
 if(id==='getUp'){
  const hipRaw=pt(C(0,-14,.42,-6,.75,0,1,0)*xScale,-(H0-C(0,148,.22,128,.42,88,.70,36,1,8)*standS+kneeDrop*0.4))
  const lean=C(0,62,.22,56,.42,38,.70,18,1,4)*R+P.leanBias,tilt=C(0,-8,.36,-10,.70,2,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(28*xScale,0,F,0),f1=locPlanted(-26*xScale,C(0,0.45,.45,0.22,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const brace=1-step(0.24,0.50,u)
  const arm=[0,1].map(i=>{
   const sh=locShoulder(hip,lean,i,P)
   const floorTgt=pt(sh.x+(i?14:32)*xScale,-12.5*wScale)
   const standTgt=pt(sh.x+(i?-8:10)*xScale,sh.y+142*(B.fore/78))
   return solveExtraArmIK(hip,lean,i,pt(mix(standTgt.x,floorTgt.x,brace),mix(standTgt.y,floorTgt.y,brace)),{mixW:brace,press:brace},P,0,withProfile,{angle:0,weight:brace})
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 35) SLIDE DASH (Rear palm physically on floor y=0, straight lead leg!)
 if(id==='slideDash'){
  const slEnv=step(0.18,0.38,u)*(1-step(0.62,0.86,u))
  const hipLow=max(P.hipRadius+12,56*standS)
  const hipRaw=pt(C(0,-110,.36,-36,.62,28,1,115)*xScale,-mix(H0-C(0,22,.18,58,.72,62,1,10)*standS,hipLow,slEnv))
  const lean=C(0,20,.22,-14,.46,-52,.74,18,1,4)*R+P.leanBias,tilt=C(0,4,.46,24,1,2)*R+P.tiltBias+uprightHead
  const s0=locPlanted(-110*xScale,0,F,0),e0=locPlanted(135*xScale,0,F,0)
  const s1=locPlanted(-95*xScale,0,F,0),e1=locPlanted(110*xScale,0,F,0)
  const tr=step(0.18,0.86,u),arc=sin(PI*clamp((u-0.18)/0.68)),maxExt=(B.thigh+B.shin-9)*0.96
  const f0=u<=0.18?s0:u>=0.86?e0:locFootAt(pt(mix(mix(s0.ankle.x,e0.ankle.x,tr),hipRaw.x+maxExt,slEnv),mix(-F.height-14*arc,-F.height-6,slEnv)),-0.55*slEnv,F)
  const f1=u<=0.18?s1:u>=0.86?e1:locFootAt(pt(mix(mix(s1.ankle.x,e1.ankle.x,tr),hipRaw.x+24*xScale,slEnv),mix(-F.height-8*arc,-F.height-2,slEnv)),0.28*slEnv,F)
  const pen0=max(f0.toe.y,f0.heel.y),pen1=max(f1.toe.y,f1.heel.y)
  const feet=[pen0>0?locFootAt(add(f0.ankle,0,-pen0),f0.angle,F):f0,pen1>0?locFootAt(add(f1.ankle,0,-pen1),f1.angle,F):f1]
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,[u<=0.18||u>=0.86,u<=0.18||u>=0.86],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const sh=locShoulder(hip,lean,i,P)
   const slideTgt=i===1?pt(hip.x-42*xScale,-12.5*wScale):pt(hip.x+62*xScale,hip.y-18*standS)
   const restTgt=pt(sh.x+(i?-8:10)*xScale,sh.y+142*(B.fore/78))
   return solveExtraArmIK(hip,lean,i,pt(mix(restTgt.x,slideTgt.x,slEnv),mix(restTgt.y,slideTgt.y,slEnv)),{mixW:slEnv,press:i===1?slEnv:0},P,0,withProfile,{angle:0,weight:i===1?slEnv:0})
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 36) PICKUP LOW (M074)
 if(id==='pickupLow'){
  const bendEnv=step(0.08,0.45,u)*(1-step(0.58,0.94,u))
  const hipRaw=pt(C(0,0,.48,-12,1,0)*xScale,-(H0-C(0,10,.48,122,1,10)*standS+kneeDrop))
  const lean=C(0,4,.48,48,1,4)*R+P.leanBias,tilt=C(0,2,.48,-6,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(24*xScale,0,F,0),f1=locPlanted(-22*xScale,0.22*bendEnv*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const sh=locShoulder(hip,lean,i,P),rest=pt(sh.x+(i?-8:10)*xScale,sh.y+142*(B.fore/78))
   const grab=i===0?pt(f0.toe.x+12*xScale,-16*wScale):pt(hip.x-24*xScale,hip.y+28*standS)
   return solveExtraArmIK(hip,lean,i,pt(mix(rest.x,grab.x,bendEnv),mix(rest.y,grab.y,bendEnv)),'loose',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 37) PANT EXHAUST (M053)
 if(id==='pantExhaust'){
  const w=2*PI*u,heave=sin(2*w)
  const hipRaw=pt(3*xScale*sin(w),-(H0-(44+4*heave)*standS+kneeDrop))
  const lean=(0.56+0.045*heave*infQ)+P.leanBias,tilt=(0.12-0.03*heave)+P.tiltBias+uprightHead
  const f0=locPlanted(18*xScale,0,F,0),f1=locPlanted(-18*xScale,0,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>solveExtraArmIK(hip,lean,i,add(legs[i].knee,6*xScale,-6*standS+2*heave),'loose',P,0,withProfile))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 38) WAVE CALL (M072) — waving cheerfully forward-and-up (+X)
 if(id==='waveCall'){
  const w=2*PI*u
  const hipRaw=pt(4*xScale*sin(w),-(H0-(6+2.5*Math.abs(sin(w)))*standS+kneeDrop))
  const lean=(0.02-0.05*sin(w)*infQ)+P.leanBias,tilt=(-0.03+0.04*cos(2*w))+P.tiltBias+uprightHead
  const f0=locPlanted(13*xScale,0,F,0),f1=locPlanted(-15*xScale,0,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   if(i===1)return solveExtraArm(hip,lean,i,-0.08+0.03*sin(w),0.12+0.03*sin(w),'loose',P,0,withProfile)
   const upA=2.36+0.12*sin(2*w)-(P.asym?.armLag?P.asym.armLag[0]*0.4:0)
   return solveExtraArm(hip,lean,i,upA,upA+0.32+0.32*cos(2*w),'spread',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // ==================== GROUP 5: ปืน-ระยะไกล ====================
 // A short impulse followed by a slower recovery. Keep the light on the same beat.
 const beat=(times,decay=.17)=>{
  let rec=0,flash=0
  for(const t of times){
   const dt=u-t
   rec+=step(0,.035,dt)*(1-step(.035,decay,dt))
   flash+=step(0,.012,dt)*(1-step(.012,.065,dt))
  }
  return {rec,flash}
 }
 const pistolArms=(hip,lean,grip)=>[0,1].map(i=>solveExtraArmIK(hip,lean,i,
  add(grip,-i*8*armS,i*6*armS),'fist',P,0,withProfile))
 if(id==='pistolAim'||id==='pistolCrouch'){
  const kneel=id==='pistolCrouch'
  const {rec,flash}=beat(kneel?[.42]:[.31,.59],.215)
  const down=kneel?step(.02,.33,u)*(1-step(.72,.99,u)):0
  const ready=step(0,.24,u)*(1-step(.82,1,u))
  const f0=locPlanted((kneel?90:48)*legS,0,F)
  const f1=locPlanted((kneel?-174:-56)*legS,.12+1.10*down,F)
  // At full descent solve the pelvis from the rear toe pivot and knee contact.
  const ky=-19*B.shin/122
  const kx=f1.ankle.x+sqrt(max(0,B.shin**2-(ky-f1.ankle.y)**2))
  const hipRaw=pt(mix((kneel?-37:0)*legS,kx,down)-4*rec*legS,
   mix(-H0+(kneel?62:21)*standS,ky-B.thigh,down))
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const lean=.12+.08*ready+.04*down-.055*rec+P.leanBias
  const tilt=.025-.055*ready-.025*rec+P.tiltBias+uprightHead
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const grip=add(locShoulder(hip,lean,0,P),(113+42*ready-10*rec)*armS,(28-56*ready-11*rec)*armS)
  const arm=pistolArms(hip,lean,grip)
  const angle=PI/2+.32*(1-ready)-.20*rec
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{weapon:{kind:'pistol',grip:arm[0].wrist,angle,flash,flashDist:36,scale:wScale}}})
 }

 // 41) PISTOL WALK (Tactical zero-slide loop walk + aimed handgun!)
 if(id==='pistolWalk'){
  const w=buildLoopWalk({stepLen:108,dropBase:14,dropAmp:3.5,dropPhase:1.2,hipX:2.5,hipBias:2,leanBase:0.14,leanAmp:0.012,tiltBase:-0.02,tiltAmp:0.01,stanceEnd:0.60,xStart:60,heelIn:-0.14,toeOut:0.34,rollStart:0.44,lift:20,armBase:0,armSw:0,elbowMin:0.2,elbowAmp:0})
  const sh0=locShoulder(w.hip,w.lean,0,P)
  const sway=sin(4*PI*u)
  const grip=pt(sh0.x+(146+2*sin(2*PI*u))*armS, -H0+16*standS-B.trunk-24*armS+1.8*sway)
  const aimArms=pistolArms(w.hip,w.lean,grip)
  return wrap({hip:w.hip,lean:w.lean,tilt:w.tilt,neck:w.neck,ear:w.ear,leg:w.legs,arm:aimArms},{
   groundOffset:w.groundOffset,cycleTravel:w.cycleTravel,rootSpeed:(w.cycleTravel/actions[id].seconds)*P.cadence,flightRatio:0,
   props:{weapon:{kind:'pistol',grip:aimArms[0].wrist,angle:PI/2+.018*sway,flash:0,scale:wScale}}
  })
 }

 // 42) RIFLE FIRE (3-round burst recoil + shoulder-braced carbine!)
 if(id==='rifleFire'){
  const {rec,flash}=beat([.25,.42,.59],.165)
  const settle=step(0,.2,u)*(1-step(.78,1,u))
  const hipRaw=pt(-7*xScale*rec,-(H0-(24+3*rec)*standS+kneeDrop))
  const lean=0.17+.09*settle-.045*rec+P.leanBias,tilt=-0.02-0.04*rec+P.tiltBias+uprightHead
  const f0=locPlanted(46*xScale,0,F,0),f1=locPlanted(-48*xScale,0.18*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const sh0=locShoulder(hip,lean,0,P)
  const ang=PI/2+.21*(1-settle)-.086*rec
  const grip=add(sh0,(55-4*rec)*wScale*sin(ang),-55*wScale*cos(ang)-6*wScale)
  const foreTgt=add(grip,72*armS*sin(ang),-72*armS*cos(ang))
  const arm=[solveExtraArmIK(hip,lean,0,grip,'fist',P,0,withProfile),solveExtraArmIK(hip,lean,1,foreTgt,'fist',P,0,withProfile)]
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{weapon:{kind:'rifle',grip:arm[0].wrist,angle:ang,length:102,flash,flashDist:106,scale:wScale}}})
 }

 // 43) PRONE SNIPE (Flat sniper on bipod & scope firing clean shot!)
 if(id==='proneSnipe'){
  const maxLeg=B.thigh+B.shin
  const {rec,flash}=beat([.45],.26)
  const breath=sin(2*PI*u)*(1-step(.24,.4,u)+step(.71,1,u))
  const hipRaw=pt(-48*xScale,-max(P.hipRadius+14,48*standS))
  const lean=1.36-.022*rec+.016*breath+P.leanBias*.2,tilt=.28-.05*rec+P.tiltBias*.2+uprightHead
  const feet=[0,1].map(i=>{
   const ax=hipRaw.x-(0.988-i*0.008)*maxLeg,ay=-F.height-24*legS,ang=0.88+i*0.06
   const f=locFootAt(pt(ax,ay),ang,F),pen=max(f.toe.y,f.heel.y)
   return pen>0?locFootAt(pt(ax,ay-pen),ang,F):f
  })
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,[false,false],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const sh0=locShoulder(hip,lean,0,P)
  const ang=PI/2-.035*rec+.009*breath
  const grip=pt(sh0.x+(62-5*rec)*(B.upper/86),sh0.y+(12-4*rec)*(B.fore/78))
  const foreTgt=add(grip,56*armS*sin(ang),-56*armS*cos(ang))
  const arm=[solveExtraArmIK(hip,lean,0,grip,'fist',P,0,withProfile),solveExtraArmIK(hip,lean,1,foreTgt,'fist',P,0,withProfile)]
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{weapon:{kind:'rifle',scope:true,bipod:true,grip:arm[0].wrist,angle:ang,length:120,flash,flashDist:124,scale:wScale}}})
 }

 // 44) RPG FIRE (Shoulder-mounted launcher with backblast & flying rocket!)
 if(id==='rpgFire'){
  const {rec,flash}=beat([.40],.28)
  const ready=step(0,.28,u)*(1-step(.72,1,u))
  const hipRaw=pt(-8*xScale*rec,-(H0-(35+14*ready+5*rec)*standS+kneeDrop))
  const lean=.10+.10*ready-.09*rec+P.leanBias,tilt=.04-.055*rec+P.tiltBias+uprightHead
  const f0=locPlanted(54*xScale,0,F,0),f1=locPlanted(-58*xScale,0.34*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const sh0=locShoulder(hip,lean,0,P)
  const ang=1.49+.24*(1-ready)-.09*rec
  const grip=add(sh0,54*armS*sin(ang),-54*armS*cos(ang)-5*wScale)
  const foreTgt=add(grip,44*armS*sin(ang),-44*armS*cos(ang))
  const arm=[solveExtraArmIK(hip,lean,0,grip,'fist',P,0,withProfile),solveExtraArmIK(hip,lean,1,foreTgt,'fist',P,0,withProfile)]
  const fired=u>0.40
  let proj=null
  if(fired){
   const fly=clamp((u-0.40)/0.60)
   // Follow the release frame, not the moving hand.
   const origin=sampleExtraMotion(id,.40,P,options,withProfile).props.weapon
   const d=98*wScale+410*xScale*fly
   proj={kind:'rocket',x:origin.grip.x+d*sin(origin.angle)-5*wScale*cos(origin.angle),
    y:origin.grip.y-d*cos(origin.angle)-5*wScale*sin(origin.angle),angle:origin.angle,scale:.48*wScale}
  }
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{weapon:{kind:'rpg',fired,grip:arm[0].wrist,angle:ang,flash,flashDist:86,proj,scale:wScale}}})
 }

 // 45) BOW SHOOT (Draw bowstring smoothly -> release flying arrow!)
 if(id==='bowShoot'){
  const poseAt=tu=>{
   const holdW=step(0.15,0.48,tu)*(1-step(0.58,0.88,tu))
   const hR=pt(-8*xScale*holdW,-(H0-22*standS+kneeDrop))
   const ln=0.06-0.10*holdW+P.leanBias,tl=-0.02-0.04*holdW+P.tiltBias+uprightHead
   const f0=locPlanted(46*xScale,0,F,0),f1=locPlanted(-44*xScale,0,F,0)
   const {hip,legs}=finalizeLocomotionLegs(hR,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
   const neck=up(hip,B.collar,ln),ear=up(neck,B.neck,tl)
   const sh1=locShoulder(hip,ln,1,P)
   const bowGrip=add(sh1,(114+42*holdW)*armS,(26-56*holdW+6*step(.58,.68,tu))*armS)
   const pullDist=Cu(tu,0,24,.15,25,.48,131,.58,131,.65,149,.90,62,1,26)*armS
   const drawTgt=add(bowGrip,-pullDist,16*armS*step(.65,.95,tu))
   const arm=[solveExtraArmIK(hip,ln,0,drawTgt,'fist',P,0,withProfile),solveExtraArmIK(hip,ln,1,bowGrip,'fist',P,0,withProfile)]
   return {hip,lean:ln,tilt:tl,neck,ear,legs,arm,bowGrip}
  }
  const cur=poseAt(u),relPose=poseAt(0.58),fired=u>0.58
  let proj=null
  if(fired){
   const fly=clamp((u-0.58)/0.42)
   const tail=relPose.arm[0].wrist
   proj={kind:'arrow',x:tail.x+70*armS+470*xScale*fly,y:tail.y-12*fly+32*fly*fly,angle:PI/2+.11*fly,scale:armS}
  }
  return wrap({hip:cur.hip,lean:cur.lean,tilt:cur.tilt,neck:cur.neck,ear:cur.ear,leg:cur.legs,arm:cur.arm},{
   props:{weapon:{kind:'bow',fired,stringReturn:step(.58,.65,u),arrowScale:armS,grip:cur.arm[1].wrist,drawPt:cur.arm[0].wrist,angle:PI/2,proj,scale:wScale}}
  })
 }

 // 46) GRENADE THROW (Pull pin -> overhand windup -> launch parabolic grenade!)
 if(id==='grenadeThrow'){
  const poseAt=tu=>{
   const hR=pt(Cu(tu,0,0,.32,-22,.52,28,1,6)*xScale,-(H0-Cu(tu,0,16,.32,32,.52,36,1,16)*standS+kneeDrop))
   const ln=Cu(tu,0,6,.32,-18,.52,26,.80,10,1,4)*R+P.leanBias,tl=Cu(tu,0,2,.32,-8,.52,8,1,2)*R+P.tiltBias+uprightHead
   const foot=stepTrack(tu,[{t1:.23,x:28*xScale},{t0:.23,t1:.43,x0:28*xScale,x1:66*xScale,lift:20},{t1:1,x:66*xScale}])
   const f1=locPlanted(-46*xScale,Cu(tu,0,0,.32,0,.56,.55,.86,.12,1,0)*infQ,F,0)
   const {hip,legs}=finalizeLocomotionLegs(hR,[foot.foot,f1],[foot.planted,true],[0,0],B,F,P.hipRadius)
   const neck=up(hip,B.collar,ln),ear=up(neck,B.neck,tl)
   const rel=step(.52,.59,tu)
   // Unwrapped angles keep the wrist above the head throughout the throw.
   const arm=[0,1].map(i=>{
    const upper=i===0?Cu(tu,0,.55,.17,.78,.32,-1.45,.39,-2.08,.455,-3.44,.52,-4.15,.68,-5.90,.85,-6.20,1,-5.98)
     :Cu(tu,0,.55,.17,.78,.34,1.38,.52,-.48,.72,-.86,1,.16)
    const fore=i===0?Cu(tu,0,1.94,.17,2.32,.32,-.52,.39,-1.25,.45,-2.61,.52,-4.34,.68,-5.68,.85,-5.86,1,-5.48)
     :upper+Cu(tu,0,1.22,.17,1.54,.34,.18,.52,.75,1,.35)
    return solveExtraArm(hip,ln,i,upper,fore,{mixW:i===0?rel:0},P,0,withProfile)
   })
   return {hip,lean:ln,tilt:tl,neck,ear,legs,arm}
  }
  const throwPoint=pose=>{const a=pose.arm[0];return add(a.wrist,-26*hs*sin(a.hand),26*hs*cos(a.hand))}
  const cur=poseAt(u),relPose=poseAt(0.52),relOrigin=throwPoint(relPose),fired=u>0.52
  let proj=null
  if(fired){
   const fly=clamp((u-0.52)/0.48)
   proj={kind:'grenade',x:relOrigin.x+250*xScale*fly,y:min(-14,relOrigin.y-155*fly+235*fly*fly),angle:fly*11,scale:wScale}
  }
  return wrap({hip:cur.hip,lean:cur.lean,tilt:cur.tilt,neck:cur.neck,ear:cur.ear,leg:cur.legs,arm:cur.arm},{
   props:{weapon:{kind:'grenade',fired,grip:throwPoint(cur),angle:0,proj,scale:wScale}}
  })
 }

 throw Error('Unknown Extra Motion: '+id)
}
