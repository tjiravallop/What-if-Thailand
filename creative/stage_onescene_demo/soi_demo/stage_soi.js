// Demo #2 v2 · Outdoor Bangkok Soi / BTS ("ซอยอโศก · True HD-2D + Verlet Cloth")
// Modular One-Scene 2.5D engine:
//   OneScenePhysics (Verlet/PBD Soft-Body Cloth + Rain + Ripples)
//   OneSceneProps3D (Full 3D Bangkok Kit, 360° Skydome/Skyline, F3 Stepped Toon + Ink + ShadowMap)
//   OneSceneCamera  (Crane Drop -> Object-Lock Tracking -> Dolly-Zoom Vertigo)
//   OneScenePost    (Whip Blur, Rack/Shallow DoF, Lens Raindrops, Grade/Vignette)
// Only P9 characters are 2D Smart Standees; ALL buildings, props, cables & taxi are solid 3D.
// 100% deterministic (zero Math.random(), backward-seek safe).
async ({width, totalFrames, textures}) => {
  const T = THREE, height = Math.round(width * 16 / 9)
  const TOTAL = totalFrames || 336
  const Phys = window.OneScenePhysics
  const Props = window.OneSceneProps3D
  const Cam = window.OneSceneCamera
  const Post = window.OneScenePost
  const {clamp, lerp, easeInOutCubic, easeOutCubic} = Cam

  const canvas = document.createElement('canvas')
  const gl = canvas.getContext('webgl2', {antialias: true, preserveDrawingBuffer: true})
  if (!gl) throw Error('stage_soi v2 needs WebGL2')
  const renderer = new T.WebGLRenderer({canvas, context: gl})
  renderer.setSize(width, height, false)
  renderer.outputColorSpace = T.SRGBColorSpace
  renderer.toneMapping = T.NoToneMapping
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  const maxAniso = Math.min(8, renderer.capabilities.getMaxAnisotropy() || 1)

  const world = new T.Scene()
  const camera = new T.PerspectiveCamera(44, 9 / 16, 0.05, 115)
  const worldFog = new T.Fog('#8b8b96', 14, 52)
  world.fog = worldFog
  world.background = new T.Color('#3e4a5e')

  const output = document.createElement('canvas')
  output.width = width; output.height = height
  const ctx = output.getContext('2d', {alpha: false, willReadFrequently: true})
  const post = Post.createPost(width, height)
  const toonGrad = Props.createToonGradientMap(T)

  await F3Wardrobe.ready

  const lerpColor = (c1, c2, t) => new T.Color(c1).lerp(new T.Color(c2), clamp(t))
  function wrapPi(a) {
    while (a > Math.PI) a -= Math.PI * 2
    while (a < -Math.PI) a += Math.PI * 2
    return a
  }

  async function loadImage(key) {
    if (!textures || !textures[key]) throw Error('Missing texture: ' + key)
    const img = new Image()
    img.src = textures[key]
    await img.decode()
    return img
  }
  function texFromImg(img, {wrap = false, mipmaps = true} = {}) {
    const tex = new T.Texture(img)
    tex.colorSpace = T.SRGBColorSpace
    tex.generateMipmaps = mipmaps
    tex.minFilter = mipmaps ? T.LinearMipmapLinearFilter : T.LinearFilter
    tex.magFilter = T.LinearFilter
    tex.anisotropy = maxAniso
    if (wrap) {
      tex.wrapS = T.RepeatWrapping
      tex.wrapT = T.RepeatWrapping
    }
    tex.needsUpdate = true
    return tex
  }

  const [
    imgLeftWall, imgRightWall, imgAsphalt, imgLeaf,
    imgBtsSign, imgPharmacy, imgLaundry, imgBoatNoodle, imgCoffee, imgSoi21, imgAsok,
  ] = await Promise.all([
    loadImage('shophouse_left'),
    loadImage('shophouse_right'),
    loadImage('wet_asphalt'),
    loadImage('leaf'),
    loadImage('bts_sign_asok'),
    loadImage('prop_pharmacy'),
    loadImage('prop_laundry'),
    loadImage('prop_boat_noodle'),
    loadImage('prop_coffee'),
    loadImage('sign_soi21'),
    loadImage('sign_asok'),
  ])

  const texAsphalt = texFromImg(imgAsphalt)
  const texLeaf = texFromImg(imgLeaf)
  const texBtsSign = texFromImg(imgBtsSign, {mipmaps: false})

  // ---- 1. F3 Lighting Rig (Key ShadowMap + Cool Sky/Bounce Hemisphere + Fill) ----
  const ambLight = new T.AmbientLight('#d4d8e0', 0.56)
  world.add(ambLight)
  const hemiLight = new T.HemisphereLight('#c8d4e8', '#48505a', 0.68)
  world.add(hemiLight)
  const keyLight = new T.DirectionalLight('#ffe4c8', 1.25)
  keyLight.position.set(7.5, 14.5, 6.5)
  keyLight.target.position.set(0, 0, -6.5)
  keyLight.castShadow = true
  keyLight.shadow.mapSize.set(1024, 1024)
  keyLight.shadow.camera.left = -9
  keyLight.shadow.camera.right = 9
  keyLight.shadow.camera.top = 12
  keyLight.shadow.camera.bottom = -22
  keyLight.shadow.camera.near = 1
  keyLight.shadow.camera.far = 42
  keyLight.shadow.bias = -0.0012
  keyLight.shadow.normalBias = 0.03
  world.add(keyLight)
  world.add(keyLight.target)

  // Soft warm streetlamp pool point lights at night
  const lampPts = []
  for (const [lx, lz] of [[1.7, -4.6], [-1.7, -11.4]]) {
    const pt = new T.PointLight('#ffca7a', 0, 12, 1.4)
    pt.position.set(lx, 4.4, lz)
    world.add(pt)
    lampPts.push(pt)
  }

  // ---- 2. Mandatory 360° World Enclosure (Skydome + Skyline Ring + Outer Ground Skirt) ----
  const skydome = Props.createSkydome360(T, {radius: 68})
  world.add(skydome.mesh)
  const skyline = Props.createSkylineRing3D(T, toonGrad, {radius: 32, count: 28, seed: 901, maxAniso})
  world.add(skyline.group)

  // Wide concrete ground apron so no angle can ever peek beneath the city
  const skirtMat = Props.makeToonMat(T, toonGrad, {color: '#2c343e'})
  const skirt = new T.Mesh(new T.CircleGeometry(66, 36), skirtMat)
  skirt.rotation.x = -Math.PI / 2
  skirt.position.y = -0.03
  skirt.receiveShadow = false
  skirt.userData.role = 'ground_surface'
  world.add(skirt)

  // Wet asphalt road tiles receiving real shadows
  const roadMat = Props.makeToonMat(T, toonGrad, {map: texAsphalt, color: '#d8dcde'})
  for (const rz of [2.5, -4.5, -11.5, -18.5, -25.5]) {
    const r = new T.Mesh(new T.PlaneGeometry(5.8, 7.04), roadMat)
    r.rotation.x = -Math.PI / 2
    r.position.set(0, 0, rz)
    r.receiveShadow = true
    r.userData.role = 'ground_surface'
    world.add(r)
  }

  // Raised 3D concrete sidewalks + red-white Bangkok curbs
  const curbGeo = new T.BoxGeometry()
  const sideMat = Props.makeToonMat(T, toonGrad, {color: '#737f87'})
  const redCurb = Props.makeToonMat(T, toonGrad, {color: '#b8322a'})
  const whiteCurb = Props.makeToonMat(T, toonGrad, {color: '#dce2e4'})
  const sidewalkGrp = new T.Group()
  sidewalkGrp.userData.propType = '3d_solid'
  for (const side of [-1, 1]) {
    const walk = new T.Mesh(curbGeo, sideMat)
    walk.scale.set(1.12, 0.14, 29)
    walk.position.set(side * 3.36, 0.07, -7.2)
    walk.userData.role = 'solid_3d_prop'
    Props.addInkOutline(T, walk, {opacity: 0.72})
    sidewalkGrp.add(walk)
    for (let z = 6.0; z >= -20.5; z -= 1.2) {
      const mat = (Math.round(Math.abs(z) / 1.2) % 2 === 0) ? redCurb : whiteCurb
      const st = new T.Mesh(curbGeo, mat)
      st.scale.set(0.06, 0.14, 1.18)
      st.position.set(side * 2.81, 0.07, z)
      st.userData.role = 'solid_3d_prop'
      sidewalkGrp.add(st)
    }
  }
  Props.enableShadow(sidewalkGrp, true, true)
  world.add(sidewalkGrp)

  // ---- 3. Full 3D Bangkok Architecture & Props (Zero 2D Prop Cutouts!) ----
  const rowLeft = Props.createShophouseRow3D(T, toonGrad, {
    facadeImg: imgLeftWall, side: -1, zStart: 6.5, zEnd: -20.5, xFront: 3.72, depth: 7.4, maxAniso,
  })
  const rowRight = Props.createShophouseRow3D(T, toonGrad, {
    facadeImg: imgRightWall, side: 1, zStart: 6.5, zEnd: -20.5, xFront: 3.72, depth: 7.4, maxAniso,
  })
  world.add(rowLeft.group)
  world.add(rowRight.group)

  const bts = Props.createBTSViaduct3D(T, toonGrad, {asokSignTex: texBtsSign, z: -18.5, maxAniso})
  world.add(bts.group)

  const utility = Props.createUtilityPolesAndCables3D(T, toonGrad, {
    poleZ: [-4.6, -9.2, -13.8],
    xPole: 2.98,
    lampCoords: [[2.92, -4.6], [-2.92, -11.4]],
  })
  world.add(utility.group)

  // 6 Projecting 3D Shop Lightboxes using props_library PNGs strictly as decals on 3D boxes
  const signSpecs = [
    [imgSoi21, -2.92, 3.65, -2.1, 1.38, 0.60, -1, false],
    [imgAsok, 2.92, 3.72, -2.8, 1.38, 0.60, 1, false],
    [imgPharmacy, -2.92, 2.85, -5.2, 1.56, 0.62, -1, true],
    [imgLaundry, 2.92, 2.98, -6.5, 1.56, 0.62, 1, true],
    [imgBoatNoodle, -2.92, 2.75, -10.0, 1.56, 0.62, -1, true],
    [imgCoffee, 2.92, 2.82, -12.0, 1.56, 0.62, 1, true],
  ]
  const lightboxes = signSpecs.map(([img, sx, sy, sz, w, h, side, emissive]) => {
    const lb = Props.createShopLightbox3D(T, toonGrad, {
      tex: texFromImg(img, {mipmaps: false}), w, h, d: 0.18, side, emissive,
    })
    lb.group.position.set(sx, sy, sz)
    world.add(lb.group)
    return lb
  })

  // Solid 3D Street-Life Props on sidewalks (oriented along Z curb)
  const noodleCart = Props.createThaiNoodleCart3D(T, toonGrad, {variant: 'noodle', maxAniso})
  noodleCart.group.position.set(-3.04, 0.14, -5.2)
  noodleCart.group.rotation.y = Math.PI / 2
  world.add(noodleCart.group)

  const grillCart = Props.createThaiNoodleCart3D(T, toonGrad, {variant: 'grill', maxAniso})
  grillCart.group.position.set(3.04, 0.14, -8.2)
  grillCart.group.rotation.y = -Math.PI / 2
  world.add(grillCart.group)

  const shrine = Props.createThaiSpiritShrine3D(T, toonGrad)
  shrine.group.position.set(-3.20, 0.14, -9.2)
  world.add(shrine.group)

  const bins = Props.createBMATrashBins3D(T, toonGrad)
  bins.group.position.set(3.40, 0.14, -2.8)
  world.add(bins.group)

  // Wet neon asphalt reflections (role = wet_reflection)
  const wetRefls = []
  const reflSpecs = [
    [-1.4, -5.2, 1.4, 5.2, '60,220,160'],
    [1.4, -6.5, 1.4, 5.2, '90,160,255'],
    [-1.3, -10.0, 1.3, 4.8, '255,150,70'],
    [1.3, -12.0, 1.4, 5.0, '255,210,120'],
    [0.0, -3.8, 2.8, 7.5, '160,210,255'],
  ]
  reflSpecs.forEach(([rx, rz, rw, rd, rgb]) => {
    const cv = document.createElement('canvas')
    cv.width = 128; cv.height = 256
    const g = cv.getContext('2d')
    const gr = g.createRadialGradient(64, 128, 8, 64, 128, 122)
    gr.addColorStop(0, `rgba(${rgb},0.85)`)
    gr.addColorStop(0.55, `rgba(${rgb},0.28)`)
    gr.addColorStop(1, `rgba(${rgb},0)`)
    g.fillStyle = gr; g.fillRect(0, 0, 128, 256)
    const rTex = new T.CanvasTexture(cv)
    rTex.colorSpace = T.SRGBColorSpace
    const mat = new T.MeshBasicMaterial({
      map: rTex, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending,
    })
    const m = new T.Mesh(new T.PlaneGeometry(rw, rd), mat)
    m.rotation.x = -Math.PI / 2
    m.position.set(rx, 0.009, rz)
    m.renderOrder = 1
    m.userData.role = 'wet_reflection'
    world.add(m)
    wetRefls.push(m)
  })

  // Real 3D Bangkok Taxi for Match-Cut Wipe (NO depthTest: false hack!)
  const taxi3d = Props.createBangkokTaxi3D(T, toonGrad)
  taxi3d.group.visible = false
  world.add(taxi3d.group)

  // ---- 4. Pre-Simulated Deterministic Verlet/PBD Soft-Body Cloth Flyer + 4 Leaves ----
  const flyerSim = Phys.simulateClothSheet({
    cols: 10, rows: 14, width: 0.38, height: 0.52,
    totalFrames: TOTAL,
    startPos: [-0.32, 6.65, -1.65],
    startRot: [0.22, -0.15, -0.18],
    targetX: 0.0, targetZ: -3.45, groundY: 0.022,
    phase: 0.3, rhoQuad: 44, rhoLin: 16.5, eddyAmp: 1.55,
    bendStiff: 0.16, ensureFaceUp: true, landYaw: 0.06,
  })
  const landF = flyerSim.firstTouchFrame >= 0 ? flyerSim.firstTouchFrame : 195
  const landPos = flyerSim.landingPos || [0, 0.022, -3.45]

  // Hero Thai Emergency Notice Flyer canvas (front printed + back bleed-through)
  const flyerCv = document.createElement('canvas')
  flyerCv.width = 384; flyerCv.height = 512
  {
    const g = flyerCv.getContext('2d'), w = 384, h = 512
    g.fillStyle = '#f8f4e8'; g.fillRect(0, 0, w, h)
    g.strokeStyle = 'rgba(110,95,70,0.20)'; g.lineWidth = 3
    g.beginPath(); g.moveTo(0, h * 0.33); g.lineTo(w, h * 0.35); g.stroke()
    g.beginPath(); g.moveTo(0, h * 0.66); g.lineTo(w, h * 0.64); g.stroke()
    g.fillStyle = '#c81d25'; g.fillRect(14, 14, w - 28, 96)
    g.fillStyle = '#ffe066'; g.font = 'bold 42px "Noto Sans Thai",sans-serif'; g.textAlign = 'center'
    g.fillText('⚠ ประกาศฉุกเฉิน', w / 2, 76)
    g.fillStyle = '#141e26'; g.font = 'bold 46px "Noto Sans Thai",sans-serif'
    g.fillText('ปิดพื้นที่อโศก', w / 2, 182)
    g.fillText('ชั่วคราว', w / 2, 236)
    g.fillStyle = '#b81d24'; g.fillRect(28, 266, w - 56, 62)
    g.fillStyle = '#ffffff'; g.font = 'bold 34px "Noto Sans Thai",sans-serif'
    g.fillText('พบผู้ติดเชื้อ', w / 2, 310)
    g.fillStyle = '#1f2c38'; g.font = 'bold 30px "Noto Sans Thai",sans-serif'
    g.fillText('ห้ามเข้าใกล้ — อยู่ในอาคาร', w / 2, 384)
    g.fillStyle = '#4f5d68'; g.font = 'bold 24px monospace'
    g.fillText('ASOK ZONE • E4', w / 2, 452)
    g.strokeStyle = '#0B1C29'; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8)
  }
  const flyerTex = new T.CanvasTexture(flyerCv)
  flyerTex.colorSpace = T.SRGBColorSpace
  flyerTex.anisotropy = maxAniso

  const backCv = document.createElement('canvas')
  backCv.width = 384; backCv.height = 512
  {
    const bg = backCv.getContext('2d')
    bg.fillStyle = '#ece6d8'; bg.fillRect(0, 0, 384, 512)
    bg.strokeStyle = 'rgba(110,95,70,0.22)'; bg.lineWidth = 3
    bg.beginPath(); bg.moveTo(0, 512 * 0.33); bg.lineTo(384, 512 * 0.35); bg.stroke()
    bg.beginPath(); bg.moveTo(0, 512 * 0.66); bg.lineTo(384, 512 * 0.64); bg.stroke()
    bg.save(); bg.globalAlpha = 0.14; bg.translate(384, 0); bg.scale(-1, 1); bg.drawImage(flyerCv, 0, 0); bg.restore()
    bg.strokeStyle = '#0B1C29'; bg.lineWidth = 8; bg.strokeRect(4, 4, 376, 504)
  }
  const backTex = new T.CanvasTexture(backCv)
  backTex.colorSpace = T.SRGBColorSpace

  const flyerGeo = new T.PlaneGeometry(0.38, 0.52, 9, 13)
  const flyerFrontMat = Props.makeToonMat(T, toonGrad, {
    map: flyerTex, side: T.FrontSide, polygonOffset: true, polygonOffsetFactor: -1,
  })
  const flyerBackMat = Props.makeToonMat(T, toonGrad, {
    map: backTex, side: T.BackSide, polygonOffset: true, polygonOffsetFactor: -1,
  })
  const flyerFrontMesh = new T.Mesh(flyerGeo, flyerFrontMat)
  flyerFrontMesh.castShadow = true
  flyerFrontMesh.receiveShadow = true
  flyerFrontMesh.renderOrder = 2
  flyerFrontMesh.userData.role = 'cloth_softbody'
  const flyerBackMesh = new T.Mesh(flyerGeo, flyerBackMat)
  flyerBackMesh.receiveShadow = true
  flyerBackMesh.renderOrder = 2
  flyerBackMesh.userData.role = 'cloth_softbody'
  world.add(flyerFrontMesh)
  world.add(flyerBackMesh)

  // 4 Companion Dried Leaves (5×7 soft-mesh in same street wind!)
  const leafConfigs = [
    {startPos: [-0.95, 6.45, -1.9], targetX: -0.75, targetZ: -3.2, phase: 1.1, scale: 1.0},
    {startPos: [0.42, 6.95, -1.3], targetX: 0.65, targetZ: -3.9, phase: 2.3, scale: 0.92},
    {startPos: [-0.18, 7.15, -2.4], targetX: -0.35, targetZ: -4.4, phase: 3.7, scale: 1.15},
    {startPos: [0.85, 6.10, -2.1], targetX: 0.98, targetZ: -3.3, phase: 4.9, scale: 0.85},
  ]
  const leaves = leafConfigs.map((lc) => {
    const sim = Phys.simulateClothSheet({
      cols: 5, rows: 7, width: 0.24 * lc.scale, height: 0.36 * lc.scale,
      totalFrames: TOTAL, startPos: lc.startPos, targetX: lc.targetX, targetZ: lc.targetZ,
      groundY: 0.020, phase: lc.phase, rhoQuad: 42, rhoLin: 15.8, eddyAmp: 1.95,
      bendStiff: 0.34, ensureFaceUp: false,
    })
    const geo = new T.PlaneGeometry(0.24 * lc.scale, 0.36 * lc.scale, 4, 6)
    const mat = Props.makeToonMat(T, toonGrad, {
      map: texLeaf, transparent: true, alphaTest: 0.05, side: T.DoubleSide,
    })
    const mesh = new T.Mesh(geo, mat)
    mesh.castShadow = true
    mesh.receiveShadow = true
    mesh.userData.role = 'cloth_softbody'
    world.add(mesh)
    return {sim, geo, mat}
  })

  // Rain streaks & Puddle ripples centered at flyer's actual landing position
  const rain = Phys.createRainSystem(T, {count: 480, bounds: [-4.0, 4.0, 0.0, 9.8, -19.5, 5.5]})
  rain.mesh.userData.role = 'puddle_fx'
  world.add(rain.mesh)
  const puddle = Phys.createPuddleRipples(T, {
    center: [landPos[0], 0.012, landPos[2]],
    radius: 1.75,
    landingFrame: landF,
  })
  puddle.mesh.userData.role = 'puddle_fx'
  world.add(puddle.mesh)

  // ---- 5. Smart 2D P9 Character Standees (Zombies w/ Real Silhouette Shadows!) ----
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
      for (const j of [i - 4, i + 4, i - 4 * W, i + 4 * W]) {
        if (d[j] === 0) { d[j - 3] = d[i - 3]; d[j - 2] = d[i - 2]; d[j - 1] = d[i - 1] }
      }
    }
    return {top, bottom}
  }
  function bindZombie(pair, heightM) {
    const Y = 455
    const src = document.createElement('canvas')
    src.width = src.height = W
    const g = src.getContext('2d', {alpha: true, willReadFrequently: true})
    const tex = new T.CanvasTexture(src)
    tex.colorSpace = T.SRGBColorSpace
    tex.generateMipmaps = false
    tex.minFilter = T.LinearFilter
    tex.premultiplyAlpha = false
    const mat = new T.MeshBasicMaterial({
      map: tex, transparent: true, alphaTest: 0.01, depthTest: true, depthWrite: false,
    })
    const stand = new T.Mesh(new T.PlaneGeometry(1, 1), mat)
    stand.castShadow = true
    stand.customDepthMaterial = new T.MeshDepthMaterial({
      depthPacking: T.RGBADepthPacking,
      map: tex,
      alphaTest: 0.35,
    })
    stand.renderOrder = 3
    stand.userData.role = 'character_standee'
    world.add(stand)

    const sh = new T.Mesh(new T.CircleGeometry(0.34, 24), new T.MeshBasicMaterial({
      color: '#040a12', transparent: true, opacity: 0.45, depthWrite: false,
      polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
    }))
    sh.rotation.x = -Math.PI / 2
    sh.userData.role = 'contact_ao'
    world.add(sh)

    let lastKey = '', lastBounds = null
    function paint(motion, view, t, u) {
      const uB = Math.round(clamp(u) * 24)
      const tB = Math.round(t * 24)
      const key = `${motion}|${view}|${tB}|${uB}`
      if (key === lastKey && lastBounds) return lastBounds
      lastKey = key
      g.setTransform(1, 0, 0, 1, 0, 0)
      g.clearRect(0, 0, W, W)
      g.setTransform(density, 0, 0, density, X, Y)
      g.lineJoin = g.lineCap = 'round'
      P9.draw(g, {pair, rig: 'p9', motion, angle: view, face: 'infected', phase: 0, turn: 0, zombie: true}, t, clamp(u))
      const img = g.getImageData(0, 0, W, W)
      lastBounds = bleed(img)
      tex.image = img
      tex.needsUpdate = true
      return lastBounds
    }
    const ref = paint('idle', 0, 0, 0)
    stand.scale.setScalar((heightM / (ref.bottom - ref.top + 1)) * W)
    return {
      mat,
      update(f, eye, {at, yaw, motion, u = 0, visible = true}) {
        stand.visible = visible; sh.visible = visible
        if (!visible) return
        const dx = eye[0] - at[0], dz = eye[2] - at[2]
        const bounds = paint(motion, viewOf(yaw, dx, dz), f / 24, u)
        // Smart Standee: lock Y facing smoothly near frontal angles (Dolly-Zoom),
        // track camera Y-angle on wide/oblique angles so character never thins to edge!
        const camAngle = Math.atan2(dx, dz)
        const baseRad = (yaw * Math.PI) / 180
        const delta = wrapPi(camAngle - baseRad)
        const absD = Math.abs(delta)
        stand.rotation.y = absD < 0.42
          ? baseRad + delta * 0.22
          : camAngle - Math.sign(delta) * (0.42 * 0.78 * Math.max(0, 1 - (absD - 0.42) / 0.5))
        stand.position.set(at[0], at[1], at[2])
        const vtx = stand.geometry.attributes.position
        for (let i = 0; i < 4; i++) vtx.setY(i, (bounds.bottom + 1) / W - (i >= 2 ? 1 : 0))
        vtx.needsUpdate = true
        stand.geometry.computeBoundingSphere()
        sh.position.set(at[0], 0.008, at[2])
      },
    }
  }
  const zHero = bindZombie('05/Z05', 1.80)
  const zLeft = bindZombie('08/Z08', 1.74)
  const zRight = bindZombie('02/Z02', 1.72)

  // ---- 6. Upgraded 5-Beat Camera Choreography (14s / 336f) ----
  const trackPose = (f) => {
    // Pull back gracefully for the real 3D Taxi Match-Cut Wipe (f138..150) so NO clipping occurs
    // AND the full Taxi silhouette (roof TAXI pod, pink-green body, wheels) fills ~80% frame height!
    const wipeBump = Math.exp(-Math.pow((f - 144) / 8.5, 2))
    const baseZ = lerp(1.62, 1.56, clamp((f - 55) / 145))
    return Cam.objectLockTrack(f, flyerSim.states, {
      lagFrames: 7,
      offset: [0.22, 0.36 + wipeBump * 0.18, baseZ + wipeBump * 3.18],
      swayGain: 0.34,
      rollGain: 5.8,
      fov: lerp(35, 31, clamp((f - 55) / 140)) + wipeBump * 5.2,
      minY: 0.46,
      targetLift: f >= landF ? 0.02 : -0.02,
    })
  }
  const cranePose = (u) => Cam.craneDrop(u, {
    pivot: flyerSim.states[0].pos,
    y0: 10.2, y1: 7.0, r0: 5.6, r1: 2.0, a0: 0.62, a1: 0.12, fov0: 52, fov1: 34, targetYOffset: -0.35,
  })
  const dollyPose = (u) => Cam.dollyZoomVertigo(u, {
    subjectPos: [0.0, 0.9, -11.2],
    startDist: 4.8,
    endDist: 10.6,
    startFov: 54,
    eyeY: 1.28,
    targetY: 1.02,
  })

  function cameraParamsAt(f) {
    if (f <= 54) {
      return cranePose(f / 54)
    } else if (f <= 69) {
      return Cam.blendPose(cranePose(1), trackPose(f), easeInOutCubic((f - 54) / 15))
    } else if (f <= 219) {
      const p = trackPose(f)
      if (f >= landF) {
        const settle = easeOutCubic(clamp((f - landF) / 18))
        p.eye[1] = lerp(p.eye[1], 0.68, settle * 0.55)
        p.eye[2] = lerp(p.eye[2], landPos[2] + 1.38, settle * 0.52)
        p.tgt[0] = lerp(p.tgt[0], landPos[0], settle * 0.6)
        p.tgt[2] = lerp(p.tgt[2], landPos[2], settle * 0.6)
        p.fov = lerp(p.fov, 30, settle * 0.45)
        p.rollDeg *= (1 - settle * 0.8)
      }
      return p
    } else if (f <= 238) {
      return Cam.blendPose(cameraParamsAt(219), dollyPose(0), easeInOutCubic((f - 219) / 19))
    } else {
      const p = dollyPose((f - 238) / (TOTAL - 1 - 238))
      const t = f / 24
      p.eye[0] += 0.015 * Math.sin(t * 5.8)
      p.eye[1] += 0.012 * Math.cos(t * 7.9)
      return p
    }
  }

  // ---- 7. Audit Scene & Expose Strict 5-Gate QA Metadata ----
  const audit = Props.auditScene(world)
  window.demoMeta = {
    landedFrame: landF,
    settledFrame: flyerSim.settledFrame,
    landingPos: landPos,
    cloth: {
      peakMidAirBendM: flyerSim.peakMidAirBendM,
      rmsMidAirBendM: flyerSim.rmsMidAirBendM,
      settledBendM: flyerSim.settledBendM,
      firstTouchFrame: flyerSim.firstTouchFrame,
      settledFrame: flyerSim.settledFrame,
      facingUpAtLand: flyerSim.facingUpAtLand,
    },
    leavesPeakBendM: leaves.map((l) => l.sim.peakMidAirBendM),
    enclosure: audit.enclosure,
    propAudit: audit.propAudit,
  }

  // ---- 8. Render Frame (100% Backward-Seek Safe) ----
  window.frameAt = (f) => {
    const isNight = f >= 144
    const rainInt = isNight ? 1.0 : 0.0
    const lightning = (f >= 292 && f <= 299)
      ? Math.max(0, (1 - Math.abs(f - 294) / 4.5)) * (f === 296 ? 0.35 : 1.0)
      : 0.0

    skydome.draw(isNight, lightning)
    skyline.setNight(isNight)
    rowLeft.setNight(isNight)
    rowRight.setNight(isNight)
    bts.setNight(isNight, lightning)
    utility.setNight(isNight)
    lightboxes.forEach((lb) => lb.setNight(isNight))
    noodleCart.setNight(isNight)
    grillCart.setNight(isNight)

    // Lighting transition: Overcast Dusk -> Stormy Night + Lightning Flash
    if (isNight) {
      ambLight.color.copy(lerpColor('#3f5578', '#cde6ff', lightning * 0.85))
      ambLight.intensity = 0.62 + lightning * 0.65
      hemiLight.color.copy(lerpColor('#5575a6', '#e0f0ff', lightning * 0.8))
      hemiLight.groundColor.set('#1f2c3f')
      hemiLight.intensity = 0.58 + lightning * 0.5
      keyLight.color.copy(lerpColor('#94baff', '#f0f8ff', lightning * 0.9))
      keyLight.intensity = 0.85 + lightning * 1.9
      lampPts.forEach((pt) => { pt.intensity = 1.65 })
    } else {
      ambLight.color.set('#d8cbbd')
      ambLight.intensity = 0.62
      hemiLight.color.set('#cbd4e3')
      hemiLight.groundColor.set('#5c524d')
      hemiLight.intensity = 0.72
      keyLight.color.set('#ffe0bd')
      keyLight.intensity = 1.28
      lampPts.forEach((pt) => { pt.intensity = 0.0 })
    }

    wetRefls.forEach((r) => { r.material.opacity = isNight ? 0.32 + 0.16 * lightning : 0.0 })
    worldFog.color.copy(isNight ? lerpColor('#132036', '#6d8cb0', lightning * 0.72) : new T.Color('#8e8994'))
    worldFog.near = isNight ? 10 : 15
    worldFog.far = isNight ? 46 : 58

    // Apply pre-simulated Verlet cloth meshes directly in world space!
    Phys.applyClothFrame(flyerGeo, flyerSim.frames[f])
    const fs = flyerSim.states[f]
    const wetTint = lerpColor('#ffffff', '#8494a3', fs.wetFrac * 0.52)
    flyerFrontMat.color.copy(wetTint)
    flyerBackMat.color.copy(wetTint)

    leaves.forEach((lf) => {
      Phys.applyClothFrame(lf.geo, lf.sim.frames[f])
    })

    rain.update(f, rainInt, lightning > 0.3 ? '#f0f8ff' : '#bddfff')
    puddle.update(f, rainInt)

    const cur = cameraParamsAt(f)
    const prev = cameraParamsAt(Math.max(0, f - 1))
    Cam.applyCamera(camera, cur)

    // Real 3D Bangkok Taxi Match-Cut Wipe (f138..150, genuine 3D depth occlusion!)
    if (f >= 138 && f <= 150) {
      const wu = (f - 138) / 12
      const localX = lerp(-5.0, 5.0, wu)
      const fwd = new T.Vector3(0, 0, -1).applyQuaternion(camera.quaternion)
      const right = new T.Vector3(1, 0, 0).applyQuaternion(camera.quaternion)
      const up = new T.Vector3(0, 1, 0).applyQuaternion(camera.quaternion)
      taxi3d.group.visible = true
      taxi3d.group.position.copy(camera.position)
        .addScaledVector(fwd, 3.45)
        .addScaledVector(right, localX)
        .addScaledVector(up, -0.92)
      // Align Taxi +X along camera right, +Y along camera up, +Z toward camera (-fwd)
      const basis = new T.Matrix4().makeBasis(right, up, fwd.clone().negate())
      taxi3d.group.quaternion.setFromRotationMatrix(basis)
      taxi3d.setWheelSpin(-wu * 18.0)
    } else {
      taxi3d.group.visible = false
    }

    // Smart 2D P9 Zombies revealed after the 3D Taxi rain wipe
    const zTint = lerpColor('#4d688a', '#eff7ff', lightning * 0.90)
    ;[zHero, zLeft, zRight].forEach((z) => z.mat.color.copy(zTint))
    zHero.update(f, cur.eye, {
      at: [0.0, 0, -11.2], yaw: 0,
      motion: f < 292 ? 'stagger' : 'lunge',
      u: f >= 292 ? clamp((f - 292) / 32) : 0,
      visible: f >= 144,
    })
    zLeft.update(f, cur.eye, {at: [-1.55, 0, -13.0], yaw: 12, motion: 'stagger', visible: f >= 144})
    zRight.update(f, cur.eye, {at: [1.55, 0, -13.4], yaw: -14, motion: 'stagger', visible: f >= 144})

    renderer.render(world, camera)
    ctx.drawImage(canvas, 0, 0)

    const {vx, vy, panVel} = Cam.screenPanVelocity(T, camera, prev, cur)
    const wipeBoost = (f >= 139 && f <= 149) ? 0.12 : 0
    post.applyWhipBlur(ctx, output, panVel + wipeBoost, wipeBoost ? 1 : vx, wipeBoost ? 0 : vy, {maxStreak: wipeBoost ? 30 : 18})

    const isTrack = f >= 55 && f <= 219
    post.applyShallowDoF(ctx, output, {
      amount: isTrack ? 0.36 : 0.18,
      blurPx: isTrack ? 2.8 : 1.9,
      focalX: 0.5,
      focalY: f >= 239 ? 0.48 : 0.52,
    })
    post.applyLensRaindrops(ctx, f, rainInt)
    post.applyGradeAndVignette(ctx, {
      tintRgba: isNight ? null : 'rgba(180, 128, 92, 0.06)',
      flashRgba: lightning > 0.05 ? `rgba(225, 242, 255, ${(lightning * 0.28).toFixed(3)})` : null,
      bloom: isNight ? {x: 0.5, y: 0.25, r0: 0.04, r1: 0.85, c0: 'rgba(110,165,235,0.14)', c1: 'rgba(30,65,120,0.05)'} : null,
      vignetteAlpha: isNight ? 0.42 : 0.24,
    })

    return {png: output.toDataURL('image/png').split(',')[1]}
  }
}
