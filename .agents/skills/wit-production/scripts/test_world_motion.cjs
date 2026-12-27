const test = require('node:test')
const assert = require('node:assert/strict')
const {compile,strideFromRig} = require('./world_motion.js')
const near = (a,b) => assert.ok(Math.abs(a-b)<1e-9, a+' != '+b)
const walker = {id:'a',at:[0,0,0],motion:'walk',strideM:1,
  waypoints:[{f:24,at:[0,0,1]},{f:48,at:[2,0,1]}]}
const listener = {id:'b',at:[2,0,2],motion:'idle',yaw:180,faceTarget:'a'}

test('24 fps, distance drives phase across turns and speed changes',()=>{
  const at=compile({frames:49,actors:[walker]})
  assert.deepEqual(at(0)[0].at,[0,0,0])
  assert.deepEqual(at(24)[0].at,[0,0,1])
  assert.deepEqual(at(48)[0].at,[2,0,1])
  for(const [f,yaw,speed,distance] of [[6,0,1,.25],[24,90,2,1],[33,90,2,1.75],[48,90,0,3]]) {
    const a=at(f)[0]
    near(a.distance,distance)
    near(a.speed,speed)
    near(a.cyclesPerSecond,speed)
    near(a.phase,distance%1)
    near(a.yaw,yaw)
  }
})

test('support targets stay exactly fixed in world space through a corner',()=>{
  const at=compile({frames:49,actors:[{...walker,phase0:.2}]})
  for(const actor of [at(23)[0],at(24)[0],at(25)[0]]) {
    assert.equal(actor.feet[0].planted,true)
    assert.deepEqual(actor.feet[0].at,at(22)[0].feet[0].at)
  }
  let prev
  for(let f=0;f<49;f++){
    const a=at(f)[0]
    a.feet.forEach((p,i)=>{
      assert.ok(p.at[1]>=0)
      if(p.planted){
        assert.equal(p.at[1],0)
        if(prev?.feet[i].planted) assert.deepEqual(p.at,prev.feet[i].at)
      }
    })
    prev=a
  }
})

test('step events, out-of-order access and slice boundaries',()=>{
  const at=compile({frames:49,actors:[walker]})
  const samples=Array.from({length:49},(_,f)=>at(f)[0])
  assert.deepEqual(samples.flatMap(a=>a.contacts.map(c=>[c.frame,c.leg])),
    [[12,1],[24,0],[30,1],[36,0],[42,1],[48,0]])
  const back=compile({frames:49,actors:[walker]})
  for(let f=48;f>=0;f--) assert.deepEqual(back(f)[0],samples[f])
  const decimal=compile({frames:49,actors:[{...walker,strideM:.1,waypoints:[{f:48,at:[.3,0,0]}]}]})
  assert.equal(decimal(48)[0].contacts.length,1)
})

test('running includes flight and a hold settles both feet without phantom steps',()=>{
  const at=compile({frames:61,actors:[{...walker,motion:'run',strideM:2,faceTarget:'b',
    waypoints:[{f:12,at:[0,0,.8]},{f:36,at:[0,0,.8]},{f:60,at:[2,0,.8]}]},listener]})
  assert.ok(at(12)[0].feet.every(p=>!p.planted))
  for(let f=15;f<=33;f++){
    const [a,b]=at(f)
    assert.ok(a.feet.every(p=>p.planted && p.at[1]===0))
    assert.deepEqual(a.feet,at(15)[0].feet)
    near(a.phase,.4)
    near(a.speed,0)
    near(a.yaw,Math.atan2(2,1.2)*180/Math.PI)
    near(b.yaw,a.yaw+180)
    assert.deepEqual(a.contacts,[])
  }
  near(at(36)[0].yaw,90)
  near(at(60)[1].yaw,180)
})

test('reject invalid plans, floor height, cross references and aliasing',()=>{
  const make=a=>compile({frames:49,actors:[{...walker,...a}]})
  for(const bad of [{at:[0,1,0]},{at:[NaN,0,0]},{faceTarget:'unknown'},{faceTarget:'a'},
    {motion:'swim'},{strideM:.001},{phase0:1},{waypoints:[]},{strideM:Infinity},
    {waypoints:[{f:0,at:[1,0,0]}]},{waypoints:[{f:49,at:[0,0,1]}]}])
    assert.throws(()=>make(bad),RangeError)
  assert.throws(()=>compile({frames:49,actors:[walker,walker]}),/duplicate/)
  const at=make({})
  for(const f of [-1,49,.5]) assert.throws(()=>at(f),RangeError)
})

test('real F3 walk/run phase, lead and stance across two wardrobe pairs',()=>{
  const wardrobe=require('../../../../creative/pose_rig/output/f3-wardrobe.js')
  for(const pair of ['01/01A','19/19A']){
    const rig=wardrobe.bind(...pair.split('/'))
    for(const motion of ['walk','run']){
      const metresPerUnit=.0035
      const strideM=strideFromRig(rig,motion,metresPerUnit)
      const at=compile({frames:101,actors:[{...walker,motion,strideM,
        waypoints:[{f:100,at:[0,0,strideM*2]}]}]})
      for(let f=0;f<=100;f++){
        const a=at(f)[0],pose=rig.sample(motion,a.phase)
        a.feet.forEach((foot,i)=>{
          if(!foot.planted) return
          const leg=pose.leg[i]
          near(Math.max(leg.heel.y,leg.toe.y),0)
          // Recover the unrolled sole pivot from the real heel/toe contact.
          const pivot=leg.angle<0 ? leg.heel.x+pose.foot.heel : leg.toe.x-pose.foot.toe
          near(foot.at[2],a.at[2]+pivot*metresPerUnit)
        })
      }
    }
  }
})

test('fractional strides select the same outgoing corner for swing and touchdown',()=>{
  let seed=123
  const rand=()=>((seed=seed*16807%2147483647)/2147483647)
  for(let i=0;i<2000;i++){
    const strideM=Math.round(80+rand()*60)/100, phase0=Math.round(rand()*99)/100
    const d=Math.round((1-phase0)*strideM*10000)/10000
    const at=compile({frames:81,actors:[{...walker,strideM,phase0,
      waypoints:[{f:40,at:[0,0,d]},{f:80,at:[1,0,d]}]}]})
    const prev=at(39)[0].feet[0], land=at(40)[0].feet[0]
    assert.ok(!prev.planted && land.planted)
    near(land.at[0],76/276*strideM)
    near(land.at[2],d+.085)
    assert.ok(Math.hypot(...prev.at.map((v,j)=>v-land.at[j]))<.02)
    assert.deepEqual(land,at(41)[0].feet[0])
  }
})
