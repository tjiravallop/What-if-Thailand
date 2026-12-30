// Vertical torso capsules. Project along the horizontal facing axis for the side-view fixture.
const {rows,compile,N}=require('./stage.cjs')
const assert=require('node:assert/strict')
F3Wardrobe.ready.then(()=>{
 const result=[]
 for(const row of rows){
  const scene=compile(row)
  let min=Infinity,frame=0,peak=0,previous
  for(let f=0;f<N;f++){
   const {people}=scene.sample(f)
   const bodies=people.map(a=>{
    const offset=a.point(a.p.neck)[0]-a.at[0]
    return [0,.25,.5,.75,1].map(w=>[a.at[0]+w*offset,a.at[2]])
   })
   for(const [j,b] of bodies.entries())for(const a of bodies.slice(0,j)){
    for(const x of a)for(const y of b){
     const d=Math.hypot(x[0]-y[0],x[1]-y[1])
     if(d<min){min=d;frame=f}
    }
   }
   const now=people.map(a=>a.p.arms.map(l=>a.point(l.hand)))
   if(previous)for(const [j,hands] of now.entries())for(const [k,v] of hands.entries()){
    peak=Math.max(peak,Math.hypot(...v.map((x,l)=>x-previous[j][k][l])))
   }
   previous=now
  }
  result.push({id:scene.id,minTorsoAxis_m:+min.toFixed(4),frame,maxHandTravel_m:+peak.toFixed(4)})
 }
 console.log(JSON.stringify(result,null,2))
 assert(result.every(a=>a.minTorsoAxis_m>.32))
})
