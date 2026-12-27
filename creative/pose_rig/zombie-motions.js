// Dedicated Zombie-Only Motion Pack (bundled into F3Rig via // @zombieMotions).
// STRICTLY SEPARATED from human R.actions — never mixed into extra-motions, locomotion, or human UI!
// 18 reference-matched undead actions across 4 groups (aligned with M086-M100 + 5 uploaded zombie sheets):
// 1) ซอมบี้นิ่ง-กระตุก (4): zIdleHunch, zIdleTwitch, zAlertTurn, zIdleStop
// 2) ซอมบี้เดิน-วิ่ง (6 loops): zWalkDrag, zWalkReach, zWalkLurch, zRunChase, zRunStagger, zCrawlDrag
// 3) ซอมบี้โจมตี (4): zAttackClaw, zAttackDouble, zBiteLunge, zCrowdPush
// 4) ซอมบี้เจ็บ-ล้ม-ลุก (4): zHurtRecoil, zDeathBack, zDeathForward, zRiseUnnatural

const zombieActions=Object.freeze({
 // Group 1: ซอมบี้นิ่ง-กระตุก (Undead Idle, Twitch, Alert Turn, Abrupt Halt)
 zIdleHunch:{...action('ยืนก้มหน้านิ่ง/โยก (Idle • M086-087)','ซอมบี้นิ่ง-กระตุก',2.20,.50,0,.92),loop:true},
 zIdleTwitch:{...action('ยืนกระตุกคอ/ชักเกร็ง (Twitch • M088)','ซอมบี้นิ่ง-กระตุก',1.85,.42,0,.92),loop:true},
 zAlertTurn:action('หันตามเสียง/คำราม (Alert Howl • M089)','ซอมบี้นิ่ง-กระตุก',1.36,.46,5,.88),
 zIdleStop:action('หยุดชะงักก่อนพุ่ง (Stalk Pause • M100)','ซอมบี้นิ่ง-กระตุก',1.28,.55,5,.90),

 // Group 2: ซอมบี้เดิน-วิ่ง (Shamble, Drag, Outstretched Reach, Feral Chase, Erratic Sprint, Floor Drag)
 zWalkDrag:{...action('เดินลากขา (Drag Shamble • M090)','ซอมบี้เดิน-วิ่ง',1.68,.25,0,.90),loop:true},
 zWalkReach:{...action('เดินยื่นแขน (Classic Reach • M091)','ซอมบี้เดิน-วิ่ง',1.54,.25,15,.88),loop:true},
 zWalkLurch:{...action('เดินเซ/แขนเดียวเอื้อม (Lurch • M092)','ซอมบี้เดิน-วิ่ง',1.26,.25,10,.88),loop:true},
 zRunChase:{...action('วิ่งไล่ล่า (Feral Chase • M093)','ซอมบี้เดิน-วิ่ง',.64,.35,20,.84),loop:true},
 zRunStagger:{...action('วิ่งเซผิดจังหวะ (Erratic Sprint • M094)','ซอมบี้เดิน-วิ่ง',.78,.35,15,.84),loop:true},
 zCrawlDrag:{...action('คลานลากตัวตาม (Zombie Crawl • M096)','ซอมบี้เดิน-วิ่ง',1.64,.25,15,.84),loop:true},

 // Group 3: ซอมบี้โจมตี (Single Claw Swipe, Double Slam, Grab & Bite, Horde Surge)
 zAttackClaw:action('ตะปบกรงเล็บมือเดียว (Claw Swipe)','ซอมบี้โจมตี',.96,.48,25,.84,true),
 zAttackDouble:action('ฟาดตะปบสองมือ (Double Slash)','ซอมบี้โจมตี',1.04,.48,25,.82,true),
 zBiteLunge:action('พุ่งคว้ากัด (Grab & Bite • M095)','ซอมบี้โจมตี',1.12,.56,30,.86),
 zCrowdPush:{...action('เบียดฝูงเอื้อมคว้า (Horde Surge • M099)','ซอมบี้โจมตี',1.18,.45,20,.88),loop:true},

 // Group 4: ซอมบี้เจ็บ-ล้ม-ลุก (Recoil Hurt, Backward Death, Kneel Faceplant Death, Undead Rise)
 zHurtRecoil:action('โดนยิง/ชะงักถอย (Zombie Hurt)','ซอมบี้เจ็บ-ล้ม-ลุก',.92,.28,-35,.84),
 zDeathBack:action('ล้มหงายตาย (Death Back)','ซอมบี้เจ็บ-ล้ม-ลุก',1.36,.85,-75,.72),
 zDeathForward:action('ทรุดเข่าล้มคว่ำตาย (Death Forward)','ซอมบี้เจ็บ-ล้ม-ลุก',1.34,.85,65,.74),
 zRiseUnnatural:action('ลุกผิดธรรมชาติ (Undead Rise • M097-098)','ซอมบี้เจ็บ-ล้ม-ลุก',1.68,.52,25,.80)
})

