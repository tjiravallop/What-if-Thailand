// Share the exact Stage layout checks with studio plan. Automatic stride and
// camera clearance get a second pass in the renderer after P9 calibration.
const layout=require('./bts_layout.js'), world=require('./world_motion.js')
function preflight(q) {
  // For paths without explicit stride, only root positions are authoritative
  // here. Use body height as a provisional cycle; discard the feet below.
  const sample=world.compile({frames:q.frames,actors:q.actors.map(a=>({
    ...a,motion:a.waypoints?a.motion:'idle',strideM:a.strideM??a.height
  }))})
  const states=Array.from({length:q.frames},(_,f)=>sample(f))
  for(const row of states) row.forEach((p,i)=>{
    p.height=q.actors[i].height
    if(q.actors[i].waypoints&&!q.actors[i].strideM) delete p.feet
  })
  const keys=q.stage.camera
  const provisional=q.actors.some(a=>a.waypoints&&!a.strideM)
  // Never use provisional phase for clearance on gait-synced POV.
  const sync=['walk','run','gait'].includes(keys.shake)
  const plan=keys.preset && !(provisional && sync)
    ? require('./camera_motion.js').compile({camera:keys,frames:q.frames},f=>states[f])
    : null
  let last
  for(let f=0;f<q.frames;f++) {
    const camera=plan?.(f)
    layout.check(q,states,f,camera?.key.eye,last,camera?.hideActor)
    last=camera?.key.eye
  }
  // Straight key segments (including smoothstep) cover the same swept volume.
  // The stage checks synchronized leaves, POV, camera shake and actor positions.
  if(Array.isArray(keys)) {
    const empty={...q,actors:[],stage:{...q.stage,doors:undefined}}
    const rows=Array.from({length:q.frames},()=>[])
    for(let i=0;i<keys.length;i++) {
      const eye=keys[i].eye
      // Ignore moving leaves on this static-only check. They are tested with
      // the actual eye every frame in the Stage worker.
      layout.check(empty,rows,keys[i].f,eye,keys[Math.max(0,i-1)].eye,undefined,true)
    }
  }
}
module.exports=preflight
if(require.main===module) {
  try {preflight(JSON.parse(require('fs').readFileSync(0,'utf8')))}
  catch(e) {console.error(e.message);process.exitCode=1}
}
