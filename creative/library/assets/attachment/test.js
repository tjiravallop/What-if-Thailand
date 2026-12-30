require('./attachment.js')
const assert=require('node:assert/strict'),A=PropAttachment
const track=require('./example.json').events
const p={neck:[0,0,0],hip:[0,70,0],limbWidth:1,arms:[-1,1].map(s=>({hand:[6*s,10,0],sh:[20*s,0,0]}))}
for(let n=0;n<8;n++){
 p.yaw=n*Math.PI/4
 const a=A.anchors(p)
 assert.equal(Object.keys(a).length,9)
 for(const [key,point] of Object.entries(a)){
  assert.ok(point.every(Number.isFinite))
  assert.deepEqual(A.resolve([{frame:0,state:'held',anchor:key}],1,p).pos,point)
 }
 assert.ok(a.chest[2]*a.back[2]<=0)
 for(const sign of [1,-1]){
  const t=sign===1?track:track.map(e=>({...e,anchor:e.anchor==='leftHand'?'rightHand':'leftHand',...(e.to?{to:'rightHand'}:{})}))
  assert.equal(A.resolve(t,39,p).pos[0],6*sign)
  assert.deepEqual(A.resolve(t,34,p).pos,[0,10,0])
  assert.throws(()=>A.resolve(t,30,p,null,5),/MISSING/)
 }
}
assert.throws(()=>A.validate([track[1],track[3]]),/jump/)
assert.throws(()=>A.validate([...track.slice(0,3),{...track[3],frame:36}]),/release/)
assert.throws(()=>A.resolve([{frame:0,state:'placed',anchor:'world'},{frame:1,state:'pickup',anchor:'rightHand'}],1,p,[0,100,0]),/MISSING/)
console.log('anchors, transfers, contact and invalid tracks OK')