const zombieMotionIds=new Set(Object.keys(zombieActions))
function isZombieMotion(id){return zombieMotionIds.has(id)}

// Zero-slide asymmetric/symmetric zombie gait solver (pure C1 curves, exact loop closure).
function solveZombieGait(id,u,P,B,F,xScale,legS,standS,withProfile){
 const w=2*PI*u,dur=zombieActions[id].seconds
 const infQ=0.84
 const isRun=id==='zRunChase'||id==='zRunStagger'
 const isDrag=id==='zWalkDrag'
 const isLurch=id==='zWalkLurch'
 const isErratic=id==='zRunStagger'
 const stanceEnd=isRun?(isErratic?0.41:0.38):0.56
 const stride=(isRun?(isErratic?108:124):isDrag?52:isLurch?72:64)*xScale
 const cycleTravel=stride/stanceEnd
 const groundOffset=u*cycleTravel
 const liftH=(isRun?(isErratic?44:54):isDrag?22:isLurch?34:24)*legS*infQ

 const legPos=i=>{
  const phase=(u+(i===0?0:0.5))%1
  const xCenter=isDrag?(i===0?10*xScale:-20*xScale):(isErratic&&i===1?-10*xScale:0)
  const xStart=xCenter+stride*0.5,xEnd=xCenter-stride*0.5
  const dragMul=isDrag&&i===1?0.22:(isErratic&&i===1?0.72:1.0)
  const landAng=(isDrag&&i===1)?0:-0.18*infQ*dragMul
  const relAng=(isRun?0.44:isDrag&&i===1?0.06:0.28)*infQ
  if(phase<=stanceEnd){
   const s=clamp(phase/stanceEnd)
   const footX=xStart-cycleTravel*phase
   const heelRoll=landAng*(1-step(0,0.24,s))
   const toeRoll=relAng*step(0.64,1,s)
   return {foot:locPlanted(footX,heelRoll+toeRoll,F,0),planted:true,push:toeRoll>0.12}
  }
  const sw=clamp((phase-stanceEnd)/(1-stanceEnd))
  const sX=step(0,1,sw)
  const fRel=locPlanted(xEnd,relAng,F,0)
  const fLand=locPlanted(xStart,landAng,F,0)
  const curA=mix(fRel.angle,fLand.angle,sX)
  const curLift=liftH*dragMul*Math.pow(clamp(sin(PI*sw)),1.15)
  const ax=mix(fRel.ankle.x,fLand.ankle.x,sX)
  const ay=mix(fRel.ankle.y,fLand.ankle.y,sX)-curLift
  let fSw=locFootAt(pt(ax,ay),curA,F)
  const pen=max(fSw.toe.y,fSw.heel.y)
  if(pen>0)fSw=locFootAt(pt(ax,ay-pen),curA,F)
  return {foot:fSw,planted:false,push:false}
 }

 const L0=legPos(0),L1=legPos(1)
 const hipDrop=(isRun?46:isDrag?34:isLurch?36:30)*standS+(isDrag?8*step(0.1,0.5,u)*(1-step(0.6,1,u)):0)+(isRun?-10*cos(2*w):4*sin(2*w))*standS
 const hX=(isRun?18:isDrag?8:isLurch?12:10)*xScale+(isLurch?7*sin(w):isErratic?6*sin(w):3*sin(w))*xScale
 const hipRaw=pt(hX,-((B.thigh+B.shin+F.height)-hipDrop))
 const {hip,legs}=finalizeLocomotionLegs(hipRaw,[L0.foot,L1.foot],[L0.planted,L1.planted],[0,0],B,F,P.hipRadius)

 const baseLean=isRun?(isErratic?0.46:0.54):isLurch?0.42:isDrag?0.40:0.36
 const lean=baseLean+(isLurch?0.09*sin(w):isErratic?0.08*sin(2*w):0.04*cos(2*w))+P.leanBias*0.85
 const tilt=(isRun?0.42:isLurch?0.48:isDrag?0.52:0.44)+(isRun?0.08*sin(2*w):0.10*sin(w+0.4))+P.tiltBias*0.9
 const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)

 const arm=[0,1].map(i=>{
  const ph=w+(i===0?0:PI)
  if(id==='zWalkReach'){
   const shPitch=1.42+(i===0?0.12:-0.12)*sin(w)+(i===0?0.06:-0.08)
   const foPitch=shPitch+0.12+0.08*cos(w+(i===0?0:0.9))
   return solveExtraArm(hip,lean,i,shPitch,foPitch,{mixW:0.88},P,0,withProfile,(PI/2-foPitch)+0.50)
  }
  if(isLurch){
   const upA=i===0?1.35+0.25*sin(w):-0.55+0.35*sin(w+0.6)
   const foA=i===0?upA+0.18:-0.15+0.25*sin(w+0.6)
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:0.92},P,0,withProfile,i===0?(PI/2-foA)+0.42:undefined)
  }
  if(isRun){
   const amp=isErratic?(i===0?0.72:0.45):0.62
   const upA=0.95+amp*sin(ph)+(i===0?0.15:-0.08)
   const foA=upA+0.55+0.25*sin(ph+0.4)
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:0.95},P,0,withProfile,(PI/2-foA)+0.22)
  }
  const upA=(i===0?0.42:0.24)+0.22*sin(ph)
  const foA=upA+0.28+0.12*sin(ph-0.3)
  return solveExtraArm(hip,lean,i,upA,foA,{mixW:0.82},P,0,withProfile,(PI/2-foA)+0.20)
 })

 const rootSpeed=cycleTravel/dur
 const flightRatio=isRun?(isErratic?0.14:0.22):0
 const chew=isRun?0.45+0.35*(0.5+0.5*sin(2*w)):(id==='zWalkLurch'?0.35+0.2*(0.5+0.5*sin(w)):0.22)
 return {hip,lean,tilt,neck,ear,leg:legs,arm,groundOffset,cycleTravel,rootSpeed,flightRatio,chew}
}

