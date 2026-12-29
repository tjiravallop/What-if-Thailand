// Two 11-frame extracts only. Use an unpacked 0cf9c3d adapter as the reference.
const {createCanvas}=require('./setup.cjs')
const {actor}=require('./test.cjs')
const assert=require('node:assert/strict')
const fs=require('node:fs')
const current=WitMotion
require(require('node:path').resolve(process.argv[2]))
const previous=WitMotion
global.WitMotion=current
F3Wardrobe.ready.then(()=>{
 const cfg=actor('W05/T05')
 const tracks=[previous.compile(cfg),current.compile(cfg)]
 assert.deepEqual(tracks[0].waypoints,tracks[1].waypoints)
 const page=createCanvas(960,540),g=page.getContext('2d')
 const tile=createCanvas(768,768),ctx=tile.getContext('2d')
 let n=0
 for(const [id,center] of [['FLEE',160],['ESCAPE',517]]){
  for(let f=center-6;f<=center+4;f++){
   g.fillStyle='#102438';g.fillRect(0,0,960,540)
   g.font='bold 21px "DejaVu Sans"'
   g.fillStyle='#75edd2';g.fillText('MOTION   /   '+id+'      F'+f,22,35)
   g.fillStyle='#eff9ff';g.fillText('W05/T05     0.25x',727,35)
   const poses=tracks.map((t,i)=>{
    const p=t.draw(ctx,f,90),x=12+i*474
    g.save();g.beginPath();g.rect(x,54,462,428);g.clip()
    g.fillStyle='#dee9ec';g.fillRect(x,54,462,428)
    g.fillStyle='#b2c4cd';g.fillRect(x,450,462,32)
    const k=.91
    g.drawImage(tile,x+231-384*k,450-620*k,768*k,768*k)
    g.restore()
    g.fillStyle=i?'#75edd2':'#eff9ff';g.fillText(i?'02.1   /   SWING FILTER':'02   /   ORIGINAL',x+10,520)
    return p
   })
   assert.deepEqual(poses[0].hip,poses[1].hip)
   for(const [k,leg] of poses[0].legs.entries()){
    if(Math.max(leg.toe[1],leg.heel[1])>=-1.5)
     assert.deepEqual(leg.foot,poses[1].legs[k].foot)
   }
   fs.writeFileSync(process.argv[3]+'/cmp'+(n++)+'.png',page.toBuffer('image/png'))
  }
 }
})
