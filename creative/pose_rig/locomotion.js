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
 walk:{...action('เดินปกติ','การก้าว',1.12,.25,0,.94),loop:true},
 run:{...action('วิ่งปกติ (V2)','การก้าว',.58,.35,0,.90),loop:true},
 brake:action('เบรกวิ่ง','การก้าว',1.05,.48,110,.84),
 turn:action('กลับตัว 180°','การก้าว',1.16,.50,0,.94),
 stairUp:action('เดินขึ้นบันได','การก้าว',2.40,.52,180,.66,true),
 stairDown:action('เดินลงบันได','การก้าว',2.30,.52,180,.66,true)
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
 [0,-.3,-.76,.54],[.13,-.52,-1.11,.94],[.26,-.48,-1.56,1.25],
 [.41,-.115,-1.90,1.33],[.56,.46,-1.69,.99],[.72,.985,-.98,.45],
 [.83,1.026,-.428,.09],[.92,.85,-.086,-.05],[1,.61,-.155,0]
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

 // 1) WALK (M028) — zero-slide flat/heel/toe stance + double-support overlap
 if(id==='walk'){
  const stepLen=101*xScale,cycleTravel=2*stepLen,groundOffset=u*cycleTravel
  const hipBase=B.thigh+B.shin+F.height-13*standS-kneeDrop
  const hipRaw=pt(4*xScale*sin(4*PI*u),-(hipBase-6.5*legS*cos(4*PI*u-0.87)))
  const lean=(0.084+0.026*sin(4*PI*u)*infQ)+P.leanBias
  const tilt=lean*0.35+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  const stanceEnd=0.56,xStart=stepLen*0.48,xEnd=xStart-cycleTravel*stanceEnd
  for(let i=0;i<2;i++){
   const s=(u+i*0.5)%1
   if(s<=stanceEnd){
    const xLoc=xStart-cycleTravel*s
    const heelIn=-0.14*(1-step(0,0.09,s))
    const toeOut=(P.infected?0.34:0.42)*step(0.41,stanceEnd,s)
    feet.push(locPlanted(xLoc,heelIn+toeOut,F,0))
    plantedFlags.push(true)
   }else{
    const sw=(s-stanceEnd)/(1-stanceEnd)
    const fTake=locPlanted(xEnd,P.infected?0.34:0.42,F,0)
    const fLand=locPlanted(xStart,-0.14,F,0)
    const drag=P.asym?.footDrag[i]?P.asym.footDrag[i]*1.4*sin(PI*sw):0
    const ang=mix(fTake.angle,fLand.angle,step(0.08,0.94,sw))+0.09*sin(PI*sw)+drag
    const lift=(P.infected?22:36)*legS*Math.pow(sin(PI*sw),1.15)
    const ank=pt(mix(fTake.ankle.x,fLand.ankle.x,step(0.04,0.96,sw)),mix(fTake.ankle.y,fLand.ankle.y,sw)-lift)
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
   const swing=side*0.44*cos(2*PI*u-0.17)*infQ
   const armLag=P.asym?.armLag?P.asym.armLag[i]*0.8:0
   const upA=0.11+swing+lean*0.3+armLag+(i?0:-P.armClearance*0.008)
   const foA=upA+0.36+0.18*side*cos(2*PI*u)
   return solveArmAngleP3(hip,lean,i,upA,foA,'loose',P,u,id,0,withProfile)
  })
  return wrapPose({hip,lean,tilt,neck,ear,leg:legs,arm},{groundOffset,cycleTravel,rootSpeed:(cycleTravel/1.12)*P.cadence,flightRatio:0})
 }

 // 2) RUN (M031) — Direct V2 chase port (4fa9c61): zero-slide toe push-off, hip-driven Hermite swing, genuine flight phase
 if(id==='run'){
  const cycleTravel=574.2*xScale,groundOffset=u*cycleTravel
  const hipBase=B.thigh+B.shin+F.height-6*standS
  const phase=2*PI*u
  const bounce=(21+9*cos(2*phase-1.81))*standS+kneeDrop*0.6
  const hipRaw=pt(-5*xScale*cos(phase+0.6),-(hipBase-bounce))
  const lean=(0.29+0.018*sin(2*phase-1))*infQ+P.leanBias*0.85
  const tilt=lean*0.24+0.014*sin(2*phase)+P.tiltBias*0.6+uprightHead*0.7
  const feet=[],plantedFlags=[]
  const stanceEnd=0.345,leadX=57*xScale,pushRoll=0.58*infQ
  for(let i=0;i<2;i++){
   const s=(u+i*0.5)%1
   if(s<=stanceEnd){
    const xLoc=leadX-cycleTravel*s
    const roll=pushRoll*step(0.16,stanceEnd,s)
    feet.push(locPlanted(xLoc,roll,F,0))
    plantedFlags.push(true)
   }else{
    const sw=(s-stanceEnd)/(1-stanceEnd)
    const [thA,shA,pitchA]=arc3(V2_RUN_KNOTS,sw)
    const fwd=hipRaw.x+B.thigh*sin(thA*infQ)+B.shin*sin(shA*infQ)
    const down=hipRaw.y+B.thigh*cos(thA*infQ)+B.shin*cos(shA*infQ)
    const w=step(0,0.13,sw)*(1-step(0.89,1,sw))
    const takeoff=locPlanted(leadX-cycleTravel*stanceEnd,pushRoll,F,0)
    const strike=locPlanted(leadX,0,F,0)
    const baseTarget=sw<0.5?takeoff:strike
    const pitch=mix(baseTarget.angle,pitchA*infQ,w)
    const clear=max(F.toe*sin(pitch),-F.heel*sin(pitch))+F.height*(cos(pitch)-1)
    let ank=pt(mix(baseTarget.ankle.x,fwd,w),min(-clear-F.height,mix(baseTarget.ankle.y,down,w)))
    // Preserve exact reach envelope so small R04 / tall R07 stay smooth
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
   const drive=side*cos(phase+0.87)
   const armLag=P.asym?.armLag?P.asym.armLag[i]*0.7:0
   const upA=(-0.44+1.055*drive)*infQ+lean+armLag
   const bend=1.53+0.21*(-side)*cos(phase+0.45)-0.08*sin(2*phase)
   const foA=upA+bend
   return solveArmAngleP3(hip,lean,i,upA,foA,'fist',P,u,id,0,withProfile)
  })
  return wrapPose({hip,lean,tilt,neck,ear,leg:legs,arm},{groundOffset,cycleTravel,rootSpeed:(cycleTravel/0.58)*P.cadence,flightRatio:0.31})
 }

 // 3) BRAKE (M034) — decelerate from sprint run-in, zero-slide heel-dig plant, backward recoil & recover
 if(id==='brake'){
  const C=(...a)=>curve(u,...a)
  const hipRaw=pt(
   C(0,-132,.26,38,.46,118,.74,132,1,134)*xScale,
   -(B.thigh+B.shin+F.height-6*standS)*C(0,.91,.24,.84,.48,.74,.76,.88,1,.96)+kneeDrop
  )
  const lean=C(0,18,.26,-4,.48,-16,.76,-4,1,4)*R+P.leanBias
  const tilt=C(0,6,.26,4,.48,8,.76,3,1,2)*R+P.tiltBias+uprightHead
  const feet=[],plantedFlags=[]
  const xLead=210*xScale,xTrail=58*xScale
  // leg[0] lead braking foot plants at u=0.28 and stays locked at xLead
  if(u>=0.28){
   const r=-0.36*(1-step(0.28,0.48,u))
   feet.push(locPlanted(xLead,r,F,0));plantedFlags.push(true)
  }else{
   const v=u/0.28
   const ank=pt(mix(-16*xScale,locPlanted(xLead,-0.36,F,0).ankle.x,step(0,1,v)),mix(-48*legS,locPlanted(xLead,-0.36,F,0).ankle.y,v)-26*legS*sin(PI*v))
   const f=locFootAt(ank,mix(0.22,-0.36,v),F),pen=max(f.toe.y,f.heel.y)
   feet.push(pen>0?locFootAt(pt(ank.x,ank.y-pen),f.angle,F):f);plantedFlags.push(false)
  }
  // leg[1] trailing foot plants at u=0.38 and stays locked at xTrail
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
  const flare=step(0.18,0.48,u)*(1-step(0.72,1.0,u))
  const style={mixW:flare}
  const arm=[0,1].map(i=>{
   const side=i?-1:1
   const flareArm=i?-0.46:0.48
   const upA=mix(side*0.55,flareArm,flare)+lean*0.35+(P.asym?.armLag?P.asym.armLag[i]:0)
   const foA=upA+mix(1.15,i?0.36:0.48,flare)
   return solveArmAngleP3(hip,lean,i,upA,foA,style,P,u,id,0,withProfile)
  })
  return wrapPose({hip,lean,tilt,neck,ear,leg:legs,arm})
 }

 // 4) TURN (M035) — 180-degree in-place pivot where head look leads body face by ~0.17 phase
 if(id==='turn'){
  const C=(...a)=>curve(u,...a)
  const dip=sin(PI*clamp((u-0.12)/0.56))
  const hipBase=B.thigh+B.shin+F.height-12*standS-kneeDrop
  const hipRaw=pt(C(0,0,.35,4,.65,-2,1,0)*xScale,-(hipBase-22*standS*dip))
  const lean=C(0,3,.28,11,.52,14,.78,8,1,3)*R+P.leanBias
  const face=1-2*step(0.32,0.72,u)
  const look=1-2*step(0.18,0.52,u)
  const tilt=C(0,1,.25,-4,.52,-2,.8,2,1,1)*R+P.tiltBias+uprightHead
  const pivotBall=sin(PI*clamp((u-0.28)/0.48))
  const f0=locPlanted(10*xScale,0.22*pivotBall,F,0)
  const stepPhase=clamp((u-0.30)/0.52)
  const lift1=24*legS*sin(PI*stepPhase)
  const x1=mix(-16*xScale,-12*xScale,step(0.30,0.82,u))+18*xScale*sin(PI*stepPhase)
  const f1Base=locPlanted(x1,0.14*sin(PI*stepPhase),F,0)
  const f1=lift1>0.1?locFootAt(add(f1Base.ankle,0,-lift1),f1Base.angle,F):f1Base
  const {hip,legs}=finalizeLocomotionLegs(hipRaw,[f0,f1],[pivotBall<0.05,lift1<0.1],[0,0],B,F,P.hipRadius)
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const gather=sin(PI*clamp((u-0.26)/0.52))
  const arm=[0,1].map(i=>{
   const side=i?1:-1
   const upA=mix(side*0.14,side*0.05-0.18,gather)+lean*0.3+(P.asym?.armLag?P.asym.armLag[i]*0.7:0)
   const foA=upA+mix(0.34,0.92,gather)
   return solveArmAngleP3(hip,lean,i,upA,foA,'loose',P,u,id,0,withProfile)
  })
  return wrapPose({hip,lean,tilt,neck,ear,leg:legs,arm},{face,look,pivotX:0})
 }

 // 5) STAIR UP (M067) & 6) STAIR DOWN (M068) — Real-world multi-size stairs (standard / shallow / steep)
 const upDir=id==='stairUp'
 const st=resolveStairs(options.stairs)
 const {tread,rise,steps}=st
 const dir=upDir?1:-1
 const stairSpec={...st,startX:0,dir}
 const stepY=k=>upDir?-k*rise:-(steps-k)*rise
 const stepX=(k,sideOffset=0)=>k<=0?-tread*0.48+sideOffset:(k-1)*tread+tread*0.46+sideOffset
 const nMoves=steps+1
 // Alternating step tracks: leg0 lands 0 -> 1 -> 3 -> ..., leg1 lands 0 -> 2 -> 4 -> ..., gathering side-by-side at end
 const track=[[],[]]
 track[0].push({x:stepX(0,8*xScale),y:stepY(0)})
 track[1].push({x:stepX(0,-10*xScale),y:stepY(0)})
 for(let mIdx=0;mIdx<nMoves;mIdx++){
  const mover=mIdx%2
  const targetK=min(steps,mIdx+1)
  const off=targetK===steps?(mover?-10*xScale:8*xScale):0
  track[mover].push({x:stepX(targetK,off),y:stepY(targetK)})
  track[1-mover].push({...track[1-mover].at(-1)})
 }
 // Map normalized time u cleanly across nMoves with brief stand-in / stand-out holds
 const mSpan=0.84/nMoves,t0=0.06
 const feet=[],plantedFlags=[],floorYs=[]
 let sumFloorY=0,hipAnchorX=0
 for(let i=0;i<2;i++){
  let done=true
  for(let mIdx=0;mIdx<nMoves;mIdx++){
   const aT=t0+mIdx*mSpan,bT=aT+mSpan*0.86
   const from=track[i][mIdx],to=track[i][mIdx+1]
   if(from.x===to.x&&from.y===to.y)continue
   if(u<aT){
    feet.push(locPlanted(from.x,0,F,from.y));plantedFlags.push(true);floorYs.push(from.y)
    sumFloorY+=from.y;hipAnchorX+=from.x*0.5;done=false;break
   }
   if(u<=bT){
    const sw=clamp((u-aT)/(bT-aT))
    const fFrom=locPlanted(from.x,0,F,from.y),fTo=locPlanted(to.x,0,F,to.y)
    const vx=upDir?step(0.18,0.96,sw):step(0.02,0.72,sw)
    const vy=upDir?step(0.0,0.52,sw):step(0.36,1.0,sw)
    const arcLift=(upDir?(30+rise*0.48):(22+rise*0.36))*Math.pow(sin(PI*sw),1.05)
    const pitch=upDir?(0.18*sin(PI*sw)):(0.24*sin(PI*sw))
    const ax=mix(fFrom.ankle.x,fTo.ankle.x,vx)
    const ay=mix(fFrom.ankle.y,fTo.ankle.y,vy)-arcLift
    const f=locFootAt(pt(ax,ay),pitch,F)
    const safeY=mix(from.y,to.y,vy)
    feet.push(f);plantedFlags.push(false);floorYs.push(safeY)
    sumFloorY+=mix(from.y,to.y,sw);hipAnchorX+=mix(from.x,to.x,vx)*0.5;done=false;break
   }
  }
  if(done){
   const end=track[i].at(-1)
   feet.push(locPlanted(end.x,0,F,end.y));plantedFlags.push(true);floorYs.push(end.y)
   sumFloorY+=end.y;hipAnchorX+=end.x*0.5
  }
 }
 const avgSurface=sumFloorY*0.5
 const stairSlope=atan2(rise,tread)
 const moveEnv=step(0.03,0.14,u)*(1-step(0.88,0.98,u))
 const climbDrop=(upDir?(18+rise*0.26):(14+rise*0.18))*standS*moveEnv
 const strideBob=5*legS*Math.abs(sin(PI*clamp((u-t0)/max(1e-4,nMoves*mSpan))*nMoves))*moveEnv
 const hipStand=B.thigh+B.shin+F.height-11*standS-kneeDrop
 // Anchor hip below max-step reach so smaller profiles (R04) stay strictly within leg reach on steep stairs!
 const maxFootY=max(feet[0].ankle.y,feet[1].ankle.y)
 const rawHipY=avgSurface-hipStand+climbDrop-strideBob
 const clampedHipY=max(rawHipY,maxFootY-(B.thigh+B.shin-8))
 const hipRaw=pt(hipAnchorX-(upDir?-6:4)*xScale*moveEnv,min(min(floorYs[0],floorYs[1])-P.hipRadius,clampedHipY))
 const lean=(upDir?(0.24+stairSlope*0.22)*moveEnv+0.05:(0.10+stairSlope*0.08)*moveEnv+0.04)*infQ+P.leanBias
 const tilt=(upDir?-lean*0.32:lean*0.36)+P.tiltBias+uprightHead
 const {hip,legs}=finalizeLocomotionLegs(hipRaw,feet,plantedFlags,floorYs,B,F,P.hipRadius)
 const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
 const armPhase=nMoves*PI*clamp((u-t0)/max(1e-4,nMoves*mSpan))
 const arm=[0,1].map(i=>{
  const side=i?1:-1
  const sw=side*(upDir?0.42:0.28)*cos(armPhase)*moveEnv*infQ
  const upA=(upDir?0.16:0.08)+sw+lean*0.2+(P.asym?.armLag?P.asym.armLag[i]*0.7:0)
  const foA=upA+(upDir?0.68:0.42)+0.16*side*cos(armPhase)*moveEnv
  return solveArmAngleP3(hip,lean,i,upA,foA,'loose',P,u,id,min(floorYs[0],floorYs[1]),withProfile)
 })
 const totalW=steps*tread,totalH=steps*rise
 const camScale=min(0.84,450/(totalH+490),680/(totalW+280))
 return wrapPose({hip,lean,tilt,neck,ear,leg:legs,arm},{
  props:{stairs:stairSpec},
  camera:{center:totalW*0.5,ground:524,scale:camScale}
 })
}
