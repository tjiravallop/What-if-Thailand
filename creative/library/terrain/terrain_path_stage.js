// WIT Terrain Motion Phase 2 — Universal Multi-Segment WebGL2 Test Stage (9:16, 24fps).
// Builds 360° enclosure and exact architectural slabs directly from WitTerrainPath.compilePathTrack().
// Supports 4 camera modes (static_side, front_oblique, rear_oblique, tracking via OneSceneCamera.objectLockTrack)
// and single-pass clean + 2D debug overlay export (zero extra WebGL renders).
(function (root) {
  'use strict'
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x))

  const SURFACE_COLORS = {
    landing_tile: '#667480',
    concrete_stairs: '#7c858c',
    street_asphalt: '#4a4f55',
    train_floor: '#70848a',
    wet_tile: '#435866',
  }

  function computePathBounds(built, rows) {
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity, minZ = Infinity, maxZ = -Infinity
    const expand = (x, y, z) => {
      if (x < minX) minX = x; if (x > maxX) maxX = x
      if (y < minY) minY = y; if (y > maxY) maxY = y
      if (z < minZ) minZ = z; if (z > maxZ) maxZ = z
    }
    for (const seg of built.segments) {
      expand(seg.startPt[0], seg.startPt[1], seg.startPt[2])
      expand(seg.endPt[0], seg.endPt[1], seg.endPt[2])
      if (seg.pivotPt) expand(seg.pivotPt[0], seg.pivotPt[1], seg.pivotPt[2])
    }
    for (const r of rows) expand(r.root[0], r.root[1], r.root[2])
    return {
      minX, maxX, minY, maxY, minZ, maxZ,
      midX: (minX + maxX) * 0.5,
      midY: (minY + maxY) * 0.5,
      midZ: (minZ + maxZ) * 0.5,
      spanX: Math.max(1.2, maxX - minX),
      spanY: Math.max(0.8, maxY - minY),
      spanZ: Math.max(1.2, maxZ - minZ),
    }
  }

  function buildPathGeometry(T, world, built, bounds) {
    const grp = new T.Group()
    const edgeMat = new T.LineBasicMaterial({color: '#0b1c29'})
    const baseSubY = bounds.minY - 0.55

    function addBox(w, h, d, x, y, z, col) {
      const m = new T.Mesh(new T.BoxGeometry(w, h, d), new T.MeshBasicMaterial({color: col}))
      m.position.set(x, y, z)
      m.add(new T.LineSegments(new T.EdgesGeometry(m.geometry), edgeMat))
      grp.add(m)
      return m
    }

    function addSegSlab(seg, s0, s1, l0, l1, topY, thick, col) {
      const len = Math.max(0.02, s1 - s0)
      const wid = Math.max(0.02, l1 - l0)
      const sc = (s0 + s1) * 0.5
      const lc = (l0 + l1) * 0.5
      const cx = seg.startPt[0] + sc * seg.basis.fwd[0] + lc * seg.basis.left[0]
      const cz = seg.startPt[2] + sc * seg.basis.fwd[2] + lc * seg.basis.left[2]
      const m = new T.Mesh(new T.BoxGeometry(wid, thick, len), new T.MeshBasicMaterial({color: col}))
      m.position.set(cx, topY - thick * 0.5, cz)
      m.rotation.y = seg.basis.yaw
      m.add(new T.LineSegments(new T.EdgesGeometry(m.geometry), edgeMat))
      grp.add(m)
      return m
    }

    function addPost(seg, s, lat, y, h = 0.92) {
      const px = seg.startPt[0] + s * seg.basis.fwd[0] + lat * seg.basis.left[0]
      const pz = seg.startPt[2] + s * seg.basis.fwd[2] + lat * seg.basis.left[2]
      addBox(0.045, h, 0.045, px, y + h * 0.5, pz, '#9aa8b2')
    }

    // Generous 360° enclosure bay so moving cameras never see empty void
    const bayW = Math.max(14, bounds.spanX + 10)
    const bayD = Math.max(14, bounds.spanZ + 10)
    const bayH = Math.max(7.0, bounds.spanY + 5.8)
    const bayTop = bounds.maxY + 4.4
    const bayBot = baseSubY - 0.15
    const backZ = bounds.minZ - 4.8
    const frontZ = bounds.maxZ + 6.0
    const leftX = bounds.minX - 5.2
    const rightX = bounds.maxX + 5.2

    addBox(bayW, bayH, 0.2, bounds.midX, (bayTop + bayBot) * 0.5, backZ, '#283645')
    addBox(bayW, bayH, 0.2, bounds.midX, (bayTop + bayBot) * 0.5, frontZ, '#24303e')
    addBox(0.2, bayH, bayD, leftX, (bayTop + bayBot) * 0.5, bounds.midZ, '#2e3d4f')
    addBox(0.2, bayH, bayD, rightX, (bayTop + bayBot) * 0.5, bounds.midZ, '#2e3d4f')
    addBox(bayW, 0.16, bayD, bounds.midX, bayTop, bounds.midZ, '#1d2732')
    addBox(bayW, 0.20, bayD, bounds.midX, bayBot, bounds.midZ, '#27313b')

    // Wall signage identifying WIT TERRAIN BAY 02 and path ID
    const signCv = document.createElement('canvas')
    signCv.width = 560; signCv.height = 128
    const sg = signCv.getContext('2d')
    sg.fillStyle = '#112233'; sg.fillRect(0, 0, 560, 128)
    sg.fillStyle = '#e7ad28'; sg.fillRect(0, 114, 560, 14)
    sg.fillStyle = '#edf4f6'; sg.font = 'bold 30px sans-serif'; sg.textAlign = 'center'
    sg.fillText('WIT TERRAIN BAY 02  •  PATHS', 280, 52)
    sg.fillStyle = '#8ad4f5'; sg.font = 'bold 19px monospace'
    sg.fillText(`${built.cfg.id}  •  ${built.segments.length} segs  •  24 FPS`, 280, 92)
    const signTex = new T.CanvasTexture(signCv)
    signTex.colorSpace = T.SRGBColorSpace
    const sign = new T.Mesh(new T.PlaneGeometry(3.6, 0.82), new T.MeshBasicMaterial({map: signTex}))
    sign.position.set(bounds.midX, bounds.maxY + 2.15, backZ + 0.16)
    grp.add(sign)

    // Architectural segment meshes
    for (let idx = 0; idx < built.segments.length; idx++) {
      const seg = built.segments[idx]
      const col = SURFACE_COLORS[seg.surface] || '#6b7780'
      const hw = seg.widthM * 0.5
      const baseH = (y) => Math.max(0.18, y - baseSubY)

      if (seg.type === 'flat') {
        addSegSlab(seg, 0, seg.lengthM, -hw, hw, seg.startPt[1], baseH(seg.startPt[1]), col)
        // subtle seam markers & centerline
        const marks = Math.floor(seg.lengthM / 0.5)
        for (let k = 1; k < marks; k++) {
          const s = k * 0.5
          addSegSlab(seg, s - 0.015, s + 0.015, -hw + 0.02, hw - 0.02, seg.startPt[1] + 0.004, 0.008, '#3f4b55')
        }
        addSegSlab(seg, 0, seg.lengthM, -0.025, 0.025, seg.startPt[1] + 0.005, 0.008, seg.gait === 'run' ? '#ff9f43' : '#e7ad28')
      } else if (seg.type === 'stairs') {
        // Flight treads + yellow safety nosings
        for (let k = 1; k <= seg.stepCount; k++) {
          const s0 = (k - 1) * seg.stepDepthM
          const s1 = s0 + seg.stepDepthM
          const topY = seg.startPt[1] + seg.sign * k * seg.stepHeightM
          addSegSlab(seg, s0, s1, -hw, hw, topY, baseH(topY), col)
          const edgeS = seg.sign < 0 ? s1 - 0.035 : s0
          addSegSlab(seg, edgeS, edgeS + 0.035, -hw, hw, topY + 0.004, 0.008, '#e7ad28')
        }
        // Only place handrail posts on the far (-Z world) outer edge so foreground camera stays unobstructed
        if (Math.abs(seg.basis.left[2] + 1) < 0.25) {
          addPost(seg, 0.04, hw - 0.05, seg.startPt[1])
          addPost(seg, seg.runLen - 0.04, hw - 0.05, seg.endPt[1])
        } else if (Math.abs(seg.basis.left[0] + 1) < 0.25) {
          addPost(seg, 0.04, hw - 0.05, seg.startPt[1])
          addPost(seg, seg.runLen - 0.04, hw - 0.05, seg.endPt[1])
        }
      } else if (seg.type === 'ramp') {
        const shape = new T.Shape()
        shape.moveTo(0, baseSubY)
        shape.lineTo(0, seg.startPt[1])
        shape.lineTo(seg.lengthM, seg.endPt[1])
        shape.lineTo(seg.lengthM, baseSubY)
        shape.closePath()
        const geo = new T.ExtrudeGeometry(shape, {depth: seg.widthM, bevelEnabled: false})
        geo.translate(0, 0, -hw)
        const mesh = new T.Mesh(geo, new T.MeshBasicMaterial({color: col}))
        mesh.position.set(seg.startPt[0], 0, seg.startPt[2])
        mesh.rotation.y = seg.basis.yaw - Math.PI / 2
        mesh.add(new T.LineSegments(new T.EdgesGeometry(geo), edgeMat))
        grp.add(mesh)
        addSegSlab(seg, 0, 0.05, -hw, hw, seg.startPt[1] + 0.005, 0.009, '#e7ad28')
        addSegSlab(seg, seg.lengthM - 0.05, seg.lengthM, -hw, hw, seg.endPt[1] + 0.005, 0.009, '#e7ad28')
      } else if (seg.type === 'landing') {
        let sMin = 0, sMax = seg.lengthM, lMin = -hw, lMax = hw
        if (Math.abs(seg.turnDeg) === 90) {
          sMax = seg.cornerHalf * 2
          lMin = -seg.cornerHalf; lMax = seg.cornerHalf
        } else if (Math.abs(seg.turnDeg) === 180) {
          sMax = seg.depth
          lMin = Math.min(-hw, seg.laneOffsetM - hw)
          lMax = Math.max(hw, seg.laneOffsetM + hw)
        }
        addSegSlab(seg, sMin, sMax, lMin, lMax, seg.startPt[1], baseH(seg.startPt[1]), col)
        // Entry & seam accent strips
        addSegSlab(seg, 0, 0.04, -hw, hw, seg.startPt[1] + 0.005, 0.008, seg.gait === 'decel' ? '#ff9f43' : '#94a7b5')
        // Turn directional guide arc drawn onto slab top
        if (Math.abs(seg.turnDeg) === 90 || Math.abs(seg.turnDeg) === 180) {
          const pts = []
          const yGuide = seg.startPt[1] + 0.01
          if (Math.abs(seg.turnDeg) === 90) {
            pts.push(new T.Vector3(seg.startPt[0], yGuide, seg.startPt[2]))
            pts.push(new T.Vector3(seg.pivotPt[0], yGuide, seg.pivotPt[2]))
            pts.push(new T.Vector3(seg.endPt[0], yGuide, seg.endPt[2]))
          } else {
            const r = Math.abs(seg.laneOffsetM) * 0.5
            const latDir = Math.sign(seg.laneOffsetM)
            const centerS = Math.min(seg.depth * 0.22, 0.22)
            const cx = seg.startPt[0] + centerS * seg.basis.fwd[0] + (seg.laneOffsetM * 0.5) * seg.basis.left[0]
            const cz = seg.startPt[2] + centerS * seg.basis.fwd[2] + (seg.laneOffsetM * 0.5) * seg.basis.left[2]
            for (let k = 0; k <= 20; k++) {
              const ang = (k / 20) * Math.PI
              const ps = Math.sin(ang) * r
              const pl = -Math.cos(ang) * r * latDir
              pts.push(new T.Vector3(cx + ps * seg.basis.fwd[0] + pl * seg.basis.left[0], yGuide, cz + ps * seg.basis.fwd[2] + pl * seg.basis.left[2]))
            }
          }
          const lineGeo = new T.BufferGeometry().setFromPoints(pts)
          grp.add(new T.Line(lineGeo, new T.LineBasicMaterial({color: '#ffd54a'})))
        }
        // Subtle seam stripe marking segment boundary
        if (idx > 0 && built.segments[idx - 1].surface !== seg.surface) {
          addSegSlab(seg, 0, 0.035, -hw, hw, seg.startPt[1] + 0.006, 0.008, '#8ad4f5')
        }
      } else if (seg.type === 'step_gap') {
        const preCol = SURFACE_COLORS[seg.preSurface] || '#667480'
        const gapFloorY = Math.min(seg.startPt[1], seg.endPt[1]) - 0.30
        // Yellow platform safety lip right before gap
        addSegSlab(seg, -0.10, 0, -hw, hw, seg.startPt[1] + 0.006, 0.01, '#e7ad28')
        // Recessed dark cavity inside gap
        addSegSlab(seg, 0, seg.gapM, -hw, hw, gapFloorY, Math.max(0.08, gapFloorY - baseSubY), '#0c131b')
        // Post-gap raised surface slab
        addSegSlab(seg, seg.gapM, seg.totalLen, -hw, hw, seg.endPt[1], baseH(seg.endPt[1]), col)
        addSegSlab(seg, seg.gapM, seg.gapM + 0.045, -hw, hw, seg.endPt[1] + 0.005, 0.009, '#e7ad28')
        // Subtle far-side doorway posts for train_floor readability (never occludes foreground camera)
        if (seg.surface === 'train_floor') {
          addPost(seg, seg.gapM + 0.04, hw - 0.06, seg.endPt[1], 2.25)
          addPost(seg, seg.totalLen - 0.04, hw - 0.06, seg.endPt[1], 2.25)
          addSegSlab(seg, seg.gapM, seg.totalLen, hw - 0.12, hw, seg.endPt[1] + 2.25, 0.16, '#cfd8dc')
        }
        void preCol
      }
    }

    world.add(grp)
  }

  function buildBodyStates(track) {
    const n = track.rows.length
    const out = []
    for (let f = 0; f < n; f++) {
      const r = track.rows[f].root
      const prev = track.rows[Math.max(0, f - 1)].root
      const next = track.rows[Math.min(n - 1, f + 1)].root
      const dt = Math.max(1, Math.min(n - 1, f + 1) - Math.max(0, f - 1)) / 24
      out.push({
        pos: [r[0], r[1], r[2]],
        vel: [(next[0] - prev[0]) / dt, (next[1] - prev[1]) / dt, (next[2] - prev[2]) / dt],
      })
    }
    return out
  }

  function cameraPoseFor(mode, track, f, bounds, bodyStates) {
    const OC = root.OneSceneCamera
    const row = track.rows[f]
    const [rx, ry, rz] = row.root
    const h = track.metrics.heightM
    const distScale = clamp(h / 1.68, 0.85, 1.15)
    const maxSpan = Math.max(bounds.spanX, bounds.spanZ)
    const hasTurn90 = track.built.segments.some((s) => s.type === 'landing' && Math.abs(s.turnDeg) === 90)
    const hasUTurn = track.built.segments.some((s) => s.type === 'landing' && Math.abs(s.turnDeg) === 180)
    const hasTurn = hasTurn90 || hasUTurn

    if (mode === 'static_side') {
      const sideDist = Math.max(4.6, maxSpan * (hasTurn ? 1.55 : 1.38)) * distScale
      const elev = (hasTurn ? 2.05 : 1.08) * distScale
      if (hasTurn90) {
        return {
          eye: [bounds.minX - sideDist * 0.92, bounds.midY + elev, bounds.midZ + sideDist * 0.18],
          tgt: [bounds.midX, bounds.midY + 0.55 * distScale, bounds.midZ],
          fov: 50,
          rollDeg: 0,
        }
      }
      return {
        eye: [bounds.midX + (hasUTurn ? 0.35 : 0), bounds.midY + elev, bounds.maxZ + sideDist],
        tgt: [bounds.midX, bounds.midY + 0.55 * distScale, bounds.midZ],
        fov: hasTurn ? 50 : 48,
        rollDeg: 0,
      }
    }
    if (mode === 'front_oblique') {
      const d = 2.65 * distScale
      return {
        eye: [rx + d * 0.85, ry + 1.35 * distScale, rz + d * 0.95],
        tgt: [rx, ry + 0.76 * distScale, rz],
        fov: 46,
        rollDeg: 0,
      }
    }
    if (mode === 'rear_oblique') {
      const d = 2.60 * distScale
      return {
        eye: [rx - d * 0.85, ry + 1.42 * distScale, rz + d * 0.95],
        tgt: [rx, ry + 0.76 * distScale, rz],
        fov: 46,
        rollDeg: 0,
      }
    }
    // Real moving tracking camera powered by OneSceneCamera.objectLockTrack()
    const td = (hasUTurn ? 3.85 : 3.55) * distScale
    const trackOffset = hasTurn90
      ? [-3.35 * distScale, 1.75 * distScale, 0.30 * distScale]
      : [hasUTurn ? 0.25 : 0.14, (hasUTurn ? 1.38 : 1.08) * distScale, td]
    const pose = OC.objectLockTrack(f, bodyStates, {
      lagFrames: 5,
      offset: trackOffset,
      swayGain: 0.08,
      rollGain: 0.0,
      fov: hasTurn ? 49 : 46,
      orbitRate: 0.0,
      minY: bounds.minY - 0.15,
      targetLift: 0.65 * distScale,
    })
    return pose
  }

  function projectToPx(T, camera, worldPt, w, h) {
    const v = new T.Vector3(worldPt[0], worldPt[1], worldPt[2]).project(camera)
    return [(v.x * 0.5 + 0.5) * w, (-v.y * 0.5 + 0.5) * h, v.z]
  }

  root.initTerrainPathStage = async ({cfg, camMode = 'tracking', width = 540, height = 960} = {}) => {
    const T = THREE
    const WT = root.WitTerrain
    const WTP = root.WitTerrainPath
    const OC = root.OneSceneCamera
    if (!WT || !WTP || !OC) throw Error('WitTerrain, WitTerrainPath, and OneSceneCamera must be loaded before terrain_path_stage.js')

    await F3Wardrobe.ready
    const track = WTP.compilePathTrack(cfg)
    const bounds = computePathBounds(track.built, track.rows)
    const bodyStates = buildBodyStates(track)

    const canvas = document.createElement('canvas')
    const gl = canvas.getContext('webgl2', {antialias: true, preserveDrawingBuffer: true})
    if (!gl) throw Error('Terrain path stage requires WebGL2')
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
    scene.background = new T.Color('#1c2938')
    scene.fog = new T.Fog('#1c2938', 16, 40)
    const camera = new T.PerspectiveCamera(48, width / height, 0.05, 80)

    buildPathGeometry(T, scene, track.built, bounds)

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
      new T.CircleGeometry(0.21 * (cfg.heightM / 1.68), 24),
      new T.MeshBasicMaterial({color: '#081018', transparent: true, opacity: 0.30, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2})
    )
    shadow.rotation.x = -Math.PI / 2
    shadow.renderOrder = 2
    scene.add(shadow)

    function auditPathTrack(mode = camMode) {
      const tele = []
      for (let f = 0; f < track.end; f++) {
        const pose = cameraPoseFor(mode, track, f, bounds, bodyStates)
        tele.push(WTP.posePathFrame(track, f, pose.eye).telemetry)
      }
      return tele
    }

    function renderPathFrame(f, opts = {}) {
      const activeMode = opts.camMode || camMode
      const pose = cameraPoseFor(activeMode, track, f, bounds, bodyStates)
      const row = track.rows[f]
      const solved = WTP.posePathFrame(track, f, pose.eye)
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

      cleanCtx.clearRect(0, 0, width, height)
      cleanCtx.drawImage(canvas, 0, 0)
      if (opts.showHud !== false) {
        cleanCtx.save()
        cleanCtx.fillStyle = 'rgba(11, 24, 38, 0.84)'
        cleanCtx.fillRect(10, 10, width - 20, 44)
        cleanCtx.fillStyle = '#e7ad28'
        cleanCtx.font = 'bold 13px monospace'
        cleanCtx.fillText(`${cfg.id}  |  ${cfg.pair} (${cfg.heightM.toFixed(2)}m)  |  ${activeMode}`, 18, 28)
        cleanCtx.fillStyle = '#d4e4ee'
        cleanCtx.font = 'bold 10.5px monospace'
        cleanCtx.fillText(`F${String(f).padStart(3, '0')}/${track.end - 1} • seg#${tele.segIdx} ${tele.segmentType} • ${tele.surface} • yaw=${tele.yawDeg.toFixed(0)}° • slip=${tele.plantedSlipMm.toFixed(3)}mm`, 18, 45)
        cleanCtx.restore()
      }

      const out = {
        png: cleanCv.toDataURL('image/png').split(',')[1],
        telemetry: tele,
        camPose: pose,
      }

      if (opts.withDebug) {
        dbgCtx.drawImage(cleanCv, 0, 0)
        dbgCtx.save()
        // Yellow pelvis elevation polyline across full multi-segment path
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

        // Purple markers at segment seam transitions
        dbgCtx.fillStyle = '#d980ff'
        for (const sf of track.seamFrames) {
          const sr = track.rows[sf.frame]
          const sp = projectToPx(T, camera, [sr.root[0], sr.pelvisWorldY + track.metrics.hipLocalM, sr.root[2]], width, height)
          dbgCtx.beginPath(); dbgCtx.arc(sp[0], sp[1], 5, 0, Math.PI * 2); dbgCtx.fill()
        }

        const curHip = projectToPx(T, camera, [row.root[0], row.pelvisWorldY + track.metrics.hipLocalM, row.root[2]], width, height)
        dbgCtx.fillStyle = '#ffd54a'
        dbgCtx.beginPath(); dbgCtx.arc(curHip[0], curHip[1], 5.5, 0, Math.PI * 2); dbgCtx.fill()

        const pf = projectToPx(T, camera, tele.fixedWorld, width, height)
        dbgCtx.strokeStyle = '#2ef286'; dbgCtx.lineWidth = 2.5
        dbgCtx.beginPath()
        dbgCtx.moveTo(pf[0] - 11, pf[1]); dbgCtx.lineTo(pf[0] + 11, pf[1])
        dbgCtx.moveTo(pf[0], pf[1] - 11); dbgCtx.lineTo(pf[0], pf[1] + 11)
        dbgCtx.stroke()
        dbgCtx.fillStyle = '#2ef286'; dbgCtx.font = 'bold 11px monospace'
        dbgCtx.fillText(`PLANT err=${tele.footContactErrorMm.toFixed(2)}mm y=${tele.fixedWorld[1].toFixed(2)}m`, pf[0] + 12, pf[1] + 4)

        if (tele.swingWorld) {
          const sf = projectToPx(T, camera, tele.swingWorld, width, height)
          dbgCtx.fillStyle = '#4ad4ff'
          dbgCtx.beginPath(); dbgCtx.arc(sf[0], sf[1], 5.5, 0, Math.PI * 2); dbgCtx.fill()
          dbgCtx.fillText(`SWING clr=${((tele.swingClearanceM ?? 0) * 1000).toFixed(0)}mm`, sf[0] + 10, sf[1] - 4)
        }

        dbgCtx.fillStyle = 'rgba(8, 18, 28, 0.86)'
        dbgCtx.fillRect(10, height - 62, width - 20, 52)
        dbgCtx.fillStyle = '#ffd54a'; dbgCtx.font = 'bold 11px monospace'
        dbgCtx.fillText(`SEG#${tele.segIdx} ${tele.gait.toUpperCase()}  dY=${(tele.pelvisDeltaYM * 1000).toFixed(1)}mm/f  reach=${tele.legStretchRatio.toFixed(3)}  clamped=${tele.ikClamped}`, 18, height - 42)
        dbgCtx.fillStyle = tele.kneeReversed ? '#ff5f5f' : '#2ef286'
        dbgCtx.fillText(`KNEE dot=${tele.kneeForwardDot.toFixed(2)} rev=${tele.kneeReversed}  SKIRT=${tele.skirtCoverageOk}  CAM_EYE=[${pose.eye.map((v) => v.toFixed(1)).join(',')}]`, 18, height - 22)
        dbgCtx.restore()
        out.debugPng = dbgCv.toDataURL('image/png').split(',')[1]
      }
      return out
    }

    function extractEvents(actorName = cfg.actor || 'HERO') {
      return WTP.extractPathEvents(track, {
        actor: actorName,
        panFn: (fr, atM) => {
          const pose = cameraPoseFor(camMode, track, fr, bounds, bodyStates)
          OC.applyCamera(camera, pose)
          camera.updateMatrixWorld(true)
          const px = new T.Vector3(atM[0], atM[1] + 0.5, atM[2]).project(camera).x
          return +clamp(px * 0.35, -0.35, 0.35).toFixed(3)
        },
      })
    }

    root.renderPathFrame = renderPathFrame
    root.auditPathTrack = auditPathTrack
    root.extractPathEvents = extractEvents
    root.getPathTrackMeta = () => ({
      mode: track.mode,
      id: track.id,
      totalFrames: track.end,
      segmentCount: track.built.segments.length,
      seamFrames: track.seamFrames,
      holdWindows: track.holdWindows,
      bounds,
      profileId: track.metrics.profileId,
      heightM: track.metrics.heightM,
      hasSkirt: track.metrics.hasSkirt,
      endPt: track.built.endPt.map((v) => +v.toFixed(3)),
      endYaw: track.built.endYaw,
      leadFoot: track.cfg.leadFoot,
      firstFootSide: track.steps[0]?.side,
    })
    return root.getPathTrackMeta()
  }
})(typeof window !== 'undefined' ? window : globalThis)
