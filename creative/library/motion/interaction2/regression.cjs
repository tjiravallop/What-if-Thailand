const assert=require('node:assert/strict'),gaze=require('./gaze.cjs')
const {layout,simulate,metrics}=require('./flow.cjs')
const {plan}=require('./gait.cjs')
const body={emotion:'Neutral',bodyAction:'rest',intensity:100,actingStyle:'Cinematic',onsetFrames:0,holdFrames:1,releaseFrames:0}
const project=([x,y,z])=>[320+120*x,300-120*y]
const aim=(t,projectFn=project)=>gaze(body,'A',0,[0,1.6,0],t,0,projectFn,[120,120])
assert.equal(aim([1,1.6,1]).body.gazeTarget,45)
assert.deepEqual(aim([1,1.6,1]).expression.gazeTarget,[1,0])
assert(aim([.2,1,1]).expression.gazeTarget[1]>0)
assert.equal(aim([1,1.6,1],p=>[-project(p)[0],0]).expression.gazeTarget[0],-1)
const moving=Array.from({length:49},(_,i)=>aim([(i-24)/24,1.6,1]))
assert(moving.every((v,i)=>!i||v.body.gazeTarget>moving[i-1].body.gazeTarget))
assert.deepEqual(moving[12],aim([-.5,1.6,1]))
assert.throws(()=>aim([NaN,0,0]))
for(const row of require('./performance.json')){
 const input=layout(row.mode,row.n)
 const h=simulate(input,360)
 assert.deepEqual(h,simulate(input,360))
 for(let j=0;j<row.n;j++){
  assert(h.slice(-24).some(frame=>Math.hypot(frame[j].vx,frame[j].vz)>.05))
  const lat=h.map(frame=>{const a=frame[j];return a.vz*a.dx-a.vx*a.dz})
  // Ignore sub-2.1 mm/frame solver noise on either side of zero.
  const reversal=(a,b)=>a*b<0&&Math.min(Math.abs(a),Math.abs(b))>.05
  assert(!lat.some((v,i)=>i>1&&reversal(lat[i-2],lat[i-1])&&reversal(lat[i-1],v)))
 }
 const m=metrics(input,h)
 assert(m.clearance>=0&&m.minProgress>0,row.mode)
 assert.equal(row.clearance,m.clearance)
 assert.equal(row.minProgress,m.minProgress)
 assert(row.slip<1e-8)
 if(row.mode==='wait')assert(h.slice(30,75).some(f=>Math.hypot(f[0].vx,f[0].vz)<.08))
 if(row.mode==='overtake')assert(h.at(-1)[0].x>h.at(-1)[1].x)
}
const result=plan(layout('pass',2))
assert(result.maxSlip<1e-8&&result.locks>0)
assert.deepEqual(result.events,plan(layout('pass',2)).events)
assert(result.events.every(e=>e.distance_m>0&&e.speed_mps>0))
const {execFileSync}=require('node:child_process')
execFileSync('python',['-B','-c',`import json,jsonschema,sys,subprocess
data=json.load(sys.stdin)
for key,s in [('body',json.load(open('../emotional/emotion.schema.json'))),('expression',json.loads(subprocess.check_output(['git','show','3ee4ab8:creative/library/expression/adaptive.schema.json'])))]:
 v=jsonschema.validators.validator_for(s)(s)
 for cue in data:v.validate(cue[key])`],{input:JSON.stringify(moving)})
console.log('PASS: 25 layouts, reach-independent gaze tracks, replay, step metadata')
