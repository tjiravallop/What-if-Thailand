// World-space motion planning only. No renderer, DOM, camera or previous-frame state.
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory()
  else root.F3WorldMotion = factory()
})(globalThis, function () {
  'use strict'
  const FPS = 24
  const RAD = Math.PI / 180
  // Human locomotion.js normal walk/run. Lead is measured in fractions of a full stride.
  const gait = {
    walk: {stance: .58, lead: 76/276, lift: .055},
    run:  {stance: .34, lead: 76/576, lift: .085}
  }
  const wrap = a => ((a % 360) + 360) % 360
  const yawTo = (dx, dz) => wrap(Math.atan2(dx, dz) / RAD)
  const lerp = (a,b,t) => a.map((x,i) => x + (b[i]-x)*t)
  const validId = id => typeof id === 'string' && /^[A-Za-z0-9_-]+$/.test(id)
  function check(value, message) {
    if (!value) throw new RangeError(message)
  }
  function cyclesAt(distance, stride, phase0) {
    // Avoid losing a touchdown when e.g. 0.3 / 0.1 rounds just below 3.
    const n = distance/stride + phase0
    const half = Math.round(n*2)/2
    return Math.abs(n-half)<1e-10 ? half : n
  }
  function floorPoint(p) {
    check(Array.isArray(p) && p.length === 3 && p.every(Number.isFinite) && p[1] === 0,
      'expected finite [x,0,z] metres')
    return p.slice()
  }

  // Pass the existing bound wardrobe rig and its calibrated master-unit scale.
  function strideFromRig(rig, motion, metresPerUnit) {
    check(!rig.zombie && Object.hasOwn(gait,motion), 'human walk or run required')
    check(Number.isFinite(metresPerUnit) && metresPerUnit > 0, 'invalid rig scale')
    const stride = rig.sample(motion,0).cycleTravel * metresPerUnit
    check(Number.isFinite(stride) && stride > 0, 'invalid cycleTravel')
    return stride
  }

  function pathFor(actor, frames) {
    const {id, motion, strideM, phase0=0, yaw=0, faceTarget, waypoints=[]} = actor
    check(validId(id), 'invalid actor id')
    check(motion === 'idle' || Object.hasOwn(gait,motion), id+' motion')
    check(Number.isFinite(yaw) && yaw >= 0 && yaw < 360, id+' yaw')
    check(Number.isFinite(phase0) && phase0 >= 0 && phase0 < 1, id+' phase0')
    check(Array.isArray(waypoints), id+' waypoints')
    const start = floorPoint(actor.at)
    let prev = start, frame = 0, distance = 0
    const segments = []
    for (const key of waypoints) {
      check(Number.isInteger(key?.f) && key.f > frame && key.f < frames, id+' frame order')
      const to = floorPoint(key.at)
      const dx = to[0]-prev[0], dz = to[2]-prev[2], len = Math.hypot(dx,dz)
      const speed = len * FPS / (key.f-frame)
      check(Number.isFinite(distance+len) && Number.isFinite(speed), id+' path overflow')
      segments.push({from:prev, to, first:frame, last:key.f, distance, len, speed,
        yaw:len ? yawTo(dx,dz) : null})
      distance += len
      prev = to
      frame = key.f
    }
    const travel = segments.filter(s => s.len > 0)
    if (motion === 'idle') check(!travel.length, id+' idle cannot travel')
    else {
      check(travel.length && Number.isFinite(strideM) && strideM > 0, id+' path and strideM required')
      // A sampled frame cannot skip either a stance or a complete swing.
      check(travel.every(s => s.speed / (FPS*strideM) < Math.min(gait[motion].stance,1-gait[motion].stance)),
        id+' gait undersampled at 24 fps')
    }

    function rootAt(f) {
      const s = segments.find(k => k.last > f)
      if (!s) return {at:prev.slice(), distance, speed:0}
      const t = (f-s.first)/(s.last-s.first)
      return {at:lerp(s.from,s.to,t), distance:s.distance+s.len*t, speed:s.speed}
    }
    function heading(d) {
      return travel.find(s => s.distance+s.len > d) || travel.at(-1)
    }
    function facing(root, partner) {
      if (!root.speed && partner) {
        const dx=partner[0]-root.at[0], dz=partner[2]-root.at[2]
        if (Math.hypot(dx,dz)>1e-8) return yawTo(dx,dz)
      }
      return heading(root.distance)?.yaw ?? yaw
    }

    // Determine a foot's world anchor at its *touchdown* distance. Extrapolate
    // the end tangents for strides that cross either shot boundary.
    function placement(cycle, leg, side) {
      // Derive swing destination and subsequent plant from the same cycle.
      // Match cyclesAt's tolerance when touchdown coincides with a turn.
      const d = (cycle-leg*.5-phase0)*strideM
      const s = heading(d+strideM*1e-10)
      const point = lerp(s.from,s.to,(d-s.distance)/s.len)
      const a = s.yaw*RAD
      const lead = gait[motion].lead * strideM
      return [point[0]+Math.sin(a)*lead+Math.cos(a)*side, 0,
              point[2]+Math.cos(a)*lead-Math.sin(a)*side]
    }
    // During a hold, bring a swinging foot to the floor and lift it back
    // before resuming. Do not replant a supporting foot or advance gait time.
    function restWeight(f) {
      const next = travel.find(s => s.last>f)
      if (next && next.first<=f) return 0
      const last = travel.findLast(s => s.last<=f)
      const enter = last ? f-last.last : Infinity
      const exit = next ? next.first-f : Infinity
      return Math.min(1,enter/3,exit/3)
    }
    function foot(cycles, leg, rest) {
      const side = leg ? .085 : -.085
      if (motion === 'idle') {
        return {planted:true, at:[start[0]+side*Math.cos(yaw*RAD),0,start[2]-side*Math.sin(yaw*RAD)]}
      }
      const {stance,lift} = gait[motion]
      const cycle = Math.floor(cycles+leg*.5)
      const phase = cycles+leg*.5-cycle
      const at = placement(cycle,leg,side)
      if (phase <= stance) return {planted:true, at}
      const u = (phase-stance)/(1-stance)
      const swing = lerp(at,placement(cycle+1,leg,side),u*u*(3-2*u))
      swing[1] = Math.sin(Math.PI*u)*strideM*lift*(1-rest)
      return {planted:rest===1, at:swing}
    }
    function sample(f, partner) {
      const root = rootAt(f)
      const cycles = motion === 'idle' ? phase0 : cyclesAt(root.distance,strideM,phase0)
      const rest = restWeight(f)
      const feet = [0,1].map(i => foot(cycles,i,rest))
      const contacts = []
      if (motion !== 'idle' && f > 0) {
        const last = cyclesAt(rootAt(f-1).distance,strideM,phase0)
        feet.forEach((p,i) => {
          if (p.planted && Math.floor(cycles+i*.5)>Math.floor(last+i*.5))
            contacts.push({frame:f,actor:id,leg:i,fx:'step'})
        })
      }
      return {id,motion,rest,...root,yaw:facing(root,partner),phase:cycles%1,
        cyclesPerSecond:motion==='idle'?0:root.speed/strideM,feet,contacts}
    }
    return {id,faceTarget,rootAt,sample}
  }

  function compile({frames,actors}) {
    check(Number.isSafeInteger(frames) && frames >= 2, 'frames')
    check(Array.isArray(actors), 'actors')
    const paths = actors.map(a=>pathFor(a,frames))
    const ids = new Map(paths.map(p=>[p.id,p]))
    check(ids.size===paths.length,'duplicate actor id')
    for (const p of paths) {
      if (p.faceTarget !== undefined)
        check(p.faceTarget!==p.id && ids.has(p.faceTarget),p.id+' faceTarget')
    }
    return f => {
      check(Number.isInteger(f) && f>=0 && f<frames,'local frame out of range')
      return paths.map(p=>p.sample(f,ids.get(p.faceTarget)?.rootAt(f).at))
    }
  }
  return {compile, strideFromRig}
})
