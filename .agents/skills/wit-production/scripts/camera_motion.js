// Logical 1080x1920 camera solver. Metres, +Y up, yaw from +Z toward +X.
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory(require('./camera_scale.js'))
  else root.F3CameraMotion = factory(root.F3CameraScale)
})(globalThis, function (scale2D) {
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
  function project(key, p, rollDeg=0) {
    const [x,y,z] = key.eye
    const nx=x-key.target[0], nz=z-key.target[2], length=Math.hypot(nx,nz)
    const depth=((x-p[0])*nx+(z-p[2])*nz)/length
    check(depth>.05 && depth<100,'point outside camera depth range')
    const scale=960/Math.tan(key.fovY*RAD/2)/depth
    return rotate(540+scale*((p[0]-x)*nz-(p[2]-z)*nx)/length,960-scale*(p[1]-y),rollDeg)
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

  // Read only local samples. Looking across a reversal eases the lead through
  // centre without needing the preceding worker's camera state.
  function leadAt(f,frames,read,angle) {
    const lo=Math.max(0,f-4), hi=Math.min(frames-1,f+4)
    let current=read(lo), lateral=0
    for(let i=lo+1;i<=hi;i++){
      const next=read(i)
      const dx=next.at[0]-current.at[0], dz=next.at[2]-current.at[2]
      const distance=Math.hypot(dx,dz)
      if(distance>1e-8) lateral+=(dx*Math.cos(angle)-dz*Math.sin(angle))/distance
      else if(Number.isFinite(current.yaw)) lateral+=Math.sin(current.yaw*RAD-angle)
      current=next
    }
    const dir=clamp(lateral/(hi-lo),-1,1)
    // Blend the previous neutral centre (510) into 38% / 62% of the master.
    const centre=510+30*Math.abs(dir)
    return scale2D.leadLockX(0,1080*.12,dir,centre).actorX
  }

  function gaitBob(f,read,third) {
    const t=Math.max(0,f-(third ? .16*24:0))
    const a=read(Math.floor(t)), b=read(Math.ceil(t))
    const weight=t-Math.floor(t)
    for(const p of [a,b]) {
      check(Number.isFinite(p.phase) && p.phase>=0 && p.phase<1,'gait requires phase')
      check(Number.isFinite(p.rest??0) && (p.rest??0)>=0 && (p.rest??0)<=1,'gait rest')
    }
    // Phase already includes phase0 and varying stride rate. Interpolate through
    // the wrap at 1. The lag is applied above, so the helper must not add it again.
    const delta=b.phase-a.phase
    const cycle=a.phase+(delta<-.5?delta+1:delta)*weight
    const amount=p=>p.motion==='idle'?0:1-(p.rest??0)
    const damp=(third ? .55:1)*(amount(a)*(1-weight)+amount(b)*weight)
    return scale2D.cameraBob(cycle,{mode:third?'3ps':'fps',stepsPerSec:2,
      lagSec:0,damped:damp,ampRoll:third?1/.55:2.1})
  }

  // Transition cues are compositing instructions. No image, shader or asset IO.
  function transitionAt(config,f) {
    if(!config) return null
    const {type,cut,dir=1}=config, d=f-cut
    const plate=d<0?'outgoing':'incoming'
    if(type==='wipe'){
      if(d < -5 || d > 5) return null
      // Undo the legacy helper's asymmetric approach for a 10-frame sweep.
      const wipe=scale2D.objectWipeX((d<0?d/.64:d)/24,0,10/24)
      return {type,plate,x:540+dir*(wipe.x-540),width:1100,progress:wipe.progress}
    }
    if(type==='whip'){
      if(d < -3 || d > 2) return null
      const i=d+3
      return {type,plate,panPx:dir*[0,-95,-290,290,-30,0][i],
        blurPx:[0,24,64,64,18,0][i],yawDelta:dir*[0,26,74,119,186,180][i]}
    }
    if(d < -8 || d > 1) return null
    const blink=d===-1 || d===0
    const rollDeg=d<0?dir*38*scale2D.smoothstep((d+8)/7):0
    return {type,plate,blink,rollDeg}
  }

  function effects(rollDeg,transition) {
    const roll=clamp(rollDeg+(transition?.rollDeg??0),-45,45)
    const minZoom=Math.max(scale2D.minZoomForRoll(roll),
      Math.abs(roll)>=30?1.45:roll!==0?1.12:1)
    // Roll uses a larger source at unchanged pixels/metre. Whip needs
    // additional horizontal pixels on each plate for translation and blur.
    const extra=transition?.type==='whip'?Math.abs(transition.panPx)+transition.blurPx:0
    return {rollDeg:roll,minZoom,extraX:extra,transition}
  }

  // Positive roll is clockwise in screen pixels. Use inverse rotation to
  // position the camera so the subject lands on the requested rolled mark.
  function rotate(x,y,deg) {
    const c=Math.cos(deg*RAD),s=Math.sin(deg*RAD)
    return [540+(x-540)*c-(y-960)*s,960+(x-540)*s+(y-960)*c]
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
    const {preset,target,shoulder,framing='medium',side=preset==='tracking'?'auto':preset==='3ps'?'left':'center',yaw=0,fovY=40,
      arc=90,from=1.25,to=.9,shake:mode='steady',trigger=0,roll=0,transition}=camera
    check(['tracking','dolly','orbit','ots','closeup','fps','3ps'].includes(preset),'preset')
    check(id(target) && Object.hasOwn(pixels,framing),'target or framing')
    check(['left','center','right'].includes(side) || (side==='auto' && preset==='tracking'),'side')
    check(['steady','walk','run','shock','gait'].includes(mode),'shake')
    check(Number.isInteger(trigger) && trigger>=0 && trigger<frames,'trigger')
    check(Number.isFinite(fovY) && fovY>=20 && fovY<=75,'fovY')
    check(Number.isFinite(yaw) && Number.isFinite(arc) && Math.abs(arc)<=360,'yaw or arc')
    check([from,to].every(v=>Number.isFinite(v) && v>0),'dolly distance factors')
    check(scale2D,'load camera_scale.js before camera_motion.js')
    check(Number.isFinite(roll) && Math.abs(roll)<=45,'roll')
    if(transition!==undefined){
      check(['wipe','whip','impact'].includes(transition?.type),'transition type')
      const [before,after]={wipe:[5,5],whip:[3,2],impact:[8,1]}[transition.type]
      check(Number.isInteger(transition.cut) && transition.cut>=before && transition.cut+after<frames,'transition cut')
      check([1,-1].includes(transition.dir??1),'transition direction')
      check(transition.type!=='impact' || (preset==='fps' && Math.abs(roll)<=3),'impact needs FPS and a level start')
    }
    const ots=preset==='ots'
    if (ots) check(id(shoulder) && shoulder!==target && side!=='center','OTS shoulder and side')
    const focal=960/Math.tan(fovY*RAD/2)
    const size=pixels[preset==='closeup'?'close':framing]

    return function sample(f) {
      check(Number.isInteger(f) && f>=0 && f<frames,'local frame out of range')
      const cache=new Map()
      function resolve(name,frame=f) {
        if(!cache.has(frame)) cache.set(frame,sampleActors(frame))
        const actors=cache.get(frame)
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
      const read=i=>resolve(target,i)
      const third=preset==='3ps', first=preset==='fps'
      if(first || third) check(Number.isFinite(actor.yaw),'POV requires actor yaw')
      const synced=mode==='gait' || (['walk','run'].includes(mode) && actor.phase!==undefined)
      const bob=synced?gaitBob(f,read,third):{dx:0,dy:0,roll:0}
      const [sx,sy]=synced?[bob.dx,bob.dy]:shake(mode,f,trigger)
      const fx=effects(roll+bob.roll,transitionAt(transition,f))
      if(first){
        const a=(actor.yaw+yaw)*RAD
        const eye=[face[0]-sx*Math.cos(a)/focal,face[1]+sy/focal,face[2]+sx*Math.sin(a)/focal]
        const aim=[eye[0]+Math.sin(a),eye[1],eye[2]+Math.cos(a)]
        check(point(eye) && eye[1]>0,'invalid FPS eye')
        return {key:{f,eye,target:aim,fovY,ease:'linear'},effects:fx,
          hideActor:target,eyePx:null,head:null,pixelsPerMetre:null,adjusted:false}
      }
      let angle=(yaw+(third?actor.yaw+180:0)+(preset==='orbit'?arc*ease:0))*RAD
      const offset=side==='center'?0:(side==='left'?-1:1)*(ots?-115:115)
      let mark=510+offset
      if(side==='auto') mark=leadAt(f,frames,read,angle)
      if(third && side!=='center') mark=1080*(side==='left' ? .34:.66)
      const wantX=mark+sx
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
      const c=Math.abs(Math.cos(fx.rollDeg*RAD)), s=Math.abs(Math.sin(fx.rollDeg*RAD))
      const halfX=.085*c+.11*s, above=.10*c+.085*s, below=.11*c+.085*s
      const minDistance=focal*h*Math.max(halfX/halfWidth,above/(620-safe.top-1),below/(safe.bottom-620-1))
      if (ots) check(distance>=minDistance,'OTS framing too tight for safe area')
      const requestedDistance=distance
      distance=Math.max(distance,minDistance)
      const wantY=(third?700:size===pixels.full?590:620)+sy
      if (size===pixels.full && !ots) {
        // Keep the ground anchor above the bottom of the master even during shake.
        const roomX=fx.rollDeg>=0 ? clamp(wantX,120,900)-60 : 1020-clamp(wantX,120,900)
        distance=Math.max(distance,focal*face[1]/(1860-clamp(wantY,580,720)),
          focal*face[1]*s/roomX)
      }
      const scale=focal/distance
      const rx=halfX*h*scale, up=above*h*scale, down=below*h*scale
      const x=clamp(wantX,safe.left+rx,safe.right-rx)
      const y=clamp(wantY,
        Math.max(580,safe.top+up),Math.min(720,safe.bottom-down))
      const [unrolledX,unrolledY]=rotate(x,y,-fx.rollDeg)
      if (ots) {
        const near=resolve(shoulder)
        const depth=distance-(near.at[0]-face[0])*Math.sin(angle)-(near.at[2]-face[2])*Math.cos(angle)
        const centre=540+((unrolledX-540)*distance+focal*((near.at[0]-face[0])*Math.cos(angle)
          -(near.at[2]-face[2])*Math.sin(angle)))/depth
        const nearEye=near.eyes?.[1]??near.height*.91
        const nearY=960-(nearEye-face[1]+(960-unrolledY)/scale)*focal/depth
        const rolled=rotate(centre,nearY,fx.rollDeg)[0]
        const radius=focal*near.height*halfX/depth
        check(side==='left' ? rolled+radius<x-rx : rolled-radius>x+rx,'OTS foreground covers face')
      }
      const rightShift=(540-unrolledX)/scale
      const cx=face[0]+rightShift*Math.cos(angle), cy=face[1]+(unrolledY-960)/scale
      const cz=face[2]-rightShift*Math.sin(angle)
      const key={f,eye:[cx+distance*Math.sin(angle),cy,cz+distance*Math.cos(angle)],
        target:[cx,cy,cz],fovY,ease:'linear'}
      check(point(key.eye) && cy>0 && distance>.05 && distance<100,'camera outside valid range')
      const head={x0:x-rx,y0:y-up,x1:x+rx,y1:y+down}
      return {key, effects:fx, head, eyePx:[x,y], pixelsPerMetre:scale,
        adjusted:distance!==requestedDistance || x!==wantX || y!==wantY}
    }
  }
  return {compile,project,safe}
})
