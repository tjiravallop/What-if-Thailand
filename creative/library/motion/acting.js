// Loaded after adapter.js. Recipes contain only catalogue references and timing.
;(function(root){
 'use strict'
 const gait=['f3.walk','f3.walkSlow','f3.run']
 const allowed=['talk','wave',...gait,'f3.idleBreath','f3.brake','stop','flinch','retreat','freeze','cover','flee','pick','scroll','pant']
 const overlays=['whip','glance','view.h.look']
 const checked=(x,min,max,int=false)=>{
  if(!Number.isFinite(x)||x<min||x>max||int&&!Number.isInteger(x))throw Error('Invalid acting control '+x)
  return x
 }
 function plan(track,pair){
  const {recipe:r,controls:c={}}=track.acting
  const speed=checked(c.speed??1,.5,2),intensity=checked(c.intensity??1,0,1.25)
  const transition=c.transition??r.transition??'pose'
  if(!['f3','pose'].includes(transition)||r.beats.length!==3)throw Error('Invalid acting sequence')
  const native=transition==='f3'
  if(native&&(r.beats[0].id!=='f3.run'||r.beats[1].id!=='f3.brake'))throw Error('F3 option needs run to brake')
  const clips=r.beats.map((b,i)=>{
   if(!allowed.includes(b.id)||b.overlay&&!overlays.includes(b.overlay))throw Error('Unsupported beat '+b.id)
   if(b.expression&&!F3Wardrobe.expressions.includes(b.expression))throw Error('Unsupported expression')
   const from=checked(b.from??0,0,1),to=checked(b.to??1,from,1)
   const cycles=checked(b.cycles??1,1,8,true)
   const blend=i?checked(c.anticipation??b.anticipation??8,0,48,true):0
   const hold=checked((i===2?c.recovery:undefined)??b.recovery??(i===2&&!gait.includes(b.id)&&!['flee','retreat'].includes(b.id)?5:0),0,48,true)
   const frames=Math.max(3,Math.round(checked(b.duration,4,480,true)/speed))+hold
   return {...b,cycles,from,to,frames,hold,blend}
  })
  // An explicit total is a hard budget. Reserve endpoints, then apportion action frames.
  if(c.duration!==undefined){
   const reserve=clips.reduce((s,b)=>s+b.blend+b.hold+2,0)
   const free=checked(c.duration,reserve,1800,true)-reserve
   const total=clips.reduce((s,b)=>s+b.frames-b.hold-2,0)
   let n=0,prev=0
   for(const b of clips){
    n+=b.frames-b.hold-2
    const next=Math.round(n*free/(total||1))
    b.frames=b.hold+2+next-prev
    prev=next
   }
  }
  let count=0,seq
  for(const b of clips){b.first=count;count+=b.frames+b.blend}
  if(native){
   const rig=F3Wardrobe.bind(...pair.split('/'))
   seq=F3Rig.sequence({duration:clips[2].first/24,timeline:clips.slice(0,2).map(b=>
    ({time:b.first/24,motion:b.id.slice(3),cycles:b.cycles,blend:b.blend/24}))},rig.options)
  }
  function clock(b,i,lead,tail){
   const end=b.frames-1-b.hold
   if(i>=end)return 1
   const l=Math.min(lead,end/3),r=Math.min(tail,end/3)
   const span=end-(l+r)/2
   return i<l?i*i/(2*l*span):end-i<r?1-(end-i)**2/(2*r*span):(i-l/2)/span
  }
  function sample(f){
   const b=clips[f.index],moving=gait.includes(b.id)
   const t=f.u
   const phase=b.from+(b.cycles-1+b.to-b.from)*t
   const u=moving?phase%1:phase
   const sc=F3Scenes.sample(b.id,u,pair),a=sc.cast[0]
   if(native&&f.index<2){
    const s=seq.sample(f.tick/24)
    a.m={...s.m,cycleTravel:s.m.cycleTravel??a.m.cycleTravel??0}
    sc.pan=s.root
   }else if(moving)sc.pan=phase*a.m.cycleTravel
   if(b.overlay){
    // view.h.look uses angle.js's standing gaze, the other two borrow only P9 head yaw.
    a.look=b.overlay==='view.h.look'?55*Math.sin(2*Math.PI*u):F3Scenes.sample(b.overlay,u,pair).cast[0].look
   }
   a.look*=intensity
   if(!a.phone){
    a.m={...a.m,tilt:a.m.tilt*intensity}
    if(intensity<.35)a.face='worry'
   }
   if(b.expression)a.face=b.expression
   if(!Number.isFinite(sc.pan))throw Error('Missing motion travel '+b.id)
   return sc
  }
  return {clips,sample,clock,native,yaw:checked(c.direction??track.yaw??0,-360,360)}
 }
 root.WitActing={plan}
})(globalThis)
