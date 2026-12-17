// Pre-P6 Extra Motion Pack (bundled into F3Rig via // @extraMotions).
// Adds 30 diverse reference-matched actions across 4 groups:
// 1) เดิน-วิ่งเสริม (6 loops: idleBreath, walkSlow, walkBrisk, walkHeavy, jogLight, runPanic)
// 2) กระโดด-ผาดโผน (6 actions: jumpHop, jumpArc, leapVault, vaultOver, stealthWalk, crawlLow)
// 3) ต่อสู้เสริม (7 actions: martialStance, punchCombo, uppercut, roundKick, lowSweep, flyKick, flyKnee)
// 4) อาวุธ-แอคชัน (11 actions: heavyCleave, spearThrust, spearThrow, pushForce, hurtStagger, koCollapse, getUp, slideDash, pickupLow, pantExhaust, waveCall)
Object.assign(movement,{
 // Group 1: เดิน-วิ่งเสริม (Multi-variant walk & run loops + idle breathing)
 idleBreath:{...action('ยืนหายใจ (Idle • M026)','เดิน-วิ่งเสริม',2.40,.50,0,.94),loop:true},
 walkSlow:{...action('เดินช้า V2 (Slow • M029)','เดิน-วิ่งเสริม',1.48,.25,0,.94),loop:true},
 walkBrisk:{...action('เดินรีบ V3 (Brisk • M030)','เดิน-วิ่งเสริม',.82,.25,0,.94),loop:true},
 walkHeavy:{...action('เดินหนัก V4 (Heavy)','เดิน-วิ่งเสริม',1.36,.25,0,.92),loop:true},
 jogLight:{...action('วิ่งเหยาะ V1 (Jog)','เดิน-วิ่งเสริม',.74,.35,0,.90),loop:true},
 runPanic:{...action('วิ่งหนีตาย V3 (Sprint • M032)','เดิน-วิ่งเสริม',.50,.35,0,.88),loop:true},

 // Group 2: กระโดด-ผาดโผน (Multi-variant jumps, barrier vault, stealth & crawl)
 jumpHop:action('กระโดดอยู่กับที่ V1 (Hop)','กระโดด-ผาดโผน',.84,.46,0,.72),
 jumpArc:action('กระโดดพุ่งโค้ง V2 (Arc)','กระโดด-ผาดโผน',1.32,.38,50,.64),
 leapVault:action('กระโดดไกล V3 (Hero Leap)','กระโดด-ผาดโผน',1.12,.48,45,.68),
 vaultOver:action('ปีนข้าม (Vault • M069)','กระโดด-ผาดโผน',1.42,.48,25,.68,true),
 stealthWalk:{...action('ย่อตัวย่อง (Stealth • M063)','กระโดด-ผาดโผน',1.34,.25,0,.90),loop:true},
 crawlLow:{...action('หมอบคลาน (Crawl • M061)','กระโดด-ผาดโผน',1.44,.25,0,.86),loop:true},

 // Group 3: ต่อสู้เสริม (Combat guard, boxing combos, roundhouse, low sweep, flying attacks)
 martialStance:{...action('ตั้งท่าพร้อมสู้ (Combat)','ต่อสู้เสริม',1.40,.50,0,.90),loop:true},
 punchCombo:action('ชกหมัดชุด 1-2 (Jab-Cross)','ต่อสู้เสริม',.96,.60,20,.88),
 uppercut:action('หมัดเสยอัปเปอร์คัต (Uppercut)','ต่อสู้เสริม',.98,.48,10,.84),
 roundKick:action('เตะตวัดสูง (Roundhouse)','ต่อสู้เสริม',1.04,.45,20,.82),
 lowSweep:action('เตะกวาดพื้น (Low Sweep)','ต่อสู้เสริม',1.12,.46,30,.82),
 flyKick:action('กระโดดถีบกลางอากาศ (Fly Kick)','ต่อสู้เสริม',1.14,.48,35,.76),
 flyKnee:action('เข่าลอยกลางอากาศ (Fly Knee)','ต่อสู้เสริม',1.06,.46,25,.76),

 // Group 4: อาวุธ-แอคชัน (Weapons cleave/thrust/throw, push, hurt/KO, get up, slide, pickup, pant, wave)
 heavyCleave:action('ฟาดอาวุธสองมือ (Cleave)','อาวุธ-แอคชัน',1.16,.48,30,.72,true),
 spearThrust:action('แทงพุ่งตัว (Thrust Lunge)','อาวุธ-แอคชัน',1.04,.44,40,.74,true),
 spearThrow:action('ขว้างสุดแรง (Throw)','อาวุธ-แอคชัน',1.12,.50,30,.72,true),
 pushForce:action('ผลักสุดแรง/ดันประตู (Push • M079)','อาวุธ-แอคชัน',1.08,.48,20,.88),
 hurtStagger:action('โดนกระแทก/เซถอย (Hurt • M043)','อาวุธ-แอคชัน',1.08,.24,-45,.82),
 koCollapse:action('ล้มสลบ/น็อคเอาท์ (KO)','อาวุธ-แอคชัน',1.38,.85,-75,.74),
 getUp:action('ลุกจากพื้น (Get Up • M058)','อาวุธ-แอคชัน',1.46,.48,5,.84),
 slideDash:action('สไลด์ตัวต่ำ (Low Slide)','อาวุธ-แอคชัน',1.18,.46,25,.78),
 pickupLow:action('ก้มเก็บของ (Pick Up • M074)','อาวุธ-แอคชัน',1.26,.48,10,.90),
 pantExhaust:{...action('หอบเหนื่อย (Pant • M053)','อาวุธ-แอคชัน',1.36,.50,0,.90),loop:true},
 waveCall:{...action('โบกมือเรียก/เฮ (Wave • M072)','อาวุธ-แอคชัน',1.30,.35,0,.84),loop:true}
})

