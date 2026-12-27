// No image synthesis. Exercise actor samples and the two contact windows.
const fs=require('node:fs'), path=require('node:path')
const assert=require('node:assert/strict')
const W=require('../../../../creative/pose_rig/output/f3-wardrobe.js')
// Use the renderer's actual staging, including cross-cut cast overrides.
const python=path.resolve(__dirname,'../../../../.venv/bin/python')
const staged=JSON.parse(require('node:child_process').execFileSync(
 fs.existsSync(python)?python:'python3',
 ['-c','from render import plan,json; print(json.dumps({i:s for i,s,_ in plan()}))'],
 {cwd:__dirname,encoding:'utf8',maxBuffer:8*1024*1024}
))
const prepare=require('./full.js')
;(async()=>{
 let count=0,peak=0,where
 let door
 for(const [num,s] of Object.entries(staged)){
  const j=Number(num)-1,r=s
  const sample=await prepare({i:j+1,s,assets:{}},W)
  const prev={}
  for(let f=r.start;f<r.endExclusive;f++){
   const cast=sample(f,false,true)
   if(f===2421||f===2422){
    const joints=Object.fromEntries(Object.entries(cast).map(([id,{m,world}])=>
     [id,[m.ear,m.hip,...m.arm.flatMap(a=>[a.elbow,a.wrist]),...m.leg.map(l=>l.ankle)].map(world)]))
    if(f===2421)door=joints
    else assert.deepEqual(joints,door,'platform cut')
   }
   if(j===31&&f>=2830){
    const {m,world}=cast.G01
    const ear=world(m.ear),hand=world(m.arm[1].wrist)
    assert.ok(Math.hypot(hand[0]-ear[0],hand[1]-ear[1])<180,'handset '+f)
   }
   for(const [id,{m,world}] of Object.entries(cast)){
    if(j===3||j===5){
     for(const leg of m.leg){
      const [x,y]=world(leg.ankle)
      // Projected lane edge in the two street crops.
      const curb=j===3?808+.142*(y-830):840+.142*(y-390)
      assert.ok(x>curb,'pedestrian in traffic '+id+' '+f)
     }
    }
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
    assert.ok(Math.abs(x-(j===18?668:574))<post.w*.21-2,'post '+f)
    const a=j===18?cast.G02:cast.G03
    const arm=a.m.arm[j===18?1:0]
    const [ax,ay]=a.world(arm.shoulder),[bx,by]=a.world(arm.elbow)
    const d=j===18?Math.hypot(...a.world(arm.wrist).map((v,n)=>v-[x,y][n])):
       Math.abs((bx-ax)*(ay-y)-(ax-x)*(by-ay))/Math.hypot(bx-ax,by-ay)
    assert.ok(d<18,'contact '+f+' '+d)
   }
   if(j===19 && u>.85){
    const a=cast.G03,arm=a.m.arm
    const p=a.world(arm[1].wrist),q=a.world(arm[0].shoulder)
    assert.ok(Math.hypot(p[0]-q[0],p[1]-q[1])<95,'upper arm reaction '+f)
   }
   count++
  }
 }
 assert.equal(count,3240)
 console.log(count,'non-pilot frames, max joint step',peak,where)
})()
