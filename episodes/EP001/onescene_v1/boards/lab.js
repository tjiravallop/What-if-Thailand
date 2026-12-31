// Opt-in probes: use the same projected P9 geometry as the renderer.
const lab = window.labOptions
const issues=new Map()
let poses=[],joints=0
function flag(code,actor,frame){
 const key=[n,actor,code].join('/')
 if(!issues.has(key))issues.set(key,{shot:n,actor,code,first:frame,count:0})
 const r=issues.get(key);r.last=frame;r.count++
}
function inspectPose(p,id){
 const m=g.getTransform()
 const pt=([x,y])=>[m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f]
 const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
 const hands=[]
 for(const arm of p.arms){
  const {sh,elbow,hand}=arm
  const u=dist(sh,elbow),v=dist(elbow,hand)
  if(!Number.isFinite(u+v))throw Error('Nonfinite joint '+id+' '+cue.frame)
  if(arm.grip&&(v<4||u>77||v>77))flag('reach',id,cue.frame)
  if(arm.grip&&u*v&&((sh[0]-elbow[0])*(hand[0]-elbow[0])+(sh[1]-elbow[1])*(hand[1]-elbow[1]))/(u*v)>.96)flag('fold',id,cue.frame)
  hands.push({xy:pt(hand),kind:arm.grip})
  joints++
 }
 for(const leg of p.legs){
  if(!Number.isFinite(dist(leg.h,leg.knee)+dist(leg.knee,leg.foot)))throw Error('Invalid leg '+cue.frame)
  joints++
 }
 const face=pt(p.face),radius=Math.hypot(m.a,m.b)*23
 for(const other of poses){
  if(other.id!==id&&dist(other.face,face)<.8*(radius+other.radius))flag('faceOverlap',other.id+'+'+id,cue.frame)
 }
 poses.push({id,face,radius,hands})
}
function inspectFrame(){
 if(n===6||n===7){
  const sticks=poses.flatMap(a=>a.hands.filter(h=>h.kind==='skewer').map(()=>a.id))
  const expected=cue.frame<246?'08':'01'
  if(sticks.filter(id=>id===expected).length!==1)flag('ownership',expected,cue.frame)
  if(cue.frame>=244&&cue.frame<=249){
   const a=poses.find(p=>p.id==='01').hands[1].xy,b=poses.find(p=>p.id==='08').hands[0].xy
   if(Math.hypot(a[0]-b[0],a[1]-b[1])>28)flag('handoff','01+08',cue.frame)
  }
 }
 poses=[]
}
function grade(f){
 const minute=lab.minute+f/1440
 const dusk=clamp((minute-1050)/90)
 const night=clamp((minute-1110)/60)
 g.fillStyle='rgba(255,147,59,'+(.12*dusk*(1-night))+')';g.fillRect(0,0,540,960)
 const shade=g.createLinearGradient(0,0,0,960)
 shade.addColorStop(0,'rgba(18,28,73,'+(.44*night)+')')
 shade.addColorStop(1,'rgba(30,47,91,'+(.25*night)+')')
 g.fillStyle=shade;g.fillRect(0,0,540,960)
}
