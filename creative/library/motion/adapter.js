// Optional OneScene binding. The source of every pose is the existing P9 scene.
;(function(root){
 'use strict'
 const ids=Object.freeze('freeze flinch retreat glance stop flee escape cover'.split(' '))
 const rad=Math.PI/180, FPS=24, size=768, floor=620, density=1.6
 const ease=t=>t*t*(3-2*t)
 const mix=(a,b,t)=>a+(b-a)*t
 function joints(p){
  return [p.hip,p.neck,p.face,...p.arms.flatMap(l=>[l.sh,l.elbow,l.hand]),
    ...p.legs.flatMap(l=>[l.h,l.knee,l.foot,l.heel,l.toe])]
 }
 // W05's standard torso includes a vertical skirt behind the near thigh.
 // Reuse the P9 clothing hook, orient the pleats along both projected thighs.
 function hem(g,p){
  const [x,y]=p.hip
  const legs=p.legs.map(l=>[l.knee[0]-x,l.knee[1]-y])
  const angle=Math.atan2(-legs[0][0]-legs[1][0],Math.max(10,legs[0][1]+legs[1][1]))
  const projected=legs.map(([dx,dy])=>.62*(dx*Math.cos(angle)+dy*Math.sin(angle)))
  const left=Math.min(-21,...projected.map(v=>v-12)),right=Math.max(21,...projected.map(v=>v+12))
  g.translate(x,y);g.rotate(angle)
  g.beginPath();g.moveTo(-18,-8);g.lineTo(18,-8);g.lineTo(right,39)
  g.quadraticCurveTo(0,44,left,39);g.closePath()
  g.fillStyle=F3Wardrobe.outfits.find(o=>o.id==='W05').pants
  g.fill();g.strokeStyle='#151421';g.lineWidth=1.4;g.stroke();g.clip()
  for(let i=1;i<7;i++){
   const b=mix(left,right,i/7)
   g.fillStyle='#201d3138'
   g.beginPath();g.moveTo((i-3.5)*5,0);g.lineTo(b,42);g.lineTo(b-5,42);g.fill()
  }
 }
 function compile(cfg){
  const {pair,height=1.72,motionTrack:track}=cfg
  if(!track||!track.clips?.length||!pair||cfg.zombie||pair.includes('/Z')||cfg.waypoints?.length)
   throw Error('motionTrack needs human pair and owns its waypoints')
  const {at,yaw=0,start=0}=track
  if(at?.length!==3||!at.every(Number.isFinite)||!Number.isFinite(yaw)||!Number.isInteger(start)||start<0||!(Number.isFinite(height)&&height>0))
   throw Error('Invalid anchor or height')
  const frames=[],ranges=[]
  for(const [index,clip] of track.clips.entries()){
   if(!ids.includes(clip.id))throw Error('Unsupported motion '+clip.id)
   const n=clip.frames??F3Scenes.index[clip.id].frames, blend=clip.blend??0
   if(!Number.isInteger(n)||n<2||!Number.isInteger(blend)||blend<0||(!frames.length&&blend))
    throw Error('Invalid frames or blend')
   const first=frames.length
   const prev=frames.at(-1)
   for(let i=1;i<=blend;i++)frames.push({id:clip.id,u:0,prev,w:ease(i/(blend+1))})
   // Ease the source clock into/out of an explicit transition. Keep
   // interior cadence linear and both endpoint samples exact.
   const ramp=Math.min(4,(n-1)/3)
   const lead=blend?ramp:0,tail=track.clips[index+1]?.blend?ramp:0
   const span=n-1-(lead+tail)/2
   for(let i=0;i<n;i++){
    const left=n-1-i
    const u=i<lead?i*i/(2*lead*span):left<tail?1-left*left/(2*tail*span):(i-lead/2)/span
    frames.push({id:clip.id,u})
   }
   ranges.push({id:clip.id,first:start+first,action:start+first+blend,end:start+frames.length})
  }
  const end=start+frames.length
  // Bind scale once, never fit a crouched or airborne frame to the full height.
  const idle=F3Scenes.project(F3Scenes.sample('f3.idleBreath',0,pair),90).list[0].p
  const unit=height/(Math.abs(idle.face[1])+34*idle.limbWidth)
  function sample(frame,view){
   const sc=F3Scenes.sample(frame.id,frame.u,pair)
   const {p,a}=F3Scenes.project(sc,view).list[0]
   if(frame.prev){
    const old=sample(frame.prev,view),points=joints(old.p)
    joints(p).forEach((v,i)=>v.forEach((x,j)=>v[j]=mix(points[i][j],x,frame.w)))
    const arc=Math.atan2(Math.sin(p.head-old.p.head),Math.cos(p.head-old.p.head))
    p.head=old.p.head+arc*frame.w
   }
   return {p,face:a.face,pan:sc.pan/2}
  }
  // Smooth sudden second differences only. Mutate projected points in place so
  // F3Motion's existing paint callbacks keep the same joint references.
  function pose(i,view=90){
   const cur=sample(frames[i],view)
   if(i>0&&i<frames.length-1){
    const before=joints(sample(frames[i-1],view).p),after=joints(sample(frames[i+1],view).p)
    joints(cur.p).forEach((v,k)=>{
     const d=v.map((x,j)=>(before[k][j]+after[k][j])*.5-x)
     const w=Math.min(.48,Math.max(0,(Math.hypot(...d)-3)/24))
     v.forEach((x,j)=>v[j]+=d[j]*w)
    })
   }
   if(path[i])cur.p.legs.forEach((leg,k)=>{
    const lift=path[i].lift[k]
    for(const joint of [leg.foot,leg.heel,leg.toe])joint[1]-=lift
    leg.knee[1]-=.55*lift
    const delta=path[i].swing?.[k]
    if(delta){
     const dx=delta[0]*Math.sin(view*rad)
     for(const joint of [leg.foot,leg.heel,leg.toe]){
      joint[0]+=dx
      joint[1]+=delta[1]
      joint[2]+=delta[0]*Math.cos(view*rad)
     }
     leg.knee[0]+=dx*.3
     leg.knee[1]+=delta[1]*.3
    }
   })
   return cur
  }
  const path=[]
  const arcs=[]
  let last
  for(const [i,f] of frames.entries()){
   const cur=pose(i),feet=cur.p.legs.flatMap(l=>[l.heel,l.toe])
   const prev=path.at(-1)
   let dx=prev&&!f.prev&&frames[i-1].id===f.id&&!frames[i-1].prev&&f.u>0?cur.pan-prev.pan:0
   const raw=dx
   let support=-1,best=Infinity
   // Follow the lower heel/toe persistent across this interval. In flight
   // retain source travel. Do not constrain the airborne or repositioning leg.
   if(last)feet.forEach(([x,y],k)=>{
    const depth=Math.max(Math.abs(y),Math.abs(last[k][1]))
    if(depth>1.5)return
    const score=depth+Math.abs(last[k][0]-x-raw)*.04
    if(score<best){best=score;support=k;dx=last[k][0]-x}
   })
   const offset=(prev?.offset||0)+dx
   const hip=cur.p.hip[0]
   const distance=(offset+hip-(path[0]?.hip??hip))*unit
   // Across a change of stance, a source pose blend can drag the free
   // foot sideways on the floor. Use the existing track displacement to
   // give that foot clearance, never lifting a loaded leg.
   const shuffle=[0,0]
   if(support>=0)feet.forEach(([x,y],k)=>{
    const side=k>>1
    if(side===(support>>1)||Math.max(Math.abs(y),Math.abs(last[k][1]))>1.5)return
    const shift=Math.abs(x+dx-last[k][0])
    shuffle[side]=Math.max(shuffle[side],Math.min(6,Math.max(0,shift-1)*.95))
   })
   path.push({offset,hip,distance,support,pan:cur.pan,raw,shuffle})
   // Keep the original planted trajectory independent of swing filtering.
   arcs.push({run:cur.p.key==='runPanic'&&!f.prev,legs:cur.p.legs.map(l=>({
    toe:[l.toe[0]+offset,l.toe[1]],clearance:-Math.max(l.toe[1],l.heel[1])
   }))})
   last=feet
  }
  for(const [i,s] of path.entries()){
   // Five-sample binomial filter in the sagittal plane. Move the shoe
   // as one piece, taper off before contact and preserve airborne clearance.
   const window=arcs.slice(i-2,i+3)
   if(window.length===5&&arcs[i].run&&window.slice(2).every(a=>a.run))s.swing=[0,1].map(k=>{
    const {toe,clearance}=arcs[i].legs[k]
    if(clearance<=3)return null
    // Include the outgoing launch pose at the start of a sprint.
    const weight=.92*ease(Math.min(1,(clearance-3)/(window[0].run?24:10)))
    const delta=toe.map((v,j)=>weight*window.reduce((sum,a,n)=>
     sum+[1,4,6,4,1][n]*(a.legs[k].toe[j]-v),0)/16)
    delta[1]=Math.min(delta[1],clearance-3)
    return delta
   })
   s.lift=[0,1].map(k=>{
    const next=path[i+1]
    if(!next||i===0||(s.support>>1)===k||(next.support>>1)===k)return 0
    return Math.max(s.shuffle[k],next.shuffle[k],.5*path[i-1].shuffle[k],.5*(path[i+2]?.shuffle[k]||0))
   })
  }
  const waypoints=path.map(({distance},i)=>({frame:start+i,yaw,autoYaw:false,
    at:[at[0]+distance*Math.sin(yaw*rad),at[1],at[2]+distance*Math.cos(yaw*rad)]}))
  function draw(g,f,view){
   const i=f-start,{p,face}=pose(i,view)
   g.save()
   g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,size,size)
   g.translate(size/2,floor);g.scale(density,density)
   g.translate(-path[i].hip*Math.sin(view*rad),-p.floor)
   if(p.rig.outfit==='W05'){
    p.drawSkirt=hem
    for(const leg of p.legs)leg.layer=(p.hip[2]+p.neck[2])/2-2+leg.s*.2*Math.sin(p.yaw)
   }
   P9.drawPart(g,{face},p,'motion')
   g.restore()
   return p
  }
  return {waypoints,unit,pose,draw,path,start,end,ranges}
 }
 function bind(core,T,world,cfg,track){
  const image=document.createElement('canvas')
  image.width=image.height=size
  const g=image.getContext('2d')
  const height=size*track.unit/density
  const actor=core.bindActor(T,world,{...cfg,type:'cutout',height,image})
  actor.mesh.geometry.translate(0,(floor-size)*track.unit/density,0)
  const update=actor.update.bind(actor)
  actor.update=(f,eye,st,ctx)=>{
   const visible=st.visible!==false&&f>=track.start&&f<track.end
   update(f,eye,{...st,visible},ctx)
   if(!visible)return
   const bearing=Math.atan2(eye[0]-st.at[0],eye[2]-st.at[2])/rad
   const view=((Math.round((st.yaw-bearing)/45)%8+8)%8)*45
   track.draw(g,f,view)
   actor.mat.map.needsUpdate=true
  }
  return actor
 }
 function prepare(payload){
  if((payload.fps??FPS)!==FPS||(payload.scene.fps??FPS)!==FPS)throw Error('Use 24 fps')
  const core=root.OneSceneCore,tracks=new Map()
  const actors=(payload.scene.actors||[]).map(cfg=>{
   if(!cfg.motionTrack)return cfg
   const track=compile(cfg)
   tracks.set(track.waypoints,track)
   return {...cfg,waypoints:track.waypoints}
  })
  const facade={...core,bindActor(T,world,cfg){
   const track=tracks.get(cfg.waypoints)
   return track?bind(core,T,world,cfg,track):core.bindActor(T,world,cfg)
  }}
  return {facade,payload:{...payload,scene:{...payload.scene,actors}}}
 }
 // initOneScene captures the Core reference synchronously before its first await.
 function init(payload){
  const core=root.OneSceneCore,prepared=prepare(payload)
  try{root.OneSceneCore=prepared.facade;return root.initOneScene(prepared.payload)}
  finally{root.OneSceneCore=core}
 }
 root.WitMotion=Object.freeze({ids,compile,prepare,init,joints})
})(globalThis)
