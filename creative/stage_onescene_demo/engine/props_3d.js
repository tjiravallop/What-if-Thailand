// Reusable True HD-2D 3D Bangkok Prop & Architecture Kit for One-Scene 2.5D stages.
// Attaches window.OneSceneProps3D.
// Look-Dev: F3 Stepped Toon shading (4-band DataTexture) + #0B1C29 ink edges + real ShadowMap.
// Zero Math.random() — 100% deterministic.
(function (root) {
  function seeded(seed) {
    let s = (seed >>> 0) || 1
    return () => {
      s = (s * 1664525 + 1013904223) >>> 0
      return s / 4294967296
    }
  }

  function createToonGradientMap(T) {
    const data = new Uint8Array([82, 152, 218, 255])
    const tex = new T.DataTexture(data, 4, 1, T.RedFormat)
    tex.minFilter = T.NearestFilter
    tex.magFilter = T.NearestFilter
    tex.generateMipmaps = false
    tex.needsUpdate = true
    return tex
  }

  function makeToonMat(T, gradientMap, opts = {}) {
    const cfg = {
      gradientMap,
      color: opts.color ?? '#ffffff',
      fog: opts.fog !== false,
      side: opts.side ?? T.FrontSide,
    }
    if (opts.map) cfg.map = opts.map
    if (opts.emissive !== undefined) {
      cfg.emissive = new T.Color(opts.emissive)
      cfg.emissiveIntensity = opts.emissiveIntensity ?? 1.0
    }
    if (opts.emissiveMap) cfg.emissiveMap = opts.emissiveMap
    if (opts.transparent) {
      cfg.transparent = true
      cfg.opacity = opts.opacity ?? 1.0
      cfg.depthWrite = opts.depthWrite !== undefined ? opts.depthWrite : false
    }
    if (opts.alphaTest) cfg.alphaTest = opts.alphaTest
    if (opts.polygonOffset) {
      cfg.polygonOffset = true
      cfg.polygonOffsetFactor = opts.polygonOffsetFactor ?? 1
      cfg.polygonOffsetUnits = opts.polygonOffsetUnits ?? 1
    }
    return new T.MeshToonMaterial(cfg)
  }

  function addInkOutline(T, mesh, {thresholdDeg = 28, color = '#0B1C29', opacity = 0.88} = {}) {
    if (!mesh || !mesh.geometry) return null
    const edgeGeo = new T.EdgesGeometry(mesh.geometry, thresholdDeg)
    const edgeMat = new T.LineBasicMaterial({
      color,
      transparent: opacity < 1,
      opacity,
    })
    const line = new T.LineSegments(edgeGeo, edgeMat)
    line.userData.role = 'ink_outline'
    line.raycast = () => {}
    mesh.add(line)
    return line
  }

  function enableShadow(group, cast = true, receive = true) {
    group.traverse((obj) => {
      if (!obj.isMesh) return
      if (obj.userData.role === 'ink_outline' || obj.userData.role === 'light_halo') return
      if (obj.material && obj.material.blending === 2) return // AdditiveBlending
      obj.castShadow = cast
      obj.receiveShadow = receive
    })
  }

  function tagRole(obj, role, overwrite = false) {
    obj.traverse((child) => {
      if (child.isMesh && (overwrite || !child.userData.role)) {
        child.userData.role = role
      }
    })
  }

  function makeBox(T, gradientMap, w, h, d, matOpts, inkOpts = null) {
    const mat = matOpts.isMaterial ? matOpts : makeToonMat(T, gradientMap, matOpts)
    const mesh = new T.Mesh(new T.BoxGeometry(w, h, d), mat)
    mesh.userData.role = 'solid_3d_prop'
    if (inkOpts !== false) addInkOutline(T, mesh, inkOpts || {})
    return mesh
  }

  function makeCyl(T, gradientMap, rt, rb, h, segs, matOpts, inkOpts = false) {
    const mat = matOpts.isMaterial ? matOpts : makeToonMat(T, gradientMap, matOpts)
    const mesh = new T.Mesh(new T.CylinderGeometry(rt, rb, h, segs), mat)
    mesh.userData.role = 'solid_3d_prop'
    if (inkOpts) addInkOutline(T, mesh, inkOpts)
    return mesh
  }

  function cropOpaqueCanvas(img, cropTopFrac = 0.28, bgHex = '#6c7c82') {
    const sy = Math.round(img.height * cropTopFrac)
    const sh = Math.max(16, img.height - sy)
    const cv = document.createElement('canvas')
    cv.width = img.width
    cv.height = sh
    const g = cv.getContext('2d')
    g.fillStyle = bgHex
    g.fillRect(0, 0, cv.width, cv.height)
    g.drawImage(img, 0, sy, img.width, sh, 0, 0, cv.width, sh)
    return cv
  }

  function makeCanvasTex(T, cv, maxAniso = 4, wrap = false) {
    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    tex.generateMipmaps = true
    tex.minFilter = T.LinearMipmapLinearFilter
    tex.magFilter = T.LinearFilter
    tex.anisotropy = maxAniso
    if (wrap) {
      tex.wrapS = T.RepeatWrapping
      tex.wrapT = T.ClampToEdgeWrapping
    }
    tex.needsUpdate = true
    return tex
  }

  function makeAwningTex(T, c1 = '#c9382e', c2 = '#f0ebe0', maxAniso = 4) {
    const cv = document.createElement('canvas')
    cv.width = 128; cv.height = 64
    const g = cv.getContext('2d')
    for (let i = 0; i < 8; i++) {
      g.fillStyle = i % 2 === 0 ? c1 : c2
      g.fillRect(i * 16, 0, 16, 64)
    }
    g.fillStyle = 'rgba(11,28,41,0.22)'
    g.fillRect(0, 54, 128, 10)
    return makeCanvasTex(T, cv, maxAniso, true)
  }

  function makeHazardTex(T, maxAniso = 4) {
    const cv = document.createElement('canvas')
    cv.width = 128; cv.height = 64
    const g = cv.getContext('2d')
    g.fillStyle = '#e5b822'; g.fillRect(0, 0, 128, 64)
    g.fillStyle = '#182026'
    for (let x = -64; x < 192; x += 28) {
      g.beginPath()
      g.moveTo(x, 0); g.lineTo(x + 14, 0); g.lineTo(x - 10, 64); g.lineTo(x - 24, 64)
      g.closePath(); g.fill()
    }
    return makeCanvasTex(T, cv, maxAniso, true)
  }

  function makeSkylineWinTex(T, seed = 41, maxAniso = 4) {
    const rng = seeded(seed)
    const cv = document.createElement('canvas')
    cv.width = 128; cv.height = 256
    const g = cv.getContext('2d')
    g.fillStyle = '#090e18'; g.fillRect(0, 0, 128, 256)
    for (let row = 0; row < 20; row++) {
      for (let col = 0; col < 8; col++) {
        if (rng() > 0.42) continue
        const warm = rng() > 0.25
        g.fillStyle = warm ? (rng() > 0.5 ? '#ffd485' : '#ffba62') : '#9ad0ff'
        g.globalAlpha = 0.45 + rng() * 0.55
        g.fillRect(col * 16 + 3, row * 12 + 4, 10, 6)
      }
    }
    g.globalAlpha = 1
    return makeCanvasTex(T, cv, maxAniso, false)
  }

  // ---- 1. Mandatory 360° Skydome + Skyline Ring ----
  function createSkydome360(T, {radius = 68} = {}) {
    const cv = document.createElement('canvas')
    cv.width = 1024; cv.height = 512
    const g = cv.getContext('2d')
    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    tex.wrapS = T.RepeatWrapping
    tex.wrapT = T.ClampToEdgeWrapping

    const mat = new T.MeshBasicMaterial({
      map: tex,
      side: T.BackSide,
      fog: false,
      depthWrite: false,
    })
    const mesh = new T.Mesh(new T.SphereGeometry(radius, 36, 22), mat)
    mesh.renderOrder = -10
    mesh.userData.role = 'skydome_360'

    let lastKey = ''
    function draw(isNight, lightning = 0) {
      const lQ = Math.round(lightning * 20)
      const key = `${isNight ? 1 : 0}|${lQ}`
      if (key === lastKey) return
      lastKey = key
      const w = 1024, h = 512
      const cTop = new T.Color(isNight ? '#081022' : '#4a6080')
      const cMid = new T.Color(isNight ? '#152540' : '#7b8090')
      const cHor = new T.Color(isNight ? '#243a5c' : '#c08e72')
      const cBot = new T.Color(isNight ? '#0e1726' : '#3a424c')
      if (isNight && lightning > 0) {
        const fl = new T.Color('#d2ebff')
        cTop.lerp(fl, lightning * 0.62)
        cMid.lerp(fl, lightning * 0.72)
        cHor.lerp(fl, lightning * 0.80)
      }
      const grad = g.createLinearGradient(0, 0, 0, h)
      grad.addColorStop(0.00, '#' + cTop.getHexString())
      grad.addColorStop(0.32, '#' + cMid.getHexString())
      grad.addColorStop(0.50, '#' + cHor.getHexString())
      grad.addColorStop(0.58, '#' + cBot.getHexString())
      grad.addColorStop(1.00, '#' + cBot.getHexString())
      g.fillStyle = grad
      g.fillRect(0, 0, w, h)

      // Wrap-around monsoon cloud bands seamless across x=0/1024
      const rng = seeded(717)
      for (let i = 0; i < 24; i++) {
        const cx = rng() * w
        const cy = (0.08 + rng() * 0.36) * h
        const rw = 80 + rng() * 140
        const rh = 14 + rng() * 26
        const a = isNight ? 0.32 + lightning * 0.32 : 0.22
        const rr = Math.round((isNight ? 28 : 82) + lightning * 195)
        const gg = Math.round((isNight ? 42 : 84) + lightning * 205)
        const bb = Math.round((isNight ? 68 : 98) + lightning * 185)
        g.fillStyle = `rgba(${rr},${gg},${bb},${a.toFixed(3)})`
        for (const ox of [-w, 0, w]) {
          g.beginPath(); g.ellipse(cx + ox, cy, rw, rh, 0, 0, Math.PI * 2); g.fill()
        }
      }

      // Soft horizon city glow haze (dusk sunset vs Bangkok night haze)
      const hGlow = g.createLinearGradient(0, h * 0.38, 0, h * 0.56)
      hGlow.addColorStop(0, 'rgba(0,0,0,0)')
      hGlow.addColorStop(0.7, isNight ? 'rgba(65,115,180,0.22)' : 'rgba(235,165,115,0.24)')
      hGlow.addColorStop(1, 'rgba(0,0,0,0)')
      g.fillStyle = hGlow; g.fillRect(0, h * 0.38, w, h * 0.18)

      // Lightning bolt in the -Z sky quadrant (Three Sphere BackSide maps -Z near u=0.25)
      if (isNight && lightning > 0.3) {
        const lx = w * 0.74
        g.save()
        g.strokeStyle = `rgba(238,249,255,${Math.min(1, lightning).toFixed(3)})`
        g.shadowColor = '#a8d8ff'
        g.shadowBlur = 18
        g.lineWidth = 4.5
        g.beginPath()
        g.moveTo(lx, h * 0.08)
        g.lineTo(lx - 18, h * 0.18)
        g.lineTo(lx + 10, h * 0.25)
        g.lineTo(lx - 22, h * 0.38)
        g.lineTo(lx - 6, h * 0.48)
        g.stroke()
        g.lineWidth = 2.0
        g.beginPath()
        g.moveTo(lx + 10, h * 0.25)
        g.lineTo(lx + 34, h * 0.34)
        g.stroke()
        g.restore()
      }
      tex.needsUpdate = true
    }
    draw(false, 0)
    return {mesh, draw}
  }

  function createSkylineRing3D(T, gradientMap, {radius = 32, count = 28, seed = 901, maxAniso = 4} = {}) {
    const group = new T.Group()
    group.userData.propType = '3d_solid'
    const rng = seeded(seed)
    const winTex = makeSkylineWinTex(T, seed + 5, maxAniso)
    const duskColors = ['#546173', '#495668', '#606b7c', '#4c5261', '#5a6875']
    const towerMats = []
    for (let i = 0; i < count; i++) {
      const ang = (i / count) * Math.PI * 2 + (rng() - 0.5) * 0.08
      const r = radius + (rng() - 0.3) * 11
      const w = 4.6 + rng() * 4.8
      const d = 4.4 + rng() * 4.8
      const h = 15 + rng() * 24
      const baseCol = duskColors[i % duskColors.length]
      const mat = makeToonMat(T, gradientMap, {
        color: baseCol,
        emissive: '#ffd285',
        emissiveMap: winTex,
        emissiveIntensity: 0.12,
      })
      towerMats.push(mat)
      const b = new T.Mesh(new T.BoxGeometry(w, h, d), mat)
      b.position.set(Math.sin(ang) * r, h * 0.5 - 0.5, Math.cos(ang) * r)
      b.rotation.y = -ang + (rng() - 0.5) * 0.25
      b.castShadow = false
      b.receiveShadow = false
      b.userData.role = 'skyline_3d'
      group.add(b)

      // Rooftop mechanical penthouse + beacon antenna
      const phW = w * (0.35 + rng() * 0.25)
      const phD = d * (0.35 + rng() * 0.25)
      const phH = 1.6 + rng() * 2.4
      const ph = new T.Mesh(new T.BoxGeometry(phW, phH, phD), makeToonMat(T, gradientMap, {color: '#3c4654'}))
      ph.position.set(0, h * 0.5 + phH * 0.5, 0)
      ph.userData.role = 'skyline_3d'
      b.add(ph)
      if (rng() > 0.45) {
        const ant = new T.Mesh(new T.CylinderGeometry(0.06, 0.12, 4.5, 5), makeToonMat(T, gradientMap, {color: '#2c333d'}))
        ant.position.set(0, phH * 0.5 + 2.25, 0)
        ant.userData.role = 'skyline_3d'
        ph.add(ant)
        const beacon = new T.Mesh(
          new T.SphereGeometry(0.18, 6, 6),
          new T.MeshBasicMaterial({color: '#ff4242', fog: false})
        )
        beacon.position.set(0, 2.25, 0)
        beacon.userData.role = 'skyline_3d'
        ant.add(beacon)
      }
    }
    function setNight(isNight) {
      towerMats.forEach((m) => {
        m.emissiveIntensity = isNight ? 0.65 : 0.10
      })
    }
    return {group, setNight}
  }

  // ---- 2. Solid 3D Thai Shophouse Row (Rooftops, Water Tanks, Balconies, AC, Awnings) ----
  function createShophouseRow3D(T, gradientMap, {
    facadeImg, side = -1, zStart = 6.5, zEnd = -20.5, xFront = 3.72, depth = 7.4, maxAniso = 4,
  } = {}) {
    const group = new T.Group()
    group.userData.propType = '3d_solid'
    const cropCv = cropOpaqueCanvas(facadeImg, 0.28, '#6a7a80')
    const baseWallMat = makeToonMat(T, gradientMap, {color: '#738286'})
    const roofMat = makeToonMat(T, gradientMap, {color: '#4e5963'})
    const parapetMat = makeToonMat(T, gradientMap, {color: '#637178'})
    const steelMat = makeToonMat(T, gradientMap, {color: '#a6b6bf'})
    const darkMetal = makeToonMat(T, gradientMap, {color: '#263038'})
    const acMat = makeToonMat(T, gradientMap, {color: '#d4dbe0'})
    const awningTexA = makeAwningTex(T, side < 0 ? '#2b6cb0' : '#c0392b', '#ebe6dc', maxAniso)
    const awningTexB = makeAwningTex(T, side < 0 ? '#1f7a5c' : '#d68224', '#ebe6dc', maxAniso)

    const bays = [
      {len: 6.8, h: 7.2},
      {len: 6.6, h: 7.9},
      {len: 6.9, h: 7.4},
      {len: 6.7, h: 8.2},
    ]
    const totalLen = Math.abs(zStart - zEnd)
    const sumLen = bays.reduce((a, b) => a + b.len, 0)
    const scaleZ = totalLen / sumLen

    let zCursor = zStart
    const winMats = []
    bays.forEach((bay, bi) => {
      const lenZ = bay.len * scaleZ
      const zCenter = zCursor - lenZ * 0.5
      const u0 = bi / bays.length
      const u1 = (bi + 1) / bays.length

      // Crop bay slice into its own opaque canvas so street facade UVs map cleanly
      const bx0 = Math.floor(u0 * cropCv.width)
      const bw = Math.max(16, Math.ceil((u1 - u0) * cropCv.width))
      const sliceCv = document.createElement('canvas')
      sliceCv.width = bw; sliceCv.height = cropCv.height
      sliceCv.getContext('2d').drawImage(cropCv, bx0, 0, bw, cropCv.height, 0, 0, bw, cropCv.height)
      const sliceTex = makeCanvasTex(T, sliceCv, maxAniso, false)
      const facadeMat = makeToonMat(T, gradientMap, {map: sliceTex, color: '#e6e8e8'})

      // Solid multi-material building mass (street wall uses F3 illustrated facade!)
      // BoxGeometry material order: +X, -X, +Y, -Y, +Z, -Z
      const mats = [
        side < 0 ? facadeMat : baseWallMat,
        side > 0 ? facadeMat : baseWallMat,
        roofMat,
        baseWallMat,
        baseWallMat,
        baseWallMat,
      ]
      const bldg = new T.Mesh(new T.BoxGeometry(depth, bay.h, lenZ), mats)
      bldg.position.set(side * (xFront + depth * 0.5), bay.h * 0.5, zCenter)
      bldg.userData.role = 'solid_3d_prop'
      addInkOutline(T, bldg, {thresholdDeg: 35, opacity: 0.72})
      group.add(bldg)

      // Rooftop slab + parapet wall (visible during Crane Drop!)
      const xCenter = side * (xFront + depth * 0.5)
      const parapet = makeBox(T, gradientMap, depth + 0.14, 0.56, lenZ + 0.14, parapetMat, {opacity: 0.65})
      parapet.position.set(xCenter, bay.h + 0.28, zCenter)
      parapet.userData.role = 'rooftop_3d'
      group.add(parapet)

      // Recessed roof deck cap slightly inside parapet
      const deck = makeBox(T, gradientMap, depth - 0.7, 0.16, lenZ - 0.7, {color: '#3f4952'}, false)
      deck.position.set(xCenter, bay.h + 0.50, zCenter)
      deck.userData.role = 'rooftop_3d'
      group.add(deck)

      // 3D Stainless-steel rooftop water tanks on legs
      const tankCount = bi % 2 === 0 ? 2 : 1
      for (let ti = 0; ti < tankCount; ti++) {
        const tz = zCenter + (tankCount === 1 ? 0.6 : (ti === 0 ? -1.1 : 0.9))
        const tx = side * (xFront + 2.2 + ti * 0.6)
        const tankGrp = new T.Group()
        tankGrp.position.set(tx, bay.h + 0.56, tz)
        const stand = makeBox(T, gradientMap, 1.05, 0.45, 1.05, darkMetal)
        stand.position.y = 0.225
        tankGrp.add(stand)
        const body = makeCyl(T, gradientMap, 0.52, 0.52, 1.25, 12, steelMat)
        body.position.y = 1.07
        tankGrp.add(body)
        const lid = new T.Mesh(new T.ConeGeometry(0.55, 0.28, 12), steelMat)
        lid.position.y = 1.83
        lid.userData.role = 'solid_3d_prop'
        tankGrp.add(lid)
        tankGrp.userData.role = 'rooftop_3d'
        group.add(tankGrp)
      }

      // Rooftop staircase shed & TV antenna
      const shed = makeBox(T, gradientMap, 2.3, 1.85, 2.1, {color: '#5a6870'})
      shed.position.set(side * (xFront + depth - 1.9), bay.h + 1.48, zCenter - 1.2)
      shed.userData.role = 'rooftop_3d'
      group.add(shed)
      const pole = makeCyl(T, gradientMap, 0.03, 0.04, 2.2, 6, darkMetal)
      pole.position.set(side * (xFront + 1.1), bay.h + 1.65, zCenter + 1.8)
      pole.userData.role = 'rooftop_3d'
      group.add(pole)
      const bar = makeBox(T, gradientMap, 0.04, 0.04, 1.1, steelMat, false)
      bar.position.set(side * (xFront + 1.1), bay.h + 2.55, zCenter + 1.8)
      group.add(bar)

      // Street-facing protruding 3D concrete balconies + railings
      const xFace = side * xFront
      const dirIn = -side // points toward road center (0)
      for (const by of [3.15, 5.45]) {
        if (by + 1.1 > bay.h) continue
        const bal = makeBox(T, gradientMap, 0.56, 0.14, lenZ * 0.84, {color: '#7f8c91'})
        bal.position.set(xFace + dirIn * 0.28, by, zCenter)
        group.add(bal)
        const rail = makeBox(T, gradientMap, 0.05, 0.06, lenZ * 0.84, darkMetal, false)
        rail.position.set(xFace + dirIn * 0.53, by + 0.72, zCenter)
        group.add(rail)
        for (let rz = -lenZ * 0.38; rz <= lenZ * 0.38; rz += 1.25) {
          const post = makeBox(T, gradientMap, 0.05, 0.72, 0.05, darkMetal, false)
          post.position.set(xFace + dirIn * 0.53, by + 0.36, zCenter + rz)
          group.add(post)
        }
      }

      // 3D AC compressor units mounted on wall brackets
      for (const [ay, azOff] of [[3.55, -1.6], [5.85, 1.35], [3.55, 1.8]]) {
        if (ay + 0.6 > bay.h) continue
        const ac = makeBox(T, gradientMap, 0.34, 0.48, 0.68, acMat, {opacity: 0.8})
        ac.position.set(xFace + dirIn * 0.20, ay, zCenter + azOff)
        group.add(ac)
        const fan = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 0.04, 10), darkMetal)
        fan.rotation.z = Math.PI / 2
        fan.position.set(xFace + dirIn * 0.36, ay, zCenter + azOff - 0.1)
        fan.userData.role = 'solid_3d_prop'
        group.add(fan)
      }

      // 3D Sloped striped canvas shopfront awnings protruding over sidewalk
      const awMat = makeToonMat(T, gradientMap, {map: bi % 2 === 0 ? awningTexA : awningTexB, side: T.DoubleSide})
      const aw = new T.Mesh(new T.BoxGeometry(0.95, 0.07, lenZ * 0.88), awMat)
      aw.position.set(xFace + dirIn * 0.46, 2.55, zCenter)
      aw.rotation.z = side < 0 ? -0.34 : 0.34
      aw.userData.role = 'solid_3d_prop'
      addInkOutline(T, aw, {opacity: 0.7})
      group.add(aw)

      // Subtle glowing 2nd/3rd-floor night window decals flush against facade
      for (let wi = 0; wi < 3; wi++) {
        if (bi === 1 && wi === 2) continue
        const wm = makeToonMat(T, gradientMap, {
          color: '#1b2633',
          emissive: wi % 2 === 0 ? '#ffd080' : '#ffaa55',
          emissiveIntensity: 0.0,
        })
        winMats.push(wm)
        const wy = wi % 2 === 0 ? 3.95 : 6.15
        if (wy + 0.5 > bay.h) continue
        const wz = zCenter + (wi - 1) * 1.9
        const pane = new T.Mesh(new T.BoxGeometry(0.06, 0.78, 0.92), wm)
        pane.position.set(xFace + dirIn * 0.04, wy, wz)
        pane.userData.role = 'solid_3d_prop'
        group.add(pane)
      }

      zCursor -= lenZ
    })

    enableShadow(group, true, true)
    function setNight(isNight) {
      winMats.forEach((m, i) => {
        m.emissiveIntensity = isNight ? (i % 3 === 0 ? 0.85 : 0.42) : 0.0
      })
    }
    return {group, setNight}
  }

  // ---- 3. Full 3D BTS Elevated Viaduct + Skytrain Car + 3D Station Gantry Box ----
  function createBTSViaduct3D(T, gradientMap, {asokSignTex, z = -18.5, maxAniso = 4} = {}) {
    const group = new T.Group()
    group.userData.propType = '3d_solid'
    const concMat = makeToonMat(T, gradientMap, {color: '#8f989c'})
    const darkConc = makeToonMat(T, gradientMap, {color: '#636d73'})
    const steelMat = makeToonMat(T, gradientMap, {color: '#2c353d'})
    const hazTex = makeHazardTex(T, maxAniso)
    const hazMat = makeToonMat(T, gradientMap, {map: hazTex})

    // 4 twin concrete piers with hazard plinths & hammerhead crossbeams
    for (const px of [-12.2, -4.15, 4.15, 12.2]) {
      const plinth = makeBox(T, gradientMap, 1.55, 0.72, 1.55, hazMat)
      plinth.position.set(px, 0.36, z)
      group.add(plinth)
      const col = makeCyl(T, gradientMap, 0.62, 0.72, 4.2, 8, concMat, {thresholdDeg: 24})
      col.position.set(px, 2.8, z)
      group.add(col)
      const cap = makeBox(T, gradientMap, 2.9, 0.78, 3.8, darkConc)
      cap.position.set(px, 5.15, z)
      group.add(cap)
    }

    // Elevated box-girder concrete viaduct deck spanning x=-26..+26
    const deck = makeBox(T, gradientMap, 52, 1.55, 4.8, concMat)
    deck.position.set(0, 6.28, z)
    group.add(deck)
    // Recessed underside ceiling ribs
    for (let rx = -20; rx <= 20; rx += 2.6) {
      const rib = makeBox(T, gradientMap, 0.24, 0.22, 4.5, darkConc, false)
      rib.position.set(rx, 5.42, z)
      group.add(rib)
    }
    // Side acoustic parapet walls
    for (const sz of [-2.25, 2.25]) {
      const wall = makeBox(T, gradientMap, 52, 1.05, 0.30, {color: '#a3adb2'})
      wall.position.set(0, 7.55, z + sz)
      group.add(wall)
      const blueBand = makeBox(T, gradientMap, 52, 0.22, 0.34, {color: '#23599c'}, false)
      blueBand.position.set(0, 7.45, z + sz)
      group.add(blueBand)
    }

    // Station canopy roof overhead
    const roof = makeBox(T, gradientMap, 22, 0.28, 7.2, {color: '#46525c'})
    roof.position.set(0, 9.6, z)
    group.add(roof)
    for (const cx of [-8.5, -3.0, 3.0, 8.5]) {
      for (const cz of [-2.1, 2.1]) {
        const st = makeBox(T, gradientMap, 0.26, 2.2, 0.26, steelMat)
        st.position.set(cx, 8.45, z + cz)
        group.add(st)
      }
    }

    // Bonus 3D Bangkok BTS Skytrain cars on upper track!
    const trainMat = makeToonMat(T, gradientMap, {color: '#e8edf0'})
    const winMat = makeToonMat(T, gradientMap, {color: '#1b2633', emissive: '#ffdf9e', emissiveIntensity: 0.25})
    for (const tx of [-5.8, 0.8, 7.4]) {
      const car = makeBox(T, gradientMap, 6.2, 2.1, 2.4, trainMat)
      car.position.set(tx, 8.15, z + 0.1)
      group.add(car)
      const stripeR = makeBox(T, gradientMap, 6.24, 0.20, 2.44, {color: '#d43333'}, false)
      stripeR.position.set(tx, 7.55, z + 0.1)
      group.add(stripeR)
      const stripeB = makeBox(T, gradientMap, 6.24, 0.20, 2.44, {color: '#1c539e'}, false)
      stripeB.position.set(tx, 7.33, z + 0.1)
      group.add(stripeB)
      const winBand = makeBox(T, gradientMap, 5.4, 0.72, 2.45, winMat, false)
      winBand.position.set(tx, 8.38, z + 0.1)
      group.add(winBand)
    }

    // Underside fluorescent tube lights
    const tubeMats = []
    for (const lx of [-6.0, -2.0, 2.0, 6.0]) {
      const tm = makeToonMat(T, gradientMap, {color: '#dceeff', emissive: '#bfe2ff', emissiveIntensity: 0.18})
      tubeMats.push(tm)
      const tube = makeBox(T, gradientMap, 1.5, 0.08, 0.16, tm, false)
      tube.position.set(lx, 5.38, z + 1.45)
      group.add(tube)
    }

    // 3D Suspended Overhead Station Sign Lightbox ("E4 อโศก ASOK")
    const gantry = new T.Group()
    gantry.position.set(0, 4.70, z + 2.42)
    for (const sx of [-0.95, 0.95]) {
      const strut = makeBox(T, gradientMap, 0.10, 0.95, 0.10, steelMat)
      strut.position.set(sx, 1.15, -0.10)
      gantry.add(strut)
    }
    const signBox = makeBox(T, gradientMap, 2.52, 1.72, 0.24, steelMat)
    gantry.add(signBox)
    const signMat = new T.MeshBasicMaterial({
      map: asokSignTex,
      color: new T.Color('#dcd8d2'),
      transparent: true,
      alphaTest: 0.05,
    })
    const signFace = new T.Mesh(new T.PlaneGeometry(2.38, 1.58), signMat)
    signFace.position.z = 0.128
    signFace.userData.role = 'decal_on_3d'
    gantry.add(signFace)
    group.add(gantry)

    enableShadow(group, true, true)
    function setNight(isNight, lightning = 0) {
      signMat.color.set(isNight ? '#ffffff' : '#dfd9d0')
      winMat.emissiveIntensity = isNight ? 0.95 : 0.18
      tubeMats.forEach((m) => { m.emissiveIntensity = isNight ? 0.95 + lightning * 0.5 : 0.12 })
    }
    return {group, setNight}
  }

  // ---- 4. Real 3D Utility Poles, Transformer, Swan-Neck Streetlights & Catenary Cables ----
  function createUtilityPolesAndCables3D(T, gradientMap, {
    poleZ = [-4.6, -9.2, -13.8],
    xPole = 2.98,
    lampCoords = [[2.92, -4.6], [-2.92, -11.4]],
  } = {}) {
    const group = new T.Group()
    group.userData.propType = '3d_solid'
    const concMat = makeToonMat(T, gradientMap, {color: '#8f9698'})
    const steelMat = makeToonMat(T, gradientMap, {color: '#343c45'})
    const ceramicMat = makeToonMat(T, gradientMap, {color: '#e6ecef'})
    const cableMat = new T.MeshBasicMaterial({color: '#0e161d'})

    // Concrete square Bangkok poles on BOTH sides + steel crossarms + ceramic insulators
    poleZ.forEach((pz) => {
      for (const side of [-1, 1]) {
        const px = side * xPole
        const pole = makeBox(T, gradientMap, 0.22, 7.1, 0.22, concMat)
        pole.position.set(px, 3.55, pz)
        group.add(pole)
        for (const cy of [6.15, 6.72]) {
          const arm = makeBox(T, gradientMap, 1.35, 0.10, 0.10, steelMat)
          arm.position.set(px - side * 0.35, cy, pz)
          group.add(arm)
          for (const ix of [-0.48, 0.0, 0.48]) {
            const ins = makeCyl(T, gradientMap, 0.04, 0.055, 0.14, 6, ceramicMat)
            ins.position.set(px - side * 0.35 + ix, cy + 0.12, pz)
            group.add(ins)
          }
        }
      }
    })

    // 3D Cylindrical Electrical Transformer mounted on left pole z = -4.6
    const txGrp = new T.Group()
    txGrp.position.set(-xPole + 0.34, 4.35, poleZ[0])
    const txBody = makeCyl(T, gradientMap, 0.32, 0.32, 0.92, 12, {color: '#505b63'}, {opacity: 0.85})
    txGrp.add(txBody)
    for (let a = 0; a < 6; a++) {
      const ang = (a / 6) * Math.PI * 2
      const fin = makeBox(T, gradientMap, 0.04, 0.72, 0.12, steelMat, false)
      fin.position.set(Math.cos(ang) * 0.35, 0, Math.sin(ang) * 0.35)
      fin.rotation.y = -ang
      txGrp.add(fin)
    }
    for (const bx of [-0.14, 0, 0.14]) {
      const bush = makeCyl(T, gradientMap, 0.035, 0.05, 0.24, 6, ceramicMat)
      bush.position.set(bx, 0.58, 0)
      txGrp.add(bush)
    }
    const rack = makeBox(T, gradientMap, 0.55, 0.08, 0.75, steelMat)
    rack.position.set(-0.22, -0.48, 0)
    txGrp.add(rack)
    group.add(txGrp)

    // Helper: sagging catenary TubeGeometry strictly anchored between pA and pB
    function addCable(pA, pB, sag, r = 0.020) {
      const mid = [
        (pA[0] + pB[0]) * 0.5,
        (pA[1] + pB[1]) * 0.5 - sag,
        (pA[2] + pB[2]) * 0.5,
      ]
      const curve = new T.CatmullRomCurve3([
        new T.Vector3(...pA),
        new T.Vector3(
          pA[0] * 0.75 + pB[0] * 0.25,
          pA[1] * 0.75 + pB[1] * 0.25 - sag * 0.76,
          pA[2] * 0.75 + pB[2] * 0.25
        ),
        new T.Vector3(...mid),
        new T.Vector3(
          pA[0] * 0.25 + pB[0] * 0.75,
          pA[1] * 0.25 + pB[1] * 0.75 - sag * 0.76,
          pA[2] * 0.25 + pB[2] * 0.75
        ),
        new T.Vector3(...pB),
      ])
      const mesh = new T.Mesh(new T.TubeGeometry(curve, 16, r, 5, false), cableMat)
      mesh.userData.role = 'solid_3d_prop'
      group.add(mesh)
    }

    // Cross-soi bundled catenary cables (high y=6.05..6.80 so Beat 2 close-up stays clear!)
    poleZ.forEach((pz, pi) => {
      for (let k = 0; k < 5; k++) {
        const yOff = 6.08 + k * 0.14
        const zOff = (k - 2) * 0.06
        addCable([-xPole, yOff, pz + zOff], [xPole, yOff, pz + zOff], 0.34 + k * 0.07 + pi * 0.04, k === 2 ? 0.028 : 0.017)
      }
      // Coiled telecom loops anchored onto the left & right poles
      const loop = new T.Mesh(new T.TorusGeometry(0.24, 0.022, 6, 16), cableMat)
      loop.position.set(-xPole + 0.18, 5.75, pz)
      loop.rotation.y = Math.PI / 2
      loop.userData.role = 'solid_3d_prop'
      group.add(loop)
    })

    // Longitudinal cables running along BOTH sidewalks from front z=+4.8 to BTS z=-18.0
    const zChain = [4.8, ...poleZ, -18.0]
    for (const side of [-1, 1]) {
      for (let zi = 0; zi < zChain.length - 1; zi++) {
        for (let k = 0; k < 4; k++) {
          const px = side * (xPole - 0.12 - k * 0.16)
          const py = 6.18 + (k % 2) * 0.56
          addCable([px, py, zChain[zi]], [px, py, zChain[zi + 1]], 0.28 + (k % 2) * 0.14, 0.018)
        }
      }
    }

    // 3D Curved Swan-Neck Streetlights + emissive cobra-head luminaires + additive halos
    const bulbMats = []
    const halos = []
    const makeGlowCv = () => {
      const cv = document.createElement('canvas')
      cv.width = 128; cv.height = 128
      const g = cv.getContext('2d')
      const gr = g.createRadialGradient(64, 64, 4, 64, 64, 62)
      gr.addColorStop(0, 'rgba(255,214,132,0.92)')
      gr.addColorStop(0.5, 'rgba(255,196,95,0.34)')
      gr.addColorStop(1, 'rgba(255,190,90,0)')
      g.fillStyle = gr; g.fillRect(0, 0, 128, 128)
      return cv
    }
    const glowTex = new T.CanvasTexture(makeGlowCv())
    glowTex.colorSpace = T.SRGBColorSpace
    lampCoords.forEach(([lx, lz]) => {
      const dirIn = lx > 0 ? -1 : 1
      const shaft = makeCyl(T, gradientMap, 0.055, 0.075, 4.4, 8, steelMat)
      shaft.position.set(lx, 2.2, lz)
      group.add(shaft)
      const armCurve = new T.CatmullRomCurve3([
        new T.Vector3(lx, 4.25, lz),
        new T.Vector3(lx + dirIn * 0.35, 4.82, lz),
        new T.Vector3(lx + dirIn * 1.15, 4.86, lz),
      ])
      const arm = new T.Mesh(new T.TubeGeometry(armCurve, 10, 0.042, 6, false), steelMat)
      arm.userData.role = 'solid_3d_prop'
      group.add(arm)
      const head = makeBox(T, gradientMap, 0.42, 0.14, 0.24, steelMat)
      head.position.set(lx + dirIn * 1.25, 4.86, lz)
      group.add(head)
      const bMat = new T.MeshBasicMaterial({color: '#ffe299'})
      bulbMats.push(bMat)
      const bulb = new T.Mesh(new T.BoxGeometry(0.30, 0.05, 0.16), bMat)
      bulb.position.set(lx + dirIn * 1.25, 4.77, lz)
      bulb.userData.role = 'solid_3d_prop'
      group.add(bulb)

      const hMat = new T.MeshBasicMaterial({
        map: glowTex,
        transparent: true,
        opacity: 0.06,
        depthWrite: false,
        blending: T.AdditiveBlending,
        side: T.DoubleSide,
      })
      const halo = new T.Mesh(new T.PlaneGeometry(2.8, 2.8), hMat)
      halo.position.set(lx + dirIn * 1.25, 4.65, lz + 0.05)
      halo.renderOrder = 4
      halo.userData.role = 'light_halo'
      group.add(halo)
      halos.push(halo)
    })

    enableShadow(group, true, true)
    function setNight(isNight) {
      halos.forEach((h) => { h.material.opacity = isNight ? 0.65 : 0.05 })
      bulbMats.forEach((m) => { m.color.set(isNight ? '#fff0bd' : '#c8c4b8') })
    }
    return {group, setNight}
  }

  // ---- 5. 3D Extruded Shopfront Lightbox Sign (uses props_library PNG as decal on 3D box!) ----
  function createShopLightbox3D(T, gradientMap, {tex, w = 1.65, h = 0.65, d = 0.18, side = -1, emissive = true} = {}) {
    const group = new T.Group()
    group.userData.propType = '3d_solid'
    const frameMat = makeToonMat(T, gradientMap, {color: '#2c353d'})
    const box = makeBox(T, gradientMap, w, h, d, frameMat)
    group.add(box)
    const dirWall = side < 0 ? -1 : 1
    for (const sy of [-h * 0.28, h * 0.28]) {
      const brk = makeBox(T, gradientMap, 0.36, 0.06, 0.06, frameMat, false)
      brk.position.set(dirWall * (w * 0.5 + 0.16), sy, 0)
      group.add(brk)
    }
    const faceMat = new T.MeshBasicMaterial({
      map: tex,
      color: new T.Color('#d8d3cc'),
      transparent: true,
      alphaTest: 0.05,
    })
    for (const fz of [d * 0.5 + 0.006, -(d * 0.5 + 0.006)]) {
      const face = new T.Mesh(new T.PlaneGeometry(w - 0.08, h - 0.08), faceMat)
      face.position.z = fz
      if (fz < 0) face.rotation.y = Math.PI
      face.userData.role = 'decal_on_3d'
      group.add(face)
    }
    enableShadow(group, true, true)
    return {
      group,
      setNight(isNight) {
        if (emissive) faceMat.color.set(isNight ? '#ffffff' : '#d8d2ca')
      },
    }
  }

  // ---- 6. 3D Thai Street-Food Cart (Noodle / Charcoal Grill) ----
  function createThaiNoodleCart3D(T, gradientMap, {variant = 'noodle', maxAniso = 4} = {}) {
    const group = new T.Group()
    group.userData.propType = '3d_solid'
    const steelMat = makeToonMat(T, gradientMap, {color: '#b8c4cc'})
    const darkMat = makeToonMat(T, gradientMap, {color: '#253038'})
    const bodyCol = variant === 'noodle' ? '#2e7d8a' : '#b8422b'
    const awningCol = variant === 'noodle' ? '#c9382e' : '#2563a6'

    // Lower painted/stainless cabinet + serving ledge
    const base = makeBox(T, gradientMap, 1.48, 0.72, 0.76, {color: bodyCol})
    base.position.set(0, 0.66, 0)
    group.add(base)
    const counter = makeBox(T, gradientMap, 1.62, 0.07, 0.86, steelMat)
    counter.position.set(0, 1.04, 0)
    group.add(counter)

    // Two large spoked cart wheels + small front caster
    for (const wz of [-0.43, 0.43]) {
      const wheelGrp = new T.Group()
      wheelGrp.position.set(-0.28, 0.34, wz)
      const tire = new T.Mesh(new T.TorusGeometry(0.32, 0.036, 8, 18), darkMat)
      tire.userData.role = 'solid_3d_prop'
      wheelGrp.add(tire)
      const hub = makeCyl(T, gradientMap, 0.06, 0.06, 0.08, 8, steelMat)
      hub.rotation.x = Math.PI / 2
      wheelGrp.add(hub)
      for (let s = 0; s < 6; s++) {
        const sp = makeBox(T, gradientMap, 0.60, 0.025, 0.025, steelMat, false)
        sp.rotation.z = (s * Math.PI) / 6
        wheelGrp.add(sp)
      }
      group.add(wheelGrp)
    }
    const leg = makeBox(T, gradientMap, 0.06, 0.30, 0.66, darkMat)
    leg.position.set(0.55, 0.15, 0)
    group.add(leg)
    // Green/Orange LPG Gas Cylinder tucked underneath side
    const lpg = makeCyl(T, gradientMap, 0.15, 0.15, 0.44, 10, {color: variant === 'noodle' ? '#2c8a52' : '#d66f24'})
    lpg.position.set(0.42, 0.22, 0.22)
    group.add(lpg)
    // Push handle
    const handle = makeBox(T, gradientMap, 0.28, 0.04, 0.62, steelMat)
    handle.position.set(-0.88, 0.96, 0)
    group.add(handle)

    // 4 Corner steel canopy posts
    for (const px of [-0.70, 0.70]) {
      for (const pz of [-0.36, 0.36]) {
        const post = makeBox(T, gradientMap, 0.045, 0.98, 0.045, steelMat, false)
        post.position.set(px, 1.54, pz)
        group.add(post)
      }
    }

    // Translucent 3D glass display cabinet
    const glassMat = makeToonMat(T, gradientMap, {color: '#cfe9f2', transparent: true, opacity: 0.34, depthWrite: false})
    const glassBox = makeBox(T, gradientMap, 0.78, 0.56, 0.54, glassMat, {opacity: 0.65})
    glassBox.position.set(0.24, 1.35, 0)
    group.add(glassBox)

    if (variant === 'noodle') {
      // Stainless soup pot + stacked bowls
      const pot = makeCyl(T, gradientMap, 0.20, 0.18, 0.32, 12, steelMat, {opacity: 0.8})
      pot.position.set(-0.36, 1.23, 0)
      group.add(pot)
      const broth = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 0.03, 12), makeToonMat(T, gradientMap, {color: '#7a4b2a'}))
      broth.position.set(-0.36, 1.38, 0)
      broth.userData.role = 'solid_3d_prop'
      group.add(broth)
      for (let b = 0; b < 3; b++) {
        const bowl = makeCyl(T, gradientMap, 0.09, 0.06, 0.07, 10, {color: '#f0ece4'})
        bowl.position.set(0.12, 1.13 + b * 0.055, 0.08)
        group.add(bowl)
      }
    } else {
      // Glowing charcoal grill trough + skewer bars
      const grill = makeBox(T, gradientMap, 0.52, 0.16, 0.42, darkMat)
      grill.position.set(-0.36, 1.16, 0)
      group.add(grill)
      const coals = new T.Mesh(
        new T.BoxGeometry(0.44, 0.05, 0.34),
        makeToonMat(T, gradientMap, {color: '#ff5d24', emissive: '#ff4d1a', emissiveIntensity: 0.85})
      )
      coals.position.set(-0.36, 1.24, 0)
      coals.userData.role = 'solid_3d_prop'
      group.add(coals)
    }

    // Pitched 3D striped Thai canvas awning roof
    const awTex = makeAwningTex(T, awningCol, '#f2ede2', maxAniso)
    const awMat = makeToonMat(T, gradientMap, {map: awTex})
    for (const side of [-1, 1]) {
      const slope = new T.Mesh(new T.BoxGeometry(1.76, 0.06, 0.64), awMat)
      slope.position.set(0, 2.08, side * 0.27)
      slope.rotation.x = side * 0.30
      slope.userData.role = 'solid_3d_prop'
      addInkOutline(T, slope, {opacity: 0.72})
      group.add(slope)
    }

    // Hanging warm canopy lightbulb
    const bulbMat = new T.MeshBasicMaterial({color: '#ffe08a'})
    const bulb = new T.Mesh(new T.SphereGeometry(0.065, 8, 8), bulbMat)
    bulb.position.set(0, 1.88, 0)
    bulb.userData.role = 'solid_3d_prop'
    group.add(bulb)

    enableShadow(group, true, true)
    return {
      group,
      setNight(isNight) {
        bulbMat.color.set(isNight ? '#fff1b5' : '#dfd8c0')
      },
    }
  }

  // ---- 7. 3D Thai Spirit House Shrine (San Phra Phum) ----
  function createThaiSpiritShrine3D(T, gradientMap) {
    const group = new T.Group()
    group.userData.propType = '3d_solid'
    const cream = makeToonMat(T, gradientMap, {color: '#e6dfd0'})
    const gold = makeToonMat(T, gradientMap, {color: '#d9a428'})
    const redTile = makeToonMat(T, gradientMap, {color: '#a82c24'})
    const marigold = makeToonMat(T, gradientMap, {color: '#f28c18'})

    // 2-step concrete plinth + fluted column + lotus collar
    const step1 = makeBox(T, gradientMap, 0.86, 0.14, 0.86, cream)
    step1.position.y = 0.07
    group.add(step1)
    const step2 = makeBox(T, gradientMap, 0.62, 0.12, 0.62, gold)
    step2.position.y = 0.20
    group.add(step2)
    const col = makeCyl(T, gradientMap, 0.12, 0.15, 0.82, 8, cream, {thresholdDeg: 25})
    col.position.y = 0.67
    group.add(col)
    const collar = makeCyl(T, gradientMap, 0.22, 0.14, 0.12, 8, gold)
    collar.position.y = 1.08
    group.add(collar)

    // Altar terrace + ornate house
    const deck = makeBox(T, gradientMap, 0.72, 0.09, 0.72, gold)
    deck.position.y = 1.17
    group.add(deck)
    const house = makeBox(T, gradientMap, 0.42, 0.36, 0.42, cream)
    house.position.y = 1.39
    group.add(house)
    // Tiny red Fanta offering bottle on altar terrace
    const fanta = makeCyl(T, gradientMap, 0.025, 0.028, 0.12, 6, {color: '#e02424'})
    fanta.position.set(0.24, 1.27, 0.22)
    group.add(fanta)
    // Saffron marigold garland ring draped around collar
    const garland = new T.Mesh(new T.TorusGeometry(0.18, 0.032, 6, 14), marigold)
    garland.rotation.x = Math.PI / 2 - 0.15
    garland.position.y = 1.03
    garland.userData.role = 'solid_3d_prop'
    group.add(garland)

    // 2-Tier Thai gable roof + golden spire (chofa)
    const r1 = new T.Mesh(new T.ConeGeometry(0.46, 0.26, 4), redTile)
    r1.position.y = 1.68
    r1.rotation.y = Math.PI / 4
    r1.userData.role = 'solid_3d_prop'
    addInkOutline(T, r1, {opacity: 0.8})
    group.add(r1)
    const r2 = new T.Mesh(new T.ConeGeometry(0.28, 0.22, 4), gold)
    r2.position.y = 1.88
    r2.rotation.y = Math.PI / 4
    r2.userData.role = 'solid_3d_prop'
    addInkOutline(T, r2, {opacity: 0.8})
    group.add(r2)
    const spire = new T.Mesh(new T.ConeGeometry(0.045, 0.26, 6), gold)
    spire.position.y = 2.10
    spire.userData.role = 'solid_3d_prop'
    group.add(spire)

    enableShadow(group, true, true)
    return {group}
  }

  // ---- 8. 3D BMA 4-Color Public Trash Sorting Bins ----
  function createBMATrashBins3D(T, gradientMap) {
    const group = new T.Group()
    group.userData.propType = '3d_solid'
    const darkHole = makeToonMat(T, gradientMap, {color: '#141a20'})
    const cols = ['#e0b624', '#2d8a4e', '#2a6fb8', '#c93632'] // Yellow, Green, Blue, Red
    cols.forEach((hex, i) => {
      const zOff = (i - 1.5) * 0.34
      const body = makeBox(T, gradientMap, 0.30, 0.56, 0.29, {color: hex})
      body.position.set(0, 0.28, zOff)
      group.add(body)
      const hood = makeBox(T, gradientMap, 0.32, 0.20, 0.31, {color: hex})
      hood.position.set(0, 0.65, zOff)
      group.add(hood)
      const hole = makeBox(T, gradientMap, 0.04, 0.11, 0.20, darkHole, false)
      hole.position.set(-0.15, 0.65, zOff)
      group.add(hole)
    })
    enableShadow(group, true, true)
    return {group}
  }

  // ---- 9. Solid 3D Pink-Green Bangkok Taxi (faces +X for L -> R Match-Cut Wipe!) ----
  function createBangkokTaxi3D(T, gradientMap) {
    const group = new T.Group()
    group.userData.propType = '3d_solid'
    const greenMat = makeToonMat(T, gradientMap, {color: '#64c626'})
    const pinkMat = makeToonMat(T, gradientMap, {color: '#eb2d7f'})
    const glassMat = makeToonMat(T, gradientMap, {color: '#1d2d3d'})
    const darkMat = makeToonMat(T, gradientMap, {color: '#1b2026'})
    const chromeMat = makeToonMat(T, gradientMap, {color: '#dce4ea'})

    // Lower Lime Green skirt + bumpers
    const lower = makeBox(T, gradientMap, 4.32, 0.42, 1.76, greenMat)
    lower.position.set(0, 0.48, 0)
    group.add(lower)
    // Mid-upper Bangkok Taxi Pink beltline + hood + trunk
    const mid = makeBox(T, gradientMap, 4.28, 0.34, 1.74, pinkMat)
    mid.position.set(0, 0.85, 0)
    group.add(mid)
    // Upper Cabin Greenhouse (Pink roof + recessed tinted glass + B-pillar)
    const cabin = makeBox(T, gradientMap, 2.22, 0.56, 1.56, glassMat)
    cabin.position.set(-0.18, 1.24, 0)
    group.add(cabin)
    const roof = makeBox(T, gradientMap, 2.02, 0.12, 1.58, pinkMat)
    roof.position.set(-0.20, 1.53, 0)
    group.add(roof)
    // A/B/C Pillars + door handles
    for (const px of [-1.18, -0.18, 0.82]) {
      for (const pz of [-0.78, 0.78]) {
        const pil = makeBox(T, gradientMap, 0.12, 0.54, 0.08, pinkMat, false)
        pil.position.set(px, 1.24, pz)
        group.add(pil)
      }
    }
    for (const hx of [-0.62, 0.25]) {
      for (const hz of [-0.89, 0.89]) {
        const h = makeBox(T, gradientMap, 0.18, 0.04, 0.04, chromeMat, false)
        h.position.set(hx, 0.86, hz)
        group.add(h)
      }
    }
    // Front grille, side mirrors, black bumper trims
    const grille = makeBox(T, gradientMap, 0.08, 0.24, 0.92, chromeMat)
    grille.position.set(2.14, 0.56, 0)
    group.add(grille)
    for (const pz of [-0.96, 0.96]) {
      const mir = makeBox(T, gradientMap, 0.16, 0.12, 0.14, pinkMat)
      mir.position.set(0.66, 1.05, pz)
      group.add(mir)
    }

    // Glowing 3D amber "TAXI" roof sign pod
    const signCv = document.createElement('canvas')
    signCv.width = 256; signCv.height = 96
    const sg = signCv.getContext('2d')
    sg.fillStyle = '#ffbe2e'; sg.fillRect(0, 0, 256, 96)
    sg.strokeStyle = '#0B1C29'; sg.lineWidth = 8; sg.strokeRect(4, 4, 248, 88)
    sg.fillStyle = '#181818'; sg.font = 'bold 58px sans-serif'; sg.textAlign = 'center'
    sg.fillText('TAXI', 128, 68)
    const taxiSignTex = makeCanvasTex(T, signCv, 4, false)
    const signMat = new T.MeshBasicMaterial({map: taxiSignTex})
    const pod = makeBox(T, gradientMap, 0.62, 0.26, 0.36, signMat)
    pod.position.set(-0.08, 1.72, 0)
    group.add(pod)

    // 4 Rotating 3D Wheels
    const wheels = []
    for (const wx of [-1.32, 1.32]) {
      for (const wz of [-0.84, 0.84]) {
        const wg = new T.Group()
        wg.position.set(wx, 0.32, wz)
        const tire = makeCyl(T, gradientMap, 0.32, 0.32, 0.22, 14, darkMat)
        tire.rotation.x = Math.PI / 2
        wg.add(tire)
        const rim = makeCyl(T, gradientMap, 0.19, 0.19, 0.24, 10, chromeMat)
        rim.rotation.x = Math.PI / 2
        wg.add(rim)
        const bar = makeBox(T, gradientMap, 0.32, 0.05, 0.26, darkMat, false)
        wg.add(bar)
        group.add(wg)
        wheels.push(wg)
      }
    }

    // Twin blazing 3D headlights + soft axial-fade volumetric beam cones pointing +X + taillights
    const hlMat = new T.MeshBasicMaterial({color: '#fff9cc'})
    const tlMat = new T.MeshBasicMaterial({color: '#ff2b2b'})
    const beamCv = document.createElement('canvas')
    beamCv.width = 64; beamCv.height = 128
    const bg = beamCv.getContext('2d')
    const bGrad = bg.createLinearGradient(0, 0, 0, 128)
    bGrad.addColorStop(0.0, 'rgba(255,248,210,0.82)')
    bGrad.addColorStop(0.35, 'rgba(255,240,180,0.28)')
    bGrad.addColorStop(1.0, 'rgba(255,244,196,0.0)')
    bg.fillStyle = bGrad; bg.fillRect(0, 0, 64, 128)
    const beamTex = new T.CanvasTexture(beamCv)
    beamTex.colorSpace = T.SRGBColorSpace
    const coneMat = new T.MeshBasicMaterial({
      map: beamTex,
      transparent: true,
      opacity: 0.36,
      depthWrite: false,
      blending: T.AdditiveBlending,
      side: T.DoubleSide,
    })
    for (const hz of [-0.62, 0.62]) {
      const hl = new T.Mesh(new T.BoxGeometry(0.08, 0.16, 0.28), hlMat)
      hl.position.set(2.15, 0.72, hz)
      hl.userData.role = 'solid_3d_prop'
      group.add(hl)
      const beam = new T.Mesh(new T.ConeGeometry(0.68, 3.0, 14, 1, true), coneMat)
      beam.rotation.z = Math.PI / 2
      beam.position.set(3.64, 0.68, hz)
      beam.renderOrder = 6
      beam.userData.role = 'light_halo'
      group.add(beam)
      const tl = new T.Mesh(new T.BoxGeometry(0.08, 0.16, 0.26), tlMat)
      tl.position.set(-2.15, 0.76, hz)
      tl.userData.role = 'solid_3d_prop'
      group.add(tl)
    }

    enableShadow(group, true, true)
    return {
      group,
      setWheelSpin(rad) {
        wheels.forEach((w) => { w.rotation.z = rad })
      },
    }
  }

  // ---- 10. Scene-Graph Auditor for Strict 5-Gate Auto-QA ----
  const ALLOWED_PLANE_ROLES = new Set([
    'character_standee',
    'cloth_softbody',
    'ground_surface',
    'puddle_fx',
    'wet_reflection',
    'light_halo',
    'decal_on_3d',
    'contact_ao',
  ])

  function auditScene(world) {
    let hasSkydome360 = false
    let skylineCount = 0
    let rooftopCount = 0
    let solid3DPropCount = 0
    let characterStandeeCount = 0
    const illegalFlatProps = []
    const countedGroups = new Set()

    world.traverse((obj) => {
      if (obj.userData && obj.userData.propType === '3d_solid' && !countedGroups.has(obj.uuid)) {
        countedGroups.add(obj.uuid)
        solid3DPropCount++
      }
      if (!obj.isMesh) return
      const role = obj.userData?.role || ''
      if (role === 'skydome_360' && obj.geometry?.type === 'SphereGeometry' && (obj.geometry.parameters?.radius || 0) >= 40) {
        hasSkydome360 = true
      }
      if (role === 'skyline_3d') skylineCount++
      if (role === 'rooftop_3d') rooftopCount++
      if (role === 'character_standee') characterStandeeCount++

      if (obj.geometry?.type === 'PlaneGeometry' && !ALLOWED_PLANE_ROLES.has(role)) {
        illegalFlatProps.push(obj.name || role || obj.uuid.slice(0, 8))
      }
    })

    const enclosurePassed = hasSkydome360 && skylineCount >= 16 && rooftopCount >= 4
    const propPassed = illegalFlatProps.length === 0 && solid3DPropCount >= 12
    return {
      enclosure: {hasSkydome360, skylineCount, rooftopCount, passed: enclosurePassed},
      propAudit: {solid3DPropCount, characterStandeeCount, illegalFlatProps, passed: propPassed},
    }
  }

  root.OneSceneProps3D = {
    createToonGradientMap,
    makeToonMat,
    addInkOutline,
    enableShadow,
    tagRole,
    createSkydome360,
    createSkylineRing3D,
    createShophouseRow3D,
    createBTSViaduct3D,
    createUtilityPolesAndCables3D,
    createShopLightbox3D,
    createThaiNoodleCart3D,
    createThaiSpiritShrine3D,
    createBMATrashBins3D,
    createBangkokTaxi3D,
    auditScene,
  }
})(typeof window !== 'undefined' ? window : globalThis)
