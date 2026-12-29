// P3-G S19-21 Continuous Camera Blocking Stage (WebGL2 Three.js, deterministic, backward-seek safe).
// Reuses read-only: buildBtsStage, F3BtsLayout, OneSceneCamera, F3Rig, F3Wardrobe, P9.
// Writes NO modifications to shared engines or Studio code.
(function (root) {
  const rad = Math.PI / 180
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x))
  const lerp = (a, b, t) => a + (b - a) * t
  const smooth = (t) => { const u = clamp(t); return u * u * (3 - 2 * u) }
  const ease = (f, a, b) => smooth((f - a) / Math.max(1e-6, b - a))
  const wrapDeg = (d) => (((d + 180) % 360) + 360) % 360 - 180

  // Exact contact schedule & tread centres from creative/p3g/motion/steps.cjs @ d705c87 + G03.csv
  const STEP_LAND = [1026, 1040, 1055, 1070, 1084, 1097, 1106, 1114, 1120, 1125, 1139, 1146, 1153, 1160]
  const STEP_CENTRES_Z = [8.24, 8.52, 8.80, 9.08, 9.36, 9.64, 9.92, 10.24, 10.58, 10.95, 11.23, 11.12, 10.75, 10.38]
  const STEP_CENTRES_X = [5.60, 5.60, 5.60, 5.60, 5.60, 5.60, 5.60, 5.60, 5.577, 5.460, 5.266, 4.925, 4.700, 4.700]
  const STEP_HIP_YAW = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -56.2, -123.5, -164.7, -180.0]
  const STEP_FLOOR = (i) => i < 0 ? -0.32 : (-0.48 - 0.16 * Math.min(i, 7))
  const STANCE_HALF_M = 0.072

  function stepAt(f) {
    let i = 0
    for (let k = 0; k < STEP_LAND.length; k++) {
      if (f >= STEP_LAND[k]) i = k
    }
    const nextT = STEP_LAND[i + 1] ?? 1167
    return {i, phase: (f - STEP_LAND[i]) / Math.max(1, nextT - STEP_LAND[i]), side: i % 2 ? 1 : -1}
  }

  function stepFootWorld(idx, footSide) {
    const cx = idx < 0 ? 5.60 : (idx < STEP_CENTRES_X.length ? STEP_CENTRES_X[idx] : 4.70)
    const cz = idx < 0 ? 7.96 : (idx < STEP_CENTRES_Z.length ? STEP_CENTRES_Z[idx] : 10.02)
    const yaw = (idx < 0 ? 0 : (idx < STEP_HIP_YAW.length ? STEP_HIP_YAW[idx] : -180)) * rad
    // Facing +Z (yaw=0): anatomical Left (footSide=+1) is +X, Right (-1) is -X
    return [
      cx + footSide * STANCE_HALF_M * Math.cos(yaw),
      STEP_FLOOR(idx),
      cz - footSide * STANCE_HALF_M * Math.sin(yaw),
    ]
  }

  function stairFeetWorld(f) {
    const st = stepAt(f)
    const {i, phase, side} = st
    const fixed = stepFootWorld(i, side)
    const prev = stepFootWorld(i - 1, -side)
    const next = stepFootWorld(i + 1, -side)
    // Ported directly from d705c87:steps.cjs into 3D world metres:
    // Early horizontal travel clears upper stair nosing while ankle is high;
    // lands C0-exact on next tread at phase=1.
    const u = clamp((phase - (i === 9 ? 0.42 : 0.025)) / (i === 9 ? 0.58 : 0.975))
    const travel = i < 7 ? smooth(u / 0.82) : smooth(u)
    const liftM = (i < 7 ? 0.062 : 0.068) * Math.sin(Math.PI * u) ** 2
    const swing = [
      lerp(prev[0], next[0], travel),
      prev[1] + (fixed[1] - prev[1]) * smooth((u - 0.38) / 0.32) +
        (next[1] - fixed[1]) * smooth((u - 0.68) / 0.32) + liftM,
      lerp(prev[2], next[2], travel),
    ]
    return {i, phase, side, u, fixed, swing}
  }

  // Exact 3D tread surface elevation at world (x, z) matching our blockout stair geometry
  function surfaceYAt(x, z, f) {
    if (f >= 1164) return 0.0
    if (z < 7.54) return 0.0
    if (z < 10.06) {
      const m = Math.max(0, Math.min(8, Math.floor((z - 7.54) / 0.28)))
      return -0.16 * (m + 1)
    }
    if (x >= 4.05) return -1.60
    const mLower = Math.max(0, Math.min(9, Math.floor((4.05 - x) / 0.28)))
    return -1.60 - 0.16 * (mLower + 1)
  }

  function bleedAlpha(img, W) {
    const d = img.data
    let top = W, bottom = -1
    for (let i = 3; i < d.length; i += 4) {
      if (!d[i]) continue
      const y = (i / 4 / W) | 0
      if (y < top) top = y
      if (y > bottom) bottom = y
      if (d[i] < 32) continue
      for (const j of [i - 4, i + 4, i - 4 * W, i + 4 * W]) {
        if (j >= 3 && j < d.length && d[j] === 0) {
          d[j - 3] = d[i - 3]; d[j - 2] = d[i - 2]; d[j - 1] = d[i - 1]
        }
      }
    }
    return {top, bottom: bottom >= 0 ? bottom : W - 1}
  }

  function sampleShotCamera(camCfg, f, fps) {
    const shot = camCfg.shots.find((s) => f >= s.codeRange[0] && f < s.codeRange[1]) || camCfg.shots[camCfg.shots.length - 1]
    const keys = shot.keys
    let a = keys[0], b = keys[keys.length - 1]
    if (f <= keys[0].frame) {
      a = b = keys[0]
    } else if (f >= keys[keys.length - 1].frame) {
      a = b = keys[keys.length - 1]
    } else {
      for (let i = 0; i < keys.length - 1; i++) {
        if (f >= keys[i].frame && f <= keys[i + 1].frame) {
          a = keys[i]; b = keys[i + 1]; break
        }
      }
    }
    const u = a.frame === b.frame ? 0 : smooth((f - a.frame) / (b.frame - a.frame))
    let pose = {
      eye: [lerp(a.eye[0], b.eye[0], u), lerp(a.eye[1], b.eye[1], u), lerp(a.eye[2], b.eye[2], u)],
      tgt: [lerp(a.target[0], b.target[0], u), lerp(a.target[1], b.target[1], u), lerp(a.target[2], b.target[2], u)],
      fov: lerp(a.fov, b.fov, u),
      rollDeg: lerp(a.rollDeg || 0, b.rollDeg || 0, u),
    }
    const focusDist = lerp(a.focusDist ?? 2.5, b.focusDist ?? 2.5, u)
    if (shot.camMode === 'handheld_pov' && (shot.handheldIntensity || 0) > 0 && root.OneSceneCamera) {
      pose = root.OneSceneCamera.handheldPOV(f, pose, {
        intensity: shot.handheldIntensity,
        stepHz: 1.9,
        breathHz: 0.42,
        dutchDeg: 0,
        fps,
      })
    }
    return {shot, pose, focusDist}
  }

  function makeCanvasSignTex(T, w, h, drawFn) {
    const cv = document.createElement('canvas')
    cv.width = w; cv.height = h
    const g = cv.getContext('2d')
    drawFn(g, w, h)
    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    tex.minFilter = T.LinearFilter
    tex.magFilter = T.LinearFilter
    tex.generateMipmaps = false
    tex.needsUpdate = true
    return tex
  }

  root.initP3GCameraStage = async ({camCfg, routeRows, touchRows = [], materialLibrary, asokSignB64, width = 540, height = 960, showHud = false}) => {
    const T = THREE
    const fps = camCfg.fps || 24
    const routeByFrame = new Map(routeRows.map((r) => [r.frame, r]))
    const touchByFrame = new Map((touchRows || []).map((r) => [r.frame, r]))
    const rotY = ([x0, y0, z0], yaw) => {
      const c = Math.cos(yaw), s = Math.sin(yaw)
      return [c * x0 + s * z0, y0, -s * x0 + c * z0]
    }
    const dist3 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])

    const canvas = document.createElement('canvas')
    const gl = canvas.getContext('webgl2', {antialias: true, preserveDrawingBuffer: true})
    if (!gl) throw Error('P3-G camera stage requires WebGL2')
    const renderer = new T.WebGLRenderer({canvas, context: gl})
    renderer.setSize(width, height, false)
    renderer.outputColorSpace = T.SRGBColorSpace
    renderer.toneMapping = T.NoToneMapping

    const output = document.createElement('canvas')
    output.width = width; output.height = height
    const ctx = output.getContext('2d', {alpha: false, willReadFrequently: true})

    // Two cleanly isolated Three.js scenes:
    //   1) btsWorld    -> S21 (F1164-1223) using existing P3-B buildBtsStage untouched
    //   2) stairsWorld -> S19-20 (F1032-1163) dedicated OneScene Asok stair blockout (6f07468, omitting column at Z=7.20)
    const btsWorld = new T.Scene()
    const stairsWorld = new T.Scene()
    const camera = new T.PerspectiveCamera(48, width / height, 0.05, 85)

    // Unlit sRGB material matching Stage 2.5D linearFog convention
    const ink = materialLibrary.ink || '#0B1C29'
    function linearFog(shader) {
      shader.fragmentShader = shader.fragmentShader.replace(
        '#include <fog_fragment>',
        T.ShaderChunk.fog_fragment.replace(
          /smoothstep\( fogNear, fogFar, vFogDepth \)/g,
          'clamp((vFogDepth-fogNear)/(fogFar-fogNear),0.0,1.0)'
        )
      )
    }
    function material(opts, lines = false) {
      const m = lines ? new T.LineBasicMaterial(opts) : new T.MeshBasicMaterial(opts)
      m.onBeforeCompile = linearFog
      return m
    }

    await F3Wardrobe.ready

    // =========================================================================
    // SCENE A: btsWorld — Verified P3-B BTS Train + Platform Set (S21 ONLY)
    // =========================================================================
    const btsAnimate = buildBtsStage({
      T, world: btsWorld, material,
      stage: {
        doors: camCfg.doors,
        visual: {extendSky: true, doorLight: true},
      },
      library: materialLibrary,
      art: null,
    })
    btsWorld.background = new T.Color('#273347')
    btsWorld.fog = new T.Fog('#283447', 16, 48)

    // Real E4 ASOK sign PNG (mounted cleanly inside backing frame, aspect-preserved)
    const asokImg = new Image()
    asokImg.src = 'data:image/png;base64,' + asokSignB64
    await asokImg.decode()
    const asokTex = makeCanvasSignTex(T, 1024, 248, (g, w, h) => {
      g.fillStyle = '#153447'; g.fillRect(0, 0, w, h)
      g.strokeStyle = '#e7f0f2'; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6)
      const dh = h - 18
      const dw = dh * (asokImg.width / asokImg.height)
      g.drawImage(asokImg, (w - dw) * 0.5, 9, dw, dh)
      g.fillStyle = '#84c341'; g.fillRect(16, h - 22, w - 32, 10)
    })
    const asokSignMesh = new T.Mesh(new T.PlaneGeometry(1.90, 0.46), material({map: asokTex, fog: false}))
    asokSignMesh.position.set(4.596, 2.67, 0.0)
    asokSignMesh.rotation.y = -Math.PI / 2
    asokSignMesh.name = 'sign_e4_asok_platform_decal'
    btsWorld.add(asokSignMesh)

    // Temporary PROXY_GRAPHIC E4 -> E5 overhead route strip (facing -X inside car)
    const routeTex = makeCanvasSignTex(T, 1024, 128, (g, w, h) => {
      g.fillStyle = '#f4f0e4'; g.fillRect(0, 0, w, h)
      g.fillStyle = '#142c3e'; g.fillRect(0, 0, w, 18)
      g.fillStyle = '#6db33f'; g.fillRect(28, h * 0.52, w - 56, 12)
      const nodes = [
        {x: 130, code: 'E3', th: 'นานา', active: false, hi: false},
        {x: 380, code: 'E4', th: 'อโศก', active: true, hi: false},
        {x: 660, code: 'E5', th: 'พร้อมพงษ์', active: false, hi: true},
        {x: 900, code: 'E6', th: 'ทองหล่อ', active: false, hi: false},
      ]
      for (const n of nodes) {
        g.beginPath()
        g.arc(n.x, h * 0.52 + 6, n.active ? 18 : 14, 0, Math.PI * 2)
        g.fillStyle = n.active ? '#e59b24' : (n.hi ? '#1b8a4b' : '#ffffff')
        g.fill()
        g.lineWidth = 4; g.strokeStyle = '#142c3e'; g.stroke()
        g.fillStyle = '#142c3e'
        g.font = `bold ${n.active || n.hi ? 26 : 20}px "Noto Sans Thai",sans-serif`
        g.textAlign = 'center'
        g.fillText(`${n.code} ${n.th}`, n.x, h - 14)
      }
      g.fillStyle = '#d93829'
      g.font = 'bold 28px "Noto Sans Thai",sans-serif'
      g.textAlign = 'center'
      g.fillText('E4 → E5  (ไปทางเคหะ)', 520, 44)
      g.strokeStyle = '#142c3e'; g.lineWidth = 4; g.strokeRect(2, 2, w - 4, h - 4)
    })
    const routeMesh = new T.Mesh(new T.PlaneGeometry(1.42, 0.175), material({map: routeTex, fog: false}))
    routeMesh.position.set(1.348, 2.18, 0.0)
    routeMesh.rotation.y = -Math.PI / 2
    routeMesh.name = 'sign_route_strip_e4_e5_proxy'
    btsWorld.add(routeMesh)

    // =========================================================================
    // SCENE B: stairsWorld — Dedicated OneScene Asok Stairs & Mid Landing (S19-20)
    //   Based on 6f07468:ASOK_BLOCKOUT_SPEC.json (explicitly OMITS column at x=4.65, z=7.20!)
    // =========================================================================
    stairsWorld.background = new T.Color('#273347')
    stairsWorld.fog = new T.Fog('#283447', 16, 48)

    const stairGrp = new T.Group()
    stairGrp.name = 'asok_stairs_onescene_proxy'
    const cubeGeo = new T.BoxGeometry()
    const edgeGeo = new T.EdgesGeometry(cubeGeo)
    const edgeMat = material({color: ink, transparent: true, opacity: 0.72}, true)
    const addBox = (w, h, d, x, y, z, color, outline = true, opts = {}) => {
      const mat = material({color, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1, ...opts})
      const m = new T.Mesh(cubeGeo, mat)
      m.scale.set(w, h, d)
      m.position.set(x, y, z)
      if (outline) m.add(new T.LineSegments(edgeGeo, edgeMat))
      stairGrp.add(m)
      return m
    }
    const addCylBetween = (p0, p1, radius, color) => {
      const v0 = new T.Vector3(...p0), v1 = new T.Vector3(...p1)
      const dir = v1.clone().sub(v0)
      const len = dir.length()
      const m = new T.Mesh(new T.CylinderGeometry(radius, radius, len, 10), material({color}))
      m.position.copy(v0.clone().add(v1).multiplyScalar(0.5))
      m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), dir.normalize())
      stairGrp.add(m)
      const lg = new T.BufferGeometry().setFromPoints([
        v0.clone().add(new T.Vector3(0, -radius - 0.002, 0)),
        v1.clone().add(new T.Vector3(0, -radius - 0.002, 0)),
      ])
      stairGrp.add(new T.Line(lg, edgeMat))
      return m
    }

    // Upper platform context behind/above stairs (z=[1.20..7.54], y=0.0)
    // Per 6f07468: column at z=7.20 is STRICTLY OMITTED so stair entry & x=4.70 return lane stay clear!
    addBox(4.80, 0.24, 6.34, 3.88, -0.12, 4.37, '#878f93')
    addBox(4.80, 0.14, 6.34, 3.88, 3.62, 4.37, '#344452')
    // Non-colliding platform column at (4.65, 1.80, 2.40) only (NO column at z=7.20!)
    addBox(0.42, 3.60, 0.42, 4.65, 1.80, 2.40, '#728088')
    // Platform PSD barrier silhouette on x=1.65 (pure background context when looking up stairs in S20)
    addBox(0.12, 1.45, 6.00, 1.65, 0.725, 4.20, '#5a6b75')
    addBox(0.06, 0.08, 6.00, 1.65, 1.42, 4.20, '#e7ad28', false)
    // Platform outer rail along x=6.25 up to stair entry
    for (const h of [0.35, 0.70, 1.08]) addCylBetween([6.25, h, 1.40], [6.25, h, 7.50], 0.024, '#9eabae')
    for (const pz of [2.40, 4.80, 7.20]) addCylBetween([6.25, 0.0, pz], [6.25, 1.08, pz], 0.024, '#7d8c94')
    // Platform fluorescent lights & tactile strips
    for (const pz of [2.40, 4.80, 6.60]) {
      addBox(0.26, 0.05, 1.08, 2.75, 3.38, pz, '#fff2cf', false)
      addBox(0.26, 0.05, 1.08, 5.45, 3.38, pz, '#fff2cf', false)
    }
    addBox(0.28, 0.006, 6.00, 2.00, 0.003, 4.40, '#e7ad28', false)
    addBox(0.28, 0.006, 5.80, 3.50, 0.003, 4.50, '#e7ad28', false)
    // Tactile warning strip at top nosing of upper stair
    addBox(1.80, 0.008, 0.22, 5.15, 0.004, 7.42, '#e7ad28', false)

    // Upper stairs: 9 stepped treads (m=0..8) from y=-0.16 to y=-1.44, landing is y=-1.60
    for (let m = 0; m < 9; m++) {
      const zc = 7.68 + 0.28 * m
      const topY = -0.16 * (m + 1)
      const treadCol = m % 2 === 0 ? '#8c9498' : '#7f888d'
      const hBlock = Math.max(0.18, topY - (-1.92))
      addBox(1.80, hBlock, 0.28, 5.15, topY - hBlock * 0.5, zc, treadCol)
      addBox(1.78, 0.014, 0.048, 5.15, topY + 0.007, zc + 0.114, '#e7ad28', false)
    }
    // Side concrete stringers/curbs flanking upper stairs (+X curb hidden in S20/static side view so shins/feet stay unobstructed)
    const staticSideCutaway = new T.Group()
    staticSideCutaway.name = 'static_diagnostic_near_rail_cutaway'
    const moveToStaticCut = (m) => { stairGrp.remove(m); staticSideCutaway.add(m) }
    const nearCurbMesh = addBox(0.10, 0.22, 2.66, 6.10, -0.78, 8.74, '#5a666f')
    addBox(0.10, 0.22, 2.66, 4.20, -0.78, 8.74, '#5a666f')

    // Mid landing concrete deck (x=[4.05..6.28], z=[10.06..12.20], y=-1.60)
    addBox(2.23, 0.34, 2.14, 5.165, -1.77, 11.13, '#7b858b')
    addBox(0.24, 0.006, 1.35, 5.55, -1.597, 10.75, '#d9b13b', false)
    addBox(0.24, 0.006, 1.35, 4.70, -1.597, 10.75, '#d9b13b', false)
    addBox(1.65, 0.006, 0.24, 4.88, -1.597, 11.42, '#d9b13b', false)
    // Low curb along landing outer edge + cutaway glass balustrade (hidden in S20 MS so feet/hips read unobstructed)
    moveToStaticCut(addBox(0.10, 0.10, 2.14, 6.23, -1.55, 11.13, '#4e5b64'))
    addBox(2.23, 0.10, 0.10, 5.165, -1.55, 12.15, '#4e5b64')
    const s20CutawayRail = new T.Group()
    s20CutawayRail.name = 'landing_outer_balustrade_cutaway_in_s20'
    const moveToCutaway = (m) => { stairGrp.remove(m); s20CutawayRail.add(m) }
    moveToCutaway(nearCurbMesh)
    moveToCutaway(addBox(0.018, 0.88, 2.08, 6.23, -1.06, 11.13, '#9ec4d0', false, {transparent: true, opacity: 0.13, depthWrite: false}))
    moveToCutaway(addBox(2.14, 0.88, 0.018, 5.165, -1.06, 12.15, '#9ec4d0', false, {transparent: true, opacity: 0.13, depthWrite: false}))
    for (const [p0, p1, r, col] of [
      [[6.23, -0.58, 10.06], [6.23, -0.58, 12.15], 0.028, '#cbd4d8'],
      [[6.23, -0.58, 12.15], [4.05, -0.58, 12.15], 0.028, '#cbd4d8'],
      [[6.23, -1.52, 10.10], [6.23, -0.58, 10.10], 0.020, '#87959d'],
      [[6.23, -1.52, 11.13], [6.23, -0.58, 11.13], 0.020, '#87959d'],
      [[6.23, -1.52, 12.15], [6.23, -0.58, 12.15], 0.020, '#87959d'],
    ]) {
      const m = addCylBetween(p0, p1, r, col)
      const prevLine = stairGrp.children[stairGrp.children.length - 1]
      stairGrp.remove(m)
      s20CutawayRail.add(m)
      if (prevLine && prevLine.isLine) { stairGrp.remove(prevLine); s20CutawayRail.add(prevLine) }
    }
    stairGrp.add(s20CutawayRail)

    // 3 Sloped Stainless Handrails on upper stairs (x=6.00 LEFT HERO RAIL, 5.15 center, 4.30 right)
    const railY = (z) => 0.92 - (z - 7.54) * (0.16 / 0.28)
    const addRailCyl = (p0, p1, r, col, intoStaticCut) => {
      const m = addCylBetween(p0, p1, r, col)
      if (intoStaticCut) {
        const prevLine = stairGrp.children[stairGrp.children.length - 1]
        stairGrp.remove(m)
        staticSideCutaway.add(m)
        if (prevLine && prevLine.isLine) { stairGrp.remove(prevLine); staticSideCutaway.add(prevLine) }
      }
    }
    for (const [rx, radSize, col] of [[6.00, 0.032, '#e8eef0'], [5.15, 0.028, '#d4dde0'], [4.30, 0.026, '#c6d1d5']]) {
      const cut = rx === 6.00
      addRailCyl([rx, railY(7.40), 7.40], [rx, railY(10.06), 10.06], radSize, col, cut)
      addRailCyl([rx, railY(10.06), 10.06], [rx, railY(10.06), 10.22], radSize, col, cut)
      for (const pz of [7.68, 8.52, 9.36, 9.92]) {
        const pyBot = surfaceYAt(rx, pz, 1050)
        addRailCyl([rx, pyBot, pz], [rx, railY(pz), pz], 0.019, '#88969e', cut)
      }
      if (rx === 6.00) {
        addRailCyl([rx, railY(8.35), 8.35], [rx, railY(9.20), 9.20], radSize + 0.004, '#f0d890', cut)
      }
    }
    stairGrp.add(staticSideCutaway)

    // Lower Street Stair Branch descending -X from landing (x=[1.25..4.05], z=[10.65..12.20], y=-1.60 -> -3.20)
    for (let m = 0; m < 10; m++) {
      const xc = 4.05 - 0.14 - 0.28 * m
      const topY = -1.60 - 0.16 * (m + 1)
      const hBlock = Math.max(0.18, topY - (-3.50))
      addBox(0.28, hBlock, 1.55, xc, topY - hBlock * 0.5, 11.425, m % 2 === 0 ? '#747e84' : '#687379')
      addBox(0.048, 0.014, 1.52, xc - 0.114, topY + 0.007, 11.425, '#d9a426', false)
    }
    for (const rz of [10.70, 12.15]) {
      addCylBetween([4.05, -1.60 + 0.90, rz], [1.25, -3.20 + 0.90, rz], 0.024, '#c0cbd0')
      for (const px of [3.95, 2.95, 1.95]) {
        const pyBot = -1.60 - ((4.05 - px) / 2.80) * 1.60
        addCylBetween([px, pyBot, rz], [px, pyBot + 0.90, rz], 0.018, '#7b8a92')
      }
    }
    // Dark Sukhumvit wet street plane below lower stair (y=-3.20) + stationary traffic tail-lights
    addBox(26.0, 0.14, 28.0, 3.0, -3.27, 10.0, '#1c2633', false)
    for (const [cx, cz] of [[0.6, 11.1], [0.6, 11.8], [-1.4, 11.2], [-1.4, 11.9], [-0.3, 12.9]]) {
      addBox(0.55, 0.28, 0.92, cx, -3.02, cz, '#28323e', false)
      addBox(0.10, 0.08, 0.12, cx + 0.24, -2.96, cz - 0.28, '#e8483c', false)
      addBox(0.10, 0.08, 0.12, cx + 0.24, -2.96, cz + 0.28, '#e8483c', false)
    }

    // Low concrete parapet along -X edge of upper stair ONLY (ends cleanly at z=10.02 so S19 sees fallen_victim clearly!)
    addBox(0.12, 0.55, 2.60, 4.14, -0.92, 8.70, '#445462')
    // Overhead stair canopy & warm fluorescent strips
    addBox(3.40, 0.12, 5.40, 5.10, 3.35, 10.00, '#2a3743', true)
    for (const pz of [8.20, 9.80, 11.30]) {
      addBox(1.40, 0.06, 0.22, 5.15, 3.22 - (pz - 7.50) * 0.20, pz, '#fff2cf', false)
    }
    // Steel landing canopy posts at back-left corner only (never at z=7.20!)
    addCylBetween([4.06, -1.60, 10.12], [4.06, 2.75, 10.12], 0.07, '#4c5c68')
    addCylBetween([4.06, -1.60, 12.14], [4.06, 2.75, 12.14], 0.07, '#4c5c68')

    // 360-degree dusk city skyline backdrop around stairsWorld (zero empty void in S19 & S20)
    addBox(0.20, 16.0, 46.0, -7.5, 2.0, 8.0, '#2f384e', false)
    addBox(30.0, 16.0, 0.20, 5.0, 2.0, 22.0, '#2c3549', false)
    addBox(30.0, 16.0, 0.20, 5.0, 2.0, -7.0, '#323c54', false)
    addBox(0.20, 16.0, 46.0, 16.5, 2.0, 8.0, '#363d52', false)
    // Simple evening high-rise silhouettes + warm window bands behind lower stairs & platform
    for (const [bx, bz, bw, bh, bd] of [
      [-4.2, 11.5, 2.4, 9.0, 3.2], [-4.5, 15.8, 2.8, 11.2, 3.4],
      [-3.8, 6.5, 2.6, 8.4, 3.0], [1.5, -3.5, 3.6, 10.5, 2.4],
      [6.2, -3.8, 4.0, 11.5, 2.4], [10.5, 14.0, 3.0, 10.0, 4.0],
    ]) {
      addBox(bw, bh, bd, bx, -3.2 + bh * 0.5, bz, '#3c4560', false)
      addBox(bw + 0.05, 0.14, bd * 0.72, bx, 0.4, bz, '#e6cf98', false)
      addBox(bw + 0.05, 0.14, bd * 0.55, bx, 1.8, bz, '#d8be85', false)
    }

    // Temporary PROXY_GRAPHIC signage (no unverified Exit numbers!)
    const khehaTex = makeCanvasSignTex(T, 1024, 274, (g, w, h) => {
      g.fillStyle = '#0f2334'; g.fillRect(0, 0, w, h)
      g.fillStyle = '#84c341'; g.fillRect(0, h - 24, w, 24)
      g.strokeStyle = '#edf4f6'; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6)
      g.fillStyle = '#84c341'
      g.beginPath(); g.roundRect(28, 34, 150, h - 88, 18); g.fill()
      g.fillStyle = '#0f2334'; g.font = 'bold 116px sans-serif'; g.textAlign = 'center'
      g.fillText('↑', 103, h * 0.60)
      g.fillStyle = '#f8f6ef'; g.textAlign = 'left'
      g.font = 'bold 68px "Noto Sans Thai",sans-serif'
      g.fillText('ไปทางเคหะ', 216, 118)
      g.fillStyle = '#9dd866'
      g.font = 'bold 42px "Noto Sans Thai",sans-serif'
      g.fillText('กลับชานชาลา · To Kheha', 218, 192)
    })
    const khehaSign = new T.Mesh(new T.BoxGeometry(1.42, 0.38, 0.05), [
      material({color: '#1b2c3b'}), material({color: '#1b2c3b'}),
      material({color: '#1b2c3b'}), material({color: '#1b2c3b'}),
      material({map: khehaTex, fog: false}), material({color: '#1b2c3b'}),
    ])
    khehaSign.position.set(4.70, 0.65, 10.35)
    khehaSign.name = 'sign_return_to_kheha_landing_proxy'
    stairGrp.add(khehaSign)
    addCylBetween([4.25, 0.84, 10.35], [4.25, 2.75, 10.35], 0.016, '#8d9ca6')
    addCylBetween([5.15, 0.84, 10.35], [5.15, 2.75, 10.35], 0.016, '#8d9ca6')

    const exitTex = makeCanvasSignTex(T, 896, 260, (g, w, h) => {
      g.fillStyle = '#193245'; g.fillRect(0, 0, w, h)
      g.fillStyle = '#f2b643'; g.fillRect(0, h - 22, w, 22)
      g.strokeStyle = '#edf4f6'; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6)
      g.fillStyle = '#f2b643'
      g.beginPath(); g.roundRect(24, 32, 136, h - 84, 16); g.fill()
      g.fillStyle = '#193245'; g.font = 'bold 96px sans-serif'; g.textAlign = 'center'
      g.fillText('←', 92, h * 0.59)
      g.fillStyle = '#f8f6ef'; g.textAlign = 'left'
      g.font = 'bold 62px "Noto Sans Thai",sans-serif'
      g.fillText('ทางลงถนน', 194, 112)
      g.fillStyle = '#ffd978'; g.font = 'bold 38px sans-serif'
      g.fillText('Street Exit', 196, 182)
    })
    const exitSign = new T.Mesh(new T.BoxGeometry(1.10, 0.32, 0.05), [
      material({color: '#1b2c3b'}), material({color: '#1b2c3b'}),
      material({color: '#1b2c3b'}), material({color: '#1b2c3b'}),
      material({map: exitTex, fog: false}), material({color: '#1b2c3b'}),
    ])
    exitSign.position.set(4.08, 0.55, 11.42)
    exitSign.rotation.y = Math.PI / 2
    exitSign.name = 'sign_exit_street_landing_proxy'
    stairGrp.add(exitSign)

    // Subtle deterministic rain streaks around exterior stairs (S19-20)
    const rainCount = 120
    const rainPos = new Float32Array(rainCount * 6)
    const rainGeo = new T.BufferGeometry()
    rainGeo.setAttribute('position', new T.BufferAttribute(rainPos, 3))
    const rainMat = new T.LineBasicMaterial({color: '#c8e4ff', transparent: true, opacity: 0.42, depthWrite: false})
    const rainLines = new T.LineSegments(rainGeo, rainMat)
    rainLines.frustumCulled = false
    stairGrp.add(rainLines)
    const rainSeeds = Array.from({length: rainCount}, (_, i) => ({
      x: 1.5 + ((i * 73) % 100) / 100 * 6.0,
      z: 7.2 + ((i * 41) % 100) / 100 * 6.4,
      y0: ((i * 29) % 100) / 100 * 6.2 - 2.6,
      spd: 7.5 + (i % 5) * 0.9,
    }))
    function updateRain(f) {
      const t = f / fps
      for (let i = 0; i < rainCount; i++) {
        const s = rainSeeds[i]
        const span = 6.2
        const y = 3.6 - (((t * s.spd + (3.6 - s.y0)) % span) + span) % span
        const idx = i * 6
        rainPos[idx] = s.x; rainPos[idx + 1] = y; rainPos[idx + 2] = s.z
        rainPos[idx + 3] = s.x - 0.06; rainPos[idx + 4] = y - 0.34; rainPos[idx + 5] = s.z + 0.08
      }
      rainGeo.attributes.position.needsUpdate = true
    }

    stairsWorld.add(stairGrp)

    // 3. TRUE P9 F3 Smart Standee Binder (alphaTest 0.42, depthWrite true, customDepthMaterial)
    function makeP9Standee(targetWorld, name, pair, heightM, shR = 0.22, shOp = 0.28, opts = {}) {
      const W = 512, X = 256, Y = opts.originY ?? 455, density = 1.325
      const src = document.createElement('canvas')
      src.width = src.height = W
      const g = src.getContext('2d', {alpha: true, willReadFrequently: true})
      const tex = new T.CanvasTexture(src)
      tex.colorSpace = T.SRGBColorSpace
      tex.generateMipmaps = false
      tex.minFilter = T.LinearFilter
      tex.premultiplyAlpha = false
      const mat = new T.MeshBasicMaterial({
        map: tex, transparent: true, alphaTest: 0.42, depthTest: true, depthWrite: true,
      })
      const mesh = new T.Mesh(new T.PlaneGeometry(1, 1), mat)
      mesh.name = name
      mesh.renderOrder = 3
      mesh.userData.role = 'character_standee'
      mesh.customDepthMaterial = new T.MeshDepthMaterial({
        depthPacking: T.RGBADepthPacking, map: tex, alphaTest: 0.42,
      })
      targetWorld.add(mesh)

      const sh = new T.Mesh(
        new T.CircleGeometry(shR, 20),
        new T.MeshBasicMaterial({color: '#081018', transparent: true, opacity: shOp, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2})
      )
      sh.rotation.x = -Math.PI / 2
      sh.renderOrder = 2
      targetWorld.add(sh)

      // Calibrate scale once from canonical idle pose
      g.setTransform(density, 0, 0, density, X, Y)
      const refPose = P9.pose({pair, angle: 0, motion: 'idle', turn: 0}, 0, 0)
      if (pair === 'W05/T05') refPose.drawSkirt = drawW05Skirt
      P9.drawPart(g, {pair, angle: 0, motion: 'idle', turn: 0}, refPose, null)
      const refBounds = bleedAlpha(g.getImageData(0, 0, W, W), W)
      const refH = Math.max(1, refBounds.bottom - refBounds.top + 1)
      const meshScale = (heightM / refH) * W
      const mPerP9 = density * (heightM / refH)
      const fixedOriginNorm = (Y + 0.5) / W
      mesh.scale.setScalar(meshScale)

      function renderPose(drawFn, pos, groundY, camEye, renderOpts = null) {
        mesh.visible = true; sh.visible = true
        g.setTransform(1, 0, 0, 1, 0, 0)
        g.clearRect(0, 0, W, W)
        g.setTransform(density, 0, 0, density, X, Y)
        g.lineJoin = g.lineCap = 'round'
        drawFn(g)
        const img = g.getImageData(0, 0, W, W)
        const bounds = bleedAlpha(img, W)
        tex.image = img
        tex.needsUpdate = true

        mesh.position.set(pos[0], groundY, pos[2])
        mesh.rotation.y = Math.atan2(camEye[0] - pos[0], camEye[2] - pos[2])
        const vtx = mesh.geometry.attributes.position
        const yAnchorNorm = (renderOpts && renderOpts.fixedOrigin) ? fixedOriginNorm : ((bounds.bottom + 1) / W)
        for (let i = 0; i < 4; i++) vtx.setY(i, yAnchorNorm - (i >= 2 ? 1 : 0))
        vtx.needsUpdate = true
        mesh.geometry.computeBoundingSphere()
        if (renderOpts && renderOpts.shadowPos) {
          sh.position.set(renderOpts.shadowPos[0], renderOpts.shadowPos[1] + 0.008, renderOpts.shadowPos[2])
        } else {
          sh.position.set(pos[0], groundY + 0.008, pos[2])
        }
      }
      return {
        mesh, sh, mPerP9,
        hide() { mesh.visible = false; sh.visible = false },
        renderPose,
      }
    }

    // Ray-plane projection of a true 3D world foot sole onto the camera-facing standee plane
    function projectWorldFootToP9(worldPt, rootPt, camEye, mPerP9) {
      const rotY = Math.atan2(camEye[0] - rootPt[0], camEye[2] - rootPt[2])
      const nx = Math.sin(rotY), nz = Math.cos(rotY)
      const rx = Math.cos(rotY), rz = -Math.sin(rotY)
      const num = (rootPt[0] - camEye[0]) * nx + (rootPt[2] - camEye[2]) * nz
      const den = (worldPt[0] - camEye[0]) * nx + (worldPt[2] - camEye[2]) * nz
      const safeDen = Math.abs(den) < 1e-4 ? (den < 0 ? -1e-4 : 1e-4) : den
      const t = clamp(num / safeDen, 0.72, 1.32)
      const qx = camEye[0] + t * (worldPt[0] - camEye[0])
      const qy = camEye[1] + t * (worldPt[1] - camEye[1])
      const qz = camEye[2] + t * (worldPt[2] - camEye[2])
      const localX = (qx - rootPt[0]) * rx + (qz - rootPt[2]) * rz
      const localY = qy - rootPt[1]
      return [localX / mPerP9, -localY / mPerP9, t]
    }

    // Projected 2-bone analytic leg IK matching d705c87:steps.cjs (exact P9 shoe sole offset & perspective-scaled reach)
    function solveStairLegIK(leg, targetP9, legYaw, limbWidth) {
      const side = Math.sin(legYaw)
      const bias = Math.sign(side) * limbWidth * (6 * Math.abs(side) + 1.2 * leg.s + 1.5 * (1 + 0.85 * Math.abs(side)))
      const soleOffsetP9 = 10.725 * limbWidth
      const perspScale = clamp(targetP9[2] ?? 1.0, 0.90, 1.18)
      const x = targetP9[0] - bias
      const y = targetP9[1] - soleOffsetP9
      const dx = x - leg.h[0], dy = y - leg.h[1]
      const rawD = Math.hypot(dx, dy) || 1e-4
      const L = 61 * perspScale
      const maxReach = 2 * L - 0.5
      const d = Math.min(rawD, maxReach)
      const fx = leg.h[0] + (dx / rawD) * d
      const fy = leg.h[1] + (dy / rawD) * d
      const bend = Math.sqrt(Math.max(0, L * L - d * d / 4)) * side
      leg.knee[0] = leg.h[0] + (fx - leg.h[0]) * 0.5 + bend * (fy - leg.h[1]) / d
      leg.knee[1] = leg.h[1] + (fy - leg.h[1]) * 0.5 - bend * (fx - leg.h[0]) / d
      leg.foot[0] = fx
      leg.foot[1] = fy
      leg.heel = [fx - 8, fy + soleOffsetP9]
      leg.toe = [fx + 8, fy + soleOffsetP9]
      return {d: rawD, clamped: rawD > maxReach, ankleX: fx, ankleY: fy, soleP9Y: fy + soleOffsetP9}
    }

    // Exact W05 pleated skirt expansion from d705c87:creative/p3g/motion/polish.cjs
    function drawW05Skirt(g, p) {
      const [x, y] = p.hip
      const edges = p.legs.map((l) => lerp(l.h[0], l.knee[0], 0.62))
      const left = Math.min(x - 21, ...edges.map((v) => v - 13))
      const right = Math.max(x + 21, ...edges.map((v) => v + 13))
      const hem = y + 39
      const path = new Path2D(`M${x - 19} ${y - 10} L${x + 19} ${y - 10} L${right} ${hem} Q${x} ${hem + 6} ${left} ${hem} Z`)
      g.fillStyle = '#f8e0b1'; g.strokeStyle = '#151421'; g.lineWidth = 1.45; g.fill(path); g.stroke(path)
      g.save()
      g.clip(path)
      for (let i = 1; i < 6; i++) {
        const b = lerp(left, right, i / 6)
        g.fillStyle = i % 2 ? '#100e2538' : '#100e251f'
        g.fill(new Path2D(`M${x + (i - 3) * 5} ${y} L${b} ${hem + 4} h-5 Z`))
      }
      g.restore()
    }

    // Exact S21 boarding contact schedule from d705c87:creative/p3g/motion/polish.cjs
    const BOARD_CONTACTS = [
      [1164, -1], [1176, 1], [1190, -1], [1200, 1], [1208, -1], [1216, 1], [1222, -1],
    ]
    const pulse = (f, a, b) => Math.sin(Math.PI * clamp((f - a) / Math.max(1e-6, b - a))) ** 2
    function boardStepAt(f) {
      let i = 0
      for (let k = 0; k < BOARD_CONTACTS.length; k++) if (f >= BOARD_CONTACTS[k][0]) i = k
      const [start, side] = BOARD_CONTACTS[i]
      const end = BOARD_CONTACTS[i + 1]?.[0] ?? 1224
      const phase = BOARD_CONTACTS[i + 1] ? (f - start) / Math.max(1, end - start) : 0
      return {i, side, phase}
    }

    // Use originY=425 on g03Stairs so downward stair-step leg reach never clips the bottom of the 512px standee canvas
    const g03Stairs = makeP9Standee(stairsWorld, 'G03_W05_T05_stairs', 'W05/T05', 1.68, 0.21, 0.18, {originY: 425})
    const g03Bts = makeP9Standee(btsWorld, 'G03_W05_T05_bts', 'W05/T05', 1.68, 0.21, 0.18)
    const victim = makeP9Standee(stairsWorld, 'fallen_victim_02_02A', '02/02A', 1.74, 0.24, 0.20)
    const blocker = makeP9Standee(stairsWorld, 'crowd_blocker_03_03A', '03/03A', 1.74, 0.21, 0.20)
    const bumper = makeP9Standee(stairsWorld, 'crowd_bumper_01_01A', '01/01A', 1.70, 0.20, 0.20)

    function quantize45(deg) {
      const a = ((Math.round(deg / 45) * 45) % 360 + 360) % 360
      return a
    }

    function doorOpenAt(f) {
      return Math.min(...F3BtsLayout.panels(camCfg.doors, f).map((d) => d.open))
    }

    function evalFrameData(f, overrideCam = null) {
      const row = routeByFrame.get(f)
      if (!row) throw Error('Missing G03 route row for F' + f)
      const sampled = sampleShotCamera(camCfg, f, fps)
      const shot = sampled.shot
      const pose = overrideCam ? {
        eye: overrideCam.eye,
        tgt: overrideCam.target || overrideCam.tgt,
        fov: overrideCam.fov ?? 54,
        rollDeg: overrideCam.rollDeg ?? 0,
      } : sampled.pose
      const focusDist = overrideCam ? (overrideCam.focusDist ?? 5.5) : sampled.focusDist
      const isCar = f >= 1164
      s20CutawayRail.visible = overrideCam ? !(overrideCam.hideNearRail ?? true) : (f < 1104)
      staticSideCutaway.visible = overrideCam ? !(overrideCam.hideNearRail ?? true) : true

      if (isCar) btsAnimate(f)
      else updateRain(f)

      camera.fov = pose.fov
      camera.position.set(pose.eye[0], pose.eye[1], pose.eye[2])
      camera.lookAt(pose.tgt[0], pose.tgt[1], pose.tgt[2])
      if (pose.rollDeg) camera.rotateZ(pose.rollDeg * rad)
      camera.updateProjectionMatrix()
      camera.updateMatrixWorld(true)

      // Decoupled continuous stair kinematics for S19-20 (F1032-1163); S21 (F1164-1223) preserved untouched
      const stInfo = stairFeetWorld(f)
      const bdInfo = isCar ? boardStepAt(f) : null

      // Compute camera-independent continuous pelvis/root world position for S19-20 (NO STEP_FLOOR snapping!)
      const settle = pulse((isCar ? bdInfo : stInfo).phase, 0, 0.55)
      const weight = pulse((isCar ? bdInfo : stInfo).phase, 0, 1.0)
      const brake = !isCar ? smooth((f - 1119) / 8) * (1 - smooth((f - 1128) / 10)) : 0
      const recover = !isCar ? smooth((f - 1154) / 7) : 0
      const travel = (!isCar && stInfo.i === 9) ? 0 : 1

      let rootX = row.x, rootZ = row.z
      let pelvisWorldY = isCar ? 0.0 : row.y
      let ikMeta = {plantedD: 0, swingD: 0, clamped: false, extraDropM: 0}
      if (!isCar) {
        // Gentle C1-continuous lateral/fore-aft weight transfer toward planted foot (0 at phase 0 & 1)
        rootX = row.x + (stInfo.fixed[0] - row.x) * weight * 0.16 * travel
        rootZ = row.z + (stInfo.fixed[2] - row.z) * weight * 0.16 * travel - 0.026 * brake
        // Continuous pelvis lowering matching d705c87:polish.cjs balance() (natural stair knee flexion)
        const baseDropM = (7.0 + travel * (2.0 * settle - 1.6 * weight) + 4.0 * brake + 4.0 * recover) / 90.0
        pelvisWorldY = row.y - baseDropM

        // Camera-independent true 3D soft-max leg-reach fit (matching d705c87:render.cjs):
        // guarantees identical smooth pelvis trajectory from every camera angle!
        const hipLocalM = 123.5 * g03Stairs.mPerP9 // ~0.835m from standee origin to hip joint
        const soleOffM = 13.9 * g03Stairs.mPerP9   // ~0.094m from ankle joint to painted shoe sole
        const maxLegM = 120.0 * g03Stairs.mPerP9   // ~0.811m comfortable 2-bone hip-to-ankle reach
        const hipWorldY = pelvisWorldY + hipLocalM
        const lim3d = [stInfo.fixed, stInfo.swing].map((pt) => {
          const horiz = Math.hypot(pt[0] - rootX, pt[2] - rootZ)
          const vertAnkle = hipWorldY - (pt[1] + soleOffM)
          const maxVert = Math.sqrt(Math.max(0.04, maxLegM * maxLegM - horiz * horiz))
          return (vertAnkle - maxVert) / g03Stairs.mPerP9
        })
        const extraDropP9 = Math.log(1 + Math.exp(lim3d[0]) + Math.exp(lim3d[1]))
        const extraDropM = extraDropP9 * g03Stairs.mPerP9
        pelvisWorldY -= extraDropM
        ikMeta.extraDropM = extraDropM
      }

      const camBearing = Math.atan2(pose.eye[0] - rootX, pose.eye[2] - rootZ) / rad
      const relShoulder = wrapDeg(row.shoulderYaw - camBearing)
      const relHip = wrapDeg(row.hipYaw - camBearing)
      const relGaze = wrapDeg(row.gazeYaw - camBearing)

      const groundY = isCar ? 0.0 : pelvisWorldY
      const touchRow = touchByFrame.get(f)
      const touchWeight = (!isCar && touchRow && touchRow.weight > 0) ? touchRow.weight : 0
      const touchContact = Boolean(!isCar && touchRow && touchRow.contact)

      const activeG03 = isCar ? g03Bts : g03Stairs
      activeG03.renderPose((g) => {
        const a = {pair: 'W05/T05', angle: relShoulder, motion: 'idle', turn: 0}
        const p = P9.pose(a, 0, 0)
        const legsPose = P9.pose({pair: 'W05/T05', angle: relHip, motion: 'idle', turn: 0}, 0, 0)
        p.legs = legsPose.legs
        p.hip = legsPose.hip
        p.head = relGaze * rad
        p.front = Math.cos(p.yaw) >= 0
        p.drawSkirt = drawW05Skirt

        // d705c87:polish.cjs upper-body & gait polish (lean, arm swing, S20 touch, skirt coverage)
        const footInfo = isCar ? bdInfo : stInfo
        const stride = Math.cos(Math.PI * (footInfo.i + footInfo.phase))
        const leftArm = p.arms.find((arm) => arm.s === 1)
        const leftA = leftArm ? dist3(leftArm.sh, leftArm.elbow) : 0
        const leftB = leftArm ? dist3(leftArm.elbow, leftArm.hand) : 0

        if (!isCar) {
          // Upper-body forward stair lean (pelvis world elevation is already decoupled & smooth via mesh.position.y!)
          const leanAmt = (-4 + 4 * smooth((f - 1118) / 10) + 3 * smooth((f - 1135) / 13))
          const leanScreenX = leanAmt * (-Math.sin(p.yaw))

          p.neck[0] += leanScreenX
          p.face[0] += leanScreenX * 1.24

          const amp = 1 - pulse(f, 1114, 1141)
          const turn = pulse(f, 1128, 1150)
          for (const arm of p.arms) {
            const wSwing = arm.s === 1 ? (1 - touchWeight) : 1
            const arc = arm.s * stride * amp * wSwing
            for (const j of [arm.sh, arm.elbow, arm.hand]) {
              j[0] += leanScreenX
            }
            arm.hand[0] += (14 * arc + turn * arm.s * 6 * wSwing)
            arm.elbow[0] += (7 * arc + turn * arm.s * 4 * wSwing)
            arm.hand[1] -= (4 * arc * arc + turn * 6 * wSwing)
          }

          // S20 V4 left-arm touch additive blend from d705c87:touch.json (left arm ONLY, weight=0 outside F1118-1135)
          if (touchWeight > 0 && leftArm) {
            const target0 = [-0.165 + 0.034, -1.240 + 0.032, 0.020].map((v) => v / 0.00676)
            const target = rotY(target0, p.yaw)
            target[0] += leanScreenX
            const arcFwd = rotY([0, 0, 17 * Math.sin(Math.PI * touchWeight)], p.yaw)
            const hand = leftArm.hand.map((v, i) => v + (target[i] - v) * touchWeight + arcFwd[i])
            const rawD = dist3(hand, leftArm.sh)
            const d = clamp(rawD, Math.abs(leftA - leftB) + 1e-3, leftA + leftB - 1e-3)
            const axis = hand.map((v, i) => (v - leftArm.sh[i]) / Math.max(1e-6, rawD))
            const along = (d * d + leftA * leftA - leftB * leftB) / (2 * d)
            const bendHint = rotY([0, 0.55, 0.85], p.yaw)
            const bDotA = bendHint[0] * axis[0] + bendHint[1] * axis[1] + bendHint[2] * axis[2]
            const bend = bendHint.map((v, i) => v - axis[i] * bDotA)
            const bLen = Math.hypot(bend[0], bend[1], bend[2]) || 1
            const scale = Math.sqrt(Math.max(0, leftA * leftA - along * along)) / bLen
            leftArm.elbow = leftArm.sh.map((v, i) => v + along * axis[i] + scale * bend[i])
            leftArm.hand = hand
          }

          // Exact 3D world-locked planted foot & over-nosing swing foot solved via 2-bone analytic leg IK
          const w = p.m.profileSpec.limbWidth
          for (const leg of p.legs) {
            const isPlanted = leg.s === stInfo.side
            const targetWorld = isPlanted ? stInfo.fixed : stInfo.swing
            const targetP9 = projectWorldFootToP9(targetWorld, [rootX, pelvisWorldY, rootZ], pose.eye, g03Stairs.mPerP9)
            const res = solveStairLegIK(leg, targetP9, legsPose.yaw, w)
            if (isPlanted) ikMeta.plantedD = res.d
            else ikMeta.swingD = res.d
            if (res.clamped) ikMeta.clamped = true
          }
        } else {
          // S21 BTS boarding stride & short pivot steps (d705c87:polish.cjs — untouched!)
          const bShiftX = bdInfo.side * 3.4 * weight * (1 - smooth((f - 1200) / 15))
          const bDropY = 2.0 * settle - 1.6 * weight
          const amp = 1 - smooth((f - 1198) / 12)
          const turn = pulse(f, 1200, 1222)

          p.hip[0] += bShiftX; p.hip[1] += bDropY
          p.neck[0] += bShiftX; p.neck[1] += bDropY
          p.face[0] += bShiftX; p.face[1] += bDropY

          for (const arm of p.arms) {
            const arc = arm.s * stride * amp
            for (const j of [arm.sh, arm.elbow, arm.hand]) { j[0] += bShiftX; j[1] += bDropY }
            arm.hand[0] += 3 * arc + turn * arm.s * 6
            arm.elbow[0] += 2 * arc + turn * arm.s * 4
            arm.hand[1] -= 4 * arc * arc + turn * 6 + 7 * Math.max(0, arc)
          }

          const liftAmp = bdInfo.i === 1 ? 16 : (bdInfo.i >= 3 ? 5 : 10)
          const lift = liftAmp * pulse(bdInfo.phase, 0.06, 0.95)
          const fwdScreenX = -Math.sin(legsPose.yaw)
          for (const leg of p.legs) {
            leg.h[0] += bShiftX; leg.h[1] += bDropY
            const isPlanted = leg.s === bdInfo.side
            if (isPlanted) {
              leg.knee[0] += bShiftX * 0.5 + fwdScreenX * 2.5 * settle
              leg.knee[1] += bDropY * 0.6
            } else {
              leg.foot[1] -= lift
              leg.knee[1] -= lift * 0.72
              leg.knee[0] += bShiftX * 0.3 + leg.s * 3.5 * (lift / 16) + fwdScreenX * 4.0 * (lift / 16)
            }
          }
        }
        P9.drawPart(g, a, p, null)
      }, [rootX, groundY, rootZ], groundY, pose.eye, isCar ? null : {fixedOrigin: true, shadowPos: stInfo.fixed})

      if (!isCar) {
        // Fallen victim on lower street stairs (x=3.35, y=-2.24, z=11.42)
        victim.renderPose((g) => {
          const vb = Math.atan2(pose.eye[0] - 3.35, pose.eye[2] - 11.42) / rad
          const va = {pair: '02/02A', angle: quantize45(90 - vb), motion: 'fall', turn: 0}
          const fu = ease(f, 1074, 1100)
          P9.drawPart(g, va, P9.pose(va, fu, fu), null)
        }, [3.35, -2.24, 11.42], -2.24, pose.eye)

        // Blocker firmly seated ON landing concrete edge (x=4.18 >= 4.05) spreading arms (F1084-1104), relaxing after G03 turns back (F1142-1158)
        blocker.renderPose((g) => {
          const bb = Math.atan2(pose.eye[0] - 4.18, pose.eye[2] - 11.46) / rad
          const ba = {pair: '03/03A', angle: quantize45(65 - bb), motion: 'idle', turn: 0}
          const bp = P9.pose(ba, 0, 0)
          const v = ease(f, 1084, 1104) * (1 - ease(f, 1142, 1158))
          const outSign = Math.cos(bp.yaw) > 0.05 ? 1 : -1
          for (const arm of bp.arms) {
            arm.hand[0] += outSign * arm.s * 48 * v
            arm.hand[1] -= 52 * v
            arm.elbow[0] += outSign * arm.s * 22 * v
            arm.elbow[1] -= 22 * v
          }
          P9.drawPart(g, ba, bp, null)
        }, [4.18, -1.60, 11.46], -1.60, pose.eye)

        // Brief commuter passing up right lane (x=4.70) during S19 to motivate the F1084 bump without occluding hero!
        if (f >= 1060 && f <= 1094) {
          const bu = (f - 1060) / 34
          const bz = lerp(9.95, 7.75, bu)
          const by = surfaceYAt(4.70, bz, f)
          bumper.renderPose((g) => {
            const cmb = Math.atan2(pose.eye[0] - 4.70, pose.eye[2] - bz) / rad
            const ca = {pair: '01/01A', angle: quantize45(180 - cmb), motion: 'walk', turn: 0}
            P9.drawPart(g, ca, P9.pose(ca, bu * 2.2, bu * 2.2), null)
          }, [4.70, by, bz], by, pose.eye)
        } else {
          bumper.hide()
        }
      }

      renderer.render(isCar ? btsWorld : stairsWorld, camera)
      ctx.drawImage(canvas, 0, 0)

      if (showHud || (overrideCam && overrideCam.hudLabel)) {
        ctx.save()
        ctx.fillStyle = 'rgba(11, 28, 41, 0.78)'
        ctx.fillRect(10, 10, overrideCam && overrideCam.hudLabel ? 305 : 195, 32)
        ctx.fillStyle = '#edf4f6'
        ctx.font = 'bold 15px sans-serif'
        const lbl = (overrideCam && overrideCam.hudLabel)
          ? `${overrideCam.hudLabel}  F${f}  (${row.support} st#${stInfo.i})`
          : `${shot.id}  F${f}  (${row.support})`
        ctx.fillText(lbl, 18, 31)
        ctx.restore()
      }

      // Telemetry & continuity audit: planted foot measured against its real 3D stair tread!
      const plantedSurfaceY = isCar ? 0.0 : surfaceYAt(stInfo.fixed[0], stInfo.fixed[2], f)
      const plantedFootY = isCar ? 0.0 : stInfo.fixed[1]
      const footDeltaM = +(plantedFootY - plantedSurfaceY).toFixed(4)
      const syRad = row.shoulderYaw * rad
      const chestNx = Math.sin(syRad), chestNz = Math.cos(syRad)
      const vx = pose.eye[0] - rootX, vz = pose.eye[2] - rootZ
      const vLen = Math.hypot(vx, vz) || 1
      const chestDotCam = +((chestNx * vx + chestNz * vz) / vLen).toFixed(3)

      // World projection of hidden card anchor local [+0.060, 1.175, +0.100] (yaw 0 faces +Z)
      const localX = 0.060, localY = 1.175, localZ = 0.100
      const wx = rootX + localX * Math.cos(syRad) + localZ * Math.sin(syRad)
      const wz = rootZ - localX * Math.sin(syRad) + localZ * Math.cos(syRad)
      const wy = groundY + localY
      const proj = new T.Vector3(wx, wy, wz).project(camera)

      const dOpen = doorOpenAt(f)
      const inDoorway = isCar && row.x >= 1.32 && row.x <= 1.72
      const doorClearanceOk = !inDoorway || dOpen >= 0.999

      return {
        png: output.toDataURL('image/png').split(',')[1],
        audit: {
          frame: f,
          shot: shot.id,
          activeScene: isCar ? 'bts_existing_s21' : 'onescene_stairs_s19_20',
          omittedColumnZ720: true,
          camera: {
            eye: pose.eye.map((v) => +v.toFixed(3)),
            target: pose.tgt.map((v) => +v.toFixed(3)),
            fov: +pose.fov.toFixed(2),
            rollDeg: +pose.rollDeg.toFixed(2),
            focusDist: +focusDist.toFixed(2),
          },
          g03CsvXYZ: [row.x, row.y, row.z],
          pelvisWorldY: +groundY.toFixed(4),
          standeeBaseY: +groundY.toFixed(4),
          plantedFootWorldXYZ: isCar ? [row.x, 0, row.z] : stInfo.fixed.map((v) => +v.toFixed(4)),
          swingFootWorldXYZ: isCar ? [row.x, 0, row.z] : stInfo.swing.map((v) => +v.toFixed(4)),
          treadSurfaceYAtPlanted: +plantedSurfaceY.toFixed(4),
          footDeltaM,
          ikPlantedLenP9: +ikMeta.plantedD.toFixed(2),
          ikSwingLenP9: +ikMeta.swingD.toFixed(2),
          ikClamped: ikMeta.clamped,
          ikExtraDropM: +ikMeta.extraDropM.toFixed(4),
          support: row.support,
          stepIndex: stInfo.i,
          hipYaw: row.hipYaw,
          shoulderYaw: row.shoulderYaw,
          gazeYaw: row.gazeYaw,
          chestDotCam,
          chestFacingCam: chestDotCam > 0.15,
          cardAnchorScreenNorm: [+((proj.x + 1) * 0.5).toFixed(3), +((1 - proj.y) * 0.5).toFixed(3)],
          s20TouchWeight: +touchWeight.toFixed(4),
          s20TouchContact: touchContact,
          doorOpen: +dOpen.toFixed(3),
          inDoorway,
          doorClearanceOk,
        },
      }
    }

    root.frameAt = evalFrameData
    return {ok: true, width, height, totalFrames: routeRows.length}
  }
})(typeof window !== 'undefined' ? window : globalThis)
