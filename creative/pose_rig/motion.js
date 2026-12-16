 // Additional actions share the V3 skeleton, joint solver and hand projections.
 // Each view is a fixed camera, independent of the actor's world translation.
 function action(label,group,seconds,mark,center=0,scale=1,prop=false){
  return {label,group,seconds,mark,center,scale,prop}
 }
 function attackPair(back){
  const center=back?50:48,scale=back ? .76 : .84
  const name=back?'Back':'Front'
  return {
   ['rush'+name]:{...action(back?'จู่โจมจากหลัง':'จู่โจมจากหน้า','จู่โจม',2.5,back ? .67 : .61,center,scale),back,next:'feed'+name},
   ['feed'+name]:{...action(back?'กินศพท่าคว่ำ':'กินศพท่าหงาย','จู่โจม',2.75,.48,center,scale),back,loop:true}
  }
 }
 Object.assign(movement,{
  ...attackPair(false),...attackPair(true),
  roll:action('ม้วนหน้า','เคลื่อนที่',1.86,.334,251,.88),
  dash:action('พุ่งตัวต่ำ','เคลื่อนที่',.98,.5,188,.94),
  duck:action('ย่อหลบ','เคลื่อนที่',1.12,.5,30),
  land:action('ลงพื้นข้างเดียว','เคลื่อนที่',1.24,.57,78,.72),
  jump:action('กระโดดสูง','กระโดด',1.24,.48,0,.685),
  broad:action('กระโดดไกล','กระโดด',1.42,.49,152,.83),
  box:action('กระโดดขึ้นกล่อง','กระโดด',1.48,.54,122,.79,true),
  leap:action('วิ่งกระโดด','กระโดด',1.14,.47,195,.78),
  batter:action('ตั้งท่าตีเบสบอล','กีฬา',1.3,.6,0,.8,true),
  guard:action('ตั้งการ์ด','กีฬา',1.2,.68,34),
  knee:action('ยกเข่า','กีฬา',1.08,.53,24),
  kick:action('เตะสูง','กีฬา',1.2,.56,70),
  shoulder:action('เกาะกัดไหล่','ฉากคู่',1.64,.74,-20),
  upperArm:action('กัดต้นแขน','ฉากคู่',1.58,.7,130),
  wrist:action('กัดท่อนแขน','ฉากคู่',1.45,.72,158),
  grapple:action('ยื้อกันบนพื้น','ฉากคู่',1.8,.64,16,1.04)
 })
 function body(id,u,x,height,lean,tilt,infected=false){
  const hip=pt(x,-height),neck=up(hip,bones.collar,lean*R)
  return {id,u,t:u*movement[id].seconds,hip,neck,ear:up(neck,bones.neck,tilt*R),
   lean:lean*R,tilt:tilt*R,shock:0,leg:[],arm:[],props:{},infected}
 }
 const along=(p,l,angle)=>add(p,l*sin(angle*R),l*cos(angle*R))
 const shoulderAt=(m,i)=>add(up(m.hip,bones.trunk,m.lean),(i?7:-7)*cos(m.lean),(i?7:-7)*sin(m.lean))
 const lerpPoint=(a,b,t)=>pt(mix(a.x,b.x,t),mix(a.y,b.y,t))
 function restFoot(x,height=0,angle=0){
  const f=planted(x,angle*R)
  return footAt(add(f.ankle,0,-height),f.angle)
 }
 function legTo(m,f){
  const hip=m.hip,knee=joint(hip,f.ankle,bones.thigh,bones.shin,-1)
  m.leg.push({hip,knee,...f})
 }
 function poseHand(shoulder,elbow,wrist,style,rotation){
  const hand=rotation===undefined?atan2(wrist.y-elbow.y,wrist.x-elbow.x)-PI/2:rotation*R-PI/2
  if(style==='fist')return {shoulder,elbow,wrist,hand,fist:true}
  const paths=hands[style].map(row=>[0,2,4,6].map(k=>pt(row[k],row[k+1])))
  const thumb=paths.pop()
  return {shoulder,elbow,wrist,hand,palm:{thumb,digits:paths,spread:+(style==='spread'),press:+(style==='flat'),drop:0}}
 }
 function armAngles(m,i,a,b,style='loose',rotation){
  const shoulder=shoulderAt(m,i),elbow=along(shoulder,bones.upper,a)
  m.arm[i]=poseHand(shoulder,elbow,along(elbow,bones.fore,b),style,rotation)
 }
 function armTo(m,i,wrist,style='loose',rotation,bend=1){
  const shoulder=shoulderAt(m,i),elbow=joint(shoulder,wrist,bones.upper,bones.fore,bend)
  m.arm[i]=poseHand(shoulder,elbow,wrist,style,rotation)
 }
 // An air phase has horizontal momentum, a ballistic root arc and separate
 // foot targets for takeoff, clearance and landing. The planted soles do not slide.
 function airborne(id,u){
  const box=id==='box',run=id==='leap',high=id==='jump'
  const reach=box?238:run?385:high?0:300,top=box?106:0
  const start=run ? .21 : .31,end=run ? .73 : .69,v=clamp((u-start)/(end-start))
  const C=(...args)=>curve(u,...args)
  const from=high?0:run?59:33,to=reach-(high?0:run?51:35)
  const x=u<start?C(0,run?-36:-4,start*.61,run?16:-49,start,from):
   u>end?C(end,to,end+.14,reach-35,1,reach):mix(from,to,v)
  const h=u<start?C(0,run?220:260,start*.64,run?213:142,start,258):
   u>end?C(end,254,end+.105,run?180:140,1,258)+top:
   mix(258,254+top,v)+(high?108:run?92:box?98:74)*4*v*(1-v)
  const lean=C(0,run?23:3,start*.6,run?27:44,start,high?6:25,.5,high?1:17,end,18,end+.1,41,1,4)
  const m=body(id,u,x,h,lean,lean*.47)
  if(box)m.props.box={x:147,width:187,height:top}
  for(let i=0;i<2;i++){
   const side=i?-1:1
   const origin=run?(i?0:-69):side*10,finish=reach+(run?side*30:side*11)
   const r=C(0,0,start*.8,0,start,run?40:26,.48,high?47:run?(i?65:-9):10,end,8,end+.06,0,1,0)
   const lift=run?C(0,i?0:67,start*.3,i?0:37,start,i?0:110,.5,i?119:102,end,i?55:0,end+.16,0,1,0):0
   const f=restFoot(origin,0,r),g=restFoot(finish,top,r)
   let ankle
   if(u<start)ankle=add(f.ankle,run&&!i?C(0,0,start*.23,0,start,186):0,-lift)
   else if(u>end)ankle=add(g.ankle,run&&i?C(end,-80,end+.16,0,1,0):0,-lift)
   else{
    const base=lerpPoint(f.ankle,g.ankle,v)
    const dx=run?(i?mix(0,-80,v):186*(1-v))+(i?-85:45)*4*v*(1-v):
     (box?48:high?-21:104)*4*v*(1-v)
    const clearance=(high?114:box?193:run?85:136)*4*v*(1-v)
    ankle=add(base,dx,-clearance-lift)
   }
   legTo(m,footAt(ankle,r*R))
   const upA=high?(i?144:187):run?(i?129:-53):81
   const upB=high?(i?168:184):run?(i?171:28):100
   const a=run?C(0,i?-34:33,start,i?53:-34,.5,upA,end,i?-7:55,1,0):
    C(0,2,start*.53,-55,start,high?67:51,.5,upA,end,high?120:63,end+.12,29,1,0)
   const b=run?C(0,i?52:122,start,i?122:22,.5,upB,end,i?69:118,1,20):
    C(0,17,start*.53,-39,start,high?122:97,.5,upB,end,high?143:90,end+.12,75,1,20)
   armAngles(m,i,a+side*6,b+side*6,run?'fist':'thigh')
  }
  return m
 }
 function sport(id,u){
  const C=(...args)=>curve(u,...args)
  const batter=id==='batter',guard=id==='guard',kick=id==='kick',lift=!(batter||guard)
  const f=C(0,0,.22,.05,.51,1,.64,.94,.88,.02,1,0)
  const beat=sin(PI*u)**2
  const x=lift?mix(5,-54,f):batter?-24*beat:18*beat
  const h=lift?C(0,229,.22,208,.51,254,.65,251,.86,209,1,229):228-13*beat
  const lean=lift?mix(6,kick?-28:-11,f):batter?6-13*beat:6+8*beat
  const m=body(id,u,x,h,lean,lean*.3)
  if(batter){
   const grip=pt(73-48*beat,-335-37*beat)
   const angle=(-47+29*beat)*R
   m.props.bat={grip,angle}
   for(let i=0;i<2;i++){
    legTo(m,restFoot(i?-91:85))
    const d=i?13:-13
    armTo(m,i,add(grip,d*sin(angle),-d*cos(angle)),'fist',-20)
   }
  }else{
   const raise=step(.14,.43,u)*(1-step(.7,.94,u))
   for(let i=0;i<2;i++){
    if(lift&&!i){
     const snap=kick?C(0,0,.4,0,.54,1,.62,.98,.76,0,1,0):f
     const baseR=kick?14*raise:mix(0,48,f)
     const r=kick?mix(baseR,-40,snap):baseR
     const ankle=restFoot(74,0,baseR).ankle
     const ready=add(m.hip,102,39)
     const target=kick?add(m.hip,215,-100):add(m.hip,47,12)
     const foot=lerpPoint(lerpPoint(ankle,ready,raise),target,snap)
     legTo(m,footAt(foot,r*R))
    }else legTo(m,restFoot(i?-67:84))
    const a=i?19:33,b=i?150:147
    const prep=guard?step(.04,.53,u):1
    armAngles(m,i,mix(-4,a,prep)+(i?6:14)*f,mix(30,b,prep)+(i?8:-16)*f,'fist')
   }
  }
  return m
 }
 function lowMove(id,u){
  const C=(...args)=>curve(u,...args),dash=id==='dash',land=id==='land'
  const x=dash?C(0,-28,.22,26,.55,187,.84,311,1,358):land?C(0,-46,.38,80,.62,109,1,125):C(0,0,.37,-51,.66,13,1,0)
  const h=dash?C(0,182,.18,156,.49,206,.82,168,1,205):
   land?C(0,391,.22,326,.4,219,.57,105,.66,121,1,240):C(0,230,.4,136,.6,144,1,230)
  const lean=dash?C(0,41,.25,58,.58,48,.87,36,1,22):
   land?C(0,12,.4,37,.58,69,.71,50,1,6):C(0,6,.36,58,.63,66,1,6)
  const m=body(id,u,x,h,lean,lean*.35)
  for(let i=0;i<2;i++){
   if(dash){
    const r=i?C(0,19,.3,48,.57,69,.81,17,1,0):C(0,0,.25,0,.5,-5,.71,0,1,0)
    const ax=i?C(0,-94,.26,-94,.56,39,.91,285,1,285):C(0,65,.21,65,.66,391,1,391)
    const lift=i?C(0,0,.26,0,.54,104,.89,0,1,0):C(0,0,.21,0,.44,101,.66,0,1,0)
    legTo(m,restFoot(ax,lift,r))
    const wind=i?1:-1
    armAngles(m,i,C(0,wind*59,.44,-wind*57,.76,wind*58,1,wind*22),
     C(0,wind*75+61,.44,-wind*61+46,.76,wind*63+55,1,wind*47+77),'fist')
   }else if(land){
    const ax=i?C(0,-159,.4,-131,.566,-155,.67,-139,.96,95,1,95):C(0,20,.37,163,1,163)
    const lift=i?C(0,276,.4,110,.57,0,.76,25,.96,0,1,0):C(0,198,.29,58,.395,0,1,0)
    const r=i?C(0,63,.55,74,.8,30,1,0):C(0,26,.37,0,1,0)
    legTo(m,restFoot(ax,lift,r))
    if(i)armAngles(m,i,C(0,124,.55,-92,1,1),C(0,163,.55,-101,1,17))
    else{
     const s=shoulderAt(m,i),v=step(.46,.56,u)*(1-step(.59,.68,u))
     const w=add(s,C(0,117,.35,89,.59,30,1,23),C(0,37,.39,114,.59,145,1,153))
     const target=lerpPoint(w,pt(255,-10),v)
     const len=hypot(target.x-s.x,target.y-s.y)
     armTo(m,i,lerpPoint(s,target,min(1,162/len)),'flat',C(0,28,.42,57,.55,0,.65,0,1,78))
    }
   }else{
    legTo(m,restFoot(i?-75:82,0,i?45*step(.12,.47,u)*(1-step(.67,.96,u)):0))
    const f=step(.05,.44,u)*(1-step(.6,.98,u))
    armAngles(m,i,mix(i?4:29,i?-61:51,f),mix(i?160:146,i?-28:145,f),'fist')
   }
  }
  return m
 }
 function motion(id,u){
  if('back' in movement[id])return attack(id,u)
  if(id==='roll')return forwardRoll(u)
  if(['shoulder','upperArm','wrist','grapple'].includes(id))return encounter(id,u)
  if(['batter','guard','knee','kick'].includes(id))return sport(id,u)
  if(['jump','broad','box','leap'].includes(id))return airborne(id,u)
  return lowMove(id,u)
 }
 function forwardRoll(u){
  const C=(...args)=>curve(u,...args)
  const x=C(0,-6,.21,-51,.32,16,.39,65,.47,178,.57,307,.65,381,.8,414,1,469)
  const lean=C(0,3,.2,53,.3,101,.39,147,.47,193,.57,236,.65,274,.77,366,.82,393,1,363)
  const tilt=lean+C(0,-3,.17,-15,.29,44,.41,71,.61,71,.72,45,.81,-19,1,-3)
  const h=max(C(0,259,.2,99,.32,178,.414,221,.47,205,.57,132,.653,39,.704,27,.82,99,1,259),
    46-163*cos(lean*R)-28*cos(tilt*R),39-141*cos(lean*R))
  // The back of the hair and jacket have different radii as the
  // support point moves from the tucked head to the shoulder blade.
  const contour=C(0,0,.476,0,.49,9,.5,14,.52,16,.56,16,.58,18,.605,6,.62,0,1,0)
  const m=body('roll',u,x,h-contour,lean,tilt)
  for(let i=0;i<2;i++){
   const side=i?-1:1
   const r=C(0,0,.21,0,.39,69,.45,79,.59,28,.69,-21,.8,0,1,0)
   const fold=C(0,100,.38,113,.51,133,.67,139,.79,105,1,98)
   const thigh=along(m.hip,bones.thigh,fold-lean+side*3)
   const free=along(thigh,bones.shin,fold-139-lean-side*4)
   const fixed=restFoot((u<.55?0:469)+side*10,0,r)
   const mixAir=step(.34,.46,u)*(1-step(.622,.699,u))
   const ankle=lerpPoint(fixed.ankle,free,mixAir)
   legTo(m,footAt(ankle,r*R))
   const s=shoulderAt(m,i)
   const hold=step(.09,.228,u)*(1-step(.421,.563,u))
   const sweep=C(0,7,.21,44,.41,100,.54,104,.63,66,.71,18,.815,81,1,7)
   const reach=C(0,155,.23,144,.49,85,.605,119,.76,148,1,155)
   const freeWrist=along(s,reach,sweep-lean+side*4)
   const goal=lerpPoint(freeWrist,pt(178+side*10,-10),hold)
   // Fold the arm past the shoulder without crossing the IK singularity.
   const arc=step(.37,.405,u)*(1-step(.585,.645,u))
   const a=C(0,64,.39,64,.425,77,.455,95,.51,180,.563,225,.63,292,1,292)
   const turn=along(s,C(0,93,.41,93,.455,79,.51,89,.59,103,1,118),90-a)
   goal.x=mix(goal.x,turn.x,arc)
   goal.y=min(-10,mix(goal.y,turn.y,arc))
   const len=hypot(goal.x-s.x,goal.y-s.y)
   const target=lerpPoint(s,goal,min(1,162/len))
   const rot=C(0,74,.21,0,.43,0,.55,-54,.64,-89,.72,-56,.82,-8,1,74)
   armTo(m,i,target,'flat',rot)
  }
  return m
 }
 // Pair tracks share a stage. The guard's local X axis points towards the
 // person, and mirror converts between the two actors' coordinates.
 function encounter(id,u){
  const back=id==='shoulder',low=id==='grapple',upper=id==='upperArm'
  const sign=back?1:-1
  const pressure=step(.06,.46,u)*(1-.12*step(.73,.96,u))
  const effort=sin(u*PI*5)*step(.28,.5,u)
  const f=pressure+.034*effort
  const local=q=>pt(q.x*sign,q.y)
  let hero,z
  if(low){
   hero=body(id,u,-12,42,-87+4*effort,-69+11*effort)
   legTo(hero,restFoot(132,0,-32))
   legTo(hero,restFoot(212,0,-63))
   z=body(id,u,-70+17*f,145+5*effort,51+24*f-10*effort,47+16*f)
   legTo(z,restFoot(-274,0,68))
   legTo(z,restFoot(-258,0,56))
   for(let i=0;i<2;i++){
    // Shared wrist anchors keep the grip together as both bodies move.
    const lock=pt(-112+i*60+7*effort,-125+i*10+12*f+7*effort)
    armTo(hero,i,lock,'fist',-55)
    armTo(z,i,local(add(lock,-9,-10)),'hanging',53,1)
   }
  }else{
   hero=body(id,u,back?12*f:-10*f,225-10*f,back?6+16*f:4-14*f,back?-7+6*effort:8-12*f+4*effort)
   legTo(hero,restFoot(78))
   legTo(hero,restFoot(-76))
   if(back){
    armAngles(hero,0,34+21*f,125+14*f,'spread')
    armAngles(hero,1,23+18*f,113+12*effort,'fist')
   }else{
    armAngles(hero,0,upper?70-8*f:46-5*f,upper?83+15*f:119+8*effort,upper?'spread':'fist')
    armAngles(hero,1,1+10*f,59+13*f,'loose')
   }
   const a=hero.arm[0]
   const target=back?add(a.shoulder,-15,-8):upper?lerpPoint(a.shoulder,a.elbow,.79):lerpPoint(a.elbow,a.wrist,.76)
   const bite=add(local(target),-63*(1-pressure)-2,-27*(1-pressure)-(back?7:17))
   const lean=(back?22:18)+(back?14:20)*f
   const tilt=12+10*f+4*effort
   const jaw=guardMouth(tilt*R)
   const ear=add(bite,-jaw.x,-jaw.y)
   const hip=up(up(ear,-bones.neck,tilt*R),-bones.collar,lean*R)
   z=body(id,u,hip.x,-hip.y,lean,tilt,true)
   const base=back?-152:upper?-164:-228
   legTo(z,restFoot(base-(back?38:53)))
   legTo(z,restFoot(base+48))
   for(let i=0;i<2;i++){
    const grip=back?add(target,i?11:45,i?42:29):upper?
     add(target,i?47:-14,i?14:-17):add(target,i?26:-24,i?6:-2)
    const hand=add(local(grip),-8*(1-f),3*effort)
    armTo(z,i,hand,'hanging',back?41:49,1)
   }
   hero.contact={target,mouth:local(bite)}
  }
  hero.shock=.6+.4*pressure
  z.infected=true
  z.mirror=sign<0
  hero.partner=z
  return hero
 }
 function guardMouth(r){return pt(36*cos(r)-23*sin(r),36*sin(r)+23*cos(r))}
 // Two approaches share the V3 fall tracks. Coordinates on the guard's
 // horizontal axis always increase in the direction of the lunge.
 function attack(id,u){
  const def=movement[id],back=def.back,feed=def.loop
  const sign=back?1:-1
  const v=feed||u===1?1:mix(-.4,1,u)
  const fall=clamp(v)
  const C=(...keys)=>curve(v,...keys)
  const m=sample(back?'faceDown':'faceUp',fall)
  m.id=id;m.u=u;m.t=def.seconds*u
  m.fall=fall
  m.supine=!back
  m.shock=step(-.27,.08,v)*(1-step(.78,.99,v))
  m.faceTime=v>=.98 ? .405 : 1.04+min(v,.8)
  m.closed=step(.78,.98,v)
  // Smooth camera hints travel with the action. Scene-space joints never
  // depend on the camera, including the stationary feeding loops.
  m.camera={
   center:back?C(-.4,-190,0,-124,.29,-28,.55,168,.8,272,1,274):
    C(-.4,190,0,118,.32,35,.6,-56,.83,-105,1,-105),
   scale:C(-.4,.94,0,1,.48,1,.83,1.14,1,1.2),
   ground:C(-.4,524,.56,524,.84,474,1,442)
  }
  const upper=lerpPoint(m.arm[0].shoulder,m.arm[1].shoulder,.5)
  const shoulder=pt(upper.x*sign,upper.y)
  // Once both knees settle, only the spine, head, elbows and fingers
  // of the guard move. The last frame returns to the same kneeling pose.
  const dip=feed?curve(u,0,0,.17,1,.24,.92,.33,.61,.48,1,.55,.96,.73,.24,.85,.97,.9,.88,1,0):0
  const jaw=feed?dip*sin(12*PI*u):0
  const settle=step(.76,1,v)
  const h=back?C(-.4,229,-.18,218,0,233,.2,222,.43,230,.58,205,.74,147,.82,134,1,134):
   C(-.4,229,-.18,218,0,233,.18,225,.31,219,.46,191,.61,151,.78,134,1,134)
  const x=back?C(-.4,-382,-.25,-343,0,-207,.15,-190,.3,-123,.45,-12,.56,83,.7,182,.83,218,1,223):
   C(-.4,-382,-.25,-343,0,-207,.15,-196,.31,-146,.45,-92,.61,-32,.72,34,.85,58,1,61)
  const startLean=back?C(-.4,14,-.22,29,0,27,.23,35,.48,43,.6,54,.76,66,1,71):
   C(-.4,14,-.22,29,0,27,.22,34,.38,47,.58,61,.76,69,1,71)
  const lean=startLean+dip*(back?23:31)
  const tilt=C(-.4,18,-.18,12,0,22,.28,26,.65,51,1,55)+dip*17+3*jaw
  const kneeClearance=134+.45*clamp((back?223:61)-x,0,25)
  const z=body(id,u,x,max(h,kneeClearance),lean,tilt,true)
  z.mirror=!back
  z.kneel=true
  z.chew=dip*(.55+.45*cos(14*PI*u))
  m.partner=z
  const mouth=guardMouth(z.tilt)
  m.contact={mouth:pt(sign*(z.ear.x+mouth.x),z.ear.y+mouth.y),
   target:pt(back?402:-238,back?-94:-71),dip}
  for(let i=0;i<2;i++){
   const frontLeg=i===0
   let base,lift,r
   if(frontLeg){
    base=back?C(-.4,-418,-.33,-418,-.02,-166,.28,-166,.66,126,1,126):
     C(-.4,-418,-.33,-418,-.02,-166,.27,-166,.68,-36,1,-36)
    lift=C(-.4,0,-.33,0,-.18,73,-.02,0,.28,0,.49,back?93:61,.67,0,1,0)
    r=C(-.4,16,-.19,44,-.02,0,.26,0,.46,33,.68,72,1,72)
   }else{
    base=back?C(-.4,-337,-.06,-337,.32,-34,.5,-34,.76,5,1,5):
     C(-.4,-337,-.06,-337,.29,-120,.47,-120,.75,-157,1,-157)
    lift=C(-.4,0,-.06,0,.12,97,.3,0,.48,0,.61,48,.75,0,1,0)
    r=C(-.4,0,-.24,0,.05,63,.3,4,.48,14,.68,75,1,75)
   }
   legTo(z,restFoot(base,lift,r))
   const s=shoulderAt(z,i)
   const reaching=step(-.34,-.015,v)
   const rest=along(s,148,i?42:25)
   const torso=lerpPoint(shoulder,pt(sign*m.hip.x,m.hip.y),i ? .54 : .18)
   const grip=add(torso,i?-22:-7,-17-24*step(.41,.77,v))
   const brace=pt((back?434:274)-(i?110:5),back?-92:-67)
   const hand=lerpPoint(rest,lerpPoint(grip,brace,settle),reaching)
   const length=hypot(hand.x-s.x,hand.y-s.y)
   const wrist=lerpPoint(s,hand,min(1,162/length))
   armTo(z,i,wrist,'hanging',C(-.4,46,-.13,5,.22,43,.62,54,1,38)-dip*5)
  }
  return m
 }
