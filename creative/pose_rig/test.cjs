const assert=require('node:assert/strict')
const R=require('./output/f3-rig.js')
const dist=(a,b)=>Math.hypot(a.x-b.x,a.y-b.y)
function eq(a,b){assert(Math.abs(a-b)<1e-6,a+' != '+b)}
// Map the projected knuckle paths back to scene space for contact checks.
function testHands(m){
 const tips=[]
 for(const [side,a] of m.arm.entries()){
  if(m.id==='ride'){
   assert.equal(a.palm,undefined)
   eq(a.hand,-1.35)
   continue
  }
  const {digits,thumb,press,drop,spread}=a.palm
  assert.equal(digits.length,4)
  const r=a.hand+Math.PI/2,c=Math.cos(r),s=Math.sin(r)
  const world=({x,y})=>({x:a.wrist.x+c*x-s*y,y:a.wrist.y+s*x+c*y})
  const paths=[...digits,thumb]
  for(const [i,path] of paths.entries()){
   assert.equal(path.length,4)
   const radius=[5.7,5.6,5,4.5,7.2][i]/2
   for(const point of path)assert(world(point).y+radius<=1e-6,'finger below floor')
   tips.push(world(path[3]))
  }
  const base=world({x:12,y:8+press*.8+drop}).y+1.2
  assert(base<=1e-6,'palm below floor')
  if(m.id==='faceDown' && a.wrist.y===-10){
   eq(press,1);eq(r,0);eq(base,0)
   eq(world(digits[3][3]).y+2.25,0)
  }
  if(m.id==='faceUp'||m.id==='faceDown'){
   if(m.u===.5){
    eq(spread,1)
    assert(dist(thumb[3],digits[3][3])>36)
   }
   if(m.u===1){
    eq(press,1);eq(r,0)
    assert(Math.abs(base)<.01)
    for(const j of [1,2,3]){
     const pad=world(digits[j][3]).y+[0,2.8,2.5,2.25][j]
     assert(Math.abs(pad)<.01,'pad above floor')
    }
   }
  }
  if(m.id==='chair'||m.id==='squat'){
   const forearm=Math.atan2(a.wrist.y-a.elbow.y,a.wrist.x-a.elbow.x)
   const limit=m.id==='chair'?30:38
   assert(Math.abs(r-forearm)<=limit*Math.PI/180,'sharp wrist bend')
   if(m.u===1 && m.id==='chair'){
    // The middle finger rests at the top edge of the knee.
    assert(Math.abs(dist(world(digits[1][3]),m.leg[0].knee)-21.8)<4)
   }
   if(m.u===1 && m.id==='squat'){
    assert(digits.every(path=>world(path[3]).y>a.wrist.y+17))
    if(side===1)assert(world(digits[1][3]).y>tips[1].y+10)
   }
  }
 }
 return tips
}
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
  const joints=[m.hip,m.ear,...testHands(m),...m.arm.flatMap(a=>[a.elbow,a.wrist]),...m.leg.flatMap(l=>[l.knee,l.ankle])]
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
