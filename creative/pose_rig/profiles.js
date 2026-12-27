// Master Rig P2 proportion profiles (R01-R08) and inverse-kinematics pose retargeter.
// Keeps F3Rig's floor y=0 and radian joint angles while separating motion curves from bone sizes.
const profiles=Object.freeze({
 R01:Object.freeze({
  id:'R01',name:'ผู้ใหญ่ชาย',role:'ADULT MALE BASE',
  bones:Object.freeze({thigh:124,shin:122,upper:86,fore:78,trunk:137,collar:163,neck:28}),
  foot:Object.freeze({height:19,heel:18,toe:45}),
  hipRadius:24,shoulderOffset:7.0,armClearance:0,headScale:1.00,limbWidth:1.00,torsoWidth:1.00,
  stride:1.00,cadence:1.00,leanBias:0,tiltBias:0,kneeBias:0,bikeSeatX:0,bikeLean:13,asym:null,infected:false
 }),
 R02:Object.freeze({
  id:'R02',name:'ผู้ใหญ่หญิง',role:'ADULT FEMALE',
  bones:Object.freeze({thigh:122,shin:120,upper:79,fore:72,trunk:126,collar:151,neck:27}),
  foot:Object.freeze({height:18,heel:16,toe:41}),
  hipRadius:22,shoulderOffset:5.5,armClearance:0,headScale:0.97,limbWidth:0.88,torsoWidth:0.86,
  stride:0.96,cadence:1.04,leanBias:-0.01,tiltBias:0,kneeBias:0,bikeSeatX:8,bikeLean:14,asym:null,infected:false
 }),
 R03:Object.freeze({
  id:'R03',name:'วัยรุ่น',role:'TEEN',
  bones:Object.freeze({thigh:114,shin:112,upper:75,fore:68,trunk:118,collar:141,neck:26}),
  foot:Object.freeze({height:17.5,heel:16,toe:40}),
  hipRadius:21,shoulderOffset:6.0,armClearance:0,headScale:1.03,limbWidth:0.86,torsoWidth:0.85,
  stride:0.92,cadence:1.08,leanBias:0.01,tiltBias:0,kneeBias:0,bikeSeatX:14,bikeLean:16,asym:null,infected:false
 }),
 R04:Object.freeze({
  id:'R04',name:'เด็ก',role:'CHILD',
  bones:Object.freeze({thigh:91,shin:90,upper:60,fore:54,trunk:94,collar:114,neck:23}),
  foot:Object.freeze({height:16,heel:14,toe:35}),
  hipRadius:18,shoulderOffset:5.0,armClearance:0,headScale:1.12,limbWidth:0.74,torsoWidth:0.74,
  stride:0.74,cadence:1.28,leanBias:0.015,tiltBias:-0.02,kneeBias:0,bikeSeatX:30,bikeLean:22,asym:null,infected:false
 }),
 R05:Object.freeze({
  id:'R05',name:'ผู้สูงอายุ',role:'ELDERLY',
  bones:Object.freeze({thigh:112,shin:110,upper:80,fore:73,trunk:129,collar:153,neck:26}),
  foot:Object.freeze({height:18,heel:17,toe:43}),
  hipRadius:24,shoulderOffset:7.5,armClearance:2,headScale:1.00,limbWidth:0.98,torsoWidth:1.04,
  stride:0.88,cadence:0.88,leanBias:0.105,tiltBias:-0.06,kneeBias:0.05,bikeSeatX:8,bikeLean:16,asym:null,infected:false
 }),
 R06:Object.freeze({
  id:'R06',name:'ร่างใหญ่',role:'STURDY BUILD',
  bones:Object.freeze({thigh:122,shin:120,upper:88,fore:80,trunk:141,collar:167,neck:28}),
  foot:Object.freeze({height:20,heel:19,toe:47}),
  hipRadius:26,shoulderOffset:10.5,armClearance:6,headScale:1.02,limbWidth:1.14,torsoWidth:1.18,
  stride:0.98,cadence:0.94,leanBias:0,tiltBias:0,kneeBias:0,bikeSeatX:-4,bikeLean:12,asym:null,infected:false
 }),
 R07:Object.freeze({
  id:'R07',name:'สูงผอม',role:'TALL SLIM',
  bones:Object.freeze({thigh:136,shin:134,upper:92,fore:84,trunk:144,collar:171,neck:30}),
  foot:Object.freeze({height:19,heel:18,toe:46}),
  hipRadius:22,shoulderOffset:6.0,armClearance:0,headScale:0.96,limbWidth:0.84,torsoWidth:0.84,
  stride:1.10,cadence:0.95,leanBias:0.01,tiltBias:0,kneeBias:0,bikeSeatX:-8,bikeLean:12,asym:null,infected:false
 }),
 R08:Object.freeze({
  id:'R08',name:'ผู้ติดเชื้อ',role:'INFECTED',
  bones:Object.freeze({thigh:124,shin:122,upper:86,fore:78,trunk:137,collar:163,neck:28}),
  foot:Object.freeze({height:19,heel:18,toe:45}),
  hipRadius:24,shoulderOffset:7.0,armClearance:0,headScale:1.00,limbWidth:1.00,torsoWidth:1.00,
  stride:0.90,cadence:0.90,leanBias:0.14,tiltBias:0.16,kneeBias:0.04,bikeSeatX:0,bikeLean:15,
  asym:Object.freeze({shoulderDrop:Object.freeze([5,-4]),armLag:Object.freeze([0.16,-0.10]),footDrag:Object.freeze([0,0.06]),headCock:0.09}),
  infected:true
 })
})

