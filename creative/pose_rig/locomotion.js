// P3 Locomotion & Multi-Size Stairs module (bundled into F3Rig via // @locomotion).
// Ports V2 chase run recovery/push-off mechanics (4fa9c61) and head-leads-body turn from motion_15,
// supporting baseline F3 bones AND all P2 Master Rig proportion profiles (R01-R08).
const stairPresets=Object.freeze({
 standard:Object.freeze({id:'standard',label:'บันไดมาตรฐาน (BTS)',tread:72,rise:44,steps:5}),
 shallow:Object.freeze({id:'shallow',label:'บันไดกว้าง-เตี้ย',tread:94,rise:30,steps:4}),
 steep:Object.freeze({id:'steep',label:'บันไดแคบ-ชัน (สะพานลอย)',tread:56,rise:54,steps:5})
})

function resolveStairs(opt){
 if(!opt)return {...stairPresets.standard}
 const base=typeof opt==='string'?(stairPresets[opt]||null):stairPresets[opt.id||'standard']
 if(typeof opt==='string'&&!base)throw Error('Unknown stair preset: '+opt)
 const spec=typeof opt==='string'?{...base}:{...(base||stairPresets.standard),...opt}
 if(!Number.isFinite(spec.tread)||!Number.isFinite(spec.rise)||!Number.isFinite(spec.steps))
  throw Error('Invalid stair parameters')
 if(spec.tread<48||spec.tread>120||spec.rise<18||spec.rise>64||spec.steps<2||spec.steps>7)
  throw Error('Stair dimensions out of supported range')
 return spec
}

Object.assign(movement,{
 walk:{...action('เดินปกติ','การก้าว',1.06,.25,0,.94),loop:true},
 run:{...action('วิ่งปกติ (V2)','การก้าว',.62,.35,0,.90),loop:true},
 brake:action('เบรกวิ่ง','การก้าว',1.05,.48,110,.84),
 turn:action('กลับตัว 180°','การก้าว',1.12,.50,0,.94),
 stairUp:action('เดินขึ้นบันได','การก้าว',3.20,.50,180,.66,true),
 stairDown:action('เดินลงบันได','การก้าว',3.00,.50,180,.66,true)
})

const locomotionIds=new Set(['walk','run','brake','turn','stairUp','stairDown'])
function isLocomotion(id){return locomotionIds.has(id)}

// Cubic Hermite velocity-continuous swing spline ported directly from motion_15/gait.js
function arc3(knots,u){
 let i=0
 while(i<knots.length-2&&knots[i+1][0]<u)i++
 const a=knots[i],b=knots[i+1],before=knots[i-1]||a,after=knots[i+2]||b
 const span=max(1e-6,b[0]-a[0]),f=clamp((u-a[0])/span)
 return [1,2,3].map(j=>{
  const va=(b[j]-before[j])/max(1e-6,b[0]-before[0])
  const vb=(after[j]-a[j])/max(1e-6,after[0]-a[0])
  return mix(a[j],b[j],f*f*(3-2*f))+f*(1-f)*span*((1-f)*va-f*vb)
 })
}

const V2_RUN_KNOTS=[
 [0,-.44,-.56,.60],[.12,-.56,-1.24,.92],[.24,-.38,-1.86,1.18],
 [.42,.04,-1.72,.96],[.58,.52,-1.06,.52],[.74,.88,-.34,.20],
 [.85,.84,.08,.06],[.93,.64,.20,.02],[1,.42,.21,0]
]

function locFootAt(ankle,angle,F){
 const c=cos(angle),s=sin(angle)
 const edge=x=>add(ankle,x*c-F.height*s,x*s+F.height*c)
 return {ankle,angle,toe:edge(F.toe),heel:edge(-F.heel)}
}
function locPlanted(x,r,F,floorY=0){
 const dx=r>=0?F.toe:-F.heel
 return locFootAt(pt(x+dx-dx*cos(r)+F.height*sin(r),floorY-dx*sin(r)-F.height*cos(r)),r,F)
}
function locShoulder(hip,lean,i,P){
 const a=up(hip,P.bones.trunk,lean)
 const base=add(a,(i?P.shoulderOffset:-P.shoulderOffset)*cos(lean),(i?P.shoulderOffset:-P.shoulderOffset)*sin(lean))
 if(!P.asym?.shoulderDrop)return base
 return add(base,0,P.asym.shoulderDrop[i]*(1-0.45*clamp((Math.abs(lean)-0.55)/0.45)))
}
function smax(a,b,k=6){
 return 0.5*(a+b+hypot(a-b,k))
}

