// Ground plane x,z in metres. Decisions use a snapshot, then commit simultaneously.
const fps=24,cap=(v,lo,hi)=>Math.max(lo,Math.min(hi,v))
const modes=['pass','overtake','wait','detour','cross','brake','narrow','walk','counter','queue','pause','obstacle','panic']
function layout(mode,n,seed=37){
 let k=seed>>>0
 const rand=()=>((k=Math.imul(1664525,k)+1013904223>>>0)/4294967296)
 const people=Array.from({length:n},(_,i)=>{
  const sign=(mode==='counter'||mode==='pass')&&i%2?-1:1
  const lane=i%5-2
  const a={id:'P'+(i+1),x:-3.3-Math.floor(i/5)*1.34+rand()*.35,z:lane*.94,dx:sign,dz:0,
   h:1.55+.3*rand(),speed:1.04+rand()*.33,phase:rand(),delay:Math.floor(rand()*12),
   vx:0,vz:0,side:0,dist:0}
  a.radius=.142*a.h
  if(mode==='counter'){a.x*=sign;a.z=(Math.floor(i/2)%5-2)*.97+sign*.04}
  if(mode==='panic'){a.speed*=2.35;a.delay+=i%5*3}
  if(mode==='queue'||mode==='narrow'){a.x=-.9-i*.85;a.z=mode==='queue'?0:(i%2?-.22:.22);a.delay=i*2}
  if(mode==='pass'){a.x=-sign*2;a.z=0}
  if(mode==='overtake'){a.x=i?-1.3:-2.55;a.z=0;a.speed=i?.63:1.65}
  if(['cross','wait'].includes(mode)){a.x=i?0:-2;a.z=i?-2:0;a.dx=1-i;a.dz=i;a.speed=1.25;a.delay=0}
  if(mode==='brake'){a.x=i?-1:-2.1;a.z=0;a.delay=0;a.speed=1.37}
  if(mode==='detour'){a.z=0;a.x=-2.5}
  return a
 })
 const obstacles=['detour','obstacle'].includes(mode)?[{x:0,z:0,radius:.5,vx:0,vz:0}]:[]
 return {mode,people,obstacles}
}
function simulate(input,frames=144){
 const {mode,obstacles}=input
 let people=structuredClone(input.people)
 const history=[]
 for(let f=0;f<frames;f++){
  const old=people
  people=old.map((a,i)=>{
   const {x,z,dx,dz,radius}=a
   const stop=f<a.delay||(mode==='brake'&&i===1&&f>=33&&f<80)||
    (mode==='pause'&&f>=38&&f<78)||(mode==='queue'&&f<65+i*3)
   const lane=['brake','queue','narrow','wait'].includes(mode)
   let speed=stop?0:a.speed,side=a.side,lateral=0
   const close=[...old,...obstacles].filter(b=>b!==a&&Math.hypot(b.x-x,b.z-z)<5)
   for(const b of close){
    const u=b.x-x,v=b.z-z,along=u*dx+v*dz,off=v*dx-u*dz
    const gap=radius+b.radius+.115
    if(along<0||along>Math.max(1.45,a.speed*1.5)||Math.abs(off)>gap+.18)continue
    const closing=a.speed-b.vx*dx-b.vz*dz
    if(closing<.15&&along>gap+.25)continue
    if(mode==='wait'&&i===1)continue
    if(lane){
     speed=Math.min(speed,Math.max(0,along-gap)*2.8)
    }else{
     // Latch a passing side until the conflict has cleared.
     side=side||((Math.abs(off)<.07)?1:-Math.sign(off))
     lateral=side*Math.max(Math.abs(lateral),Math.min(a.speed*.58,Math.max(0,gap+.15-Math.abs(off))*1.6))
     if(Math.abs(off)<gap)speed=Math.min(speed,Math.max(.1,along-gap)*2.5)
    }
   }
   if(!lateral&&Math.abs(a.vz*dx-a.vx*dz)<.035)side=0
   if(stop)lateral=0
   let vx=a.vx+cap(dx*speed-dz*lateral-a.vx,-.16,.16)
   let vz=a.vz+cap(dz*speed+dx*lateral-a.vz,-.16,.16)
   // Test against neighbours' predicted positions, including crossing paths.
   for(const b of close){
    const u=b.x-x,v=b.z-z,d=Math.hypot(u,v),limit=radius+b.radius+.035
    if(d>limit+1)continue
    const approach=((vx-b.vx)*u+(vz-b.vz)*v)/d
    const excess=approach-Math.max(0,d-limit)*3
    if(excess>0&&!(mode==='wait'&&i===1)&&!stop){
     if(lane||mode==='cross'){
      if(mode==='cross'&&i===1)continue
      const factor=cap(1-excess/Math.max(.01,(vx*u+vz*v)/d),0,1)
      vx*=factor;vz*=factor
     }else{vx-=excess*u/d;vz-=excess*v/d}
    }
   }
   if(stop&&Math.hypot(a.vx,a.vz)<.17)vx=vz=0
   const step=Math.hypot(vx,vz)/fps
   return {...a,x:x+vx/fps,z:z+vz/fps,vx,vz,side,dist:a.dist+step}
  })
  history.push(people)
 }
 return history
}
function metrics(input,h){
 let clearance=Infinity
 for(const frame of h)frame.forEach((a,i)=>{
  for(const b of [...frame.slice(0,i),...input.obstacles])clearance=Math.min(clearance,Math.hypot(a.x-b.x,a.z-b.z)-a.radius-b.radius)
 })
 const last=h.at(-1)
 return {clearance:+clearance.toFixed(4),minProgress:+Math.min(...last.map((a,i)=>(a.x-input.people[i].x)*a.dx+(a.z-input.people[i].z)*a.dz)).toFixed(3)}
}
module.exports={layout,simulate,metrics,modes}
if(require.main===module)for(const [i,m] of modes.entries())for(const n of i<7?[i===3?1:i===6?5:2]:[5,10,20]){
 const a=layout(m,n),h=simulate(a)
 console.log(m,n,metrics(a,h),i<7?h.at(-1).map(p=>[p.x.toFixed(1),p.z.toFixed(1)]):'')
}
