const {pairs}=require('../test.cjs')
require('../acting.js')
require('../emotional/body.js')
const catalog=require('../emotional/catalog.json'),{collect}=require('../contacts.cjs')
const rows=require('./recipes.json'),N=96,rad=Math.PI/180,idle='f3.idleBreath'
const smooth=x=>(x=Math.min(1,Math.max(0,x)),x*x*(3-2*x))
const cache=new Map()
function track(pair,kind,delay,emotion,tempo){
 const key=JSON.stringify([pair,kind,delay,emotion,tempo])
 if(cache.has(key))return cache.get(key)
 const cfg={pair,height:1.68,motionTrack:{at:[0,0,0],yaw:90}}
 const beat=(id,duration,anticipation=0,cycles=1)=>({id,duration,anticipation,cycles,recovery:0})
 let beats
 if(kind==='turn')cfg.motionTrack.clips=[{id:idle,frames:delay},{id:'f3.turn',frames:32,blend:6},{id:idle,frames:N-delay-44,blend:6}]
 else{
  if(kind==='walk')beats=[beat(idle,5+delay),beat('f3.walk',72-delay,6,3),beat(idle,6,7)]
  else if(kind==='stop')beats=[beat('f3.walk',25),beat('stop',18+delay,6),beat('talk',40-delay,7)]
  else if(kind==='run'){
   const n=68-delay-tempo
   beats=[beat(idle,delay+8),beat('flinch',9+tempo,4),beat('flee',n,7)]
  }else beats=[beat(idle,10),beat(kind==='idle'?idle:kind,56,6),beat(idle,18,6)]
  cfg.motionTrack.acting={recipe:{beats}}
  if(emotion){
   const [e,start,len]=emotion
   const cue=(emotion,n)=>({emotion,bodyAction:catalog[emotion][0],actingStyle:'Cinematic',gazeTarget:null,
    intensity:emotion==='Neutral'?0:82,onsetFrames:4,holdFrames:n-10,releaseFrames:6})
   cfg.motionTrack.body={catalog,cues:[cue('Neutral',start),cue(e,len),cue('Neutral',N-start-len)]}
  }
 }
 const t=WitMotion.compile(cfg)
 if(t.end!==N)throw Error(key+' '+t.end)
 cache.set(key,t)
 return t
}
function compile(row,seed=17,attachment=null){
 const [id,title,,gap,delay,kinds]=row,n=+id.slice(1)
 if(gap<.44||gap>3||delay<0)throw Error('Unsafe spacing or delay')
 const actors=kinds.map((kind,j)=>{
  const pair=[...pairs,'01/01A','03/03A'][j]
  const variation=(seed*13+j*7)%9
  const lag=j*delay+(n===12&&j?variation%3:0)
  let emotion=null
  if(n===5)emotion=j?['Fear',16+lag,38]:['Angry',16,38]
  if(n===8&&j)emotion=['Suspicious',32+lag,28]
  if(n===10)emotion=[j?'Surprise':'Shock',22+lag,28]
  if(kind==='run')emotion=[j===1?'Suspicious':'Fear',11+lag,18]
  const t=track(pair,kind,n===6?16+lag:lag,emotion,n===12?variation:0)
  const dist=t.path.at(-1).distance
  let sign=j?-1:1,x=-sign*gap/2,z=0,yaw=sign*90
  if(n===1){x=-sign*dist/2;z=(j-.5)*gap}
  if(n===2){x=-j*gap;yaw=90}
  if(n===3||n===11){x=j*.52;z=(j-.5)*gap;yaw=90}
  if(n===4)x-=sign*t.path[52].distance
  if(n===6||n===8)yaw=90
  if(n===9){x=j?0:-dist*.5;z=0;yaw=j?-90:90-Math.asin(gap/(dist*.5))/rad}
  if(n===12){x=(j-2)*.71;z=(j-2)*gap;yaw=j<2?-90:90}
  const actor='ABCDE'[j]
  const world=d=>[x+Math.sin(yaw*rad)*d,0,z+Math.cos(yaw*rad)*d]
  const events=collect(t,{actor,surface:'landing_tile'}).events.map(e=>({...e,at_m:world(e.at_m[0]),foot:e.part[0]}))
  return {actor,pair,lag,kind,t,world,yaw,events,emotion}
 })
 // Reject unsafe lane plans before playback.
 for(let i=0;i<N;i++)for(const [j,a] of actors.entries())for(const b of actors.slice(0,j)){
  const x=a.world(a.t.path[i].distance),y=b.world(b.t.path[i].distance)
  if(Math.hypot(x[0]-y[0],x[2]-y[2])<.44)throw Error('Personal space at frame '+i)
 }
 function sample(frame){
  const people=actors.map(a=>{
   const {t}=a,s=t.path[frame],at=a.world(s.distance),yaw=a.yaw-(s.angle||0)
   const {p,face}=t.pose(frame,a.yaw<0?270:90)
   const sign=Math.sin(yaw*rad)<0?-1:1
   const origin=t.master?p.hip[0]:s.hip*sign
   const point=v=>[at[0]+(v[0]-origin)*t.unit,-v[1]*t.unit,at[2]+v[2]*t.unit]
   return {...a,p,at,yaw,face,origin,point,frame,sign}
  })
  const [a,b]=people
  const mutual=[4,5,7,10].includes(n)||n===6&&frame>=70
  for(const [i,u] of people.entries()){
   const other=i?a:b
   if(mutual||n===11&&i&&frame>=10&&frame<30){
    const target=Math.atan2(other.at[0]-u.at[0],other.at[2]-u.at[2])/rad
    u.target=target
    u.p.head=target*rad
   }
  }
  let anchor
  if(n===7||n===8){
   anchor=n===7?[0,1.18,0]:b.point(attachment?attachment.anchors(b.p).rightShoulder:b.p.arms[0].sh)
   // Two-link solve, reach limited by actual arm length.
   for(const [j,u] of (n===7?people:[a]).entries()){
    const w=n===7?smooth((frame-(j?26:8))/18)*(1-smooth((frame-(j?76:56))/16)):
     smooth((frame-12)/20)*(1-smooth((frame-36)/14))
    if(!w)continue
    const arm=u.p.arms[j],{sh,elbow,hand}=arm
    const sub=(a,b)=>a.map((x,i)=>x-b[i]),norm=a=>Math.hypot(...a)
    const l=norm(sub(sh,elbow)),r=norm(sub(elbow,hand)),unit=u.t.unit
    const end=[u.origin+(anchor[0]-u.at[0])/unit,-anchor[1]/unit,(anchor[2]-u.at[2])/unit]
    const delta=sub(end,sh),d=Math.min(l+r-.001,norm(delta)),axis=delta.map(x=>x/norm(delta))
    const q=(l*l-r*r+d*d)/(2*d),h=Math.sqrt(Math.max(0,l*l-q*q))
    const perp=axis.map((x,i)=>Number(i===1)-axis[1]*x)
    for(let k=0;k<3;k++){
     elbow[k]+=w*(sh[k]+axis[k]*q+h*perp[k]/norm(perp)-elbow[k])
     hand[k]+=w*(sh[k]+axis[k]*d-hand[k])
    }
    u.contact=u.point(hand)
   }
  }
  return {people,anchor}
 }
 return {id,title,actors,sample}
}
module.exports={compile,rows,N}
