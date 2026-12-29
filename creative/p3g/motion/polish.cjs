// Local P9 pose overrides, independent of the OneScene camera.
const {touch}=require('./v4.cjs')
const smooth=t=>{t=Math.max(0,Math.min(1,t));return t*t*(3-2*t)}
const mix=(a,b,u)=>a+(b-a)*u
const pulse=(f,start,end)=>Math.sin(Math.PI*Math.max(0,Math.min(1,(f-start)/(end-start))))**2

// Measured in the existing projected Stage preview. Hold both screen axes on stance.
const deck=x=>327-47*(x-.72)
const contacts=[
 // frame, stance, world X, lateral foot offset in preview pixels
 [1164,-1,2.15,-10],[1176,1,1.62,10],[1190,-1,1.18,-10],
 [1200,1,.82,11],[1208,-1,.74,1],[1216,1,.90,-13],[1222,-1,.80,13]]
function board(f,X){
 const i=contacts.findLastIndex(row=>f>=row[0])
 const [start,side,x,u]=contacts[i]
 const [, ,prev,v]=contacts[i-1]||[0,0,2.56,10]
 const [end,,next,w]=contacts[i+1]||[1224,0,prev,v]
 const t=contacts[i+1]?(f-start)/(end-start):0,s=smooth((t-.06)/.89)
 const lift=(i===1?16:i>=3?5:10)*pulse(t,.06,.95)
 const fixed=[X+u,deck(x)]
 const swing=[X+mix(v,w,s),deck(mix(prev,next,s))-lift]
 return {i,phase:t,side,fixed,swing}
}
function balance(f,foot,car){
 const {i,phase,side}=foot
 const settle=pulse(phase,0,.55)
 const weight=pulse(phase,0,1)
 if(car) return [side*3.4*weight*(1-smooth((f-1200)/15)),4+2*settle-2*weight]
 const brake=smooth((f-1119)/8)*(1-smooth((f-1128)/10))
 const recover=smooth((f-1154)/7)
 const travel=i===9?0:1
 return [(foot.fixed[0]-foot.root)*weight*.16*travel-2.5*brake,
         7+travel*(2*settle-1.6*weight)+4*brake+4*recover]
}
function upper(p,f,foot,car){
 const {i,phase}=foot
 const stride=Math.cos(Math.PI*(i+phase))
 const amp=car?1-smooth((f-1198)/12):1-pulse(f,1114,1141)
 const turn=car?pulse(f,1200,1222):pulse(f,1128,1150)
 const lean=car?0:-4+4*smooth((f-1118)/10)+3*smooth((f-1135)/13)
 p.neck[0]+=lean;p.face[0]+=lean*1.24
 for(const arm of p.arms){
  const arc=arm.s*stride*amp
  for(const j of [arm.sh,arm.elbow,arm.hand])j[0]+=lean
  arm.hand[0]+=(car?3:14)*arc+turn*arm.s*6
  arm.elbow[0]+=(car?2:7)*arc+turn*arm.s*4
  arm.hand[1]-=4*arc*arc+turn*6+(car?7*Math.max(0,arc):0)
 }
 // Rotate the local arm solution into the witness view. Never change root/yaw.
 const t=touch(f).weight
 if(t){
  const arm=p.arms.find(l=>l.s===1)
  const a=P9.pose({pair:'W05/T05',motion:'idle',angle:0},0,0)
  require('./v4.cjs').reach(a,f)
  const local=a.arms.find(l=>l.s===1)
  for(const k of ['elbow','hand']){
   const [x,y,z]=local[k]
   arm[k]=[lean+x*Math.cos(p.yaw)+z*Math.sin(p.yaw),y,z*Math.cos(p.yaw)-x*Math.sin(p.yaw)]
  }
 }
}
// Follow each thigh down to 62% of its length. Keep the far knee under the fabric.
function skirt(g,p){
 const [x,y]=p.hip
 const edges=p.legs.map(l=>mix(l.h[0],l.knee[0],.62))
 const left=Math.min(x-21,...edges.map(v=>v-13)),right=Math.max(x+21,...edges.map(v=>v+13))
 const hem=y+39
 const path=new Path2D(`M${x-19} ${y-10} L${x+19} ${y-10} L${right} ${hem} Q${x} ${hem+6} ${left} ${hem} Z`)
 g.fillStyle='#f8e0b1';g.strokeStyle='#151421';g.lineWidth=1.45;g.fill(path);g.stroke(path)
 g.clip(path)
 for(let i=1;i<6;i++){
  const b=mix(left,right,i/6)
  g.fillStyle=i%2?'#100e2538':'#100e251f'
  g.fill(new Path2D(`M${x+(i-3)*5} ${y} L${b} ${hem+4} h-5 Z`))
 }
}
module.exports={board,balance,upper,skirt}
