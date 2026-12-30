// Read-only, random-access EP001 cue sampler. Does not create a camera or start playback.
const check=(ok,label)=>{if(!ok)throw Error('EP001 '+label)}
function interpolate(keys,f){
 const i=keys.findIndex(([x])=>x>=f)
 if(i<0)return keys.at(-1)[1]
 if(!i)return keys[0][1]
 const [x,y]=keys[i-1],[z,w]=keys[i]
 return y+(w-y)*(f-x)/(z-x)
}
export function prepare(plan,timing={}){
 check(plan.fps===24&&plan.shots.length===49,'wrong edit')
 // Timing uses global frames. Marks map an authored channel beat to a measured beat.
 const edits=new Map()
 for(const [id,t] of Object.entries(timing)){
  const take=plan.takes[id]
  check(take?.voiceBudgetFrames>0,id+' silent or unknown')
  const {start,end,marks={}}=t
  check(Number.isInteger(start)&&Number.isInteger(end)&&start>=take.f0&&end<=take.f1+1&&end>start,id+' outside take')
  const pause=id==='V51_S48'?12:0
  check(end-start-pause<=take.voiceBudgetFrames,id+' voice budget')
  if(id==='V51_S03')check(end<=204,'preserve horn gap')
  if(id==='V51_S27')check(end<=1723,'preserve static')
  if(id==='V51_S45')check(end<=2940,'preserve clip')
  if(id==='V51_S34')check(t.bangChak===2064&&start<=2064&&end>2064,'PA anchor')
  if(pause)check(start<3120&&end>3132&&t.pauseStart===3120&&t.resume===3132,'pause or คุณ')
  const mapping={...marks}
  if(id==='V51_S06'){
   check(end>=289&&end<359,'fold after ที่เดิมเลย')
   mapping[353]=end
  }
  for(const [key,b] of Object.entries(mapping)){
   const a=Number(key),s=plan.shots.find(x=>x.start<=a&&a<x.end)
   check(s?.takeId===id&&Number.isInteger(b)&&s.start<b&&b<s.end-1,id+' cut conflict')
   check(s.audioEvents.some(e=>e.frame===a&&e.flexible)&&!['S19','S20','S21','S46'].includes(s.id),id+' locked beat '+key)
   edits.set(a,b)
  }
 }
 const shots=plan.shots.map(s=>{
  const audioEvents=s.audioEvents.map(e=>({...e,frame:edits.get(e.frame)??e.frame}))
  const named=Object.keys(s.keys).map(Number)
  const beats=[...new Set([s.start,s.end-1,...named,...s.audioEvents.map(e=>e.frame),
    ...Object.values(s.channels).flat().map(k=>k[0])])].sort((a,b)=>a-b)
  const remap=beats.map(f=>[edits.get(f)??f,f])
  check(remap.every(([f],i)=>!i||f>remap[i-1][0]),s.id+' reordered beat')
  if(s.id==='S11'&&timing[s.takeId])check(timing[s.takeId].end<=audioEvents[0].frame,'voice must end before impact')
  return {...s,audioEvents,remap}
 })
 function sample(f){
  check(Number.isInteger(f)&&f>=0&&f<plan.totalFrames,'frame range')
  const shot=shots.find(s=>f<s.end),r=shot.replay
  const source=r&&f>=r.start&&f<r.end?{shot:r.sourceShot,frame:Math.min(r.last,r.first+f-r.start),flip:false}:null
  const clock=interpolate(shot.remap,f)
  const channels=Object.fromEntries(Object.entries(shot.channels).map(([id,keys])=>[id,interpolate(keys,clock)]))
  const actors=source||channels.black===1?[]:shot.actors.filter(a=>shot.id!=='S02'||(a.actorId==='CAM'?f<62:a.actorId==='HERO'))
  return {shotId:shot.id,takeId:shot.takeId,frame:f,source,channels,actors,
   phase:(clock-shot.start)/(shot.end-shot.start-1),key:shot.keys[f]??null,
   g03:plan.g03Route[f-1032]??null,propMotion:shot.propMotion??{},
   audioEvents:shot.audioEvents.filter(e=>e.frame===f)}
 }
 return {sample,shots,routeSegments:[plan.g03Route.slice(0,132),plan.g03Route.slice(132)]}
}
