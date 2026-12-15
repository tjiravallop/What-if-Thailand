// World units, seconds. A foot stays at its landing coordinate until release.
// Each track stores [landing time, world x, release time, lift into landing,
// floor y, facing]. Side 0 is nearest the camera.
const clamp=(v,a=0,d=1)=>Math.max(a,Math.min(d,v))
const mix=(a,b,u)=>a+(b-a)*u
const lane=760, launch=11.22, beat=.29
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
land(leadSteps,0,10.74,401,11.105,22)
const approach=[
 [[4.09,-29,5.05,0,607],[5.63,-46,6.4,30,654],[6.93,-12,7.45,26,711],
  [8,39,8.54,38,755],[9.02,100,9.54,19,760],[10.05,160,10.5,30,760],[10.93,192,11.18,45,760]],
 [[4.12,29,5.75,0,607],[6.32,31,6.93,14,670],[7.54,74,8.02,39,730],
  [8.48,128,9.02,37,760],[9.54,177,10.06,22,760],[10.53,233,10.95,35,760]]
]
approach.forEach((row,i)=>row.forEach(args=>land(guardSteps,i,...args)))
// Acceleration through the first two steps. Speed is in stage units/second.
// Keep a small difference in pace so the pursuer gains ground in bursts.
function position(t,z){
 const dt=t-10.96
 if(dt>=0){
  const v=990, ramp=.56
  const travel=dt<ramp?v*dt*dt/(2*ramp):v*(dt-ramp/2)
  const reach=keys(t,10.96,0,11.69,16,12.5,-5,13.39,25,14.06,-2,15,18)
  return (z?177+reach:423)+travel
 }
 if(z)return keys(t,5,0,5.68,-19,6.25,4,6.82,0,7.72,48,8.1,58,8.64,93,9.1,90,9.65,137,10.1,141,10.62,184,10.92,177)+25*e(t,10.99,launch)
 if(t<2.85)return -268+(t-.05)*101/.56
 return keys(t,2.85,237,3.32,270,3.7,251,4.23,259,5.5,248,7.92,252,8.51,307,8.98,364,
  9.51,424,9.87,406,10.3,454,10.83,417,10.96,423)
}
const strides=[{tracks:leadSteps,start:launch,step:beat,delay:0},
 {tracks:guardSteps,start:launch+.08,step:.303,delay:.014}]
