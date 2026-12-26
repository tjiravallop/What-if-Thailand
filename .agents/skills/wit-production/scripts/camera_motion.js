// Logical 1080x1920 camera solver. Metres, +Y up, yaw from +Z toward +X.
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory()
  else root.F3CameraMotion = factory()
})(globalThis, function () {
  'use strict'
  const RAD = Math.PI/180
  const pixels = {full:1280, medium:2200, close:3500}
  const safe = Object.freeze({left:120, right:900, top:180, bottom:1020})
  const clamp = (v,min,max) => Math.max(min,Math.min(max,v))
  const point = p => Array.isArray(p) && p.length===3 && p.every(Number.isFinite)
  const id = v => typeof v==='string' && /^[A-Za-z0-9_-]+$/.test(v)
  function check(ok,message) {
    if (!ok) throw new RangeError(message)
  }
  // Project a world point using a level key from compile(). No matrix library.
  function project(key, p) {
    const [x,y,z] = key.eye
    const nx=x-key.target[0], nz=z-key.target[2], length=Math.hypot(nx,nz)
    const depth=((x-p[0])*nx+(z-p[2])*nz)/length
    check(depth>.05 && depth<100,'point outside camera depth range')
    const scale=960/Math.tan(key.fovY*RAD/2)/depth
    return [540+scale*((p[0]-x)*nz-(p[2]-z)*nx)/length,960-scale*(p[1]-y)]
  }

  // Camera shake offsets in logical pixels, sampled by absolute local frame.
  function shake(mode,f,trigger) {
    const t=f/24
    if (mode==='steady') return [0,0]
    if (mode==='shock') {
      const s=(f-trigger)/24
      if (s<0) return [0,0]
      const amp=42*Math.exp(-7*s)
      return [amp*Math.cos(38*s),amp*Math.sin(50*s)]
    }
    const speed=mode==='walk'?10:16, a=mode==='walk'?7:15
    return [a*Math.sin(speed*t),a*1.4*Math.sin(speed*t*2)]
  }

  // Choose a bearing that puts the near actor at shoulderX and the subject
  // at faceX without crossing the line between them. All offsets are slopes.
  function overShoulder(face,near,side,focal,faceX) {
    const dx=near.at[0]-face[0], dz=near.at[2]-face[2]
    const gap=Math.hypot(dx,dz)
    const back=Math.max(.48,focal*.085/470)*near.height
    const tx=(faceX-540)/focal
    const shoulderX=side==='left' ? -80 : 1160
    const sx=(shoulderX-540)/focal
    const sine=(tx-sx)*back/(gap*Math.hypot(1,tx))
    check(gap>.35 && Math.abs(sine)<1,'OTS requires separated actors')
    const offset=Math.atan(tx)+Math.asin(sine)
    check(Math.cos(offset)>0,'OTS subject must be behind shoulder')
    return {angle:Math.atan2(dx,dz)+offset, distance:back+gap*Math.cos(offset)}
  }

  function compile({frames,camera}, sampleActors) {
    check(Number.isSafeInteger(frames) && frames>=2 && typeof sampleActors==='function','frames or actor sampler')
    check(camera && typeof camera==='object','camera required')
    const {preset,target,shoulder,framing='medium',side='center',yaw=0,fovY=40,
      arc=90,from=1.25,to=.9,shake:mode='steady',trigger=0}=camera
    check(['tracking','dolly','orbit','ots','closeup'].includes(preset),'preset')
    check(id(target) && Object.hasOwn(pixels,framing),'target or framing')
    check(['left','center','right'].includes(side),'side')
    check(['steady','walk','run','shock'].includes(mode),'shake')
    check(Number.isInteger(trigger) && trigger>=0 && trigger<frames,'trigger')
    check(Number.isFinite(fovY) && fovY>=20 && fovY<=75,'fovY')
    check(Number.isFinite(yaw) && Number.isFinite(arc) && Math.abs(arc)<=360,'yaw or arc')
    check([from,to].every(v=>Number.isFinite(v) && v>0),'dolly distance factors')
    const ots=preset==='ots'
    if (ots) check(id(shoulder) && shoulder!==target && side!=='center','OTS shoulder and side')
    const focal=960/Math.tan(fovY*RAD/2)
    const size=pixels[preset==='closeup'?'close':framing]

    return function sample(f) {
      check(Number.isInteger(f) && f>=0 && f<frames,'local frame out of range')
      const actors=sampleActors(f)
      function resolve(name) {
        const matches=actors.filter(a=>a.id===name)
        check(matches.length===1,'missing or duplicate actor '+name)
        const a=matches[0]
        check(point(a.at) && a.at[1]===0 && Number.isFinite(a.height) && a.height>0,'actor position or height')
        return a
      }
      const actor=resolve(target), h=actor.height
      const face=actor.eyes ?? [actor.at[0],.91*h,actor.at[2]]
      check(point(face) && face[1]>0,'eyes')
      const u=f/(frames-1), ease=u*u*(3-2*u)
      const [sx,sy]=shake(mode,f,trigger)
      const offset=side==='center'?0:(side==='left'?-1:1)*(ots?-115:115)
      const wantX=510+offset+sx
      let angle=(yaw+(preset==='orbit'?arc*ease:0))*RAD
      let distance=focal*h/size
      if (preset==='dolly') distance*=from+(to-from)*ease
      if (ots) {
        const placement=overShoulder(face,resolve(shoulder),side,focal,wantX)
        angle=placement.angle
        distance=placement.distance
      }
      // Reserve eye-to-hair/chin margins, plus 30 logical pixels before subtitles.
      // A tight dolly may need to stop early. Never move an OTS eye through its shoulder.
      const halfWidth=(safe.right-safe.left)/2-1
      const minDistance=focal*h*Math.max(.085/halfWidth,.10/(620-safe.top-1),.11/(safe.bottom-620-1))
      if (ots) check(distance>=minDistance,'OTS framing too tight for safe area')
      const requestedDistance=distance
      distance=Math.max(distance,minDistance)
      const wantY=(size===pixels.full?590:620)+sy
      if (size===pixels.full && !ots) {
        // Keep the ground anchor above the bottom of the master even during shake.
        distance=Math.max(distance,focal*face[1]/(1860-clamp(wantY,580,720)))
      }
      const scale=focal/distance
      const rx=.085*h*scale, up=.10*h*scale, down=.11*h*scale
      const x=clamp(wantX,safe.left+rx,safe.right-rx)
      const y=clamp(wantY,
        Math.max(580,safe.top+up),Math.min(720,safe.bottom-down))
      if (ots) {
        const near=resolve(shoulder)
        const depth=distance-(near.at[0]-face[0])*Math.sin(angle)-(near.at[2]-face[2])*Math.cos(angle)
        const centre=540+((x-540)*distance+focal*((near.at[0]-face[0])*Math.cos(angle)
          -(near.at[2]-face[2])*Math.sin(angle)))/depth
        const radius=focal*near.height*.085/depth
        check(side==='left' ? centre+radius<x-rx : centre-radius>x+rx,'OTS foreground covers face')
      }
      const rightShift=(540-x)/scale
      const cx=face[0]+rightShift*Math.cos(angle), cy=face[1]+(y-960)/scale
      const cz=face[2]-rightShift*Math.sin(angle)
      const key={f,eye:[cx+distance*Math.sin(angle),cy,cz+distance*Math.cos(angle)],
        target:[cx,cy,cz],fovY,ease:'linear'}
      check(point(key.eye) && cy>0 && distance>.05 && distance<100,'camera outside valid range')
      const head={x0:x-rx,y0:y-up,x1:x+rx,y1:y+down}
      return {key, head, eyePx:[x,y], pixelsPerMetre:scale,
        adjusted:distance!==requestedDistance || x!==wantX || y!==wantY}
    }
  }
  return {compile,project,safe}
})