function resolveProfile(profile='R01',options={}){
 const id=typeof profile==='string'?profile:profile?.id
 if(!Object.hasOwn(profiles,id))throw Error('Unknown F3 profile: '+id)
 let spec=profiles[id]
 if(id==='R08'){
  const baseId=options.baseProfile&&options.baseProfile!=='R08'?options.baseProfile:'R01'
  if(!Object.hasOwn(profiles,baseId))throw Error('Unknown F3 baseProfile: '+baseId)
  const b=profiles[baseId]
  spec={
   ...b,id:'R08',baseId,name:'ผู้ติดเชื้อ ('+baseId+')',role:'INFECTED',
   leanBias:b.leanBias+0.13,tiltBias:b.tiltBias+0.16,kneeBias:b.kneeBias+0.04,
   stride:b.stride*0.90,cadence:b.cadence*0.90,
   asym:profiles.R08.asym,infected:true
  }
 }else{
  spec={...spec,baseId:id}
 }
 if(typeof profile==='object'&&profile)spec={...spec,...profile,bones:{...spec.bones,...profile.bones},foot:{...spec.foot,...profile.foot}}
 if(options.overrides){
  const o=options.overrides
  spec={...spec,...o,bones:{...spec.bones,...o.bones},foot:{...spec.foot,...o.foot}}
 }
 return spec
}

function footAtP(ankle,angle,F){
 const c=cos(angle),s=sin(angle)
 const edge=x=>add(ankle,x*c-F.height*s,x*s+F.height*c)
 return {ankle,angle,toe:edge(F.toe),heel:edge(-F.heel)}
}
function plantedP(x,r,F){
 const dx=r>=0?F.toe:-F.heel
 return footAtP(pt(x+dx-dx*cos(r)+F.height*sin(r),-dx*sin(r)-F.height*cos(r)),r,F)
}
function baseFootX(f0){
 const dx0=f0.angle>=0?45:-18
 return f0.ankle.x-dx0+dx0*cos(f0.angle)-19*sin(f0.angle)
}
function shoulderAtP(hip,lean,i,P){
 const a=up(hip,P.bones.trunk,lean)
 const base=add(a,(i?P.shoulderOffset:-P.shoulderOffset)*cos(lean),(i?P.shoulderOffset:-P.shoulderOffset)*sin(lean))
 if(!P.asym?.shoulderDrop)return base
 return add(base,0,P.asym.shoulderDrop[i]*(1-0.45*clamp((Math.abs(lean)-0.55)/0.45)))
}
function scalePalm(palm,handS,wrist,handAngle,floorY=0){
 if(!palm)return null
 const r=handAngle+PI/2,c=cos(r),s=sin(r)
 const radii=[5.7,5.6,5,4.5,7.2].map(v=>(v/2)*handS)
 const scaleList=arr=>arr.map(q=>pt(q.x*handS,q.y*handS))
 let digits=palm.digits.map(scaleList)
 let thumb=scaleList(palm.thumb)
 let drop=palm.drop*handS
 // Recompute maximum protrusion below floorY in wrist frame and retract into drop/lift if needed
 const worldY=q=>wrist.y+s*q.x+c*q.y
 const base=worldY(pt(12*handS,(8+palm.press*0.8)*handS+drop))+1.2*handS
 if(base>floorY+1e-7){
  const corr=floorY-base
  const dy=c>0.25?corr/c:corr
  drop+=dy
 }
 let excess=0
 const check=(path,rad)=>{for(const q of path){const y=worldY(q)+rad;if(y>excess)excess=y}}
 digits.forEach((p,j)=>check(p,radii[j]))
 check(thumb,radii[4])
 return {digits,thumb,press:palm.press,drop,spread:palm.spread,scale:handS,_excessY:excess}
}
function clampArmTarget(shoulder,target,B){
 const dx=target.x-shoulder.x,dy=target.y-shoulder.y,d=hypot(dx,dy)
 const lo=Math.abs(B.upper-B.fore)+0.5,hi=B.upper+B.fore-0.5
 if(d<1e-5)return pt(shoulder.x,shoulder.y+lo)
 if(d<lo)return add(shoulder,dx*(lo/d),dy*(lo/d))
 if(d>hi)return add(shoulder,dx*(hi/d),dy*(hi/d))
 return target
}

function clampElbowToFloor(shoulder,wrist,B,elbowR,wristR){
 let elbow=joint(shoulder,wrist,B.upper,B.fore,1)
 if(elbow.y>-elbowR){
  const elSign=elbow.x>=shoulder.x?1:-1
  const wrSign=wrist.x>=elbow.x?1:-1
  const ey=-elbowR,wy=min(wrist.y,-wristR)
  if(Math.abs(ey-shoulder.y)<=B.upper){
   const dxE=sqrt(max(0,B.upper*B.upper-(ey-shoulder.y)**2))
   elbow=pt(shoulder.x+elSign*dxE,ey)
   const dx=wrist.x-elbow.x,dy=wy-ey,d=hypot(dx,dy)
   const wProj=d>1e-5?pt(elbow.x+dx*(B.fore/d),ey+dy*(B.fore/d)):pt(elbow.x+wrSign*B.fore,ey)
   if(wProj.y<=-wristR){
    wrist=wProj
   }else{
    const dxW=sqrt(max(0,B.fore*B.fore-(wy-ey)**2))
    wrist=pt(elbow.x+(dx>=0?1:-1)*dxW,wy)
   }
  }else{
   wrist=clampArmTarget(shoulder,pt(wrist.x,min(wrist.y,-elbowR)),B)
   elbow=joint(shoulder,wrist,B.upper,B.fore,1)
  }
 }
 return {elbow,wrist}
}