function solveArmAngleP3(hip,lean,i,upperA,foreA,style,P,u,id,floorY=0,withProfile=true){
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
 const handAngle=atan2(wr.y-el.y,wr.x-el.x)-PI/2
 const spreadW=typeof style==='object'?style.mixW:+(style==='spread')
 const styleKey=typeof style==='object'?'spread':style
 if(styleKey==='fist')return {shoulder:sh,elbow:el,wrist:wr,hand:handAngle,fist:true}
 const paths=(typeof style==='object'?hands.loose:hands[styleKey]).map((row,j)=>[0,2,4,6].map(k=>pt(
  typeof style==='object'?mix(row[k],hands.spread[j][k],spreadW):row[k],
  typeof style==='object'?mix(row[k+1],hands.spread[j][k+1],spreadW):row[k+1]
 )))
 const thumb=paths.pop()
 const rawPalm={thumb,digits:paths,spread:spreadW,press:+(styleKey==='flat'),drop:0}
 if(!withProfile)return {shoulder:sh,elbow:el,wrist:wr,hand:handAngle,palm:rawPalm}
 let palm=scalePalm(rawPalm,handS,wr,handAngle,floorY)
 if(palm._excessY>1e-5){
  const r=handAngle+PI/2,c=cos(r),s=sin(r),corr=palm._excessY+0.05
  palm={
   ...palm,
   drop:c>0.25?palm.drop-corr/c:palm.drop,
   digits:palm.digits.map(pa=>pa.map(q=>pt(q.x-s*corr,q.y-c*corr))),
   thumb:palm.thumb.map(q=>pt(q.x-s*corr,q.y-c*corr))
  }
 }
 delete palm._excessY
 return {shoulder:sh,elbow:el,wrist:wr,hand:handAngle,palm}
}

function finalizeLocomotionLegs(hipIn,feetIn,plantedFlags,floorYs,B,F,hipRadius){
 let hip=pt(hipIn.x,min(-hipRadius,hipIn.y))
 const feet=feetIn.slice()
 const maxLeg=B.thigh+B.shin-0.35,minLeg=Math.abs(B.thigh-B.shin)+0.35
 const floorKneeR=19*(B.shin/122)

 // Ensure hip reaches both feet without moving planted soles
 for(let iter=0;iter<5;iter++){
  for(let i=0;i<2;i++){
   if(!plantedFlags[i])continue
   const ank=feet[i].ankle
   const dx=hip.x-ank.x,dy=hip.y-ank.y,d=hypot(dx,dy)
   if(d>maxLeg){
    hip=pt(ank.x+dx*(maxLeg/d),min(-hipRadius,ank.y+dy*(maxLeg/d)))
   }else if(d<minLeg){
    const k=minLeg/max(d,1e-4)
    hip=pt(ank.x+dx*k,min(-hipRadius,ank.y+dy*k))
   }
  }
 }
 // Keep knees above ground / tread surface
 for(let pass=0;pass<6;pass++){
  let excess=0
  for(let i=0;i<2;i++){
   const d=hypot(hip.x-feet[i].ankle.x,hip.y-feet[i].ankle.y)
   let ank=feet[i].ankle
   if(!plantedFlags[i]&&(d>maxLeg||d<minLeg)){
    const rT=d>maxLeg?maxLeg:minLeg,k=rT/max(d,1e-4)
    ank=pt(hip.x+(ank.x-hip.x)*k,hip.y+(ank.y-hip.y)*k)
    const fTry=locFootAt(ank,feet[i].angle,F)
    const pen=max(fTry.toe.y,fTry.heel.y)-floorYs[i]
    feet[i]=pen>0?locFootAt(pt(ank.x,ank.y-pen),feet[i].angle,F):fTry
   }
   const kn=joint(hip,feet[i].ankle,B.thigh,B.shin,-1)
   const over=kn.y+floorKneeR-floorYs[i]
   if(over>excess)excess=over
  }
  if(excess<=1e-5)break
  const canLift=f=>feet.every((q,idx)=>hypot(hip.x-q.ankle.x,(hip.y-f)-q.ankle.y)<=maxLeg)
  if(canLift(excess*1.15))hip=pt(hip.x,hip.y-excess*1.15)
  else break
 }
 const legs=[]
 for(let i=0;i<2;i++){
  let f=feet[i]
  const dx=f.ankle.x-hip.x,dy=f.ankle.y-hip.y,d=hypot(dx,dy)
  if(d>maxLeg||d<minLeg){
   const rT=d>maxLeg?maxLeg:minLeg,k=rT/max(d,1e-4)
   const ank=pt(hip.x+dx*k,hip.y+dy*k)
   f=locFootAt(ank,f.angle,F)
   const pen=max(f.toe.y,f.heel.y)-floorYs[i]
   if(pen>0)f=locFootAt(pt(ank.x,ank.y-pen),f.angle,F)
  }
  legs.push({hip,knee:joint(hip,f.ankle,B.thigh,B.shin,-1),...f})
 }
 return {hip,legs}
}

