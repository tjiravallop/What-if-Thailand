// Exercise existing native waypoint keys and the existing F3 sequence bridge.
// No new motion definitions. X axis represents forward on the flat test strip.
const assert=require('node:assert/strict')
const {pairs}=require('./test.cjs')
const cues=[
 {frame:0,motion:'walk',cycles:1},
 {frame:26,motion:'run',cycles:2,blend:9},
 {frame:68,motion:'stop',blend:8},
 {frame:102,motion:'turn',blend:8}]
function measure(pair){
 const rig=F3Wardrobe.bind(...pair.split('/'))
 const profile=rig.sample('walk',0).profileSpec.id
 const seq=F3Rig.sequence({duration:138/24,timeline:cues.map(c=>({
  motion:c.motion==='stop'?'brake':c.motion,time:c.frame/24,cycles:c.cycles||1,blend:(c.blend||0)/24
 }))},rig.options)
 const points=[...cues,{motion:'turn',frame:137}].map(({frame,motion},i)=>({
  frame,at:[0,0,0],yaw:i===4?270:90,autoYaw:false,motion,u0:0,u1:1,u:i===4?1:0
 }))
 const frames=[]
 const mm=1700/(Math.abs(rig.sample('idleBreath',0).ear.y)+68)
 for(let f=0;f<138;f++){
  const st=OneSceneCore.evalActorPath(points,f,24)
  const p=P9.pose({pair,angle:st.yaw,motion:st.motion,turn:0},f/24,st.u)
  const {m,root,sign}=seq.sample(f/24)
  const rel=m=>[m.ear,...m.leg.map(l=>l.ankle),...m.arm.map(l=>l.wrist)]
    .map(q=>[q.x-m.hip.x,q.y-m.hip.y])
  frames.push({native:rel(p.m),bridge:rel(m),key:p.key,
   pivot:root+sign*(m.face??1)*m.leg[0].toe.x,yaw:st.yaw})
 }
 const jump=(i,key)=>Math.max(...frames[i][key].map(([x,y],k)=>{
  const [a,b]=frames[i-1][key][k]
  return Math.hypot(x-a,y-b)*mm
 }))
 const cuts=cues.slice(1).map(c=>{
  const i=c.frame
  const peak=key=>+Math.max(...Array.from({length:c.blend+2},(_,j)=>jump(i+j,key))).toFixed(2)
  return {frame:i,key:frames[i].key,nativePeakMm:peak('native'),bridgePeakMm:peak('bridge')}
 })
 const pivot=frames.slice(110).map(s=>s.pivot)
 const drift=(Math.max(...pivot)-Math.min(...pivot))*mm
 assert.deepEqual([...new Set(frames.map(s=>s.key))],['walk','run','brake','turn'])
 assert.equal(frames.at(-1).yaw,270)
 assert(Number.isFinite(drift))
 return {pair,profile,cuts,turnPivotRangeMm:+drift.toFixed(3)}
}
console.log(JSON.stringify(pairs.map(measure),null,2))
