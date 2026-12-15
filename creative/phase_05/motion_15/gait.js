// World units, seconds. A foot stays at its landing coordinate until release.
// Each track stores [landing time, world x, release time, lift into landing,
// floor y, facing]. Side 0 is nearest the camera.
const clamp=(v,a=0,d=1)=>Math.max(a,Math.min(d,v))
const mix=(a,b,u)=>a+(b-a)*u
const lane=760, launch=11.22, beat=.32
const leadSteps=[[],[]], guardSteps=[[],[]]
function land(tracks,i,at,x,off,lift,y=lane,dir=1){
 tracks[i].push([at,x,off,lift,y+(i?-6:0),dir])
}
for(let i=-3;i<6;i++){
 const at=.05+i*.56
 land(leadSteps,i&1,at,-218+i*101,i===5?3.92:at+.64,34)
}
land(leadSteps,0,3.36,219,3.58,26)
land(leadSteps,0,3.89,208,8.38,15,lane,-1)
land(leadSteps,1,4.21,298,7.98,17,lane,-1)
land(leadSteps,1,8.44,383,8.92,46,lane,-1)
land(leadSteps,0,8.94,327,9.37,34,lane,-1)
land(leadSteps,1,9.39,473,9.94,26,lane,-1)
land(leadSteps,0,9.87,371,10.44,19,lane,-1)
land(leadSteps,1,10.31,508,10.84,32)
land(leadSteps,0,10.74,401,11.12,22)
const approach=[
 [[4.09,-29,5.05,0,607],[5.63,-46,6.4,30,654],[6.93,-12,7.45,26,711],
  [8,39,8.54,38,755],[9.02,100,9.54,19,760],[10.05,160,10.5,30,760],[10.93,192,11.27,45,760]],
 [[4.12,29,5.75,0,607],[6.32,31,6.93,14,670],[7.54,74,8.02,39,730],
  [8.48,128,9.02,37,760],[9.54,177,10.06,22,760],[10.53,233,10.95,35,760]]
]
approach.forEach((row,i)=>row.forEach(args=>land(guardSteps,i,...args)))
function sprint(tracks,start,x,speed,lift,limp){
 for(let i=0;i<16;i++){
  const at=start+i*beat+((i&1)*limp)
  land(tracks,1-i%2,at,x+(at-start)*speed,at+.205,lift-(i%2)*limp*600)
 }
}
sprint(leadSteps,launch,533,525,114,0)
sprint(guardSteps,launch+.13,332,522,95,.039)
function ankle(t,track){
 let i=track.findLastIndex(s=>s[0]<=t)
 const a=track[Math.max(0,i)],d=track[i+1]
 if(!d||t<=a[2])return {x:a[1],y:a[4],tilt:0,dir:a[5],fixed:true}
 const u=clamp((t-a[2])/(d[0]-a[2])),f=e(u,0,1),fast=d[3]>65
 const lift=d[3]*sin(Math.PI*u)*(fast?.97+.32*cos(Math.PI*u):1)
 return {x:mix(a[1],d[1],f)-(fast?21*sin(2*Math.PI*u):0),y:mix(a[4],d[4],f)-lift,
  tilt:sin(Math.PI*2*u)*(fast?.59:.25)+sin(Math.PI*u)*(fast?.61:.11),
  dir:mix(a[5],d[5],f),fixed:false}
}
function position(t,z){
 const dt=t-launch
 if(dt>=0)return (z?202:470)+dt*(z?522:525)
 if(z)return keys(t,5,0,5.68,-19,6.25,4,6.82,0,7.72,48,8.1,58,8.64,93,9.1,90,9.65,137,10.1,141,10.62,184,10.92,177)+25*e(t,10.99,launch)
 if(t<2.85)return -268+(t-.05)*101/.56
 return keys(t,2.85,237,3.32,270,3.7,251,4.23,259,5.5,248,7.92,252,8.51,307,8.98,364,
  9.51,424,9.87,406,10.3,454,10.83,417,11.06,423,launch,470)
}
// Solve a two-link chain in screen space. Reach is limited by lowering the hip,
// never by moving a planted heel.
function joint(a,b,l,dir){
 let dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy)||.001
 const k=dir*Math.sqrt(Math.max(0,l*l-d*d/4))/d
 return {x:a.x+dx/2+dy*k,y:a.y+dy/2-dx*k}
}
function pose(t,z){
 const x=position(t,z),y=z?keys(t,5,607,5.65,632,6.28,655,6.96,684,7.62,723,8.27,760):lane
 const size=z?.723+.277*(y-607)/153:1
 const run=e(t,z?10.91:10.66,11.38)
 const feet=(z?guardSteps:leadSteps).map(row=>ankle(t,row))
 const walk=(t-.05)*Math.PI/.56, phase=(t-launch-(z?.13:0))*Math.PI/beat
 const moving=1-e(t,2.83,3.42),back=e(t,7.93,8.23)-e(t,10.25,10.77)
 const face=z?1:1-2*e(t,3.42,3.94)+2*e(t,10.12,10.66)
 const squat=z?18+12*sin(5*t)+9*sin(10*t):moving*(6+7*cos(2*walk-.87))
  +keys(t,2.85,0,3.18,12,3.58,0,3.87,11,4.37,1,7.93,3,8.18,35,8.45,8,8.94,23,9.17,7,9.65,69,10.02,23,10.41,46,10.69,20,10.95,57,11.22,20)
 const hip={x,y:y-size*(259-mix(squat,23+19*cos(phase*2-2),run)+2*sin(4*t))}
 const legs=feet.map((foot,i)=>{
  const dx=(i?-1:1)*(7+22*(1-Math.abs(face)))*size
  const end={x:foot.x,y:foot.y-20*size}
  const reach=Math.sqrt(Math.max(0,(244*size)**2-(end.x-x-dx)**2))
  hip.y=Math.max(hip.y,end.y-reach)
  return {dx,end,foot}
 })
 for(let leg of legs){
  leg.start={x:x+leg.dx,y:hip.y}
  leg.knee=joint(leg.start,leg.end,122*size,face)
  // During a pivot some of each link points toward the viewer.
  leg.depth=Math.sqrt((1-face*face)*Math.max(0,(122*size)**2-((leg.end.x-leg.start.x)**2+(leg.end.y-leg.start.y)**2)/4))
 }
 const shock=e(t,7.94,8.17)
 const lean=z?mix(.29+.17*sin(5*t)+.044*sin(17*t),.53+.079*sin(2*phase),run):
  mix(.084+.026*sin(2*walk)*moving+keys(t,2.83,0,3.24,.17,3.67,-.09,4.48,-.21,7.8,-.22,8.23,.21,8.61,-.04,9.31,.14,9.63,.43,10.08,-.15,10.43,.1,10.89,.53,11.22,.47),.392+.052*sin(phase*2-1),run)
 const look=z?1:1-2*e(t,3.19,3.54)+2*e(t,10.28,10.58)
 return {x,y,t,z,feet,legs,hip,size,run,walk,phase,moving,back,face,shock,lean,look}
}
function contacts(){
 return [leadSteps,guardSteps].flatMap((tracks,z)=>tracks.flatMap(row=>row.filter(([t])=>t>=(z?5:0)&&t<15)
  .map(([t,x,,lift,y])=>({t,x,y,z,lift}))))
}
