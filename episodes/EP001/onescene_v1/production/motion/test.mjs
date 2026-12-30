import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {prepare} from './onescene.mjs'
const load=f=>JSON.parse(readFileSync(new URL(f,import.meta.url)))
const m=load('motion-manifest.json'),s=load('../EP001_V5_1.json')
const {sample,routeSegments}=prepare(m)
assert.equal(m.totalFrames,s.totalFrames)
assert.equal(m.totalFrames,3240)
assert.equal(Object.keys(m.takes).length,31)
for(const [i,shot] of m.shots.entries()){
 const t=s.shots[i]
 assert.deepEqual([shot.id,shot.start,shot.end,shot.takeId,shot.acting,shot.sfx],[t.id,t.f0,t.f1+1,t.takeId,t.acting,t.sfx])
 assert.equal(shot.start,i?m.shots[i-1].end:0)
 for(const a of shot.actors)for(const id of a.motionIds){
  const row=m.bindings[id]
  assert(row&&row.status!=='MISSING')
  assert.equal(a.zombie,row.domain==='zombie')
 }
 for(const e of shot.audioEvents)assert(sample(e.frame).audioEvents.some(q=>q.event===e.event))
}
const frames=Array.from({length:3240},(_,i)=>sample(i))
for(let i=3239;i>=0;i--){
 const f=sample(i)
 assert.deepEqual(f,frames[i])
 assert(Object.values(f.channels).every(Number.isFinite))
}
for(let i=0;i<12;i++)assert.equal(sample(36+i).source.frame,684+i)
for(let i=0;i<48;i++)assert.equal(sample(3024+i).source.frame,Math.min(736+i,742))
assert.deepEqual(routeSegments.map(a=>a.length),[132,60])
assert.equal(sample(1125).g03.support,'L')
assert.deepEqual([1208,1216,1222,1223].map(f=>sample(f).g03.support),["R","L","R","both"])
for(let i=1126;i<=1128;i++)assert.equal(sample(i).g03.leftTouch,1)
for(let i=2994;i<=3023;i++)assert.equal(sample(i).channels.strapOffset,0)
for(let i=3227;i<=3238;i++)assert.equal(sample(i).channels.chinYawDeg,142)
assert(sample(3132).channels.chinYawDeg<180)
assert.equal(sample(3239).channels.black,1)
const timed=prepare(m,{V51_S06:{start:216,end:350},V51_S35:{start:2112,end:2260,marks:{2206:2210}},
 V51_S48:{start:3072,end:3190,pauseStart:3120,resume:3132}})
assert.equal(timed.sample(350).audioEvents[0].event,'bus_fold')
assert.equal(timed.sample(2210).channels.fingerStop,2)
assert.throws(()=>prepare(m,{V51_S03:{start:80,end:209}}))
assert.throws(()=>prepare(m,{V51_S34:{start:2016,end:2100,bangChak:2063}}))
assert.throws(()=>prepare(m,{V51_S45:{start:2892,end:2945}}))
assert.throws(()=>prepare(m,{V51_S48:{start:3072,end:3190}}))
assert.throws(()=>prepare(m,{V51_S19:{start:1032,end:1160,marks:{1082:1083}}}))
console.log('OK 49 shots / 3240 frames / replay, continuity, seek, retiming')
