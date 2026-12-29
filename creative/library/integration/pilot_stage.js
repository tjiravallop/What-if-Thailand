// Library Integration Pilot 01 (Hardened) — Deterministic WebGL2 Stage (9:16, 24fps, 9.00s / 216f).
// Reuses read-only (zero duplication of Engine, skirt hook, track compiler, or contact extractor):
//   - Three.js & OneSceneCamera (camera_rig.js @ 3445461)
//   - Camera Phase 2 bay geometry (WIT CAMERA BAY 01 @ 5390d9b)
//   - Built F3/P9 rig (W05/T05 from Asset Library @ 6d97fc6)
//   - WitMotion (adapter.js @ 316b90b): compile(), projectMaster(), joints(), draw() (with native W05 hem skirt)
//   - WitMotionContacts (contacts.cjs @ 316b90b): collect() emitting foot_contact, brake_stop, turn_pivot
(function (root) {
  'use strict'
  const FPS = 24
  const TOTAL_FRAMES = 216 // 9.00s @ 24fps ([0, 216))
  const RAD = Math.PI / 180
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x))
  const lerp = (a, b, t) => a + (b - a) * t
  const smooth = (t) => { const u = clamp(t); return u * u * (3 - 2 * u) }
  const wrapDeg = (d) => (((d + 180) % 360) + 360) % 360 - 180

  // Exact 6-segment 216-frame fixture matching wit/library/motion @ 316b90b:pilot-fixture.cjs
  const PILOT_CLIPS = [
    {id: 'f3.idleBreath', frames: 24},
    {id: 'f3.walk',       frames: 46, cycles: 2, blend: 6},
    {id: 'f3.run',        frames: 26, cycles: 2, blend: 8},
    {id: 'f3.brake',      frames: 24, blend: 8},
    {id: 'f3.turn',       frames: 28, blend: 8},
    {id: 'f3.idleBreath', frames: 32, blend: 6},
  ]

  function motionMetaAt(f) {
    if (f < 24)  return {segment: 'idle_open', motionId: 'f3.idleBreath', camId: 'CAM-MV-03', dirId: 'DIR-CT-01'}
    if (f < 76)  return {segment: 'walk',      motionId: 'f3.walk',       camId: 'CAM-MV-03', dirId: 'DIR-CH-01'}
    if (f < 110) return {segment: 'run',       motionId: 'f3.run',        camId: 'CAM-AC-01', dirId: 'DIR-CH-01'}
    if (f < 142) return {segment: 'brake',     motionId: 'f3.brake',      camId: 'CAM-MV-01', dirId: 'DIR-RX-03'}
    if (f < 178) return {segment: 'turn',      motionId: 'f3.turn',       camId: 'CAM-MV-01', dirId: 'DIR-RX-03'}
    return            {segment: 'idle_hold', motionId: 'f3.idleBreath', camId: 'CAM-FR-02', dirId: 'DIR-ST-02'}
  }

  function assertAllFiniteJoints(WM, p, where) {
    const pts = WM.joints(p)
    const ok = pts.every((v) => Array.isArray(v) && v.length === 3 && v.every(Number.isFinite))
    if (!ok) throw Error('Non-finite projected joint detected at ' + where)
    return pts
  }

  root.initIntegrationPilotStage = async ({width = 540, height = 960, heightM = 1.68, pair = 'W05/T05'} = {}) => {
    const T = THREE
    const OC = root.OneSceneCamera
    const WM = root.WitMotion
    const WMC = root.WitMotionContacts
    if (!OC) throw Error('OneSceneCamera (camera_rig.js) must be loaded before pilot_stage.js')
    if (!WM || !WM.projectMaster || !WM.compile || !WM.joints) {
      throw Error('WitMotion (316b90b:adapter.js) with projectMaster/compile/joints must be loaded before pilot_stage.js')
    }
    if (!WMC || !WMC.collect) {
      throw Error('WitMotionContacts (316b90b:contacts.cjs) with collect() must be loaded before pilot_stage.js')
    }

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
    const laneZ = 1.35 // Clear of z=+0.8 columns (+0.55m forward) and z=+5.6 behind-cam wall

    // Compile via WitMotion.compile() directly, then center the travel span symmetrically in WIT CAMERA BAY 01
    const probe = WM.compile({pair, height: heightM, motionTrack: {start: 0, at: [0, 0, laneZ], yaw: 90, clips: PILOT_CLIPS}})
    const dists = probe.path.map((r) => r.distance)
    const minD = Math.min(...dists), maxD = Math.max(...dists)
    const startX = -(minD + maxD) * 0.5
    const track = WM.compile({pair, height: heightM, motionTrack: {start: 0, at: [startX, 0, laneZ], yaw: 90, clips: PILOT_CLIPS}})
    if (track.end !== TOTAL_FRAMES) throw Error(`Expected ${TOTAL_FRAMES} frames from WitMotion.compile, got ${track.end}`)

    // Derive frame-level hip trajectory and planted-foot slip directly from track.path / track.waypoints
    let lockedFramesCount = 0
    let maxLockedSlipMm = 0
    const pathInfo = track.path.map((row, f) => {
      const wp = track.waypoints[f]
      let slipMm = 0
      if (f > 0 && row.support >= 0) {
        lockedFramesCount++
        const cur = row.contacts[row.support]
        const prev = track.path[f - 1].contacts[row.support]
        slipMm = Math.hypot(cur[0] - prev[0], cur[1] - prev[1], cur[2] - prev[2]) * 1000
        if (slipMm > maxLockedSlipMm) maxLockedSlipMm = slipMm
      }
      return {
        f,
        motion: track.samples[f].motion,
        hipX: wp.at[0],
        hipZ: wp.at[2],
        actorYawDeg: wp.yaw,
        support: row.support,
        slipMm: +slipMm.toFixed(6),
      }
    })
    const xs = pathInfo.map((r) => r.hipX)
    const minX = Math.min(...xs), maxX = Math.max(...xs)
    const spanM = +(maxX - minX).toFixed(3)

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

    // F3/P9 cutout standee binder matching WitMotion adapter.js canvas geometry (SIZE=768, FLOOR=620, DENSITY=1.6)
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
    // CRITICAL: track.unit from 316b90b:adapter.js is already (2 * scale); do NOT multiply by 2 again!
    aMesh.scale.setScalar((SIZE * track.unit) / DENSITY)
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
    const bodyStates = pathInfo.map((r, f) => {
      const a = Math.max(0, f - 1), b = Math.min(TOTAL_FRAMES - 1, f + 1)
      const vx = (pathInfo[b].hipX - pathInfo[a].hipX) * FPS / Math.max(1, b - a)
      return {pos: [r.hipX, 1.0, r.hipZ], vel: [vx, 0, 0]}
    })
    const finalPivotX = track.waypoints[178].at[0]

    function cameraPoseAt(f) {
      const r = pathInfo[f]
      // CAM-MV-03: Lateral Parallel Track for opening idle + walk
      const mv03 = {
        eye: [r.hipX + 0.14, 1.18, 4.45],
        tgt: [r.hipX + 0.18, 0.90, laneZ],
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
        tgt: [finalPivotX, 0.88, laneZ],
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

    function verifyMotionHardening() {
      let nanCount = 0
      let matchesExplicitWalkTravel = true
      const explicitWalkTravel = rig.sample('walk', 0).cycleTravel
      for (let f = 24; f <= 29; f++) {
        const s = track.samples[f]
        const pDefault = WM.projectMaster(rig, s, 90)
        const pts = WM.joints(pDefault)
        if (!pts.every((v) => Array.isArray(v) && v.length === 3 && v.every(Number.isFinite))) {
          nanCount++
        }
        const pExplicit = WM.projectMaster(rig, {...s, m: {...s.m, cycleTravel: explicitWalkTravel}}, 90)
        if (JSON.stringify(pts) !== JSON.stringify(WM.joints(pExplicit))) {
          matchesExplicitWalkTravel = false
        }
      }
      let rejectsNaN = false
      let rejectsInf = false
      try {
        WM.projectMaster(rig, {...track.samples[24], m: {...track.samples[24].m, cycleTravel: NaN}}, 90)
      } catch (e) {
        rejectsNaN = /cycleTravel/i.test(String(e))
      }
      try {
        WM.projectMaster(rig, {...track.samples[24], m: {...track.samples[24].m, cycleTravel: Infinity}}, 90)
      } catch (e) {
        rejectsInf = /cycleTravel/i.test(String(e))
      }
      return {
        f24To29Finite: nanCount === 0,
        f24To29NaNCount: nanCount,
        matchesExplicitWalkTravel,
        rejectsNaNCycleTravel: rejectsNaN && rejectsInf,
        lockedFramesCount,
        maxLockedSlipMm: +maxLockedSlipMm.toFixed(6),
      }
    }

    function renderFrame(f) {
      if (f < 0 || f >= TOTAL_FRAMES) throw Error('Frame out of range: ' + f)
      const r = pathInfo[f]
      const s = track.samples[f]
      const meta = motionMetaAt(f)
      const pose = cameraPoseAt(f)

      // Exact camera-facing yaw relative to camera position (matches adapter.js bind())
      const camBearing = Math.atan2(pose.eye[0] - r.hipX, pose.eye[2] - r.hipZ) / RAD
      const relYaw = wrapDeg(r.actorYawDeg - camBearing)

      // Validate finite joints via WitMotion.projectMaster directly (no safeM workaround),
      // then render via track.draw() which uses WitMotion.projectMaster + native W05 hem skirt.
      const projected = WM.projectMaster(rig, s, relYaw)
      assertAllFiniteJoints(WM, projected, `F${f}`)
      track.draw(ag, f, relYaw)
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
      const speedMps = +(FPS * Math.abs(pathInfo[b].hipX - pathInfo[a].hipX) / Math.max(1, b - a)).toFixed(3)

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
          jointsFinite: true,
          eye: pose.eye.map((v) => +v.toFixed(3)),
          fov: +pose.fov.toFixed(2),
          clip,
          actorInFrame: Math.abs(projHead.x) <= 0.96 && Math.abs(projHead.y) <= 0.96 && Math.abs(projFoot.y) <= 0.98,
        },
      }
    }

    // Extract REAL events directly from WitMotionContacts.collect() (preserving turn_pivot — no forAudio04!)
    function extractPilotEvents() {
      const collected = WMC.collect(track, {actor: 'G03', surface: 'landing_tile', pan: 0})
      const events = collected.events.map((ev) => {
        const pose = cameraPoseAt(ev.frame)
        OC.applyCamera(camera, pose)
        const projX = new T.Vector3(ev.at_m[0], 0.5, ev.at_m[2]).project(camera).x
        const pan = +clamp(projX * 0.35, -0.35, 0.35).toFixed(3)
        return {...ev, pan}
      })
      return {
        fps: collected.fps,
        total_frames: TOTAL_FRAMES,
        duration_sec: TOTAL_FRAMES / FPS,
        surface: 'landing_tile',
        span_m: spanM,
        lane_z_m: laneZ,
        x_range_m: [+minX.toFixed(3), +maxX.toFixed(3)],
        events,
        hold_windows: {G03: collected.hold_windows},
        uncovered_motion_notes: [],
      }
    }

    root.renderFrame = renderFrame
    root.extractPilotEvents = extractPilotEvents
    root.verifyMotionHardening = verifyMotionHardening
    return {
      ok: true, width, height, totalFrames: TOTAL_FRAMES,
      unitM: +track.unit.toFixed(6),
      spanM,
      xRangeM: [+minX.toFixed(3), +maxX.toFixed(3)],
      laneZ,
      lockedFramesCount,
      maxLockedSlipMm: +maxLockedSlipMm.toFixed(6),
    }
  }
})(typeof window !== 'undefined' ? window : globalThis)
