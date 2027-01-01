// Opt-in probes: use the same projected P9 geometry as the renderer.
const lab = window.labOptions
const issues=new Map()
let poses=[],joints=0
function flag(code,actor,frame){
 const key=[n,actor,code].join('/')
 if(!issues.has(key))issues.set(key,{shot:n,actor,code,first:frame,count:0})
 const r=issues.get(key);r.last=frame;r.count++
}
// Only test flagged pairs, in the actual paint order. The face disk is a proxy:
// this measures coverage by the next actor's alpha, not expression readability.
const faceMasks={}
function measureFaceCover(other,id,p,outfit,m){
 const [cx,cy]=other.face,r=other.radius
 const x=Math.max(0,Math.floor(cx-r)),y=Math.max(0,Math.floor(cy-r))
 const w=Math.min(540,Math.ceil(cx+r))-x,h=Math.min(960,Math.ceil(cy+r))-y
 const record=faceMasks[[n,other.id,id].join('/')]??={tested:0,offscreen:0,halfCovered:0,peak:0}
 if(w<=0||h<=0){record.offscreen++;return}
 const mask=canvas(w,h)
 mask.setTransform(m.a,m.b,m.c,m.d,m.e-x,m.f-y)
 P9.drawPart(mask,outfit,p,'motion')
 const pixels=mask.getImageData(0,0,w,h).data
 let total=0,covered=0
 for(let j=0;j<h;j++)for(let i=0;i<w;i++){
  if((x+i+.5-cx)**2+(y+j+.5-cy)**2>r*r)continue
  covered+=pixels[(j*w+i)*4+3]/255
  total++
 }
 if(!total){record.offscreen++;return}
 record.tested++
 const fraction=covered/total
 if(fraction>=.5)record.halfCovered++
 if(fraction>record.peak){record.peak=fraction;record.peakFrame=cue.frame}
}
function inspectPose(p,id,outfit){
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
  if(other.id!==id&&dist(other.face,face)<.8*(radius+other.radius)){
   flag('faceOverlap',other.id+'+'+id,cue.frame)
   if(lab.readcheck&&outfit)measureFaceCover(other,id,p,outfit,m)
  }
 }
 poses.push({id,face,radius,hands})
}
// Shared overlay painter, same camera, phone and zoom transforms as the real shot.
const labelCoverage={}
function inspectLabels(i,t){
 if(![22,23,24,27,35,36,37,38,40].includes(i))return
 const probe=WitReadcheck.collect()
 labelProbe=probe
 try{drawOverlays(i,t)}finally{labelProbe=null}
 const {issues,visible}=WitReadcheck.inspect(probe.texts,probe.obstacles,540,960)
 const summary=labelCoverage[i]??={frames:0,texts:0,thumbFrames:0}
 summary.frames++
 summary.texts+=visible
 if(probe.obstacles.length)summary.thumbFrames++
 if(!visible)flag('missingLabels','overlay',cue.frame)
 if([22,27,36,38].includes(i)&&!probe.obstacles.length)flag('missingObstacle','thumb',cue.frame)
 // One hit per label per frame, even if several thumb strips overlap the glyphs.
 const seen=new Set()
 for(const [code,label] of issues){
  const key=code+'/'+label
  if(!seen.has(key))flag(code,label,cue.frame)
  seen.add(key)
 }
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
