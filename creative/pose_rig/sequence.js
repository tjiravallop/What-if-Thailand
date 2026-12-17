// P4. Local +X is forward. World travel stays separate from the camera.
// A cue owns its incoming transfer. Sampling is deterministic, including seeks.
function sequence(spec,options={}){
 if(!spec||typeof spec!=='object')throw Error('Expected a sequence')
 const opts={...options,profile:options.profile||'R01'}
 const P=resolveProfile(opts.profile,opts), B=P.bones,F=P.foot
 const k=(B.thigh+B.shin)/246, a=(B.upper+B.fore)/164
 const height=B.thigh+B.shin+F.height
 const at=(id,u)=>sample(id,u,opts)
 const duration=spec.duration
 const events=spec.timeline
 if(!Number.isFinite(duration)||duration<=0||!Array.isArray(events)||events[0]?.time!==0||!events[0].motion)throw Error('Start with a motion at 0')
 events.forEach((e,i)=>{
  if(!Number.isFinite(e.time)||e.time<0||e.time>=duration||i&&e.time<events[i-1].time)throw Error('Invalid cue time')
 })
 const oneOf=(v,values)=>{if(v!==undefined&&!values.includes(v))throw Error('Invalid cue '+v)}
 for(const e of events){
  for(const field of ['side','free','hand'])oneOf(e[field],[0,1])
  oneOf(e.look,['up','down','forward','back'])
  oneOf(e.emotion,['neutral','shock','fear','anger','worry','cry','smirk','happy','laugh','strain'])
  oneOf(e.item,['phone','bag','box','rail','door','umbrella','bottle','weapon','flashlight','none','drop','pass','put'])
  if(e.upper!==undefined&&e.upper!=='none'&&!Object.hasOwn(actions,e.upper))throw Error('Invalid upper')
  for(const field of ['advance','from','to','blend','torso'])if(e[field]!==undefined&&!Number.isFinite(e[field]))throw Error('Invalid '+field)
  for(const field of ['offset','anchor'])if(e[field]!==undefined&&(!Array.isArray(e[field])||e[field].length!==2||!e[field].every(Number.isFinite)))throw Error('Expected [x,y]')
 }
 if(!Number.isFinite(spec.inertia??1))throw Error('Invalid inertia')
 const motions=events.filter(e=>e.motion)
 // Stored as pelvis drop, torso pitch, leading/trailing foot, upper and lower arm angles.
 const poses={
  stop:[14,.04,32,-31,-.15,.31,.16,.49],
  startle:[37,-.16,49,-52,.7,2.55,1.04,2.32],
  retreat:[48,-.12,63,-74,.97,2.40,1.25,2.05],
  brace:[50,.27,45,-69,-.74,.44,.9,2.13],
  trip:[72,.76,66,-96,1.47,1.78,.87,1.5],
  catch:[99,.64,99,-79,1.06,1.63,-.62,-.22],
  balance:[51,.27,55,-50,.32,1.13,-.6,.35],
  kneel:[119,.35,90,-170,.6,1.15,.9,1.12],
  sit:[226,-.24,167,106,1.26,1.46,1.06,1.19]
 }
 const loose=(h,l,i,x,y)=>solveExtraArm(h,l,i,x,y,'loose',P,0,true)
 function key(name,u){
  if(!Object.hasOwn(poses,name)){
   const m=at(name,u)
   // Avoid premature ground contact on the recovering foot during flight.
   if(name==='run'||name==='walk'){
    const stance=name==='run'?.34:.58
    m.leg=m.leg.map((leg,i)=>{
     const phase=(u+i*.5)%1
     if(phase<=stance)return leg
     const minimum=12*k*sin(PI*(phase-stance)/(1-stance))
     if(elevated(leg)>=minimum)return leg
     const f=locFootAt(add(leg.ankle,0,elevated(leg)-minimum),leg.angle,F)
     return {hip:m.hip,knee:joint(m.hip,f.ankle,B.thigh,B.shin,-1),...f}
    })
   }
   return m
  }
  const [drop,r,x,y,ua,fa,ub,fb]=poses[name],lean=r+P.leanBias+.012*sin(PI*u)
  const feet=[locPlanted(x*k,0,F),locPlanted(y*k,name==='kneel'?1.2:0,F)]
  const {hip,legs}=finalizeLocomotionLegs(pt(0,-height+drop*k),feet,[true,true],[0,0],B,F,P.hipRadius)
  const m=at('idleBreath',u)
  return {...m,id:name,hip,leg:legs,lean,tilt:r*.46,arm:[loose(hip,lean,0,ua,fa),loose(hip,lean,1,ub,fb)]}
 }
 const bearing=l=>l.angle>=0?l.toe.x-F.toe:l.heel.x+F.heel
 const elevated=l=>max(0,-max(l.toe.y,l.heel.y))
 const arc=(x,y,w)=>x+atan2(sin(y-x),cos(y-x))*w
 const angle=(x,y)=>atan2(y.x-x.x,y.y-x.y)
 function armMix(h,l,i,A,D,w){
  const upper=arc(angle(A.shoulder,A.elbow),angle(D.shoulder,D.elbow),w)
  const fore=arc(angle(A.elbow,A.wrist),angle(D.elbow,D.wrist),w)
  return loose(h,l,i,upper,fore)
 }
 // Move the free foot first. Roll planted shoes around the heel or toe.
 function bridge(A,D,u,dx,first){
  const w=step(0,1,u),lean=mix(A.lean,D.lean,w)
  const feet=A.leg.map((L,i)=>{
   const E=D.leg[i],s=i===first?step(0,.5,u):step(.5,1,u)
   const x=bearing(L),y=dx+bearing(E)
   const foot=locPlanted(mix(x,y,s)-dx*w,mix(L.angle,E.angle,s),F)
   const lift=mix(elevated(L),elevated(E),s)+min(32*k,Math.abs(y-x)*.32)*sin(PI*s)
   return locFootAt(add(foot.ankle,0,-lift),foot.angle,F)
  })
  const base=pt(mix(A.hip.x,D.hip.x,w),mix(A.hip.y,D.hip.y,w)+7*k*sin(PI*u)**2)
  const {hip,legs}=finalizeLocomotionLegs(base,feet,[true,true],[0,0],B,F,P.hipRadius)
  return {...at('idleBreath',u),hip,lean,leg:legs,tilt:mix(A.tilt,D.tilt,w),
   arm:A.arm.map((v,i)=>armMix(hip,lean,i,v,D.arm[i],w))}
 }
 // Enter the sprint late in stance. A cycle starting at heel strike already
 // has the other heel up behind the body, which cannot be reached from rest.
 function launch(A,D,dx,travel,phase,rate,incoming){
  const walking=incoming>0
  const support=bearing(A.leg[0]),rear=bearing(A.leg[1])
  const distance=dx+bearing(D.leg[1])-rear
  const before=key('run',phase-.001)
  const swingRate=rate*(travel+(bearing(D.leg[1])-bearing(before.leg[1]))/.001)
  // Match exit velocity with a monotone curve. A walk carries momentum in.
  function advance(u,length,v0,v1){
   const start=min(v0,length*.8),power=max(1.1,(v1-start)/max(1,length-start))
   return start*u+(length-start)*u**power
  }
  return u=>{
   const move=advance(u,dx,incoming,rate*travel)
   const run=key('run',max(.15,phase-(dx-move)/travel))
   const settle=step(0,.22,u),push=step(.22,.95,u),drive=step(.02,.67,u)
   const lead=locPlanted(support-move,mix(A.leg[0].angle,run.leg[0].angle,settle),F)
   const release=walking?.14:.30
   const swing=clamp((u-release)/(1-release))
   const reach=advance(swing,distance,0,swingRate*(1-release))
   const roll=mix(A.leg[1].angle,.62,step(.06,release+.23,u))
   const pitch=mix(roll,run.leg[1].angle,step(.55,.98,u))
   const free=locPlanted(rear+reach-move,pitch,F)
   const lift=mix(elevated(A.leg[1]),elevated(run.leg[1]),step(0,.87,swing))
   const feet=[locFootAt(add(lead.ankle,0,-elevated(A.leg[0])*(1-settle)),lead.angle,F),
    locFootAt(add(free.ankle,0,-lift),pitch,F)]
   const dip=sin(PI*step(0,.88,u))**2
   const base=pt(mix(A.hip.x,run.hip.x,push),mix(A.hip.y,run.hip.y,push)+(walking?9:18)*k*dip)
   const {hip,legs}=finalizeLocomotionLegs(base,feet,[true,true],[0,0],B,F,P.hipRadius)
   const lean=mix(A.lean,run.lean,step(0,.74,u))+.11*dip
   // Load the opposite arm as the rear heel releases, then drive it back.
   const arm=A.arm.map((v,i)=>{
    const pump=(i?1:-1)*.25*sin(PI*step(.1,.78,u))**2
    const target=run.arm[i]
    const upper=arc(angle(v.shoulder,v.elbow),angle(target.shoulder,target.elbow)+pump,drive)
    const fore=arc(angle(v.elbow,v.wrist),angle(target.elbow,target.wrist)+pump,drive)
    return solveArmAngleP3(hip,lean,i,upper,fore,u>.53?'fist':'loose',P,u,'run',0,true)
   })
   return {move,m:{...run,hip,lean,leg:legs,arm,tilt:mix(A.tilt,run.tilt,drive)}}
  }
 }
 const clips=[]
 const wantsLaunch=e=>e?.motion==='run'&&(e.blend??.32)>0&&e.from===undefined&&
  e.to===undefined&&e.advance===undefined&&e.free===undefined
 let x=0,dir=1,prior=null,exitSpeed=0
 motions.forEach((e,i)=>{
  const start=e.time,end=motions[i+1]?.time??duration
  const span=end-start,blend=i?min(e.blend??.32,span):0
  const cycles=e.cycles??1,id=e.motion
  if(!(cycles>0&&Number.isFinite(cycles)&&blend>=0))throw Error('Invalid timing')
  if(!Object.hasOwn(poses,id)&&!Object.hasOwn(actions,id))throw Error('Unknown motion '+id)
  if((e.from!==undefined||e.to!==undefined)&&(cycles!==1||id==='turn'))throw Error('Use a complete cycle')
  const source=q=>key(id,mix(e.from??0,e.to??1,q))
  const walking=motions[i-1]?.motion==='walk'
  const autoStart=prior&&wantsLaunch(e)&&(walking||prior.leg.every(l=>elevated(l)<.01))&&
   bearing(prior.leg[0])>=bearing(prior.leg[1])&&bearing(prior.leg[0])>-80*k
  const entry=autoStart?.31:0
  const first=source(entry),last=source(1),travel=first.cycleTravel||0
  if(!Number.isFinite(blend)||blend>=span)throw Error('Leave time for the motion after its blend')
  if(cycles!==1&&(!Number.isInteger(cycles)||!actions[id]?.loop&& !travel))throw Error('Repeat loops only')
  const free=autoStart?1:e.free??(prior&&elevated(prior.leg[0])>1?0:1)
  const dx=prior?(e.advance!==undefined?e.advance*k:bearing(prior.leg[1-free])-bearing(first.leg[1-free])):0
  const origin=x,sign=dir,prev=prior
  const ramp=.12
  const rampIn=autoStart?0:ramp
  const rampOut=id==='walk'&&wantsLaunch(motions[i+1])?0:ramp
  const area=1-(rampIn+rampOut)/2
  const rate=(cycles-entry)/((span-blend)*area)
  const startRun=autoStart&&launch(prev,first,dx,travel,entry,blend*rate,blend*exitSpeed)
  exitSpeed=rampOut?0:travel*rate
  const sampleClip=t=>{
   if(prev&&t<start+blend){
    const f=clamp((t-start)/blend)
    if(startRun){
     const {m,move}=startRun(f)
     return {m,root:origin+sign*move,sign}
    }
    return {m:bridge(prev,first,f,dx,free),root:origin+sign*dx*step(0,1,f),sign}
   }
   const f=clamp((t-start-blend)/max(.00001,span-blend))
   // Integral of a trapezoidal speed curve, continuous through repeated cycles.
   const progress=(f<rampIn?f*f/(2*rampIn):f>1-rampOut?area-(1-f)**2/(2*rampOut):f-rampIn/2)/area
   const q=entry+progress*(cycles-entry),n=min(cycles-1,Math.floor(q)),m=source(q-n)
   // Keep the ball of the supporting shoe at the same world X while turning.
   const pivot=id==='turn'?(1-m.face)*first.leg[0].toe.x:0
   return {m,root:origin+sign*(dx+pivot+n*travel+(m.groundOffset||0)-(first.groundOffset||0)),sign}
  }
  clips.push({start,end,sampleClip,id})
  x=sampleClip(end).root
  if(id==='turn')dir*=-1
  prior=last
 })
 const track=key=>events.filter(e=>e[key]!==undefined)
 const looks=track('look'),faces=track('emotion'),items=track('item')
 const arms=[0,1].map(i=>track('upper').filter(e=>e.side===undefined||e.side===i))
 const current=(list,t)=>list.filter(e=>e.time<=t).at(-1)
 function weight(list,e,t){
  const next=list[list.indexOf(e)+1]
  return step(e.time,e.time+.22,t)*(next?1-step(next.time-.22,next.time,t):1)
 }
 function body(t){
  const clip=clips.find(v=>t<v.end)||clips.at(-1)
  const {m,root,sign}=clip.sampleClip(t)
  const look=current(looks,t),face=current(faces,t),tops=arms.map(events=>current(events,t))
  const layers=tops.map((cue,i)=>cue&&cue.upper!=='none'?{
   w:weight(arms[i],cue,t),src:atTime(cue.upper,t-cue.time,opts),torso:cue.torso??.5
  }:null)
  const chest=layers.find(v=>v?.torso)
  if(chest)m.lean=mix(m.lean,chest.src.lean,chest.w*chest.torso)
  if(layers.some(Boolean))m.arm=m.arm.map((v,i)=>{
   const layer=layers[i]
   return armMix(m.hip,m.lean,i,v,layer?.src.arm[i]??v,layer?.w??0)
  })
  const lookW=look?weight(looks,look,t):0
  if(look&&m.face===undefined){
   const yaw=look.look==='back'?-1:1
   m.look=mix(1,yaw,lookW)
   const pitch=({down:.38,up:-.24,back:-.12,forward:0})[look.look]??0
   if(look.look!=="forward")m.tilt=mix(m.tilt,pitch,lookW)
  }
  m.neck=up(m.hip,B.collar,m.lean)
  m.ear=up(m.neck,B.neck,m.tilt)
  const cue=face?.emotion||'neutral',prev=faces[faces.indexOf(face)-1]?.emotion||'neutral'
  const intensity=key=>({shock:1,fear:.78,worry:.33,strain:.48,anger:.26,cry:.63})[key]||0
  const w=face?step(face.time,face.time+.16,t):1
  m.shock=mix(intensity(prev),intensity(cue),w)
  m.closed=face&&w<1?sin(PI*w):m.closed
  m.faceTime=t
  // Project the turning silhouette around the planted ankle, with a narrow passing pose.
  if(m.face!==undefined){
   const f=m.face,width=.44+.56*Math.abs(f)
   const squeeze=Math.abs(f)/width
   m.pivotX=0
   m.projection=squeeze
  }
  m.expression=w<.5?prev:cue
  return {m,root,sign,motion:clip.id}
 }
 function hold(frame,e,t,w){
  const {m}=frame,i=e.hand??0
  const sh=locShoulder(m.hip,m.lean,i,P)
  const [x,y]=e.offset||({phone:[89,32],bag:[50,145],flashlight:[120,26],bottle:[95,55],umbrella:[82,44],rail:[70,-112],door:[128,48],box:[92,94],weapon:[140,-12]})[e.item]||[90,60]
  const target=e.anchor?pt((e.anchor[0]-frame.root)*frame.sign,e.anchor[1]):add(sh,x*a,y*a)
  const pose=solveExtraArmIK(m.hip,m.lean,i,target,'fist',P,0,true)
  m.arm[i]=w===1?pose:armMix(m.hip,m.lean,i,m.arm[i],pose,w)
  if(e.item==='box'){
   const far=solveExtraArmIK(m.hip,m.lean,1-i,add(target,42*a,-8*a),'fist',P,0,true)
   m.arm[1-i]=armMix(m.hip,m.lean,1-i,m.arm[1-i],far,w)
  }
  return m.arm[i].wrist
 }
 const releases=items.map((e,i)=>{
  const old=items[i-1]
  if(!['drop','pass','put'].includes(e.item))return null
  if(!old||['none','drop','pass','put'].includes(old.item))throw Error('Release requires a held prop')
  const frame=body(e.time),q=hold(frame,old,e.time,1)
  return {x:frame.root+frame.sign*(frame.m.face??1)*q.x,y:q.y,kind:old.item,sign:frame.sign}
 })
 function evaluate(t){
  if(!Number.isFinite(t))throw Error('Invalid time')
  t=clamp(t,0,duration)
  const frame=body(t),{m,root,sign}=frame,e=current(items,t)
  if(e&&e.item!=='none'){
   const dt=t-e.time,j=items.indexOf(e),released=releases[j]
   if(released){
    const depth=({phone:13,box:56,bag:47,flashlight:41,bottle:13,umbrella:103,weapon:39,door:47,rail:23})[released.kind]*B.fore/78
    const impact=sqrt(2*max(0,-released.y-depth)/(1650*k))
    const time=e.item==='drop'?min(dt,impact+.23):0
    const bounce=max(0,time-impact)
    frame.prop={kind:released.kind,x:released.x+released.sign*105*k*time,
     y:min(-depth,released.y+825*k*time*time)-k*16*sin(PI*bounce/.23),
     angle:released.sign*mix(-.21,PI/2,step(0,impact+.22,time)),held:false}
    if(e.item==='pass'&&dt>.09)delete frame.prop
    const w=1-step(0,.19,dt)
    if(w)hold(frame,items[j-1],t,w)
   }else if(e.item!=='drop'){
    const q=hold(frame,e,t,e.time===0?1:step(0,.22,dt))
    frame.prop={kind:e.item,x:root+sign*(m.face??1)*q.x,y:q.y,angle:-.21*sign,held:true,hand:e.hand??0}
   }
  }
  // Reach before the grip closes. The prop waits at the pickup point.
  if(e&&e.time>0&&frame.prop?.held&&t-e.time<.22){
   const pickup=body(e.time+.22),q=hold(pickup,e,e.time+.22,1)
   frame.prop={...frame.prop,held:false,x:pickup.root+pickup.sign*(pickup.m.face??1)*q.x,y:q.y}
  }
  const lag=body(max(0,t-.09)).m
  m.swing=clamp((m.lean-lag.lean)*.8+(m.hip.y-lag.hip.y)/150,-.34,.34)*(spec.inertia??1)
  if(frame.prop?.held&&frame.prop.kind==='bag')frame.prop.angle=sign*(.08+m.swing*1.6)
  if(frame.prop)frame.prop.direction=frame.prop.held?sign*Math.sign(m.face||1):(releases[items.indexOf(e)]?.sign??sign)
  return frame
 }
 return {duration,clips,sample:evaluate}
}
