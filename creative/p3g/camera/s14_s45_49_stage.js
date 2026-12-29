// P3-G Phase 2 Camera Blocking Stage: S14 + S45-49 (WebGL2 Three.js, deterministic, backward-seek safe).
// Uses real 1f84135 GLB card via OneSceneGLB.parseGLB(heightM=0.420, anchors) + P9 F3 rigs + P3-B buildBtsStage.
// Writes NO modifications to shared engines, 02 art sources, or 03 motion sources.
(function (root) {
  const rad = Math.PI / 180
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x))
  const lerp = (a, b, t) => a + (b - a) * t
  const ramp = (f, a, b) => clamp((f - a) / Math.max(1e-6, b - a))
  const ease = (f, a, b) => { const u = ramp(f, a, b); return u * u * (3 - 2 * u) }
  const wrapDeg = (d) => (((d + 180) % 360) + 360) % 360 - 180

  // Exact V4 chin formula from d705c87:creative/p3g/motion/v4.cjs
  function v4ChinDeg(f) {
    if (f < 3192 || f > 3238) return 180
    return 148 - 6 * Math.min(1, (f - 3191) / 36)
  }

  // Exact W05 skirt hem expansion from d705c87:creative/p3g/motion/polish.cjs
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

  function sampleShotCamera(shotDef, f) {
    const keys = shotDef.keys
    let a = keys[0], b = keys[keys.length - 1]
    if (f <= keys[0].frame) a = b = keys[0]
    else if (f >= keys[keys.length - 1].frame) a = b = keys[keys.length - 1]
    else {
      for (let i = 0; i < keys.length - 1; i++) {
        if (f >= keys[i].frame && f <= keys[i + 1].frame) { a = keys[i]; b = keys[i + 1]; break }
      }
    }
    const u = a.frame === b.frame ? 0 : ease(f, a.frame, b.frame)
    return {
      eye: [lerp(a.eye[0], b.eye[0], u), lerp(a.eye[1], b.eye[1], u), lerp(a.eye[2], b.eye[2], u)],
      tgt: [lerp(a.target[0], b.target[0], u), lerp(a.target[1], b.target[1], u), lerp(a.target[2], b.target[2], u)],
      fov: lerp(a.fov, b.fov, u),
      rollDeg: lerp(a.rollDeg || 0, b.rollDeg || 0, u),
      focusDist: lerp(a.focusDist ?? 2.0, b.focusDist ?? 2.0, u),
    }
  }

  root.initP3GPhase2Stage = async ({camCfg, propSpec, cardGlbB64, materialLibrary, asokSignB64, width = 540, height = 960}) => {
    const T = THREE
    const canvas = document.createElement('canvas')
    const gl = canvas.getContext('webgl2', {antialias: true, preserveDrawingBuffer: true})
    if (!gl) throw Error('Phase 2 camera stage requires WebGL2')
    const renderer = new T.WebGLRenderer({canvas, context: gl})
    renderer.setSize(width, height, false)
    renderer.outputColorSpace = T.SRGBColorSpace
    renderer.toneMapping = T.NoToneMapping

    const output = document.createElement('canvas')
    output.width = width; output.height = height
    const ctx = output.getContext('2d', {alpha: false, willReadFrequently: true})
    const camera = new T.PerspectiveCamera(45, width / height, 0.02, 85)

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

    const cardAnchors = propSpec.oneSceneImportSnippet.anchors
    const cardHeightM = camCfg.propCard.heightM || 0.420

    // Helper: load real c7f4723 GLB card via OneSceneGLB.parseGLB (pure un-flipped rigid 3D prop)
    function spawnRealCard(targetWorld, label) {
      const res = OneSceneGLB.parseGLB(T, cardGlbB64, {
        normalizeHeightM: cardHeightM,
        anchors: cardAnchors,
        ink: false,
        name: label,
      })
      res.group.traverse((obj) => {
        if (obj.isMesh && obj.material) {
          obj.renderOrder = 6
        }
      })
      targetWorld.add(res.group)
      return res
    }

    function addGlbLights(scene) {
      scene.add(new T.AmbientLight(0xffffff, 0.92))
      const dir = new T.DirectionalLight(0xfff6e8, 0.42)
      dir.position.set(2.5, 4.0, 3.0)
      scene.add(dir)
    }

    function makeP9Standee(targetWorld, name, pair, heightM, shR = 0.21, shOp = 0.22) {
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

      g.setTransform(density, 0, 0, density, X, Y)
      const refPose = P9.pose({pair, angle: 0, motion: 'idle', turn: 0}, 0, 0)
      if (pair === 'W05/T05') refPose.drawSkirt = drawW05Skirt
      P9.drawPart(g, {pair, angle: 0, motion: 'idle', turn: 0}, refPose, null)
      const refBounds = bleedAlpha(g.getImageData(0, 0, W, W), W)
      mesh.scale.setScalar((heightM / Math.max(1, refBounds.bottom - refBounds.top + 1)) * W)

      function renderPose(drawFn, pos, groundY, camEye, fixedYaw = null) {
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
        mesh.rotation.y = fixedYaw !== null ? fixedYaw : Math.atan2(camEye[0] - pos[0], camEye[2] - pos[2])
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

    // =========================================================================
    // WORLD 1: asokPlatformWorld — S14 [708, 768) Asok Platform Phone Video
    // =========================================================================
    const s14World = new T.Scene()
    addGlbLights(s14World)
    const s14BtsAnim = buildBtsStage({
      T, world: s14World, material,
      stage: {doors: camCfg.doors, visual: {extendSky: true, doorLight: true}},
      library: materialLibrary,
      art: null,
    })
    s14World.background = new T.Color('#273347')
    s14World.fog = new T.Fog('#283447', 16, 48)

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
    const asokSign = new T.Mesh(new T.PlaneGeometry(1.90, 0.46), material({map: asokTex, fog: false}))
    asokSign.position.set(1.74, 2.55, -1.00)
    asokSign.rotation.y = Math.PI / 2
    s14World.add(asokSign)

    const s14G03 = makeP9Standee(s14World, 'S14_G03_W05_T05', 'W05/T05', 1.68)
    const s14G02 = makeP9Standee(s14World, 'S14_G02_02_02A', '02/02A', 1.74)
    const s14G01 = makeP9Standee(s14World, 'S14_G01_01_01A', '01/01A', 1.72)
    const s14Card = spawnRealCard(s14World, 's14_prop_g03_card_yellow_tape')

    // =========================================================================
    // WORLD 2: e5QueueWorld — S45, S46, S48, S49 (E5 Phrom Phong Win Queue)
    // =========================================================================
    const e5World = new T.Scene()
    addGlbLights(e5World)
    e5World.background = new T.Color('#1d2738')
    e5World.fog = new T.Fog('#1f2a3c', 10, 38)

    const cubeGeo = new T.BoxGeometry()
    const edgeGeo = new T.EdgesGeometry(cubeGeo)
    const edgeMat = material({color: ink, transparent: true, opacity: 0.72}, true)
    const addE5Box = (w, h, d, x, y, z, color, outline = true, opts = {}) => {
      const m = new T.Mesh(cubeGeo, material({color, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1, ...opts}))
      m.scale.set(w, h, d)
      m.position.set(x, y, z)
      if (outline) m.add(new T.LineSegments(edgeGeo, edgeMat))
      e5World.add(m)
      return m
    }

    addE5Box(16.0, 0.20, 22.0, 0.0, -0.10, -2.0, '#46515c')
    addE5Box(16.0, 0.01, 0.28, 0.0, 0.005, -1.35, '#d4a62a', false)
    addE5Box(14.0, 0.25, 18.0, 0.0, 3.55, -2.0, '#2a3745')
    for (const lz of [-5.0, -2.5, 0.0, 2.5]) addE5Box(1.8, 0.06, 0.24, 0.0, 3.38, lz, '#fff0c8', false)
    addE5Box(20.0, 12.0, 0.2, 0.0, 4.0, -14.0, '#222d40', false)
    addE5Box(0.2, 12.0, 28.0, -7.0, 4.0, -2.0, '#253145', false)
    addE5Box(0.2, 12.0, 28.0, 7.0, 4.0, -2.0, '#253145', false)
    addE5Box(2.4, 3.2, 1.2, -2.4, 1.6, -5.8, '#2d3b4e')
    addE5Box(2.1, 0.65, 0.12, -2.4, 2.55, -5.15, '#19384d')
    addE5Box(1.8, 0.14, 0.06, -2.4, 2.35, -5.06, '#84c341', false)
    addE5Box(2.8, 3.4, 1.2, 2.5, 1.7, -6.5, '#303e52')
    addE5Box(2.2, 0.55, 0.12, 2.5, 2.65, -5.85, '#f2b643', false)
    addE5Box(1.6, 0.08, 0.36, -1.6, 0.45, -2.4, '#d96b27')
    addE5Box(0.10, 0.90, 0.10, -2.2, 0.45, -2.4, '#50606b')
    addE5Box(0.10, 0.90, 0.10, -1.0, 0.45, -2.4, '#50606b')
    for (const [mx, mz] of [[-1.1, -4.4], [1.4, -4.8], [0.4, -7.2]]) {
      addE5Box(0.45, 0.72, 1.10, mx, 0.36, mz, '#2a3442')
      addE5Box(0.16, 0.10, 0.06, mx, 0.56, mz + 0.56, '#e8483c', false)
    }

    // Real 3D vertical BTS steel stanchion/pole for S48/S49 eye-slice (hidden during S45-46 macro!)
    const s49PoleGrp = new T.Group()
    s49PoleGrp.name = 'bts_real_pole_s48_s49'
    const poleBody = new T.Mesh(new T.BoxGeometry(0.11, 3.60, 0.11), material({color: '#526573'}))
    poleBody.position.set(0.195, 1.80, 0.58)
    poleBody.add(new T.LineSegments(new T.EdgesGeometry(new T.BoxGeometry(0.11, 3.60, 0.11)), edgeMat))
    poleBody.renderOrder = 8
    s49PoleGrp.add(poleBody)
    const poleHighlight = new T.Mesh(new T.BoxGeometry(0.012, 3.60, 0.012), material({color: '#c9d7de'}))
    poleHighlight.position.set(0.155, 1.80, 0.635)
    poleHighlight.renderOrder = 8
    s49PoleGrp.add(poleHighlight)
    e5World.add(s49PoleGrp)

    // Real 3D W05 Front Button #3 (11x11x3mm #FFF0CE) replacing removed W16 strap buckle!
    const bDims = camCfg.propCard.w05Button3Dims_m
    const btnGeo = new T.CylinderGeometry(bDims[0] * 0.5, bDims[0] * 0.5, bDims[2], 18)
    btnGeo.rotateX(Math.PI / 2)
    const button3Mesh = new T.Mesh(btnGeo, new T.MeshToonMaterial({color: '#FFF0CE'}))
    button3Mesh.name = 'w05_front_button3_f2940'
    button3Mesh.add(new T.LineSegments(new T.EdgesGeometry(btnGeo, 25), edgeMat))
    // Mounted on pulled blue shirt placket edge visible from S45 behind-right angle (z=+0.016 in front of z=-0.025 standee)
    button3Mesh.position.set(0.128, 1.115, 0.016)
    button3Mesh.renderOrder = 5
    e5World.add(button3Mesh)

    const s45Foreground = makeP9Standee(e5World, 'S45_bystander_shoulder', '03/03A', 1.74, 0.20, 0.18)
    const e5G03 = makeP9Standee(e5World, 'E5_G03_W05_T05', 'W05/T05', 1.68, 0.20, 0.20)
    const e5Card = spawnRealCard(e5World, 'e5_prop_g03_card_yellow_tape')

    // =========================================================================
    // CANONICAL F2940 MEASUREMENT HELPER (c7f4723 W05 button #3 exact actor-local frame)
    // =========================================================================
    function measureF2940Canonical() {
      const mScene = new T.Scene()
      const card = spawnRealCard(mScene, 'measure_card')
      const bPos = camCfg.propCard.w05Button3LocalToActor_m
      const bDim = camCfg.propCard.w05Button3Dims_m
      const bMesh = new T.Mesh(new T.BoxGeometry(bDim[0], bDim[1], bDim[2]))
      bMesh.position.set(bPos[0], bPos[1], bPos[2])
      mScene.add(bMesh)
      bMesh.updateMatrixWorld(true)
      const bBox = new T.Box3().setFromObject(bMesh)
      const bCtr = new T.Vector3(...bPos)

      function evalTransform(origin, rotDeg) {
        card.group.position.set(origin[0], origin[1], origin[2])
        card.group.rotation.set(rotDeg[0] * rad, rotDeg[1] * rad, rotDeg[2] * rad, 'XYZ')
        card.group.updateMatrixWorld(true)
        const clipW = new T.Vector3()
        card.anchors.clipContactPoint.getWorldPosition(clipW)
        const foldW = new T.Vector3()
        card.anchors.foldCenter.getWorldPosition(foldW)
        const distCenterMm = +(clipW.distanceTo(bCtr) * 1000).toFixed(3)
        const distSurfMm = +(bBox.distanceToPoint(clipW) * 1000).toFixed(3)
        return {
          origin_m: origin,
          rotationDeg_xyz: rotDeg,
          rotationRad_xyz: rotDeg.map((d) => +(d * rad).toFixed(5)),
          clipContactWorld_m: clipW.toArray().map((v) => +v.toFixed(5)),
          foldCenterWorld_m: foldW.toArray().map((v) => +v.toFixed(5)),
          distToButton3CenterMm: distCenterMm,
          distToButton3SurfaceMm: distSurfMm,
          within4mmSurface: distSurfMm <= 4.0,
          within4mmCenter: distCenterMm <= 4.0,
        }
      }

      const raw = evalTransform(camCfg.propCard.f2940RawSpecOrigin_m, camCfg.propCard.f2940RotDeg_xyz)
      const adjusted = evalTransform(camCfg.propCard.f2940AdjustedOrigin_m, camCfg.propCard.f2940RotDeg_xyz)
      return {
        glbTriCount: card.triCount,
        glbMeshCount: card.meshCount,
        button3Center_m: bPos,
        button3Dims_m: bDim,
        clipAnchorLocal_m: cardAnchors.clipContactPoint,
        rawSpec: raw,
        adjustedStage: adjusted,
      }
    }

    const f2940CanonicalAudit = measureF2940Canonical()

    function projectNorm(vec3) {
      const p = vec3.clone().project(camera)
      return [+((p.x + 1) * 0.5).toFixed(4), +((1 - p.y) * 0.5).toFixed(4)]
    }

    function updateE5Card(shotKey, f) {
      let clipSurfaceDistMm = null
      let clipCenterDistMm = null
      let cardSteady = false
      if (shotKey === 'S45') {
        // S45: F2892-2921 tucked, F2922-2926 fabric taut, F2926-2940 clip strikes real W05 button #3 at F2940!
        const hit = ease(f, 2926, 2940)
        const settle = ease(f, 2940, 2951)
        const rotYDeg = lerp(12, 24, hit) + lerp(0, 12, settle)
        const rotZDeg = lerp(-4, -12, hit) + lerp(0, 14, settle)
        e5Card.group.rotation.set(0, rotYDeg * rad, rotZDeg * rad, 'XYZ')
        e5Card.group.position.set(0, 0, 0)
        e5Card.group.updateMatrixWorld(true)
        const clipOffset = new T.Vector3()
        e5Card.anchors.clipContactPoint.getWorldPosition(clipOffset)
        // Target clipContactPoint clears button3Mesh front +Z face by 1.20mm (z=0.016+0.0015+0.0012=0.0187, x=0.128, y=1.115) at F2940!
        const targetClip = new T.Vector3(
          lerp(0.102, 0.128, hit) + lerp(0, 0.036, settle),
          lerp(1.125, 1.115, hit) - lerp(0, 0.006, settle),
          lerp(-0.012, 0.0187, hit) + lerp(0, 0.014, settle)
        )
        if (f < 2922) {
          const pre = ease(f, 2904, 2922)
          targetClip.set(lerp(0.082, 0.102, pre), 1.125, lerp(-0.022, -0.012, pre))
        }
        e5Card.group.position.copy(targetClip).sub(clipOffset)
        e5Card.group.updateMatrixWorld(true)
        button3Mesh.updateMatrixWorld(true)
        const bBox = new T.Box3().setFromObject(button3Mesh)
        const clipW = new T.Vector3()
        e5Card.anchors.clipContactPoint.getWorldPosition(clipW)
        clipSurfaceDistMm = +(bBox.distanceToPoint(clipW) * 1000).toFixed(3)
        clipCenterDistMm = +(clipW.distanceTo(button3Mesh.position) * 1000).toFixed(3)
      } else if (shotKey === 'S46') {
        let swingDeg = 0
        if (f < 2962) swingDeg = ease(f, 2952, 2962) * 18.0
        else if (f < 2973) swingDeg = 18.0 - 27.0 * ease(f, 2962, 2973)
        else if (f < 2994) swingDeg = -9.0 + 9.0 * ease(f, 2973, 2994)
        else swingDeg = 0.0
        cardSteady = f >= 2995
        const rotYDeg = 36.0 + swingDeg * 0.25
        const rotZDeg = 2.0 + swingDeg * 0.55
        e5Card.group.rotation.set(0, rotYDeg * rad, rotZDeg * rad, 'XYZ')
        e5Card.group.position.set(0, 0, 0)
        e5Card.group.updateMatrixWorld(true)
        const neckOff = new T.Vector3()
        e5Card.anchors.neckPivot.getWorldPosition(neckOff)
        const neckWorld = new T.Vector3(0.168, 1.385, 0.032)
        e5Card.group.position.copy(neckWorld).sub(neckOff)
        e5Card.group.updateMatrixWorld(true)
      } else {
        cardSteady = true
        e5Card.group.rotation.set(0, 22.0 * rad, 2.0 * rad, 'XYZ')
        e5Card.group.position.set(0.145, 0.992, 0.035)
        e5Card.group.updateMatrixWorld(true)
      }
      const foldW = new T.Vector3()
      e5Card.anchors.foldCenter.getWorldPosition(foldW)
      const tipW = new T.Vector3()
      e5Card.anchors.foldTipLeft.getWorldPosition(tipW)
      const overW = new T.Vector3()
      e5Card.anchors.foldOverhangRight.getWorldPosition(overW)
      return {foldW, tipW, overW, clipSurfaceDistMm, clipCenterDistMm, cardSteady}
    }

    function renderFrame(shotKey, f, opts = {}) {
      const shotDef = camCfg.shots[shotKey]
      if (!shotDef) throw Error('Unknown shotKey: ' + shotKey)

      if (shotKey === 'S49' && f === 3239) {
        ctx.fillStyle = '#000000'
        ctx.fillRect(0, 0, width, height)
        return {
          png: output.toDataURL('image/png').split(',')[1],
          audit: {frame: f, shot: shotKey, pureBlackCut: true, cardSteady: false},
        }
      }

      const cam = opts.overrideCam || sampleShotCamera(shotDef, f)
      camera.fov = cam.fov
      camera.position.set(cam.eye[0], cam.eye[1], cam.eye[2])
      camera.lookAt(cam.tgt[0], cam.tgt[1], cam.tgt[2])
      if (cam.rollDeg) camera.rotateZ(cam.rollDeg * rad)
      camera.updateProjectionMatrix()
      camera.updateMatrixWorld(true)

      if (shotKey === 'S14') {
        s14BtsAnim(f)
        const split = ease(f, 722, 743)
        const g03Z = lerp(-0.68, -0.58, split)
        const g02Z = lerp(-1.00, -1.03, split)
        const g01Z = lerp(-1.32, -1.42, split)
        const g03Pos = [2.95, 0.0, g03Z]
        const g02Pos = [2.88, 0.0, g02Z]
        const g01Pos = [2.92, 0.0, g01Z]

        s14G03.renderPose((g) => {
          const a = {pair: 'W05/T05', angle: -10 + 8 * split, motion: 'idle', turn: 0}
          const p = P9.pose(a, 0, 0)
          p.drawSkirt = drawW05Skirt
          p.front = true
          for (const arm of p.arms) {
            arm.hand[0] += arm.s * 12 * split
            arm.hand[1] -= 18 * split
          }
          P9.drawPart(g, a, p, null)
        }, g03Pos, 0.0, cam.eye, Math.PI / 2)

        s14G02.renderPose((g) => {
          const a = {pair: '02/02A', angle: 12, motion: 'idle', turn: 0}
          const p = P9.pose(a, 0, 0)
          p.front = true
          P9.drawPart(g, a, p, null)
        }, g02Pos, 0.0, cam.eye, Math.PI / 2)

        s14G01.renderPose((g) => {
          const a = {pair: '01/01A', angle: -30, motion: 'idle', turn: 0}
          const p = P9.pose(a, 0, 0)
          p.front = true
          const reach = ease(f, 718, 738)
          const rArm = p.arms.find((arm) => arm.s === -1)
          if (rArm) {
            rArm.hand[0] -= 44 * reach
            rArm.hand[1] -= 42 * reach
            rArm.elbow[0] -= 20 * reach
            rArm.elbow[1] -= 18 * reach
          }
          P9.drawPart(g, a, p, null)
        }, g01Pos, 0.0, cam.eye, Math.PI / 2)

        s14Card.group.position.set(g03Pos[0] + 0.105, 0.955, g03Pos[2] - 0.045)
        s14Card.group.rotation.set(0, Math.PI / 2, 0, 'XYZ')
        s14Card.group.updateMatrixWorld(true)

        renderer.render(s14World, camera)
        ctx.drawImage(canvas, 0, 0)

        if (f >= 744) {
          const fu = ease(f, 744, 756)
          ctx.save()
          const fx = lerp(width + 40, width * 0.42, fu)
          const grad = ctx.createLinearGradient(fx, 0, width, 0)
          grad.addColorStop(0, 'rgba(38, 24, 18, 0.96)')
          grad.addColorStop(0.2, 'rgba(28, 17, 13, 0.99)')
          grad.addColorStop(1, 'rgba(16, 10, 8, 1.0)')
          ctx.fillStyle = grad
          ctx.beginPath()
          ctx.ellipse(fx + 210, height * 0.56, 260, height * 0.62, -0.18, 0, Math.PI * 2)
          ctx.fill()
          ctx.restore()
        }

        const foldW = new T.Vector3()
        s14Card.anchors.foldCenter.getWorldPosition(foldW)
        const tipW = new T.Vector3()
        s14Card.anchors.foldTipLeft.getWorldPosition(tipW)
        const overW = new T.Vector3()
        s14Card.anchors.foldOverhangRight.getWorldPosition(overW)
        const foldN = projectNorm(foldW)
        const tipN = projectNorm(tipW)
        const overN = projectNorm(overW)
        return {
          png: output.toDataURL('image/png').split(',')[1],
          audit: {
            frame: f,
            shot: 'S14',
            outfit: 'W05/T05',
            camera: {eye: cam.eye.map((v) => +v.toFixed(3)), target: cam.tgt.map((v) => +v.toFixed(3)), fov: +cam.fov.toFixed(2)},
            g03ScreenX: projectNorm(new T.Vector3(g03Pos[0], 1.2, g03Pos[2]))[0],
            g02ScreenX: projectNorm(new T.Vector3(g02Pos[0], 1.2, g02Pos[2]))[0],
            g01ScreenX: projectNorm(new T.Vector3(g01Pos[0], 1.2, g01Pos[2]))[0],
            foldCenterScreenNorm: foldN,
            foldTipLeftScreenNorm: tipN,
            foldOverhangRightScreenNorm: overN,
            flipCheckPass: tipN[0] < foldN[0] && overN[0] > foldN[0],
            fingerOccluding: f >= 744,
          },
        }
      }

      const isS45 = shotKey === 'S45'
      const isS46 = shotKey === 'S46'
      const isS48 = shotKey === 'S48_locked' || shotKey === 'S48_dolly'
      const isS49 = shotKey === 'S49'

      s49PoleGrp.visible = isS48 || isS49
      button3Mesh.visible = isS45

      if (isS45 && !opts.hideForeground) {
        s45Foreground.renderPose((g) => {
          const a = {pair: '03/03A', angle: 175, motion: 'idle', turn: 0}
          const p = P9.pose(a, 0, 0)
          p.front = false
          P9.drawPart(g, a, p, null)
        }, [0.76, 0.0, 0.50], 0.0, cam.eye, 0.0)
      } else {
        s45Foreground.hide()
      }

      let headYawDeg = 180
      if (isS48) {
        headYawDeg = f < 3132 ? 180 : 180 - 32 * ramp(f, 3131, 3191)
      } else if (isS49) {
        headYawDeg = v4ChinDeg(f)
      }

      const g03Z = (isS45 || isS46) ? -0.025 : 0.0
      e5G03.renderPose((g) => {
        const a = {pair: 'W05/T05', angle: 180, motion: 'idle', turn: 0}
        const p = P9.pose(a, 0, 0)
        p.drawSkirt = drawW05Skirt
        p.front = false
        if (isS45) {
          const reach = ease(f, 2904, 2922)
          const pull = ease(f, 2922, 2926)
          const lArm = p.arms.find((arm) => arm.s === 1)
          if (lArm) {
            lArm.hand[0] += (42 + 8 * pull) * reach
            lArm.hand[1] -= (58 + 4 * pull) * reach
            lArm.elbow[0] += 18 * reach
            lArm.elbow[1] -= 22 * reach
          }
        } else if (isS46) {
          const lArm = p.arms.find((arm) => arm.s === 1)
          if (lArm) {
            lArm.hand[0] += 38
            lArm.hand[1] -= 52
            lArm.elbow[0] += 16
            lArm.elbow[1] -= 18
          }
        } else if (isS48) {
          const u = 1 - ease(f, 3072, 3090)
          const lArm = p.arms.find((arm) => arm.s === 1)
          if (lArm) {
            lArm.hand[0] += 35 * u
            lArm.hand[1] -= 49 * u
            lArm.elbow[1] -= 18 * u
          }
          p.head = headYawDeg * rad
          p.face[0] += 12 * Math.sin(headYawDeg * rad)
          if (p.head < 162 * rad && p.head > 153 * rad) {
            const alpha = ease(p.head / rad, 153, 162)
            const yaw = p.head
            p.head = 153 * rad
            P9.drawPart(g, a, p, null)
            p.head = 162 * rad
            g.save(); g.globalAlpha = alpha
            P9.drawPart(g, a, p, 'head')
            g.restore()
            p.head = yaw
            return
          }
        } else if (isS49) {
          p.head = headYawDeg * rad
          p.face[0] += 12 * Math.sin(headYawDeg * rad)
        }
        P9.drawPart(g, a, p, null)
      }, [0.0, 0.0, g03Z], 0.0, cam.eye, 0.0)

      const cardInfo = updateE5Card(shotKey, f)

      renderer.render(e5World, camera)
      ctx.drawImage(canvas, 0, 0)

      const foldN = projectNorm(cardInfo.foldW)
      const tipN = projectNorm(cardInfo.tipW)
      const overN = projectNorm(cardInfo.overW)
      const shL = projectNorm(new T.Vector3(-0.18, 1.38, 0.0))
      const shR = projectNorm(new T.Vector3(0.18, 1.38, 0.0))
      const eyeLine = projectNorm(new T.Vector3(0.0, 1.54, 0.0))
      const poleLeftEdge = projectNorm(new T.Vector3(0.195 - 0.055, 1.54, 0.58 + 0.055))

      return {
        png: output.toDataURL('image/png').split(',')[1],
        audit: {
          frame: f,
          shot: shotKey,
          camera: {eye: cam.eye.map((v) => +v.toFixed(3)), target: cam.tgt.map((v) => +v.toFixed(3)), fov: +cam.fov.toFixed(2)},
          headYawDeg: +headYawDeg.toFixed(2),
          cardSteady: cardInfo.cardSteady,
          foldCenterScreenNorm: foldN,
          foldTipLeftScreenNorm: tipN,
          foldOverhangRightScreenNorm: overN,
          flipCheckPass: tipN[0] < foldN[0] && overN[0] > foldN[0],
          shoulderSpanNormX: +(shR[0] - shL[0]).toFixed(4),
          shoulderSpanPx: +((shR[0] - shL[0]) * width).toFixed(2),
          eyeLineNormY: eyeLine[1],
          poleLeftEdgeNormX: isS48 || isS49 ? poleLeftEdge[0] : null,
          f2940LiveSurfaceDistMm: cardInfo.clipSurfaceDistMm,
          f2940LiveCenterDistMm: cardInfo.clipCenterDistMm,
        },
      }
    }

    root.renderPhase2Frame = renderFrame
    root.f2940CanonicalAudit = f2940CanonicalAudit
    return {ok: true, f2940CanonicalAudit}
  }
})(typeof window !== 'undefined' ? window : globalThis)