function solveArmIK(shoulder,rawWrist,handSpec,B,u,i,id){
 const elbowR=16*(B.fore/78),handS=clamp(B.fore/78,0.72,1.12),wristR=10*handS
 let wrist=clampArmTarget(shoulder,rawWrist,B)
 let {elbow,wrist:clampedW}=clampElbowToFloor(shoulder,wrist,B,elbowR,wristR)
 wrist=clampedW
 if(wrist.y+wristR>0){
  wrist=clampArmTarget(shoulder,pt(wrist.x,-wristR),B)
  ;({elbow,wrist}=clampElbowToFloor(shoulder,wrist,B,elbowR,wristR))
 }
 const hand=handSpec.hand
 if(handSpec.fist||!handSpec.palm){
  return handSpec.fist?{shoulder,elbow,wrist,hand,fist:true}:{shoulder,elbow,wrist,hand}
 }
 let palm=scalePalm(handSpec.palm,handS,wrist,hand)
 if(palm._excessY>1e-5){
  if(palm.press>0.95&&Math.abs(hand+PI/2)<0.08){
   const safeWy=min(wrist.y,wrist.y-palm._excessY-1e-4,-wristR)
   const cand=clampArmTarget(shoulder,pt(wrist.x,safeWy),B)
   const res=clampElbowToFloor(shoulder,cand,B,elbowR,wristR)
   if(res.wrist.y<=safeWy+1e-3){wrist=res.wrist;elbow=res.elbow}
   else{palm={...palm,drop:max(0,palm.drop-palm._excessY-0.2)}}
  }else{
   const safeWy=min(-wristR,wrist.y-palm._excessY-0.1)
   const cand=clampArmTarget(shoulder,pt(wrist.x,safeWy),B)
   const res=clampElbowToFloor(shoulder,cand,B,elbowR,wristR)
   wrist=res.wrist;elbow=res.elbow
  }
  palm=scalePalm(handSpec.palm,handS,wrist,hand)
  if(palm._excessY>1e-5){
   const corr=palm._excessY+0.05
   const r=hand+PI/2,c=cos(r),s=sin(r)
   palm={
    ...palm,
    drop:c>0.25?palm.drop-corr/c:palm.drop,
    digits:palm.digits.map(path=>path.map(q=>pt(q.x-s*corr,q.y-c*corr))),
    thumb:palm.thumb.map(q=>pt(q.x-s*corr,q.y-c*corr))
   }
  }
 }
 delete palm._excessY
 return {shoulder,elbow,wrist,hand,palm}
}

