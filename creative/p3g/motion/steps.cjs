// Centre of each tread in metres. +Z projects left on the witness camera.
const land=[1026,1040,1055,1070,1084,1097,1106,1114,1120,1125,1139,1146,1153,1160]
const centres=[8.24,8.52,8.80,9.08,9.36,9.64,9.92,10.24,10.58,10.95,11.23,11.12,10.75,10.38]
const px=z=>480-90*(z-8.24),py=y=>318-90*(y+1.60)
const floor=i=>-.48-.16*Math.min(i,7)
const smooth=t=>{t=Math.max(0,Math.min(t,1));return t*t*(3-2*t)}
function step(f){
 const i=land.findLastIndex(t=>f>=t)
 const phase=(f-land[i])/((land[i+1]||1167)-land[i])
 return {i,phase,side:i%2?1:-1}
}
function feet(f){
 const {i,phase:t,side}=step(f)
 const fixed=[px(centres[i]),py(floor(i))]
 const other=[px(centres[i-1]??7.96),py(floor(i-1))]
 const next=[px(centres[i+1]??10.24),py(floor(i+1))]
 const u=Math.max(0,(t-(i===9?.42:.025))/(i===9?.58:.975))
 // Swing earlier in X so the heel clears each edge while the ankle is high.
 const travel=i<7?smooth(u/.82):smooth(u)
 const lift=(i<7?5:6)*Math.sin(Math.PI*u)**2
 const swing=[other[0]+(next[0]-other[0])*travel,
  other[1]+(fixed[1]-other[1])*smooth((u-.38)/.32)+
  (next[1]-fixed[1])*smooth((u-.68)/.32)-lift]
 return {fixed,swing,side,i,phase:t}
}
// Projected two-link knee. The ankle origin is offset from the painted sole in P9.
function solve(p,l,target,X,Y,K){
 const w=p.m.profileSpec.limbWidth,side=Math.sin(p.yaw)
 const bias=Math.sign(side)*w*(6*Math.abs(side)+1.2*l.s+1.5*(1+.85*Math.abs(side)))
 const x=(target[0]-X)/K-bias,y=(target[1]-Y)/K-10.725*w
 const dx=x-l.h[0],dy=y-l.h[1],d=Math.hypot(dx,dy)
 const bend=Math.sqrt(Math.max(0,61**2-d*d/4))*side
 l.knee[0]=l.h[0]+dx/2+bend*dy/d
 l.knee[1]=l.h[1]+dy/2-bend*dx/d
 l.foot[0]=x;l.foot[1]=y
 l.heel=[x-8,y+10.725*w];l.toe=[x+8,y+10.725*w]
 return [X+K*(l.foot[0]+bias),Y+K*(l.foot[1]+10.725*w),d]
}
module.exports={step,feet,solve,px,py,floor}
