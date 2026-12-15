const assert=require('node:assert/strict')
const R=require('./output/f3-rig.js')
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
function eq(a,b){assert(Math.abs(a-b)<1e-6,a+' != '+b)}
function test(m){
 const L=R.bones
 eq(dist(m.hip,m.neck),L.collar)
 eq(dist(m.neck,m.ear),L.neck)
 assert(m.hip.y+24<=0)
 for(let j=0;j<2;j++){
  const a=m.arm[j],l=m.leg[j]
  eq(dist(l.hip,l.knee),L.thigh);eq(dist(l.knee,l.ankle),L.shin)
  eq(dist(a.shoulder,a.elbow),L.upper);eq(dist(a.elbow,a.wrist),L.fore)
  assert(Math.max(l.heel.y,l.toe.y,l.knee.y+19,a.elbow.y+16,a.wrist.y+10)<=1e-6)
  if(m.id==='squat'||m.id==='chair'){
   eq(l.ankle.x,(m.id==='squat'?0:113)+(j?-14:9));eq(l.toe.y,0);eq(l.heel.y,0)
  }
  if(m.id==='ride'){
   const s=m.props.bike
   eq(m.hip.x,s.seat.x);eq(m.hip.y+24,s.seat.y)
   eq(l.heel.y,s.peg.y);eq(l.toe.y,s.peg.y);eq(l.ankle.x+12*j,s.peg.x)
   eq(a.wrist.x+9-3*j,s.grip.x);eq(a.wrist.y-2,s.grip.y)
  }
  if(m.id==='faceDown'&&m.u>.77){
   eq(a.wrist.x,433-j*17);eq(a.wrist.y,-10)
  }
 }
}
for(const key of Object.keys(R.actions)){
 let prev
 for(let i=0;i<=2000;i++){
  const m=R.sample(key,i/2000)
  test(m)
  const joints=[m.hip,m.ear,...m.arm.flatMap(a=>[a.elbow,a.wrist]),...m.leg.flatMap(l=>[l.knee,l.ankle])]
  if(prev)joints.forEach((q,j)=>assert(dist(q,prev[j])<1.3,'discontinuity '+key+' '+i))
  prev=joints
 }
 console.log(key,'2001 samples OK')
}
const seated=R.sample('chair',1)
eq(seated.hip.y+24,seated.props.chair.top)
assert(R.sample('faceUp',.59).hip.y>-35)
assert(R.sample('faceUp',.59).ear.y<-135)
assert(R.sample('faceUp',1).ear.y>-50)
assert(R.sample('faceDown',1).ear.y>-65)
assert(R.sample('squat',1).hip.y>R.sample('squat',1).leg[0].knee.y)
for(const bike of [{seatX:6,barX:178,lean:18},{pegX:77,pegY:-85},{barY:-310,lean:19,seatX:-7}]){
 for(let i=0;i<=240;i++)test(R.sample('ride',i/240,{bike}))
}
assert.throws(()=>R.sample('ride',.1,{bike:{barX:300}}),/reach/)
assert.throws(()=>R.sample('bad',0))
assert.equal(R.atTime('squat',12).u,1)
assert.equal(R.atTime('ride',1.8).u,0)
console.log('chair, falls, squat, 723 bike adjustments, limits and timing OK')