function retargetActor(m0,P,id,u,options={}){
 const B=P.bones,F=P.foot
 const legS=(B.thigh+B.shin)/246
 const standS=(B.thigh+B.shin+F.height)/265
 const armS=(B.upper+B.fore)/164
 const handS=clamp(B.fore/78,0.72,1.12)
 const xScale=min(P.stride,legS*1.03)
 const floorKneeR=19*(B.shin/122)
 const props={}
 let hip,lean,tilt,feet=[],knee0=null

 // 1) Motorcycle riding (real-world scooter geometry)
 if(id==='ride'){
  const baseBike={...bikeDefaults,seatX:P.bikeSeatX,lean:P.bikeLean}
  const spec=options.bike?{...baseBike,...options.bike}:baseBike
  if(!Object.values(spec).every(Number.isFinite))throw Error('Invalid bike parameter')
  const {seatX,barX,barY,pegX,pegY}=spec
  const w=2*PI*u
  const seat=pt(seatX,-218),grip=pt(barX,barY),peg=pt(pegX,pegY)
  props.bike={seat,grip,peg,roll:w*2}
  hip=add(seat,0,-P.hipRadius)
  lean=(spec.lean+0.85*sin(w))*R+P.leanBias*0.35
  tilt=(3-0.9*cos(w))*R+P.tiltBias*0.4
  for(let i=0;i<2;i++)feet.push(footAtP(add(peg,-12*i*(F.toe/45),-F.height),0,F))
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const leg=[],arm=[]
  for(let i=0;i<2;i++){
   const knee=joint(hip,feet[i].ankle,B.thigh,B.shin,-1)
   leg.push({hip,knee,...feet[i]})
   const shoulder=shoulderAtP(hip,lean,i,P)
   const wrist=add(grip,(-9+i*3)*handS,2)
   const elbow=joint(shoulder,wrist,B.upper,B.fore,1)
   arm.push({shoulder,elbow,wrist,hand:-1.35})
  }
  return {
   id,u,t:actions[id].seconds*u,hip,lean,tilt,neck,ear,shock:0,leg,arm,props,
   profile:P.id,baseProfile:P.baseId,profileSpec:P,bones:B,foot:F,headScale:P.headScale
  }
 }

 // 2) Chair (feet flat on floor y=0, hip flush on chair top)
 if(id==='chair'){
  const chairTop=roundTo(-Math.min(137,Math.max(100,B.shin+F.height-2)),1)
  const ck=chairTop/-137
  props.chair={top:chairTop,left:Math.round(-57*ck),right:Math.round(94*ck)}
  const base=113*legS
  for(let i=0;i<2;i++)feet.push(plantedP(base+(i?-14:9)*legS,0,F))
  const load=curve(u,0,0,.15,.045,.64,.91,.78,1,.89,.985,1,1)
  const maxStandY=-(B.thigh+B.shin+F.height-6-(P.kneeBias||0)*60)
  const seatY=chairTop-P.hipRadius
  hip=pt(base-6*legS-107*legS*load,mix(maxStandY,seatY,load))
  const upright=1-0.55*load
  lean=m0.lean+P.leanBias*upright
  tilt=m0.tilt+P.tiltBias*upright+(P.asym?P.asym.headCock*sin(u*PI*2+0.7)*0.4:0)
  const maxLeg=B.thigh+B.shin-0.35
  for(const f of feet){
   const d=hypot(hip.x-f.ankle.x,hip.y-f.ankle.y)
   if(d>maxLeg){
    if(load>0.99){
     const dy=hip.y-f.ankle.y
     const dxMax=sqrt(max(0,maxLeg*maxLeg-dy*dy))
     hip=pt(max(hip.x,f.ankle.x-dxMax),seatY)
    }else{
     const k=maxLeg/d
     hip=pt(f.ankle.x+(hip.x-f.ankle.x)*k,min(-P.hipRadius,f.ankle.y+(hip.y-f.ankle.y)*k))
    }
   }
  }
  const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
  const leg=[],arm=[]
  for(let i=0;i<2;i++){
   const knee=joint(hip,feet[i].ankle,B.thigh,B.shin,-1)
   leg.push({hip,knee,...feet[i]})
   const shoulder=shoulderAtP(hip,lean,i,P)
   const a0=m0.arm[i]
   const dx=(a0.wrist.x-a0.shoulder.x)*armS+(P.armClearance*0.35)
   const dy=(a0.wrist.y-a0.shoulder.y)*armS
   const rawW=add(shoulder,dx,dy)
   arm.push(solveArmIK(shoulder,rawW,a0,B,u,i,id))
  }
  return {
   id,u,t:actions[id].seconds*u,hip,lean,tilt,neck,ear,shock:0,leg,arm,props,
   profile:P.id,baseProfile:P.baseId,profileSpec:P,bones:B,foot:F,headScale:P.headScale
  }
 }

 // 3) General actions
 if(m0.props.box){
  const q0=m0.props.box
  props.box={x:Math.round(q0.x*xScale),width:Math.round(q0.width*xScale),height:Math.round(q0.height*legS)}
 }
 if(m0.props.bat){
  props.bat={...m0.props.bat}
 }

 const upright=clamp(1-(Math.abs(m0.lean)-0.55)/0.45,0,1)
 const standingKneeDrop=(m0.hip.y<-200&&upright>0.7)?(P.kneeBias||0)*58:0
 lean=m0.lean+P.leanBias*upright
 tilt=m0.tilt+P.tiltBias*upright+(P.asym?P.asym.headCock*upright*sin(m0.u*PI*2+0.7):0)

 let plantedFlags=[]
 if(id==='faceDown'||(m0.fall!==undefined&&!m0.supine)){
  const l0=m0.leg[0]
  const shin0=atan2(l0.knee.x-l0.ankle.x,-(l0.knee.y-l0.ankle.y))
  const thigh0=atan2(l0.hip.x-l0.knee.x,-(l0.hip.y-l0.knee.y))
  const f0=plantedP(baseFootX(l0)*xScale,l0.angle,F)
  knee0=up(f0.ankle,B.shin,shin0)
  if(knee0.y+floorKneeR>0){
   const minCos=-(floorKneeR+f0.ankle.y)/B.shin
   const ang=min(shin0,Math.acos(clamp(minCos,-1,1)))
   knee0=up(f0.ankle,B.shin,ang)
  }
  hip=up(knee0,B.thigh,thigh0)
  if(hip.y>-P.hipRadius){
   hip=pt(hip.x,-P.hipRadius)
   knee0=joint(hip,f0.ankle,B.thigh,B.shin,-1)
  }
  feet.push(f0);plantedFlags.push(true)
  const f10=m0.leg[1]
  const bx10=baseFootX(f10)
  const lift=(planted(bx10,f10.angle).ankle.y-f10.ankle.y)*legS
  const rearBase=plantedP(bx10*xScale,f10.angle,F)
  const fy=rearBase.ankle.y-max(0,lift)
  const fx=max(rearBase.ankle.x,hip.x-sqrt(max(0,(B.thigh+B.shin-0.5)**2-(fy-hip.y)**2)))
  feet.push(footAtP(pt(fx,fy),rearBase.angle,F))
  plantedFlags.push(lift<0.5)
 }else{
  let hipY=-(P.hipRadius+max(0,-m0.hip.y-24)*standS-standingKneeDrop)
  hip=pt(m0.hip.x*xScale,min(-P.hipRadius,hipY))
  if(id==='roll'){
   const cHead=B.collar*cos(lean)+B.neck*cos(tilt)-36*P.headScale
   const cSh=B.trunk*cos(lean)-22
   const minHy=min(-P.hipRadius,cHead,cSh,B.collar*cos(lean)-42)
   if(hip.y>minHy)hip=pt(hip.x,minHy)
  }
  for(let i=0;i<2;i++){
   const f0=m0.leg[i]
   const f0Max=max(f0.heel.y,f0.toe.y)
   if(m0.props.box&&Math.abs(f0Max+m0.props.box.height)<0.1){
    const anchorX=baseFootX(f0)*xScale
    const bf=plantedP(anchorX,f0.angle,F)
    feet.push(footAtP(add(bf.ankle,0,-props.box.height),f0.angle,F))
    plantedFlags.push(true)
   }else{
    const ax=hip.x+(f0.ankle.x-m0.hip.x)*xScale
    const ay=hip.y+(f0.ankle.y-m0.hip.y)*legS
    let ff=footAtP(pt(ax,ay),f0.angle,F)
    const ceiling=props.box&&max(ff.toe.x,ff.heel.x)>=props.box.x?-props.box.height:0
    const pen=max(ff.toe.y,ff.heel.y)-ceiling
    if(pen>0)ff=footAtP(pt(ax,ay-pen),f0.angle,F)
    if(Math.abs(f0Max)<12&&ceiling===0){
     const w=step(-12,-0.05,f0Max)
     const drag=P.asym?.footDrag[i]&&upright>0.5&&id!=='squat'&&id!=='chair'&&!m0.props.bat?P.asym.footDrag[i]*w:0
     const pf=plantedP(baseFootX(f0)*xScale,f0.angle+drag,F)
     const mixed=footAtP(lerpPoint(ff.ankle,pf.ankle,w),mix(ff.angle,pf.angle,w),F)
     const pen2=max(mixed.toe.y,mixed.heel.y)
     feet.push(pen2>0?footAtP(add(mixed.ankle,0,-pen2),mixed.angle,F):mixed)
     plantedFlags.push(Math.abs(f0Max)<0.05)
    }else{
     feet.push(ff)
     plantedFlags.push(false)
    }
   }
  }
  const maxLeg=B.thigh+B.shin-0.35,minLeg=Math.abs(B.thigh-B.shin)+0.35
  if(plantedFlags[0]&&plantedFlags[1]){
   const span=hypot(feet[0].ankle.x-feet[1].ankle.x,feet[0].ankle.y-feet[1].ankle.y)
   if(span>2*maxLeg){
    const midX=(feet[0].ankle.x+feet[1].ankle.x)/2,k=(2*maxLeg-2)/span
    for(let i=0;i<2;i++){
     const f0=m0.leg[i],cx=midX+(baseFootX(f0)*xScale-midX)*k
     feet[i]=props.box&&Math.abs(max(f0.heel.y,f0.toe.y)+m0.props.box.height)<0.6
      ?footAtP(add(plantedP(cx,f0.angle,F).ankle,0,-props.box.height),f0.angle,F)
      :plantedP(cx,f0.angle,F)
    }
   }
  }
  for(let iter=0;iter<5;iter++){
   for(let i=0;i<2;i++){
    if(!plantedFlags[i])continue
    const ank=feet[i].ankle
    const dx=hip.x-ank.x,dy=hip.y-ank.y,d=hypot(dx,dy)
    if(d>maxLeg)hip=pt(ank.x+dx*(maxLeg/d),min(-P.hipRadius,ank.y+dy*(maxLeg/d)))
    else if(d<minLeg)hip=pt(ank.x+dx*(minLeg/max(d,1e-4)),min(-P.hipRadius,ank.y+dy*(minLeg/max(d,1e-4))))
   }
  }
  for(let i=0;i<2;i++){
   const ank=feet[i].ankle
   const dx=ank.x-hip.x,dy=ank.y-hip.y,d=hypot(dx,dy)
   if(d>maxLeg||d<minLeg){
    const rT=d>maxLeg?maxLeg:minLeg
    const na=pt(hip.x+dx*(rT/max(d,1e-4)),hip.y+dy*(rT/max(d,1e-4)))
    if(plantedFlags[i]){
     const dyF=ank.y-hip.y,avail=sqrt(max(0,maxLeg*maxLeg-dyF*dyF))
     const cx=hip.x+Math.sign(dx||1)*min(Math.abs(dx),avail-0.5)
     feet[i]=footAtP(pt(cx,ank.y),feet[i].angle,F)
    }else{
     let ff=footAtP(na,feet[i].angle,F)
     const pen=max(ff.toe.y,ff.heel.y)
     if(pen>0)ff=footAtP(pt(na.x,na.y-pen),feet[i].angle,F)
     feet[i]=ff
    }
   }
  }
 }

 // Solve knees first; if either knee dips near floor, raise hip cleanly before finalizing both legs!
 for(let pass=0;pass<8;pass++){
  let minKneeY=0
  for(let i=0;i<2;i++){
   const kn=i===0&&knee0?knee0:joint(hip,feet[i].ankle,B.thigh,B.shin,-1)
   if(kn.y+floorKneeR>minKneeY)minKneeY=kn.y+floorKneeR
  }
  if(minKneeY<=1e-5)break
  const lift=minKneeY*1.15
  const canLift=f=>feet.every(q=>hypot(hip.x-q.ankle.x,(hip.y-f)-q.ankle.y)<=B.thigh+B.shin-0.25)
  if(canLift(lift)){
   hip=pt(hip.x,hip.y-lift)
   knee0=null
  }else{
   let lo=0,hi=lift
   for(let k=0;k<10;k++){const mid=(lo+hi)/2;if(canLift(mid))lo=mid;else hi=mid}
   if(lo>1e-5){hip=pt(hip.x,hip.y-lo);knee0=null}
   break
  }
 }
 for(let i=0;i<2;i++){
  if(plantedFlags[i])continue
  for(let pass=0;pass<6;pass++){
   const kn=i===0&&knee0?knee0:joint(hip,feet[i].ankle,B.thigh,B.shin,-1)
   const excess=kn.y+floorKneeR
   if(excess<=1e-5)break
   const candA=pt(feet[i].ankle.x,feet[i].ankle.y-excess*1.15)
   const d=hypot(hip.x-candA.x,hip.y-candA.y)
   if(d>=Math.abs(B.thigh-B.shin)+0.35&&d<=B.thigh+B.shin-0.35){
    feet[i]=footAtP(candA,feet[i].angle,F)
   }else break
  }
 }
 const leg=[],arm=[]
 for(let i=0;i<2;i++){
  const f=feet[i]
  const knee=i===0&&knee0?knee0:joint(hip,f.ankle,B.thigh,B.shin,-1)
  leg.push({hip,knee,...f})
 }

 const neck=up(hip,B.collar,lean),ear=up(neck,B.neck,tilt)
 const shoulders=[0,1].map(i=>shoulderAtP(hip,lean,i,P))

 // Retarget arms
 if(id==='batter'){
  const shMid=lerpPoint(shoulders[0],shoulders[1],0.5)
  const shMid0=lerpPoint(m0.arm[0].shoulder,m0.arm[1].shoulder,0.5)
  let grip=add(shMid,(m0.props.bat.grip.x-shMid0.x)*armS,(m0.props.bat.grip.y-shMid0.y)*armS)
  const ang=m0.props.bat.angle
  for(let iter=0;iter<4;iter++){
   for(let i=0;i<2;i++){
    const d=i?13*handS:-13*handS
    const wPos=add(grip,d*sin(ang),-d*cos(ang))
    const dx=wPos.x-shoulders[i].x,dy=wPos.y-shoulders[i].y,distW=hypot(dx,dy)
    const maxA=B.upper+B.fore-1.2
    if(distW>maxA){
     const corr=(distW-maxA)/distW
     grip=add(grip,-dx*corr,-dy*corr)
    }
   }
  }
  props.bat={grip,angle:ang}
  for(let i=0;i<2;i++){
   const d=i?13*handS:-13*handS
   const wPos=add(grip,d*sin(ang),-d*cos(ang))
   arm.push(solveArmIK(shoulders[i],wPos,m0.arm[i],B,u,i,id))
  }
 }else{
  for(let i=0;i<2;i++){
   const a0=m0.arm[i],sh=shoulders[i]
   let rx=(a0.wrist.x-a0.shoulder.x)*armS,ry=(a0.wrist.y-a0.shoulder.y)*armS
   if(P.armClearance&&rx>0)rx+=P.armClearance*0.45*upright
   const lagW=step(0.25,0.65,upright)
   if(P.asym?.armLag&&lagW>0&&id!=='roll'&&id!=='land'){
    const lag=P.asym.armLag[i]*lagW
    const cl=cos(lag),sl=sin(lag)
    const nrx=rx*cl-ry*sl,nry=rx*sl+ry*cl
    rx=nrx;ry=nry
   }
   let rawW=add(sh,rx,ry)
   // Smoothly blend to exact floor contact as prone/roll/land hands reach floor (-18 -> -10.0)
   if(a0.wrist.y>-18&&(id==='faceDown'||id==='roll'||id==='land'||id==='rushBack'||id==='feedBack')){
    const fb=step(-18,-10.0,a0.wrist.y)
    rawW=pt(rawW.x,mix(rawW.y,-10*handS,fb))
   }
   arm.push(solveArmIK(sh,rawW,a0,B,u,i,id))
  }
 }

 const out={
  id,u,t:actions[id].seconds*u,hip,lean,tilt,neck,ear,shock:m0.shock,leg,arm,props,
  profile:P.id,baseProfile:P.baseId,profileSpec:P,bones:B,foot:F,headScale:P.headScale
 }
 if(m0.fall!==undefined)out.fall=m0.fall
 if(m0.supine!==undefined)out.supine=m0.supine
 if(m0.faceTime!==undefined)out.faceTime=m0.faceTime
 if(m0.closed!==undefined)out.closed=m0.closed
 if(m0.camera)out.camera={...m0.camera}
 return out
}

