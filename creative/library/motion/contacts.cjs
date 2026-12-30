// Derive candidate events from an already compiled WitMotion track.
// The caller supplies the surface. No sound ID decisions here.
function collect(track,{actor,surface,pan=0}){
 if(!actor||!surface||!Number.isFinite(pan)||Math.abs(pan)>1)throw Error('actor, surface, pan')
 if(track.master)return masters(track,actor,surface,pan)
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
   if(id==='stop'||id==='f3.brake'){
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
// Terrain owns the samples. Accept a constant patch or sample by the actual contact.
function collectWithTerrain(track,opts){
 const data=collect(track,opts)
 let last=-Infinity
 data.events=data.events.filter(e=>{
  if(!track.acting)return true
  e.foot=e.part[0]
  if(e.type!=='foot_contact')return true
  if(e.frame-last<4)return false
  last=e.frame
  return true
 })
 if(opts.terrain!=null)for(const e of data.events){
  const patch=typeof opts.terrain==='function'?opts.terrain({...e,at_m:[...e.at_m]}):opts.terrain
  if(patch==null)continue
  if(typeof patch!=='object'||Array.isArray(patch))throw Error('Invalid terrain')
  for(const [key,v] of Object.entries(patch)){
   const valid=key==='step_index'?v===null||Number.isInteger(v):
    key==='terrain_segment'?['flat','stair_down','stair_up','ramp_up','ramp_down','platform','train_floor','landing'].includes(v):
    ['ground_height','slope_angle'].includes(key)&&Number.isFinite(v)
   if(!valid)throw Error('Invalid terrain '+key)
   e[key]=v
  }
 }
 return data
}
module.exports={collect:collectWithTerrain}

function masters({path,samples,ranges,start},actor,surface,pan){
 const events=[],hold_windows=[],air=[0,0]
 let lastStep=-Infinity
 for(const {id,first,action,end} of ranges){
  if(id==='f3.idleBreath')hold_windows.push([action,end])
  let impact=false
  for(let frame=first;frame<end;frame++){
   const i=frame-start,row=path[i],m=samples[i].m
   const a=Math.max(0,i-2),b=Math.min(path.length-1,i+2)
   const speed_mps=+(24*Math.abs(path[b].distance-path[a].distance)/(b-a)).toFixed(3)
   function emit(type,k){
    const foot=k<2?'R':'L',part=foot+(k%2?'.toe':'.heel')
    const at_m=row.contacts[k].map(x=>+x.toFixed(4))
    events.push({frame,actor,type,surface,speed_mps,pan,motion:id,foot,part,at_m})
   }
   const ys=row.markers.map(p=>p.y),ground=Math.max(...ys)
   if(!impact&&id==='f3.brake'&&frame>=Math.ceil((first+action)/2)&&ground>=-2){
    emit('brake_stop',ys.indexOf(ground))
    impact=true
   }
   if(!impact&&id==='f3.turn'&&m.face<.85&&row.support===1){
    emit('turn_pivot',row.support)
    impact=true
   }
   for(let j=0;j<2;j++){
    const k=2*j+Number(ys[2*j+1]>=ys[2*j])
    if(ys[k]<-3){air[j]++;continue}
    if(air[j]>=2&&['f3.walk','f3.run'].includes(id)&&speed_mps>.25&&frame-lastStep>=4){
     emit('foot_contact',k)
     lastStep=frame
    }
    air[j]=0
   }
  }
 }
 return {fps:24,events,hold_windows}
}
// Explicit opt-in for pre-pivot selectors. Never emit both types.
module.exports.forAudio04=data=>({...data,events:data.events.map(e=>
 e.type==='turn_pivot'?{...e,type:'scuff',source_type:e.type}:e)})