const extraMotionIds=new Set([
 'idleBreath','walkSlow','walkBrisk','walkHeavy','jogLight','runPanic',
 'jumpHop','jumpArc','leapVault','vaultOver','stealthWalk','crawlLow',
 'martialStance','punchCombo','uppercut','roundKick','lowSweep','flyKick','flyKnee',
 'heavyCleave','spearThrust','spearThrow','pushForce','hurtStagger','koCollapse',
 'getUp','slideDash','pickupLow','pantExhaust','waveCall'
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
 const infQ=P.infected?0.84:1
 const kneeDrop=(P.kneeBias||0)*52
 const uprightHead=P.asym?P.asym.headCock*sin(u*PI*2+0.7)*0.45:0
 const H0=B.thigh+B.shin+F.height
 const C=(...a)=>curve(u,...a)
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
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{
   groundOffset,cycleTravel,rootSpeed:(cycleTravel/actions[id].seconds)*P.cadence,flightRatio:0
  })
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
 if(id==='walkSlow'){
  return buildLoopWalk({stepLen:98,dropBase:7.5,dropAmp:4.5,dropPhase:1.2,hipX:2.5,hipBias:0,leanBase:0.035,leanAmp:0.012,tiltBase:0.01,tiltAmp:0.01,stanceEnd:0.64,xStart:54,heelIn:-0.14,toeOut:0.34,rollStart:0.46,lift:18,armBase:-0.01,armSw:0.24,elbowMin:0.14,elbowAmp:0.12})
 }
 if(id==='walkBrisk'){
  return buildLoopWalk({stepLen:154,dropBase:11.5,dropAmp:8.0,dropPhase:1.35,hipX:4.2,hipBias:4,leanBase:0.105,leanAmp:0.024,tiltBase:-0.01,tiltAmp:0.015,stanceEnd:0.54,xStart:85,heelIn:-0.26,toeOut:0.58,rollStart:0.38,lift:32,armBase:-0.04,armSw:0.50,elbowMin:0.36,elbowAmp:0.42})
 }
 if(id==='walkHeavy'){
  return buildLoopWalk({stepLen:112,dropBase:18,dropAmp:9.0,dropPhase:0.85,hipX:5.5,hipBias:-4,leanBase:0.115,leanAmp:0.038,tiltBase:0.06,tiltAmp:0.025,stanceEnd:0.62,xStart:62,heelIn:-0.10,toeOut:0.30,rollStart:0.44,lift:15,armBase:0.04,armSw:0.28,elbowMin:0.16,elbowAmp:0.22})
 }
 if(id==='stealthWalk'){
  return buildLoopWalk({stepLen:98,dropBase:66,dropAmp:8.0,dropPhase:1.1,hipX:3.0,hipBias:-4,leanBase:0.46,leanAmp:0.025,tiltBase:-0.14,tiltAmp:0.02,stanceEnd:0.60,xStart:56,heelIn:0.02,toeOut:0.34,rollStart:0.42,lift:24,armBase:0.10,armSw:0.26,elbowMin:0.55,elbowAmp:0.26})
 }

 // 5) JOG LIGHT (V1) & 6) RUN PANIC (V3)
 if(id==='jogLight'){
  const JOG_KNOTS=V2_RUN_KNOTS.map(([t,a,b,p])=>[t,a*0.86,b*0.94,p*0.84])
  return buildLoopRun({cycle:410,bBase:14.0,bAmp:9.5,leanBase:0.15,leanAmp:0.014,tiltBase:0.03,stanceEnd:0.39,leadX:60,pushRoll:0.50,rollStart:0.18,knots:JOG_KNOTS,armBase:-0.16,armAmp:0.42,bendBase:1.28,bendAmp:0.18,flight:0.22,style:'fist'})
 }
 if(id==='runPanic'){
  const SPRINT_KNOTS=[[0,-.52,-.56,.66],[.12,-.64,-1.36,.98],[.24,-.44,-2.02,1.24],[.42,.08,-1.84,1.00],[.58,.62,-1.10,.54],[.74,1.02,-.32,.20],[.85,.95,.12,.06],[.93,.70,.24,.02],[1,.46,.24,0]]
  return buildLoopRun({cycle:636,bBase:17.0,bAmp:12.0,leanBase:0.365,leanAmp:0.026,tiltBase:0.08,stanceEnd:0.30,leadX:84,pushRoll:0.68,rollStart:0.12,knots:SPRINT_KNOTS,armBase:-0.32,armAmp:0.72,bendBase:1.58,bendAmp:0.28,flight:0.38,style:'fist'})
 }

 // 7) JUMP HOP (V1: vertical spring hop in place)
 if(id==='jumpHop'){
  const liftY=C(0,0,.18,0,.28,36,.46,88,.64,36,.74,0,1,0)*legS
  const crouch=C(0,6,.16,46,.28,12,.46,24,.64,14,.78,44,1,6)*standS
  const hipRaw=pt(C(0,0,.16,-6,.46,4,.78,4,1,0)*xScale,-(H0-crouch+liftY)+kneeDrop*0.5)
  const lean=C(0,3,.16,18,.32,4,.48,2,.78,16,1,3)*R+P.leanBias
  const tilt=C(0,2,.16,-4,.48,-12,.78,2,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  const inAir=u>0.18&&u<0.74
  const sw=clamp((u-0.18)/0.56)
  for(let i=0;i<2;i++){
   const sx=(i?-12:12)*xScale
   if(inAir){
    const airTuck=C(0,0,.18,0,.46,32,.74,0,1,0)*legS
    const roll=C(0,0,.18,0,.24,.28,.46,.12,.68,-.18,.74,0,1,0)
    const xOff=i*-4*xScale*sin(PI*sw)
    const ank=add(locPlanted(sx,roll,F,0).ankle,xOff,-liftY-airTuck)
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
   const upA=C(0,side*0.08,.16,-0.78,.34,-2.45,.50,-2.32,.78,-0.65,1,side*0.08)+(P.asym?.armLag?P.asym.armLag[i]*0.6:0)
   const foA=upA+C(0,0.22,.16,0.65,.34,0.18,.50,0.22,.78,0.62,1,0.22)
   return solveExtraArm(hip,lean,i,upA,foA,'loose',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 8) JUMP ARC (V2: 15-frame leaping arc matching image.png!)
 if(id==='jumpArc'){
  const ground0=-108*xScale,ground1=148*xScale
  const airX=step(0.24,0.68,u)
  const airY=sin(PI*clamp((u-0.24)/0.44))*108*legS
  const hipX=mix(ground0,ground1,airX)+C(0,0,.18,-10,.30,10,.68,14,.80,4,1,0)*xScale
  const hipStandY=H0-C(0,8,.18,74,.28,12,.48,18,.68,46,.78,76,1,8)*standS+kneeDrop*0.4
  const hipRaw=pt(hipX,-(hipStandY+airY))
  const lean=C(0,4,.18,44,.28,18,.48,8,.68,26,.78,34,1,4)*R+P.leanBias
  const tilt=C(0,2,.18,14,.30,-12,.50,2,.78,10,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  for(let i=0;i<2;i++){
   const off=(i?-12:12)*xScale
   if(u<=0.24){
    const r=C(0,0,.14,0,.24,.42)*infQ
    feet.push(locPlanted(ground0+off,r,F,0));plantedFlags.push(true)
   }else if(u>=0.68){
    const r=C(.68,-.28,.78,0,1,0)
    feet.push(locPlanted(ground1+off,r,F,0));plantedFlags.push(true)
   }else{
    const fStart=locPlanted(ground0+off,0.42*infQ,F,0)
    const fEnd=locPlanted(ground1+off,-0.28,F,0)
    const sw=(u-0.24)/0.44
    const pitch=mix(0.42*infQ,-0.28,step(0.2,0.92,sw))+(i?-0.18:0.08)*sin(PI*sw)
    const fold=(i?34:18)*legS*sin(PI*sw)
    const lead=(i?-18:24)*xScale*sin(PI*sw)
    const ank=pt(mix(fStart.ankle.x,fEnd.ankle.x,sw)+lead,mix(fStart.ankle.y,fEnd.ankle.y,sw)-airY-fold)
    const f=locFootAt(ank,pitch,F),pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),pitch,F):f);plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const upA=C(0,side*0.12,.18,-1.18,.34,-2.52,.48,-2.15,.68,-1.28,.78,-1.08,1,side*0.12)+(P.asym?.armLag?P.asym.armLag[i]*0.6:0)
   const foA=upA+C(0,0.22,.18,0.25,.34,0.14,.48,0.22,.68,0.18,.78,0.34,1,0.22)
   return solveExtraArm(hip,lean,i,upA,foA,'loose',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 9) LEAP VAULT (V3: Heroic horizontal split-leg leap matching image_3.png J-04..J-08!)
 if(id==='leapVault'){
  const hipX=C(0,-125,.24,-60,.48,45,.74,145,1,155)*xScale
  const airY=sin(PI*clamp((u-0.24)/0.50))*118*legS
  const hipStandY=H0-C(0,12,.22,38,.48,22,.74,48,1,10)*standS+kneeDrop*0.4
  const hipRaw=pt(hipX,-(hipStandY+airY))
  const lean=C(0,18,.24,26,.48,16,.74,22,1,4)*R+P.leanBias
  const tilt=C(0,4,.48,-8,.74,6,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  if(u<=0.24){
   feet.push(locPlanted(-130*xScale,0.25*step(0.10,0.24,u),F,0));plantedFlags.push(true)
  }else if(u>=0.74){
   feet.push(locPlanted(170*xScale,-0.25*(1-step(0.74,0.86,u)),F,0));plantedFlags.push(true)
  }else{
   const sw=(u-0.24)/0.50
   const f0=locPlanted(-130*xScale,0.25,F,0),f1=locPlanted(170*xScale,-0.25,F,0)
   const ank=pt(mix(f0.ankle.x,f1.ankle.x,step(0,0.85,sw))+42*xScale*sin(PI*sw),mix(f0.ankle.y,f1.ankle.y,sw)-airY-56*legS*sin(PI*sw))
   const f=locFootAt(ank,mix(0.25,-0.25,sw)+0.25*sin(PI*sw),F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
  }
  if(u<=0.24){
   const r=0.62*step(0.10,0.24,u)*infQ
   feet.push(locPlanted(-72*xScale,r,F,0));plantedFlags.push(true)
  }else if(u>=0.74){
   const r=-0.18*(1-step(0.74,0.86,u))
   feet.push(locPlanted(135*xScale,r,F,0));plantedFlags.push(true)
  }else{
   const sw=(u-0.24)/0.50
   const f0=locPlanted(-72*xScale,0.62*infQ,F,0),f1=locPlanted(135*xScale,-0.18,F,0)
   const ank=pt(mix(f0.ankle.x,f1.ankle.x,step(0.28,1,sw))-48*xScale*sin(PI*sw),mix(f0.ankle.y,f1.ankle.y,sw)-airY-24*legS*sin(PI*sw))
   const f=locFootAt(ank,mix(0.62,-0.18,sw)+0.45*sin(PI*sw),F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=i===0
    ?C(0,-0.45,.24,-0.85,.48,-2.35,.74,-0.75,1,0.12)
    :C(0,0.48,.24,0.85,.48,1.35,.74,0.55,1,-0.10)
   const foA=upA+(i===0?C(0,0.9,.48,0.22,1,0.22):C(0,1.1,.48,0.45,1,0.22))
   return solveExtraArm(hip,lean,i,upA,foA,'loose',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 10) VAULT OVER (M069: Two-handed palm plant over props.vault concrete barrier!)
 if(id==='vaultOver'){
  const vx=10*xScale,vw=54*xScale,vh=106*standS
  const vaultProp={x:vx,width:vw,height:vh}
  const hipX=C(0,-125,.24,-62,.48,10,.70,115,1,132)*xScale
  const airBoost=sin(PI*clamp((u-0.24)/0.46))*(vh*0.86+36*legS)
  const hipStandY=H0-C(0,12,.22,42,.48,54,.72,44,1,10)*standS+kneeDrop*0.3
  const hipRaw=pt(hipX,-(hipStandY+airBoost))
  const lean=C(0,16,.24,38,.48,46,.72,22,1,4)*R+P.leanBias
  const tilt=C(0,2,.24,-10,.48,-16,.72,4,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  for(let i=0;i<2;i++){
   const off=(i?-14:12)*xScale
   if(u<=0.24){
    feet.push(locPlanted(-118*xScale+off,0.2*step(0.14,0.24,u),F,0));plantedFlags.push(true)
   }else if(u>=0.70){
    feet.push(locPlanted(132*xScale+off,-0.22*(1-step(0.70,0.82,u)),F,0));plantedFlags.push(true)
   }else{
    const sw=(u-0.24)/0.46
    const f0=locPlanted(-118*xScale+off,0.2,F,0),f1=locPlanted(132*xScale+off,-0.22,F,0)
    const baseY=mix(f0.ankle.y,f1.ankle.y,sw)-(vh+34*legS+(i?16:0)*legS)*sin(PI*sw)
    const needY=-vh-20*legS
    const safeY=mix(baseY,min(baseY,needY),sin(PI*sw)**2)
    const ank=pt(mix(f0.ankle.x,f1.ankle.x,step(0.05,0.95,sw)),safeY)
    const f=locFootAt(ank,mix(0.2,-0.22,sw)+0.42*sin(PI*sw),F),pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const plantW=step(0.18,0.32,u)*(1-step(0.56,0.70,u))
  const handS=clamp(B.fore/78,0.72,1.12)
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const freeTgt=pt(hip.x+(i?-8:26)*xScale,hip.y+(u<0.3?90:105)*standS)
   const barTgt=pt(vx+(i?-10:12)*xScale,-vh-12*handS)
   const tgt=pt(mix(freeTgt.x,barTgt.x,plantW),mix(freeTgt.y,barTgt.y,plantW))
   return solveExtraArmIK(hip,lean,i,tgt,{mixW:plantW,press:plantW},P,0,withProfile,{angle:0,weight:plantW})
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{vault:vaultProp}})
 }

 // 12) CRAWL LOW (M061: low half-crouch alligator crawl loop)
 if(id==='crawlLow'){
  const cycleTravel=156*xScale,groundOffset=u*cycleTravel,stanceEnd=0.58,xStart=16*xScale,xEnd=xStart-cycleTravel*stanceEnd
  const hipRaw=pt(-38*xScale+4*xScale*sin(4*PI*u),-(118*standS+6*sin(4*PI*u)))
  const lean=1.08+0.04*sin(4*PI*u)+P.leanBias*0.5
  const tilt=-0.04+0.03*cos(4*PI*u)+P.tiltBias*0.5+uprightHead
  const feet=[],plantedFlags=[]
  for(let i=0;i<2;i++){
   const s=(u+i*0.5)%1
   if(s<=stanceEnd){
    const xLoc=xStart-cycleTravel*s
    feet.push(locPlanted(xLoc,0.22+0.25*step(0.4,stanceEnd,s),F,0));plantedFlags.push(true)
   }else{
    const sw=(s-stanceEnd)/(1-stanceEnd)
    const fTake=locPlanted(xEnd,0.47,F,0),fLand=locPlanted(xStart,0.22,F,0)
    const ank=pt(mix(fTake.ankle.x,fLand.ankle.x,step(0.05,0.95,sw)),mix(fTake.ankle.y,fLand.ankle.y,sw)-24*legS*sin(PI*sw))
    const f=locFootAt(ank,mix(0.47,0.22,sw),F),pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const handS=clamp(B.fore/78,0.72,1.12)
  const shTest=locShoulder(hip,lean,0,P)
  const arm=[0,1].map(i=>{
   const s=(u+i*0.5+0.5)%1
   const plant=s<=0.58
   const handX0=shTest.x+56*xScale,handX1=shTest.x-18*xScale
   const wx=plant?mix(handX0,handX1,s/0.58):mix(handX1,handX0,step(0.05,0.95,(s-0.58)/0.42))
   const lift=plant?0:24*legS*sin(PI*(s-0.58)/0.42)
   const plantW=1-step(0,4,lift)
   const wy=-(12.5*handS+lift)
   return solveExtraArmIK(hip,lean,i,pt(wx,wy),{mixW:0.4*plantW,press:plantW},P,0,withProfile,0)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{groundOffset,cycleTravel,rootSpeed:(cycleTravel/actions[id].seconds)*P.cadence,flightRatio:0})
 }

 // 13) MARTIAL STANCE
 if(id==='martialStance'){
  const w=2*PI*u,bob=7*standS*(0.5-0.5*cos(w))
  const hipRaw=pt(8*xScale*sin(w),-(H0-26*standS-bob+kneeDrop))
  const lean=0.14+0.03*sin(w)+P.leanBias,tilt=0.04+0.02*cos(w)+P.tiltBias+uprightHead
  const f0=locPlanted(54*xScale,0,F,0),f1=locPlanted(-48*xScale,0.12,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=i===0?0.36+0.05*sin(w):0.56-0.05*sin(w)
   const foA=i===0?2.08+0.06*cos(w):2.45-0.06*cos(w)
   return solveExtraArm(hip,lean,i,upA,foA,'fist',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 14) PUNCH COMBO (Jab u=0.28 + Lunge Cross u=0.60)
 if(id==='punchCombo'){
  const hipRaw=pt(C(0,0,.22,12,.38,8,.60,34,.82,12,1,0)*xScale,-(H0-C(0,22,.24,28,.60,32,1,20)*standS+kneeDrop))
  const lean=C(0,8,.28,18,.44,12,.60,26,.85,12,1,6)*R+P.leanBias
  const tilt=C(0,4,.60,-6,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(52*xScale+C(0,0,.60,26,1,0)*xScale,0,F,0)
  const f1=locPlanted(-50*xScale,C(0,0,.28,.18,.60,.36,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const jab=sin(PI*clamp((u-0.12)/0.28)),cross=sin(PI*clamp((u-0.42)/0.34))
  const arm=[0,1].map(i=>{
   const upA=i===0?mix(0.45,1.42,jab):mix(0.32,1.46,cross)
   const foA=i===0?mix(2.20,1.58,jab):mix(2.38,1.58,cross)
   return solveExtraArm(hip,lean,i,upA,foA,'fist',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 15) UPPERCUT
 if(id==='uppercut'){
  const hipRaw=pt(C(0,0,.22,8,.48,24,1,0)*xScale,-(H0-C(0,20,.22,52,.48,14,1,16)*standS+kneeDrop))
  const lean=C(0,8,.22,26,.48,-10,.78,6,1,6)*R+P.leanBias
  const tilt=C(0,2,.22,8,.48,-12,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(44*xScale,0,F,0),f1=locPlanted(-42*xScale,C(0,0,.48,.28,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=i===0?C(0,.42,.22,-.08,.48,1.48,.78,.42,1,.38):C(0,.55,.22,.28,.48,-.35,.78,.50,1,.48)
   const foA=i===0?C(0,2.2,.22,.85,.48,2.95,.78,2.25,1,2.2):C(0,2.35,.22,1.9,.48,1.65,1,2.35)
   return solveExtraArm(hip,lean,i,upA,foA,'fist',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 16) ROUNDHOUSE KICK
 if(id==='roundKick'){
  const kickEnv=step(0.18,0.44,u)*(1-step(0.56,0.84,u))
  const hipRaw=pt(C(0,0,.44,-14,1,0)*xScale,-(H0-C(0,12,.22,22,.46,16,1,10)*standS+kneeDrop))
  const lean=C(0,6,.22,-10,.46,-28,.76,-4,1,4)*R+P.leanBias
  const tilt=C(0,2,.46,12,1,2)*R+P.tiltBias+uprightHead
  const fSupport=locPlanted(-18*xScale,0,F,0)
  const feet=[],plantedFlags=[]
  if(u<=0.12||u>=0.88){
   feet.push(locPlanted(32*xScale,0,F,0),fSupport);plantedFlags.push(true,true)
  }else{
   const ank=pt(mix(32*xScale,hipRaw.x+B.thigh*0.86+B.shin*0.82,kickEnv),mix(-F.height,hipRaw.y-42*legS,kickEnv))
   const f=locFootAt(ank,-1.18*kickEnv,F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f,fSupport);plantedFlags.push(false,true)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>solveExtraArm(hip,lean,i,mix(0.4,i?0.5:-0.42,kickEnv),mix(2.2,i?2.4:1.75,kickEnv),'fist',P,0,withProfile))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 17) LOW SWEEP (rear palm brace on floor, lead leg extends straight low!)
 if(id==='lowSweep'){
  const swEnv=step(0.14,0.42,u)*(1-step(0.62,0.92,u))
  const hipRaw=pt(mix(0,-48*xScale,swEnv),-(H0-C(0,12,.38,168,.56,166,1,12)*standS))
  const lean=C(0,5,.44,24,1,5)*R+P.leanBias,tilt=C(0,2,.44,8,1,2)*R+P.tiltBias+uprightHead
  const fRear=locPlanted(-58*xScale,0.28*swEnv*infQ,F,0)
  const feet=[],plantedFlags=[]
  const sweepAnk=pt(hipRaw.x+216*legS*swEnv+24*xScale*(1-swEnv),-F.height-4*swEnv)
  const fSweepRaw=locFootAt(sweepAnk,-0.32*swEnv,F)
  const swPen=max(fSweepRaw.toe.y,fSweepRaw.heel.y)
  const fSweep=swPen>0?locFootAt(pt(sweepAnk.x,sweepAnk.y-swPen),-0.32*swEnv,F):fSweepRaw
  feet.push(u<0.12||u>0.92?locPlanted(24*xScale,0,F,0):fSweep,fRear)
  plantedFlags.push(u<0.12||u>0.92,true)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const handS=clamp(B.fore/78,0.72,1.12)
  const arm=[0,1].map(i=>{
   const braceTgt=i===1?pt(hip.x-54*xScale,-12.5*handS):pt(hip.x+64*xScale,hip.y-10*standS)
   const restTgt=pt(hip.x+(i?-10:22)*xScale,hip.y+120*standS)
   const tgt=pt(mix(restTgt.x,braceTgt.x,swEnv),mix(restTgt.y,braceTgt.y,swEnv))
   return solveExtraArmIK(hip,lean,i,tgt,{mixW:swEnv,press:i===1?swEnv:0},P,0,withProfile,{angle:0,weight:i===1?swEnv:0})
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 18) FLY KICK & 19) FLY KNEE
 if(id==='flyKick'||id==='flyKnee'){
  const isKnee=id==='flyKnee'
  const airEnv=sin(PI*clamp((u-0.20)/0.58))
  const airY=airEnv*(isKnee?118:106)*legS
  const hipX=C(0,-95,.46,35,.80,105,1,115)*xScale
  const hipRaw=pt(hipX,-(H0-C(0,14,.20,46,.48,26,.78,44,1,10)*standS+airY)+kneeDrop*0.3)
  const lean=C(0,10,.20,22,.46,isKnee?10:-26,.78,14,1,4)*R+P.leanBias
  const tilt=C(0,2,.46,isKnee?-6:16,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  if(u<=0.20){
   feet.push(locPlanted(-85*xScale,0,F,0),locPlanted(-110*xScale,0,F,0));plantedFlags.push(true,true)
  }else if(u>=0.78){
   feet.push(locPlanted(128*xScale,0,F,0),locPlanted(100*xScale,0,F,0));plantedFlags.push(true,true)
  }else{
   const sw=(u-0.20)/0.58,atk=sin(PI*sw)
   const s0=locPlanted(-85*xScale,0,F,0),e0=locPlanted(128*xScale,0,F,0)
   const s1=locPlanted(-110*xScale,0,F,0),e1=locPlanted(100*xScale,0,F,0)
   const p0x=hipRaw.x+(isKnee?24*xScale:B.thigh+B.shin-10)
   const p0y=hipRaw.y+(isKnee?112:8)*legS
   const f0=locFootAt(pt(mix(mix(s0.ankle.x,e0.ankle.x,step(0,1,sw)),p0x,atk),mix(mix(s0.ankle.y,e0.ankle.y,sw)-airY,p0y,atk)),(isKnee?-0.45:-1.05)*atk,F)
   const p1x=hipRaw.x-42*xScale,p1y=hipRaw.y+152*legS
   const f1=locFootAt(pt(mix(mix(s1.ankle.x,e1.ankle.x,step(0,1,sw)),p1x,atk),mix(mix(s1.ankle.y,e1.ankle.y,sw)-airY,p1y,atk)),0.45*atk,F)
   for(const f of [f0,f1]){
    const pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(f.ankle.x,f.ankle.y-pen),f.angle,F):f)
   }
   plantedFlags.push(false,false)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const atk=sin(PI*clamp((u-0.20)/0.58))
   const upA=isKnee?mix(0.2,-0.55,atk)+i*0.18:mix(0.3,i?0.95:-0.75,atk)
   const foA=isKnee?upA+1.65:upA+(i?0.25:0.95)
   return solveExtraArm(hip,lean,i,upA,foA,'fist',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 20) HEAVY CLEAVE & 21) SPEAR THRUST
 if(id==='heavyCleave'||id==='spearThrust'){
  const isCleave=id==='heavyCleave'
  const hipRaw=pt(C(0,0,.22,-12,.48,isCleave?36:64,1,12)*xScale,-(H0-C(0,16,.24,isCleave?18:28,.48,isCleave?42:56,1,16)*standS+kneeDrop))
  const lean=C(0,6,.24,isCleave?-16:-10,.48,isCleave?28:32,1,6)*R+P.leanBias
  const tilt=C(0,2,.24,-6,.48,6,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(C(0,26,.48,isCleave?64:92,1,28)*xScale,0,F,0)
  const f1=locPlanted(-42*xScale,C(0,0,.48,.22,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const sh=locShoulder(hip,lean,i,P)
   const reach=isCleave
    ?pt(sh.x+C(0,46,.13,58,.26,-24,.37,92,.48,118,.78,66,1,46)*(B.upper/86),sh.y+C(0,36,.13,-32,.26,-118,.37,-48,.48,54,.78,46,1,36)*(B.fore/78))
    :pt(sh.x+C(0,48,.22,8,.44,145,.76,72,1,46)*(B.upper/86),sh.y+C(0,36,.22,38,.44,8,.76,34,1,34)*(B.fore/78))
   const adj=i===1?pt(reach.x-(isCleave?18:28)*(B.fore/78),reach.y-(isCleave?10:2)):reach
   return solveExtraArmIK(hip,lean,i,adj,'fist',P,0,withProfile)
  })
  const w0=arm[0].wrist,w1=arm[1].wrist
  const dx=w0.x-w1.x,dy=w0.y-w1.y,d=max(1,hypot(dx,dy))
  const poleLen=(isCleave?188:205)*(B.collar/163)
  const pole={grip:pt(w1.x+dx*0.55,w1.y+dy*0.55),angle:atan2(dx,-dy),length:poleLen,tip:isCleave?'blade':'spear'}
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{pole}})
 }

 // 22) SPEAR THROW
 if(id==='spearThrow'){
  const hipRaw=pt(C(0,0,.28,-18,.50,24,1,8)*xScale,-(H0-C(0,16,.28,28,.50,36,1,14)*standS+kneeDrop))
  const lean=C(0,6,.28,-18,.50,24,.78,10,1,4)*R+P.leanBias
  const tilt=C(0,2,.28,-8,.50,8,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(C(0,28,.50,68,1,30)*xScale,0,F,0)
  const f1=locPlanted(-46*xScale,C(0,0,.50,.32,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const release=step(0.50,0.58,u)
  const arm=[0,1].map(i=>{
   const upA=i===0?C(0,0.6,.28,-2.15,.50,0.88,.76,0.45,1,0.18):C(0,0.45,.28,1.15,.50,-0.45,1,0.12)
   const foA=i===0?upA+C(0,0.9,.28,0.65,.50,0.12,1,0.28):upA+C(0,0.5,.28,0.18,.50,0.75,1,0.25)
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:i===0?release:0},P,0,withProfile)
  })
  const fly=(u-0.50)/0.50
  const relOrigin=add(arm[0].wrist,0,0)
  const thrown=pt(relOrigin.x+175*xScale*clamp(fly),min(-24,relOrigin.y-42*fly+58*fly*fly))
  const grip=u<=0.50?arm[0].wrist:thrown
  const pitch=u<=0.50?C(0,1.45,.28,1.25,.50,1.52):1.52+0.26*clamp(fly)
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props:{pole:{grip,angle:pitch,length:180*(B.collar/163),tip:'spear'}}})
 }

 // 23) PUSH FORCE (M079)
 if(id==='pushForce'){
  const pushW=step(0.28,0.50,u)*(1-step(0.72,0.98,u))
  const gatherW=step(0.05,0.28,u)*(1-step(0.28,0.50,u))
  const hipRaw=pt(C(0,0,.26,-10,.50,36,1,0)*xScale,-(H0-C(0,14,.26,38,.50,32,1,12)*standS+kneeDrop))
  const lean=C(0,6,.26,4,.50,30,1,6)*R+P.leanBias
  const tilt=C(0,2,.50,-6,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(C(0,24,.50,58,1,24)*xScale,0,F,0),f1=locPlanted(-46*xScale,C(0,0,.50,.32,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const sh=locShoulder(hip,lean,i,P)
   const tx=sh.x+(18+125*pushW-8*gatherW-i*10)*(B.upper/86)
   const ty=sh.y+(82-84*(gatherW+pushW)+i*8)*(B.fore/78)
   return solveExtraArmIK(hip,lean,i,pt(tx,ty),{mixW:pushW},P,0,withProfile,{angle:0,weight:pushW})
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 24) HURT STAGGER (M043)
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

 // 25) KO COLLAPSE
 if(id==='koCollapse'){
  const pelvFloor=P.hipRadius+12
  const hipRaw=pt(C(0,0,.28,-48,.58,-112,.85,-140,1,-142)*xScale,-max(pelvFloor,H0-C(0,12,.30,52,.58,158,.76,225,1,232)*standS))
  const lean=C(0,4,.26,-24,.58,-48,.78,-84,1,-92)*R+P.leanBias*0.3
  const tilt=C(0,2,.26,-18,.58,-34,.78,-62,1,-86)*R+P.tiltBias*0.3
  const feet=[],plantedFlags=[]
  for(let i=0;i<2;i++){
   const x=C(0,i?-12:12,.36,i?-10:18,.62,i?18:62,.85,i?48:118,1,i?64:138)*xScale
   const r=-C(0,0,.24,0,.52,24,.76,66,1,i?38:76)*R
   const lift=C(0,0,.30,0,.56,i?4:24,.78,i?18:10,1,0)*legS
   const f=locPlanted(x,r,F,0)
   feet.push(lift>0.1?locFootAt(add(f.ankle,0,-lift),r,F):f);plantedFlags.push(lift<0.1)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const handS=clamp(B.fore/78,0.72,1.12)
  const arm=[0,1].map(i=>{
   const a=C(0,10,.26,55,.58,118,.82,126,1,82)*R
   const sh=locShoulder(hip,lean,i,P)
   const l=(148-i*16)*(B.fore/78)
   const tgt=add(sh,l*sin(a),min(l*cos(a),-12*handS-sh.y))
   return solveExtraArmIK(hip,lean,i,tgt,{mixW:C(0,0,.5,.9,1,0.5),press:step(0.75,1,u)},P,0,withProfile,0)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{shock:sin(PI*clamp(u/0.4)),supine:u>0.75,closed:step(0.55,0.85,u)})
 }

 // 26) GET UP (M058: from crouch-palm push-up to clean upright stand)
 if(id==='getUp'){
  const hipRaw=pt(C(0,-14,.42,-6,.75,0,1,0)*xScale,-(H0-C(0,132,.36,92,.68,38,1,8)*standS+kneeDrop*0.4))
  const lean=C(0,56,.36,42,.68,18,1,4)*R+P.leanBias
  const tilt=C(0,-8,.36,-10,.68,2,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(28*xScale,0,F,0),f1=locPlanted(-26*xScale,C(0,0.45,.45,0.22,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const handS=clamp(B.fore/78,0.72,1.12)
  const brace=1-step(0.28,0.52,u)
  const arm=[0,1].map(i=>{
   const sh=locShoulder(hip,lean,i,P)
   const floorTgt=pt(sh.x+(i?18:36)*xScale,-12.5*handS)
   const standTgt=pt(sh.x+(i?-8:10)*xScale,sh.y+142*(B.fore/78))
   const tgt=pt(mix(standTgt.x,floorTgt.x,brace),mix(standTgt.y,floorTgt.y,brace))
   return solveExtraArmIK(hip,lean,i,tgt,{mixW:brace,press:brace},P,0,withProfile,{angle:0,weight:brace})
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 27) SLIDE DASH (baseball/action low slide onto rear folded leg -> spring upright)
 if(id==='slideDash'){
  const slEnv=step(0.18,0.38,u)*(1-step(0.62,0.86,u))
  const hipRaw=pt(C(0,-110,.36,-36,.62,28,1,115)*xScale,-(H0-C(0,22,.18,58,.46,162,.72,62,1,10)*standS))
  const lean=C(0,20,.22,-14,.46,-36,.74,18,1,4)*R+P.leanBias
  const tilt=C(0,4,.46,18,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  const s0=locPlanted(-110*xScale,0,F,0),e0=locPlanted(135*xScale,0,F,0)
  const s1=locPlanted(-95*xScale,0,F,0),e1=locPlanted(110*xScale,0,F,0)
  const tr=step(0.18,0.86,u),arc=sin(PI*clamp((u-0.18)/0.68))
  const f0=u<=0.18?s0:u>=0.86?e0:locFootAt(pt(mix(mix(s0.ankle.x,e0.ankle.x,tr),hipRaw.x+214*legS,slEnv),mix(-F.height-14*arc,-F.height-6,slEnv)),-0.55*slEnv,F)
  const f1=u<=0.18?s1:u>=0.86?e1:locFootAt(pt(mix(mix(s1.ankle.x,e1.ankle.x,tr),hipRaw.x-16*xScale,slEnv),mix(-F.height-8*arc,-F.height-2,slEnv)),0.28*slEnv,F)
  const pen0=max(f0.toe.y,f0.heel.y),pen1=max(f1.toe.y,f1.heel.y)
  feet.push(pen0>0?locFootAt(add(f0.ankle,0,-pen0),f0.angle,F):f0,pen1>0?locFootAt(add(f1.ankle,0,-pen1),f1.angle,F):f1)
  plantedFlags.push(u<=0.18||u>=0.86,u<=0.18||u>=0.86)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const handS=clamp(B.fore/78,0.72,1.12)
  const arm=[0,1].map(i=>{
   const sh=locShoulder(hip,lean,i,P)
   const slideTgt=i===1?pt(hip.x-48*xScale,-13*handS):pt(hip.x+62*xScale,hip.y-18*standS)
   const restTgt=pt(sh.x+(i?-8:10)*xScale,sh.y+142*(B.fore/78))
   return solveExtraArmIK(hip,lean,i,pt(mix(restTgt.x,slideTgt.x,slEnv),mix(restTgt.y,slideTgt.y,slEnv)),{mixW:slEnv,press:i===1?slEnv:0},P,0,withProfile,{angle:0,weight:i===1?slEnv:0})
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 28) PICKUP LOW (M074)
 if(id==='pickupLow'){
  const bendEnv=step(0.08,0.45,u)*(1-step(0.58,0.94,u))
  const hipRaw=pt(C(0,0,.48,-12,1,0)*xScale,-(H0-C(0,10,.48,108,1,10)*standS+kneeDrop))
  const lean=C(0,4,.48,46,1,4)*R+P.leanBias,tilt=C(0,2,.48,-6,1,2)*R+P.tiltBias+uprightHead
  const f0=locPlanted(18*xScale,0,F,0),f1=locPlanted(-18*xScale,0.18*bendEnv*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const sh=locShoulder(hip,lean,i,P)
   const rest=pt(sh.x+(i?-8:10)*xScale,sh.y+142*(B.fore/78))
   const grab=i===0?pt(f0.toe.x+16*xScale,-18):pt(hip.x-24*xScale,hip.y+28*standS)
   return solveExtraArmIK(hip,lean,i,pt(mix(rest.x,grab.x,bendEnv),mix(rest.y,grab.y,bendEnv)),'loose',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 29) PANT EXHAUST (M053)
 if(id==='pantExhaust'){
  const w=2*PI*u,heave=sin(2*w)
  const hipRaw=pt(3*xScale*sin(w),-(H0-(44+4*heave)*standS+kneeDrop))
  const lean=(0.56+0.045*heave*infQ)+P.leanBias,tilt=(0.12-0.03*heave)+P.tiltBias+uprightHead
  const f0=locPlanted(18*xScale,0,F,0),f1=locPlanted(-18*xScale,0,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const brace=add(legs[i].knee,6*xScale,-6*standS+2*heave)
   return solveExtraArmIK(hip,lean,i,brace,'loose',P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 30) WAVE CALL (M072) — waving cheerfully forward-and-up (+X)
 const w=2*PI*u
 const hipRaw=pt(4*xScale*sin(w),-(H0-(6+2.5*Math.abs(sin(w)))*standS+kneeDrop))
 const lean=(0.02-0.05*sin(w)*infQ)+P.leanBias,tilt=(-0.03+0.04*cos(2*w))+P.tiltBias+uprightHead
 const f0=locPlanted(13*xScale,0,F,0),f1=locPlanted(-15*xScale,0,F,0)
 const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
 const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
 const arm=[0,1].map(i=>{
  if(i===1)return solveExtraArm(hip,lean,i,-0.08+0.03*sin(w),0.12+0.03*sin(w),'loose',P,0,withProfile)
  const upA=2.42+0.12*sin(2*w)-(P.asym?.armLag?P.asym.armLag[0]*0.4:0)
  const foA=upA+0.28+0.34*cos(2*w)
  return solveExtraArm(hip,lean,i,upA,foA,'spread',P,0,withProfile)
 })
 return wrap({hip,lean,tilt,neck,ear,leg:legs,arm})
}
