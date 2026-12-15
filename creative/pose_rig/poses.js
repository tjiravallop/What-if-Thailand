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
 const actions=Object.freeze({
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
 // Wrist position belongs to the arm solver. Only rotate the palm and
 // articulate the thumb and fingers downstream of that fixed anchor.
 function handPose(id,u,far,wrist,elbow){
  const v=clamp(u+far*.014)
  const axis=atan2(wrist.y-elbow.y,wrist.x-elbow.x)
  let angle,curl,fan=.08,press=0,upturn=0,turn=0
  if(id==='chair'){
   const settle=step(.79,.99,v)
   angle=mix(axis+R*7,R*(13+far),settle)
   curl=curve(v,0,.46,.55,.17,.84,.31,1,.19)
  }else if(id==='squat'){
   const ease=step(.54,.98,v)
   turn=far*ease
   angle=axis+R*(7+22*ease-11*turn)
   curl=curve(v,0,.46,.5,.15,.83,.47,1,.61-far*.28)
  }else if(id==='faceDown'){
   press=step(.55,.699,v)
   angle=mix(axis+R*6,0,press)
   curl=.46*(1-step(.23,.52,v))
   fan=curve(v,0,.08,.51,.95,.7,.53,1,.53)
  }else{
   // Open to balance, then relax palm-up as the arm comes to rest.
   upturn=step(.63,.95,v)
   angle=mix(axis+R*8,0,step(.86,.967,u))
   curl=curve(v,0,.46,.39,.06,.66,.11,.91,.21,1,.51-far*.1)
   fan=curve(v,0,.08,.44,1,.81,.54,1,.12)
  }
  const digits=[]
  for(let j=0;j<4;j++){
   // Local knuckle, PIP, DIP and tip coordinates, thumb drawn separately.
   const x=[20,21,19,16][j],y=[-5,-1,3,6][j]
   const length=[21,23,21,17][j]
   const path=[pt(x,y)]
   const flex=(1-2*upturn)*curl*(.78+j*.17)
   const spread=fan*(j-1.4)*9-far*(j-1.4)*3*(1-fan)
   for(let k=0;k<3;k++){
    const a=R*(spread+[16,54,83][k]*flex)
    const l=length*[.45,.32,.23][k]
    path.push(add(path[k],l*cos(a),l*sin(a)))
   }
   // Compression projects the spread fingers into a low side view.
   const pad=[1.5,4,6.2,7.75][j]
   for(let k=0;k<4;k++){
    const q=path[k],f=k/3
    q.x-=turn*(q.x-10)*.24
    q.y=mix(q.y,pad-(1-f)*(3-j*.65),press)
    q.y+=upturn*(j*.6+1.8)
   }
   digits.push(path)
  }
  const thumb=[pt(5,1),pt(12,-6-2*fan),pt(19,-9-6*fan),pt(26-3*curl,-7-10*fan+3*curl)]
  for(const [k,q] of thumb.entries()){
   q.y=mix(q.y,2+q.x*.165,press)-upturn*[0,1,3,4.6][k]
   q.x-=upturn*[0,1,2,1][k]
  }
  return {hand:angle-PI/2,palm:{press,upturn,digits,thumb}}
 }
 function sample(id,phase=1,options={}){
  if(!Object.hasOwn(actions,id))throw Error('Unknown F3 pose: '+id)
  if(!Number.isFinite(phase))throw Error('Invalid phase')
  const u=clamp(phase),t=actions[id].seconds*u,w=2*PI*u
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
 function atTime(id,seconds,options){
  const a=actions[id],t=seconds/a.seconds
  return sample(id,a.loop?t-Math.floor(t):clamp(t),options)
 }
 return {bones,actions,bikeDefaults,sample,atTime}
})