function solveBaselinePartnerStance(hipTarget,baseX,minKneeR=19){
 // Re-compute baseline R01 zombie legs when partner hip shifts height/x for smaller/taller victims
 const B0=bones,F0=profiles.R01.foot,maxLeg=B0.thigh+B0.shin-0.6
 const minHipY=-F0.height-(maxLeg-16)
 let hip=pt(hipTarget.x,clamp(hipTarget.y,minHipY,-24))
 const feet=[]
 for(let i=0;i<2;i++){
  const fx=baseX[i]
  const f=plantedP(fx,0,F0)
  const d=hypot(hip.x-f.ankle.x,hip.y-f.ankle.y)
  if(d>maxLeg){
   const dy=hip.y-f.ankle.y
   const maxDx=sqrt(max(0,maxLeg*maxLeg-dy*dy))*0.96
   const adjX=hip.x+Math.sign(f.ankle.x-hip.x||-1)*maxDx
   feet.push(footAtP(pt(adjX,f.ankle.y),0,F0))
  }else if(d<Math.abs(B0.thigh-B0.shin)+2){
   const dy=hip.y-f.ankle.y
   const minD=Math.abs(B0.thigh-B0.shin)+3
   const reqDx=sqrt(max(0,minD*minD-dy*dy))
   const adjX=hip.x+Math.sign(f.ankle.x-hip.x||-1)*reqDx
   feet.push(footAtP(pt(adjX,f.ankle.y),0,F0))
  }else feet.push(f)
 }
 let legs=feet.map(f=>({hip,knee:joint(hip,f.ankle,B0.thigh,B0.shin,-1),...f}))
 for(let pass=0;pass<2;pass++){
  const over=max(0,...legs.map(l=>l.knee.y+minKneeR))
  if(over<=1e-5)break
  const candHip=pt(hip.x,hip.y-over-0.25)
  if(feet.every(f=>hypot(candHip.x-f.ankle.x,candHip.y-f.ankle.y)<=maxLeg)){
   hip=candHip
   legs=feet.map(f=>({hip,knee:joint(hip,f.ankle,B0.thigh,B0.shin,-1),...f}))
  }
 }
 return {hip,feet:legs}
}

