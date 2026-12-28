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

  /**
   * High-angle spiral descent (God's-Eye / Crane Drop).
   */
  function craneDrop(u, {
    pivot = [0, 5.5, -2.0],
    y0 = 8.4,
    y1 = 6.3,
    r0 = 4.6,
    r1 = 2.0,
    a0 = 0.55,
    a1 = 0.08,
    fov0 = 48,
    fov1 = 34,
    targetYOffset = -0.35,
  } = {}) {
    const k = easeInOutCubic(u)
    const ang = lerp(a0, a1, k)
    const r = lerp(r0, r1, k)
    const eye = [pivot[0] + Math.sin(ang) * r, lerp(y0, y1, k), pivot[2] + Math.cos(ang) * r]
    const tgt = [pivot[0], pivot[1] + targetYOffset, pivot[2]]
    return {eye, tgt, fov: lerp(fov0, fov1, k), rollDeg: lerp(-3.0, 0, k)}
  }

  /**
   * Deterministic weighted lag tracking camera that sways & banks smoothly with a moving/falling object.
   */
  function objectLockTrack(f, bodyStates, {
    lagFrames = 8,
    offset = [0.22, 0.34, 1.55],
    swayGain = 0.32,
    rollGain = 5.5,
    fov = 31,
    orbitRate = 0.0,
    minY = 0.24,
    targetLift = 0.0,
  } = {}) {
    const n = bodyStates.length
    const fi = Math.max(0, Math.min(n - 1, Math.round(f)))
    let wSum = 0, tx = 0, ty = 0, tz = 0, vxAvg = 0
    for (let k = 0; k <= lagFrames; k++) {
      const idx = Math.max(0, fi - k)
      const w = Math.exp(-k * 0.32)
      const st = bodyStates[idx]
      tx += st.pos[0] * w
      ty += st.pos[1] * w
      tz += st.pos[2] * w
      vxAvg += (st.vel?.[0] || 0) * w
      wSum += w
    }
    tx /= wSum; ty /= wSum; tz /= wSum; vxAvg /= wSum

    const ang = f * orbitRate
    const ox = offset[0] * Math.cos(ang) + offset[2] * Math.sin(ang)
    const oz = -offset[0] * Math.sin(ang) + offset[2] * Math.cos(ang)
    const cur = bodyStates[fi]
    const swayX = vxAvg * swayGain
    const eye = [
      tx + ox + swayX,
      Math.max(minY, ty + offset[1]),
      tz + oz,
    ]
    const tgt = [
      lerp(tx, cur.pos[0], 0.55),
      Math.max(0.02, lerp(ty, cur.pos[1], 0.55) + targetLift),
      lerp(tz, cur.pos[2], 0.55),
    ]
    const rollDeg = Math.max(-7, Math.min(7, -vxAvg * rollGain))
    return {eye, tgt, fov, rollDeg}
  }

  /**
   * Exact Hitchcock Dolly-Zoom (Vertigo): keeps subject screen height constant while
   * pulling back distance & narrowing FOV so the background compresses dramatically.
   */
  function dollyZoomVertigo(u, {
    subjectPos = [0, 0.9, -11.5],
    startDist = 4.6,
    endDist = 11.4,
    startFov = 54,
    eyeY = 1.25,
    targetY = 1.05,
    lateralDrift = 0.0,
  } = {}) {
    const k = easeInOutCubic(u)
    const halfH = startDist * Math.tan((startFov * Math.PI) / 360)
    const dist = lerp(startDist, endDist, k)
    const fov = (2 * Math.atan(halfH / dist) * 180) / Math.PI
    const eye = [
      subjectPos[0] + lateralDrift * Math.sin(k * Math.PI),
      eyeY + 0.12 * k,
      subjectPos[2] + dist,
    ]
    const tgt = [subjectPos[0], targetY, subjectPos[2]]
    return {eye, tgt, fov, rollDeg: 0}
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
    clamp,
    lerp,
    easeOutCubic,
    easeInOutCubic,
    easeWhip,
    craneDrop,
    objectLockTrack,
    dollyZoomVertigo,
    blendPose,
    applyCamera,
    screenPanVelocity,
  }
})(typeof window !== 'undefined' ? window : globalThis)
