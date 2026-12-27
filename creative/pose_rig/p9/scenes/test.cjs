const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs')
const prepare=require('./browser.cjs')
global.F3Rig=require('../../output/f3-rig.js')
global.F3Wardrobe=require('../../output/f3-wardrobe.js')
for(const file of ['./catalog','./actions','../motion/motion','./drawing','./stage'])require(file)
const S=F3Scenes
let rearFrames=0
let poses=0,contacts=0,frames=0,swaps=0
assert.equal(S.groups.length,10)
assert.equal(S.shots.length,157)
const allKeys=[...Object.keys(F3Rig.actions),...Object.keys(F3Rig.zombieActions)]
assert.equal(allKeys.length,96)
for(const angle of [0,180]){
 const pose=(id,t)=>S.project(S.sample(id,t),angle).list[0].p
 assert.ok(pose('pickupLow',.48).arms[0].hand[1]>-24)
 for(const key of ['squat','dash','duck']){
  const p=pose(key,key==='squat'?1:.48)
  assert.ok(Math.abs(p.legs[0].knee[0]-p.legs[1].knee[0])>35,key)
 }
 assert.deepEqual(S.project(S.sample('feedBack',.5),angle).list.map(a=>a.p.z),[false,true])
}
for(const key of allKeys){
 assert.equal(S.resolveMotion(key),S.master[key])
 const f=S.sample(key,.5)
 assert.equal(f.cast[0].m.id,key)
 assert.equal(f.cast[0].rig.zombie,Object.hasOwn(F3Rig.zombieActions,key))
}
function check(data,angle){
 const {id}=data.shot
 const scene=S.project(data,angle)
 if(id==='f3.ladderClimb'&&(angle===0||angle===180)){
  const p=scene.list[0].p,{h,x,y}=p.ladder,w=p.limbWidth
  for(let i=0;i<2;i++){
   const side=p.legs[i].s*w
   for(const hand of [false,true]){
    const phase=(data.u+(hand?1-i:i)*.5)%1
    if(phase>.55)continue
    const rung=Math.round(2*phase-(hand?6:0)-2*data.u)
    const expected=hand?scene.world(x,y+h*rung+16*w,side*60):scene.world(x-16*w,y+h*rung-19*w,side*37)
    const pt=hand?p.arms[i].hand:p.legs[i].foot
    assert.ok(Math.hypot(pt[0]-expected[0],pt[1]-expected[1])<.01,'ladder contact')
   }
  }
 }
 if(id==='eatDrink'&&data.cast[0].drink===1){
  const {p}=scene.list[0],{hand}=p.arms[0]
  const {sin,cos}=Math
  const x=hand[0]+(8*sin(p.gripAngle)+24*sin(p.drinkTilt))*p.limbWidth
  const y=hand[1]-(8*cos(p.gripAngle)+24*cos(p.drinkTilt))*p.limbWidth
  assert(Math.hypot(x-p.lip[0],y-p.lip[1])<.01,'Bottle rim detached')
 }
 if(angle===180&&[14,15].includes(data.shot.group)){
  rearFrames++
  const {p}=scene.list[0]
  if(id==='kick'||id==='knee'){
   if(data.u>.49&&data.u<.60)assert(p.legs[0].knee[0]-p.hip[0]>=(id==='kick'?47:46)&&p.legs[0].knee[2]<p.hip[2],'Hidden '+id)
  }
  if(id==='bat'){
   const {start,end,rotation}=p.bat
   for(const {hand} of p.arms){
    const x=hand[0]+7.9*p.limbWidth*Math.sin(rotation)-start[0]
    const y=hand[1]-7.9*p.limbWidth*Math.cos(rotation)-start[1]
    const dx=end[0]-start[0],dy=end[1]-start[1]
    assert(Math.abs(x*dy-y*dx)<1e-6&&x*dx+y*dy>0&&x*dx+y*dy<dx*dx+dy*dy,'Bat grip')
   }
  }
  if(id==='ride'||id==='pillion'){
   for(const l of p.arms){
    const [x,y]=scene.world(162,-320,l.s*70)
    assert(Math.hypot(l.hand[0]-x,l.hand[1]-7.9*p.limbWidth-y)<.01,'Handlebar')
   }
   for(const [i,{p,origin}] of scene.list.entries())for(const l of p.legs){
    assert(Math.abs(l.foot[0]+origin[0])>=33,'Foot over lamp')
    assert(Math.abs(l.foot[1]+origin[1]+(i?39:52))<.01,'Footrest')
   }
  }
 }
 for(const {p,a,origin} of scene.list){
  const nodes=[p.hip,p.neck,p.face,...p.legs.flatMap(l=>[l.foot,l.knee,l.heel,l.toe]),...p.arms.flatMap(l=>[l.sh,l.elbow,l.hand])]
  for(const node of nodes)assert(node.every(Number.isFinite),id+' '+angle)
  if(id==='riseFront'||id==='kneel'||id==='cover'){
   for(const l of a.m.leg){
    assert(l.knee.y<=-5,id+' knee')
    assert(l.toe.y<=.01&&l.heel.y<=.01,id+' sole')
   }
  }
  a.targets.forEach(({x,y,lane,k},i)=>{
   if(k<1||id==='rail')return
   const target=scene.world(x,y,lane),v=p.arms[i].hand
   assert(Math.hypot(v[0]+origin[0]-target[0],v[1]+origin[1]-target[1])<.01,id+' contact')
   contacts++
  })
 }
 poses++
}
for(const shot of S.shots){
 const {id,pair,group}=shot
 let prev
 for(let i=0;i<shot.frames;i++){
  const f=S.sample(id,i/(shot.frames-1))
  if(prev&&id==='escape')assert(Math.abs(f.cast[0].m.hip.x-prev.x)<63,'Escape root jump at '+i)
  prev=f.cast[0].m.hip
  for(const angle of F3Motion.views)check(f,angle)
  frames++
 }
 for(const {outfit,head} of (group===12||group===18)?F3Wardrobe.undead:F3Wardrobe.pairs){
  const f=S.sample(id,.54,outfit+'/'+head)
  assert(f.cast.every(a=>Number.isFinite(a.m.hip.x+a.m.ear.y+a.m.arm[0].wrist.x)),id+' swap')
  swaps++
 }
 assert.deepEqual(S.sample(id,.63,pair).cast[0].m,S.sample(id,.63,pair).cast[0].m)
}
console.log({frames,poses,contacts,swaps,rearFrames})
prepare(async(p,out)=>{
 await p.selectOption('#group','15')
 await p.selectOption('#shot','pillion')
 await p.click('#forward')
 await p.screenshot({path:path.join(out,'mobile.png')})
 await p.click('#all')
 const pending=p.waitForEvent('download')
 await p.click('#save')
 const file=await pending
 assert.equal(fs.readFileSync(await file.path()).toString('ascii',1,4),'PNG')
 console.log(await p.evaluate(()=>{
  if(document.documentElement.scrollWidth>innerWidth||!multi||frame!==1||current.id!=='pillion')throw Error('UI')
  const c=document.createElement('canvas'),g=c.getContext('2d',{willReadFrequently:true})
  c.width=240;c.height=244
  let n=0
  for(const shot of S.shots)for(const v of V){
   for(const u of [0,.34,.58,.84,1]){
    g.clearRect(0,0,c.width,c.height)
    S.panel(g,S.sample(shot.id,u),v,0,0,c.width,c.height,'alpha')
    const image=new Uint32Array(g.getImageData(0,0,c.width,c.height).data.buffer)
    if(!image.some(Boolean))throw Error('Blank '+shot.id+' '+v+' '+u)
    n++
   }
  }
  return {draws:n,controls:'OK'}
 }))
})