function stairSurfaceAt(x,st){
 const {tread,rise,steps,dir}=st
 if(dir>=0){
  if(x<0)return 0
  const k=min(steps,Math.floor(x/tread)+1)
  return -k*rise
 }
 if(x<0)return -steps*rise
 const k=min(steps,Math.floor(x/tread)+1)
 return -(steps-k)*rise
}

function sampleLocomotion(id,u,P,options={},withProfile=false){
 const B=P.bones,F=P.foot
 const legS=(B.thigh+B.shin)/246
 const standS=(B.thigh+B.shin+F.height)/265
 const xScale=min(P.stride,legS*1.03)
 const infQ=P.infected?0.84:1
 const kneeDrop=(P.kneeBias||0)*52
 const uprightHead=P.asym?P.asym.headCock*sin(u*PI*2+0.7)*0.45:0
 const wrapPose=(core,meta={})=>{
  const out={
   id,u,t:actions[id].seconds*u,...core,
   shock:meta.shock||0,props:meta.props||{}
  }
  if(meta.groundOffset!==undefined)out.groundOffset=meta.groundOffset
  if(meta.cycleTravel!==undefined)out.cycleTravel=meta.cycleTravel
  if(meta.rootSpeed!==undefined)out.rootSpeed=meta.rootSpeed
  if(meta.flightRatio!==undefined)out.flightRatio=meta.flightRatio
  if(meta.face!==undefined)out.face=meta.face
  if(meta.look!==undefined)out.look=meta.look
  if(meta.pivotX!==undefined)out.pivotX=meta.pivotX
  if(meta.camera)out.camera=meta.camera
  if(withProfile){
   out.profile=P.id;out.baseProfile=P.baseId;out.profileSpec=P
   out.bones=B;out.foot=F;out.headScale=P.headScale
  }
  return out
 }

 // 1) WALK — natural upright gait (image_4.png): wide stride, extended strike/passing knee, symmetric arm swing
 if(id==='walk'){
  const stepLen=138*xScale,cycleTravel=2*stepLen,groundOffset=u*cycleTravel
  const H0=B.thigh+B.shin+F.height
  const hipDrop=(9.5+7.0*cos(4*PI*u-1.30))*standS+kneeDrop
  const hipRaw=pt(3.5*xScale*sin(4*PI*u-0.4),-(H0-hipDrop))
  const lean=(0.055+0.018*sin(4*PI*u-0.6)*infQ)+P.leanBias
  const tilt=-lean*0.20+0.012*cos(4*PI*u)+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  const stanceEnd=0.58,xStart=76*xScale,xEnd=xStart-cycleTravel*stanceEnd
  for(let i=0;i<2;i++){
   const s=(u+i*0.5)%1
   if(s<=stanceEnd){
    const xLoc=xStart-cycleTravel*s
    const heelIn=-0.22*(1-step(0,0.095,s))
    const toeOut=(P.infected?0.36:0.52)*step(0.405,stanceEnd,s)
    feet.push(locPlanted(xLoc,heelIn+toeOut,F,0))
    plantedFlags.push(true)
   }else{
    const sw=(s-stanceEnd)/(1-stanceEnd)
    const fTake=locPlanted(xEnd,P.infected?0.36:0.52,F,0)
    const fLand=locPlanted(xStart,-0.22,F,0)
    const drag=P.asym?.footDrag[i]?P.asym.footDrag[i]*1.4*sin(PI*sw):0
    const ang=mix(fTake.angle,fLand.angle,step(0.05,0.92,sw))+0.08*sin(PI*sw)*(1-sw)+drag
    const lift=(P.infected?18:28)*legS*Math.pow(sin(PI*Math.pow(sw,0.85)),1.15)
    const ank=pt(mix(fTake.ankle.x,fLand.ankle.x,step(0.03,0.97,sw)),mix(fTake.ankle.y,fLand.ankle.y,sw)-lift)
    const f=locFootAt(ank,ang,F)
    const pen=max(f.toe.y,f.heel.y)
    feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),ang,F):f)
    plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const armSw=side*0.38*cos(2*PI*u-0.16)*infQ
   const armLag=P.asym?.armLag?P.asym.armLag[i]*0.8:0
   const upA=-0.02+armSw+armLag+(i?0:-P.armClearance*0.006)
   const elbowLag=0.5+0.5*side*cos(2*PI*u-0.55)
   const foA=upA+0.18+0.24*elbowLag
   return solveArmAngleP3(hip,lean,i,upA,foA,'loose',P,u,id,0,withProfile)
  })
  return wrapPose({hip,lean,tilt,neck,ear,leg:legs,arm},{groundOffset,cycleTravel,rootSpeed:(cycleTravel/actions.walk.seconds)*P.cadence,flightRatio:0})
 }

 // 2) RUN (V2) — Athletic sprint matching image_1/2/3/5 & motion_15: spring bounce, heel tuck, compact elbow drive
 if(id==='run'){
  const cycleTravel=576*xScale,groundOffset=u*cycleTravel
  const H0=B.thigh+B.shin+F.height
  const phase=2*PI*u
  const bounce=(15.5+11.0*cos(2*phase-1.76))*standS+kneeDrop*0.5
  const hipRaw=pt(-5*xScale*cos(2*phase-2.3),-(H0-bounce))
  const leanScale=P.infected?0.90:1
  const lean=(0.255+0.018*sin(2*phase-0.8))*leanScale+P.leanBias*0.85
  const tilt=0.045+0.016*sin(2*phase)+P.tiltBias*0.6+uprightHead*0.7
  const feet=[],plantedFlags=[]
  const stanceEnd=0.34,leadX=76*xScale,pushRoll=0.60*infQ
  for(let i=0;i<2;i++){
   const s=(u+i*0.5)%1
   if(s<=stanceEnd){
    const xLoc=leadX-cycleTravel*s
    const roll=pushRoll*step(0.15,stanceEnd,s)
    feet.push(locPlanted(xLoc,roll,F,0))
    plantedFlags.push(true)
   }else{
    const sw=(s-stanceEnd)/(1-stanceEnd)
    const [thA,shA,pitchA]=arc3(V2_RUN_KNOTS,sw)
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
    if(d>maxLeg){ank=pt(hipRaw.x+dx*(maxLeg/d),hipRaw.y+dy*(maxLeg/d))}
    let f=locFootAt(ank,pitch,F)
    const pen=max(f.toe.y,f.heel.y)
    if(pen>0)f=locFootAt(pt(ank.x,ank.y-pen),pitch,F)
    feet.push(f)
    plantedFlags.push(false)
   }
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const drive=side*cos(phase+0.28)
   const armLag=P.asym?.armLag?P.asym.armLag[i]*0.7:0
   const upA=(-0.26+0.58*drive)*infQ+armLag
   const bend=1.48+0.24*drive-0.06*sin(2*phase)
   const foA=upA+bend
   return solveArmAngleP3(hip,lean,i,upA,foA,'fist',P,u,id,0,withProfile)
  })
  return wrapPose({hip,lean,tilt,neck,ear,leg:legs,arm},{groundOffset,cycleTravel,rootSpeed:(cycleTravel/actions.run.seconds)*P.cadence,flightRatio:0.32})
 }

 // 3) BRAKE — decelerate from sprint run-in, zero-slide heel-dig plant, recoil, recover to relaxed stand
 if(id==='brake'){
  const C=(...a)=>curve(u,...a)
  const hipRaw=pt(
   C(0,-132,.26,38,.46,118,.74,132,1,134)*xScale,
   -(B.thigh+B.shin+F.height-6*standS)*C(0,.91,.24,.84,.48,.74,.76,.89,1,.975)+kneeDrop
  )
  const lean=C(0,18,.26,-4,.48,-16,.76,-4,1,3)*R+P.leanBias
  const tilt=C(0,5,.26,4,.48,8,.76,3,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  const xLead=210*xScale,xTrail=58*xScale
  if(u>=0.28){
   const r=-0.36*(1-step(0.28,0.48,u))
   feet.push(locPlanted(xLead,r,F,0));plantedFlags.push(true)
  }else{
   const v=u/0.28
   const fEnd=locPlanted(xLead,-0.36,F,0)
   const ank=pt(mix(-16*xScale,fEnd.ankle.x,step(0,1,v)),mix(-48*legS,fEnd.ankle.y,v)-26*legS*sin(PI*v))
   const f=locFootAt(ank,mix(0.22,-0.36,v),F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
  }
  if(u>=0.38){
   const r=0.24*(1-step(0.38,0.58,u))
   feet.push(locPlanted(xTrail,r,F,0));plantedFlags.push(true)
  }else{
   const v=u/0.38
   const fEnd=locPlanted(xTrail,0.24,F,0)
   const ank=pt(mix(-185*xScale,fEnd.ankle.x,step(0,1,v)),mix(-36*legS,fEnd.ankle.y,v)-38*legS*sin(PI*v))
   const f=locFootAt(ank,mix(0.45,0.24,v),F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
  }
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const flare=step(0.16,0.46,u)*(1-step(0.62,0.92,u))
  const recover=step(0.62,0.98,u)
  const style={mixW:flare}
  const arm=[0,1].map(i=>{
   const side=i?-1:1
   const runUp=-0.22+side*0.48,runFo=runUp+1.40
   const flareUp=i?-0.52:0.42,flareFo=flareUp+(i?0.30:0.42)
   const restUp=side*0.06,restFo=restUp+0.20
   const baseUp=mix(runUp,restUp,recover)
   const baseFo=mix(runFo,restFo,recover)
   const upA=mix(baseUp,flareUp,flare)+lean*0.25+(P.asym?.armLag?P.asym.armLag[i]*(1-0.4*recover):0)
   const foA=mix(baseFo,flareFo,flare)+lean*0.18+(P.asym?.armLag?P.asym.armLag[i]*(1-0.4*recover):0)
   return solveArmAngleP3(hip,lean,i,upA,foA,style,P,u,id,0,withProfile)
  })
  return wrapPose({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 4) TURN — upright 180-degree in-place pivot where head look leads body face by ~0.17 phase
 if(id==='turn'){
  const C=(...a)=>curve(u,...a)
  const dip=sin(PI*clamp((u-0.12)/0.56))
  const hipBase=B.thigh+B.shin+F.height-5*standS-kneeDrop
  const hipRaw=pt(C(0,0,.35,4,.65,-2,1,0)*xScale,-(hipBase-11*standS*dip))
  const lean=C(0,2,.28,6,.52,8,.78,4,1,2)*R+P.leanBias
  const face=1-2*step(0.32,0.72,u)
  const look=1-2*step(0.18,0.52,u)
  const tilt=C(0,1,.25,-3,.52,-1,.8,2,1,1)*R+P.tiltBias+uprightHead
  const pivotBall=sin(PI*clamp((u-0.28)/0.48))
  const f0=locPlanted(10*xScale,0.22*pivotBall,F,0)
  const stepPhase=clamp((u-0.30)/0.52)
  const lift1=22*legS*sin(PI*stepPhase)
  const x1=mix(-16*xScale,-12*xScale,step(0.30,0.82,u))+18*xScale*sin(PI*stepPhase)
  const f1Base=locPlanted(x1,0.14*sin(PI*stepPhase),F,0)
  const f1=lift1>0.1?locFootAt(add(f1Base.ankle,0,-lift1),f1Base.angle,F):f1Base
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[pivotBall<0.05,lift1<0.1],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const gather=sin(PI*clamp((u-0.26)/0.52))
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const upA=mix(side*0.08,side*0.04-0.12,gather)+lean*0.25+(P.asym?.armLag?P.asym.armLag[i]*0.7:0)
   const foA=upA+mix(0.22,0.56,gather)
   return solveArmAngleP3(hip,lean,i,upA,foA,'loose',P,u,id,0,withProfile)
  })
  return wrapPose({hip,lean,tilt,neck,ear,leg:legs,arm},{face,look,pivotX:0})
 }

 // 5) STAIR UP & 6) STAIR DOWN — Continuous C1 climbing/descending matching image_6.png & clip 32191981
 const upDir=id==='stairUp'
 const st=resolveStairs(options.stairs)
 const {tread,rise,steps}=st
 const dir=upDir?1:-1
 const stairSpec={...st,startX:0,dir}
 const stepY=k=>upDir?-k*rise:-(steps-k)*rise
 const footBias=upDir?(F.toe-F.heel)*0.50:(F.toe-F.heel)*0.25
 const stepX=(k,sideOffset=0)=>(k<=0?-tread*(upDir?0.58:0.52):(k-0.5)*tread)-footBias+sideOffset
 const nMoves=steps+1
 const track=[[],[]]
 track[0].push({x:stepX(0,3*xScale),y:stepY(0),k:0})
 track[1].push({x:stepX(0,-6*xScale),y:stepY(0),k:0})
 for(let mIdx=0;mIdx<nMoves;mIdx++){
  const mover=mIdx%2
  const targetK=min(steps,mIdx+1)
  const off=targetK===steps?(mover?-6*xScale:6*xScale):0
  track[mover].push({x:stepX(targetK,off),y:stepY(targetK),k:targetK})
  track[1-mover].push({...track[1-mover].at(-1)})
 }
 const t0=0.05,activeSpan=0.90,mSpan=activeSpan/nMoves
 const sN=clamp((u-t0)/activeSpan),easeE=0.10
 const smoothFrac=(sN<easeE?sN*sN/(2*easeE):sN>1-easeE?(1-easeE)-(1-sN)*(1-sN)/(2*easeE):sN-easeE/2)/(1-easeE)
 const rawP=sN*nMoves
 const feet=[],plantedFlags=[],floorYs=[]
 for(let i=0;i<2;i++){
  let handled=false
  const seq=[]
  for(let mIdx=0;mIdx<nMoves;mIdx++){
   const from=track[i][mIdx],to=track[i][mIdx+1]
   if(from.x!==to.x||from.y!==to.y)seq.push({mIdx,from,to})
  }
  for(let si=0;si<seq.length;si++){
   const {mIdx,from,to}=seq[si]
   const aT=t0+mIdx*mSpan,bT=aT+mSpan*0.88
   if(u<aT){
    let ang=0
    if(si>0){
     const prevBT=t0+seq[si-1].mIdx*mSpan+mSpan*0.88
     const landRoll=(upDir?0.06:0.16)*infQ
     const setEnd=min(aT,prevBT+0.18*mSpan)
     if(u<=setEnd)ang=landRoll*(1-step(prevBT,setEnd,u))
    }
    if(upDir){
     const preStart=max(0.01,aT-0.32*mSpan)
     const rollUp=0.34*infQ
     if(u>=preStart)ang=max(ang,rollUp*step(preStart,aT,u))
    }
    feet.push(locPlanted(from.x,ang,F,from.y));plantedFlags.push(true);floorYs.push(from.y)
    handled=true;break
   }
   if(u<=bT){
    const sw=clamp((u-aT)/(bT-aT))
    const fromRoll=upDir?0.34*infQ:0
    const toRoll=(upDir?0.06:0.16)*infQ*(mIdx===nMoves-1?0:1)
    const fFrom=locPlanted(from.x,fromRoll,F,from.y)
    const fTo=locPlanted(to.x,toRoll,F,to.y)
    const vx=upDir?step(0.22,0.96,sw):step(0.04,0.78,sw)
    const vy=upDir?step(0.0,0.48,sw):step(0.26,0.96,sw)
    const arcLift=(upDir?(24+rise*0.42):(18+rise*0.30))*legS*Math.pow(sin(PI*Math.pow(sw,upDir?0.82:1)),1.05)
    const pitch=mix(fFrom.angle,fTo.angle,step(0.06,0.90,sw))+(upDir?0.10:0.14)*sin(PI*sw)
    const ax=mix(fFrom.ankle.x,fTo.ankle.x,vx)
    const ay=mix(fFrom.ankle.y,fTo.ankle.y,vy)-arcLift
    const f=locFootAt(pt(ax,ay),pitch,F)
    const safeY=mix(from.y,to.y,vy)
    feet.push(f);plantedFlags.push(false);floorYs.push(safeY)
    handled=true;break
   }
  }
  if(!handled){
   const end=track[i].at(-1),last=seq.at(-1)
   let ang=0
   if(last&&last.mIdx<nMoves-1){
    const prevBT=t0+last.mIdx*mSpan+mSpan*0.88
    const setEnd=min(0.98,prevBT+0.18*mSpan)
    if(u<setEnd){
     const landRoll=(upDir?0.06:0.16)*infQ
     ang=landRoll*(1-step(prevBT,setEnd,u))
    }
   }
   feet.push(locPlanted(end.x,ang,F,end.y));plantedFlags.push(true);floorYs.push(end.y)
  }
 }
 const startX=stepX(0,-1*xScale),endX=stepX(steps,-1*xScale)
 const moveEnv=step(0.02,0.12,u)*(1-step(0.88,0.98,u))
 const hipX=mix(startX,endX,smoothFrac)+(upDir?5:-3)*xScale*moveEnv
 const surfaceY=mix(stepY(0),stepY(steps),smoothFrac)
 const stairSlope=atan2(rise,tread)
 const hipStand=B.thigh+B.shin+F.height-9*standS-kneeDrop
 const stepDrop=(upDir?(10+rise*0.14):(10+rise*0.14))*standS*(0.5+0.5*cos(2*PI*rawP-0.3))*moveEnv
 const rawHipY=surfaceY-hipStand+stepDrop
 const reachNeed=i=>{
  const dx=hipX-feet[i].ankle.x
  const maxR=B.thigh+B.shin-5
  return feet[i].ankle.y-sqrt(max(400,maxR*maxR-dx*dx))
 }
 const clampedHipY=smax(rawHipY,smax(reachNeed(0),reachNeed(1),4),6)
 const hipRaw=pt(hipX,min(min(floorYs[0],floorYs[1])-P.hipRadius,clampedHipY))
 const lean=upDir
  ?(0.11+stairSlope*0.14)*moveEnv*infQ+0.03+P.leanBias
  :(0.02+stairSlope*0.04)*moveEnv*infQ+0.02+P.leanBias
 const tilt=(upDir?0.06:0.14)*moveEnv+P.tiltBias+uprightHead
 const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,floorYs,B,F,P.hipRadius)
 const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
 const armPhase=PI*rawP
 const arm=[0,1].map(i=>{
  const side=i?1:-1
  const sw=-side*(upDir?0.30:0.20)*cos(armPhase)*moveEnv*infQ
  const upA=(upDir?-0.02:-0.04)+sw+(P.asym?.armLag?P.asym.armLag[i]*0.7:0)
  const elbowLag=0.5+0.5*(-side*cos(armPhase-0.35))
  const foA=upA+(upDir?0.22:0.20)+(upDir?0.28:0.18)*elbowLag*moveEnv
  return solveArmAngleP3(hip,lean,i,upA,foA,'loose',P,u,id,min(floorYs[0],floorYs[1]),withProfile)
 })
 const totalW=steps*tread,totalH=steps*rise
 const camScale=min(0.84,450/(totalH+490),680/(totalW+280))
 return wrapPose({hip,lean,tilt,neck,ear,leg:legs,arm},{
  props:{stairs:stairSpec},
  camera:{center:totalW*0.5,ground:524,scale:camScale}
 })
}
