// 24 fps scene samplers. Coordinates are in the actor's local space until place().
;(function(root,factory){
 if(typeof module==='object'&&module.exports)module.exports=factory(require('./output/f3-rig.js'),require('./output/f3-wardrobe.js'),require('./p6_scenes.json'))
 else root.P6=factory(F3Rig,F3Wardrobe,SCENES)
})(globalThis,(R,W,scenes)=>{
 const {cos,sin,PI,hypot,min,max}=Math
 const sat=x=>max(0,min(1,x)),phase=(t,a,b)=>sat((t-a)/(b-a))
 function ease(t,a,b){const u=phase(t,a,b);return u*u*(3-2*u)}
 const mix=(a,b,w)=>a+(b-a)*w,pt=(x,y)=>({x,y})
 const vec=(a,b,w)=>pt(mix(a.x,b.x,w),mix(a.y,b.y,w))
 const shift=(a,x,y)=>pt(a.x+x,a.y+y)
 // Analytic two-bone IK with the elbow behind and the knee ahead of the joint.
 function chain(a,b,l,r,side){
  const dx=b.x-a.x,dy=b.y-a.y,d=hypot(dx,dy)||1
  const h=max(Math.abs(l-r)+.001,min(d,l+r-.001)),k=(h*h+l*l-r*r)/(2*h)
  const z=side*Math.sqrt(max(0,l*l-k*k))
  return [shift(a,(dx*k+dy*z)/d,(dy*k-dx*z)/d),shift(a,dx*h/d,dy*h/d)]
 }
 function reach(m,i,q,w=1,angle){
  const a=m.arm[i],b=m.bones
  ;[a.elbow,a.wrist]=chain(a.shoulder,vec(a.wrist,q,w),b.upper,b.fore,-1)
  if(angle!==undefined)a.hand=mix(a.hand,angle,w)
 }
 function poseMix(a,b,w){
  if(w===0)return a
  if(w===1)return b
  const m={...a},L=m.bones
  for(const k of ['hip','ear','neck'])m[k]=vec(a[k],b[k],w)
  for(const k of ['lean','tilt'])m[k]=mix(a[k],b[k],w)
  m.arm=a.arm.map((v,i)=>{
   const z=b.arm[i],shoulder=vec(v.shoulder,z.shoulder,w)
   const [elbow,wrist]=chain(shoulder,vec(v.wrist,z.wrist,w),L.upper,L.fore,-1)
   return {...v,shoulder,elbow,wrist,hand:mix(v.hand,z.hand,w)}
  })
  m.leg=a.leg.map((v,i)=>{
   const z=b.leg[i],ankle=vec(v.ankle,z.ankle,w)
   return {...v,hip:m.hip,knee:chain(m.hip,ankle,L.thigh,L.shin,1)[0],ankle,
    angle:mix(v.angle,z.angle,w),toe:vec(v.toe,z.toe,w),heel:vec(v.heel,z.heel,w)}
  })
  return m
 }
 // Transfer weight over a fixed rear toe before advancing the lead shoe.
 function stepOut(from,to,w){
  const m=poseMix(from,to,w)
  const travel=from.leg[1].toe.x-to.leg[1].toe.x
  if(w>0&&w<1){
   lift(m,0,22*sin(PI*w))
   m.props={}
  }
  return {m,dx:travel}
 }
 function lift(m,i,h){
  const l=m.leg[i]
  for(const k of ['ankle','heel','toe'])l[k]=shift(l[k],0,-h)
  l.knee=chain(m.hip,l.ankle,m.bones.thigh,m.bones.shin,1)[0]
 }
 function sink(m,dy){
  for(const k of ['hip','ear','neck'])m[k]=shift(m[k],0,dy)
  for(const a of m.arm)for(const k of ['shoulder','elbow','wrist'])a[k]=shift(a[k],0,dy)
  for(const l of m.leg){
   l.hip=m.hip
   l.knee=chain(m.hip,l.ankle,m.bones.thigh,m.bones.shin,1)[0]
  }
 }
 function place(a,m,emotion,dx=0,sign=1){
  return {...a,m,emotion:a.actor.zombie?'infected':emotion,x:a.x+dx*a.scale*(a.dir||1),dir:(a.dir||1)*sign}
 }
 function world(a,q){return pt(a.x+a.dir*q.x*a.scale,a.y+q.y*a.scale)}
 function contact(a,i=0){
  const v=a.m.arm[i].wrist
  return world(a,pt(v.x*(a.m.turnYaw??a.m.face??1),v.y))
 }
 function stair(a,id,u,stairs){return R.sample(id,u,{...a.actor.options,stairs})}
 // Enter from the moving last stride, before stairDown gathers both feet.
 // Distances are relative to the last planted toe in a 246-unit leg rig.
 function stumble(m,t,cue){
  const {start,scuff,brace,release,rise}=cue
  const B=m.bones,F=m.profileSpec.foot,k=(B.thigh+B.shin)/246
  const support=m.leg[0].toe.y>m.leg[1].toe.y?0:1
  const pivot=m.leg[support].toe.x
  const local=(x,y)=>pt(pivot+x*k,y*k)
  const enter=phase(t,start,scuff),fall=phase(t,scuff,brace)
  const compress=ease(t,brace,brace+.13),settle=ease(t,brace+.13,brace+.42)
  const push=ease(t,release,rise),stand=ease(t,rise,rise+.98)
  const breath=ease(t,rise+.85,rise+1.16)*sin((t-rise-.87)*5)
  const hipX=5+57*fall+7*compress-12*settle-24*push+6*stand
  const hipY=-232+91*fall**2+6*compress-14*settle-7*push-76*stand+4*breath
  const lean=.41+1.10*fall+.14*compress-.12*settle-.97*push-.31*stand+.044*breath
  const armStart=m.arm.map(l=>l.wrist)
  // Keep forward speed at the scuff. Only the toe stops, then the pelvis overtakes it.
  m.hip=vec(m.hip,local(hipX,hipY),enter)
  m.lean=mix(m.lean,lean,enter)
  m.tilt=mix(m.tilt,.26+.48*fall+.45*compress-.64*settle-.56*push+.18*stand+.05*breath,enter)
  m.neck=shift(m.hip,B.collar*sin(m.lean),-B.collar*cos(m.lean))
  m.ear=shift(m.neck,B.neck*sin(m.tilt),-B.neck*cos(m.tilt))
  m.leg.forEach((l,i)=>{
   const rear=i===support
   const roll=ease(t,start+.08,brace)-ease(t,rise,rise+.68)
   const toe=rear?pt(pivot,0):vec(l.toe,local(166,0),ease(t,start,scuff))
   const angle=rear?1.13*roll:mix(l.angle,.58,enter)*(1-ease(t,scuff,scuff+.16))
   const ankle=shift(toe,-F.toe*cos(angle)+F.height*sin(angle),-F.toe*sin(angle)-F.height*cos(angle))
   const heel=shift(toe,-(F.heel+F.toe)*cos(angle),-(F.heel+F.toe)*sin(angle))
   m.leg[i]={hip:m.hip,ankle,toe,heel,angle,knee:chain(m.hip,ankle,B.thigh,B.shin,1)[0]}
  })
  const base=shift(m.hip,B.trunk*sin(m.lean),-B.trunk*cos(m.lean))
  m.arm.forEach((v,i)=>{
   const off=(i?1:-1)*m.profileSpec.shoulderOffset
   v.shoulder=shift(base,off*cos(m.lean),off*sin(m.lean))
   const protect=ease(t,scuff-.04,brace+.03*i)
   const free=ease(t,release-.12*i,release+.49-.12*i)
   const swing=shift(v.shoulder,(i?136:69)*k,(i?23:100)*k)
   const target=local(i?276:230,-13)
   const recover=shift(v.shoulder,(i?45:8)*k,(135+9*stand)*k)
   const wrist=vec(vec(armStart[i],swing,enter),target,protect)
   reach(m,i,vec(wrist,recover,free),1,mix(mix(v.hand,-1.55,protect),-.18,free))
  })
  return {support,pivot,brace:local(230,-13)}
 }
 function build(id,{pair,stairs='standard'}={}){
  const spec=scenes[id],{duration}=spec
  const actors=spec.actors.map((a,i)=>{
   const key=i===0&&pair?pair:a.pair,actor=W.bind(...key.split('/'))
   if(actor.zombie!==a.pair.includes('/Z'))throw Error('Invalid actor domain')
   return {...a,pair:key,actor,pose:actor.sample,seq:a.timeline&&R.sequence({duration,timeline:a.timeline},actor.options)}
  })
  const [a,b,z]=actors
  const steps=spec.stairs||R.stairPresets[stairs]
  if(!steps)throw Error('Unknown stairs')

  function platform(t){
   const [start,walk,end,stop]=z.emerge
   const u=phase(t,walk,end),m=z.pose('zWalkLurch',u)
   const entry=poseMix(z.pose('zIdleHunch',(t/2.1)%1),m,ease(t,start,walk))
   const zombie=poseMix(entry,z.pose('zIdleStop',phase(t,end,8)),ease(t,end,stop))
   const human=[a,b].map(o=>{
    const f=o.seq.sample(t)
    // Keep a readable three-quarter silhouette at the pivot. Compensate
    // the projected joints so world-space toe and phone anchors stay fixed.
    if(f.m.face!==undefined){
     const face=f.m.face,width=.44+.56*Math.abs(face)
     const projectedWidth=width+.32*(1-Math.abs(face))**2
     f.m.face=(face<0?-1:1)*(projectedWidth-.44)/.56
     f.m.projection=Math.abs(face)/projectedWidth
     f.m.turnYaw=face
    }
    if(o===b){
     const w=ease(t,3.55,4.51),sh=f.m.arm[0].shoulder
     reach(f.m,0,shift(sh,24+22*sin(10*t)*ease(t,7,7.4),138),w,1.2)
    }
    return place(o,f.m,f.m.expression==='neutral'?'worry':f.m.expression,f.root,f.sign)
   })
   return {cast:[place(z,zombie,null,m.groundOffset),...human],phone:contact(human[1])}
  }
  function glass(t){
   const m=a.pose('idleBreath',(t/2)%1),L=m.bones.upper+m.bones.fore
   const dt=t-spec.hits.reduce((x,v)=>Math.abs(t-v)<Math.abs(t-x)?v:x)
   const hit=ease(dt,-.21,0)*(1-ease(dt,.046,.21))
   const hold=ease(t,2.25,2.55)*(1-ease(t,4.1,4.58)),w=max(hit,hold)
   const shake=ease(t,2.38,2.65)*(1-ease(t,3.75,4.1))
   m.tilt+=.19*sin(13*t)*shake-.08*hit
   m.look=1-.75*shake*(.5+.5*sin(t*13))
   const target=pt(.84*L,-m.bones.thigh-m.bones.shin-m.bones.collar-19)
   reach(m,0,vec(shift(target,-.48*L,35),target,w),ease(t,.22,.85),-2.85)
   reach(m,1,shift(target,-25,59),ease(t,.46,1.2),-2.63)
   const p=place(a,m,t<.63?'worry':hold>.5?'fear':'shock')
   return {cast:[p],glass:world(p,target),hit:phase(dt,0,.25),dt}
  }
  function radio(t){
   const {drop,land,take,offer,lunge,bite,release}=spec.radio
   const floor=pt(80,-32),strike=ease(t,lunge,bite)
   const pull=ease(t,release,release+.44)
   const flinch=ease(t,bite+.04,bite+.24)
   const shock=flinch*(1-.45*ease(t,bite+.26,bite+.69))+.055*pull*sin((t-release)*11)
   function uncle(time){
    const u=phase(time,take-1.2,take+1.2),m=a.pose('pickupLow',u)
    const bend=sin(PI*u)**4
    sink(m,max(0,-m.arm[0].shoulder.y+floor.y-m.bones.upper-m.bones.fore+4)*bend)
    reach(m,0,floor,ease(time,take-.48,take)*(1-ease(time,take,take+.46)),1.36)
    const give=ease(time,take+.28,offer+.17),L=m.bones.upper+m.bones.fore
    const recoil=.13*shock+.17*pull
    const lower=ease(time,lunge+.1,bite)
    // Drop the offered wrist into the bite, recoil through the spine first.
    m.lean-=recoil
    m.tilt+=.13*lower-.47*shock+.11*pull
    const shoulder=m.arm[0].shoulder
    const offered=shift(shoulder,.91*L,-5+8*sin(time*4))
    const target=vec(offered,shift(shoulder,.88*L,.31*L),lower)
    sink(m,12*shock+10*pull)
    for(const v of [m.neck,m.ear,...m.arm.map(l=>l.shoulder)])v.x-=recoil*(m.hip.y-v.y)
    const retreat=shift(m.arm[0].shoulder,.43*L,.27*L)
    reach(m,0,vec(target,retreat,pull),give,-.88-1.02*pull)
    const protect=shift(vec(m.arm[0].elbow,m.arm[0].wrist,.78),5,15)
    reach(m,1,vec(shift(m.arm[1].shoulder,L*.42,L*.44),protect,pull),flinch,-1.23-.78*pull)
    return place(a,m,time<take?'worry':time<bite-.04?'strain':time<7.37?'shock':'fear')
   }
   const p=uncle(t),arm=p.m.arm[0]
   const forearm=world(p,vec(arm.elbow,arm.wrist,.57))
   const guard=poseMix(b.pose('zIdleHunch',(t/2.65)%1),b.pose('zBiteLunge',.51*strike-.22*pull),ease(t,lunge-.38,lunge+.1))
   // Z05 jaw landmark measured from its portrait ear in unrotated rig space.
   guard.tilt-=.52*strike
   guard.ear=shift(guard.neck,guard.bones.neck*sin(guard.tilt),-guard.bones.neck*cos(guard.tilt))
   const jaw=()=>shift(guard.ear,24*cos(guard.tilt)-21*sin(guard.tilt),24*sin(guard.tilt)+21*cos(guard.tilt))
   const before=world(b,jaw()),lock=strike*(1-pull)
   const stride=(before.x-forearm.x)*lock/b.scale+pull*(10-42*(1-pull))
   const dy=(forearm.y-before.y)*lock/b.scale
   sink(guard,dy)
   lift(guard,1,15*sin(PI*ease(t,lunge-.38,lunge+.1)))
   lift(guard,0,29*sin(PI*strike)+12*sin(PI*pull))
   // The rear toe stays down through push-off, then follows the lead foot.
   const follow=ease(t,bite,bite+.32)
   const trail=guard.leg[1]
   for(const key of ['toe','ankle','heel'])trail[key]=shift(trail[key],-stride*(1-follow),0)
   lift(guard,1,20*sin(PI*follow)+10*sin(PI*pull))
   reach(guard,0,shift(guard.arm[0].shoulder,93,64),pull,-1.8)
   const q=place(b,guard,null,stride)
   const belt=n=>world(q,shift(n.hip,39,0))
   const v=phase(t,drop,land),dest=world(p,floor)
   const source=belt(b.pose('zIdleHunch',drop/2.65))
   const owner=t<drop?'belt':t<land?'air':t<take?'floor':t<bite?'hand':t<bite+.45?'fall':'ground'
   let pos=owner==='belt'?belt(guard):owner==='hand'?contact(p):pt(mix(source.x,dest.x,v),mix(source.y,dest.y,v*v))
   const toss=phase(t,bite,bite+.45)
   if(t>=bite){
    const start=contact(uncle(bite))
    pos=shift(start,95*toss,(dest.y-start.y)*toss*toss)
   }
   const focus=world(p,p.m.ear)
   return {cast:[q,p],focus,forearm,mouth:world(q,jaw()),
    radio:{...pos,owner,angle:.18*(1-v)+v*PI*2-.23*ease(t,take+.28,offer+.17)+toss*PI*1.55},floor:dest}
  }
  function stairsShot(t){
   const {tread,steps:n}=steps
   const span=(n-1)*tread
   const up=stair(b,'stairUp',phase(t,1.21,6.2),steps)
   const listen=ease(t,6.2,6.62)*(1-ease(t,7.54,7.98))
   up.look=1-2*listen
   up.tilt+=.18*listen
   const back=place(b,up,t<2.72?'worry':'shock',-span)
   const u=phase(min(t,spec.landing.start),1.52,3.7),down=stair(a,'stairDown',u,steps)
   // Forward pitching torso and bent, counter-swinging arms during the fast descent.
   const ready=ease(t,.06,.76)*(1-ease(t,1.03,1.52))
   const power=sin(PI*u),pitch=.18*power+.085*ready
   down.tilt+=.22*ready
   sink(down,12*ready)
   down.lean+=pitch
   down.neck=shift(down.hip,down.bones.collar*sin(down.lean),-down.bones.collar*cos(down.lean))
   down.ear=shift(down.neck,down.bones.neck*sin(down.tilt),-down.bones.neck*cos(down.tilt))
   down.arm.forEach((v,i)=>{
    v.shoulder=shift(v.shoulder,pitch*(down.hip.y-v.shoulder.y),pitch*30)
    const w=sin(PI*(u*(n+1)+i))
    reach(down,i,shift(v.shoulder,60+75*w,62-53*w),power)
   })
   const cue=spec.landing
   const fall=t>=cue.start?stumble(down,t,cue):null
   const emotion=t<1?'worry':t<cue.scuff?'fear':t<cue.brace+.12?'shock':'strain'
   const front=place(a,down,emotion)
   return {cast:[back,front],steps,origin:a,fall}
  }
  function travel(t){
   if(id==='D1'){
    const m=a.pose('walkBrisk',t%1)
    return {cast:[place(a,m,'worry',t*60)],pan:t*(m.cycleTravel-60)*a.scale}
   }
   if(id==='D2'){
    const driver=b.pose('ride',t%1),passenger=a.pose('ride',t%1)
    const drift=t*42
    driver.props.bike.roll=t*10
    const grab=(b.x-a.x)/a.scale
    for(const i of [0,1])reach(passenger,i,pt(grab-24,-293+i*12),1,.2)
    const rider=place(b,driver,'worry',drift)
    rider.bike=true
    return {cast:[rider,place(a,passenger,'worry',drift)],pan:t*1040}
   }
   const u=phase(t,.33,2.35),m=stair(a,'stairDown',u,steps)
   const L=(steps.steps-1)*steps.tread,run=phase(t,2.59,4)
   const railX=m.hip.x+61,railY=-332-(L-railX)*steps.rise/steps.tread
   const grip=1-ease(t,1.84,2.35)
   reach(m,0,pt(railX,railY),grip,-1.4)
   m.tilt+=.2*(1-ease(t,2.1,2.62))
   const p=place(a,m,'worry')
   const rail=world(p,pt(railX,railY))
   if(t>=2.35){
    const walk=a.pose('walk',run),x=m.hip.x
    const w=ease(t,2.35,2.59),start=relative(m,x)
    const transfer=stepOut(start,a.pose('walk',0),w)
    p.m=w<1?transfer.m:walk
    p.x+=(x+transfer.dx*w+walk.groundOffset)*p.scale
   }
   return {cast:[p],steps,rail,grip,origin:a,pan:0}
  }
  const sample=({A:platform,B1:glass,B2:radio,C:stairsShot})[id]||travel
  return {duration,actors,sample:t=>sample(max(0,min(duration,t)))}
 }
 function relative(m,x){
  for(const k of ['neck','ear','hip'])m[k]=shift(m[k],-x,0)
  for(const l of m.leg)for(const k of ['hip','knee','ankle','toe','heel'])l[k]=shift(l[k],-x,0)
  for(const l of m.arm)for(const k of ['shoulder','elbow','wrist'])l[k]=shift(l[k],-x,0)
  return m
 }
 return {build,world,contact,scenes}
})
