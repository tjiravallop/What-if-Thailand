const assert=require('node:assert/strict')
const {compile,recipes,pairs}=require('./acting-qa.cjs')
const {collect}=require('./contacts.cjs')
const {createCanvas}=require('./setup.cjs')
const opts={actor:'ACT1',surface:'landing_tile'}
F3Wardrobe.ready.then(()=>{
 const pair=pairs[0],g=createCanvas(768,768).getContext('2d')
 const r=recipes[3]
 const t=compile(r,pair,16,{direction:-90,transition:'pose',speed:1.2,intensity:.7,
  anticipation:6,recovery:8,duration:112})
 assert.equal(t.end,128)
 assert(t.waypoints.at(-1).at[0]<0)
 assert.equal(t.ranges[1].action-t.ranges[1].first,6)
 const original=collect(t,opts)
 const terrain={ground_height:0,step_index:null,slope_angle:0,terrain_segment:'landing'}
 const patched=collect(t,{...opts,terrain:e=>e.frame>=16?terrain:null})
 assert(patched.events.length>0)
 assert.deepEqual(patched.events,original.events.map(e=>({...e,...terrain})))
 assert.throws(()=>collect(t,{...opts,terrain:{step_index:2.5}}))
 assert.throws(()=>compile(r,pair,0,{speed:0}))
 assert.throws(()=>compile(r,pair,0,{duration:5}))
 const fast=compile(recipes[4],pair,0,{speed:1.5,intensity:.2})
 assert(fast.end<100)
 const probe=f=>{fast.draw(g,f,90);return g.canvas.toBuffer('image/png')}
 const before=probe(28)
 probe(55)
 assert.deepEqual(probe(28),before)
 for(const recipe of recipes){
  const plan=WitActing.plan({acting:{recipe}},pair)
  assert.equal(plan.native,recipe.id==='A04')
 }
 console.log('OK: acting controls, terrain, backward seek, alternate transition')
})
