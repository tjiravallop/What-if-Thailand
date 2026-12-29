// Targeted numerical regression. No playback or full render.
const assert=require('node:assert/strict'),fs=require('node:fs')
const {pairs,actor}=require('./test.cjs')
const baseline=require('./phase2-qa.json')
const {collect}=require('./contacts.cjs')
const results=[]
for(const pair of pairs){
 const track=WitMotion.compile(actor(pair))
 for(const [id,f,k] of [['flee',160,1],['escape',517,0]]){
  const old=baseline.find(r=>r.pair===pair&&r.id===id)
  assert.equal(old.frame,f)
  assert.equal(old.joint,k?18:13)
  const series=[]
  let drift=0
  for(let i=f-6;i<=f+4;i++){
   const {p}=track.pose(i),s=track.path[i]
   const feet=p.legs.flatMap(l=>[l.heel,l.toe])
   const points=WitMotion.joints(p).map(([x,y])=>[x+s.offset,y])
   series.push({points,feet:feet.map(([x])=>x+s.offset)})
   if(s.support>=0&&series.length>1)drift=Math.max(drift,Math.abs(series.at(-1).feet[s.support]-series.at(-2).feet[s.support])*track.unit)
  }
  function acc(i,j){
   const [a,b,c]=series.slice(i-2,i+1).map(row=>row.points[j])
   return Math.hypot(c[0]-2*b[0]+a[0],c[1]-2*b[1]+a[1])*track.unit
  }
  const target=acc(6,old.joint)
  const peak=Math.max(...series.slice(2).flatMap(({points},i)=>points.map((_,j)=>acc(i+2,j))))
  assert(target<old.acc && drift<1e-6)
  results.push({pair,id,frame:f,before:old.acc,after:+target.toFixed(6),nearbyPeak:+peak.toFixed(6),supportSlip:+drift.toFixed(6)})
 }
 if(pair===pairs[0]){
  const data=collect(track,{actor:'G03',surface:'landing_tile'})
  assert(data.events.some(e=>e.type==='brake_stop'))
  assert(data.events.some(e=>e.type==='fall_impact'))
  fs.writeFileSync(process.argv[2],JSON.stringify({pair,...data},null,2)+'\n')
 }
}
console.log(JSON.stringify(results,null,2))
