require('../setup.cjs')
const ids=['W05/T05','02/02A','07/07A','01/01A','03/03A']
const {layout,simulate}=require('./flow.cjs')
const smooth=x=>(x=Math.min(1,Math.max(0,x)),x*x*(3-2*x))
const rad=Math.PI/180
function plan(input,frames=144,listener=[0,1.6,4],surface='landing_tile'){
 const history=simulate(input,frames),events=[]
 let maxSlip=0,locks=0,maxCorrection=0
 const tracks=input.people.map((a,index)=>{
  const pair=ids[index%ids.length],run=input.mode==='panic'
  const id=run?'f3.run':'f3.walk'
  const pose=(id,u)=>F3Scenes.project(F3Scenes.sample(id,u,pair),90).list[0].p
  const idle=pose('f3.idleBreath',0)
  const unit=a.h/(Math.abs(idle.face[1])+34*idle.limbWidth)
  const cycle=F3Scenes.sample(id,0,pair).cast[0].m.cycleTravel*.5*unit
  let yaw=Math.atan2(a.dx,a.dz)
  const samples=history.map((frame,i)=>{
   const r=frame[index],speed=Math.hypot(r.vx,r.vz)
   const delta=Math.atan2(r.vx,r.vz)-yaw
   if(speed>.14)yaw+=Math.max(-.13,Math.min(.13,Math.atan2(Math.sin(delta),Math.cos(delta))))
   const phase=(a.phase+r.dist/cycle)%1
   const p=pose(id,phase)
   // A stopped actor settles into the existing idle pose.
   const w=smooth(speed/(run?1.5:.66))
   if(w<1){
    const joints=WitMotion.joints(pose('f3.idleBreath',i/58%1))
    WitMotion.joints(p).forEach((v,k)=>v.forEach((x,j)=>v[j]=joints[k][j]+w*(x-joints[k][j])))
   }
   const sin=Math.sin(yaw),cos=Math.cos(yaw),hip=p.hip[0]
   const point=v=>[r.x+unit*((v[0]-hip)*sin-v[2]*cos),r.z+unit*((v[0]-hip)*cos+v[2]*sin)]
   const legs=p.legs.map(l=>{
    const key=l.heel[1]>l.toe[1]?'heel':'toe'
    return {key,ground:l[key][1]>=-1.5,heel:point(l.heel),toe:point(l.toe),dx:0,dz:0}
   })
   return {r,speed,yaw,sin,cos,p,hip,legs,phase}
  })
  // One anchor for each contiguous ground interval. Pin either heel or toe,
  // distributing the approach and departure correction over swing frames.
  for(let k=0;k<2;k++){
   let air=0
   for(let i=0;i<frames;){
    const start=i
    if(!samples[i].legs[k].ground){air++;i++;continue}
    while(i<frames&&samples[i].legs[k].ground)i++
    // Roll around the quieter marker; a large displacement requires a new
    // placement rather than stretching the leg back to a stale contact.
    let part=samples[start].legs[k].key
    const spread=(key,j)=>Math.hypot(...samples[j].legs[k][key].map((x,m)=>x-samples[start].legs[k][key][m]))
    for(let j=start+1;j<i;j++){
     if(Math.min(spread('toe',j),spread('heel',j))>.145){
      for(let m=j;m<Math.min(i,j+3);m++){
       const foot=samples[m].legs[k]
       foot.ground=false;foot.lift=.035*Math.sin((m-j+1)*Math.PI/4)
      }
      i=j;break
     }
    }
    const score=key=>Math.max(...samples.slice(start,i).map((_,j)=>spread(key,start+j)))
    part=score('toe')<score('heel')?'toe':'heel'
    const anchor=[0,1].map(m=>samples.slice(start,i).reduce((n,s)=>n+s.legs[k][part][m],0)/(i-start))
    const contact=samples[start]
    if(air>=2&&contact.speed>.25){
     const at_m=[anchor[0],0,anchor[1]]
     events.push({actor:a.id,frame:start,motion:id,type:'foot_contact',surface,part:(k?'L':'R')+'.'+part,
      foot:k?'L':'R',speed_mps:contact.speed,at_m,distance_m:Math.hypot(...at_m.map((v,j)=>v-listener[j])),
      pan:Math.tanh((at_m[0]-listener[0])/4)})
    }
    air=0
    for(let j=start;j<i;j++){
     const leg=samples[j].legs[k]
     leg.dx=anchor[0]-leg[part][0];leg.dz=anchor[1]-leg[part][1]
     leg.lock=part
     maxCorrection=Math.max(maxCorrection,Math.hypot(leg.dx,leg.dz))
     if(j>start){
      locks++
      const prev=samples[j-1].legs[k]
      maxSlip=Math.max(maxSlip,Math.hypot(leg[part][0]+leg.dx-prev[part][0]-prev.dx,leg[part][1]+leg.dz-prev[part][1]-prev.dz))
     }
    }
   }
   for(let i=0;i<frames;i++){
    const leg=samples[i].legs[k]
    if(leg.lock)continue
    for(const dir of [-1,1])for(let d=1;d<=2;d++){
     const other=samples[i+dir*d]?.legs[k]
     if(other?.lock){leg.dx+=other.dx*(3-d)/3;leg.dz+=other.dz*(3-d)/3;break}
    }
   }
  }
  return {pair,unit,samples}
 })
 events.sort((a,b)=>a.frame-b.frame)
 const last={}
 const unique=events.filter(e=>{
  if(e.frame-(last[e.actor]??-10)<4)return false
  last[e.actor]=e.frame;return true
 })
 return {tracks,history,events:unique,maxSlip,maxCorrection,locks}
}
function draw(track,i,g){
 const {unit,samples}=track,s=samples[i],{yaw,p,sin,cos,hip}=s
 // Project profile pose around the hip without advancing its clock.
 const joints=WitMotion.joints(p),restore=joints.map(v=>[...v])
 const saved=[p.head,p.yaw]
 try{
  for(const [k,l] of p.legs.entries()){
   const {dx,dz}=s.legs[k]
   for(const v of [l.knee,l.heel,l.toe,l.foot]){
    const factor=(v===l.knee?.5:1)/unit
    v[1]-=(s.legs[k].lift||0)*factor;v[0]+=(dx*sin+dz*cos)*factor;v[2]+=(-dx*cos+dz*sin)*factor
   }
  }
  for(const v of joints){
   const x=v[0]-hip,z=v[2]
   v[0]=x*sin-z*cos;v[2]=x*cos+z*sin
  }
  p.head=p.yaw=yaw
  return WitMotion.paint(g,p,'worry',0)
 }finally{
  joints.forEach((v,k)=>v.splice(0,3,...restore[k]))
  ;[p.head,p.yaw]=saved
 }
}
module.exports={plan,draw}
