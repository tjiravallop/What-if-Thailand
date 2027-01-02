// Installed only in the isolated Terrain preview page.
function connectMotionC(profiles){
 const engine=window.WitTerrainPath
 const smooth=t=>t*t*(3-2*t)
 // The test stage ends precisely at the ankle target. Extend the visible
 // floor beyond both endpoints without moving any footstep or event.
 function compilePathTrack(cfg){
  const track=engine.compilePathTrack(cfg)
  const {segments}=track.built
  const pad=(seg,pt,yaw,sign)=>{
   const basis=WitTerrain.headingBasis(yaw)
   const edge=pt.map((v,k)=>v+sign*.42*basis.fwd[k])
   return {type:'flat',lengthM:.42,widthM:seg.widthM,basis,surface:seg.surface,
    startPt:sign<0?edge:pt,endPt:sign<0?pt:edge}
  }
  const first=segments[0],last=segments.at(-1)
  const pads=[pad(first,first.startPt,first.startYaw,-1),pad(last,last.endPt,last.endYaw,1)]
  return {...track,built:{...track.built,segments:[...segments,...pads]}}
 }
 function posePathFrame(track,f,eye){
  const row=track.rows[f]
  const running=row.gait==='run'
  const key=running?'run':'walk'
  const source=running?'09_01':row.gait==='brake'?'16_33':
   row.segmentType==='flat'?'02_02':'07_04'
  const profile=profiles[source]
  const phase=(row.support===-1?0:.5)+.5*row.phase
  const n=phase*profile.length,i=Math.floor(n)
  // Preserve every contact and the planner's clearance. Add the recorded
  // swing shape only inside the step, before the existing terrain IK.
  const lift=(profile[i%profile.length]*(1-(n-i))+profile[(i+1)%profile.length]*(n-i))
    *Math.sin(Math.PI*row.phase)**2
  const swing=row.swingWorld
  let result
  if(swing){
   const raised=[swing[0],swing[1]+lift,swing[2]]
   const rows=track.rows.slice()
   rows[f]={...row,swingWorld:raised,swingClearanceM:row.swingClearanceM+lift}
   result=engine.posePathFrame({...track,rows},f,eye)
  }else result=engine.posePathFrame(track,f,eye)
  const {p,relYaw,telemetry:t}=result
  const hold=track.rows.findIndex(r=>!r.swingWorld)
  const settle=hold<0?1:smooth(Math.max(0,Math.min(1,(hold-f)/12)))
  // Blend across gait boundaries, including out-of-order frame requests.
  const windowMean=gait=>{
   let sum=0
   for(let k=-4;k<=4;k++)
    if(track.rows[Math.max(0,Math.min(track.end-1,f+k))].gait===gait)sum+=5-Math.abs(k)
   return sum/25
  }
  const weight=settle*(1-.5*windowMean('turn'))
  const runMix=windowMean('run')
  const idle=F3Motion.project(relYaw,'idleBreath',0,rig,rig.sample('idleBreath',0),{elevation:0})
  for(let a=0;a<2;a++)p.arms[a]=idle.arms[a]
  const palm=applyNativeArms(p,relYaw,{key,phase,weight})
  if(runMix>0&&runMix<1){
   const alt=F3Motion.project(relYaw,'idleBreath',0,rig,rig.sample('idleBreath',0),{elevation:0})
   alt.neck=p.neck
   applyNativeArms(alt,relYaw,{key:running?'walk':'run',phase,weight})
   for(const [i,arm] of p.arms.entries())for(const joint of ['sh','elbow','hand'])
    for(let k=0;k<3;k++)arm[joint][k]+=(alt.arms[i][joint][k]-arm[joint][k])*(running?1-runMix:runMix)
  }
  p.palm=(...args)=>{t.palms++;palm(...args)}
  for(const leg of p.legs){
   leg.layer=Math.min((leg.knee[2]+leg.foot[2]+leg.h[2])/3-6,(p.hip[2]+p.neck[2])/2-1)
  }
  Object.assign(t,{source,phase,weight,lift,palms:0,support:row.support,step:row.stepIdx})
  return result
 }
 window.WitTerrainPath=Object.freeze({...engine,compilePathTrack,posePathFrame})
}
