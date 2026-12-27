const assert=require('node:assert/strict')
const fs=require('fs')
const root=fs.existsSync(__dirname+'/../assets')?'../assets/':'../../../../creative/pose_rig/output/'
global.F3Rig=require(root+'f3-rig')
global.F3Wardrobe=require(root+'f3-wardrobe')
require('./angle')
let count=0
for(const motion of P9.motions)for(const zombie of [false,true])for(let i=0;i<=24;i++){
 const a={motion,zombie,head:'nok',outfit:'win',angle:90}
 const ref=P9.pose(a,i/24,i/24)
 for(let angle=0;angle<360;angle+=45){
  const p=P9.pose({...a,angle},i/24,i/24)
  assert.deepEqual(p.m,ref.m)
  for(const j of [p.face,p.hip,...p.legs.map(l=>l.foot),...p.arms.map(l=>l.hand)])assert(j.every(Number.isFinite))
  count++
 }
}
console.log(count,'poses')
