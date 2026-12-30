const {pairs}=require('./test.cjs')
require('./acting.js')
const recipes=require('./acting-recipes.json'),A=WitMotion
const assert=require('node:assert/strict')
const {collect}=require('./contacts.cjs')
const fs=require('node:fs')
function compile(recipe,pair,start=0,controls={}){
 return A.compile({pair,height:1.68,motionTrack:{at:[0,0,0],yaw:90,start,acting:{recipe,controls}}})
}
function measure(t){
 let prev,lastDelta,locked=0,slip=0,peak=0,seam=0,other=0,peakAt=[],cross=[]
 const scale=t.unit
 for(let i=0;i<t.path.length;i++){
  const {p}=t.pose(i),s=t.path[i]
  const pts=A.joints(p).map(([x,y,z])=>[x+s.offset,y,z])
  const feet=p.legs.flatMap(l=>[l.heel,l.toe]).map(([x,y])=>[x+s.offset,y])
  assert(pts.flat().every(Number.isFinite))
  // Inner torso capsule, excluding shoulders and hip. Sample forearm through wrist.
  for(const [k,l] of p.arms.entries()){
   const axis=p.neck.map((x,j)=>x-p.hip[j])
   const len2=axis.reduce((n,x)=>n+x*x,0)
   for(const w of [.25,.5,.75,1]){
    const v=l.hand.map((x,j)=>x*w+l.elbow[j]*(1-w)-p.hip[j])
    const q=v.reduce((n,x,j)=>n+x*axis[j],0)/len2
    if(q>.12&&q<.9&&Math.hypot(...v.map((x,j)=>x-q*axis[j]))*scale<.065){
     cross.push([i,k]);break
    }
   }
  }
  if(prev){
   const k=s.support
   if(k>=0){
    locked++
    slip=Math.max(slip,scale*Math.abs(feet[k][0]-prev.feet[k][0]))
    feet.forEach(([x,y],j)=>{
     if((j>>1)!==(k>>1)&&Math.max(Math.abs(y),Math.abs(prev.feet[j][1]))<1.5)
      other=Math.max(other,scale*Math.abs(x-prev.feet[j][0]))
    })
   }
   const delta=pts.map((v,k)=>v.map((x,j)=>x-prev.pts[k][j]))
   if(lastDelta)delta.forEach((v,k)=>{
    const acc=scale*Math.hypot(...v.map((x,j)=>x-lastDelta[k][j]))
    if(acc>peak){peak=acc;peakAt=[i,k]}
    if(t.ranges.slice(1).some(r=>i+t.start>=r.first-1&&i+t.start<=r.action+1))seam=Math.max(seam,acc)
   })
   lastDelta=delta
  }
  prev={pts,feet}
 }
 assert(locked>0&&slip<1e-6)
 const mm=x=>Math.round(10000*x)/10
 return {frames:t.path.length,locked,slip:mm(slip),other:mm(other),peak:mm(peak),peakAt,seam:mm(seam),cross}
}
module.exports={compile,recipes,pairs,measure}
if(require.main===module)F3Wardrobe.ready.then(()=>{
 const result=[],events=[]
 for(const [n,pair] of pairs.entries()){
  let start=0
  for(const r of recipes){
   const t=compile(r,pair,start)
   const report=measure(t)
   const data=collect(t,{actor:'ACT'+(n+1),surface:'landing_tile'})
   console.log(pair,r.id,JSON.stringify(report),data.events.map(e=>e.frame-start))
   result.push({pair,id:r.id,...report})
   events.push(...data.events)
   start=t.end
  }
 }
 if(process.argv[2]){
  const save=(name,obj)=>fs.writeFileSync(process.argv[2]+'/'+name+'.json',JSON.stringify(obj,null,2)+'\n')
  save('acting-qa',result)
  save('acting-events',{fps:24,events:events.sort((a,b)=>a.frame-b.frame),hold_windows:[]})
 }
})
