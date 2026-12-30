// Optional OneScene binding. The source of every pose is existing P9 scenes or the F3 master sequence.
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
 const masterIds=Object.freeze(['f3.idleBreath','f3.walk','f3.run','f3.brake','f3.turn'])
 function validate(p,where){
  if(p.arms.length!==2||p.legs.length!==2||
     !joints(p).every(v=>v?.length===3&&v.every(Number.isFinite))||
     ![p.head,p.yaw,p.floor].every(Number.isFinite))
   throw Error('Invalid projected joints: '+where)
  return p
 }
 // Same entry point for Pilot's own sequence samples and our compiled tracks.
 function projectMaster(rig,s,angle){
  const key=s.motion,m=s.m
  if(!masterIds.includes('f3.'+key))throw Error('Unknown master '+key)
  const gait=key==='walk'||key==='run'
  const travel=m.cycleTravel===undefined?(gait?rig.sample(key,0).cycleTravel:0):m.cycleTravel
  if(!Number.isFinite(travel)||(gait&&travel<=0))throw Error('Invalid cycleTravel '+key)
  if(![angle,m.lean,m.tilt,...m.leg.map(l=>l.angle)].every(Number.isFinite))
   throw Error('Invalid angles '+key)
  // Sequence root already includes travel. Project in place, never apply it twice.
  return validate(F3Motion.project(angle,key,0,rig,{...m,cycleTravel:travel},
   {cycles:0,elevation:0}),key)
 }
 function compileMaster(pair,height,track){
  const {at,yaw=0,start=0}=track
  const rig=F3Wardrobe.bind(...pair.split('/'))
  const scale=height/(Math.abs(rig.sample('idleBreath',0).ear.y)+68)
  const ranges=[]
  let count=0
  const timeline=track.clips.map(({id,blend=0,cycles=1,frames})=>{
   if(!masterIds.includes(id))throw Error('Separate master and scene clips')
   const motion=id.slice(3)
   const n=frames??F3Scenes.index[id].frames*cycles
   if(!Number.isInteger(n)||n<2||!Number.isInteger(blend)||blend<0||(!count&&blend)||
      !Number.isInteger(cycles)||cycles<1)throw Error('Invalid master timing')
   const time=count/FPS,first=start+count
   count+=blend+n
   ranges.push({id,first,action:first+blend,end:start+count})
   return {motion,cycles,time,blend:blend/FPS}
  })
  const seq=F3Rig.sequence({duration:count/FPS,timeline},rig.options)
  const path=[],waypoints=[],samples=[]
  let firstHip,shift=0
  for(let i=0;i<count;i++){
   const s=seq.sample(i/FPS),m=s.m
   projectMaster(rig,s,90)
   samples.push(s)
   const facing=s.sign*(m.face??1)
   const angle=Math.acos(Math.min(1,Math.max(-1,facing)))/rad
   const markers=m.leg.flatMap(l=>[l.heel,l.toe])
   const prev=path.at(-1)
   let support=-1,best=Infinity
   if(prev)markers.forEach((q,k)=>{
    const depth=Math.max(Math.abs(q.y),Math.abs(prev.markers[k].y))
    if(depth>1.5)return
    const error=prev.world[k]-(s.root+shift+facing*q.x)
    // F3 turn rotates about the anatomical right ball of the foot.
    const score=s.motion==='turn'&&m.face!==undefined&&k===1?-1:depth+.04*Math.abs(error)
    if(score<best){best=score;support=k}
   })
   if(support>=0)shift=prev.world[support]-s.root-facing*markers[support].x
   const root=s.root+shift,hip=root+facing*m.hip.x
   firstHip??=hip
   const distance=(hip-firstHip)*scale
   const world=markers.map(q=>root+facing*q.x)
   const position=d=>[at[0]+d*Math.sin(yaw*rad),at[1],at[2]+d*Math.cos(yaw*rad)]
   if(![...world,distance,angle,...position(distance),...markers.map(q=>q.y)].every(Number.isFinite))
    throw Error('Invalid path F'+(start+i))
   path.push({support,markers,world,angle,distance,contacts:world.map(x=>position((x-firstHip)*scale))})
   waypoints.push({frame:start+i,yaw:yaw-angle,autoYaw:false,at:position(distance)})
  }
  function pose(i,view=90){
   const p=projectMaster(rig,samples[i],view-path[i].angle)
   return {p,face:samples[i].m.expression||'worry'}
  }
  function draw(g,f,view){
   const p=projectMaster(rig,samples[f-start],view)
   return paint(g,p,'worry',p.hip[0])
  }
  return {master:true,waypoints,unit:2*scale,pose,draw,path,start,end:start+count,ranges,samples}
 }
 function compile(cfg){
  const {pair,height=1.72}=cfg
  let track=cfg.motionTrack
  const acting=track?.acting?root.WitActing.plan(track,pair):null
  if(acting)track={...track,clips:acting.clips,yaw:acting.yaw}
  if(!track||!track.clips?.length||!pair||cfg.zombie||pair.includes('/Z')||cfg.waypoints?.length)
   throw Error('motionTrack needs human pair and owns its waypoints')
  const {at,yaw=0,start=0}=track
  if(at?.length!==3||!at.every(Number.isFinite)||!Number.isFinite(yaw)||!Number.isInteger(start)||start<0||!(Number.isFinite(height)&&height>0))
   throw Error('Invalid anchor or height')
  if(!acting&&track.clips.some(c=>masterIds.includes(c.id)))return compileMaster(pair,height,track)
  const frames=[],ranges=[]
  for(const [index,clip] of track.clips.entries()){
   if(!acting&&!ids.includes(clip.id))throw Error('Unsupported motion '+clip.id)
   const n=clip.frames??F3Scenes.index[clip.id].frames, blend=clip.blend??0
   if(!Number.isInteger(n)||n<2||!Number.isInteger(blend)||blend<0||(!frames.length&&blend))
    throw Error('Invalid frames or blend')
   const first=frames.length
   const prev=frames.at(-1)
   for(let i=1;i<=blend;i++)frames.push({index,tick:frames.length,id:clip.id,u:0,prev:acting?.native&&index===1?null:prev,w:ease(i/(blend+1))})
   // Ease the source clock into/out of an explicit transition. Keep
   // interior cadence linear and both endpoint samples exact.
   const ramp=Math.min(4,(n-1)/3)
   const lead=blend?ramp:0,tail=track.clips[index+1]?.blend?ramp:0
   const span=n-1-(lead+tail)/2
   for(let i=0;i<n;i++){
    const left=n-1-i
    const u=i<lead?i*i/(2*lead*span):left<tail?1-left*left/(2*tail*span):(i-lead/2)/span
    frames.push({index,tick:frames.length,id:clip.id,u:acting?acting.clock(clip,i,lead,tail):u})
   }
   ranges.push({id:clip.id,first:start+first,action:start+first+blend,end:start+frames.length})
  }
  const end=start+frames.length
  const body=track.body?root.WitBody.bind(track.body.cues,track.body.catalog,frames.length):null
  // Bind scale once, never fit a crouched or airborne frame to the full height.
  const idle=F3Scenes.project(F3Scenes.sample('f3.idleBreath',0,pair),90).list[0].p
  const unit=height/(Math.abs(idle.face[1])+34*idle.limbWidth)
  function sample(frame,view){
   const sc=acting?acting.sample(frame):F3Scenes.sample(frame.id,frame.u,pair)
   const {p,a}=F3Scenes.project(sc,view).list[0]
   if(frame.prev){
    const old=sample(frame.prev,view),points=joints(old.p)
    joints(p).forEach((v,i)=>v.forEach((x,j)=>v[j]=mix(points[i][j],x,frame.w)))
    const arc=Math.atan2(Math.sin(p.head-old.p.head),Math.cos(p.head-old.p.head))
    p.head=old.p.head+arc*frame.w
   }
   return {p,face:a.face,phone:a.phone,pan:sc.pan/2}
  }
  // Smooth sudden second differences only. Mutate projected points in place so
  // F3Motion's existing paint callbacks keep the same joint references.
  function pose(i,view=90){
   const cur=sample(frames[i],view)
   // Filter the free limb before computing support. Keep ground heights exact.
   if(acting&&i>0&&i<frames.length-1){
    const points=[-2,-1,1,2].map(d=>joints(sample(frames[Math.min(frames.length-1,Math.max(0,i+d))],view).p))
    joints(cur.p).forEach((v,k)=>{
     const foot=k>=9&&(k-9)%5>=2
     const gain=foot?Math.min(1,Math.max(0,(-v[1]-1.5)/12)):1
     v.forEach((x,j)=>{
      const target=(points[0][k][j]+4*points[1][k][j]+6*x+4*points[2][k][j]+points[3][k][j])/16
      v[j]=mix(x,target,gain)
     })
    })
   }
   if(!acting&&i>0&&i<frames.length-1){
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
   if(body&&path[i])body(cur.p,i)
   validate(cur.p,frames[i].id)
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
   arcs.push({run:acting?['run','runPanic','brake'].includes(cur.p.key):cur.p.key==='runPanic'&&!f.prev,legs:cur.p.legs.map(l=>({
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
    if(acting){
     // Reduce snap at toe-off using the next free samples, leaving contacts intact.
     for(let j=0;j<2;j++){
      const prev=window[1].legs[k],next=window[3].legs[k]
      const err=(prev.toe[j]+next.toe[j])/2-toe[j]
      if(prev.clearance<=3||next.clearance<=3)delta[j]=err*.66
     }
    }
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
   const i=f-start,{p,face,phone}=pose(i,view)
   if(track.body?.blind){
    // Only base portrait atlas angles. The profile sheet has no neutral cell.
    if(Math.abs(Math.cos(p.head))<.383)p.head=Math.sign(Math.sin(p.head))*Math.PI/4
    return paint(g,p,undefined,path[i].hip*Math.sin(view*rad))
   }
   if(acting&&phone==='ground'){
    const pick=frames.findIndex(frame=>frame.index===0&&frame.u>=.5)
    if(pick>=0){
     const grip=pose(pick,view).p.arms[0].hand
     p.groundPhone=grip[0]+(path[pick].offset-path[i].offset)*Math.sin(view*rad)
    }
   }
   return paint(g,p,face,path[i].hip*Math.sin(view*rad))
  }
  return {waypoints,unit,pose,draw,path,start,end,ranges,acting:!!acting}
 }
 function paint(g,p,face,center){
   g.save()
   g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,size,size)
   g.translate(size/2,floor);g.scale(density,density)
   g.translate(-center,-p.floor)
   if(p.rig.outfit==='W05'){
    p.drawSkirt=hem
    for(const leg of p.legs)leg.layer=(p.hip[2]+p.neck[2])/2-2+leg.s*.2*Math.sin(p.yaw)
   }
   if(p.groundPhone!=null)F3Scenes.art.phone(g,p.groundPhone,-5,Math.PI/2,.76)
   P9.drawPart(g,{face},p,'motion')
   g.restore()
   return p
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
   const view=track.master?st.yaw-bearing:((Math.round((st.yaw-bearing)/45)%8+8)%8)*45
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
 root.WitMotion=Object.freeze({ids,masterIds,projectMaster,compile,prepare,init,joints,paint})
})(globalThis)
