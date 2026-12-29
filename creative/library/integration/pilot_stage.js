// Library Integration Pilot 01 — Deterministic WebGL2 Stage (9:16, 24fps, 9.00s / 216f).
// Reuses read-only:
//   - Three.js & OneSceneCamera (camera_rig.js @ 3445461)
//   - Camera Phase 2 bay geometry (WIT CAMERA BAY 01 @ 5390d9b)
//   - Built F3/P9 rig (W05/T05 from Asset Library @ 66df1a7)
//   - F3Rig.sequence F3 Blend + hem() skirt & support-foot lock pattern from Motion @ d376b10
// Zero edits to shared Engine, EP001, or library branches.
(function (root) {
  'use strict'
  const FPS = 24
  const TOTAL_FRAMES = 216 // 9.00s @ 24fps ([0, 216))
  const RAD = Math.PI / 180
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x))
  const lerp = (a, b, t) => a + (b - a) * t
  const smooth = (t) => { const u = clamp(t); return u * u * (3 - 2 * u) }
  const wrapDeg = (d) => (((d + 180) % 360) + 360) % 360 - 180

  // W05 pleated skirt hook reused verbatim from Motion Library d376b10:creative/library/motion/adapter.js
  function hemW05(g, p) {
    const [x, y] = p.hip
    const legs = p.legs.map((l) => [l.knee[0] - x, l.knee[1] - y])
    const angle = Math.atan2(-legs[0][0] - legs[1][0], Math.max(10, legs[0][1] + legs[1][1]))
    const projected = legs.map(([dx, dy]) => 0.62 * (dx * Math.cos(angle) + dy * Math.sin(angle)))
    const left = Math.min(-21, ...projected.map((v) => v - 12))
    const right = Math.max(21, ...projected.map((v) => v + 12))
    g.translate(x, y)
    g.rotate(angle)
    g.beginPath()
    g.moveTo(-18, -8); g.lineTo(18, -8); g.lineTo(right, 39)
    g.quadraticCurveTo(0, 44, left, 39); g.closePath()
    g.fillStyle = F3Wardrobe.outfits.find((o) => o.id === 'W05').pants
    g.fill(); g.strokeStyle = '#151421'; g.lineWidth = 1.4; g.stroke(); g.clip()
    for (let i = 1; i < 7; i++) {
      const b = lerp(left, right, i / 7)
      g.fillStyle = '#201d3138'
      g.beginPath(); g.moveTo((i - 3.5) * 5, 0); g.lineTo(b, 42); g.lineTo(b - 5, 42); g.fill()
    }
  }

  function bleedAlpha(img, W) {
    const d = img.data
    for (let i = 3; i < d.length; i += 4) {
      if (d[i] < 32) continue
      for (const j of [i - 4, i + 4, i - 4 * W, i + 4 * W]) {
        if (j >= 3 && j < d.length && d[j] === 0) {
          d[j - 3] = d[i - 3]; d[j - 2] = d[i - 2]; d[j - 1] = d[i - 1]
        }
      }
    }
  }

  function motionMetaAt(f) {
    if (f < 24)  return {segment: 'idle_open', motionId: 'f3.idleBreath', camId: 'CAM-MV-03', dirId: 'DIR-CT-01'}
    if (f < 76)  return {segment: 'walk',      motionId: 'f3.walk',       camId: 'CAM-MV-03', dirId: 'DIR-CH-01'}
    if (f < 110) return {segment: 'run',       motionId: 'f3.run',        camId: 'CAM-AC-01', dirId: 'DIR-CH-01'}
    if (f < 142) return {segment: 'brake',     motionId: 'f3.brake',      camId: 'CAM-MV-01', dirId: 'DIR-RX-03'}
    if (f < 178) return {segment: 'turn',      motionId: 'f3.turn',       camId: 'CAM-MV-01', dirId: 'DIR-RX-03'}
    return            {segment: 'idle_hold', motionId: 'f3.idleBreath', camId: 'CAM-FR-02', dirId: 'DIR-ST-02'}
  }

  // Compile 216-frame W05/T05 sequence using F3Rig.sequence F3 Blend + support-foot root lock
  function compilePilotTrack(rig, heightM = 1.68) {
    const idle = rig.sample('idleBreath', 0)
    const unitM = heightM / (Math.abs(idle.ear.y) + 68)
    const laneZ = 1.35 // Clear of z=+0.8 columns (+0.55m forward) and z=+5.6 behind-cam wall

    const cues = [
      {time: 0,       motion: 'idleBreath', cycles: 1},
      {time: 24 / 24, motion: 'walk',       cycles: 2, blend: 6 / 24},
      {time: 76 / 24, motion: 'run',        cycles: 2, blend: 8 / 24},
      {time: 110 / 24, motion: 'brake',     cycles: 1, blend: 8 / 24},
      {time: 142 / 24, motion: 'turn',      cycles: 1, blend: 8 / 24},
      {time: 178 / 24, motion: 'idleBreath', cycles: 1, blend: 6 / 24},
    ]
    const seq = F3Rig.sequence({duration: TOTAL_FRAMES / FPS, timeline: cues}, rig.options)
    const rawSamples = Array.from({length: TOTAL_FRAMES}, (_, f) => seq.sample(f / FPS))

    // Zero-slip planted-foot root compensation during walk/run (same rule as d376b10:adapter.js);
    // hold constant rootShift across brake/turn/idleBreath to preserve F3Rig.sequence's 0.000mm turn pivot lock.
    let rootShift = 0
    let lastMarkers = null
    const path = []
    for (let f = 0; f < TOTAL_FRAMES; f++) {
      const s = rawSamples[f]
      const fscale = s.sign * (s.m.face ?? 1)
      const markers = s.m.leg.flatMap((l) => [
        [l.heel.x, l.heel.y],
        [l.toe.x, l.toe.y],
      ])
      const prev = path[f - 1]
      let support = -1
      let slipMm = 0
      let rawSlipMm = 0
      if (lastMarkers && prev) {
        const effMotion = s.motion
        let best = Infinity
        const rawDx = s.root - rawSamples[f - 1].root
        if (effMotion === 'walk' || effMotion === 'run') {
          for (let k = 0; k < 4; k++) {
            const depth = Math.max(Math.abs(markers[k][1]), Math.abs(lastMarkers[k][1]))
            if (depth > 1.5) continue
            const score = depth + Math.abs(fscale * lastMarkers[k][0] - fscale * markers[k][0] - rawDx) * 0.04
            if (score < best) { best = score; support = k }
          }
          if (support >= 0) {
            const prevWorldMaster = (prev.rootLocked) + prev.fscale * lastMarkers[support][0]
            const targetRoot = prevWorldMaster - fscale * markers[support][0]
            rawSlipMm = Math.abs((s.root + rootShift + fscale * markers[support][0]) - prevWorldMaster) * unitM * 1000
            rootShift = targetRoot - s.root
            slipMm = Math.abs((s.root + rootShift + fscale * markers[support][0]) - prevWorldMaster) * unitM * 1000
          }
        } else if (effMotion === 'brake' || effMotion === 'turn' || effMotion === 'idleBreath') {
          for (let k = 0; k < 4; k++) {
            const depth = Math.max(Math.abs(markers[k][1]), Math.abs(lastMarkers[k][1]))
            if (depth > 1.0) continue
            const score = depth
            if (score < best) { best = score; support = k }
          }
          if (support >= 0 && effMotion === 'idleBreath') {
            const prevWorldMaster = (prev.rootLocked) + prev.fscale * lastMarkers[support][0]
            slipMm = Math.abs((s.root + rootShift + fscale * markers[support][0]) - prevWorldMaster) * unitM * 1000
          }
        }
      }
      const rootLocked = s.root + rootShift
      const hipMaster = rootLocked + fscale * s.m.hip.x
      path.push({
        f,
        motion: s.motion,
        sign: s.sign,
        face: s.m.face ?? 1,
        fscale,
        rootRaw: s.root,
        rootLocked,
        hipMaster,
        support,
        slipMm: +slipMm.toFixed(4),
        rawSlipMm: +rawSlipMm.toFixed(4),
        markers,
      })
      lastMarkers = markers
    }

    // Center the full horizontal travel span symmetrically inside WIT CAMERA BAY 01 (9m wide -> x in [-3.4, +3.4])
    const hipMs = path.map((r) => r.hipMaster * unitM)
    const minH = Math.min(...hipMs), maxH = Math.max(...hipMs)
    const offsetX = -(minH + maxH) * 0.5
    for (let f = 0; f < TOTAL_FRAMES; f++) {
      const r = path[f]
      r.hipX = r.hipMaster * unitM + offsetX
      r.hipZ = laneZ
      r.worldX = (masterX) => (r.rootLocked + r.fscale * masterX) * unitM + offsetX
      r.actorYawDeg = Math.asin(clamp(r.fscale, -1, 1)) * 180 / Math.PI
    }
    return {unitM, laneZ, offsetX, spanM: +(maxH - minH).toFixed(3), minX: +(minH + offsetX).toFixed(3), maxX: +(maxH + offsetX).toFixed(3), rawSamples, path}
  }

  root.initIntegrationPilotStage = async ({width = 540, height = 960, heightM = 1.68, pair = 'W05/T05'} = {}) => {
    const T = THREE
    const OC = root.OneSceneCamera
    if (!OC) throw Error('OneSceneCamera (camera_rig.js) must be loaded before pilot_stage.js')

    const canvas = document.createElement('canvas')
    const gl = canvas.getContext('webgl2', {antialias: true, preserveDrawingBuffer: true})
    if (!gl) throw Error('Integration pilot requires WebGL2')
    const renderer = new T.WebGLRenderer({canvas, context: gl})
    renderer.setSize(width, height, false)
    renderer.outputColorSpace = T.SRGBColorSpace
    renderer.toneMapping = T.NoToneMapping

    const output = document.createElement('canvas')
    output.width = width; output.height = height
    const ctx = output.getContext('2d', {alpha: false, willReadFrequently: true})

    const scene = new T.Scene()
    scene.background = new T.Color('#1d2a3a')
    scene.fog = new T.Fog('#1d2a3a', 10, 26)
    const camera = new T.PerspectiveCamera(48, width / height, 0.05, 50)

    await F3Wardrobe.ready
    const [outfitId, headId] = pair.split('/')
    const rig = F3Wardrobe.bind(outfitId, headId)
    const track = compilePilotTrack(rig, heightM)

    // Reuse exact Camera Phase 2 bay geometry (WIT CAMERA BAY 01, 9m x 10m, 360 enclosure, 1m floor stripes)
    const obstacles = []
    const edgeMat = new T.LineBasicMaterial({color: '#0b1c29'})
    function addBox(w, h, d, x, y, z, col, parent = scene, trackObstacle = false) {
      const m = new T.Mesh(new T.BoxGeometry(w, h, d), new T.MeshBasicMaterial({color: col}))
      m.position.set(x, y, z)
      parent.add(m)
      m.add(new T.LineSegments(new T.EdgesGeometry(m.geometry), edgeMat))
      if (trackObstacle) {
        obstacles.push({min: [x - w / 2, y - h / 2, z - d / 2], max: [x + w / 2, y + h / 2, z + d / 2]})
      }
      return m
    }

    addBox(9.0, 0.16, 11.0, 0, -0.08, 0.5, '#68737b')
    for (let z = -3; z <= 4; z++) {
      addBox(8.6, 0.008, 0.06, 0, 0.004, z, z === 0 ? '#e7ad28' : '#4a5661')
    }
    for (let x = -3; x <= 3; x += 1) {
      addBox(0.06, 0.008, 9.5, x, 0.005, 0.5, x === 0 ? '#e7ad28' : '#4e5b66')
    }
    // 360-degree bay enclosure walls
    addBox(9.0, 4.2, 0.18, 0, 2.1, -4.4, '#2d3b4b', scene, true)
    addBox(9.0, 4.2, 0.18, 0, 2.1, 5.6, '#283442', scene, true)
    addBox(0.18, 4.2, 10.2, -4.4, 2.1, 0.6, '#324152', scene, true)
    addBox(0.18, 4.2, 10.2, 4.4, 2.1, 0.6, '#324152', scene, true)
    // Ceiling + warm bay lights
    const roofGroup = new T.Group()
    addBox(9.0, 0.14, 10.2, 0, 4.15, 0.6, '#202b36', roofGroup)
    for (const pz of [-2.4, 0.0, 2.4]) {
      addBox(1.8, 0.05, 0.24, 0, 4.02, pz, '#fff1cc', roofGroup)
    }
    scene.add(roofGroup)
    // Structural columns behind G03 travel lane (z=+0.8 and z=-2.6) for crisp 2-layer parallax
    for (const [cx, cz] of [[-2.1, -2.6], [2.1, -2.6], [-2.5, 0.8], [2.5, 0.8]]) {
      addBox(0.36, 4.0, 0.36, cx, 2.0, cz, '#50606d', scene, true)
    }
    // Reference wall sign (same bay identity as Camera Phase 2)
    const signCv = document.createElement('canvas')
    signCv.width = 512; signCv.height = 128
    const sg = signCv.getContext('2d')
    sg.fillStyle = '#112233'; sg.fillRect(0, 0, 512, 128)
    sg.fillStyle = '#e7ad28'; sg.fillRect(0, 114, 512, 14)
    sg.fillStyle = '#edf4f6'; sg.font = 'bold 38px sans-serif'; sg.textAlign = 'center'
    sg.fillText('WIT CAMERA BAY 01', 256, 58)
    sg.fillStyle = '#8ad4f5'; sg.font = 'bold 24px sans-serif'
    sg.fillText('5-LIB PILOT 01  •  9:16  •  24 FPS', 256, 96)
    const signTex = new T.CanvasTexture(signCv)
    signTex.colorSpace = T.SRGBColorSpace
    const signMesh = new T.Mesh(new T.PlaneGeometry(3.0, 0.75), new T.MeshBasicMaterial({map: signTex}))
    signMesh.position.set(0, 2.25, -4.28)
    scene.add(signMesh)

    // F3/P9 cutout standee binder (fixed floor origin -> zero airborne snap!)
    const SIZE = 768, FLOOR = 620, DENSITY = 1.6
    const aCanvas = document.createElement('canvas')
    aCanvas.width = aCanvas.height = SIZE
    const ag = aCanvas.getContext('2d', {alpha: true, willReadFrequently: true})
    const aTex = new T.CanvasTexture(aCanvas)
    aTex.colorSpace = T.SRGBColorSpace
    aTex.generateMipmaps = false
    aTex.minFilter = T.LinearFilter
    aTex.premultiplyAlpha = false

    const planeGeo = new T.PlaneGeometry(1, 1)
    const vtx = planeGeo.attributes.position
    const yTop = FLOOR / SIZE
    for (let i = 0; i < 4; i++) vtx.setY(i, yTop - (i >= 2 ? 1 : 0))
    vtx.needsUpdate = true
    planeGeo.computeBoundingSphere()

    const aMesh = new T.Mesh(
      planeGeo,
      new T.MeshBasicMaterial({map: aTex, transparent: true, alphaTest: 0.42, depthTest: true, depthWrite: true})
    )
    aMesh.name = 'G03_W05_T05_pilot01'
    aMesh.renderOrder = 3
    aMesh.scale.setScalar((SIZE * 2 * track.unitM) / DENSITY)
    scene.add(aMesh)

    const shadow = new T.Mesh(
      new T.CircleGeometry(0.24, 24),
      new T.MeshBasicMaterial({color: '#081018', transparent: true, opacity: 0.28, depthWrite: false})
    )
    shadow.rotation.x = -Math.PI / 2
    shadow.position.y = 0.008
    shadow.renderOrder = 2
    scene.add(shadow)

    // Precompute bodyStates for OneSceneCamera.objectLockTrack
    const bodyStates = track.path.map((r, f) => {
      const a = Math.max(0, f - 1), b = Math.min(TOTAL_FRAMES - 1, f + 1)
      const vx = (track.path[b].hipX - track.path[a].hipX) * FPS / Math.max(1, b - a)
      return {pos: [r.hipX, 1.0, r.hipZ], vel: [vx, 0, 0]}
    })
    const finalPivotX = track.path[178].hipX

    function cameraPoseAt(f) {
      const r = track.path[f]
      // CAM-MV-03: Lateral Parallel Track for opening idle + walk
      const mv03 = {
        eye: [r.hipX + 0.14, 1.18, 4.45],
        tgt: [r.hipX + 0.18, 0.90, track.laneZ],
        fov: 48.0,
        rollDeg: 0.0,
      }
      // CAM-AC-01: OneSceneCamera.objectLockTrack for run (smooth lag + parallax sway, full feet & headroom)
      const ac01 = OC.objectLockTrack(f, bodyStates, {
        lagFrames: 3,
        offset: [0.14, 0.22, 3.30],
        swayGain: 0.03,
        rollGain: 0.5,
        fov: 50.0,
        minY: 0.5,
        targetLift: -0.06,
      })
      // CAM-MV-01 -> CAM-FR-02 endpoint (Slow Tension Push-In settling cleanly to full-body Locked MCU/MS)
      const endX = clamp(finalPivotX + 0.02, -3.5, 3.5)
      const endLock = {
        eye: [endX, 1.18, 4.65],
        tgt: [finalPivotX, 0.88, track.laneZ],
        fov: 44.0,
        rollDeg: 0.0,
      }

      if (f < 76) return mv03
      if (f < 110) {
        const k = smooth((f - 76) / 6)
        return OC.blendPose(mv03, ac01, k)
      }
      if (f < 178) {
        // Track hero X during braking & turn so G03 stays centered while pushing smoothly into endLock
        const runEnd = OC.objectLockTrack(109, bodyStates, {
          lagFrames: 3, offset: [0.14, 0.22, 3.30], swayGain: 0.03, rollGain: 0.5, fov: 50.0, minY: 0.5, targetLift: -0.06,
        })
        const k = smooth((f - 110) / 56)
        const base = OC.blendPose(runEnd, endLock, k)
        const followT = smooth((f - 110) / 10) * (1 - k)
        const leadX = lerp(base.tgt[0], r.hipX, followT)
        return {
          eye: [lerp(base.eye[0], r.hipX + 0.06, followT * 0.85), base.eye[1], base.eye[2]],
          tgt: [leadX, base.tgt[1], base.tgt[2]],
          fov: base.fov,
          rollDeg: base.rollDeg,
        }
      }
      return endLock
    }

    function checkClipping(eye) {
      if (eye[1] < 0.16) return {clipped: true, reason: 'floor_penetration', minClearanceM: +eye[1].toFixed(3)}
      let minClear = 99
      for (const b of obstacles) {
        const dx = Math.max(b.min[0] - eye[0], 0, eye[0] - b.max[0])
        const dy = Math.max(b.min[1] - eye[1], 0, eye[1] - b.max[1])
        const dz = Math.max(b.min[2] - eye[2], 0, eye[2] - b.max[2])
        const dist = Math.hypot(dx, dy, dz)
        if (dist < minClear) minClear = dist
      }
      return {clipped: minClear < 0.08, reason: minClear < 0.08 ? 'obstacle_clip' : 'ok', minClearanceM: +minClear.toFixed(3)}
    }

    function renderFrame(f) {
      if (f < 0 || f >= TOTAL_FRAMES) throw Error('Frame out of range: ' + f)
      const r = track.path[f]
      const s = track.rawSamples[f]
      const meta = motionMetaAt(f)
      const pose = cameraPoseAt(f)

      // Exact camera-facing yaw relative to camera position
      const camBearing = Math.atan2(pose.eye[0] - r.hipX, pose.eye[2] - r.hipZ) / RAD
      const relYaw = wrapDeg(r.actorYawDeg - camBearing)
      // Guard: F3Rig.sequence blends omit cycleTravel, causing NaN inside F3Motion.project when key==='walk'
      const safeM = (s.motion === 'walk' && !Number.isFinite(s.m.cycleTravel))
        ? {...s.m, cycleTravel: 0}
        : s.m
      const p = F3Motion.project(relYaw, s.motion, 0, rig, safeM, {cycles: 0, elevation: 0})
      // Keep W05 pleated skirt clean across walk/run/brake/turn
      p.drawSkirt = hemW05
      for (const leg of p.legs) {
        leg.layer = (p.hip[2] + p.neck[2]) * 0.5 - 2 + leg.s * 0.2 * Math.sin(p.yaw)
      }

      ag.setTransform(1, 0, 0, 1, 0, 0)
      ag.clearRect(0, 0, SIZE, SIZE)
      ag.translate(SIZE / 2, FLOOR)
      ag.scale(DENSITY, DENSITY)
      ag.translate(-p.hip[0], 0)
      P9.drawPart(ag, {face: 'worry'}, p, 'motion')
      bleedAlpha(ag.getImageData(0, 0, SIZE, SIZE), SIZE)
      aTex.needsUpdate = true

      aMesh.position.set(r.hipX, 0, r.hipZ)
      aMesh.rotation.y = Math.atan2(pose.eye[0] - r.hipX, pose.eye[2] - r.hipZ)
      shadow.position.set(r.hipX, 0.008, r.hipZ)

      OC.applyCamera(camera, pose)
      renderer.render(scene, camera)

      ctx.clearRect(0, 0, width, height)
      ctx.drawImage(canvas, 0, 0)

      // Clean compact HUD showing live 5-Library IDs
      ctx.save()
      ctx.fillStyle = 'rgba(11, 24, 38, 0.84)'
      ctx.fillRect(10, 10, width - 20, 46)
      ctx.fillStyle = '#e7ad28'
      ctx.font = 'bold 15px monospace'
      ctx.fillText(`PILOT 01  |  ${meta.motionId}  |  ${meta.camId}`, 20, 30)
      ctx.fillStyle = '#d4e4ee'
      ctx.font = 'bold 12px monospace'
      ctx.fillText(`G03 ${pair}  •  ${meta.dirId}  •  F${String(f).padStart(3, '0')}/${TOTAL_FRAMES - 1}  •  x=${r.hipX.toFixed(2)}m`, 20, 47)
      ctx.restore()

      const clip = checkClipping(pose.eye)
      const projHead = new T.Vector3(r.hipX, 1.60, r.hipZ).project(camera)
      const projFoot = new T.Vector3(r.hipX, 0.0, r.hipZ).project(camera)
      const a = Math.max(0, f - 2), b = Math.min(TOTAL_FRAMES - 1, f + 2)
      const speedMps = +(FPS * Math.abs(track.path[b].hipX - track.path[a].hipX) / Math.max(1, b - a)).toFixed(3)

      return {
        png: output.toDataURL('image/png').split(',')[1],
        audit: {
          frame: f,
          segment: meta.segment,
          motionId: meta.motionId,
          camId: meta.camId,
          dirId: meta.dirId,
          hipX: +r.hipX.toFixed(4),
          speedMps,
          actorYawDeg: +r.actorYawDeg.toFixed(1),
          relYawDeg: +relYaw.toFixed(1),
          supportMarker: r.support,
          plantedSlipMm: r.slipMm,
          rawSlipMm: r.rawSlipMm,
          eye: pose.eye.map((v) => +v.toFixed(3)),
          fov: +pose.fov.toFixed(2),
          clip,
          actorInFrame: Math.abs(projHead.x) <= 0.96 && Math.abs(projHead.y) <= 0.96 && Math.abs(projFoot.y) <= 0.98,
        },
      }
    }

    // Extract REAL foot_contact and brake_stop events directly from the compiled 216-frame pose sequence
    function extractPilotEvents() {
      const events = []
      const sinceLift = [0, 0]
      let brakeDone = false
      let brakeSettleFrame = 142
      let seenTurnPivot = false
      let turnUncoveredNotes = []

      for (let f = 0; f < TOTAL_FRAMES; f++) {
        const s = track.rawSamples[f]
        const r = track.path[f]
        const pose = cameraPoseAt(f)
        OC.applyCamera(camera, pose)
        const projX = new T.Vector3(r.hipX, 0.5, r.hipZ).project(camera).x
        const pan = +clamp(projX * 0.35, -0.35, 0.35).toFixed(3)
        const a = Math.max(0, f - 2), b = Math.min(TOTAL_FRAMES - 1, f + 2)
        const speed_mps = +(FPS * Math.abs(track.path[b].hipX - track.path[a].hipX) / Math.max(1, b - a)).toFixed(3)

        if (s.motion === 'brake' && f >= 114 && !brakeDone) {
          const l0 = s.m.leg[0], l1 = s.m.leg[1]
          const y0 = Math.max(l0.heel.y, l0.toe.y), y1 = Math.max(l1.heel.y, l1.toe.y)
          if (y0 >= -2.0 || y1 >= -2.0) {
            const idx = y0 >= y1 ? 0 : 1
            const part = (idx ? 'L' : 'R') + '.' + (s.m.leg[idx].heel.y >= s.m.leg[idx].toe.y ? 'heel' : 'toe')
            events.push({
              frame: f, actor: 'G03', type: 'brake_stop', surface: 'landing_tile',
              speed_mps, pan, motion: 'f3.brake', part,
              at_m: [+r.worldX(s.m.leg[idx].heel.x).toFixed(4), 0.0, track.laneZ],
            })
            brakeDone = true
          }
        }
        if (brakeDone && s.motion === 'brake' && brakeSettleFrame === 142 && f > events.at(-1).frame + 4) {
          const bothGround = s.m.leg.every((l) => Math.max(l.heel.y, l.toe.y) >= -1.5)
          if (bothGround && speed_mps < 0.25) brakeSettleFrame = f
        }

        if (s.motion === 'turn' && !seenTurnPivot && s.m.face !== undefined && s.m.face < 0.85) {
          seenTurnPivot = true
          turnUncoveredNotes.push({frame: f, motion: 'f3.turn', note: '180° pivot toe rotation has no dedicated turn_pivot event in d376b10:contacts.cjs; Audio Selector supports scuff (FT_SHOE_SCUFF_WET_TILE) but left un-synthesized here per zero-guessing rule.'})
        }

        for (let k = 0; k < 2; k++) {
          const leg = s.m.leg[k]
          const partName = leg.heel.y > leg.toe.y ? 'heel' : 'toe'
          const y = leg[partName].y
          if (y < -3.0) { sinceLift[k]++; continue }
          if (sinceLift[k] >= 2 && (s.motion === 'walk' || s.motion === 'run') && speed_mps > 0.25) {
            events.push({
              frame: f, actor: 'G03', type: 'foot_contact', surface: 'landing_tile',
              speed_mps, pan, motion: 'f3.' + s.motion, part: (k ? 'L' : 'R') + '.' + partName,
              at_m: [+r.worldX(leg[partName].x).toFixed(4), 0.0, track.laneZ],
            })
          }
          sinceLift[k] = 0
        }
      }

      const hold_windows = {
        G03: [
          [0, 24],
          [brakeSettleFrame, 142],
          [178, TOTAL_FRAMES],
        ],
      }
      return {
        fps: FPS,
        total_frames: TOTAL_FRAMES,
        duration_sec: TOTAL_FRAMES / FPS,
        surface: 'landing_tile',
        span_m: track.spanM,
        lane_z_m: track.laneZ,
        x_range_m: [track.minX, track.maxX],
        events,
        hold_windows,
        uncovered_motion_notes: turnUncoveredNotes,
      }
    }

    root.renderFrame = renderFrame
    root.extractPilotEvents = extractPilotEvents
    return {
      ok: true, width, height, totalFrames: TOTAL_FRAMES,
      unitM: +track.unitM.toFixed(6),
      spanM: track.spanM,
      xRangeM: [track.minX, track.maxX],
      laneZ: track.laneZ,
    }
  }
})(typeof window !== 'undefined' ? window : globalThis)