// Compute ankle y for arbitrary foot pitch r so neither toe nor heel dips below -lift (floor y=0).
function zombieFloorFoot(ax,r,F,lift=0){
 const f0=locFootAt(pt(ax,0),r,F)
 return locFootAt(pt(ax,-max(f0.toe.y,f0.heel.y)-lift),r,F)
}

function sampleZombieMotion(id,u,P,options={},withProfile=false){
 const B=P.bones,F=P.foot
 const infQ=0.84
 const legS=(B.thigh+B.shin)/246
 const standS=(B.thigh+B.shin+F.height)/265
 const xScale=min(P.stride,legS*1.03)
 const armS=(B.upper+B.fore)/164
 const H0=B.thigh+B.shin+F.height
 const C=(...a)=>curve(u,...a)
 const wrap=(core,meta={})=>{
  const out={
   id,u,t:zombieActions[id].seconds*u,...core,
   shock:meta.shock||0,props:meta.props||{},
   infected:true,domain:'zombie'
  }
  if(meta.chew!==undefined)out.chew=meta.chew
  if(meta.groundOffset!==undefined)out.groundOffset=meta.groundOffset
  if(meta.cycleTravel!==undefined)out.cycleTravel=meta.cycleTravel
  if(meta.rootSpeed!==undefined)out.rootSpeed=meta.rootSpeed
  if(meta.flightRatio!==undefined)out.flightRatio=meta.flightRatio
  if(meta.supine!==undefined)out.supine=meta.supine
  if(withProfile){
   out.profile=P.id;out.baseProfile=P.baseId;out.profileSpec=P
   out.bones=B;out.foot=F;out.headScale=P.headScale
  }
  return out
 }

 // ------------------------------------------------------------------
 // GROUP 1: ซอมบี้นิ่ง-กระตุก (4 actions)
 // ------------------------------------------------------------------
 if(id==='zIdleHunch'){
  const w=2*PI*u
  const hDrop=(24+4*sin(w))*standS
  const hipRaw=pt((2+5*sin(w))*xScale,-(H0-hDrop))
  const f0=locPlanted(24*xScale,0,F,0),f1=locPlanted(-22*xScale,0,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const lean=0.40+0.05*sin(w)+P.leanBias*0.85
  const tilt=0.52+0.08*sin(w+0.6)+P.tiltBias*0.9
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=(i===0?0.36:0.22)+0.09*sin(w+(i===0?0:0.8))
   const foA=upA+0.26+0.05*cos(w+(i===0?0:0.6))
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:0.84},P,0,withProfile,(PI/2-foA)+0.18)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{chew:0.18+0.08*sin(w)})
 }

 if(id==='zIdleTwitch'){
  const w=2*PI*u
  const jolt=C(0,0,.22,0.06,.32,-0.28,.40,0.42,.48,-0.12,.58,0,.78,0.18,.88,-0.08,1,0)
  const shJolt=C(0,0,.30,-0.12,.40,0.34,.52,-0.06,.78,0.14,1,0)
  const hipRaw=pt((3*sin(w)+5*shJolt)*xScale,-(H0-(24+6*Math.abs(jolt))*standS))
  const f0=locPlanted(20*xScale,0,F,0),f1=locPlanted(-20*xScale,0,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const lean=0.34+0.12*shJolt+P.leanBias*0.85
  const tilt=0.44+0.46*jolt+P.tiltBias*0.9
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=(i===0?0.34:0.20)+(i===0?0.38:-0.26)*shJolt+0.06*sin(w+i)
   const foA=upA+(i===0?0.45:0.25)+0.35*Math.abs(jolt)
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:0.90},P,0,withProfile,(PI/2-foA)+0.16)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{chew:0.25+0.45*clamp(Math.abs(jolt)*1.5)})
 }

 if(id==='zAlertTurn'){
  const snap=C(0,0,.24,-0.15,.46,1.0,.72,0.55,1,0.05)
  const hipRaw=pt(C(0,0,.24,-10,.46,18,.76,10,1,0)*xScale,-(H0-C(0,22,.24,32,.46,20,.76,28,1,22)*standS))
  const f0=locPlanted(C(0,20,.46,34,1,22)*xScale,0,F,0),f1=locPlanted(C(0,-20,.46,-26,1,-22)*xScale,0,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const lean=C(0,0.42,.24,0.16,.46,-0.14,.74,0.34,1,0.40)+P.leanBias*0.80
  const tilt=C(0,0.54,.24,-0.22,.46,-0.46,.74,0.46,1,0.48)+P.tiltBias*0.85
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=i===0?C(0,0.32,.24,1.25,.46,1.92,.76,0.95,1,0.36):C(0,0.20,.24,-0.55,.46,-0.72,.76,0.65,1,0.24)
   const foA=upA+C(0,0.28,.24,0.55,.46,0.35,.76,0.42,1,0.28)
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:clamp(0.75+0.25*snap)},P,0,withProfile,(PI/2-foA)+0.14)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{chew:C(0,0.1,.24,0.5,.46,1.0,.76,0.4,1,0.15)})
 }

 if(id==='zIdleStop'){
  const hipRaw=pt(C(0,-22,.28,12,.55,4,1,0)*xScale,-(H0-C(0,30,.28,18,.55,34,1,24)*standS))
  const f0=locPlanted(C(0,38,.28,28,.55,28,1,24)*xScale,0,F,0)
  const f1=locPlanted(C(0,-34,.28,-18,.55,-20,1,-22)*xScale,0,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const lean=C(0,0.46,.26,0.10,.55,0.44,1,0.38)+P.leanBias*0.85
  const tilt=C(0,0.50,.26,-0.10,.55,0.58,1,0.48)+P.tiltBias*0.85
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=i===0?C(0,1.25,.28,0.45,.55,0.68,1,0.38):C(0,-0.45,.28,0.22,.55,0.42,1,0.24)
   const foA=upA+C(0,0.22,.28,0.55,.55,0.35,1,0.26)
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:0.92},P,0,withProfile,(PI/2-foA)+0.18)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{chew:C(0,0.4,.35,0.15,.60,0.65,1,0.2)})
 }

 // ------------------------------------------------------------------
 // GROUP 2: ซอมบี้เดิน-วิ่ง (6 loops)
 // ------------------------------------------------------------------
 if(['zWalkDrag','zWalkReach','zWalkLurch','zRunChase','zRunStagger'].includes(id)){
  const g=solveZombieGait(id,u,P,B,F,xScale,legS,standS,withProfile)
  return wrap({hip:g.hip,lean:g.lean,tilt:g.tilt,neck:g.neck,ear:g.ear,leg:g.leg,arm:g.arm},{
   groundOffset:g.groundOffset,cycleTravel:g.cycleTravel,rootSpeed:g.rootSpeed,flightRatio:g.flightRatio,chew:g.chew
  })
 }

 if(id==='zCrawlDrag'){
  // Undead floor crawl: chest & belly pressed low, legs limp behind (+1.24 prone toe-down), alternating arms pulling ahead
  const w=2*PI*u
  const pullBias=sin(w)
  const hY=-max(P.hipRadius+8,78*standS)-5*standS*sin(2*w)
  const hipBase=pt((-4+8*cos(w))*xScale,hY)
  const flatLean=1.24+0.04*cos(2*w)+P.leanBias*0.18
  const legMax=(B.thigh+B.shin)*0.986
  const ankles=[0,1].map(i=>{
   const ph=w+(i===0?0:PI)
   const lift=max(0,8*infQ*clamp(-sin(ph)))
   const fRef=zombieFloorFoot(0,0.95,F,lift)
   const maxReachX=sqrt(max(0,legMax*legMax-(hY-fRef.ankle.y)**2))
   const backRatio=clamp(0.965+0.022*sin(ph),0.950,0.988)
   const ax=hipBase.x-maxReachX*backRatio
   return {foot:zombieFloorFoot(ax,0.95,F,lift),planted:false}
  })
  const {hip,legs}=finalizeLocomotionLegs(hipBase,ankles.map(a=>a.foot),[false,false],[0,0],B,F,P.hipRadius)
  const tilt=0.82+0.12*sin(w+0.4)+P.tiltBias*0.25
  const neck=up(hip,B.collar,flatLean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const ph=w+(i===0?0:PI)
   const upA=0.68+0.74*sin(ph)
   const foA=1.32+0.36*cos(ph)
   return solveExtraArm(hip,flatLean,i,upA,foA,{mixW:0.95},P,0,withProfile,(PI/2-foA)-0.12)
  })
  const cycleTravel=92*xScale
  return wrap({hip,lean:flatLean,tilt,neck,ear,leg:legs,arm},{
   groundOffset:u*cycleTravel,cycleTravel,rootSpeed:cycleTravel/zombieActions.zCrawlDrag.seconds,
   chew:0.35+0.25*clamp(pullBias)
  })
 }

 // ------------------------------------------------------------------
 // GROUP 3: ซอมบี้โจมตี (4 actions)
 // ------------------------------------------------------------------
 if(id==='zAttackClaw'||id==='zAttackDouble'){
  const isDbl=id==='zAttackDouble'
  const hipRaw=pt(C(0,0,.22,-16,.48,38,.72,22,1,2)*xScale,-(H0-C(0,26,.22,22,.48,40,.72,30,1,26)*standS))
  const f0=locPlanted(C(0,28,.22,20,.48,72,.72,56,1,28)*xScale,0,F,0)
  const f1=locPlanted(-42*xScale,C(0,0,.48,0.28,.75,0.12,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const lean=C(0,0.34,.22,-0.12,.48,0.62,.74,0.44,1,0.36)+P.leanBias*0.80
  const tilt=C(0,0.44,.22,-0.08,.48,0.52,1,0.44)+P.tiltBias*0.85
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const act=i===0||isDbl
   const phOff=isDbl?(i===0?0:-0.16):0
   const upA=act?C(0,0.6,.22,2.45,.48,1.05+phOff,.74,0.45,1,0.42):C(0,0.2,.22,-0.45,.48,-0.55,1,0.25)
   const foA=act?upA+C(0,0.55,.22,0.52,.48,0.16,.74,0.42,1,0.32):upA+C(0,0.4,.48,0.65,1,0.35)
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:1.0},P,0,withProfile,(PI/2-foA)+0.12)
  })
  const slashA=step(0.32,0.42,u)*(1-step(0.56,0.68,u))
  const w0=arm[0].wrist
  const props=slashA>0.03?{claw:{x:w0.x+10*armS,y:w0.y,angle:isDbl?0.25:0.42,radius:84*armS,alpha:slashA,scale:armS,dbl:isDbl}}:{}
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{props,chew:C(0,0.2,.22,0.65,.48,1.0,.76,0.5,1,0.2)})
 }

 if(id==='zBiteLunge'){
  const hipRaw=pt(C(0,0,.28,22,.56,56,.78,34,1,4)*xScale,-(H0-C(0,26,.28,36,.56,46,.78,34,1,26)*standS))
  const f0=locPlanted(C(0,26,.28,44,.56,82,.78,60,1,26)*xScale,0,F,0)
  const f1=locPlanted(-44*xScale,C(0,0,.56,0.34,.82,0.1,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const lean=C(0,0.36,.28,0.54,.56,0.78,.80,0.50,1,0.38)+P.leanBias*0.80
  const tilt=C(0,0.44,.28,-0.32,.56,0.62,.80,0.46,1,0.46)+P.tiltBias*0.85
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const sh0=locShoulder(hip,lean,0,P)
  const arm=[0,1].map(i=>{
   const reach=C(0,48,.28,118,.56,126,.80,82,1,52)*(B.upper/86)
   const drop=C(0,44,.28,-12,.56,16,.80,36,1,48)*(B.fore/78)
   const tg=pt(sh0.x+reach-(i?10:0),sh0.y+drop+(i?8:0))
   return solveExtraArmIK(hip,lean,i,tg,{mixW:0.96},P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{chew:C(0,0.2,.28,1.0,.54,0.95,.62,0.08,.85,0.3,1,0.2)})
 }

 if(id==='zCrowdPush'){
  const w=2*PI*u
  const surge=sin(w),surge2=cos(2*w)
  const hipRaw=pt((12+14*surge)*xScale,-(H0-(30+6*surge2)*standS))
  const f0=locPlanted((34+10*surge)*xScale,0,F,0),f1=locPlanted((-34+8*cos(w))*xScale,0.16*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const lean=0.44+0.12*surge+P.leanBias*0.85
  const tilt=0.46+0.14*sin(w+0.3)+P.tiltBias*0.85
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const sh0=locShoulder(hip,lean,0,P)
  const arm=[0,1].map(i=>{
   const ph=w+(i===0?0:PI)
   const tg=pt(sh0.x+(96+44*sin(ph))*(B.upper/86),sh0.y+(-6+18*cos(ph))*(B.fore/78))
   return solveExtraArmIK(hip,lean,i,tg,{mixW:0.94},P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{chew:0.45+0.35*(0.5+0.5*sin(w))})
 }

 // ------------------------------------------------------------------
 // GROUP 4: ซอมบี้เจ็บ-ล้ม-ลุก (4 actions)
 // ------------------------------------------------------------------
 if(id==='zHurtRecoil'){
  const hipRaw=pt(C(0,0,.28,-36,.58,-22,1,0)*xScale,-(H0-C(0,26,.28,46,.62,36,1,26)*standS))
  const f0=locPlanted(C(0,24,.28,12,1,24)*xScale,0,F,0)
  const f1=locPlanted(C(0,-22,.28,-48,1,-22)*xScale,C(0,0,.28,0.18,1,0)*infQ,F,0)
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[true,true],[0,0],B,F,P.hipRadius)
  const lean=C(0,0.36,.26,-0.28,.58,0.18,1,0.38)+P.leanBias*0.80
  const tilt=C(0,0.46,.24,-0.52,.58,0.22,1,0.46)+P.tiltBias*0.85
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=i===0?C(0,0.45,.26,1.15,.58,0.75,1,0.42):C(0,0.32,.26,-0.58,.58,0.22,1,0.26)
   const foA=upA+C(0,0.35,.26,1.15,.58,0.65,1,0.32)
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:0.9},P,0,withProfile,(PI/2-foA)+0.12)
  })
  const shock=step(0.05,0.18,u)*(1-step(0.42,0.62,u))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{shock,chew:0.55*shock+0.25})
 }

 if(id==='zDeathBack'){
  // Arches backward flailing arms, pelvis lands first, collapses flat supine on y=0! (negative r = supine toes up)
  const flat=step(0.45,0.88,u)
  const hY=-max(P.hipRadius+12,C(0,H0-26*standS,.28,H0-56*standS,.55,92*standS,.80,38*standS,1,36*standS))
  const hX=C(0,0,.28,-38,.55,-92,.82,-124,1,-128)*xScale
  const legMax=(B.thigh+B.shin)*0.96
  const fx0=max(hX+22*xScale,C(0,24*xScale,.28,36*xScale,.55,78*xScale,.85,legMax*0.92,1,legMax*0.94))
  const fx1=max(hX+16*xScale,C(0,-20*xScale,.28,12*xScale,.55,58*xScale,.85,legMax*0.86,1,legMax*0.88))
  const feet=[fx0,fx1].map((fx,i)=>{
   const r=-C(0,0,.35,0.45,.82,1.15,1,1.22)*(i===0?1:0.75)
   const lift=C(0,0,.32,24,.56,34,.80,6,1,0)*(i===0?1:0.5)
   const fRef=zombieFloorFoot(0,r,F,lift)
   const capX=hX+sqrt(max(0,legMax*legMax-(hY-fRef.ankle.y)**2))
   return {foot:zombieFloorFoot(min(fx,capX),r,F,lift),planted:false}
  })
  const {hip,legs}=finalizeLocomotionLegs(pt(hX,hY),feet.map(f=>f.foot),[false,false],[0,0],B,F,P.hipRadius)
  const lean=C(0,0.34,.24,-0.32,.52,-0.88,.80,-1.38,1,-1.44)+(1-flat)*P.leanBias*0.8
  const tilt=C(0,0.44,.24,-0.58,.52,-0.98,.80,-1.36,1,-1.40)+(1-flat)*P.tiltBias*0.85
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=i===0?C(0,0.45,.26,2.05,.54,3.55,.84,4.48,1,4.58):C(0,0.32,.26,2.35,.54,3.85,.84,4.56,1,4.66)
   const foA=upA+C(0,0.35,.26,0.42,.54,0.28,.84,-0.12,1,-0.16)
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:clamp(1-flat*0.4)},P,0,withProfile)
  })
  const shock=step(0.04,0.16,u)*(1-step(0.28,0.46,u))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{shock,supine:true,chew:0.4*(1-flat)})
 }

 if(id==='zDeathForward'){
  // Image 5 DEATH: Drops onto both knees first (u=0.35), collapses flat face-down prone! (+r = prone toes down / heels up)
  const flat=step(0.42,0.88,u)
  const hY=-max(P.hipRadius+14,C(0,H0-26*standS,.35,B.thigh+44*standS,.60,78*standS,.84,48*standS,1,48*standS))
  const hX=C(0,0,.35,28,.62,62,.86,78,1,80)*xScale
  const legMax=(B.thigh+B.shin)*0.995
  const feet=[0,1].map(i=>{
   const tgtX=hX-C(0,22*xScale-i*38*xScale,.35,148*xScale+i*18*xScale,.58,legMax*(0.990-i*0.002),.84,legMax*(0.994-i*0.002),1,legMax*(0.995-i*0.002))
   const r=C(0,0,.35,0.48,.78,0.52,1,0.52)
   const fRef=zombieFloorFoot(0,r,F,0)
   const maxReachX=sqrt(max(0,legMax*legMax-(hY-fRef.ankle.y)**2))
   const ax=max(hX-maxReachX,tgtX)
   return {foot:zombieFloorFoot(ax,r,F,0),planted:false}
  })
  const {hip,legs}=finalizeLocomotionLegs(pt(hX,hY),feet.map(f=>f.foot),[false,false],[0,0],B,F,P.hipRadius)
  const lean=C(0,0.34,.35,0.68,.60,1.18,.84,1.38,1,1.42)+(1-flat)*P.leanBias*0.8
  const tilt=C(0,0.44,.35,0.82,.60,1.12,.84,1.24,1,1.26)+(1-flat)*P.tiltBias*0.85
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=i===0?C(0,0.45,.35,0.92,.60,0.52,.85,1.28,1,1.36):C(0,0.32,.35,0.72,.60,0.28,.85,0.98,1,1.10)
   const foA=upA+C(0,0.32,.35,0.45,.60,0.95,.85,0.18,1,0.15)
   return solveExtraArm(hip,lean,i,upA,foA,{press:flat,mixW:0.75},P,0,withProfile)
  })
  const shock=step(0.04,0.14,u)*(1-step(0.24,0.40,u))
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{shock,chew:0.45*(1-flat)})
 }

 // 18) ZOMBIE UNNATURAL RISE (M097-098: Prone floor (+r) -> spine arches up with limp head -> stumble dip -> hunched stand!)
 if(id==='zRiseUnnatural'){
  const standW=step(0.32,0.86,u)
  const stumble=step(0.46,0.58,u)*(1-step(0.62,0.76,u))
  const hY=-max(P.hipRadius+14,C(0,48*standS,.24,96*standS,.42,152*standS,.64,H0-70*standS,.82,H0-34*standS,1,H0-26*standS)-16*standS*stumble)
  const hX=C(0,44,.24,36,.42,14,.62,24,.82,8,1,0)*xScale
  const legMax=(B.thigh+B.shin)*0.995
  const feet=[0,1].map(i=>{
   const rawX=C(0,hX-legMax*(0.995-i*0.002),.24,hX-legMax*(0.982-i*0.002),.44,-118*xScale+i*22*xScale,.72,-16*xScale+i*36*xScale,1,24*xScale-i*44*xScale)
   const r=C(0,0.52,.24,0.50,.48,0.36,.72,0.06,1,0)
   const fRef=zombieFloorFoot(0,r,F,0)
   const maxReachX=sqrt(max(0,legMax*legMax-(hY-fRef.ankle.y)**2))
   const ax=clamp(rawX,hX-maxReachX,hX+maxReachX)
   return {foot:zombieFloorFoot(ax,r,F,0),planted:false}
  })
  const {hip,legs}=finalizeLocomotionLegs(pt(hX,hY),feet.map(f=>f.foot),[false,false],[0,0],B,F,P.hipRadius)
  const lean=C(0,1.40,.28,0.82,.56,0.68,.78,0.48,1,0.38)+standW*P.leanBias*0.85
  // Head stays hanging limp down-forward until u=0.68, then snaps eerily into hunched gaze!
  const tilt=C(0,1.26,.34,1.34,.60,1.02,.82,0.52,1,0.46)+standW*P.tiltBias*0.85
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const upA=i===0?C(0,1.25,.30,0.42,.60,0.95,.84,0.46,1,0.36):C(0,1.05,.30,0.28,.60,0.62,.84,0.30,1,0.24)
   const foA=upA+C(0,0.20,.30,0.75,.60,0.24,.84,0.32,1,0.28)
   return solveExtraArm(hip,lean,i,upA,foA,{mixW:clamp(0.85)},P,0,withProfile)
  })
  return wrap({hip,lean,tilt,neck,ear,leg:legs,arm},{chew:C(0,0.1,.45,0.2,.75,0.65,1,0.22)})
 }
}
