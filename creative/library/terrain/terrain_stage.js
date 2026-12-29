// WIT Terrain Motion Phase 1 — Reusable WebGL2 Test Stage (9:16, 24fps).
// Reads exact geometry from WitTerrain.createSurface() (ZERO duplicated elevation constants).
// Supports 4 camera modes (static_side, front_oblique, rear_oblique, tracking) and
// single-pass clean + 2D debug overlay export (zero extra WebGL renders).
(function (root) {
  'use strict'
  const RAD = Math.PI / 180
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x))
  const lerp = (a, b, t) => a + (b - a) * t

  const SURFACE_COLORS = {
    landing_tile: '#667480',
    concrete_stairs: '#7c858c',
    street_asphalt: '#4a4f55',
    train_floor: '#70848a',
    wet_tile: '#435866',
  }

  function buildScenarioGeometry(T, world, surface) {
    const grp = new T.Group()
    const edgeMat = new T.LineBasicMaterial({color: '#0b1c29'})
    const {cfg, origin, basis, info} = surface

    function addBox(w, h, d, x, y, z, col) {
      const m = new T.Mesh(new T.BoxGeometry(w, h, d), new T.MeshBasicMaterial({color: col}))
      m.position.set(x, y, z)
      m.add(new T.LineSegments(new T.EdgesGeometry(m.geometry), edgeMat))
      grp.add(m)
      return m
    }

    // Helper: add slab spanning along local heading s in [s0, s1] with top face at topY, thickness thick, width wide
    function addSlabS(s0, s1, topY, thick, wide, col, latCenter = 0) {
      const len = Math.max(0.02, s1 - s0)
      const sc = (s0 + s1) * 0.5
      const cx = origin[0] + sc * basis.fwd[0] + latCenter * basis.left[0]
      const cz = origin[2] + sc * basis.fwd[2] + latCenter * basis.left[2]
      const m = new T.Mesh(new T.BoxGeometry(wide, thick, len), new T.MeshBasicMaterial({color: col}))
      m.position.set(cx, topY - thick * 0.5, cz)
      m.rotation.y = basis.yaw
      m.add(new T.LineSegments(new T.EdgesGeometry(m.geometry), edgeMat))
      grp.add(m)
      return m
    }

    // 360-degree enclosure bay centered on track midpoint
    const midY = info.y0
    addBox(12.0, 6.0, 0.2, 0.5, midY + 1.5, -5.0, '#2a3746')
    addBox(12.0, 6.0, 0.2, 0.5, midY + 1.5, 6.0, '#25313e')
    addBox(0.2, 6.0, 11.2, -5.4, midY + 1.5, 0.5, '#303f50')
    addBox(0.2, 6.0, 11.2, 6.4, midY + 1.5, 0.5, '#303f50')
    addBox(12.0, 0.16, 11.2, 0.5, midY + 4.4, 0.5, '#1e2833')
    // Base sub-floor below lowest possible step
    addBox(12.0, 0.2, 11.2, 0.5, Math.min(-1.8, midY - 1.5), 0.5, '#2b343e')
    // Reference wall sign
    const signCv = document.createElement('canvas')
    signCv.width = 512; signCv.height = 128
    const sg = signCv.getContext('2d')
    sg.fillStyle = '#112233'; sg.fillRect(0, 0, 512, 128)
    sg.fillStyle = '#e7ad28'; sg.fillRect(0, 114, 512, 14)
    sg.fillStyle = '#edf4f6'; sg.font = 'bold 34px sans-serif'; sg.textAlign = 'center'
    sg.fillText('WIT TERRAIN BAY 01', 256, 56)
    sg.fillStyle = '#8ad4f5'; sg.font = 'bold 22px sans-serif'
    sg.fillText(`${cfg.id || cfg.scenario}  •  9:16  •  24 FPS`, 256, 94)
    const signTex = new T.CanvasTexture(signCv)
    signTex.colorSpace = T.SRGBColorSpace
    const sign = new T.Mesh(new T.PlaneGeometry(3.4, 0.85), new T.MeshBasicMaterial({map: signTex}))
    sign.position.set(0.5, midY + 2.25, -4.85)
    grp.add(sign)

    const colMain = SURFACE_COLORS[cfg.surface] || '#6b7780'
    const colLand = SURFACE_COLORS[cfg.landingSurface] || '#60707d'
    const wide = 2.0

    if (cfg.scenario === 'flat' || cfg.scenario === 'landing_brake_turn') {
      addSlabS(-1.2, 4.4, info.y0, 0.22, 3.2, colMain)
      for (let k = -1; k <= 4; k++) addSlabS(k - 0.02, k + 0.02, info.y0 + 0.004, 0.008, 3.1, '#4b5863')
      addSlabS(-1.2, 4.4, info.y0 + 0.005, 0.008, 0.05, '#e7ad28', 0)
    } else if (cfg.scenario === 'stairs_down' || cfg.scenario === 'stairs_up') {
      const {sign, approach, stepHeightM, stepDepthM, stepCount, endY} = info
      const baseFloor = Math.min(info.y0, endY) - 0.35
      addSlabS(-1.4, approach, info.y0, info.y0 - baseFloor, wide, colLand)
      addSlabS(approach - 0.04, approach, info.y0 + 0.005, 0.009, wide, '#e7ad28') // safety nosing strip
      for (let k = 1; k <= stepCount; k++) {
        const s0 = approach + (k - 1) * stepDepthM
        const s1 = s0 + stepDepthM
        const topY = info.y0 + sign * k * stepHeightM
        addSlabS(s0, s1, topY, topY - baseFloor, wide, colMain)
        // Contrast yellow nosing stripe on every tread edge
        const edgeS = sign < 0 ? s1 - 0.035 : s0
        addSlabS(edgeS, edgeS + 0.035, topY + 0.004, 0.008, wide, '#e7ad28')
      }
      addSlabS(approach + stepCount * stepDepthM, approach + stepCount * stepDepthM + 2.2, endY, Math.max(0.22, endY - baseFloor), wide, colLand)
      // Far-side handrail posts (behind actor so never blocks view)
      const railLat = 0.92
      const addPost = (s, y) => {
        const px = origin[0] + s * basis.fwd[0] + railLat * basis.left[0]
        const pz = origin[2] + s * basis.fwd[2] + railLat * basis.left[2]
        addBox(0.05, 0.95, 0.05, px, y + 0.475, pz, '#9aa8b2')
      }
      addPost(0.0, info.y0)
      addPost(approach, info.y0)
      addPost(approach + stepCount * stepDepthM, endY)
    } else if (cfg.scenario === 'ramp_up_down') {
      const {approach, rampLen, crestLen, rise} = info
      const s1 = approach, s2 = s1 + rampLen, s3 = s2 + crestLen, s4 = s3 + rampLen
      const base = info.y0 - 0.25
      const shape = new T.Shape()
      shape.moveTo(-1.2, base)
      shape.lineTo(-1.2, info.y0)
      shape.lineTo(s1, info.y0)
      shape.lineTo(s2, info.y0 + rise)
      shape.lineTo(s3, info.y0 + rise)
      shape.lineTo(s4, info.y0)
      shape.lineTo(s4 + 1.4, info.y0)
      shape.lineTo(s4 + 1.4, base)
      shape.closePath()
      const geo = new T.ExtrudeGeometry(shape, {depth: wide, bevelEnabled: false})
      geo.translate(0, 0, -wide * 0.5)
      // Shape uses +X=s, +Y=worldY -> align with headingBasis (for directionDeg=90, +X=+fwd, +Z=-left)
      const mesh = new T.Mesh(geo, new T.MeshBasicMaterial({color: colMain}))
      mesh.position.set(origin[0], 0, origin[2])
      mesh.rotation.y = basis.yaw - Math.PI / 2
      mesh.add(new T.LineSegments(new T.EdgesGeometry(geo), edgeMat))
      grp.add(mesh)
      // Highlight ramp start/crest/end bands
      addSlabS(s1 - 0.03, s1 + 0.03, info.y0 + 0.005, 0.01, wide, '#e7ad28')
      addSlabS(s2, s3, info.y0 + rise + 0.005, 0.01, wide, '#5e6b75')
      addSlabS(s4 - 0.03, s4 + 0.03, info.y0 + 0.005, 0.01, wide, '#e7ad28')
    } else if (cfg.scenario === 'platform_step') {
      const {approach, gap, trainLen, trainY} = info
      const colTrain = SURFACE_COLORS[cfg.trainSurface] || '#70848a'
      const g1a = approach, g1b = g1a + gap, g2a = g1b + trainLen, g2b = g2a + gap
      addSlabS(-1.0, g1a, info.y0, 0.35, wide, colMain)
      addSlabS(g1a - 0.14, g1a, info.y0 + 0.005, 0.01, wide, '#e7ad28') // platform yellow safety line
      // Recessed dark gap cavity
      addSlabS(g1a, g1b, info.y0 - 0.30, 0.06, wide, '#0d141c')
      // Train car elevated floor + subtle rear doorframe wall behind actor
      addSlabS(g1b, g2a, trainY, trainY - (info.y0 - 0.35), wide, colTrain)
      addSlabS(g1b, g1b + 0.04, trainY + 0.005, 0.01, wide, '#e7ad28')
      addSlabS(g2a - 0.04, g2a, trainY + 0.005, 0.01, wide, '#e7ad28')
      // Rear cabin header/posts for instant visual clarity (positioned on far +lat side = -Z)
      const pxL = origin[0] + g1b * basis.fwd[0] + 0.92 * basis.left[0]
      const pzL = origin[2] + g1b * basis.fwd[2] + 0.92 * basis.left[2]
      const pxR = origin[0] + g2a * basis.fwd[0] + 0.92 * basis.left[0]
      const pzR = origin[2] + g2a * basis.fwd[2] + 0.92 * basis.left[2]
      addBox(0.08, 2.35, 0.08, pxL, trainY + 1.175, pzL, '#cfd8dc')
      addBox(0.08, 2.35, 0.08, pxR, trainY + 1.175, pzR, '#cfd8dc')
      addSlabS(g1b, g2a, trainY + 2.35, 0.18, 0.12, '#cfd8dc', 0.92)
      // Second gap & exit platform
      addSlabS(g2a, g2b, info.y0 - 0.30, 0.06, wide, '#0d141c')
      addSlabS(g2b, g2b + 1.8, info.y0, 0.35, wide, colMain)
      addSlabS(g2b, g2b + 0.14, info.y0 + 0.005, 0.01, wide, '#e7ad28')
    }

    world.add(grp)
  }

  function cameraPoseFor(mode, track, f) {
    const row = track.rows[f]
    const [rx, ry, rz] = row.root
    const {fwd, left} = track.surface.basis
    const right = [-left[0], 0, -left[2]] // camera side (+Z when directionDeg=90, +X when directionDeg=0)
    const xs = track.rows.map((r) => r.root[0])
    const ys = track.rows.map((r) => r.root[1])
    const zs = track.rows.map((r) => r.root[2])
    const midX = (Math.min(...xs) + Math.max(...xs)) * 0.5
    const midY = (Math.min(...ys) + Math.max(...ys)) * 0.5
    const midZ = (Math.min(...zs) + Math.max(...zs)) * 0.5
    const span = Math.max(2.0, Math.hypot(Math.max(...xs) - Math.min(...xs), Math.max(...zs) - Math.min(...zs)))
    const h = track.metrics.heightM
    const distScale = clamp(h / 1.68, 0.85, 1.15)

    if (mode === 'static_side') {
      const sideDist = Math.max(4.4, span * 1.45) * distScale
      return {
        eye: [midX + right[0] * sideDist, midY + 1.05 * distScale, midZ + right[2] * sideDist],
        tgt: [midX, midY + 0.72 * distScale, midZ],
        fov: 48,
        rollDeg: 0,
      }
    }
    if (mode === 'front_oblique') {
      const d = 2.55 * distScale
      return {
        eye: [rx + (right[0] + fwd[0]) * d, ry + 1.25 * distScale, rz + (right[2] + fwd[2]) * d],
        tgt: [rx + fwd[0] * 0.10, ry + 0.76 * distScale, rz + fwd[2] * 0.10],
        fov: 46,
        rollDeg: 0,
      }
    }
    if (mode === 'rear_oblique') {
      const d = 2.52 * distScale
      return {
        eye: [rx + (right[0] - fwd[0]) * d, ry + 1.32 * distScale, rz + (right[2] - fwd[2]) * d],
        tgt: [rx - fwd[0] * 0.05, ry + 0.76 * distScale, rz - fwd[2] * 0.05],
        fov: 46,
        rollDeg: 0,
      }
    }
    // tracking (default): smooth side-following camera centered on actor pelvis height
    const td = 3.45 * distScale
    return {
      eye: [rx + right[0] * td + fwd[0] * 0.12, ry + 1.10 * distScale, rz + right[2] * td + fwd[2] * 0.12],
      tgt: [rx + fwd[0] * 0.08, ry + 0.78 * distScale, rz + fwd[2] * 0.08],
      fov: 46,
      rollDeg: 0,
    }
  }

  function projectToPx(T, camera, worldPt, w, h) {
    const v = new T.Vector3(worldPt[0], worldPt[1], worldPt[2]).project(camera)
    return [(v.x * 0.5 + 0.5) * w, (-v.y * 0.5 + 0.5) * h, v.z]
  }

  root.initTerrainStage = async ({cfg, camMode = 'tracking', width = 540, height = 960} = {}) => {
    const T = THREE
    const WT = root.WitTerrain
    const OC = root.OneSceneCamera
    if (!WT || !OC) throw Error('WitTerrain and OneSceneCamera must be loaded before terrain_stage.js')

    await F3Wardrobe.ready

    // Center scenario horizontally around X=0 inside bay for crisp camera framing
    const probeSurf = WT.createSurface({...cfg, origin: [0, cfg.floorHeightM, 0]})
    const roughSpan = (() => {
      if (cfg.scenario === 'stairs_down' || cfg.scenario === 'stairs_up') return 0.56 + cfg.stepCount * cfg.stepDepthM + 0.30
      if (cfg.scenario === 'ramp_up_down') return 0.50 + cfg.rampLengthM * 2 + 0.60 + 0.52
      if (cfg.scenario === 'platform_step') return 0.56 + cfg.gapM * 2 + 1.24 + 0.62
      return 2.6
    })()
    const origin = cfg.origin || [-roughSpan * 0.45, cfg.floorHeightM, 0]
    const track = WT.compileTerrainTrack({...cfg, origin})

    const canvas = document.createElement('canvas')
    const gl = canvas.getContext('webgl2', {antialias: true, preserveDrawingBuffer: true})
    if (!gl) throw Error('Terrain stage requires WebGL2')
    const renderer = new T.WebGLRenderer({canvas, context: gl})
    renderer.setSize(width, height, false)
    renderer.outputColorSpace = T.SRGBColorSpace
    renderer.toneMapping = T.NoToneMapping

    const cleanCv = document.createElement('canvas')
    cleanCv.width = width; cleanCv.height = height
    const cleanCtx = cleanCv.getContext('2d', {alpha: false})

    const dbgCv = document.createElement('canvas')
    dbgCv.width = width; dbgCv.height = height
    const dbgCtx = dbgCv.getContext('2d', {alpha: false})

    const scene = new T.Scene()
    scene.background = new T.Color('#1d2a3a')
    scene.fog = new T.Fog('#1d2a3a', 12, 30)
    const camera = new T.PerspectiveCamera(46, width / height, 0.05, 60)

    buildScenarioGeometry(T, scene, track.surface)

    // Fixed-origin standee quad (zero dynamic bounds.bottom shifting!)
    const standee = WT.createStandeeQuad(T, track.unitM, {size: 768, originY: 530, density: 1.45})
    const aCanvas = document.createElement('canvas')
    aCanvas.width = aCanvas.height = standee.SIZE
    const ag = aCanvas.getContext('2d', {alpha: true, willReadFrequently: true})
    const aTex = new T.CanvasTexture(aCanvas)
    aTex.colorSpace = T.SRGBColorSpace
    aTex.generateMipmaps = false
    aTex.minFilter = T.LinearFilter
    aTex.premultiplyAlpha = false

    const aMesh = new T.Mesh(
      standee.geo,
      new T.MeshBasicMaterial({map: aTex, transparent: true, alphaTest: 0.42, depthTest: true, depthWrite: true})
    )
    aMesh.scale.setScalar(standee.scale)
    aMesh.renderOrder = 3
    scene.add(aMesh)

    const shadow = new T.Mesh(
      new T.CircleGeometry(0.22 * (cfg.heightM / 1.68), 24),
      new T.MeshBasicMaterial({color: '#081018', transparent: true, opacity: 0.30, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2})
    )
    shadow.rotation.x = -Math.PI / 2
    shadow.renderOrder = 2
    scene.add(shadow)

    // Collect full track telemetry across all frames (no extra WebGL renders needed for QA)
    function auditTrack(mode = camMode) {
      const tele = []
      for (let f = 0; f < track.end; f++) {
        const pose = cameraPoseFor(mode, track, f)
        const res = WT.poseFrame(track, f, pose.eye)
        tele.push(res.telemetry)
      }
      return tele
    }

    function renderFrame(f, opts = {}) {
      const activeMode = opts.camMode || camMode
      const pose = cameraPoseFor(activeMode, track, f)
      const row = track.rows[f]
      const solved = WT.poseFrame(track, f, pose.eye)
      const p = solved.p
      const tele = solved.telemetry

      ag.setTransform(1, 0, 0, 1, 0, 0)
      ag.clearRect(0, 0, standee.SIZE, standee.SIZE)
      ag.translate(standee.SIZE / 2, standee.ORIGIN_Y)
      ag.scale(standee.DENSITY, standee.DENSITY)
      ag.translate(-p.hip[0], 0)
      P9.drawPart(ag, {face: solved.face}, p, 'motion')
      aTex.needsUpdate = true

      aMesh.position.set(row.root[0], row.pelvisWorldY, row.root[2])
      aMesh.rotation.y = Math.atan2(pose.eye[0] - row.root[0], pose.eye[2] - row.root[2])
      shadow.position.set(row.fixedWorld[0], row.fixedWorld[1] + 0.008, row.fixedWorld[2])

      OC.applyCamera(camera, pose)
      camera.updateMatrixWorld(true)
      renderer.render(scene, camera)

      // Clean frame composite
      cleanCtx.clearRect(0, 0, width, height)
      cleanCtx.drawImage(canvas, 0, 0)
      if (opts.showHud !== false) {
        cleanCtx.save()
        cleanCtx.fillStyle = 'rgba(11, 24, 38, 0.82)'
        cleanCtx.fillRect(10, 10, width - 20, 44)
        cleanCtx.fillStyle = '#e7ad28'
        cleanCtx.font = 'bold 14px monospace'
        cleanCtx.fillText(`${cfg.id || cfg.scenario}  |  ${cfg.pair} (${cfg.heightM.toFixed(2)}m)  |  ${activeMode}`, 18, 29)
        cleanCtx.fillStyle = '#d4e4ee'
        cleanCtx.font = 'bold 11px monospace'
        cleanCtx.fillText(`F${String(f).padStart(3, '0')}/${track.end - 1} • ${tele.surface} • step=${tele.stepIndex ?? '-'} • slope=${tele.slopeDeg.toFixed(1)}° • slip=${tele.plantedSlipMm.toFixed(3)}mm`, 18, 45)
        cleanCtx.restore()
      }

      const out = {
        png: cleanCv.toDataURL('image/png').split(',')[1],
        telemetry: tele,
        camPose: pose,
      }

      // Optional separate 2D debug overlay (reuses same WebGL render — zero extra GPU cost!)
      if (opts.withDebug) {
        dbgCtx.drawImage(cleanCv, 0, 0)
        // Pelvis elevation polyline across track in yellow
        dbgCtx.save()
        dbgCtx.strokeStyle = '#ffd54a'
        dbgCtx.lineWidth = 2.5
        dbgCtx.beginPath()
        for (let k = 0; k < track.end; k++) {
          const r = track.rows[k]
          const pt = projectToPx(T, camera, [r.root[0], r.pelvisWorldY + track.metrics.hipLocalM, r.root[2]], width, height)
          if (k === 0) dbgCtx.moveTo(pt[0], pt[1])
          else dbgCtx.lineTo(pt[0], pt[1])
        }
        dbgCtx.stroke()
        const curHip = projectToPx(T, camera, [row.root[0], row.pelvisWorldY + track.metrics.hipLocalM, row.root[2]], width, height)
        dbgCtx.fillStyle = '#ffd54a'
        dbgCtx.beginPath(); dbgCtx.arc(curHip[0], curHip[1], 5, 0, Math.PI * 2); dbgCtx.fill()

        // Planted foot green crosshair
        const pf = projectToPx(T, camera, tele.fixedWorld, width, height)
        dbgCtx.strokeStyle = '#2ef286'; dbgCtx.lineWidth = 2.5
        dbgCtx.beginPath()
        dbgCtx.moveTo(pf[0] - 11, pf[1]); dbgCtx.lineTo(pf[0] + 11, pf[1])
        dbgCtx.moveTo(pf[0], pf[1] - 11); dbgCtx.lineTo(pf[0], pf[1] + 11)
        dbgCtx.stroke()
        dbgCtx.fillStyle = '#2ef286'; dbgCtx.font = 'bold 11px monospace'
        dbgCtx.fillText(`PLANT err=${tele.footContactErrorMm.toFixed(2)}mm y=${tele.fixedWorld[1].toFixed(2)}m`, pf[0] + 12, pf[1] + 4)

        // Swing foot cyan dot
        if (tele.swingWorld) {
          const sf = projectToPx(T, camera, tele.swingWorld, width, height)
          dbgCtx.fillStyle = '#4ad4ff'
          dbgCtx.beginPath(); dbgCtx.arc(sf[0], sf[1], 5.5, 0, Math.PI * 2); dbgCtx.fill()
          dbgCtx.fillText(`SWING clr=${((tele.swingClearanceM ?? 0) * 1000).toFixed(0)}mm`, sf[0] + 10, sf[1] - 4)
        }

        // Bottom debug telemetry box
        dbgCtx.fillStyle = 'rgba(8, 18, 28, 0.85)'
        dbgCtx.fillRect(10, height - 62, width - 20, 52)
        dbgCtx.fillStyle = '#ffd54a'; dbgCtx.font = 'bold 11px monospace'
        dbgCtx.fillText(`PELVIS y=${row.pelvisWorldY.toFixed(3)}m  dY=${(tele.pelvisDeltaYM * 1000).toFixed(1)}mm/f  reach=${tele.legStretchRatio.toFixed(3)}  clamped=${tele.ikClamped}`, 18, height - 42)
        dbgCtx.fillStyle = tele.kneeReversed ? '#ff5f5f' : '#2ef286'
        dbgCtx.fillText(`KNEE dot=${tele.kneeForwardDot.toFixed(2)} rev=${tele.kneeReversed}  SKIRT=${tele.skirtCoverageOk}  IK_RES=${tele.ikResidualMm.toFixed(2)}mm`, 18, height - 22)
        dbgCtx.restore()
        out.debugPng = dbgCv.toDataURL('image/png').split(',')[1]
      }
      return out
    }

    function extractEvents(actorName = cfg.actor || 'HERO') {
      return WT.extractTerrainEvents(track, {
        actor: actorName,
        panFn: (fr, atM) => {
          const pose = cameraPoseFor(camMode, track, fr)
          OC.applyCamera(camera, pose)
          camera.updateMatrixWorld(true)
          const px = new T.Vector3(atM[0], atM[1] + 0.5, atM[2]).project(camera).x
          return +clamp(px * 0.35, -0.35, 0.35).toFixed(3)
        },
      })
    }

    root.renderTerrainFrame = renderFrame
    root.auditTerrainTrack = auditTrack
    root.extractTerrainEvents = extractEvents
    root.getTerrainTrackMeta = () => ({
      mode: track.mode,
      scenario: track.scenario,
      totalFrames: track.end,
      origin: track.surface.origin,
      profileId: track.metrics.profileId,
      heightM: track.metrics.heightM,
      hasSkirt: track.metrics.hasSkirt,
      hipLocalM: +track.metrics.hipLocalM.toFixed(4),
      maxLegM: +track.metrics.maxLegM.toFixed(4),
      holdWindows: track.holdWindows,
    })
    return root.getTerrainTrackMeta()
  }
})(typeof window !== 'undefined' ? window : globalThis)