for(const [z,plan] of strides.entries()){
 const {tracks,start,step,delay}=plan
 for(let i=0;i<16;i++){
  const at=start+i*step+(i%2)*delay
  const duration=(z?.194:.20)+(i===0?.004:0)
  const lead=(z?64:57)-(i===0?16:0)
  land(tracks,1-i%2,at,position(at,z)+lead,at+duration,z?90:115)
 }
}
// Foot rolls around the ball at the end of stance. Coordinates here are
// ankle x and the height of an imaginary flat sole, as in the walk rig.
function pushOff(a,t){
 const roll=.68*e(t,a[2]-.087,a[2]+.034)
 return {x:a[1]+37*(1-cos(roll))+20*sin(roll),
  y:a[4]-37*sin(roll)+20*(1-cos(roll)),tilt:roll,dir:1,fixed:true}
}
// Cubic Hermite interpolation with continuous velocity through the swing.
// Knots are [normalised swing time, local x, clearance, shoe angle].
function arc(knots,u){
 const i=Math.max(0,knots.findIndex(k=>k[0]>=u)-1)
 const a=knots[i],b=knots[i+1],before=knots[i-1]||a,after=knots[i+2]||b
 const span=b[0]-a[0],f=(u-a[0])/span
 return [1,2,3].map(j=>{
  const va=(b[j]-before[j])/(b[0]-before[0])
  const vb=(after[j]-a[j])/(after[0]-a[0])
  return mix(a[j],b[j],f*f*(3-2*f))+f*(1-f)*span*((1-f)*va-f*vb)
 })
}
function ankle(t,track,z,origin,hipY){
 const i=track.findLastIndex(s=>s[0]<=t)
 const a=track[Math.max(0,i)],d=track[i+1]
 if(!d||t<=a[2]){
  if(a[3]>65)return pushOff(a,t)
  return {x:a[1],y:a[4],tilt:0,dir:a[5],fixed:true}
 }
 const u=clamp((t-a[2])/(d[0]-a[2])),f=e(u,0,1)
 if(d[3]<=65)return {x:mix(a[1],d[1],f),y:mix(a[4],d[4],f)-d[3]*sin(Math.PI*u),
  tilt:.25*sin(2*Math.PI*u)+.11*sin(Math.PI*u),dir:mix(a[5],d[5],f),fixed:false}
 const first=a[3]<=65, front=a[1]>position(a[2],z)
 const initial=a[1]-position(a[2],z),last=d[1]-position(d[0],z)
 const k=.59
 // During recovery the thigh drives the movement and the lower leg
 // follows. Blend into locked contacts only at take-off and strike.
 if(!first){
  const q=z?(a[4]===lane?.80:.90):1
  const [thigh,shin,tilt]=arc([[0,-.3,-.76,.54],[.13,-.52,-1.11,.94],
   [.26,-.48,-1.56,1.25],[.41,-.115,-1.90,1.33],[.56,.46,-1.69,.99],
   [.72,.985,-.98,.45],[.83,1.026,-.428,.09],[.92,.85,-.086,-.05],[1,.61,-.155,0]],u)
  const fwd=origin+122*(sin(thigh*q)+sin(shin*q))
  const down=hipY+122*(cos(thigh*q)+cos(shin*q))+20
  const w=e(u,0,.13)*(1-e(u,.89,1))
  const takeoff=pushOff(a,t)
  const target=u<.5?takeoff:{x:d[1],y:d[4],tilt:0}
  const pitch=mix(target.tilt,tilt*q,w)
  const clearance=Math.max(37*sin(pitch),-19*sin(pitch))+20*(cos(pitch)-1)
  return {x:mix(target.x,fwd,w),y:Math.min(a[4]-clearance,mix(target.y,down,w)),
   tilt:pitch,dir:1,fixed:false}
 }
 const knots=front?[[0,initial,0,0],[.4,initial-20,42,.38],[.75,80,28,.14],[1,last,0,0]]:
  [[0,initial,0,0],[.16,initial-39*k,58*k,1.04*k],
   [.34,-147*k,110*k,1.23*k],[.5,-86*k,121*k,1.02*k],
   [.68,5,90*k,.57*k],[.84,84,41*k,.13],[.93,last+18,12,-.055],[1,last,0,0]]
 const [dx,height,tilt]=arc(knots,u)
 return {x:position(t,z)+dx,y:a[4]-height,tilt,dir:1,fixed:false}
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
 const run=e(t,z?10.96:10.78,11.3)
 const plan=strides[Number(z)]
 const walk=(t-.05)*Math.PI/.56, phase=(t-plan.start)*Math.PI/plan.step
 const moving=1-e(t,2.83,3.42),back=e(t,7.93,8.23)-e(t,10.25,10.77)
 const face=z?1:1-2*e(t,3.42,3.94)+2*e(t,10.12,10.66)
 const squat=z?18+12*sin(5*t)+9*sin(10*t):moving*(6+7*cos(2*walk-.87))
  +keys(t,2.85,0,3.18,12,3.58,0,3.87,11,4.37,1,7.93,3,8.18,35,8.45,8,8.94,23,9.17,7,9.65,69,10.02,23,10.41,46,10.69,20,10.95,57,11.22,20)
 const hip={x,y:y-size*(259-mix(squat,(z?27:21)+9*cos(phase*2-1.81)+(z?4*sin(phase):0),run)+2*sin(4*t))}
 const offsets=[1,-1].map(side=>side*mix(7+22*(1-Math.abs(face)),-6*cos(phase+.6),run)*size)
 const feet=plan.tracks.map((row,i)=>ankle(t,row,z,x+offsets[i],hip.y))
 const legs=feet.map((foot,i)=>{
  const dx=offsets[i]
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
 const lean=z?mix(.29+.17*sin(5*t)+.044*sin(17*t),.46+.034*sin(2*phase)+.052*sin(5*t),run):
  mix(.084+.026*sin(2*walk)*moving+keys(t,2.83,0,3.24,.17,3.67,-.09,4.48,-.21,7.8,-.22,8.23,.21,8.61,-.04,9.31,.14,9.63,.43,10.08,-.15,10.43,.1,10.89,.53,11.22,.47),.29+.018*sin(phase*2-1)+.14*(1-e(t,11,11.88)),run)
 const look=z?1:1-2*e(t,3.19,3.54)+2*e(t,10.28,10.58)
 return {x,y,t,z,feet,legs,hip,size,run,walk,phase,moving,back,face,shock,lean,look}
}
function contacts(){
 return [leadSteps,guardSteps].flatMap((tracks,z)=>tracks.flatMap(row=>row.filter(([t])=>t>=(z?5:0)&&t<15)
  .map(([t,x,,lift,y])=>({t,x,y,z,lift}))))
}
