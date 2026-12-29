// Derive candidate events from an already compiled WitMotion track.
// The caller supplies the surface. No sound ID decisions here.
function collect(track,{actor,surface,pan=0}){
 if(!actor||!surface||!Number.isFinite(pan)||Math.abs(pan)>1)throw Error('actor, surface, pan')
 const {path,unit,waypoints,start}=track
 const events=[],hold_windows=[]
 for(const {id,action,end} of track.ranges){
  if(['flinch','cover'].includes(id)){hold_windows.push([action,end]);continue}
  const from=action-start,to=end-start
  const sinceLift=[0,0]
  let impact=false
  for(let i=from;i<to;i++){
   const {p}=track.pose(i)
   const a=Math.max(i-2,from),b=Math.min(i+2,to-1)
   const speed_mps=+(24*Math.abs(path[b].distance-path[a].distance)/(b-a)).toFixed(3)
   function emit(type,part,localX){
    const {frame,at,yaw}=waypoints[i],angle=yaw*Math.PI/180
    const d=(localX-path[i].hip)*unit
    const at_m=[at[0]+d*Math.sin(angle),at[1],at[2]+d*Math.cos(angle)].map(x=>+x.toFixed(4))
    events.push({frame,actor,type,surface,speed_mps,pan,motion:id,part,at_m})
   }
   if(id==='escape'&&p.key==='faceDown'&&!impact&&p.arms.every(l=>l.hand[1]>=-6)){
    emit('fall_impact','hands',(p.arms[0].hand[0]+p.arms[1].hand[0])/2)
    impact=true
   }
   if(id==='stop'){
    if(!impact&&path[i].support>=0){
     const s=path[i].support,leg=p.legs[s>>1],part=s%2?'toe':'heel'
     emit('brake_stop',(s<2?'R':'L')+'.'+part,leg[part][0])
     impact=true
    }
    continue
   }
   for(const [k,l] of p.legs.entries()){
    const part=l.heel[1]>l.toe[1]?'heel':'toe'
    if(l[part][1]<-1.5){sinceLift[k]++;continue}
    // Discard changes of support on the ground and incidental touches on a fall.
    if(sinceLift[k]>=2&&speed_mps>.25&&p.key!=='faceDown'&&
       (id!=='escape'||['walk','walkSlow','run','runPanic'].includes(p.key))){
     emit('foot_contact',(k?'L':'R')+'.'+part,l[part][0])
    }
    sinceLift[k]=0
   }
  }
 }
 return {fps:24,events,hold_windows}
}
module.exports={collect}
