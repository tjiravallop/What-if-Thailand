// Sandbox 1-Scene 2.5D HD-2D Demo v3: Thai Convenience Store ("24 MART · อโศก")
// Upgrades over v2:
//   1. True F3 cel-shaded illustrated orthographic texture plates (snacks, 4-door cooler,
//      wood-slat counter wall w/ espresso & microwaves, steamed-bun cabinet, T34 Bangkok shophouses).
//   2. 4 real existing F3 props from props_library (pharmacy sign, 24h laundry sign,
//      noodle food cart, Bangkok streetlight pole) mounted in 3D space outside the storefront.
//   3. Real 3D architectural depth & T37-grade AO: 3D metallic shelf lips, recessed beverage cooler
//      with 3D steel mullions & handles, T37 acoustic ceiling grid w/ bloom troffers, glossy tile
//      floor w/ baked fixture AO, cel-shaded counter w/ overhang shadow, sliding door handles.
//   4. Fixed "1 แถม 1" wobbler clipping bug: smaller, rear-mounted at (0.24, 1.44, 1.48) with
//      physical wire arm & yaw flutter — ZERO shelf slice and ZERO overlap with zombies.
// 100% deterministic (no Math.random(), backward-seek safe).
async ({width, totalFrames, textures}) => {
  const T = THREE, height = Math.round(width * 16 / 9)
  const TOTAL = totalFrames || 336

  const canvas = document.createElement('canvas')
  const gl = canvas.getContext('webgl2', {antialias: true, preserveDrawingBuffer: true})
  if (!gl) throw Error('stage_onescene needs WebGL2')
  const renderer = new T.WebGLRenderer({canvas, context: gl})
  renderer.setSize(width, height, false)
  renderer.outputColorSpace = T.SRGBColorSpace
  renderer.toneMapping = T.NoToneMapping
  const maxAniso = Math.min(8, renderer.capabilities.getMaxAnisotropy() || 1)

  const world = new T.Scene()
  const camera = new T.PerspectiveCamera(40, 9/16, 0.05, 80)
  const ink = '#0B1C29'
  const worldFog = new T.Fog('#d9e9f2', 7, 26)
  world.fog = worldFog
  world.background = new T.Color('#8ecae6')

  const output = document.createElement('canvas')
  output.width = width
  output.height = height
  const ctx = output.getContext('2d', {alpha: false, willReadFrequently: true})

  const blurCv = document.createElement('canvas')
  blurCv.width = Math.max(96, Math.round(width * 0.5))
  blurCv.height = Math.max(170, Math.round(height * 0.5))
  const blurCtx = blurCv.getContext('2d')

  const dofMaskCv = document.createElement('canvas')
  dofMaskCv.width = blurCv.width
  dofMaskCv.height = blurCv.height
  const dofMaskCtx = dofMaskCv.getContext('2d')

  const tmpCv = document.createElement('canvas')
  tmpCv.width = width
  tmpCv.height = height
  const tmpCtx = tmpCv.getContext('2d')

  await F3Wardrobe.ready

  // ---- Deterministic Helpers & Easing ----
  const clamp = (v, lo=0, hi=1) => Math.max(lo, Math.min(hi, v))
  const lerp = (a, b, t) => a + (b - a) * t
  const easeOutCubic = t => 1 - Math.pow(1 - clamp(t), 3)
  const easeInOutCubic = t => { t = clamp(t); return t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t+2, 3)/2 }
  const easeWhip = t => {
    t = clamp(t)
    return t < 0.5 ? 16*t*t*t*t*t : 1 - Math.pow(-2*t+2, 5)/2
  }
  const vec = (x, y, z) => new T.Vector3(x, y, z)
  const lerpColor = (c1, c2, t) => new T.Color(c1).lerp(new T.Color(c2), clamp(t))
  function seeded(seed) {
    let s = seed >>> 0
    return () => {
      s = (s * 1664525 + 1013904223) >>> 0
      return s / 4294967296
    }
  }

  function linearFog(shader) {
    shader.fragmentShader = shader.fragmentShader.replace('#include <fog_fragment>',
      T.ShaderChunk.fog_fragment.replace(/smoothstep\( fogNear, fogFar, vFogDepth \)/g,
        'clamp((vFogDepth-fogNear)/(fogFar-fogNear),0.0,1.0)'))
  }
  function makeMat(opts, isLine=false) {
    const m = isLine ? new T.LineBasicMaterial(opts) : new T.MeshBasicMaterial(opts)
    m.onBeforeCompile = linearFog
    return m
  }

  const edgeMat = makeMat({color: ink}, true)
  const cubeGeo = new T.BoxGeometry()
  const edgeGeo = new T.EdgesGeometry(cubeGeo)
  const litMaterials = []

  function trackLit(mat, baseHex='#ffffff') {
    mat.userData.baseColor = new T.Color(baseHex)
    litMaterials.push(mat)
    return mat
  }

  function block(x, y, z, w, h, d, color, outline=true, emissive=false) {
    const mat = makeMat({color, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1})
    if (!emissive) trackLit(mat, color)
    const mesh = new T.Mesh(cubeGeo, mat)
    mesh.scale.set(w, h, d)
    mesh.position.set(x, y, z)
    if (outline) mesh.add(new T.LineSegments(edgeGeo, edgeMat))
    world.add(mesh)
    return mesh
  }

  function makeCanvasPlane(w, h, cw, ch, drawFn, {
    emissive=false, transparent=false, doubleSide=false, opacity=1, additive=false, renderOrder=0
  }={}) {
    const cv = document.createElement('canvas')
    cv.width = cw; cv.height = ch
    const g = cv.getContext('2d')
    drawFn(g, cw, ch)
    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    tex.anisotropy = maxAniso
    const mat = makeMat({
      map: tex, transparent, opacity,
      side: doubleSide ? T.DoubleSide : T.FrontSide,
      depthWrite: !(transparent || additive),
      blending: additive ? T.AdditiveBlending : T.NormalBlending
    })
    if (!emissive) trackLit(mat, '#ffffff')
    const mesh = new T.Mesh(new T.PlaneGeometry(w, h), mat)
    mesh.renderOrder = renderOrder
    return {mesh, canvas: cv, ctx: g, tex, mat}
  }

  // ---- Async Illustrated Texture Plate Loader ----
  const loadedImages = {}
  async function loadTex(key, {emissive=false, transparent=false, alphaTest=0, doubleSide=false, renderOrder=0, w=1, h=1}={}) {
    if (!textures || !textures[key]) throw Error('Missing texture key: ' + key)
    const img = new Image()
    img.src = textures[key]
    await img.decode()
    loadedImages[key] = img
    const tex = new T.Texture(img)
    tex.colorSpace = T.SRGBColorSpace
    tex.generateMipmaps = true
    tex.minFilter = T.LinearMipmapLinearFilter
    tex.magFilter = T.LinearFilter
    tex.anisotropy = maxAniso
    tex.needsUpdate = true
    const mat = makeMat({
      map: tex, transparent, alphaTest,
      side: doubleSide ? T.DoubleSide : T.FrontSide,
      depthWrite: !transparent,
      polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1
    })
    if (!emissive) trackLit(mat, '#ffffff')
    const mesh = new T.Mesh(new T.PlaneGeometry(w, h), mat)
    mesh.renderOrder = renderOrder
    return {mesh, tex, mat, img}
  }

  // Pre-decode all 9 illustrated textures & props up front
  const [
    texSnacks, texCooler, texCounterWall, texSteamer, texBangkok,
    propPharmacy, propLaundry, propNoodleCart, propStreetlight
  ] = await Promise.all([
    loadTex('snacks', {w: 3.52, h: 1.66}),
    loadTex('cooler', {emissive: true, w: 4.95, h: 2.24}),
    loadTex('counter_wall', {w: 5.4, h: 2.45}),
    loadTex('steamer', {emissive: true, w: 0.56, h: 0.44}),
    loadTex('bangkok_street', {transparent: true, alphaTest: 0.01, w: 12.2, h: 6.86, renderOrder: 0}),
    loadTex('prop_pharmacy', {emissive: true, transparent: true, alphaTest: 0.05, w: 1.85, h: 0.73, renderOrder: 1}),
    loadTex('prop_laundry', {emissive: true, transparent: true, alphaTest: 0.05, w: 1.85, h: 0.72, renderOrder: 1}),
    loadTex('prop_noodle_cart', {transparent: true, alphaTest: 0.05, w: 2.1, h: 1.76, renderOrder: 1}),
    loadTex('prop_streetlight', {transparent: true, alphaTest: 0.05, w: 1.75, h: 4.0, renderOrder: 1}),
  ])

  const radialGrad = (g, w, h, rgb, a0, a1=0) => {
    const gr = g.createRadialGradient(w/2, h/2, 8, w/2, h/2, Math.max(w, h)*0.49)
    gr.addColorStop(0, `rgba(${rgb},${a0})`)
    gr.addColorStop(0.55, `rgba(${rgb},${a0*0.42})`)
    gr.addColorStop(1, `rgba(${rgb},${a1})`)
    g.fillStyle = gr
    g.fillRect(0, 0, w, h)
  }

  // ---- 1. T37-Grade Glossy Ceramic Tile Floor + Baked Fixture AO + Entrance Mat ----
  // Floor plane maps x ∈ [-3.1, 3.1] (u: 0..1), z ∈ [-4.6, 5.0] (v: 0=top/-4.6, 1=bottom/+5.0)
  const fx = x => ((x + 3.1) / 6.2) * 768
  const fz = z => ((z + 4.6) / 9.6) * 1152
  const floorObj = makeCanvasPlane(6.2, 9.6, 768, 1152, (g, w, h) => {
    const rng = seeded(101)
    g.fillStyle = '#c8d6d8'
    g.fillRect(0, 0, w, h)
    const cols = 10, rows = 15
    const tw = w / cols, th = h / rows
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const base = (r + c) % 2 === 0 ? [220, 229, 228] : [206, 217, 218]
        const j = Math.round((rng() - 0.5) * 7)
        const tg = g.createLinearGradient(c*tw, r*th, (c+1)*tw, (r+1)*th)
        tg.addColorStop(0, `rgb(${base[0]+j+5},${base[1]+j+5},${base[2]+j+5})`)
        tg.addColorStop(1, `rgb(${base[0]+j-4},${base[1]+j-4},${base[2]+j-3})`)
        g.fillStyle = tg
        g.fillRect(c*tw + 1.5, r*th + 1.5, tw - 3, th - 3)
        for (let s = 0; s < 5; s++) {
          g.fillStyle = rng() > 0.5 ? 'rgba(255,255,255,0.22)' : 'rgba(60,85,90,0.10)'
          g.fillRect(c*tw + 5 + rng()*(tw-10), r*th + 5 + rng()*(th-10), 3, 3)
        }
      }
    }
    // Crisp T37 ink-tinted grout lines
    g.strokeStyle = 'rgba(20, 48, 60, 0.30)'
    g.lineWidth = 2.2
    for (let c = 0; c <= cols; c++) { g.beginPath(); g.moveTo(c*tw, 0); g.lineTo(c*tw, h); g.stroke() }
    for (let r = 0; r <= rows; r++) { g.beginPath(); g.moveTo(0, r*th); g.lineTo(w, r*th); g.stroke() }
    // Subtle glossy aisle sheen strip (T37 polished floor feel)
    for (const ax of [-0.65, 1.92]) {
      const sh = g.createLinearGradient(fx(ax - 0.7), 0, fx(ax + 0.7), 0)
      sh.addColorStop(0, 'rgba(255,255,255,0)')
      sh.addColorStop(0.5, 'rgba(255,255,255,0.14)')
      sh.addColorStop(1, 'rgba(255,255,255,0)')
      g.fillStyle = sh; g.fillRect(fx(ax - 0.7), 0, fx(ax + 0.7) - fx(ax - 0.7), h)
    }
    // Baked ambient occlusion darkening along walls, counter, snack island & cooler
    const drawAO = (x0, z0, x1, z1, blurAlpha=0.38, pad=26) => {
      g.save()
      const cx0 = fx(x0), cy0 = fz(z0), cx1 = fx(x1), cy1 = fz(z1)
      g.shadowColor = `rgba(11, 28, 41, ${blurAlpha})`
      g.shadowBlur = pad
      g.fillStyle = 'rgba(11, 28, 41, 0.42)'
      g.fillRect(cx0, cy0, cx1 - cx0, cy1 - cy0)
      g.restore()
    }
    drawAO(-2.58, -1.78, -1.50, 1.58, 0.46, 30) // Counter
    drawAO(0.36, -1.45, 1.20, 2.16, 0.46, 30)   // Snack Island
    drawAO(2.68, -2.65, 3.10, 2.65, 0.42, 34)   // Beverage Cooler wall edge
    drawAO(-3.10, -4.60, 3.10, -4.18, 0.40, 24) // Storefront glass base
    // Foot-traffic scuff wear near sliding door
    const wear = g.createRadialGradient(fx(0), fz(-3.4), 10, fx(0), fz(-2.9), 180)
    wear.addColorStop(0, 'rgba(42, 58, 66, 0.24)')
    wear.addColorStop(1, 'rgba(42, 58, 66, 0)')
    g.fillStyle = wear; g.fillRect(0, 0, w, fz(-1.0))
    // Subtle safety threshold stripes
    g.fillStyle = 'rgba(17, 138, 98, 0.22)'
    g.fillRect(fx(-0.72), 0, fx(-0.56) - fx(-0.72), h)
    g.fillStyle = 'rgba(242, 180, 40, 0.46)'
    g.fillRect(fx(-2.2), fz(-4.06), fx(2.2) - fx(-2.2), 7)
  })
  floorObj.mesh.rotation.x = -Math.PI / 2
  floorObj.mesh.position.set(0, 0, 0.2)
  world.add(floorObj.mesh)

  const entranceMat = makeCanvasPlane(1.48, 0.68, 384, 176, (g, w, h) => {
    g.fillStyle = '#18242b'; g.fillRect(0, 0, w, h)
    g.strokeStyle = '#334854'; g.lineWidth = 10; g.strokeRect(8, 8, w-16, h-16)
    for (let y = 26; y < h - 22; y += 10) {
      g.fillStyle = 'rgba(255,255,255,0.06)'; g.fillRect(20, y, w-40, 3)
    }
    g.fillStyle = '#118a62'; g.fillRect(36, 36, w-72, h-72)
    g.fillStyle = '#f2f7f5'; g.font = 'bold 42px "Noto Sans Thai",sans-serif'
    g.textAlign = 'center'; g.textBaseline = 'middle'
    g.fillText('IN  /  OUT', w/2, h/2 + 2)
  })
  entranceMat.mesh.rotation.x = -Math.PI / 2
  entranceMat.mesh.position.set(0, 0.005, -3.80)
  world.add(entranceMat.mesh)

  // Dynamic Emissive Floor Reflection Planes
  function makeGlowPlane(w, d, drawFn) {
    return makeCanvasPlane(w, d, 256, 256, drawFn, {
      emissive: true, transparent: true, additive: true, renderOrder: 1
    })
  }
  const fluorRefls = []
  for (const x of [-0.72, 1.85]) {
    const r = makeGlowPlane(1.15, 7.8, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, w, 0)
      gr.addColorStop(0, 'rgba(255,252,232,0)')
      gr.addColorStop(0.5, 'rgba(240,252,255,0.95)')
      gr.addColorStop(1, 'rgba(255,252,232,0)')
      g.fillStyle = gr
      for (const y of [0.10, 0.34, 0.58, 0.82]) g.fillRect(0, h*(y - 0.075), w, h*0.15)
    })
    r.mesh.rotation.x = -Math.PI / 2
    r.mesh.position.set(x, 0.008, 0.1)
    r.mat.opacity = 0.16
    world.add(r.mesh)
    fluorRefls.push(r)
  }
  const coolerFloorGlow = makeGlowPlane(1.75, 5.4, (g, w, h) => {
    const gr = g.createLinearGradient(w, 0, 0, 0)
    gr.addColorStop(0, 'rgba(130, 232, 255, 0.95)')
    gr.addColorStop(0.45, 'rgba(130, 232, 255, 0.35)')
    gr.addColorStop(1, 'rgba(130, 232, 255, 0)')
    g.fillStyle = gr; g.fillRect(0, 0, w, h)
  })
  coolerFloorGlow.mesh.rotation.x = -Math.PI / 2
  coolerFloorGlow.mesh.position.set(1.94, 0.009, 0.0)
  coolerFloorGlow.mat.opacity = 0.28
  world.add(coolerFloorGlow.mesh)

  const steamerFloorGlow = makeGlowPlane(1.4, 1.4, (g, w, h) => radialGrad(g, w, h, '255,195,95', 0.85))
  steamerFloorGlow.mesh.rotation.x = -Math.PI / 2
  steamerFloorGlow.mesh.position.set(-1.18, 0.009, -1.22)
  steamerFloorGlow.mat.opacity = 0.24
  world.add(steamerFloorGlow.mesh)

  const exitFloorGlow = makeGlowPlane(2.7, 5.8, (g, w, h) => {
    const gr = g.createRadialGradient(w*0.5, h*0.18, 12, w*0.5, h*0.32, w*0.55)
    gr.addColorStop(0, 'rgba(255, 42, 48, 0.95)')
    gr.addColorStop(0.5, 'rgba(220, 22, 34, 0.38)')
    gr.addColorStop(1, 'rgba(180, 10, 20, 0)')
    g.fillStyle = gr; g.fillRect(0, 0, w, h)
  })
  exitFloorGlow.mesh.rotation.x = -Math.PI / 2
  exitFloorGlow.mesh.position.set(0, 0.010, -2.0)
  exitFloorGlow.mat.opacity = 0
  world.add(exitFloorGlow.mesh)

  const headlightFloor = makeGlowPlane(2.4, 6.2, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h)
    gr.addColorStop(0, 'rgba(255, 252, 232, 0.95)')
    gr.addColorStop(0.45, 'rgba(220, 240, 255, 0.45)')
    gr.addColorStop(1, 'rgba(200, 230, 255, 0)')
    g.fillStyle = gr
    g.beginPath()
    g.moveTo(w*0.30, 0); g.lineTo(w*0.70, 0)
    g.lineTo(w*0.98, h); g.lineTo(w*0.02, h); g.closePath(); g.fill()
  })
  headlightFloor.mesh.rotation.x = -Math.PI / 2
  headlightFloor.mesh.position.set(0, 0.011, -1.6)
  headlightFloor.mat.opacity = 0
  world.add(headlightFloor.mesh)

  // ---- 2. T37-Grade Acoustic Ceiling Grid + Walls + Illustrated Counter Back Wall ----
  const ceilPlane = makeCanvasPlane(6.2, 9.6, 768, 1152, (g, w, h) => {
    g.fillStyle = '#bdcdd0'; g.fillRect(0, 0, w, h)
    const cols = 8, rows = 12
    const tw = w / cols, th = h / rows
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        g.fillStyle = (r + c) % 2 === 0 ? '#c9d7d9' : '#c0cfd2'
        g.fillRect(c*tw + 3, r*th + 3, tw - 6, th - 6)
      }
    }
    // Crisp recessed ceiling T-bar grid
    g.strokeStyle = '#334d59'; g.lineWidth = 4
    for (let c = 0; c <= cols; c++) { g.beginPath(); g.moveTo(c*tw, 0); g.lineTo(c*tw, h); g.stroke() }
    for (let r = 0; r <= rows; r++) { g.beginPath(); g.moveTo(0, r*th); g.lineTo(w, r*th); g.stroke() }
    // Perimeter AO darkening matching T37
    const edgeAO = (x0, y0, x1, y1) => {
      const gr = g.createLinearGradient(x0, y0, x1, y1)
      gr.addColorStop(0, 'rgba(11, 28, 41, 0.36)')
      gr.addColorStop(1, 'rgba(11, 28, 41, 0)')
      return gr
    }
    g.fillStyle = edgeAO(0, 0, 120, 0); g.fillRect(0, 0, 120, h)
    g.fillStyle = edgeAO(w, 0, w-120, 0); g.fillRect(w-120, 0, 120, h)
    g.fillStyle = edgeAO(0, 0, 0, 120); g.fillRect(0, 0, w, 120)
    g.fillStyle = edgeAO(0, h, 0, h-120); g.fillRect(0, h-120, w, 120)
  })
  ceilPlane.mesh.rotation.x = Math.PI / 2
  ceilPlane.mesh.position.set(0, 3.39, 0.2)
  world.add(ceilPlane.mesh)

  // Walls
  block(0, 1.7, 5.05, 6.2, 3.4, 0.14, '#d8e0de', true) // Back wall
  block(-3.08, 1.7, 0.4, 0.16, 3.4, 9.4, '#d8e0de', true) // Left wall shell
  block(-2.98, 0.50, 0.4, 0.04, 1.0, 9.4, '#24585c', false) // Left wainscot
  block(3.08, 1.7, 0.4, 0.16, 3.4, 9.4, '#d2dcda', true) // Right wall shell
  // Recessed crown trim along ceiling-wall corners
  block(-2.98, 3.35, 0.2, 0.08, 0.10, 9.4, '#243c47', true)
  block(2.98, 3.35, 0.2, 0.08, 0.10, 9.4, '#243c47', true)

  // Illustrated Counter Back Wall (vertical oak wood slats + espresso machine + microwaves + cup dispensers!)
  texCounterWall.mesh.position.set(-2.985, 2.175, -1.0)
  texCounterWall.mesh.rotation.y = Math.PI / 2
  world.add(texCounterWall.mesh)

  // Recessed fluorescent ceiling troffers + glowing cyan-white bloom halos
  const ceilingLamps = []
  const lampHalos = []
  for (const z of [-2.8, -0.8, 1.2, 3.2]) {
    for (const x of [-1.25, 1.25]) {
      block(x, 3.35, z, 1.48, 0.07, 0.28, '#263e4a', true)
      const lampMat = makeMat({color: '#f7fdff'})
      const lamp = new T.Mesh(cubeGeo, lampMat)
      lamp.scale.set(1.36, 0.025, 0.18)
      lamp.position.set(x, 3.312, z)
      world.add(lamp)
      ceilingLamps.push(lampMat)

      const halo = makeGlowPlane(1.9, 0.72, (g, w, h) => radialGrad(g, w, h, '215,248,255', 0.58))
      halo.mesh.rotation.x = Math.PI / 2
      halo.mesh.position.set(x, 3.30, z)
      halo.mat.opacity = 0.42
      world.add(halo.mesh)
      lampHalos.push(halo)
    }
  }

  // ---- 3. Storefront Glass Wall (z = -4.2) + Brushed Steel Handles + Bangkok Street ----
  block(0, 3.05, -4.2, 6.2, 0.72, 0.18, '#19323f', true)
  ;['#118a62', '#f28c28', '#d93829'].forEach((col, idx) => {
    block(0, 2.52 - idx*0.095, -4.18, 6.0, 0.075, 0.04, col, false, true)
  })
  // Brushed dark-steel mullions
  for (const x of [-2.95, -1.35, -0.75, 0.75, 1.35, 2.95]) {
    block(x, 1.35, -4.2, 0.095, 2.7, 0.11, '#203743', true)
    block(x, 1.35, -4.14, 0.03, 2.66, 0.02, '#4f6d7a', false)
  }
  block(0, 0.14, -4.2, 6.0, 0.28, 0.1, '#263f4c', true)
  // Subtle recessed metallic edge trim on automatic sliding door panels (keeps center glass clear!)
  for (const hx of [-0.71, 0.71]) {
    block(hx, 1.25, -4.14, 0.028, 2.25, 0.03, '#8fa6b0', false)
  }

  const glassPane = makeCanvasPlane(5.9, 2.35, 512, 256, (g, w, h) => {
    g.fillStyle = 'rgba(180, 225, 240, 0.08)'
    g.fillRect(0, 0, w, h)
    g.fillStyle = 'rgba(255, 255, 255, 0.12)'
    g.beginPath(); g.moveTo(w*0.12, 0); g.lineTo(w*0.19, 0); g.lineTo(w*0.07, h); g.lineTo(0, h); g.fill()
    g.beginPath(); g.moveTo(w*0.66, 0); g.lineTo(w*0.71, 0); g.lineTo(w*0.59, h); g.lineTo(w*0.54, h); g.fill()
    g.fillStyle = 'rgba(255,255,255,0.28)'; g.fillRect(w*0.39, h*0.78, w*0.22, 4)
    g.fillStyle = 'rgba(255,255,255,0.72)'; g.font = 'bold 11px "Noto Sans Thai",sans-serif'
    g.textAlign = 'center'; g.fillText('AUTO DOOR', w*0.5, h*0.75)
  }, {emissive: true, transparent: true, renderOrder: 5})
  glassPane.mesh.position.set(0, 1.35, -4.16)
  world.add(glassPane.mesh)

  const glassGlare = makeGlowPlane(2.0, 2.3, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, 0)
    gr.addColorStop(0, 'rgba(255,250,220,0)')
    gr.addColorStop(0.5, 'rgba(255,252,235,0.9)')
    gr.addColorStop(1, 'rgba(255,250,220,0)')
    g.fillStyle = gr; g.fillRect(0, 0, w, h)
  })
  glassGlare.mesh.position.set(0, 1.35, -4.14)
  glassGlare.mesh.renderOrder = 6
  glassGlare.mat.opacity = 0
  world.add(glassGlare.mesh)

  // Interior Header Sign & EXIT Box
  const martSign = makeCanvasPlane(2.7, 0.44, 768, 128, (g, w, h) => {
    g.fillStyle = '#0f2c3a'; g.fillRect(0, 0, w, h)
    g.fillStyle = '#118a62'; g.fillRect(0, 0, w, 12)
    g.fillStyle = '#f28c28'; g.fillRect(0, 12, w, 8)
    g.fillStyle = '#d93829'; g.fillRect(0, h-10, w, 10)
    g.fillStyle = '#ffffff'; g.font = 'bold 54px "Noto Sans Thai",sans-serif'
    g.textAlign = 'center'; g.fillText('24 MART · สาขาอโศก', w/2, 82)
  }, {emissive: true})
  martSign.mesh.position.set(0, 3.04, -4.09)
  world.add(martSign.mesh)

  block(0, 2.74, -4.08, 0.72, 0.24, 0.1, '#1a1f24', true)
  const exitSign = makeCanvasPlane(0.66, 0.19, 256, 80, (g, w, h) => {
    g.fillStyle = '#c81d25'; g.fillRect(0, 0, w, h)
    g.fillStyle = '#fff3f3'; g.font = 'bold 42px "Noto Sans Thai",sans-serif'
    g.textAlign = 'center'; g.fillText('ทางออก EXIT', w/2, 54)
  }, {emissive: true})
  exitSign.mesh.position.set(0, 2.74, -4.02)
  world.add(exitSign.mesh)

  // Outdoor sidewalk strip & painted asphalt
  const sidewalk = makeCanvasPlane(16, 4.4, 512, 160, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h)
    gr.addColorStop(0, '#72808a'); gr.addColorStop(0.55, '#596770'); gr.addColorStop(1, '#39434c')
    g.fillStyle = gr; g.fillRect(0, 0, w, h)
    // Concrete sidewalk slabs
    g.strokeStyle = 'rgba(11,28,41,0.35)'; g.lineWidth = 3
    for (let x = 0; x <= w; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h*0.62); g.stroke() }
    for (let x = 0; x < w; x += 64) {
      g.fillStyle = (x / 64) % 2 === 0 ? '#c93c33' : '#e8e8e0'
      g.fillRect(x, h*0.58, 64, 12)
    }
  })
  sidewalk.mesh.rotation.x = -Math.PI / 2
  sidewalk.mesh.position.set(0, -0.005, -6.3)
  world.add(sidewalk.mesh)

  // Back dynamic sky plane (z = -15.5) with clouds/stars + passing car headlight beams
  const skyBackdrop = makeCanvasPlane(28, 12, 1024, 448, () => {}, {emissive: true, renderOrder: -2})
  skyBackdrop.mesh.position.set(0, 3.8, -15.5)
  world.add(skyBackdrop.mesh)

  // Illustrated T34 Bangkok Shophouses (keyed transparent sky!)
  texBangkok.mesh.position.set(0, 2.55, -12.5)
  world.add(texBangkok.mesh)

  // 4 Real Existing F3 Props from props_library mounted outside the glass!
  propPharmacy.mesh.position.set(-2.05, 1.98, -10.8)
  world.add(propPharmacy.mesh)

  propLaundry.mesh.position.set(2.15, 2.02, -10.8)
  world.add(propLaundry.mesh)

  propNoodleCart.mesh.position.set(-2.45, 0.88, -6.70)
  world.add(propNoodleCart.mesh)

  propStreetlight.mesh.position.set(2.45, 1.98, -7.50)
  world.add(propStreetlight.mesh)

  // Warm streetlamp halo glowing around F3 streetlight pole at dusk/night
  const streetLampHalo = makeGlowPlane(2.4, 2.4, (g, w, h) => radialGrad(g, w, h, '255,214,132', 0.88))
  streetLampHalo.mesh.position.set(2.05, 3.10, -7.42)
  streetLampHalo.mesh.renderOrder = 2
  streetLampHalo.mat.opacity = 0
  world.add(streetLampHalo.mesh)

  // Subtle glowing warm window accents on shophouses at dusk/night
  const nightWinGlows = makeCanvasPlane(12.2, 6.86, 610, 343, (g, w, h) => {
    const rng = seeded(808)
    // Paint glowing warm/cool panes aligned roughly with 2nd/3rd floors of bangkok_street
    for (let floor = 0; floor < 2; floor++) {
      const y = floor === 0 ? h * 0.42 : h * 0.57
      for (let bx = 26; bx < w - 40; bx += 72) {
        if (rng() < 0.35) continue
        g.fillStyle = rng() > 0.35 ? 'rgba(255, 206, 118, 0.78)' : 'rgba(138, 224, 255, 0.65)'
        g.fillRect(bx, y, 32, 22)
      }
    }
  }, {emissive: true, transparent: true, additive: true, renderOrder: 0})
  nightWinGlows.mesh.position.set(0, 2.55, -12.42)
  nightWinGlows.mat.opacity = 0
  world.add(nightWinGlows.mesh)

  function carStateAt(f) {
    let car1 = null
    if (f >= 192 && f <= 216) {
      const u = (f - 192) / 24
      car1 = {u, xWorld: lerp(-9, 9, u), dir: 1, alpha: Math.sin(u * Math.PI)}
    }
    let car2 = null
    if (f >= 236 && f <= 260) {
      const u = (f - 236) / 24
      car2 = {u, xWorld: lerp(9, -9, u), dir: -1, alpha: Math.sin(u * Math.PI)}
    }
    return {car1, car2}
  }

  function drawSkyAndRoad(dayT, nightAmt, cars) {
    const g = skyBackdrop.ctx, w = 1024, h = 448
    const skyTop = dayT < 0.5
      ? lerpColor('#2d7ec9', '#4a2666', dayT * 2)
      : lerpColor('#4a2666', '#060a16', (dayT - 0.5) * 2)
    const skyBot = dayT < 0.5
      ? lerpColor('#c2e8ff', '#ff8040', dayT * 2)
      : lerpColor('#ff8040', '#162038', (dayT - 0.5) * 2)
    const grad = g.createLinearGradient(0, 0, 0, h * 0.78)
    grad.addColorStop(0, '#' + skyTop.getHexString())
    grad.addColorStop(1, '#' + skyBot.getHexString())
    g.fillStyle = grad; g.fillRect(0, 0, w, h)

    // Subtle stars at night
    if (nightAmt > 0.25) {
      const rng = seeded(909)
      g.fillStyle = `rgba(255,250,235,${(clamp((nightAmt - 0.25) * 1.2) * 0.75).toFixed(3)})`
      for (let i = 0; i < 42; i++) {
        g.fillRect(rng() * w, rng() * h * 0.52, 2 + (i % 2), 2 + (i % 2))
      }
    }
    // Lower dark street wash behind road gap
    g.fillStyle = '#' + lerpColor('#4a5660', '#0a1019', clamp(dayT * 1.2)).getHexString()
    g.fillRect(0, h * 0.78, w, h * 0.22)

    const drawCarPass = (car, isCold) => {
      if (!car) return
      const cx = (car.xWorld / 28 + 0.5) * w
      const cy = h * 0.80
      const dir = car.dir
      const cone = g.createLinearGradient(cx, cy, cx + dir * 240, cy)
      cone.addColorStop(0, isCold ? `rgba(235,248,255,${(0.95*car.alpha).toFixed(3)})` : `rgba(255,244,200,${(0.90*car.alpha).toFixed(3)})`)
      cone.addColorStop(1, 'rgba(255,255,255,0)')
      g.fillStyle = cone
      g.beginPath()
      g.moveTo(cx, cy - 22); g.lineTo(cx + dir*240, cy - 90)
      g.lineTo(cx + dir*240, cy + 54); g.lineTo(cx, cy + 22); g.closePath(); g.fill()
      if (isCold) {
        const tx = cx - dir * 88
        const tl = g.createRadialGradient(tx, cy, 2, tx, cy, 42)
        tl.addColorStop(0, `rgba(255,40,45,${(0.85*car.alpha).toFixed(3)})`)
        tl.addColorStop(1, 'rgba(255,20,30,0)')
        g.fillStyle = tl; g.beginPath(); g.arc(tx, cy, 42, 0, Math.PI*2); g.fill()
      }
    }
    drawCarPass(cars.car1, false)
    drawCarPass(cars.car2, true)
    skyBackdrop.tex.needsUpdate = true
  }

  // ---- 4. Cel-Shaded Checkout Counter + Illustrated Salapao Steamer + News Screen ----
  // Counter body & painted cel-shaded front/rear panels (T37 overhang shadow + brushed kickplate)
  block(-2.05, 0.48, -0.1, 1.05, 0.96, 3.3, '#d7e0de', true)
  block(-2.05, 0.98, -0.1, 1.14, 0.08, 3.4, '#1e4a50', true)
  const counterFront = makeCanvasPlane(3.30, 0.96, 768, 256, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h)
    gr.addColorStop(0, '#c8d6d4'); gr.addColorStop(0.25, '#e8efec'); gr.addColorStop(1, '#bcc9c9')
    g.fillStyle = gr; g.fillRect(0, 0, w, h)
    // Green/orange/coral convenience stripes with subtle sheen
    g.fillStyle = '#118a62'; g.fillRect(14, 24, w - 28, h - 86)
    g.fillStyle = 'rgba(255,255,255,0.12)'; g.fillRect(14, 24, w - 28, 32)
    g.fillStyle = '#f28c28'; g.fillRect(14, h - 62, w - 28, 22)
    g.fillStyle = '#d93829'; g.fillRect(14, h - 40, w - 28, 12)
    // Vertical cabinet seam lines
    g.strokeStyle = 'rgba(11,28,41,0.35)'; g.lineWidth = 4
    for (let x = w / 3; x < w - 10; x += w / 3) {
      g.beginPath(); g.moveTo(x, 20); g.lineTo(x, h - 28); g.stroke()
    }
    // Overhang drop shadow right under counter top
    const oh = g.createLinearGradient(0, 0, 0, 34)
    oh.addColorStop(0, 'rgba(11, 28, 41, 0.50)'); oh.addColorStop(1, 'rgba(11, 28, 41, 0)')
    g.fillStyle = oh; g.fillRect(0, 0, w, 34)
    // Brushed metallic kickplate at bottom
    const kp = g.createLinearGradient(0, h - 24, 0, h)
    kp.addColorStop(0, '#5a727c'); kp.addColorStop(0.5, '#3b4e57'); kp.addColorStop(1, '#26363e')
    g.fillStyle = kp; g.fillRect(0, h - 24, w, 24)
    g.strokeStyle = ink; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6)
  })
  counterFront.mesh.position.set(-1.518, 0.48, -0.1)
  counterFront.mesh.rotation.y = Math.PI / 2
  world.add(counterFront.mesh)

  // Illustrated Salapao Steamed-Bun Warming Cabinet (textures.steamer on front & rear!)
  block(-1.98, 1.24, -1.22, 0.52, 0.43, 0.55, '#b83226', true)
  texSteamer.mesh.position.set(-1.714, 1.24, -1.22)
  texSteamer.mesh.rotation.y = Math.PI / 2
  world.add(texSteamer.mesh)
  const steamerRear = texSteamer.mesh.clone()
  steamerRear.position.set(-1.98, 1.24, -0.942)
  steamerRear.rotation.y = 0
  world.add(steamerRear)

  // Rising steam puffs above steamed-bun cabinet
  const steamPuffs = []
  for (let i = 0; i < 6; i++) {
    const p = makeCanvasPlane(0.28, 0.28, 64, 64, (g, w, h) => radialGrad(g, w, h, '255,255,250', 0.62),
      {emissive: true, transparent: true, renderOrder: 3})
    p.mesh.rotation.y = Math.PI / 2
    world.add(p.mesh)
    steamPuffs.push(p)
  }

  // POS barcode scanner & cup dispenser on counter
  block(-1.72, 1.07, 0.28, 0.14, 0.10, 0.14, '#1b2b34', true)
  block(-1.68, 1.15, 0.28, 0.10, 0.08, 0.18, '#2b404c', true)
  block(-1.95, 1.18, 0.96, 0.24, 0.34, 0.36, '#143642', true)
  block(-1.82, 1.24, 0.88, 0.08, 0.16, 0.08, '#f5f5ef', true)
  block(-1.82, 1.22, 1.04, 0.08, 0.14, 0.08, '#f5e0c0', true)

  // POS Monitor + Counter Promo / Breaking News Display
  block(-2.05, 1.22, -0.45, 0.28, 0.42, 0.62, '#1b2b34', true)
  const newsScreen = makeCanvasPlane(0.56, 0.34, 512, 310, () => {}, {emissive: true})
  newsScreen.mesh.position.set(-1.89, 1.25, -0.45)
  newsScreen.mesh.rotation.y = Math.PI / 2
  world.add(newsScreen.mesh)

  function updateNewsScreen(isAlert, pulse, f) {
    const g = newsScreen.ctx, w = 512, h = 310
    if (!isAlert) {
      g.fillStyle = '#118a62'; g.fillRect(0, 0, w, h)
      g.fillStyle = '#ffe066'; g.fillRect(0, 0, w, 74)
      g.fillStyle = '#0f2c3a'; g.font = 'bold 42px "Noto Sans Thai",sans-serif'; g.textAlign = 'center'
      g.fillText('โปรเช้าสุดคุ้ม!', w/2, 52)
      g.fillStyle = '#ffffff'; g.font = 'bold 52px "Noto Sans Thai",sans-serif'
      g.fillText('กาแฟ + ซาลาเปา', w/2, 162)
      g.fillStyle = '#ffd166'; g.font = 'bold 76px "Noto Sans Thai",sans-serif'
      g.fillText('25.-', w/2, 256)
    } else {
      g.fillStyle = pulse > 0.5 ? '#a8121e' : '#7a0d16'
      g.fillRect(0, 0, w, h)
      g.fillStyle = '#ffd166'; g.fillRect(0, 0, w, 72)
      g.fillStyle = '#1a0808'; g.font = 'bold 38px "Noto Sans Thai",sans-serif'; g.textAlign = 'left'
      g.fillText('⚠ ข่าวด่วน · ALERT', 20, 50)
      g.fillStyle = '#a8121e'; g.fillRect(w - 118, 14, 102, 44)
      g.fillStyle = '#ffffff'; g.font = 'bold 28px monospace'; g.textAlign = 'center'
      g.fillText('17:45', w - 67, 45)
      g.fillStyle = '#ffffff'; g.font = 'bold 46px "Noto Sans Thai",sans-serif'; g.textAlign = 'center'
      g.fillText('ปิดสถานีอโศกชั่วคราว', w/2, 152)
      g.fillStyle = '#ffccd5'; g.font = 'bold 31px "Noto Sans Thai",sans-serif'
      g.fillText('พบเหตุผิดปกติในขบวนรถไฟ', w/2, 206)
      g.fillStyle = '#140608'; g.fillRect(0, h - 56, w, 56)
      g.fillStyle = '#ffd166'; g.fillRect(0, h - 56, w, 4)
      const tickerText = 'โปรดอยู่ในอาคารและล็อกประตูทุกบาน  •  หลีกเลี่ยงจุดรวมตัว  •  ติดตามประกาศฉุกเฉิน  •  '
      g.font = 'bold 26px "Noto Sans Thai",sans-serif'; g.textAlign = 'left'
      g.fillStyle = '#ffe8a3'
      const scrollX = -((f * 5.2) % 920)
      g.fillText(tickerText + tickerText, scrollX + 16, h - 18)
    }
    newsScreen.tex.needsUpdate = true
  }

  // Overhead Counter Sign
  block(-2.05, 2.75, -0.1, 0.14, 0.42, 2.4, '#143642', true)
  const cashierSign = makeCanvasPlane(2.3, 0.36, 768, 128, (g, w, h) => {
    g.fillStyle = '#143642'; g.fillRect(0, 0, w, h)
    g.fillStyle = '#f28c28'; g.fillRect(0, h-12, w, 12)
    g.fillStyle = '#ffffff'; g.font = 'bold 52px "Noto Sans Thai",sans-serif'; g.textAlign = 'center'
    g.fillText('จุดชำระเงิน  ·  CASHIER', w/2, 78)
  })
  cashierSign.mesh.position.set(-1.97, 2.75, -0.1)
  cashierSign.mesh.rotation.y = Math.PI / 2
  world.add(cashierSign.mesh)

  // ---- 5. Animated Wall Clock with Circular Drop Shadow over Wood-Slat Wall ----
  const clockShadow = makeCanvasPlane(0.92, 0.92, 128, 128, (g, w, h) => radialGrad(g, w, h, '11,22,30', 0.62),
    {transparent: true, renderOrder: 1})
  clockShadow.mesh.position.set(-2.968, 2.38, -1.67)
  clockShadow.mesh.rotation.y = Math.PI / 2
  world.add(clockShadow.mesh)

  const clockObj = makeCanvasPlane(0.76, 0.76, 512, 512, () => {}, {transparent: true, renderOrder: 2})
  clockObj.mesh.position.set(-2.95, 2.42, -1.65)
  clockObj.mesh.rotation.y = Math.PI / 2
  world.add(clockObj.mesh)

  function drawClock(hoursFloat, spinAmt) {
    const g = clockObj.ctx, w = 512, cx = 256, cy = 256, r = 228
    g.clearRect(0, 0, w, w)
    g.fillStyle = '#18303b'; g.beginPath(); g.arc(cx, cy, r + 18, 0, Math.PI*2); g.fill()
    g.fillStyle = '#f9faf5'; g.beginPath(); g.arc(cx, cy, r, 0, Math.PI*2); g.fill()
    g.strokeStyle = '#0b1c29'; g.lineWidth = 8; g.beginPath(); g.arc(cx, cy, r, 0, Math.PI*2); g.stroke()
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2 - Math.PI / 2
      g.strokeStyle = i % 3 === 0 ? '#0b1c29' : '#6c7c85'
      g.lineWidth = i % 3 === 0 ? 10 : 5
      g.beginPath()
      g.moveTo(cx + Math.cos(a)*(r-32), cy + Math.sin(a)*(r-32))
      g.lineTo(cx + Math.cos(a)*(r-10), cy + Math.sin(a)*(r-10))
      g.stroke()
    }
    g.fillStyle = '#143642'; g.font = 'bold 42px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'
    ;[['12',0,-162],['3',162,0],['6',0,162],['9',-162,0]].forEach(([t,dx,dy])=>g.fillText(t,cx+dx,cy+dy))
    const hh = Math.floor(hoursFloat) % 24
    const mm = Math.floor((hoursFloat - Math.floor(hoursFloat)) * 60)
    const hhStr = String(hh).padStart(2,'0') + ':' + String(mm).padStart(2,'0')
    g.fillStyle = hh >= 20 ? '#c81d25' : (hh >= 17 ? '#e07020' : '#118a62')
    g.fillRect(cx - 72, cy + 56, 144, 46)
    g.fillStyle = '#ffffff'; g.font = 'bold 34px monospace'; g.fillText(hhStr, cx, cy + 80)

    const hAng = ((hoursFloat % 12) / 12) * Math.PI * 2 - Math.PI / 2
    const mAng = ((hoursFloat % 1)) * Math.PI * 2 - Math.PI / 2
    if (spinAmt > 0.05) {
      for (let t = 1; t <= 6; t++) {
        const ta = mAng - t * 0.22 * spinAmt
        g.strokeStyle = `rgba(217, 56, 41, ${((0.36 * (1 - t/7)) * spinAmt).toFixed(3)})`
        g.lineWidth = 10 - t; g.lineCap = 'round'
        g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(ta)*164, cy + Math.sin(ta)*164); g.stroke()
      }
      g.strokeStyle = `rgba(242, 140, 40, ${(0.28 * spinAmt).toFixed(3)})`
      g.lineWidth = 18; g.beginPath(); g.arc(cx, cy, 130, mAng - 1.35*spinAmt, mAng); g.stroke()
    }
    g.strokeStyle = '#0b1c29'; g.lineWidth = 16; g.lineCap = 'round'
    g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(hAng)*118, cy + Math.sin(hAng)*118); g.stroke()
    g.strokeStyle = '#d93829'; g.lineWidth = 10
    g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(mAng)*168, cy + Math.sin(mAng)*168); g.stroke()
    g.fillStyle = '#0b1c29'; g.beginPath(); g.arc(cx, cy, 14, 0, Math.PI*2); g.fill()
    clockObj.tex.needsUpdate = true
  }

  // ---- 6. Illustrated Snack Gondola + 3D Shelf Lips + End-Caps + FIXED Wobbler ----
  block(0.78, 0.86, 0.35, 0.78, 1.72, 3.55, '#c6d0d2', true)
  block(0.78, 1.76, 0.35, 0.84, 0.10, 3.62, '#118a62', true)
  // Dark recessed top fascia trim strip
  block(0.78, 1.70, 0.35, 0.82, 0.03, 3.58, '#173842', false)

  // Map illustrated snacks plate onto both sides of the gondola
  texSnacks.mesh.position.set(0.384, 0.86, 0.35)
  texSnacks.mesh.rotation.y = -Math.PI / 2
  world.add(texSnacks.mesh)

  const shelfRight = texSnacks.mesh.clone()
  shelfRight.position.set(1.176, 0.86, 0.35)
  shelfRight.rotation.y = Math.PI / 2
  world.add(shelfRight)

  // 5 real 3D protruding metallic shelf lips per side for true parallax & edge depth!
  for (const ry of [0.09, 0.41, 0.74, 1.07, 1.38]) {
    block(0.366, ry, 0.35, 0.036, 0.026, 3.52, '#cfd8dc', true)
    block(1.194, ry, 0.35, 0.036, 0.026, 3.52, '#cfd8dc', true)
  }

  // Upgraded End-Cap Displays using cropped illustrated snacks texture + beveled header!
  function drawEndCap(g, w, h, title, price, bgHex, srcXFrac) {
    g.fillStyle = '#d8e2e0'; g.fillRect(0, 0, w, h)
    const img = loadedImages.snacks
    if (img) {
      const sw = img.width * 0.32
      const sx = img.width * srcXFrac
      g.drawImage(img, sx, img.height * 0.08, sw, img.height * 0.88, 10, 88, w - 20, h - 166)
    }
    // Beveled header banner
    const hg = g.createLinearGradient(0, 0, 0, 84)
    hg.addColorStop(0, bgHex); hg.addColorStop(1, '#10242c')
    g.fillStyle = hg; g.fillRect(0, 0, w, 84)
    g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(0, 0, w, 12)
    g.fillStyle = '#ffe066'; g.font = 'bold 34px "Noto Sans Thai",sans-serif'; g.textAlign = 'center'
    g.fillText(title, w/2, 54)
    // Price plate footer
    g.fillStyle = '#142b36'; g.fillRect(0, h - 78, w, 78)
    g.fillStyle = '#c83e32'; g.fillRect(28, h - 66, w - 56, 52)
    g.fillStyle = '#fff9d6'; g.font = 'bold 34px "Noto Sans Thai",sans-serif'
    g.fillText(price, w/2, h - 29)
    g.strokeStyle = ink; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8)
  }
  const endCapFront = makeCanvasPlane(0.76, 1.66, 256, 512, (g,w,h)=>drawEndCap(g,w,h,'ขนมสุดฮิต','20.-','#d93829',0.02))
  endCapFront.mesh.position.set(0.78, 0.86, -1.435)
  endCapFront.mesh.rotation.y = Math.PI
  world.add(endCapFront.mesh)

  const endCapRear = makeCanvasPlane(0.76, 1.66, 256, 512, (g,w,h)=>drawEndCap(g,w,h,'บะหมี่แพ็ก','39.-','#118a62',0.34))
  endCapRear.mesh.position.set(0.78, 0.86, 2.135)
  world.add(endCapRear.mesh)

  // FIXED "1 แถม 1" wobbler: rear half of shelf at (0.24, 1.44, 1.48), width 0.22 (right edge 0.35 < 0.38!)
  // Connected physically with dark-metal wire arm, yaw flutter only — zero clipping, zero zombie overlap!
  block(0.365, 1.44, 1.48, 0.05, 0.012, 0.012, '#1b2b34', false)
  const wobbler = makeCanvasPlane(0.22, 0.16, 176, 128, (g, w, h) => {
    g.fillStyle = '#d92828'; g.beginPath(); g.ellipse(w/2, h/2, w*0.47, h*0.44, 0, 0, Math.PI*2); g.fill()
    g.strokeStyle = '#ffe066'; g.lineWidth = 6; g.stroke()
    g.fillStyle = '#ffe066'; g.font = 'bold 34px "Noto Sans Thai",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'
    g.fillText('1 แถม 1', w/2, h/2 + 2)
  }, {transparent: true, doubleSide: true})
  wobbler.mesh.position.set(0.24, 1.44, 1.48)
  world.add(wobbler.mesh)

  // ---- 7. Recessed 4-Door Beverage Cooler w/ 3D Brushed-Steel Mullions & Handles ----
  block(2.92, 1.18, 0.0, 0.30, 2.40, 5.16, '#1a2f3a', true)
  texCooler.mesh.position.set(2.76, 1.18, 0.0)
  texCooler.mesh.rotation.y = -Math.PI / 2
  world.add(texCooler.mesh)

  // 3D brushed-steel outer cabinet frame (keeps illustrated door mullions & handles spotless!)
  block(2.71, 2.34, 0.0, 0.12, 0.10, 5.06, '#3a505c', true) // Top rail
  block(2.71, 0.04, 0.0, 0.12, 0.08, 5.06, '#2a3d47', true) // Bottom kickplate
  for (const mz of [-2.48, 2.48]) {
    block(2.70, 1.18, mz, 0.10, 2.30, 0.07, '#3b515e', true)
  }

  // ---- 8. Volumetric Sunbeams & 70 Deterministic Floating Dust Motes ----
  const sunbeamMat = makeMat({
    color: '#fff2cc', transparent: true, opacity: 0.16,
    side: T.DoubleSide, depthWrite: false, blending: T.AdditiveBlending
  })
  const sunbeams = []
  for (const bx of [-1.4, 0.0, 1.4]) {
    const beam = new T.Mesh(new T.PlaneGeometry(1.15, 4.8), sunbeamMat)
    beam.position.set(bx, 1.25, -2.2)
    beam.rotation.x = -0.62; beam.rotation.y = 0.22; beam.renderOrder = 4
    world.add(beam)
    sunbeams.push(beam)
  }

  const dustCount = 70
  const dustBase = []
  const dustRng = seeded(777)
  const dustPositions = new Float32Array(dustCount * 3)
  for (let i = 0; i < dustCount; i++) {
    dustBase.push({
      x: lerp(-2.2, 2.2, dustRng()), y: lerp(0.4, 2.8, dustRng()), z: lerp(-3.8, 0.8, dustRng()),
      sx: (dustRng() - 0.5) * 0.18, sy: 0.06 + dustRng() * 0.10, ph: dustRng() * Math.PI * 2,
    })
  }
  const dustGeo = new T.BufferGeometry()
  dustGeo.setAttribute('position', new T.BufferAttribute(dustPositions, 3))
  const dustMat = new T.PointsMaterial({
    color: '#ffe9b0', size: 0.032, transparent: true, opacity: 0.55,
    depthWrite: false, blending: T.AdditiveBlending, sizeAttenuation: true
  })
  const dustPoints = new T.Points(dustGeo, dustMat)
  dustPoints.renderOrder = 6
  world.add(dustPoints)

  // ---- 9. Expanded Cast & Real P9 Zombies ----
  const W = 512, X = 256, density = 1.325
  function viewOf(yaw, dx, dz) {
    const bearing = Math.atan2(dx, dz) * 180 / Math.PI
    return 45 * (Math.floor((yaw - bearing + 742.5) / 45) % 8)
  }
  function bleed(image) {
    const d = image.data
    let top = W, bottom = -1
    for (let i = 3; i < d.length; i += 4) {
      if (!d[i]) continue
      const y = (i / 4 / W) | 0
      if (y < top) top = y
      if (y > bottom) bottom = y
      if (d[i] < 32) continue
      for (const j of [i-4, i+4, i-4*W, i+4*W]) {
        if (d[j] === 0) { d[j-3]=d[i-3]; d[j-2]=d[i-2]; d[j-1]=d[i-1] }
      }
    }
    return {top, bottom}
  }
  function bindActor(cfg) {
    const Y = 455
    const src = document.createElement('canvas')
    src.width = src.height = W
    const g = src.getContext('2d', {alpha: true, willReadFrequently: true})
    const tex = new T.CanvasTexture(src)
    tex.colorSpace = T.SRGBColorSpace
    tex.generateMipmaps = false
    tex.minFilter = T.LinearFilter
    tex.premultiplyAlpha = false
    const mat = makeMat({map: tex, transparent: true, alphaTest: 0.001, depthTest: true, depthWrite: false})
    if (!cfg.outdoorZombie) trackLit(mat, '#ffffff')
    const stand = new T.Mesh(new T.PlaneGeometry(1, 1), mat)
    stand.renderOrder = cfg.outdoorZombie ? 2 : 3
    world.add(stand)

    const shadow = new T.Mesh(new T.CircleGeometry(0.28, 24), makeMat({
      color: '#06111a', transparent: true, opacity: 0.44, depthWrite: false,
      polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2
    }))
    shadow.rotation.x = -Math.PI / 2
    world.add(shadow)

    let lastKey = '', lastBounds = null
    function paint(motion, view, face, t, u) {
      const fEff = cfg.zombie ? 'infected' : face
      const uBucket = Math.round(clamp(u) * 24)
      const tBucket = (motion === 'walk' || motion === 'stagger' || motion === 'lunge')
        ? Math.round(t * 24) : Math.round(t * 4)
      const key = `${motion}|${view}|${fEff}|${tBucket}|${uBucket}`
      if (key === lastKey && lastBounds) return lastBounds
      lastKey = key
      g.setTransform(1, 0, 0, 1, 0, 0)
      g.clearRect(0, 0, W, W)
      g.setTransform(density, 0, 0, density, X, Y)
      g.lineJoin = g.lineCap = 'round'
      P9.draw(g, {
        pair: cfg.pair, rig: 'p9', motion, angle: view,
        face: fEff, phase: 0, turn: 0, zombie: !!cfg.zombie
      }, t, clamp(u))
      const image = g.getImageData(0, 0, W, W)
      lastBounds = bleed(image)
      tex.image = image
      tex.needsUpdate = true
      return lastBounds
    }
    const ref = paint('idle', 0, 'happy', 0, 0)
    const metresPerPx = cfg.height / (ref.bottom - ref.top + 1)
    stand.scale.setScalar(metresPerPx * W)

    return {
      mat,
      update(f, eye, {at, yaw, motion, face='happy', u=0, visible=true}) {
        stand.visible = visible
        shadow.visible = visible
        if (!visible) return
        const [ax, ay, az] = at
        const dx = eye[0] - ax, dz = eye[2] - az
        const view = viewOf(yaw, dx, dz)
        const bounds = paint(motion, view, face, f / 24, u)
        const anchor = bounds.bottom + 1
        stand.rotation.y = Math.atan2(dx, dz)
        stand.position.set(ax, ay, az)
        const vtx = stand.geometry.attributes.position
        for (let i = 0; i < 4; i++) vtx.setY(i, anchor / W - (i >= 2 ? 1 : 0))
        vtx.needsUpdate = true
        stand.geometry.computeBoundingSphere()
        shadow.position.set(ax, 0.006, az)
      }
    }
  }

  const cashier   = bindActor({pair: '03/03A', height: 1.66})
  const customer1 = bindActor({pair: '01/01A', height: 1.72})
  const customer2 = bindActor({pair: '04/04A', height: 1.64})
  const zombie1   = bindActor({pair: '05/Z05', height: 1.78, zombie: true, outdoorZombie: true})
  const zombie2   = bindActor({pair: '08/Z08', height: 1.74, zombie: true, outdoorZombie: true})
  const zombie3   = bindActor({pair: '02/Z02', height: 1.70, zombie: true, outdoorZombie: true})

  // ---- 10. Snappy Reels Camera Choreography (336f = 14s) ----
  function cameraParamsAt(f) {
    let eye, tgt, fov
    if (f <= 58) {
      const k = easeInOutCubic(f / 58)
      eye = [lerp(1.65, -0.35, k), lerp(2.05, 1.54, k), lerp(3.65, 1.15, k)]
      tgt = [lerp(-0.45, -1.55, k), lerp(1.35, 1.38, k), lerp(-1.6, -0.55, k)]
      fov = lerp(45, 38, k)
    } else if (f <= 94) {
      const k = easeInOutCubic((f - 58) / 36)
      const cx = -1.45, cz = -0.45
      const a0 = Math.atan2(1.15 - cz, -0.35 - cx)
      const a1 = Math.atan2(-1.55 - cz, -0.32 - cx)
      const ang = lerp(a0, a1, k)
      const r = lerp(1.94, 1.66, Math.sin(k * Math.PI))
      eye = [cx + Math.cos(ang) * r, lerp(1.54, 1.56, k) - 0.04*Math.sin(k*Math.PI), cz + Math.sin(ang) * r]
      tgt = [-1.85, 1.34, -0.55]
      fov = lerp(41, 40, k)
    } else if (f <= 106) {
      const k = easeWhip((f - 94) / 12)
      eye = [lerp(-0.32, -0.72, k), lerp(1.56, 2.38, k), lerp(-1.55, -1.55, k)]
      tgt = [lerp(-1.85, -2.95, k), lerp(1.34, 2.42, k), lerp(-0.55, -1.65, k)]
      fov = lerp(40, 33, k)
    } else if (f <= 134) {
      const k = easeInOutCubic((f - 106) / 28)
      eye = [lerp(-0.72, -0.76, k), 2.38, -1.55]
      tgt = [-2.95, 2.42, -1.65]
      fov = lerp(33, 30, k)
    } else if (f <= 144) {
      const k = easeWhip((f - 134) / 10)
      eye = [lerp(-0.76, -0.10, k), lerp(2.38, 1.44, k), lerp(-1.55, -0.50, k)]
      tgt = [lerp(-2.95, -1.92, k), lerp(2.42, 1.30, k), lerp(-1.65, -0.45, k)]
      fov = lerp(30, 38, k)
    } else if (f <= 174) {
      const k = easeInOutCubic((f - 144) / 30)
      eye = [lerp(-0.10, -0.16, k), 1.44, -0.50]
      tgt = [-1.92, 1.30, -0.45]
      fov = lerp(38, 35, k)
    } else if (f <= 186) {
      const k = easeWhip((f - 174) / 12)
      const p0 = [-0.16, 1.44, -0.50], pm = [0.78, 2.38, 0.25], p1 = [1.46, 1.52, 1.35]
      const bez = (i) => (1-k)*(1-k)*p0[i] + 2*(1-k)*k*pm[i] + k*k*p1[i]
      eye = [bez(0), bez(1), bez(2)]
      tgt = [lerp(-1.92, 2.62, k), lerp(1.30, 1.24, k), lerp(-0.45, -0.85, k)]
      fov = lerp(35, 46, k)
    } else if (f <= 216) {
      // Beat 5B: frames illustrated cooler + Customer #2 + night Bangkok street w/ Car 1!
      const k = easeInOutCubic((f - 186) / 30)
      eye = [lerp(1.46, 1.48, k), lerp(1.52, 1.50, k), lerp(1.35, -1.15, k)]
      tgt = [lerp(2.62, 2.70, k), lerp(1.24, 1.24, k), lerp(-0.85, -1.65, k)]
      fov = lerp(46, 44, k)
    } else if (f <= 227) {
      const k = easeWhip((f - 216) / 11)
      eye = [lerp(1.48, 0.08, k), 1.50, lerp(-1.15, -1.55, k)]
      tgt = [lerp(2.70, 0.02, k), lerp(1.24, 1.42, k), lerp(-1.65, -4.55, k)]
      fov = lerp(44, 36, k)
    } else if (f <= 256) {
      const k = easeInOutCubic((f - 227) / 29)
      eye = [lerp(0.08, 0.04, k), 1.50, lerp(-1.55, -1.48, k)]
      tgt = [0.02, 1.42, -4.55]
      fov = lerp(36, 35, k)
    } else {
      const k = easeInOutCubic((f - 256) / (TOTAL - 1 - 256))
      eye = [lerp(0.04, -0.05, k), lerp(1.50, 1.72, k), lerp(-1.48, 3.45, k)]
      tgt = [0.0, lerp(1.42, 1.35, k), -4.20]
      fov = lerp(35, 48, k)
    }
    if (f >= 220) {
      const s = 0.014 * clamp((f - 220) / 24)
      const t = f / 24
      eye[0] += s * Math.sin(t * 6.5)
      eye[1] += s * Math.cos(t * 9.2)
    }
    if (f >= 292 && f <= 304) {
      const j = Math.exp(-(f - 292) * 0.42) * 0.095
      eye[0] += j * Math.sin((f - 292) * 4.5)
      eye[1] += j * Math.cos((f - 292) * 6.1)
    }
    return {eye, tgt, fov}
  }

  // ---- 11. Time-of-Day & Blackout State ----
  function lightStateAt(f) {
    let dayT = 0, clockHour = 8.0, spinAmt = 0
    if (f < 98) {
      dayT = 0; clockHour = 8.0 + (f / 98) * 0.04
    } else if (f <= 134) {
      const u = easeInOutCubic((f - 98) / 36)
      dayT = lerp(0, 0.5, u); clockHour = lerp(8.04, 17.75, u)
      spinAmt = Math.sin(((f - 98) / 36) * Math.PI)
    } else if (f <= 216) {
      const u = easeInOutCubic((f - 134) / 82)
      dayT = lerp(0.5, 1.0, u); clockHour = lerp(17.75, 21.5, u)
      spinAmt = 0.35 * Math.sin(((f - 134) / 82) * Math.PI)
    } else {
      dayT = 1.0; clockHour = 21.5 + ((f - 216) / 120) * 0.04
    }
    let powerOn = 1.0
    if (f >= 220 && f <= 229) {
      powerOn = (f === 220 || f === 221 || f === 224 || f === 225 || f === 227 || f === 228 || f === 229) ? 0.08 : 0.90
    } else if (f > 229) {
      powerOn = 0.0
    }
    const emergencyAmt = powerOn < 0.5 ? 1.0 : 0.0
    const emergencyPulse = emergencyAmt ? (0.58 + 0.42 * Math.sin((f - 229) * 0.25)) : 0.0
    const sunsetAmt = 1 - Math.abs(dayT - 0.5) * 2
    const nightAmt = clamp((dayT - 0.45) / 0.45)
    return {dayT, clockHour, spinAmt, powerOn, emergencyAmt, emergencyPulse, sunsetAmt, nightAmt}
  }

  // ---- 12. Render Frame (Backward-seek safe) ----
  window.frameAt = f => {
    const st = lightStateAt(f)
    const cars = carStateAt(f)
    drawClock(st.clockHour, st.spinAmt)
    drawSkyAndRoad(st.dayT, st.nightAmt, cars)
    updateNewsScreen(f >= 142, Math.sin(f * 0.38) * 0.5 + 0.5, f)

    // Indoor ambient tint
    const dayTint = st.dayT < 0.5
      ? lerpColor('#ffffff', '#ffd0a6', st.dayT * 2)
      : lerpColor('#ffd0a6', '#c8dcf0', (st.dayT - 0.5) * 2)
    const blackoutTint = lerpColor('#202b3d', '#541b26', st.emergencyPulse * 0.72)
    const finalTint = dayTint.clone().lerp(blackoutTint, 1 - st.powerOn)
    litMaterials.forEach(m => m.color.copy(m.userData.baseColor).multiply(finalTint))

    // Outdoor Bangkok shophouses + signs atmospheric tint
    const streetTint = st.dayT < 0.5
      ? lerpColor('#ffffff', '#f5b090', st.dayT * 2)
      : lerpColor('#f5b090', '#3d4f6e', (st.dayT - 0.5) * 2)
    texBangkok.mat.color.copy(streetTint)
    nightWinGlows.mat.opacity = st.nightAmt * 0.72
    streetLampHalo.mat.opacity = clamp((st.nightAmt - 0.15) * 0.9) * 0.58
    const signGlow = lerpColor('#ffffff', '#d8f5ea', st.nightAmt)
    propPharmacy.mat.color.copy(signGlow)
    propLaundry.mat.color.copy(lerpColor('#ffffff', '#d8e8ff', st.nightAmt))

    // Emissive interior lights & floor reflections
    const lampColor = lerpColor('#222d34', '#f7fdff', st.powerOn)
    ceilingLamps.forEach(m => m.color.copy(lampColor))
    lampHalos.forEach(h => { h.mat.opacity = 0.42 * st.powerOn })
    texCooler.mat.color.copy(lerpColor('#1e3240', '#ffffff', Math.max(0.20, st.powerOn)))
    texSteamer.mat.color.copy(lerpColor('#262220', '#ffffff', st.powerOn))
    steamerRear.material.color.copy(lerpColor('#262220', '#ffffff', st.powerOn))
    martSign.mat.color.copy(lerpColor('#2d3844', '#ffffff', Math.max(0.24, st.powerOn)))
    exitSign.mat.color.copy(lerpColor('#ff3b3b', '#ff8888', st.emergencyPulse))

    fluorRefls.forEach(r => { r.mat.opacity = 0.16 * st.powerOn })
    coolerFloorGlow.mat.opacity = lerp(0.05, 0.28, st.powerOn)
    steamerFloorGlow.mat.opacity = 0.24 * st.powerOn
    exitFloorGlow.mat.opacity = st.emergencyAmt * (0.28 + 0.22 * st.emergencyPulse)

    const activeCar = cars.car2 || cars.car1
    if (activeCar) {
      const gx = clamp(activeCar.xWorld * 0.45, -3.2, 3.2)
      glassGlare.mesh.position.x = gx
      glassGlare.mat.opacity = activeCar.alpha * (cars.car2 ? 0.22 : 0.16)
      headlightFloor.mesh.position.x = gx * 0.6
      headlightFloor.mesh.rotation.z = cars.car2 ? 0.22 : -0.22
      headlightFloor.mat.opacity = activeCar.alpha * (cars.car2 ? 0.36 : 0.16)
    } else {
      glassGlare.mat.opacity = 0
      headlightFloor.mat.opacity = 0
    }

    steamPuffs.forEach((p, idx) => {
      p.mesh.visible = st.powerOn > 0.3
      const age = ((f * 0.032 + idx / steamPuffs.length) % 1)
      p.mesh.position.set(-1.92 + Math.sin(age * 6 + idx) * 0.08, 1.56 + age * 0.56, -1.22 + Math.cos(age * 5 + idx) * 0.10)
      p.mesh.scale.setScalar(0.65 + age * 1.15)
      p.mat.opacity = Math.sin(age * Math.PI) * 0.38 * st.powerOn
    })

    // Wobbler gentle yaw flutter (never rotates into shelf!)
    wobbler.mesh.rotation.y = Math.sin(f * 0.08) * 0.14

    // Fog
    const fogCol = st.powerOn < 0.5
      ? lerpColor('#0b1220', '#2b0d14', st.emergencyPulse * 0.55)
      : (st.dayT < 0.5 ? lerpColor('#dcecf5', '#e8a87c', st.dayT * 2) : lerpColor('#e8a87c', '#182438', (st.dayT - 0.5) * 2))
    worldFog.color.copy(fogCol)
    worldFog.near = st.powerOn < 0.5 ? 5.2 : 9.5
    worldFog.far = st.powerOn < 0.5 ? 21 : 29

    // Sunbeams & dust motes
    const beamVis = clamp(1 - st.nightAmt * 1.4)
    sunbeamMat.opacity = beamVis * lerp(0.16, 0.24, st.sunsetAmt)
    sunbeamMat.color.copy(lerpColor('#fff7d6', '#ff9b42', st.sunsetAmt))
    sunbeams.forEach((b, idx) => {
      b.visible = beamVis > 0.01
      b.rotation.x = lerp(-0.55, -0.95, st.sunsetAmt)
      b.position.z = lerp(-2.3, -1.2, st.sunsetAmt)
      b.position.x = -1.35 + idx * 1.35
    })

    const tSec = f / 24
    const posArr = dustGeo.attributes.position.array
    for (let i = 0; i < dustCount; i++) {
      const b = dustBase[i]
      posArr[i*3]     = b.x + Math.sin(tSec * 0.7 + b.ph) * 0.12
      posArr[i*3 + 1] = 0.4 + ((b.y - 0.4 + tSec * b.sy) % 2.4)
      posArr[i*3 + 2] = b.z + Math.cos(tSec * 0.55 + b.ph) * 0.10
    }
    dustGeo.attributes.position.needsUpdate = true
    dustMat.color.copy(st.emergencyAmt > 0.5 ? new T.Color('#ff7b82') : lerpColor('#fff6cc', '#ffb266', st.sunsetAmt))
    dustMat.opacity = st.emergencyAmt > 0.5 ? 0.36 : lerp(0.55, 0.22, st.nightAmt)

    // Camera
    const cur = cameraParamsAt(f)
    const prev = cameraParamsAt(Math.max(0, f - 1))
    camera.fov = cur.fov
    camera.position.set(...cur.eye)
    camera.lookAt(...cur.tgt)
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()

    // Actors
    cashier.update(f, cur.eye, {
      at: [-2.42, 0, -0.25],
      yaw: f < 140 ? 90 : (f < 220 ? 95 : 155),
      motion: (f >= 140 && f < 220) ? 'look' : 'idle',
      face: f < 140 ? 'happy' : (f < 220 ? 'shock' : 'fear'),
    })
    const walkU = clamp(f / 56)
    const backU = clamp((f - 220) / 80)
    const c1At = f <= 56
      ? [lerp(0.10, -0.86, walkU), 0, lerp(1.75, 0.42, walkU)]
      : (f < 220 ? [-0.86, 0, 0.42] : [lerp(-0.86, -0.62, backU), 0, lerp(0.42, 0.88, backU)])
    customer1.update(f, cur.eye, {
      at: c1At,
      yaw: f <= 56 ? 205 : (f < 220 ? 280 : 185),
      motion: f <= 56 ? 'walk' : 'idle',
      face: f < 145 ? 'happy' : (f < 220 ? 'worry' : 'fear'),
    })
    customer2.update(f, cur.eye, {
      at: [2.26, 0, -1.10],
      yaw: f < 220 ? 95 : 195,
      motion: f < 220 ? 'idle' : 'look',
      face: f < 175 ? 'happy' : (f < 220 ? 'worry' : 'shock'),
    })

    const car2Boost = cars.car2 ? cars.car2.alpha * 0.88 : 0
    const zBase = lerpColor('#2d3a4f', '#eef6ff', car2Boost)
    const zRed = lerpColor('#78242e', '#ffd4d8', car2Boost)
    const zTint = zBase.clone().lerp(zRed, st.emergencyPulse * 0.55)
    ;[zombie1, zombie2, zombie3].forEach(z => z.mat.color.copy(zTint))

    const z1Walk = clamp((f - 210) / 58)
    const z1Pos = [0.05, 0, lerp(-6.10, -4.65, z1Walk)]
    const z1Motion = f < 269 ? 'stagger' : (f < 292 ? 'look' : 'lunge')
    const z1U = f >= 292 ? clamp((f - 292) / 28) : 0
    zombie1.update(f, cur.eye, {at: z1Pos, yaw: 0, motion: z1Motion, u: z1U, visible: f >= 210})

    const zConv = clamp((f - 235) / 72)
    zombie2.update(f, cur.eye, {
      at: [lerp(-1.95, -0.78, zConv), 0, lerp(-6.20, -4.92, zConv)],
      yaw: 15, motion: 'stagger', visible: f >= 235
    })
    zombie3.update(f, cur.eye, {
      at: [lerp(1.75, 0.58, zConv), 0, lerp(-6.40, -4.98, zConv)],
      yaw: -15, motion: 'stagger', visible: f >= 235
    })

    renderer.render(world, camera)
    ctx.drawImage(canvas, 0, 0)

    // ---- HD-2D Post-Process ----
    const pDir = vec(...prev.tgt).sub(vec(...prev.eye)).normalize()
    const cDir = vec(...cur.tgt).sub(vec(...cur.eye)).normalize()
    const camRight = vec(1, 0, 0).applyQuaternion(camera.quaternion)
    const camUp = vec(0, 1, 0).applyQuaternion(camera.quaternion)
    const dVec = cDir.clone().sub(pDir)
    const vx = dVec.dot(camRight), vy = dVec.dot(camUp)
    const panVel = Math.hypot(vx, vy)
    if (f > 0 && panVel > 0.045) {
      tmpCtx.clearRect(0, 0, width, height)
      tmpCtx.drawImage(output, 0, 0)
      const streak = Math.min(20, panVel * width * 0.30)
      const dx = -(vx / panVel) * streak, dy = (vy / panVel) * streak
      const taps = [-0.6, -0.35, -0.15, 0.15, 0.35, 0.6]
      ctx.save()
      taps.forEach((m, i) => {
        ctx.globalAlpha = (i === 2 || i === 3) ? 0.22 : (i === 1 || i === 4 ? 0.15 : 0.09)
        ctx.drawImage(tmpCv, dx * m, dy * m)
      })
      ctx.restore()
    }

    const isClose = (f >= 100 && f <= 174) || (f >= 225 && f <= 260)
    const dofAmt = isClose ? 0.52 : 0.20
    const bw = blurCv.width, bh = blurCv.height
    blurCtx.save()
    blurCtx.clearRect(0, 0, bw, bh)
    blurCtx.filter = isClose ? 'blur(3.2px)' : 'blur(2.0px)'
    blurCtx.drawImage(output, 0, 0, bw, bh)
    blurCtx.restore()
    dofMaskCtx.clearRect(0, 0, bw, bh)
    dofMaskCtx.drawImage(blurCv, 0, 0)
    dofMaskCtx.save()
    dofMaskCtx.globalCompositeOperation = 'destination-in'
    const mg = dofMaskCtx.createRadialGradient(bw*0.5, bh*0.5, bw*0.24, bw*0.5, bh*0.5, bh*0.56)
    mg.addColorStop(0, 'rgba(0,0,0,0)')
    mg.addColorStop(0.55, `rgba(0,0,0,${(dofAmt * 0.45).toFixed(3)})`)
    mg.addColorStop(1, `rgba(0,0,0,${dofAmt.toFixed(3)})`)
    dofMaskCtx.fillStyle = mg; dofMaskCtx.fillRect(0, 0, bw, bh)
    dofMaskCtx.restore()
    ctx.drawImage(dofMaskCv, 0, 0, width, height)

    if (st.sunsetAmt > 0.05 && st.powerOn > 0.5) {
      ctx.fillStyle = `rgba(255, 130, 50, ${(st.sunsetAmt * 0.10).toFixed(3)})`
      ctx.fillRect(0, 0, width, height)
    }
    if (cars.car2) {
      ctx.fillStyle = `rgba(225, 245, 255, ${(cars.car2.alpha * 0.08).toFixed(3)})`
      ctx.fillRect(0, 0, width, height)
    }
    if (st.emergencyAmt > 0.5) {
      const rg = ctx.createRadialGradient(width*0.5, height*0.22, width*0.03, width*0.5, height*0.32, width*0.88)
      rg.addColorStop(0, `rgba(255, 42, 52, ${(0.30 * st.emergencyPulse).toFixed(3)})`)
      rg.addColorStop(0.5, `rgba(185, 15, 30, ${(0.13 * st.emergencyPulse).toFixed(3)})`)
      rg.addColorStop(1, 'rgba(0, 0, 0, 0)')
      ctx.fillStyle = rg; ctx.fillRect(0, 0, width, height)
    }
    const vig = ctx.createRadialGradient(width*0.5, height*0.5, width*0.28, width*0.5, height*0.5, height*0.66)
    vig.addColorStop(0, 'rgba(0,0,0,0)')
    vig.addColorStop(1, `rgba(5, 10, 18, ${(st.powerOn < 0.5 ? 0.50 : 0.22).toFixed(3)})`)
    ctx.fillStyle = vig; ctx.fillRect(0, 0, width, height)

    return {png: output.toDataURL('image/png').split(',')[1]}
  }
}
