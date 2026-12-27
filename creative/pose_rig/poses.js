// F3 side-view skeleton. Scene coordinates are in design units, Y down, floor y=0.
// Distances do not change between actions. All angles in the sampled data are radians.
(function(root, factory){
 const lib=factory()
 if(typeof module==='object' && module.exports)module.exports=lib
 else root.F3Rig=lib
})(globalThis,()=>{
 const {sin,cos,hypot,PI,min,max,atan2,sqrt}=Math
 const R=PI/180, clamp=(n,a=0,b=1)=>max(a,min(n,b))
 const pt=(x,y)=>({x,y}),add=(a,x,y)=>pt(a.x+x,a.y+y)
 const up=(a,l,r)=>add(a,l*sin(r),-l*cos(r))
 const step=(a,b,t)=>{const q=clamp((t-a)/(b-a));return q*q*(3-2*q)}
 const mix=(a,b,t)=>a+(b-a)*t
 // Shape-preserving Hermite curve through time/value pairs.
 function curve(u,...a){
  const slope=i=>(a[i+3]-a[i+1])/(a[i+2]-a[i])
  function tangent(i){
   if(i===0||i===a.length-2)return 0
   const m=slope(i-2),n=slope(i)
   return m*n>0?2*m*n/(m+n):0
  }
  for(let i=0;i<a.length-2;i+=2){
   if(u>a[i+2])continue
   const d=a[i+2]-a[i],s=clamp((u-a[i])/d)
   return mix(a[i+1],a[i+3],s*s*(3-2*s))+d*s*(1-s)*((1-s)*tangent(i)-s*tangent(i+2))
  }
  return a.at(-1)
 }
 const bones=Object.freeze({thigh:124,shin:122,upper:86,fore:78,trunk:137,collar:163,neck:28})
 const movement={}
 // @motion
 // @locomotion
 // @extraMotions
 // @zombieMotions
 const actions=Object.freeze({
  ...movement,
  faceDown:{label:'ล้มคว่ำหน้า',seconds:1.42,center:205},
  faceUp:{label:'ล้มหงายหลัง',seconds:1.55,center:-153},
  chair:{label:'นั่งเก้าอี้',seconds:1.65,center:59},
  squat:{label:'นั่งยอง ๆ',seconds:1.5,center:28},
  ride:{label:'ขี่มอเตอร์ไซค์',seconds:1.8,center:62,loop:true}
 })
 const bikeDefaults=Object.freeze({seatX:0,barX:171,barY:-322,pegX:85,pegY:-76,lean:13})
 const chair={top:-137,left:-57,right:94}
 function joint(a,b,l,m,bend){
  const x=b.x-a.x,y=b.y-a.y,d=hypot(x,y)
  if(d>l+m+.00001||d<Math.abs(l-m)-.00001)throw Error('Target outside limb reach: '+d.toFixed(2))
  const k=(l*l-m*m+d*d)/(2*d),h=bend*sqrt(max(0,l*l-k*k))
  return add(a,(k*x-h*y)/d,(k*y+h*x)/d)
 }
 function footAt(ankle,angle){
  const edge=x=>add(ankle,x*cos(angle)-19*sin(angle),x*sin(angle)+19*cos(angle))
  return {ankle,angle,toe:edge(45),heel:edge(-18)}
 }
 function planted(x,r=0){
  const dx=r>=0?45:-18
  return footAt(pt(x+dx-dx*cos(r)+19*sin(r),-dx*sin(r)-19*cos(r)),r)
 }
 // Side projections in wrist space. Each row is the knuckle, two bends
 // and fingertip. The last row describes the thumb behind the palm.
 const hands={
  loose:[
   [19,-5,29,-4,35,-2,39,1],
   [20,-1,30,0,36,3,39,6],
   [19,3,28,4,33,8,35,11],
   [16,6,23,8,27,11,29,14],
   [5,0,12,-5,19,-8,25,-7]
  ],
  thigh:[
   [19,-5,28,-5,35,-3,40,0],
   [20,-2,30,-1,37,1,41,4],
   [18,2,27,2,34,5,37,7],
   [15,5,23,5,28,7,32,9],
   [4,0,12,-4,20,-5,26,-3]
  ],
  hanging:[
   [19,-5,29,-4,36,0,39,5],
   [20,-1,30,0,36,5,38,10],
   [18,3,27,4,33,9,34,14],
   [15,6,23,8,28,12,29,16],
   [4,1,10,2,14,3,18,4]
  ],
  tucked:[
   [18,-5,27,-2,33,4,35,10],
   [20,-1,28,3,33,10,33,17],
   [18,3,25,7,29,14,28,19],
   [15,6,21,10,23,16,22,20],
   [4,1,9,5,13,12,12,17]
  ],
  spread:[
   [19,-5,28,-9,35,-12,40,-14],
   [21,-1,31,-2,39,-2,44,-3],
   [19,3,28,6,35,8,40,9],
   [16,6,22,11,27,15,30,18],
   [4,-1,8,-9,13,-16,18,-20]
  ],
  braced:[
   [19,-1,27,-1,33,2,36,7.15],
   [20,2,28,3,34,5,39,7.2],
   [18,5,26,6,32,7,35,7.5],
   [15,7,22,7.5,26,7.75,29,7.75],
   [4,0,11,-2,18,-2,23,2]
  ],
  flat:[
   [19,-1,29,1,36,4,41,6],
   [21,2,31,4,38,6,44,7.2],
   [19,5,28,6,35,7,39,7.5],
   [15,7,23,7.5,29,7.75,33,7.75],
   [4,1,12,4,19,6,25,6.4]
  ]
 }
 function handPose(id,u,far,wrist,elbow){
  const v=clamp(u+far*.014)
  const axis=atan2(wrist.y-elbow.y,wrist.x-elbow.x)
  let angle=axis+R*7,grip=hands.loose,rest=0,press=0,spread=0
  if(id==='chair'){
   grip=hands.thigh
   rest=step(.74,.98,v)
   angle=mix(angle,R*(19-far*5),step(.85,.995,v))
  }else if(id==='squat'){
   grip=far?hands.tucked:hands.hanging
   rest=step(.6,.98,v)
   angle=axis+R*(7+(25+far*5)*rest)
  }else{
   const front=id==='faceDown'
   spread=front?step(.2,.48,v):step(.16,.41,v)
   press=front?step(.56,.699,v):step(.83,.971,u)
   angle=mix(angle-R*spread*(front?8:9),0,press)
  }
  // The supine wrists finish higher above the floor. Lower the heel
  // and pads to meet it, preserving the arm solver's wrist position.
  const drop=id==='faceUp'?press*min(-wrist.y-10,far?10:4):0
  const contact=id==='faceUp'?hands.braced:hands.flat
  // The far hand turns slightly inwards, shortening its projection.
  const turn=far*rest*(id==='chair' ? .19 : .12)
  const paths=hands.loose.map((row,j)=>{
   const path=[]
   function at(i){
    const relaxed=mix(row[i],grip[j][i],rest)
    return mix(mix(relaxed,hands.spread[j][i],spread),contact[j][i],press)
   }
   for(let k=0;k<8;k+=2){
    const x=at(k),y=at(k+1)
    path.push(pt(x-turn*max(0,x-9),y+drop*min(1,x/16)))
   }
   return path
  })
  const thumb=paths.pop()
  return {hand:angle-PI/2,palm:{press,drop,spread:spread*(1-press),digits:paths,thumb}}
 }
 // @profiles
 function sampleBase(id,u,options={}){
  const t=actions[id].seconds*u,w=2*PI*u
  if(isLocomotion(id))return sampleLocomotion(id,u,profiles.R01,options,false)
  if(isExtraMotion(id))return sampleExtraMotion(id,u,profiles.R01,options,false)
  if(Object.hasOwn(movement,id))return motion(id,u)
  const C=(...a)=>curve(u,...a)
  const leg=[],arm=[],feet=[],props={}
  let hip,lean,tilt,shock=0,knee0
  if(id==='ride'){
   const spec={...bikeDefaults,...options.bike}
   if(!Object.values(spec).every(Number.isFinite))throw Error('Invalid bike parameter')
   const {seatX,barX,barY,pegX,pegY}=spec
   const seat=pt(seatX,-218),grip=pt(barX,barY),peg=pt(pegX,pegY)
   props.bike={seat,grip,peg,roll:w*2}
   hip=add(seat,0,-24)
   lean=(spec.lean+.85*sin(w))*R
   tilt=(3-.9*cos(w))*R
   for(let i=0;i<2;i++)feet.push(footAt(add(peg,-12*i,-19),0))
  }else if(id==='chair'||id==='squat'){
   const sitting=id==='chair'
   if(sitting)props.chair={...chair}
   const base=sitting?113:0
   feet.push(planted(base+9),planted(base-14))
   const load=C(0,0,.15,.045,.64,.91,.78,1,.89,.985,1,1)
   hip=pt(base-6-(sitting?107:49)*load,-259+(sitting?98:173)*load)
   lean=(sitting?C(0,2,.23,17,.57,30,.72,22,.95,4,1,5):
    C(0,3,.22,16,.66,42,.8,39,1,37))*R
   tilt=(sitting?C(0,0,.48,16,.9,-3,1,0):C(0,0,.6,18,1,8))*R
  }else if(id==='faceDown'){
   // Toe pivot, palm contact, knees, then chest. Solve from the lead ankle upward.
   const r=C(0,0,.18,0,.38,14,.55,41,.73,73,1,86)*R
   feet.push(planted(0,r))
   const shin=C(0,7,.14,16,.29,11,.48,36,.61,61,.7,85,.8,98,1,99)*R
   const thigh=C(0,-7,.14,-14,.29,3,.48,16,.61,38,.7,55,.8,80,.88,83,1,84)*R
   knee0=up(feet[0].ankle,bones.shin,shin)
   hip=up(knee0,bones.thigh,thigh)
   // Trailing foot comes off the ground, then settles beside the other.
   const lift=C(0,0,.24,0,.5,52,.66,28,.84,2,1,0)
   const rear=planted(-18,r*.94)
   const y=rear.ankle.y-lift
   const x=max(rear.ankle.x,hip.x-sqrt(max(0,245.7**2-(y-hip.y)**2)))
   feet.push(footAt(pt(x,y),rear.angle))
   lean=C(0,3,.14,7,.29,26,.5,53,.64,72,.735,84,.8,85,.88,81,1,85.45)*R
   tilt=C(0,0,.18,10,.4,32,.64,58,.78,79,.89,65,1,81)*R
   shock=step(.15,.3,u)
  }else{
   // Feet slide ahead, pelvis lands before the shoulder. Back rolls down last.
   hip=pt(C(0,-5,.18,-27,.38,-65,.59,-116,.77,-133,1,-141),
    -C(0,261,.15,247,.34,200,.5,101,.59,32,.65,42,.8,37,1,37))
   lean=C(0,1,.14,8,.34,-12,.59,-31,.68,-55,.79,-84,.89,-80,1,-91)*R
   tilt=C(0,0,.19,10,.4,-8,.58,-10,.78,-59,.9,-46,1,-88)*R
   for(let i=0;i<2;i++){
    const r=-C(0,0,.22,0,.46,27,.63,52,.81,78,1,i?36:79)*R
    const x=C(0,i?-13:10,.36,i?-12:16,.59,i?-6:54,.83,i?26:91,1,i?66:136)
    const a=planted(x,r)
    const lift=C(0,0,.24,0,.46,i?0:33,.65,i?12:76,.78,i?54:48,.9,1,1,0)
    feet.push(footAt(add(a.ankle,0,-lift),r))
   }
   shock=step(.2,.35,u)
  }
  const neck=up(hip,bones.collar,lean),ear=up(neck,bones.neck,tilt)
  for(let i=0;i<2;i++){
   const {ankle}=feet[i]
   const knee=i===0&&knee0?knee0:joint(hip,ankle,bones.thigh,bones.shin,-1)
   leg.push({hip,knee,...feet[i]})
   const a=up(hip,bones.trunk,lean)
   const shoulder=add(a,(i?7:-7)*cos(lean),(i?7:-7)*sin(lean))
   let wrist
   const down=(x,y)=>add(shoulder,x,y)
   if(id==='ride'){
    wrist=add(props.bike.grip,-9+i*3,2)
   }else if(id==='faceDown'){
    const v=u+i*.014
    const handX=curve(v,0,17,.17,35,.39,91,.55,107,.72,86,.85,60,1,60)
    const drop=min(sqrt(163**2-handX**2),curve(v,0,157,.25,136,.48,112,.61,137,1,130))
    // Lock after contact, with a controlled forearm fold during compression.
    const x=handX+shoulder.x
    const lock=step(.61,.697,v)
    wrist=pt(mix(x,433-i*17,lock),min(shoulder.y+drop,-10))
   }else if(id==='faceUp'){
    const v=u+i*.034
    // Reach out in front during the fall. As the back lands the hands settle by the hips.
    const a=curve(v,0,6,.18,19,.42,83,.61,119,.8,130,.95,88,1,80)*R
    const l=curve(v,0,157,.35,133,.59,157,.82,117,1,147-i*22)
    wrist=down(l*sin(a),min(l*cos(a),-13-shoulder.y))
   }else{
    const sitting=id==='chair'
    const reach=sitting?C(0,18,.3,63,.57,113,.79,85,1,81):
      C(0,15,.27,82,.55,137,.75,117,1,109)
    const drop=sitting?C(0,156,.3,132,.57,67,.76,55,1,119):
      C(0,156,.27,124,.55,46,.75,46,1,65)
    wrist=down(reach-i*11,drop+i*3)
   }
   let elbow=joint(shoulder,wrist,bones.upper,bones.fore,1)
   if(id==='faceUp' && elbow.y>-18){
    const ey=-18,wy=min(wrist.y,-14)
    elbow=pt(shoulder.x+sqrt(bones.upper**2-(ey-shoulder.y)**2),ey)
    wrist=pt(elbow.x+sqrt(bones.fore**2-(wy-ey)**2),wy)
   }
   const grip=id==='ride'?{hand:-1.35}:handPose(id,u,i,wrist,elbow)
   arm.push({shoulder,elbow,wrist,...grip})
  }
  return {id,u,t,hip,lean,tilt,neck,ear,shock,leg,arm,props}
 }
 function sample(id,phase=1,options={}){
  if(!Object.hasOwn(actions,id))throw Error('Unknown F3 pose: '+id)
  if(!Number.isFinite(phase))throw Error('Invalid phase')
  const u=clamp(phase)
  if(!options?.profile)return sampleBase(id,u,options)
  const P=resolveProfile(options.profile,options)
  return sampleProfile(id,u,P,options)
 }
 function atTime(id,seconds,options){
  const a=actions[id],t=seconds/a.seconds
  if(options?.follow && a.next && seconds>=a.seconds){
   const next=actions[a.next]
   const pose=sample(a.next,clamp((seconds-a.seconds)/next.seconds),options)
   pose.t=a.seconds+pose.t
   pose.partner.t=pose.t
   return pose
  }
  return sample(id,a.loop?t-Math.floor(t):clamp(t),options)
 }
 function sampleZombie(id,phase=1,options={}){
  if(!Object.hasOwn(zombieActions,id))throw Error('Unknown F3 zombie pose: '+id)
  if(!Number.isFinite(phase))throw Error('Invalid phase')
  const u=clamp(phase)
  if(!options?.profile)return sampleZombieMotion(id,u,profiles.R01,options,false)
  const P=resolveProfile(options.profile,options)
  return sampleZombieMotion(id,u,P,options,true)
 }
 function atTimeZombie(id,seconds,options){
  const a=zombieActions[id],t=seconds/a.seconds
  return sampleZombie(id,a.loop?t-Math.floor(t):clamp(t),options)
 }
 return {bones,profiles,resolveProfile,stairPresets,actions,zombieActions,bikeDefaults,sample,atTime,sampleZombie,atTimeZombie}
})
