const split=require('../interaction/expression.cjs')
const clamp=(x,m)=>Math.min(m,Math.max(-m,x))
// Inputs in world metres. Projection must include the shot camera and screen flips.
function gaze(body,actor,startFrame,eye,target,facing,project,extent,blink=[]){
 if(![eye,target].every(a=>a.length===3&&a.every(Number.isFinite))||
    !Number.isFinite(facing)||extent.length!==2||!extent.every(v=>Number.isFinite(v)&&v>0))
  throw Error('World points, yaw and positive gaze extents required')
 const dx=target[0]-eye[0],dz=target[2]-eye[2]
 const angle=Math.hypot(dx,dz)>1e-9?Math.atan2(dx,dz)-facing*Math.PI/180:0
 const yaw=clamp(Math.atan2(Math.sin(angle),Math.cos(angle))*180/Math.PI,120)
 const origin=project(eye),point=project(target)
 const screen=extent.map((v,i)=>clamp((point[i]-origin[i])/v,1))
 return split({...body,gazeTarget:yaw},actor,startFrame,screen,blink)
}
module.exports=gaze
