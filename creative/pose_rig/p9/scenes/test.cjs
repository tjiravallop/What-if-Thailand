const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs')
const prepare=require('./browser.cjs')
global.F3Rig=require('../../output/f3-rig.js')
global.F3Wardrobe=require('../../output/f3-wardrobe.js')
for(const file of ['./catalog','./actions','../motion/motion','./drawing','./stage'])require(file)
const S=F3Scenes
let poses=0,contacts=0,frames=0,swaps=0
assert.equal(S.groups.length,8)
assert.equal(S.shots.length,54)
function check(data,angle){
 const {id}=data.shot
 const scene=S.project(data,angle)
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
 for(const {outfit,head} of group===12?F3Wardrobe.undead:F3Wardrobe.pairs){
  const f=S.sample(id,.54,outfit+'/'+head)
  assert(f.cast.every(a=>Number.isFinite(a.m.hip.x+a.m.ear.y+a.m.arm[0].wrist.x)),id+' swap')
  swaps++
 }
 assert.deepEqual(S.sample(id,.63,pair).cast[0].m,S.sample(id,.63,pair).cast[0].m)
}
console.log({frames,poses,contacts,swaps})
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
