const assert=require('node:assert/strict'),path=require('node:path'),fs=require('node:fs')
const prepare=require('./browser.cjs')
global.F3Rig=require('../../output/f3-rig.js')
global.F3Wardrobe=require('../../output/f3-wardrobe.js')
require('../../../../.agents/skills/wit-production/scripts/angle.js')
require('./motion')
const lib=F3Motion
const phases={walk:.21,jump:.49,roll:.42,faceDown:.8,faceUp:.69}
let count=0
for(const {outfit,head} of F3Wardrobe.pairs)for(const motion of Object.keys(lib.names)){
 const a={motion,pair:outfit+'/'+head}
 assert(lib.seconds(a)>0)
 for(const angle of lib.views){
  const p=lib.pose({...a,angle},phases[motion])
  const points=[p.face,p.neck,p.hip,...p.arms.flatMap(l=>[l.sh,l.elbow,l.hand]),...p.legs.flatMap(l=>[l.h,l.knee,l.foot,l.toe,l.heel])]
  for(const point of points)assert(point.every(Number.isFinite))
  count++
 }
}
console.log(count,'samples from 260 outfit / portrait pairs')
function close(a,b,tol=1e-5){assert(Math.abs(a-b)<tol,a+' vs '+b)}
for(const pair of ['01/01A','02/02B','03/03A','04/04B','05/05A','12/12A'])for(const angle of lib.views){
 const walk=u=>lib.pose({pair,angle,motion:'walk'},u)
 // Both heels pass over the same world point throughout flat-foot stance.
 for(let i=0;i<2;i++){
  const foot=u=>walk(u+i*.5).legs[i].foot
  for(let axis=0;axis<3;axis++)close(foot(.11)[axis],foot(.40)[axis])
 }
 const prev=walk(1-1e-7),next=walk(1)
 for(let i=0;i<2;i++)for(let j=0;j<3;j++){
  close(prev.legs[i].foot[j],next.legs[i].foot[j],.01)
  close(prev.arms[i].hand[j],next.arms[i].hand[j],.01)
 }
 for(const motion of Object.keys(lib.names)){
  const at=u=>lib.pose({pair,motion,angle},u)
  const m=at(.5).m,end=at(1).m
  if(motion==='jump')assert(m.leg.every(l=>l.toe.y<-30))
  if(motion==='roll')assert(end.lean>6&&end.hip.x>300)
  if(motion==='faceDown')assert(end.lean>1.35&&end.arm.every(a=>a.palm.press>.99))
  if(motion==='faceUp')assert(end.lean< -1.4&&end.arm.every(a=>a.palm.press>.99))
 }
}
console.log('Contact, loop and end poses OK')
prepare(async(p,out)=>{
 const fit=await p.evaluate("("+fs.readFileSync(path.join(__dirname,"test_fit.js"),"utf8")+"\n)()")
 assert.equal(fit.pairs,F3Wardrobe.pairs.length+F3Wardrobe.undead.length)
 assert.equal(fit.poses,fit.pairs*24)
 console.log("Rig F",fit)
 await p.click('#pause')
 await p.selectOption('#cast','04/04B')
 await p.click('[value="roll"]')
 await p.click('#multi')
 await p.click('#next')
 await p.screenshot({path:path.join(out,'phone.png')})
 const download=p.waitForEvent('download')
 await p.click('#export')
 const png=await download
 assert.equal(fs.readFileSync(await png.path()).toString('ascii',1,4),'PNG')
 const data=await p.evaluate(()=>{
  if(innerWidth<document.documentElement.scrollWidth||!multi||play||motion!=='roll')throw Error('Viewer controls')
  const canvas=document.createElement('canvas'),g=canvas.getContext('2d',{willReadFrequently:true})
  canvas.width=352;canvas.height=360
  let n=0
  for(const pair of ['01/01A','07/07A','03/03A','04/04B','20/20A','12/12A'])
   for(const motion of Object.keys(lib.names))for(const angle of lib.views){
    const a={pair,motion,angle}
    for(let j=0;j<=16;j++){
     g.save();g.clearRect(0,0,352,360);g.translate(176,231);g.scale(.51,.51)
     lib.draw(g,a,j/16)
     g.restore()
     const buf=new Uint32Array(g.getImageData(0,0,352,360).data.buffer)
     if(!buf.some(Boolean))throw Error('Empty draw '+pair)
     for(let i=0;i<352;i++)if(buf[i]||buf[buf.length-1-i])throw Error('Unexpected edge '+pair+motion+angle+j)
     for(let i=0;i<buf.length;i+=352)if(buf[i]||buf[i+351])throw Error('Unexpected edge '+pair+motion+angle+j)
     n++
    }
   }
  return n
 })
 console.log(data,'draws, mobile UI and PNG export OK')
})
