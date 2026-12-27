// Reusable deterministic camera choreography module for One-Scene 2.5D stages.
// Attaches window.OneSceneCamera. Zero mutable state — 100% backward-seek safe.
(function (root) {
  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v))
  const lerp = (a, b, t) => a + (b - a) * t
  const easeOutCubic = (t) => 1 - Math.pow(1 - clamp(t), 3)
  const easeInOutCubic = (t) => {
    t = clamp(t)
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2
  }
  const easeWhip = (t) => {
    t = clamp(t)
    return t < 0.5 ? 16 * t * t * t * t * t : 1 - Math.pow(-2 * t + 2, 5) / 2
  }

  function craneDrop(u, {
    pivot = [0, 5.5, -2.0], y0 = 9.0, y1 = 6.9, r0 = 4.8, r1 = 2.0,
    a0 = 0.58, a1 = 0.12, fov0 = 50, fov1 = 34, targetYOffset = -0.35,
  } = {}) {
    const k = easeInOutCubic(u)
    const ang = lerp(a0, a1, k)
    const r = lerp(r0, r1, k)
    return {
      eye: [pivot[0] + Math.sin(ang) * r, lerp(y0, y1, k), pivot[2] + Math.cos(ang) * r],
      tgt: [pivot[0], pivot[1] + targetYOffset, pivot[2]],
      fov: lerp(fov0, fov1, k),
      rollDeg: lerp(-3.0, 0, k),
    }
  }

  function objectLockTrack(f, bodyStates, {
    lagFrames = 8, offset = [0.22, 0.34, 1.55], swayGain = 0.32,
    rollGain = 5.5, fov = 31, orbitRate = 0.0, minY = 0.24, targetLift = 0.0,
  } = {}) {
    const n = bodyStates.length
    const fi = Math.max(0, Math.min(n - 1, Math.round(f)))
    let wSum = 0, tx = 0, ty = 0, tz = 0, vxAvg = 0
    for (let k = 0; k <= lagFrames; k++) {
      const idx = Math.max(0, fi - k)
      const w = Math.exp(-k * 0.32)
      const st = bodyStates[idx]
      tx += st.pos[0] * w; ty += st.pos[1] * w; tz += st.pos[2] * w
      vxAvg += (st.vel?.[0] || 0) * w
      wSum += w
    }
    tx /= wSum; ty /= wSum; tz /= wSum; vxAvg /= wSum
    const ang = f * orbitRate
    const ox = offset[0] * Math.cos(ang) + offset[2] * Math.sin(ang)
    const oz = -offset[0] * Math.sin(ang) + offset[2] * Math.cos(ang)
    const cur = bodyStates[fi]
    return {
      eye: [tx + ox + vxAvg * swayGain, Math.max(minY, ty + offset[1]), tz + oz],
      tgt: [lerp(tx, cur.pos[0], 0.55), Math.max(0.02, lerp(ty, cur.pos[1], 0.55) + targetLift), lerp(tz, cur.pos[2], 0.55)],
      fov,
      rollDeg: Math.max(-7, Math.min(7, -vxAvg * rollGain)),
    }
  }

  function dollyZoomVertigo(u, {
    subjectPos = [0, 0.9, -11.5], startDist = 4.6, endDist = 11.4,
    startFov = 54, eyeY = 1.25, targetY = 1.05, lateralDrift = 0.0,
  } = {}) {
    const k = easeInOutCubic(u)
    const halfH = startDist * Math.tan((startFov * Math.PI) / 360)
    const dist = lerp(startDist, endDist, k)
    const fov = (2 * Math.atan(halfH / dist) * 180) / Math.PI
    return {
      eye: [subjectPos[0] + lateralDrift * Math.sin(k * Math.PI), eyeY + 0.12 * k, subjectPos[2] + dist],
      tgt: [subjectPos[0], targetY, subjectPos[2]],
      fov,
      rollDeg: 0,
    }
  }

  // Through-the-Gap / Peek Cam (slides past foreground shelf slats / doorway frame)
  function peekThroughGap(u, {
    eye0 = [0.62, 1.56, 1.35], eye1 = [0.46, 1.54, 0.02],
    tgt0 = [-0.45, 1.85, -1.65], tgt1 = [-0.75, 1.80, -1.75],
    fov0 = 46, fov1 = 42, rollDeg = 0,
  } = {}) {
    const k = easeInOutCubic(u)
    return {
      eye: [lerp(eye0[0], eye1[0], k), lerp(eye0[1], eye1[1], k), lerp(eye0[2], eye1[2], k)],
      tgt: [lerp(tgt0[0], tgt1[0], k), lerp(tgt0[1], tgt1[1], k), lerp(tgt0[2], tgt1[2], k)],
      fov: lerp(fov0, fov1, k),
      rollDeg,
    }
  }

  // Handheld POV breathing & panic run camera shake (deterministic multi-sine)
  function handheldPOV(f, basePose, {
    intensity = 1.0, stepHz = 2.6, breathHz = 0.45, dutchDeg = 0, fps = 24,
  } = {}) {
    const t = f / fps
    const bobY = Math.sin(2 * Math.PI * stepHz * t) * 0.048 * intensity
      + Math.sin(2 * Math.PI * breathHz * t) * 0.014 * intensity
    const swayX = Math.cos(Math.PI * stepHz * t) * 0.032 * intensity
      + Math.sin(t * 7.3) * 0.010 * intensity
    const roll = dutchDeg + Math.sin(Math.PI * stepHz * t + 0.5) * 1.9 * intensity
    return {
      eye: [basePose.eye[0] + swayX, basePose.eye[1] + bobY, basePose.eye[2]],
      tgt: [basePose.tgt[0] + swayX * 0.7, basePose.tgt[1] + bobY * 0.5, basePose.tgt[2]],
      fov: basePose.fov,
      rollDeg: (basePose.rollDeg || 0) + roll,
    }
  }

  function dutchTilt(pose, deg) {
    return {...pose, rollDeg: (pose.rollDeg || 0) + deg}
  }

  // Smooth focal-plane interpolation for Rack Focus DoF
  function rackFocusAt(f, keyframes) {
    if (!keyframes || keyframes.length === 0) {
      return {amount: 0.25, blurPx: 2.5, focalX: 0.5, focalY: 0.5, innerR: 0.24, outerR: 0.56}
    }
    const sorted = [...keyframes].sort((a, b) => a.frame - b.frame)
    if (f <= sorted[0].frame) return {...sorted[0]}
    if (f >= sorted[sorted.length - 1].frame) return {...sorted[sorted.length - 1]}
    let a = sorted[0], b = sorted[1]
    for (let i = 0; i < sorted.length - 1; i++) {
      if (f >= sorted[i].frame && f <= sorted[i + 1].frame) {
        a = sorted[i]; b = sorted[i + 1]; break
      }
    }
    const k = easeInOutCubic((f - a.frame) / Math.max(1, b.frame - a.frame))
    return {
      amount: lerp(a.amount ?? 0.3, b.amount ?? 0.3, k),
      blurPx: lerp(a.blurPx ?? 3.0, b.blurPx ?? 3.0, k),
      focalX: lerp(a.focalX ?? 0.5, b.focalX ?? 0.5, k),
      focalY: lerp(a.focalY ?? 0.5, b.focalY ?? 0.5, k),
      innerR: lerp(a.innerR ?? 0.20, b.innerR ?? 0.20, k),
      outerR: lerp(a.outerR ?? 0.52, b.outerR ?? 0.52, k),
    }
  }

  function blendPose(a, b, k) {
    return {
      eye: [lerp(a.eye[0], b.eye[0], k), lerp(a.eye[1], b.eye[1], k), lerp(a.eye[2], b.eye[2], k)],
      tgt: [lerp(a.tgt[0], b.tgt[0], k), lerp(a.tgt[1], b.tgt[1], k), lerp(a.tgt[2], b.tgt[2], k)],
      fov: lerp(a.fov, b.fov, k),
      rollDeg: lerp(a.rollDeg || 0, b.rollDeg || 0, k),
    }
  }

  function applyCamera(camera, pose) {
    camera.fov = pose.fov
    camera.position.set(pose.eye[0], pose.eye[1], pose.eye[2])
    camera.lookAt(pose.tgt[0], pose.tgt[1], pose.tgt[2])
    if (pose.rollDeg) camera.rotateZ((pose.rollDeg * Math.PI) / 180)
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()
  }

  function screenPanVelocity(T, camera, prev, cur) {
    const v = (a) => new T.Vector3(a[0], a[1], a[2])
    const pDir = v(prev.tgt).sub(v(prev.eye)).normalize()
    const cDir = v(cur.tgt).sub(v(cur.eye)).normalize()
    const camRight = new T.Vector3(1, 0, 0).applyQuaternion(camera.quaternion)
    const camUp = new T.Vector3(0, 1, 0).applyQuaternion(camera.quaternion)
    const dVec = cDir.sub(pDir)
    const vx = dVec.dot(camRight)
    const vy = dVec.dot(camUp)
    return {vx, vy, panVel: Math.hypot(vx, vy)}
  }

  root.OneSceneCamera = {
    clamp, lerp, easeOutCubic, easeInOutCubic, easeWhip,
    craneDrop, objectLockTrack, dollyZoomVertigo,
    peekThroughGap, handheldPOV, dutchTilt, rackFocusAt,
    blendPose, applyCamera, screenPanVelocity,
  }
})(typeof window !== 'undefined' ? window : globalThis)
