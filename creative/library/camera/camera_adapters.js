// Deterministic Camera Library Phase 2 Adapters (reuses window.OneSceneCamera from camera_rig.js).
// Zero mutable state — 100% backward-seek safe. Does NOT duplicate or modify engine files.
(function (root) {
  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v))
  const lerp = (a, b, t) => a + (b - a) * t
  const smooth = (t) => { const u = clamp(t); return u * u * (3 - 2 * u) }

  function reqEngine() {
    if (!root.OneSceneCamera) throw Error('OneSceneCamera (camera_rig.js) must be loaded before camera_adapters.js')
    return root.OneSceneCamera
  }

  // 1. Handheld (wraps OneSceneCamera.handheldPOV)
  function handheld(f, {
    duration = 20, intensity = 0.38, speed = 1.0, distance = 2.6, direction = 1,
    eyeHeight = 1.38, target = [0, 1.18, 0], fov = 48, fps = 24,
  } = {}) {
    const OC = reqEngine()
    const u = clamp(f / Math.max(1, duration - 1))
    const base = {
      eye: [direction * lerp(-0.18, 0.18, u), eyeHeight, distance],
      tgt: [...target],
      fov,
      rollDeg: 0,
    }
    return {
      pose: OC.handheldPOV(f, base, {intensity, stepHz: 1.8 * speed, breathHz: 0.45 * speed, dutchDeg: 0, fps}),
      meta: {hideRoof: false, overlay: null, blurPx: 0, whipDir: 0, dof: null},
    }
  }

  // 2. Panic Run (wraps OneSceneCamera.handheldPOV with forward rush)
  function panicRun(f, {
    duration = 20, intensity = 1.25, speed = 1.0, distance = 3.6, direction = 1,
    eyeHeight = 1.32, fov = 56, fps = 24,
  } = {}) {
    const OC = reqEngine()
    const u = clamp(f / Math.max(1, duration - 1))
    const travel = 1.55 * speed
    const zPos = distance - direction * travel * u
    const base = {
      eye: [direction * 0.12 * Math.sin(u * Math.PI), eyeHeight, zPos],
      tgt: [0, 1.12, zPos - 2.4 * direction],
      fov: lerp(fov, fov + 3.5, u),
      rollDeg: 0,
    }
    return {
      pose: OC.handheldPOV(f, base, {intensity, stepHz: 3.4 * speed, breathHz: 0.8 * speed, dutchDeg: direction * 2.2, fps}),
      meta: {hideRoof: false, overlay: null, blurPx: 0, whipDir: 0, dof: null},
    }
  }

  // 3. Camera Fall (CAM-AC-05: deterministic drop + tilt + damped floor bounce, minY >= 0.22m)
  function cameraFall(f, {
    duration = 20, intensity = 1.0, speed = 1.0, distance = 2.5, direction = 1,
    startY = 1.48, minY = 0.24, fov = 54,
  } = {}) {
    const u = clamp((f / Math.max(1, duration - 1)) * speed)
    let y, roll
    if (u < 0.62) {
      const k = u / 0.62
      y = lerp(startY, minY, k * k) // gravity acceleration
      roll = direction * (42 * intensity) * (k * k)
    } else {
      const b = (u - 0.62) / 0.38
      const bounce = Math.abs(Math.sin(b * Math.PI * 1.6)) * Math.exp(-3.4 * b) * 0.18 * intensity
      y = minY + bounce
      roll = direction * (42 * intensity + Math.sin(b * Math.PI * 2.0) * Math.exp(-3.0 * b) * 10 * intensity)
    }
    return {
      pose: {
        eye: [direction * 0.22 * u, Math.max(minY, y), distance - 0.25 * u],
        tgt: [0, lerp(1.15, 0.72, smooth(u)), 0],
        fov: lerp(fov, fov + 4, u),
        rollDeg: roll,
      },
      meta: {hideRoof: false, overlay: null, blurPx: 0, whipDir: 0, dof: null},
    }
  }

  // 4. Impact Shake (wraps OneSceneCamera.impactStateAt + applyImpactShake)
  function impactShake(f, {
    duration = 20, intensity = 1.0, speed = 1.0, distance = 2.3, direction = 1,
    impactFrame = 6, freezeFrames = 2, decayFrames = 12, fov = 46, fps = 24,
  } = {}) {
    const OC = reqEngine()
    const impF = Math.min(duration - 3, Math.round(impactFrame * (duration / 20)))
    const impacts = [{
      frame: impF,
      freezeFrames,
      duration: Math.max(4, Math.round(decayFrames / Math.max(0.4, speed))),
      strength: intensity,
      rollDeg: 5.5 * direction,
      fovPunch: 3.5,
      flashStyle: 'white_black',
    }]
    const st = OC.impactStateAt(f, impacts, fps)
    const base = {
      eye: [direction * 0.08, 1.32, distance],
      tgt: [0, 1.16, 0],
      fov,
      rollDeg: 0,
    }
    const pose = OC.applyImpactShake(f, base, impacts, fps)
    const inFreeze = Boolean(st.activeImpact && st.activeImpact.df >= 0 && st.activeImpact.df < st.activeImpact.freezeFrames)
    return {
      pose,
      meta: {
        hideRoof: false,
        overlay: null,
        blurPx: 0,
        whipDir: 0,
        dof: null,
        impactFlash: inFreeze ? 0.55 * clamp(intensity, 0.2, 1.5) : 0,
        simFrame: st.simFrame,
      },
    }
  }

  // 5. ADAPT #2: Whip-Cut (CAM-AC-03 — wraps OneSceneCamera.easeWhip + directional blur)
  function whipCut(f, {
    duration = 20, intensity = 1.0, speed = 1.0, distance = 2.7, direction = 1,
    fov = 48,
  } = {}) {
    const OC = reqEngine()
    const u = clamp(f / Math.max(1, duration - 1))
    const cutU = 0.5
    const halfWin = clamp(0.18 / Math.max(0.5, speed), 0.08, 0.30)
    const w = clamp((u - (cutU - halfWin)) / (2 * halfWin))
    const k = OC.easeWhip(w)
    const yawDeg = direction * lerp(-28, 28, k)
    const rad = Math.PI / 180
    // Velocity bell peaks at cut frame
    const blurAmt = Math.sin(Math.PI * w) ** 2 * 14 * intensity * clamp(speed, 0.5, 2.0)
    return {
      pose: {
        eye: [Math.sin(yawDeg * rad) * 0.45, 1.30, distance],
        tgt: [Math.sin(yawDeg * rad) * 2.2, 1.15, 0],
        fov,
        rollDeg: direction * Math.sin(Math.PI * w) * 4.5 * intensity,
      },
      meta: {
        hideRoof: false,
        overlay: null,
        blurPx: w > 0 && w < 1 ? +blurAmt.toFixed(2) : 0,
        whipDir: direction,
        dof: null,
      },
    }
  }

  // 6. Dolly Zoom (wraps OneSceneCamera.dollyZoomVertigo)
  function dollyZoom(f, {
    duration = 20, intensity = 1.0, speed = 1.0, distance = 2.2, direction = 1,
    startFov = 46,
  } = {}) {
    const OC = reqEngine()
    const u = clamp((f / Math.max(1, duration - 1)) * speed)
    const endDist = distance + direction * 1.45 * intensity
    const d0 = Math.max(1.4, distance)
    const d1 = Math.max(1.4, endDist)
    const pose = OC.dollyZoomVertigo(u, {
      subjectPos: [0, 1.15, 0],
      startDist: d0,
      endDist: d1,
      startFov,
      eyeY: 1.34,
      targetY: 1.24,
      lateralDrift: 0.0,
    })
    return {
      pose,
      meta: {hideRoof: false, overlay: null, blurPx: 0, whipDir: 0, dof: null},
    }
  }

  // 7. Rack Focus (wraps OneSceneCamera.depthOfFieldAt + rackFocusAt)
  function rackFocus(f, {
    duration = 20, intensity = 1.0, speed = 1.0, distance = 2.6, direction = 1,
    fov = 40,
  } = {}) {
    const OC = reqEngine()
    const fEnd = Math.max(2, Math.round((duration - 1) / Math.max(0.4, speed)))
    const nearX = direction > 0 ? 0.36 : 0.64
    const rf = OC.rackFocusAt(f, [
      {frame: 0, amount: 0.6 * intensity, blurPx: 5.0 * intensity, focalX: nearX, focalY: 0.62, innerR: 0.16, outerR: 0.36},
      {frame: fEnd, amount: 0.55 * intensity, blurPx: 4.5 * intensity, focalX: 0.50, focalY: 0.44, innerR: 0.22, outerR: 0.44},
    ])
    const dof3d = OC.depthOfFieldAt(f, [
      {frame: 0, focusDist: Math.max(0.8, distance - 1.35), maxBlurPx: 5.5 * intensity},
      {frame: fEnd, focusDist: distance, maxBlurPx: 5.0 * intensity},
    ])
    return {
      pose: {
        eye: [direction * 0.32, 1.26, distance],
        tgt: [0.02, 1.12, 0],
        fov,
        rollDeg: 0,
      },
      meta: {hideRoof: false, overlay: null, blurPx: 0, whipDir: 0, dof: {...rf, focusDist: dof3d.focusDist}},
    }
  }

  // 8. Reveal / Peek (wraps OneSceneCamera.peekThroughGap past foreground pillar)
  function revealPeek(f, {
    duration = 20, intensity = 1.0, speed = 1.0, distance = 2.5, direction = 1,
    fov0 = 44, fov1 = 38,
  } = {}) {
    const OC = reqEngine()
    const u = clamp((f / Math.max(1, duration - 1)) * speed)
    const span = 0.72 * intensity
    const pose = OC.peekThroughGap(u, {
      eye0: [direction * (0.68 + span * 0.35), 1.32, distance],
      eye1: [direction * (0.68 - span), 1.30, distance - 0.35],
      tgt0: [direction * 0.18, 1.16, 0],
      tgt1: [0.0, 1.18, 0],
      fov0,
      fov1,
      rollDeg: 0,
    })
    return {
      pose,
      meta: {hideRoof: false, overlay: null, blurPx: 0, whipDir: 0, dof: null},
    }
  }

  // 9. ADAPT #3: Phone / Peephole POV (CAM-PV-04)
  function phonePeepholePOV(f, {
    duration = 20, intensity = 0.4, speed = 1.0, distance = 2.2, direction = 1,
    mode = 'peephole', fov = 62, fps = 24,
  } = {}) {
    const OC = reqEngine()
    const u = clamp(f / Math.max(1, duration - 1))
    const base = {
      eye: [direction * lerp(-0.08, 0.08, u), 1.36, distance],
      tgt: [0, 1.24, 0],
      fov: mode === 'peephole' ? Math.max(58, fov) : Math.min(50, fov),
      rollDeg: 0,
    }
    const pose = OC.handheldPOV(f, base, {intensity: intensity * 0.35, stepHz: 1.2 * speed, breathHz: 0.4, dutchDeg: 0, fps})
    return {
      pose,
      meta: {hideRoof: false, overlay: {mode, intensity}, blurPx: 0, whipDir: 0, dof: null},
    }
  }

  // 10. Tracking (Lateral Track / Object-Lock Track via OneSceneCamera.objectLockTrack)
  function trackingShot(f, {
    duration = 20, intensity = 1.0, speed = 1.0, distance = 2.8, direction = 1,
    fov = 48,
  } = {}) {
    const OC = reqEngine()
    const states = []
    for (let k = 0; k < duration; k++) {
      const u = k / Math.max(1, duration - 1)
      const x = direction * lerp(-0.95 * speed, 0.95 * speed, u)
      states.push({pos: [x, 1.12, 0], vel: [direction * 1.9 * speed / Math.max(1, duration / 24), 0, 0]})
    }
    const pose = OC.objectLockTrack(f, states, {
      lagFrames: 4,
      offset: [0.0, 0.18, distance],
      swayGain: 0.06 * intensity,
      rollGain: 1.2 * intensity,
      fov,
      minY: 0.5,
      targetLift: 0.0,
    })
    return {
      pose,
      meta: {hideRoof: false, overlay: null, blurPx: 0, whipDir: 0, dof: null, actorX: states[clamp(Math.round(f), 0, duration - 1)].pos[0]},
    }
  }

  // 11. ADAPT #4: Top-Down Bottleneck Map (CAM-AC-04 — 68° high angle + roof cutaway)
  function topDownCutaway(f, {
    duration = 20, intensity = 1.0, speed = 1.0, distance = 2.4, direction = 1,
    heightM = 5.6, fov = 46,
  } = {}) {
    const u = clamp((f / Math.max(1, duration - 1)) * speed)
    return {
      pose: {
        eye: [direction * lerp(-0.35, 0.35, u) * intensity, heightM, distance],
        tgt: [0, 0.15, -0.15],
        fov,
        rollDeg: 0,
      },
      meta: {hideRoof: true, overlay: null, blurPx: 0, whipDir: 0, dof: null},
    }
  }

  // 12. ADAPT #1: Orbit 8-View P9 Seam Inspector (CAM-QA-04 — 0..315 deg in 45 deg steps)
  function orbit8ViewQA(viewIdx, {
    distance = 2.55, eyeHeight = 1.25, targetY = 0.92, fov = 44,
  } = {}) {
    const deg = ((viewIdx % 8) + 8) % 8 * 45
    const rad = deg * Math.PI / 180
    return {
      deg,
      pose: {
        eye: [Math.sin(rad) * distance, eyeHeight, Math.cos(rad) * distance],
        tgt: [0, targetY, 0],
        fov,
        rollDeg: 0,
      },
      meta: {hideRoof: false, overlay: null, blurPx: 0, whipDir: 0, dof: null, viewDeg: deg},
    }
  }

  // Post-process overlay helpers (2D canvas compositor, deterministic)
  function applyWhipBlur(ctx, srcCanvas, blurPx, dirX) {
    if (!blurPx || blurPx < 0.5) return
    const steps = 5
    ctx.save()
    ctx.globalAlpha = 0.24
    for (let i = -steps; i <= steps; i++) {
      if (i === 0) continue
      const dx = (i / steps) * blurPx * 1.4 * (dirX || 1)
      ctx.drawImage(srcCanvas, dx, 0)
    }
    ctx.restore()
  }

  function applyRackFocusOverlay(ctx, srcCanvas, dof, w, h) {
    if (!dof || !dof.blurPx || dof.blurPx < 0.4) return
    // Soft off-focus ring outside focal point (pure 2D deterministic indicator)
    const tmp = document.createElement('canvas')
    tmp.width = w; tmp.height = h
    const tg = tmp.getContext('2d')
    tg.filter = `blur(${Math.min(6, dof.blurPx).toFixed(1)}px)`
    tg.drawImage(srcCanvas, 0, 0)
    tg.filter = 'none'
    tg.globalCompositeOperation = 'destination-out'
    const fx = dof.focalX * w, fy = dof.focalY * h
    const r0 = dof.innerR * w, r1 = dof.outerR * w
    const grad = tg.createRadialGradient(fx, fy, r0, fx, fy, r1)
    grad.addColorStop(0, 'rgba(0,0,0,1)')
    grad.addColorStop(1, 'rgba(0,0,0,0)')
    tg.fillStyle = grad
    tg.fillRect(0, 0, w, h)
    ctx.drawImage(tmp, 0, 0)
  }

  function applyPhonePeepholeOverlay(ctx, w, h, overlay, f) {
    if (!overlay) return
    ctx.save()
    if (overlay.mode === 'peephole') {
      const grad = ctx.createRadialGradient(w * 0.5, h * 0.48, w * 0.26, w * 0.5, h * 0.48, w * 0.62)
      grad.addColorStop(0, 'rgba(0,0,0,0)')
      grad.addColorStop(0.72, 'rgba(5,10,16,0.45)')
      grad.addColorStop(1, 'rgba(2,5,8,0.96)')
      ctx.fillStyle = grad
      ctx.fillRect(0, 0, w, h)
      ctx.strokeStyle = 'rgba(180,205,220,0.35)'
      ctx.lineWidth = 3
      ctx.beginPath()
      ctx.arc(w * 0.5, h * 0.48, w * 0.44, 0, Math.PI * 2)
      ctx.stroke()
    } else {
      // Phone feed frame (respecting 9:16 safe area)
      ctx.strokeStyle = 'rgba(235,244,250,0.55)'
      ctx.lineWidth = 2
      ctx.strokeRect(18, 66, w - 36, h - 132)
      ctx.fillStyle = (Math.floor(f / 6) % 2 === 0) ? '#ef4444' : 'rgba(239,68,68,0.3)'
      ctx.beginPath(); ctx.arc(38, 88, 6, 0, Math.PI * 2); ctx.fill()
      ctx.fillStyle = '#edf4f6'; ctx.font = 'bold 14px monospace'
      ctx.fillText('REC  17:50  CAM-PV-04', 52, 93)
    }
    ctx.restore()
  }

  root.WITCameraAdapters = {
    handheld, panicRun, cameraFall, impactShake, whipCut,
    dollyZoom, rackFocus, revealPeek, phonePeepholePOV,
    trackingShot, topDownCutaway, orbit8ViewQA,
    applyWhipBlur, applyRackFocusOverlay, applyPhonePeepholeOverlay,
  }
})(typeof window !== 'undefined' ? window : globalThis)
