// Master coordinates (two per P9 drawing unit). All cues support random seeks.
;(function(S){
 const {PI,sin,cos,hypot,max,min,atan2,sqrt}=Math,tau=2*PI
 const clamp=x=>min(1,max(0,x)),lerp=(x,y,t)=>x+(y-x)*t
 const seg=(x,a,b)=>clamp((x-a)/(b-a))
 function ease(x,a,b){const t=seg(x,a,b);return t*t*(3-2*t)}
 const pulse=(x,a,b,c,d)=>ease(x,a,b)*(1-ease(x,c,d))
 const pt=(x,y)=>({x,y}),move=(p,x,y)=>pt(p.x+x,p.y+y)
 const between=(a,b,k)=>pt(lerp(a.x,b.x,k),lerp(a.y,b.y,k))
 const actors=new Map()
 function bind(pair){
  if(!actors.has(pair))actors.set(pair,F3Wardrobe.bind(...pair.split('/')))
  return actors.get(pair)
 }
 function chain(root,end,a,b,bend){
  const rx=end.x-root.x,ry=end.y-root.y,r=hypot(rx,ry)||.001
  const d=max(Math.abs(a-b)+.01,min(a+b-.01,r)),k=(d*d+a*a-b*b)/(2*d)
  const h=bend*sqrt(max(0,a*a-k*k))
  return [move(root,(rx*k+ry*h)/r,(ry*k-rx*h)/r),move(root,rx*d/r,ry*d/r)]
 }
 function arm(m,i,target,k=1,bend=-1){
  if(k<=0)return
  const l=m.arm[i],b=m.bones
  ;[l.elbow,l.wrist]=chain(l.shoulder,between(l.wrist,target,k),b.upper,b.fore,bend)
  l.hand=atan2(l.wrist.y-l.elbow.y,l.wrist.x-l.elbow.x)-PI/2
 }
 function aim(m,i,x,y,k=1,bend=-1){
  const f=m.bones.upper/86
  arm(m,i,move(m.arm[i].shoulder,x*f,y*f),k,bend)
 }
 function leg(m,i,target,ang=0){
  const l=m.leg[i],b=m.bones,f=m.profileSpec.foot
  l.hip=m.hip
  ;[l.knee,l.ankle]=chain(m.hip,target,b.thigh,b.shin,1)
  l.angle=ang
  const sole=x=>move(l.ankle,x*cos(ang)-f.height*sin(ang),x*sin(ang)+f.height*cos(ang))
  l.toe=sole(f.toe);l.heel=sole(-f.heel)
 }
 function offset(m,x,y=0){
  for(const k of ['hip','neck','ear'])m[k]=move(m[k],x,y)
  for(const l of m.leg)for(const k of ['hip','knee','ankle','toe','heel'])l[k]=move(l[k],x,y)
  for(const a of m.arm)for(const k of ['shoulder','elbow','wrist'])a[k]=move(a[k],x,y)
  return m
 }
 function spine(m,hip,lean,tilt){
  const b=m.bones
  m.lean=lean;m.tilt=tilt;m.hip=hip
  m.neck=move(hip,b.collar*sin(lean),-b.collar*cos(lean))
  m.ear=move(m.neck,b.neck*sin(tilt),-b.neck*cos(tilt))
  for(let i=0;i<2;i++){
   const l=m.arm[i],s=i?7:-7
   const next=move(hip,b.trunk*sin(lean)+s*cos(lean),-b.trunk*cos(lean)+s*sin(lean))
   for(const key of ['elbow','wrist'])l[key]=move(l[key],next.x-l.shoulder.x,next.y-l.shoulder.y)
   l.shoulder=next
   leg(m,i,m.leg[i].ankle,m.leg[i].angle)
  }
  return m
 }
 function blend(a,b,k){
  if(k<=0)return a
  if(k>=1)return b
  const m={...a,arm:a.arm.map(l=>({...l})),leg:a.leg.map(l=>({...l}))}
  spine(m,between(a.hip,b.hip,k),lerp(a.lean,b.lean,k),lerp(a.tilt,b.tilt,k))
  for(let i=0;i<2;i++){
   arm(m,i,between(a.arm[i].wrist,b.arm[i].wrist,k))
   leg(m,i,between(a.leg[i].ankle,b.leg[i].ankle,k),lerp(a.leg[i].angle,b.leg[i].angle,k))
  }
  return m
 }
 function actor(pair){
  const rig=bind(pair)
  return {pair,rig,sample:(key,u=0)=>rig.sample(key,clamp(u)),m:null,face:rig.zombie?'infected':'worry',
   angle:0,look:0,x:0,y:0,lane:0,hands:[],targets:[],key:'idleBreath'}
 }
 // Curl from supine into sitting, or press up on both palms, then gather
 // the feet below the centre of mass before replaying the Master rise.
 function ground(m){
  const B=m.bones,f=m.profileSpec.foot
  for(let i=0;i<2;i++){
   const l=m.leg[i],ankle=l.ankle
   const y=min(ankle.y,-f.height*cos(l.angle)-max(f.toe*sin(l.angle),-f.heel*sin(l.angle)))
   leg(m,i,pt(ankle.x,y),l.angle)
   // Keep a minimum kneecap clearance while the shin folds under the thigh.
   const pad=-17*B.shin/122
   if(l.knee.y>pad){
    const kx=m.hip.x+sqrt(max(0,B.thigh**2-(pad-m.hip.y)**2))
    leg(m,i,pt(kx-sqrt(max(0,B.shin**2-(y-pad)**2)),y),l.angle)
   }
  }
  return m
 }
 function rise(a,u,back){
  const at=a.sample,ground=at(back?'faceUp':'faceDown',1)
  const size=ground.bones.thigh/124,base=ground.hip.x
  const tuck=offset(at('getUp',0),base)
  if(!back&&u<.55){
   // Pivot the thighs continuously from prone to crouched. Solving the
   // knee from the ankle alone can jump to the other IK branch here.
   const k=ease(u,.04,.55),m=blend(ground,tuck,k),B=m.bones,F=m.profileSpec.foot
   const phi=(pose,i)=>atan2(pose.leg[i].knee.y-pose.hip.y,pose.leg[i].knee.x-pose.hip.x)
   const angles=[0,1].map(i=>lerp(phi(ground,i),phi(tuck,i),k))
   const lift=min(m.hip.y,...angles.map(q=>-20*size-B.thigh*sin(q)))
   spine(m,pt(m.hip.x,lift),m.lean,m.tilt)
   for(let i=0;i<2;i++){
    const q=angles[i],l=m.leg[i],r=l.angle
    const y=-F.height*cos(r)-F.toe*sin(r)
    l.knee=move(m.hip,B.thigh*cos(q),B.thigh*sin(q))
    l.ankle=pt(l.knee.x-sqrt(max(0,B.shin**2-(y-l.knee.y)**2)),y)
    l.toe=move(l.ankle,F.toe*cos(r)-F.height*sin(r),-y)
    l.heel=move(l.toe,-(F.toe+F.heel)*cos(r),-(F.toe+F.heel)*sin(r))
    arm(m,i,between(ground.arm[i].wrist,tuck.arm[i].wrist,k))
   }
   return m
  }
  const mid=at('squat',1)
  spine(mid,pt(base,-(back?39:96)*size),back?-.21:1.16,back?-.03:.68)
  for(let i=0;i<2;i++){
   leg(mid,i,pt(base+(back?196-i*47:-169+i*44)*size,-(back?19:40)*size),back?-.48:1.15)
   arm(mid,i,pt(base+(back?-100+i*31:200-i*23)*size,-11*size))
  }
  if(u<.29)return blend(ground,mid,ease(u,.04,.29))
  if(u<.55)return blend(mid,tuck,ease(u,.29,.55))
  return offset(at('getUp',seg(u,.55,1)),base)
 }
 function solo(id,pair,u){
  const a=actor(pair),at=a.sample
  const idle=()=>at('idleBreath',u),loop=(key,n)=>{a.key=key;return at(key,(u*n)%1)}
  const t=tau*u,on=ease(u,.07,.35),hold=pulse(u,.07,.32,.76,1)
  let m
  if(id==='freeze'){
   const k=ease(u,.25,.46)
   m=blend(at('walk',min(.48,u*1.28)),idle(),k)
   a.pan=276*min(.38,u);m.tilt-=.14*k;a.face=k>.1?'shock':'worry'
   aim(m,0,60,88,k);aim(m,1,34,127,k)
  }else if(id==='flinch'||id==='retreat'){
   const retreat=id==='retreat',k=retreat?.8:pulse(u,.08,.22,.37,.94)
   m=retreat?loop('walkSlow',1.5):idle()
   if(retreat){m=at('walkSlow',1-((u*1.5)%1));a.pan=-u*1.5*m.cycleTravel}
   spine(m,move(m.hip,-k*10,16*k),-.22*k,.15*k)
   for(let i=0;i<2;i++)aim(m,i,retreat?115:62,retreat?-10:-42,k)
   a.face=(retreat||k>.28)?'fear':'worry'
   if(k>.4)a.hands=['open','open']
  }else if(id==='whip'){
   m=at('turn',ease(u,.08,.91))
   a.angle=180*ease(u,.18,.85)
   a.look=85*pulse(u,.04,.29,.34,.78)
   a.face=u>.16?'shock':'worry'
  }else if(id==='flee'||id==='glance'){
   m=loop(id==='flee'?'runPanic':'run',3)
   a.pan=3*u*m.cycleTravel;a.face='fear'
   if(id==='glance')a.look=108*pulse(u,.1,.36,.57,.86)
  }else if(id==='stop'){
   m=at('brake',min(1,u*1.19));a.face=u<.7?'shock':'strain'
  }else if(id==='riseFront'||id==='riseBack'){
   m=rise(a,u,id==='riseBack');a.face='strain'
  }else if(id==='cover'){
   const k=ease(u,.07,.45)
   m=blend(idle(),at('pistolCrouch',.5),k)
   spine(m,m.hip,m.lean+k*.66,m.tilt+.65*k)
   for(let i=0;i<2;i++)arm(m,i,move(m.ear,12,-9),k)
   ground(m)
   a.face='fear'
  }else if(id==='crawl'||id==='sneak'){
   m=loop(id==='crawl'?'bellyCrawl':'stealthWalk',2);a.pan=2*u*m.cycleTravel
   a.face='fear'
  }else if(id==='vault'){
   m=at('vaultOver',seg(u,.04,.93));a.face='strain'
  }else if(id==='sit'||id==='squat'){
   m=at(id==='sit'?'chair':'squat',seg(u,0,.84))
   a.face='happy'
  }else if(id==='pick'){
   const k=pulse(u,.15,.48,.57,.89)
   m=at('pickupLow',u)
   const size=m.bones.thigh/124
   spine(m,move(m.hip,0,20*k*size),m.lean+.41*k,m.tilt+.5*k)
   arm(m,0,pt(128*size,-13*size),k)
   if(u>.55)aim(m,0,91,59,ease(u,.56,.9))
   a.phone=u>=.5?'held':'ground'
  }else if(id==='scroll'||id==='call'){
   m=idle();const call=id==='call'
   const k=call?on:1
   aim(m,0,call?26:126,call?-35:23+4*sin(t*2),k)
   if(!call)aim(m,1,99+7*sin(t*4),-4+7*cos(t*4),1)
   m.tilt+=call?.1*sin(t):.35;a.phone='held';a.face=call?'smirk':'happy'
  }else if(id==='point'||id==='wave'){
   m=id==='wave'?at('waveCall',u):idle()
   if(id==='point')aim(m,0,160,-19,hold)
   else aim(m,0,47+40*sin(3*t),-110,hold)
   if(hold>.24)a.hands[0]=id==='point'?'point':'open'
   a.face=id==='point'?'shock':'happy'
  }else if(id==='talk'){
   m=idle()
   const g1=sin(t*2)*.5+.5,g2=sin(t*2+2.6)*.5+.5
   const sway=sin(t)
   spine(m,move(m.hip,4*sway,2*sin(t*2)),.03+.03*g1,.04+.08*sin(t*2+.5))
   a.talk={g1,g2}
   a.hands=['open','open'];a.face='happy'
  }else if(id==='shrug'){
   const k=pulse(u,.10,.30,.70,.92)
   m=idle()
   spine(m,move(m.hip,0,7*k),-.03*k,.16*k*(u<.5?1:.6))
   a.shrug=k
   a.hands=['open','open'];a.face=k>.2?'worry':'happy'
  }else if(id==='typeDesk'){
   m=at('chair',1)
   const size=m.bones.thigh/124
   const tap0=sin(t*8),tap1=cos(t*9.5)
   spine(m,move(m.hip,6*size,5*size),m.lean+.10,.22+.03*sin(t*2))
   a.typeTap=[tap0,tap1]
   a.hands=['open','open'];a.face='worry'
  }else if(id==='knock'){
   const env=pulse(u,.06,.20,.80,.95)
   const beat=sin(clamp((u-.22)/.56)*PI*6)
   const strike=beat>0?beat*beat:0
   m=idle()
   spine(m,move(m.hip,10*env,4*env),.09*env,.10*env)
   a.knockEnv=env;a.knockStrike=strike
   a.hands=['fist','open'];a.face='worry'
  }else if(id==='openDoor'){
   const reach=ease(u,.04,.28)
   const pull=ease(u,.28,.72)
   const step=ease(u,.64,.96)
   m=blend(idle(),at('walkSlow',step*.32),step*.42)
   spine(m,move(m.hip,10*reach-16*pull+22*step,4*reach),.10*reach-.06*pull+.09*step,.08*reach+.06*step)
   a.doorReach=reach;a.doorOpen=pull
   a.hands=[u>.24?'grip':'open','open'];a.face='worry'
  }else if(id==='flashlight'){
   const sweep=sin(t)
   const nod=cos(t*2)
   m=idle()
   spine(m,move(m.hip,8,12),.14+.03*nod,.08+.06*sweep)
   a.beam=sweep;a.beamNod=nod
   a.hands=['grip','open'];a.face='fear'
  }else if(id==='peekCorner'){
   const peek=pulse(u,.12,.40,.68,.92)
   m=idle()
   spine(m,move(m.hip,20*peek,18),.10+.28*peek,.12+.18*peek)
   a.peek=peek;a.look=22*peek
   a.hands=['open','open'];a.face=peek>.3?'fear':'worry'
  }else if(id==='barricade'){
   const heave=sin(t*2)*.5+.5
   m=at('pushForce',seg(u,.05,.95))
   const size=m.bones.thigh/124
   spine(m,move(m.hip,10*heave*size,8*size),max(.26,m.lean+.08*heave),.18)
   a.heave=heave
   a.hands=['open','open'];a.face='strain'
  }else if(id==='handsUp'){
   const k=ease(u,.06,.24)
   const trem=sin(u*PI*14)*k*2.5
   m=idle()
   spine(m,move(m.hip,-10*k,6*k),-.08*k,.04*k)
   a.handsUp=k;a.trem=trem
   a.hands=['open','open'];a.face=k>.15?'shock':'worry'
  }else if(id==='eatDrink'){
   const lift=pulse(u,.14,.38,.66,.88)
   m=idle()
   spine(m,move(m.hip,0,2),-.03*lift,-.30*lift)
   a.drink=lift
   a.hands=['grip','open'];a.face=lift>.35?'happy':'smirk'
  }else if(id==='sleepWake'){
   const wake=ease(u,.40,.60)
   const breath=sin(u*PI*4)*(1-wake)
   const lying=at('faceUp',1)
   const size=lying.bones.thigh/124
   const awake=at('faceUp',1)
   // Grounded startled sit-up ON the mat (hip stays low, torso jolts upright, legs stretch forward)
   spine(awake,pt(-58*size,-52*size),-.06,.12)
   for(let i=0;i<2;i++){
    leg(awake,i,pt((138-i*16)*size,-18*size),-0.18)
    aim(awake,i,i?48:96,i?56:28,1)
   }
   ground(awake)
   m=blend(lying,awake,wake)
   if(wake<.01)spine(m,move(m.hip,0,-4*breath*size),m.lean,m.tilt)
   ground(m)
   a.wake=wake
   a.hands=[wake>.3?'open':'fist','open'];a.face=wake>.25?'shock':'worry'
  }else if(a.rig.zombie){
   const [key,n]=({drag:['zWalkDrag',1.5],lurch:['zWalkLurch',2],twitch:['zIdleTwitch',1],alert:['zAlertTurn',1],chase:['zRunChase',3],bite:['zBiteLunge',1],zCrawl:['zCrawlDrag',1.5]})[id]
   m=n===1?at(key,u):loop(key,n)
   if(id==='alert'){a.angle=-100*ease(u,.28,.8);a.look=-60*pulse(u,.11,.3,.32,.78)}
   a.pan=(m.cycleTravel||0)*n*u
   a.hands=['claw','claw']
  }else if(['punch','kick','knee','guard','bat','dodge','elbow','spin'].includes(id)){
   const key={punch:'punchCombo',kick:'kick',knee:'knee',guard:'guard',bat:'batter',dodge:'duck',elbow:'martialStance',spin:'turn'}[id]
   m=at(key,seg(u,.04,.94));a.face='anger';a.hands=['fist','fist']
   if(id==='elbow'){
    const k=pulse(u,.21,.45,.57,.86)
    spine(m,move(m.hip,26*k,8*k),.16+.32*k,.14*k)
    aim(m,0,61-43*k,-28+56*k)
    const l=m.arm[0],theta=lerp(.84,-.28,k)
    l.elbow=move(l.shoulder,m.bones.upper*cos(theta),m.bones.upper*sin(theta))
    l.wrist=move(l.elbow,-m.bones.fore*sin(.19+k*.94),-m.bones.fore*cos(.19+k*.94))
    aim(m,1,60,-37)
    a.angle=34*pulse(u,.04,.18,.2,.48)-24*k
   }
   if(id==='spin'){a.angle=360*ease(u,.06,.92);a.look=60*sin(t)*hold;aim(m,0,82,45);aim(m,1,65,37)}
  }else if(id==='pant'){
   m=loop('pantExhaust',1.75);a.face='strain'
  }else if(['sob','laugh','head','shake','kneel'].includes(id)){
   a.face={sob:'cry',laugh:'laugh',head:'shock',shake:'fear',kneel:'strain'}[id]
   const trem=sin(13*t)+.4*cos(19*t)
   m=idle()
   if(id==='sob'){
    spine(m,move(m.hip,0,8+4*sin(5*t)),.19+.04*sin(5*t),.3)
    arm(m,0,move(m.ear,18,3+7*cos(3*t)),on)
    aim(m,1,65,100);a.hands[0]='fist'
   }else if(id==='laugh'){
    const k=sin(5*t)*.5+.5
    spine(m,move(m.hip,0,5+6*k),-.12+.24*k,-.19+.22*k)
    aim(m,0,33,87);aim(m,1,42,74)
   }else if(id==='head'){
    for(let i=0;i<2;i++)arm(m,i,move(m.ear,-8,-8),on)
    m.tilt+=on*(.2+.11*sin(2*t))
   }else if(id==='shake'){
    spine(m,move(m.hip,trem*2,20+trem*2),.13+.024*trem,-.08+.035*trem)
    for(let i=0;i<2;i++)aim(m,i,45,-8+5*trem)
    a.hands=['fist','fist']
   }else{
    const k=ease(u,.13,.58),fall=ease(u,.47,.84)
    const size=m.bones.thigh/124
    spine(m,pt(-20*k*size,lerp(m.hip.y,-131*size,k)),.06+.52*fall,.73*fall)
    for(let i=0;i<2;i++){
     const l=m.leg[i],b=m.bones
     leg(m,i,between(l.ankle,pt((-121+i*9)*size,-35*size),k),1.15*k)
     aim(m,i,38,150,fall)
    }
    ground(m)
   }
  }else throw Error('No solo action '+id)
  a.m=m
  return a
 }
 // A shared world target keeps fingers together across camera changes.
 // x = forward, lane = anatomical left. Counter-facing partners use -X.
 function lock(a,i,x,y,lane,k=1){
  const dir=a.angle===180?-1:1
  arm(a.m,i,pt((x-a.x)*dir,y-a.y),k)
  a.targets[i]={x,y,lane,k}
 }
 function duo(id,pair,u){
  const a=actor(pair),b=actor(id==='carry'?'13/13B':id==='push'?'26/26A':id==='grab'?'02/02A':'03/03A')
  const k=ease(u,.12,.39),r=ease(u,.38,.75),release=1-ease(u,.78,.97)
  a.face='strain';b.face='fear'
  if(id==='support'||id==='carry'){
   const carry=id==='carry',q=u*2%1
   a.m=a.sample('walkSlow',q)
   const bob=4*sin(4*PI*q)
   spine(a.m,move(a.m.hip,0,9),carry?.34:.17,.08)
   a.pan=u*2*a.m.cycleTravel
   if(carry){
    b.m=b.sample('ride',q);b.m.props={}
    b.x=-79;b.y=-100+bob
    spine(b.m,pt(0,-241),.47,.53)
    for(let i=0;i<2;i++){
     const s=i?1:-1
     leg(b.m,i,pt(1,-91+6*sin(4*PI*q)),.2)
     lock(b,i,81,-357+bob,51*s)
     lock(a,i,-5,-282+bob,s*64)
     a.hands[i]='grip'
    }
   }else{
    a.lane=-49;b.lane=49;b.x=-49
    b.m=b.sample('walkSlow',(q+.11)%1)
    spine(b.m,move(b.m.hip,0,18+4*cos(2*PI*q)),.29,.39)
    lock(b,0,32,-377+bob,-78)
    lock(a,1,-28,-313+bob,74)
    a.hands[1]='grip'
   }
   return [a,b]
  }
  b.angle=180;a.lane=-42;b.lane=42
  if(id==='push'){
   const hit=ease(u,.33,.52)
   a.m=a.sample('pushForce',seg(u,.05,.95))
   b.m=b.sample('hurtStagger',seg(u,.45,1))
   b.x=266+70*ease(u,.52,.83)
   a.x=-7
   const w=hit*(1-ease(u,.5,.63))
   for(let i=0;i<2;i++)lock(a,i,b.x-b.m.neck.x-32,b.m.neck.y+63,i?29:-29,w)
   a.hands=['open','open']
  }else if(id==='help'){
   const stand=ease(u,.22,.94)
   b.m=b.sample('getUp',stand)
   b.x=298-49*stand
   a.m=blend(a.sample('squat',.66),a.sample('idleBreath',1),stand)
   const x=lerp(115,122,stand),y=lerp(-197,-335,stand)
   lock(a,0,x,y,0,k*release)
   lock(b,0,x,y,0,k*release)
   a.hands[0]='grip';b.hands[0]='grip'
  }else if(id==='giveItem'){
   a.m=a.sample('idleBreath',u);b.m=b.sample('idleBreath',u)
   a.x=-38;b.x=298;a.lane=0;b.lane=0
   const offer=ease(u,.06,.34),hold=ease(u,.34,.58),finish=ease(u,.62,.92)
   const bx=u<.34?lerp(56,130,offer):u<.62?130:lerp(130,204,finish)
   const by=-312
   a.face='happy';b.face=u>.45?'happy':'worry'
   spine(a.m,move(a.m.hip,8*(offer-finish),2),.08*(offer-finish),.05)
   spine(b.m,move(b.m.hip,-8*(hold-finish),2),.08*(hold-finish),.05)
   const aGrip=u<.58?1:1-finish
   const bGrip=u<.28?0:u<.58?ease(u,.28,.52):1
   for(let i=0;i<2;i++){
    const z=i?26:-26
    lock(a,i,bx-22,by,z,aGrip)
    lock(b,i,bx+22,by,z,bGrip)
   }
   a.hands=u<.58?['grip','grip']:['open','open']
   b.hands=u>.42?['grip','grip']:['open','open']
   a.boxPos=[bx,by,0]
  }else{
   const grab=id==='grab'
   a.m=a.sample('idleBreath',u);b.m=b.sample('idleBreath',u)
   const tug=ease(u,.41,.63)-.23*ease(u,.64,.85)
   const distance=grab?182:293
   a.x=grab?0:-51*tug;b.x=distance-(grab?55:86)*tug
   spine(a.m,move(a.m.hip,0,11*k),.28*k-.42*tug,.02)
   spine(b.m,move(b.m.hip,0,12*r),.21*r,.1*r)
   const x=grab?b.x-b.m.neck.x-28:143-87*tug
   const y=grab?b.m.neck.y+46:-304-24*tug
   lock(a,0,x,y,-22,k*release)
   if(!grab)lock(b,0,x,y,-22,k*release)
   else aim(b.m,1,80,-6,r)
   a.hands[0]='grip';a.face=grab?'anger':'strain'
  }
  return [a,b]
 }
 function travel(id,pair,u){
  const a=actor(pair),bob=sin(u*tau*2)
  if(id==='ride'||id==='pillion'){
   const driver=id==='ride'?a:actor('07/07A')
   driver.m=driver.sample('ride',u)
   driver.pan=u*2130;driver.m.props.bike.roll=39*u
   driver.hands=['grip','grip']
   if(id==='ride')return [driver]
   a.m=a.sample('ride',u);a.m.props={};a.x=-133
   for(let i=0;i<2;i++){
    leg(a.m,i,pt(47,-91),.14)
    lock(a,i,10,-316+3*bob,i?53:-53)
    a.hands[i]='grip'
   }
   return [driver,a]
  }
  if(id==='board'||id==='exit'){
   a.m=a.sample(id==='board'?'stairUp':'stairDown',u)
  }else if(id==='rail'){
   a.m=a.sample('idleBreath',u)
   spine(a.m,move(a.m.hip,bob*6,6),.08*bob,-.06*bob)
   lock(a,0,112,-433,-50)
   a.hands[0]='grip';a.pan=u*1300
  }else{
   a.m=a.sample('chair',1);a.y=-66+2*bob
   a.m.props={}
   const wheel=.27*bob
   for(let i=0;i<2;i++){
    const s=i?1:-1
    lock(a,i,140,-316+43*s*sin(wheel),s*51*cos(wheel))
   }
   a.hands=['grip','grip'];a.wheel=wheel;a.pan=2200*u
  }
  return [a]
 }
 function escape(pair,u){
  // Cue ends are in seconds. Blend the outgoing planted pose into the
  // next action about the pelvis while carrying the camera along the run.
  const t=9*u
  const steps=[
   [1.1,'walk',0],[1.64,'freeze',0],[2.33,'retreat',0],[3.02,'whip',0],
   [4.06,'flee',180],[5.28,'glance',180],[6.43,'trip',180],[8.1,'riseFront',180],[9,'flee',180]
  ]
  const j=steps.findIndex(([end])=>end>=t)
  function cue(n,v){
   const [,id,dir]=steps[n]
   let a
   if(id==='walk'||id==='trip'){
    a=actor(pair);a.key=id==='walk'?'walk':'faceDown'
    a.m=a.sample(a.key,v);a.face=id==='walk'?'worry':'shock'
   }else a=solo(id,pair,id==='retreat'?v*2/3:id==='flee'?v*2/3:id==='glance'?v*2/3:v)
   if(n===7)offset(a.m,-a.sample('faceDown',1).hip.x*ease(v,.1,.96))
   a.angle+=dir
   return a
  }
  const start=j?steps[j-1][0]:0
  const v=seg(t,start,steps[j][0]),a=cue(j,v)
  if(j&&j!==7&&t<start+.15){
   const last=cue(j-1,1),w=ease(t,start,start+.15)
   a.m=blend(last.m,a.m,w);a.look=lerp(last.look,a.look,w)
   a.angle=lerp(last.angle,a.angle,w)
  }
  // Ease the camera back to the planted recovery root before the last sprint.
  a.pan=276*seg(t,0,1.1)+92*seg(t,1.1,1.64)-196*seg(t,1.64,2.33)
    -a.sample('faceDown',1).hip.x*ease(t,6.597,8.033)
    -1272*seg(t,3.02,4.06)-1152*seg(t,4.06,5.28)-1272*seg(t,8.1,9)
  return a
 }
 function masterCast(key,pair,u,pair2){
  const a=actor(pair)
  a.key=key
  const m=a.m=a.sample(key,u)
  a.pan=(m.cycleTravel||0)*u
  if(a.rig.zombie){a.face='infected';a.hands=['claw','claw']}
  if(m.face!=null){
   const degrees=x=>Math.acos(Math.max(-1,Math.min(1,x)))*180/PI
   a.angle=degrees(m.face)
   a.look=degrees(m.look??m.face)-a.angle
  }
  for(const [i,l] of m.arm.entries())if(l.fist)a.hands[i]='fist'
  if(!m.partner)return [a]
  const b=actor(pair2||'02/Z02')
  if(!b.rig.zombie)throw Error('Infected partner required')
  b.m={...m.partner,profileSpec:b.sample('zIdleHunch',0).profileSpec}
  b.angle=b.m.mirror?180:0;b.face='infected';b.hands=['claw','claw']
  a.m={...m,partner:null}
  return [a,b]
 }
 function sample(id,u,pair,opts={}){
  if(!S.index[id]&&Object.hasOwn(S.master,id))id=S.master[id]
  const shot=S.index[id]
  if(!shot||!Number.isFinite(u))throw Error('Unknown scene or invalid time')
  if(typeof pair==='object'&&pair!==null){opts=pair;pair=opts.pair}
  pair=pair||shot.pair
  if(bind(pair).zombie!==(shot.group===12||shot.group===18))throw Error('Wrong actor type for '+id)
  u=clamp(u)
  let cast=id.startsWith('f3.')?masterCast(id.slice(3),pair,u,opts.pair2):shot.group===13?duo(id,pair,u):shot.group===15?travel(id,pair,u):
   [id==='escape'?escape(pair,u):solo(id,pair,u)]
  if(opts.pair2&&cast[1]&&!id.startsWith('f3.')){
   const second=cast[1],r2=bind(opts.pair2),m2=r2.sample(second.key,second.t??u)
   cast[1]={...second,rig:r2,m:m2}
  }
  if(opts.face&&cast[0]&&!cast[0].rig.zombie)cast[0].face=opts.face
  if(opts.addons&&cast[0])cast[0].addons=opts.addons
  if(opts.fallbackSide!==undefined)for(const a of cast)a.fallbackSide=opts.fallbackSide
  return {shot,cast,u,pan:cast[0].pan||0,addons:opts.addons||null}
 }
 S.index=Object.fromEntries(S.shots.map(s=>[s.id,s]))
 S.sample=sample
})(F3Scenes)
