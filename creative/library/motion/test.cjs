const {T}=require('./setup.cjs')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const A=WitMotion,core=OneSceneCore
const pairs=['W05/T05','02/02A','07/07A']
const clips='freeze flinch retreat flee glance stop cover escape'.split(' ').map((id,i)=>({id,blend:i?8:0}))
function actor(pair){
 return {id:pair,type:'p9',pair,height:1.7,motionTrack:{at:[0,0,0],yaw:90,clips}}
}
module.exports={actor,pairs,clips}
if(require.main===module)F3Wardrobe.ready.then(()=>{
 const result=[]
 assert.throws(()=>A.compile(actor('05/Z05')))
 assert.throws(()=>A.compile({...actor(pairs[0]),motionTrack:{at:[0,0,0],clips:[{id:'unknown'}]}}))
 assert.equal(core.evalActorPath([{frame:0,at:[0,0,0],motion:'stop'}],0).motion,'stop')
 for(const pair of pairs){
  const cfg=actor(pair),track=A.compile(cfg)
  const {facade,payload}=A.prepare({scene:{actors:[cfg]}})
  const active=payload.scene.actors[0],world=new T.Scene()
  const bound=facade.bindActor(T,world,active)
  assert.equal(cfg.waypoints,undefined)
  const point=f=>core.evalActorPath(active.waypoints,f,24)
  const probe=f=>{
   const st=point(f)
   bound.update(f,[st.at[0],1,5],st)
   assert.equal(bound.mesh.visible,true)
   return bound.mat.map.image.toBuffer('image/png')
  }
  const first=probe(13)
  let last,delta
  for(const range of track.ranges){
   const row={pair,...range,contacts:0,slip:0,otherSlip:0,rawSlip:0,acc:0,seam:0}
   for(let i=range.first;i<range.end;i++){
    const {p}=track.pose(i),s=track.path[i],x=point(i).at[0]/track.unit-s.hip
    const joints=A.joints(p).map(v=>[v[0]+x,v[1]])
    const markers=p.legs.flatMap(l=>[l.heel,l.toe])
    const soles=markers.map(v=>v[0]+x)
    const heights=markers.map(v=>Math.abs(v[1]))
    assert(joints.flat().every(Number.isFinite))
    if(s.support>=0){
     const k=s.support
     row.contacts++
     // Report the opposite foot independently, including deliberate widening.
     for(let k=0;k<4;k++)if((k>>1)!==(s.support>>1)&&heights[k]<=1.5&&last.heights[k]<=1.5)
      row.otherSlip=Math.max(row.otherSlip,Math.abs(soles[k]-last.soles[k])*track.unit)
     const slip=soles[k]-last.soles[k]
     row.slip=Math.max(row.slip,Math.abs(slip)*track.unit)
     row.rawSlip=Math.max(row.rawSlip,Math.abs(slip+s.raw-(x-last.x))*track.unit)
    }
    if(last){
     const d=joints.map(([a,b],k)=>[a-last.joints[k][0],b-last.joints[k][1]])
     if(delta)for(const [k,[dx,dy]] of d.entries()){
      const acc=Math.hypot(dx-delta[k][0],dy-delta[k][1])*track.unit
      if(acc>row.acc)Object.assign(row,{acc,frame:i,joint:k})
      if(i<=range.action+1)row.seam=Math.max(row.seam,acc)
     }
     delta=d
    }
    last={joints,soles,x,heights}
   }
   assert(row.contacts>0&&row.slip<1e-6)
   const mid=Math.floor((range.action+range.end)/2)
   assert(probe(mid).length>4000)
   for(const view of [0,45,135,180,225,270,315])assert(A.joints(track.pose(mid,view).p).flat().every(Number.isFinite))
   result.push(row)
  }
  assert.deepEqual(first,probe(13))
  bound.update(track.end,[0,1,5],point(track.end))
  assert(!bound.mesh.visible)
 }
 console.log(JSON.stringify(result,(_,v)=>typeof v==='number'?+v.toFixed(6):v,2))
})