function retargetPaired(m0,P,id,u,options){
 const m=retargetActor(m0,P,id,u,options)
 const z0=m0.partner
 const z={...z0,hip:{...z0.hip},neck:{...z0.neck},ear:{...z0.ear},leg:z0.leg.map(l=>({...l,hip:{...l.hip},knee:{...l.knee},ankle:{...l.ankle},toe:{...l.toe},heel:{...l.heel}})),arm:z0.arm.map(a=>({...a}))}
 const B0=bones,sign=z.mirror?-1:1
 const world=q=>pt(z.mirror?-q.x:q.x,q.y)
 const local=q=>pt(q.x*sign,q.y)

 if(id==='grapple'){
  const mSh=[m.arm[0].shoulder,m.arm[1].shoulder]
  const zSh=[world(z.arm[0].shoulder),world(z.arm[1].shoulder)]
  for(let i=0;i<2;i++){
   const target=world(add(z.arm[i].wrist,0,0))
   // Find mutually reachable shared grip point in world space
   let lock=lerpPoint(lerpPoint(mSh[i],target,0.5),target,0.5)
   lock=pt(lock.x,min(-18,lock.y))
   const zwDelta=pt(z.mirror?9:-9,-10)
   for(let iter=0;iter<4;iter++){
    // Clamp lock to victim arm reach
    const dm=hypot(lock.x-mSh[i].x,lock.y-mSh[i].y),maxM=P.bones.upper+P.bones.fore-2
    if(dm>maxM)lock=add(mSh[i],(lock.x-mSh[i].x)*(maxM/dm),(lock.y-mSh[i].y)*(maxM/dm))
    // Clamp lock+zwDelta to zombie arm reach
    const zw=add(lock,zwDelta.x,zwDelta.y),dz=hypot(zw.x-zSh[i].x,zw.y-zSh[i].y),maxZ=162
    if(dz>maxZ)lock=pt(zSh[i].x+(zw.x-zSh[i].x)*(maxZ/dz)-zwDelta.x,zSh[i].y+(zw.y-zSh[i].y)*(maxZ/dz)-zwDelta.y)
    lock=pt(lock.x,min(-18,lock.y))
   }
   m.arm[i]=solveArmIK(mSh[i],lock,m0.arm[i],P.bones,u,i,id)
   // Recompute exact z wrist in local coords matching world offset
   const finalLock=m.arm[i].wrist
   const zWristLocal=add(local(finalLock),-9,-10)
   const zShLocal=z.arm[i].shoulder
   const zRes=clampElbowToFloor(zShLocal,clampArmTarget(zShLocal,zWristLocal,B0),B0,16,10)
   const finalZWr=zRes.wrist,zElLocal=zRes.elbow
   const zHandAng=atan2(finalZWr.y-zElLocal.y,finalZWr.x-zElLocal.x)-PI/2
   z.arm[i]={...z.arm[i],shoulder:zShLocal,elbow:zElLocal,wrist:finalZWr,hand:zHandAng}
  }
  m.partner=z
  return m
 }

 if(m0.contact&&m0.fall===undefined){
  // shoulder / upperArm / wrist bites: re-anchor zombie mouth & hands to victim's retargeted arm/shoulder
  const back=id==='shoulder',upper=id==='upperArm'
  const a=m.arm[0]
  const pressure=step(0.06,0.46,u)*(1-0.12*step(0.73,0.96,u))
  const effort=sin(u*PI*5)*step(0.28,0.5,u)
  const f=pressure+0.034*effort
  const target=back?add(a.shoulder,-15,-8):upper?lerpPoint(a.shoulder,a.elbow,0.79):lerpPoint(a.elbow,a.wrist,0.76)
  const bite=add(local(target),-63*(1-pressure)-2,-27*(1-pressure)-(back?7:17))
  let r=z.tilt
  let jaw=pt(36*cos(r)-23*sin(r),36*sin(r)+23*cos(r))
  let ear0=add(bite,-jaw.x,-jaw.y)
  let neck0=up(ear0,-B0.neck,r)
  let candHip=up(neck0,-B0.collar,z.lean)
  const lSign=z.lean>=0?1:-1
  if(candHip.y<-236){
   const cosL=clamp((-236-neck0.y)/B0.collar,cos(z.lean),0.996)
   z.lean=lSign*Math.acos(cosL)
   candHip=up(neck0,-B0.collar,z.lean)
  }else if(candHip.y>-148){
   const cosL=clamp((-148-neck0.y)/B0.collar,0.15,cos(z.lean))
   const newLean=lSign*Math.acos(cosL)
   r=r+0.30*(newLean-z.lean)
   z.tilt=r;z.lean=newLean
   jaw=pt(36*cos(r)-23*sin(r),36*sin(r)+23*cos(r))
   ear0=add(bite,-jaw.x,-jaw.y)
   neck0=up(ear0,-B0.neck,r)
   candHip=up(neck0,-B0.collar,z.lean)
  }
  const stance=solveBaselinePartnerStance(candHip,[candHip.x-(back?38:53),candHip.x+48])
  z.hip=stance.hip
  // Snap z spine to exact hip->neck->ear alignment (preserving mouth=jaw invariant!)
  z.neck=up(z.hip,B0.collar,z.lean)
  z.ear=up(z.neck,B0.neck,r)
  z.leg=stance.feet
  const finalJaw=add(z.ear,36*cos(r)-23*sin(r),36*sin(r)+23*cos(r))
  for(let i=0;i<2;i++){
   const sh=add(up(z.hip,B0.trunk,z.lean),(i?7:-7)*cos(z.lean),(i?7:-7)*sin(z.lean))
   const grip=back?add(target,i?11:45,i?42:29):upper?add(target,i?47:-14,i?14:-17):add(target,i?26:-24,i?6:-2)
   const hand=add(local(grip),-8*(1-f),3*effort)
   const zRes=clampElbowToFloor(sh,clampArmTarget(sh,hand,B0),B0,16,10)
   z.arm[i]={...z.arm[i],shoulder:sh,elbow:zRes.elbow,wrist:zRes.wrist}
  }
  m.contact={target,mouth:local(finalJaw)}
  m.partner=z
  return m
 }

 // rushFront / feedFront / rushBack / feedBack: keep zombie lunge & kneeling feet anchored on y=0,
 // align victim chest smoothly to zombie bite point at impact while preserving exact rush->feed join!
 if(m0.contact&&m0.fall!==undefined){
  const back=!m.supine,feed=!!actions[id].loop
  const dip=m0.contact.dip
  // Measure victim chest center vs baseline at fall=1 cleanly via collar midpoint
  const endChest=(m0.fall>=1&&m.supine===m0.supine)
   ?lerpPoint(m.hip,m.neck,0.58)
   :null
  // Always shift victim & update target continuously as pure function of m.fall!
  const fallId=back?'faceDown':'faceUp'
  const baseFull=sampleBase(fallId,1)
  const baseSpine=lerpPoint(baseFull.hip,baseFull.neck,0.58)
  const endBaseChest=back?pt(402,-94):pt(-238,-71)
  const surfScale=clamp(P.torsoWidth,0.78,1.15)
  const surfOff=pt(endBaseChest.x-baseSpine.x,(endBaseChest.y-baseSpine.y)*surfScale)
  const victimChest=lerpPoint(m.hip,m.neck,0.58)
  // Compute horizontal alignment shift at fall=1 so short victims (R04) fall right under the zombie mouth
  const fullP=sampleProfile(fallId,1,P,{})
  const fullSpine=lerpPoint(fullP.hip,fullP.neck,0.58)
  const fullSurface=add(fullSpine,surfOff.x,surfOff.y)
  const alignDx=m.fall*(endBaseChest.x-fullSurface.x)
  // Apply pure-translation alignDx to every victim joint (preserves bone lengths and floor y=0!)
  if(Math.abs(alignDx)>1e-4){
   m.hip=add(m.hip,alignDx,0);m.neck=add(m.neck,alignDx,0);m.ear=add(m.ear,alignDx,0)
   for(const l of m.leg){l.hip=add(l.hip,alignDx,0);l.knee=add(l.knee,alignDx,0);l.ankle=add(l.ankle,alignDx,0);l.toe=add(l.toe,alignDx,0);l.heel=add(l.heel,alignDx,0)}
   for(const a of m.arm){a.shoulder=add(a.shoulder,alignDx,0);a.elbow=add(a.elbow,alignDx,0);a.wrist=add(a.wrist,alignDx,0)}
  }
  const actualEndChest=add(fullSurface,endBaseChest.x-fullSurface.x,0)
  // Adjust zombie upper-body lunge/feeding mouth y slightly to kiss thinner/child chest cleanly
  const dyTarget=clamp(actualEndChest.y-endBaseChest.y,-18,28)*step(0.65,1,m.fall)
  if(Math.abs(dyTarget)>1e-3){
   let candHip=pt(z.hip.x,min(-24,z.hip.y+dyTarget*0.65))
   const validHip=ch=>z.leg.every(l=>{const d=hypot(ch.x-l.ankle.x,ch.y-l.ankle.y);return d<=B0.thigh+B0.shin-0.4&&d>=Math.abs(B0.thigh-B0.shin)+1&&joint(ch,l.ankle,B0.thigh,B0.shin,-1).y<=-19.05})
   if(!validHip(candHip)){
    // Back off downward hip drop if partner trailing knee nears floor; lean torso slightly instead
    let lo=0,hi=1
    for(let k=0;k<8;k++){
     const mid=(lo+hi)/2,testH=pt(z.hip.x,min(-24,z.hip.y+dyTarget*0.65*mid))
     if(validHip(testH))lo=mid;else hi=mid
    }
    candHip=pt(z.hip.x,min(-24,z.hip.y+dyTarget*0.65*lo))
   }
   if(validHip(candHip))z.hip=candHip
   z.lean=z.lean+dyTarget*0.004
   z.tilt=z.tilt+dyTarget*0.004
   z.neck=up(z.hip,B0.collar,z.lean)
   z.ear=up(z.neck,B0.neck,z.tilt)
   z.leg=z.leg.map(l=>({hip:z.hip,knee:joint(z.hip,l.ankle,B0.thigh,B0.shin,-1),ankle:l.ankle,angle:l.angle,toe:l.toe,heel:l.heel}))
   for(let i=0;i<2;i++){
    const sh=add(up(z.hip,B0.trunk,z.lean),(i?7:-7)*cos(z.lean),(i?7:-7)*sin(z.lean))
    const zRes=clampElbowToFloor(sh,clampArmTarget(sh,z.arm[i].wrist,B0),B0,16,10)
    z.arm[i]={...z.arm[i],shoulder:sh,elbow:zRes.elbow,wrist:zRes.wrist}
   }
  }
  // Ensure zombie grab wrist keeps distance < 47 from victim's shoulder during 0 < fall < 0.7 lunge!
  if(m.fall>0&&m.fall<0.7){
   const shWorld=m.arm[0].shoulder
   const zWrWorld=world(z.arm[0].wrist)
   const dGrab=hypot(zWrWorld.x-shWorld.x,zWrWorld.y-shWorld.y)
   if(dGrab>=45){
    const pull=(dGrab-42)/dGrab
    const nwWorld=add(zWrWorld,(shWorld.x-zWrWorld.x)*pull,(shWorld.y-zWrWorld.y)*pull)
    const sh0=z.arm[0].shoulder
    const zRes=clampElbowToFloor(sh0,clampArmTarget(sh0,local(nwWorld),B0),B0,16,10)
    z.arm[0]={...z.arm[0],elbow:zRes.elbow,wrist:zRes.wrist}
   }
  }
  const r=z.tilt
  const mouthLocal=pt(36*cos(r)-23*sin(r),36*sin(r)+23*cos(r))
  const finalMouth=pt(sign*(z.ear.x+mouthLocal.x),z.ear.y+mouthLocal.y)
  const finalTarget=pt(actualEndChest.x,actualEndChest.y)
  // On feed/deep lunge, ensure z tilt bends mouth to kiss finalTarget cleanly when dip > 0.95
  if(dip>0.95){
   const mx=finalMouth.x,my=finalMouth.y,tx=finalTarget.x,ty=finalTarget.y
   if(hypot(mx-tx,my-ty)>=4.5){
    const dx=tx-mx,dy=ty-my
    const candHip=pt(z.hip.x+sign*dx,min(-24,z.hip.y+dy))
    if(z.leg.every(l=>{const d=hypot(candHip.x-l.ankle.x,candHip.y-l.ankle.y);return d<=B0.thigh+B0.shin-0.4&&d>=Math.abs(B0.thigh-B0.shin)+1&&joint(candHip,l.ankle,B0.thigh,B0.shin,-1).y<=-19.05})){
     z.hip=candHip
     z.neck=up(z.hip,B0.collar,z.lean);z.ear=up(z.neck,B0.neck,z.tilt)
     z.leg=z.leg.map(l=>({hip:z.hip,knee:joint(z.hip,l.ankle,B0.thigh,B0.shin,-1),ankle:l.ankle,angle:l.angle,toe:l.toe,heel:l.heel}))
     for(let i=0;i<2;i++){
      const sh=add(up(z.hip,B0.trunk,z.lean),(i?7:-7)*cos(z.lean),(i?7:-7)*sin(z.lean))
      const zRes=clampElbowToFloor(sh,clampArmTarget(sh,pt(z.arm[i].wrist.x,min(-12,z.arm[i].wrist.y)),B0),B0,16,10)
      z.arm[i]={...z.arm[i],shoulder:sh,elbow:zRes.elbow,wrist:zRes.wrist}
     }
    }
   }
  }
  const mouthAfter=pt(sign*(z.ear.x+36*cos(z.tilt)-23*sin(z.tilt)),z.ear.y+36*sin(z.tilt)+23*cos(z.tilt))
  const targetAfter=dip>0.95&&hypot(mouthAfter.x-finalTarget.x,mouthAfter.y-finalTarget.y)<4.5?finalTarget:add(mouthAfter,(finalTarget.x-mouthAfter.x)*(1-step(0.85,1,dip)),(finalTarget.y-mouthAfter.y)*(1-step(0.85,1,dip)))
  m.contact={target:targetAfter,mouth:mouthAfter,dip}
  m.partner=z
  return m
 }

 m.partner=z
 return m
}

function roundTo(n,stepVal){return Math.round(n/stepVal)*stepVal}

function sampleProfile(id,u,P,options){
 if(isLocomotion(id))return sampleLocomotion(id,u,P,options,true)
 if(isExtraMotion(id))return sampleExtraMotion(id,u,P,options,true)
 const m0=sampleBase(id,u,options)
 if(m0.partner)return retargetPaired(m0,P,id,u,options)
 return retargetActor(m0,P,id,u,options)
}
