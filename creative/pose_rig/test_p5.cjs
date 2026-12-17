const assert=require('node:assert/strict')
const R=require('./output/f3-rig.js')
const W=require('./output/f3-wardrobe.js')
const timeline=require('./p4.json').fall
assert.equal(W.outfits.length,50)
assert.equal(new Set(W.heads).size,90)
assert.equal(new Set(W.expressions).size,9)
assert.equal(W.pairs.length,260)
assert.equal(W.undead.length,30)
assert.equal(new Set(W.pairs.map(v=>v.head+v.outfit)).size,260)
const approved=['01','02','03','08','09','10','13','14','26','27']
for(const head of W.heads){
 const ids=W.pairs.filter(v=>v.head===head).map(v=>v.outfit)
 if(head.startsWith('C'))assert.deepEqual(ids,approved)
 else if(head.startsWith('T')){
  assert.equal(ids.length,5)
  assert.ok(ids.every(id=>id.startsWith('W')&&Math.ceil(+id.slice(1)/5)===Math.ceil(+head.slice(1)/5)))
 }else assert.deepEqual(ids,[head.slice(0,2)])
}
for(const [outfit,head] of [['01','Z02'],['03','04A'],['06','C01'],['W01','T06'],['10','missing'],['W20','Z20']])
 assert.throws(()=>W.bind(outfit,head))
let poses=0
for(const o of W.outfits){
 const a=W.bind(o.id,W.pairs.find(v=>v.outfit===o.id).head)
 const seq=R.sequence(timeline,a.options)
 for(let i=0;i<=240;i++){
  const {m}=seq.sample(i/24)
  assert.equal(m.profileSpec.id,o.profile)
  for(const v of [m.ear,m.neck,m.hip,...m.leg.map(l=>l.knee),...m.arm.map(l=>l.wrist)])
   assert.ok(Number.isFinite(v.x)&&Number.isFinite(v.y))
  poses++
 }
 assert.throws(()=>a.draw(null,a.sample('run',.1),'infected'),/Invalid cast/)
 assert.throws(()=>a.sample('zWalkDrag',.1))
 if(!o.id.startsWith('W')){
  const z=W.bind(o.id,'Z'+o.id)
  assert.throws(()=>z.sample('run',.1))
  assert.throws(()=>z.draw(null,z.sample('zIdleHunch',.1),'fear'),/Invalid cast/)
  for(const motion of Object.keys(R.zombieActions)){
   const m=z.sample(motion,.4)
   assert.ok(m.infected)
   assert.equal(m.profileSpec.baseId,o.profile)
  }
 }
}
console.log('P5 coverage, allowed swaps and state isolation OK,',poses,'P4 samples')

// Capture the displayed pose without a canvas. Head fitting must not mutate
// a shared sample, even when multiple actors render the same P4 frame.
const offsets={T13:10,T08:6,'13B':6,'21A':5,'26B':5}
const originalDraw=R.draw
try{
 let displayed
 R.draw=(_,m)=>{displayed=m}
 for(const {outfit,head} of W.pairs.concat(W.undead)){
  const actor=W.bind(outfit,head)
  const m=actor.sample(actor.zombie?'zWalkDrag':'run',.23)
  const originalEar={...m.ear}
  for(const face of actor.zombie?['infected']:W.expressions){
   actor.draw(null,m,face)
   assert.deepEqual(m.ear,originalEar)
   if(!offsets[head])assert.equal(displayed,m)
   else{
    const distance=Math.hypot(displayed.ear.x-m.neck.x,displayed.ear.y-m.neck.y)
    assert.ok(Math.abs(distance-(m.bones.neck-offsets[head]))<1e-6,head+' / '+outfit)
    assert.equal(displayed.leg,m.leg)
    assert.equal(displayed.arm,m.arm)
   }
  }
 }
}finally{R.draw=originalDraw}
console.log('Portrait-specific fit and shared pose isolation OK')
