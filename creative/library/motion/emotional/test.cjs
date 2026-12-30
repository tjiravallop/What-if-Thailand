const {sets,config}=require('./trials.cjs')
const {pairs}=require('../test.cjs')
const {collect}=require('../contacts.cjs')
const assert=require('node:assert/strict')
const base=config(pairs[0],sets.Gallery[0])
const {catalog,cues}=base.motionTrack.body
for(const style of ['Subtle','Cinematic','Cartoon','Comedy']){
 for(const emotion in catalog){
  const cue={...cues[0],actingStyle:style,emotion,bodyAction:catalog[emotion][0],intensity:100}
  WitBody.bind([cue],catalog,54)
  assert.throws(()=>WitBody.bind([{...cue,intensity:101}],catalog,54))
 }
}
F3Wardrobe.ready.then(()=>{
 for(const [j,trial] of sets.Stride.entries()){
  const cfg=config(pairs[j%3],trial)
  const {body,...track}=cfg.motionTrack
  const t=WitMotion.compile(cfg),raw=WitMotion.compile({...cfg,motionTrack:track})
  const opts={actor:'test',surface:'landing_tile'}
  assert.deepEqual(collect(t,opts),collect(raw,opts))
  const feet=p=>p.legs.flatMap(l=>[l.foot,l.heel,l.toe])
  for(let i=t.end-1;i>=0;i--){
   const p=t.pose(i).p,b=raw.pose(i).p
   assert.deepEqual(feet(p),feet(b))
   if(i===t.end-1)assert.deepEqual(WitMotion.joints(p),WitMotion.joints(b))
  }
 }
 console.log('OK: six gait tracks, foot markers, contacts and release')
})
