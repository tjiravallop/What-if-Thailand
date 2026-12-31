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

// Trace section order only. No canvas or media output.
const reach=require('node:vm').runInNewContext(
 fs.readFileSync(__dirname+'/../../../../episodes/EP001/onescene_v1/boards/grip.js','utf8')+'\nreach')
const arms=[0,1].map(i=>({i,elbow:[0,0,1],hand:[0,0,2]}))
function trace(outfit,front){
 const events=[]
 const draw=P9.layeredArms({rig:{outfit},front,arms},(a,part='whole')=>events.push(part+a.i))
 events.push('torso')
 arms.forEach(a=>draw(a))
 return events
}
for(const kind of ['loose','skewer']){
 reach({arms},0,[-35,-142],[-51,-158],'hold')
 reach({arms},1,[29,-141],[24,-104],kind)
 const before=JSON.stringify(arms)
 assert.deepEqual(trace('08',true),['upper0','upper1','torso','lower0','lower1'])
 assert.equal(JSON.stringify(arms),before)
 assert.deepEqual(trace('08',false),['torso','whole0','whole1'])
 for(const id of ['01','02','03','05','26','W05','W08'])
  assert.deepEqual(trace(id,true),['upper0','upper1','torso','lower0','lower1'])
 arms[1].forceBehind=true
 assert.deepEqual(trace('08',true),['upper0','torso','lower0','whole1'])
}
Object.assign(arms[0],{layer:1000,grip:null})
Object.assign(arms[1],{layer:-10,forceBehind:false})
assert.deepEqual(trace('26',true),['upper0','torso','lower0','whole1'])
arms[0].layer=undefined
assert.deepEqual(trace('26',true),['torso','whole0','whole1'])
console.log('Grip and IK section checks passed')
