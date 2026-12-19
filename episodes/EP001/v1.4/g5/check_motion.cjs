// No image synthesis. Exercise actor samples and the two contact windows.
const fs=require('node:fs'), path=require('node:path')
const assert=require('node:assert/strict')
const W=require('../../../../creative/pose_rig/output/f3-wardrobe.js')
const A=path.join(__dirname,'../g4')
const read=p=>JSON.parse(fs.readFileSync(path.join(A,p),'utf8'))
const prepare=require('./full.js')
;(async()=>{
 let count=0,peak=0,where
 for(const [j,r] of read('index.json').entries()){
  if(r.p0)continue
  const s=read(r.stack)
  const sample=await prepare({i:j+1,s,assets:{}},W)
  const prev={}
  for(let f=r.start;f<r.endExclusive;f++){
   const cast=sample(f,false,true)
   for(const [id,{m,world}] of Object.entries(cast)){
    const points=[m.ear,m.hip,m.neck,...m.arm.flatMap(a=>[a.shoulder,a.elbow,a.wrist]),...m.leg.flatMap(l=>[l.knee,l.ankle])]
    points.forEach((p,k)=>{
     const a=world(p),b=prev[id+k]||a
     assert.ok(a.every(Number.isFinite),[id,k,f].join('/'))
     const delta=Math.hypot(a[0]-b[0],a[1]-b[1])
     if(delta>peak){peak=delta;where=[id,k,f]}
     prev[id+k]=a
    })
   }
   // Transfer the approved Z02 jaw landmark from the 4.03x pilot crop.
   const u=(f-s.start)/(s.endExclusive-s.start-1)
   if([19,20].includes(j+1)&&u>=.4&&u<=.55){
    const z=cast.Z01,ear=z.world(z.m.ear),scale=z.c.scale/4.03
    const x=ear[0]-112*scale,y=ear[1]+154*scale
    const post=s.layers.find(l=>l.id==='occluder')
    assert.ok(x>post.x+8&&x<post.x+post.w-8,'post '+f)
    const a=j===18?cast.G02:cast.G03
    const arm=a.m.arm[j===18?1:0]
    const [ax,ay]=a.world(arm.shoulder),[bx,by]=a.world(arm.elbow)
    const d=j===18?Math.hypot(...a.world(arm.wrist).map((v,n)=>v-[x,y][n])):
       Math.abs((bx-ax)*(ay-y)-(ax-x)*(by-ay))/Math.hypot(bx-ax,by-ay)
    assert.ok(d<18,'contact '+f+' '+d)
   }
   count++
  }
 }
 assert.equal(count,3240)
 console.log(count,'non-pilot frames, max joint step',peak,where)
})()
