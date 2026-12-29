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

  // Exact contact schedule from creative/p3g/motion/steps.cjs @ 6dbbac8
  const STEP_LAND = [1026, 1040, 1055, 1070, 1084, 1097, 1106, 1114, 1120, 1125, 1139, 1146, 1153, 1160]
  const STEP_FLOOR = (i) => -0.48 - 0.16 * Math.min(i, 7)

  function stepAt(f) {
    let i = 0
    for (let k = 0; k < STEP_LAND.length; k++) {
      if (f >= STEP_LAND[k]) i = k
    }
    const nextT = STEP_LAND[i + 1] ?? 1167
    return {i, phase: (f - STEP_LAND[i]) / Math.max(1, nextT - STEP_LAND[i]), side: i % 2 ? 1 : -1}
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
    // Side concrete stringers/curbs flanking upper stairs
    addBox(0.10, 0.22, 2.66, 6.10, -0.78, 8.74, '#5a666f')
    addBox(0.10, 0.22, 2.66, 4.20, -0.78, 8.74, '#5a666f')

    // Mid landing concrete deck (x=[4.05..6.28], z=[10.06..12.20], y=-1.60)
    addBox(2.23, 0.34, 2.14, 5.165, -1.77, 11.13, '#7b858b')
    addBox(0.24, 0.006, 1.35, 5.55, -1.597, 10.75, '#d9b13b', false)
    addBox(0.24, 0.006, 1.35, 4.70, -1.597, 10.75, '#d9b13b', false)
    addBox(1.65, 0.006, 0.24, 4.88, -1.597, 11.42, '#d9b13b', false)
    // Low curb along landing outer edge + cutaway glass balustrade (hidden in S20 MS so feet/hips read unobstructed)
    addBox(0.10, 0.10, 2.14, 6.23, -1.55, 11.13, '#4e5b64')
    addBox(2.23, 0.10, 0.10, 5.165, -1.55, 12.15, '#4e5b64')
    const s20CutawayRail = new T.Group()
    s20CutawayRail.name = 'landing_outer_balustrade_cutaway_in_s20'
    const moveToCutaway = (m) => { stairGrp.remove(m); s20CutawayRail.add(m) }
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
    for (const [rx, radSize, col] of [[6.00, 0.032, '#e8eef0'], [5.15, 0.028, '#d4dde0'], [4.30, 0.026, '#c6d1d5']]) {
      addCylBetween([rx, railY(7.40), 7.40], [rx, railY(10.06), 10.06], radSize, col)
      addCylBetween([rx, railY(10.06), 10.06], [rx, railY(10.06), 10.22], radSize, col)
      for (const pz of [7.68, 8.52, 9.36, 9.92]) {
        const pyBot = surfaceYAt(rx, pz, 1050)
        addCylBetween([rx, pyBot, pz], [rx, railY(pz), pz], 0.019, '#88969e')
      }
      if (rx === 6.00) {
        addCylBetween([rx, railY(8.35), 8.35], [rx, railY(9.20), 9.20], radSize + 0.004, '#f0d890')
      }
    }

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
    function makeP9Standee(targetWorld, name, pair, heightM, shR = 0.22, shOp = 0.28) {
      const W = 512, X = 256, Y = 455, density = 1.325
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
      mesh.scale.setScalar((heightM / Math.max(1, refBounds.bottom - refBounds.top + 1)) * W)

      function renderPose(drawFn, pos, groundY, camEye) {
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
        for (let i = 0; i < 4; i++) vtx.setY(i, (bounds.bottom + 1) / W - (i >= 2 ? 1 : 0))
        vtx.needsUpdate = true
        mesh.geometry.computeBoundingSphere()
        sh.position.set(pos[0], groundY + 0.008, pos[2])
      }
      return {
        mesh, sh,
        hide() { mesh.visible = false; sh.visible = false },
        renderPose,
      }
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

    const g03Stairs = makeP9Standee(stairsWorld, 'G03_W05_T05_stairs', 'W05/T05', 1.68, 0.21, 0.18)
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

    function evalFrameData(f) {
      const row = routeByFrame.get(f)
      if (!row) throw Error('Missing G03 route row for F' + f)
      const {shot, pose, focusDist} = sampleShotCamera(camCfg, f, fps)
      const isCar = f >= 1164
      s20CutawayRail.visible = f < 1104

      if (isCar) btsAnimate(f)
      else updateRain(f)

      camera.fov = pose.fov
      camera.position.set(pose.eye[0], pose.eye[1], pose.eye[2])
      camera.lookAt(pose.tgt[0], pose.tgt[1], pose.tgt[2])
      if (pose.rollDeg) camera.rotateZ(pose.rollDeg * rad)
      camera.updateProjectionMatrix()
      camera.updateMatrixWorld(true)

      // G03 grounding: lock planted foot flush onto exact 3D step tread / landing / car floor
      const stInfo = stepAt(f)
      const bdInfo = isCar ? boardStepAt(f) : null
      const groundY = isCar ? 0.0 : STEP_FLOOR(stInfo.i)
      const camBearing = Math.atan2(pose.eye[0] - row.x, pose.eye[2] - row.z) / rad

      // Split-yaw P9 rendering (hip / shoulder / gaze independent, matching d705c87)
      const relShoulder = wrapDeg(row.shoulderYaw - camBearing)
      const relHip = wrapDeg(row.hipYaw - camBearing)
      const relGaze = wrapDeg(row.gazeYaw - camBearing)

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

        // d705c87:polish.cjs upper-body & gait polish (weight shift, knee bend, stair lean, skirt coverage)
        const footInfo = isCar ? bdInfo : stInfo
        const settle = pulse(footInfo.phase, 0, 0.55)
        const weight = pulse(footInfo.phase, 0, 1.0)
        const stride = Math.cos(Math.PI * (footInfo.i + footInfo.phase))
        const leftArm = p.arms.find((arm) => arm.s === 1)
        const leftA = leftArm ? dist3(leftArm.sh, leftArm.elbow) : 0
        const leftB = leftArm ? dist3(leftArm.elbow, leftArm.hand) : 0

        if (!isCar) {
          // Stair descent weight compression, forward lean, and natural step alternation
          const brake = smooth((f - 1119) / 8) * (1 - smooth((f - 1128) / 10))
          const recover = smooth((f - 1154) / 7)
          const travel = stInfo.i === 9 ? 0 : 1
          const pelvDrop = travel * (2.2 * settle - 1.4 * weight) + 4.5 * brake + 3.5 * recover
          const leanAmt = (-4 + 4 * smooth((f - 1118) / 10) + 3 * smooth((f - 1135) / 13))
          const leanScreenX = leanAmt * (-Math.sin(p.yaw))
          const pelvShiftX = (stInfo.side * 2.2 * weight * travel - 2.0 * brake) * Math.cos(legsPose.yaw)

          p.hip[0] += pelvShiftX; p.hip[1] += pelvDrop
          p.neck[0] += pelvShiftX + leanScreenX; p.neck[1] += pelvDrop
          p.face[0] += pelvShiftX + leanScreenX * 1.24; p.face[1] += pelvDrop

          const amp = 1 - pulse(f, 1114, 1141)
          const turn = pulse(f, 1128, 1150)
          for (const arm of p.arms) {
            const wSwing = arm.s === 1 ? (1 - touchWeight) : 1
            const arc = arm.s * stride * amp * wSwing
            for (const j of [arm.sh, arm.elbow, arm.hand]) {
              j[0] += pelvShiftX + leanScreenX
              j[1] += pelvDrop
            }
            arm.hand[0] += (14 * arc + turn * arm.s * 6 * wSwing)
            arm.elbow[0] += (7 * arc + turn * arm.s * 4 * wSwing)
            arm.hand[1] -= (4 * arc * arc + turn * 6 * wSwing)
          }

          // S20 V4 left-arm touch additive blend from d705c87:touch.json (left arm ONLY, weight=0 outside F1118-1135)
          if (touchWeight > 0 && leftArm) {
            const target0 = [-0.165 + 0.034, -1.240 + 0.032, 0.020].map((v) => v / 0.00676)
            const target = rotY(target0, p.yaw)
            target[0] += pelvShiftX + leanScreenX
            target[1] += pelvDrop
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

          // Natural knee bend & trailing-foot swing across stair treads (keeps planted sole flush!)
          const swingLift = travel * Math.sin(Math.PI * clamp(stInfo.phase)) * (stInfo.i < 7 ? 15 : 10)
          const strideStep = travel * Math.sin(Math.PI * clamp(stInfo.phase)) * (stInfo.i < 7 ? 11 : 7)
          const fwdScreenX = -Math.sin(legsPose.yaw)
          for (const leg of p.legs) {
            leg.h[0] += pelvShiftX; leg.h[1] += pelvDrop
            const isPlanted = (leg.s === 1 ? 'L' : 'R') === row.support
            if (isPlanted) {
              // Subtle knee flexion under stair descent & F1125 braking load
              leg.knee[0] += pelvShiftX * 0.6 + fwdScreenX * (4.5 * settle + 7.5 * brake)
              leg.knee[1] += pelvDrop * 0.65 + 2.5 * brake
            } else {
              leg.foot[0] += fwdScreenX * (strideStep * (stInfo.phase - 0.5) * 1.4)
              leg.foot[1] -= swingLift
              leg.knee[0] += pelvShiftX * 0.4 + fwdScreenX * (strideStep * 0.9 + 5 * brake)
              leg.knee[1] -= swingLift * 0.72
            }
          }
        } else {
          // S21 BTS boarding stride & short pivot steps (d705c87:polish.cjs)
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
      }, [row.x, row.y, row.z], groundY, pose.eye)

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

      if (showHud) {
        ctx.save()
        ctx.fillStyle = 'rgba(11, 28, 41, 0.72)'
        ctx.fillRect(10, 10, 185, 32)
        ctx.fillStyle = '#edf4f6'
        ctx.font = 'bold 16px sans-serif'
        ctx.fillText(`${shot.id}  F${f}  (${row.support})`, 18, 32)
        ctx.restore()
      }

      // Telemetry & continuity audit
      const treadY = surfaceYAt(row.x, row.z, f)
      const footDeltaM = +(groundY - treadY).toFixed(4)
      const syRad = row.shoulderYaw * rad
      const chestNx = Math.sin(syRad), chestNz = Math.cos(syRad)
      const vx = pose.eye[0] - row.x, vz = pose.eye[2] - row.z
      const vLen = Math.hypot(vx, vz) || 1
      const chestDotCam = +((chestNx * vx + chestNz * vz) / vLen).toFixed(3)

      // World projection of hidden card anchor local [+0.060, 1.175, +0.100] (yaw 0 faces +Z)
      const localX = 0.060, localY = 1.175, localZ = 0.100
      const wx = row.x + localX * Math.cos(syRad) + localZ * Math.sin(syRad)
      const wz = row.z - localX * Math.sin(syRad) + localZ * Math.cos(syRad)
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
          standeeBaseY: +groundY.toFixed(4),
          treadSurfaceYAtZ: +treadY.toFixed(4),
          footDeltaM,
          support: row.support,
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
