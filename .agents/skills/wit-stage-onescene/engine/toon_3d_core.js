// Core True HD-2D 3D rendering, 360° enclosure, 3D-waypoint actor rig, and 7-Gate auditor.
// Attaches window.OneSceneCore. Zero Math.random() — 100% deterministic.
(function (root) {
  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v))
  const lerp = (a, b, t) => a + (b - a) * t

  function seeded(seed) {
    let s = (seed >>> 0) || 1
    return () => {
      s = (s * 1664525 + 1013904223) >>> 0
      return s / 4294967296
    }
  }

  function wrapPi(a) {
    while (a > Math.PI) a -= Math.PI * 2
    while (a < -Math.PI) a += Math.PI * 2
    return a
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
      const r = obj.userData?.role || ''
      if (r === 'ink_outline' || r === 'light_halo' || r === 'steam_fx') return
      if (obj.material && obj.material.blending === 2) return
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
    const mat = matOpts && matOpts.isMaterial ? matOpts : makeToonMat(T, gradientMap, matOpts || {})
    const mesh = new T.Mesh(new T.BoxGeometry(w, h, d), mat)
    mesh.userData.role = 'solid_3d_prop'
    if (inkOpts !== false) addInkOutline(T, mesh, inkOpts || {})
    return mesh
  }

  function makeCyl(T, gradientMap, rt, rb, h, segs, matOpts, inkOpts = false) {
    const mat = matOpts && matOpts.isMaterial ? matOpts : makeToonMat(T, gradientMap, matOpts || {})
    const mesh = new T.Mesh(new T.CylinderGeometry(rt, rb, h, segs), mat)
    mesh.userData.role = 'solid_3d_prop'
    if (inkOpts) addInkOutline(T, mesh, inkOpts)
    return mesh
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
      tex.wrapT = T.RepeatWrapping
    }
    tex.needsUpdate = true
    return tex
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

  // High-resolution 512x1024 skyscraper window grid (permanently fixes blocky Dolly-Zoom distant windows!)
  function makeSkylineWinTex(T, seed = 41, maxAniso = 4) {
    const rng = seeded(seed)
    const cv = document.createElement('canvas')
    cv.width = 512; cv.height = 1024
    const g = cv.getContext('2d')
    g.fillStyle = '#090e18'; g.fillRect(0, 0, 512, 1024)
    const cols = 42, rows = 88
    const cw = 512 / cols, rh = 1024 / rows
    for (let r = 1; r < rows - 1; r++) {
      const floorLitProb = rng() < 0.16 ? 0.65 : 0.24
      for (let c = 1; c < cols - 1; c++) {
        if (rng() > floorLitProb) continue
        const warm = rng() > 0.22
        g.fillStyle = warm ? (rng() > 0.45 ? '#ffd68c' : '#ffb660') : '#9ad2ff'
        g.globalAlpha = 0.28 + rng() * 0.58
        g.fillRect(c * cw + 2.2, r * rh + 3.0, Math.max(2, cw - 5.2), Math.max(2, rh - 6.0))
      }
    }
    g.globalAlpha = 1
    const tex = makeCanvasTex(T, cv, maxAniso, false)
    return tex
  }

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
      const cTop = new T.Color(isNight ? '#070f21' : '#4a6080')
      const cMid = new T.Color(isNight ? '#13223b' : '#7b8090')
      const cHor = new T.Color(isNight ? '#213657' : '#c08e72')
      const cBot = new T.Color(isNight ? '#0c1524' : '#3a424c')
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

      const rng = seeded(717)
      for (let i = 0; i < 24; i++) {
        const cx = rng() * w
        const cy = (0.08 + rng() * 0.36) * h
        const rw = 80 + rng() * 140
        const rh = 14 + rng() * 26
        const a = isNight ? 0.30 + lightning * 0.34 : 0.22
        const rr = Math.round((isNight ? 28 : 82) + lightning * 195)
        const gg = Math.round((isNight ? 42 : 84) + lightning * 205)
        const bb = Math.round((isNight ? 68 : 98) + lightning * 185)
        g.fillStyle = `rgba(${rr},${gg},${bb},${a.toFixed(3)})`
        for (const ox of [-w, 0, w]) {
          g.beginPath(); g.ellipse(cx + ox, cy, rw, rh, 0, 0, Math.PI * 2); g.fill()
        }
      }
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
        g.restore()
      }
      tex.needsUpdate = true
    }
    draw(false, 0)
    return {mesh, draw}
  }

  function createSkylineRing3D(T, gradientMap, {radius = 34, count = 28, seed = 901, maxAniso = 4} = {}) {
    const group = new T.Group()
    group.name = 'skyline_ring_3d'
    group.userData.propType = '3d_solid'
    const rng = seeded(seed)
    const winTex = makeSkylineWinTex(T, seed + 5, maxAniso)
    const duskColors = ['#4d5b6d', '#435061', '#586475', '#464d5c', '#536270']
    const towerMats = []
    for (let i = 0; i < count; i++) {
      const ang = (i / count) * Math.PI * 2 + (rng() - 0.5) * 0.08
      const r = radius + (rng() - 0.25) * 12
      const w = 4.8 + rng() * 5.0
      const d = 4.6 + rng() * 4.8
      const h = 16 + rng() * 24
      const mat = makeToonMat(T, gradientMap, {
        color: duskColors[i % duskColors.length],
        emissive: '#ffd285',
        emissiveMap: winTex,
        emissiveIntensity: 0.08,
        fog: true,
      })
      towerMats.push(mat)
      const b = new T.Mesh(new T.BoxGeometry(w, h, d), mat)
      b.position.set(Math.sin(ang) * r, h * 0.5 - 0.5, Math.cos(ang) * r)
      b.rotation.y = -ang + (rng() - 0.5) * 0.25
      b.userData.role = 'skyline_3d'
      group.add(b)

      const phW = w * (0.35 + rng() * 0.25)
      const phD = d * (0.35 + rng() * 0.25)
      const phH = 1.6 + rng() * 2.4
      const ph = new T.Mesh(new T.BoxGeometry(phW, phH, phD), makeToonMat(T, gradientMap, {color: '#394350'}))
      ph.position.set(0, h * 0.5 + phH * 0.5, 0)
      ph.userData.role = 'skyline_3d'
      b.add(ph)
    }
    return {
      group,
      setNight(isNight) {
        towerMats.forEach((m) => { m.emissiveIntensity = isNight ? 0.42 : 0.06 })
      },
    }
  }

  // ---- 3D Waypoint Character Acting Evaluator ----
  function evalActorPath(waypoints, f, fps = 24) {
    if (!waypoints || waypoints.length === 0) {
      return {at: [0, 0, 0], yaw: 0, motion: 'idle', face: 'worry', u: 0, visible: false}
    }
    const sorted = [...waypoints].sort((a, b) => a.frame - b.frame)
    if (f <= sorted[0].frame) {
      const w = sorted[0]
      return {
        at: [...w.at], yaw: w.yaw ?? 0, motion: w.motion || 'idle',
        face: w.face || 'worry', u: w.u ?? 0, visible: w.visible !== false,
      }
    }
    const last = sorted[sorted.length - 1]
    if (f >= last.frame) {
      return {
        at: [...last.at], yaw: last.yaw ?? 0, motion: last.motion || 'idle',
        face: last.face || 'worry', u: last.u ?? 0, visible: last.visible !== false,
      }
    }
    let a = sorted[0], b = sorted[1]
    for (let i = 0; i < sorted.length - 1; i++) {
      if (f >= sorted[i].frame && f < sorted[i + 1].frame) {
        a = sorted[i]; b = sorted[i + 1]; break
      }
    }
    const span = Math.max(1, b.frame - a.frame)
    const k = clamp((f - a.frame) / span)
    const at = [lerp(a.at[0], b.at[0], k), lerp(a.at[1], b.at[1], k), lerp(a.at[2], b.at[2], k)]
    const dx = b.at[0] - a.at[0], dz = b.at[2] - a.at[2]
    const moving = Math.hypot(dx, dz) > 0.05
    const yaw = (a.autoYaw !== false && moving)
      ? (Math.atan2(dx, dz) * 180) / Math.PI
      : lerp(a.yaw ?? 0, b.yaw ?? (a.yaw ?? 0), k)
    const u = a.u0 !== undefined ? lerp(a.u0, b.u1 ?? 1, k) : ((f / fps) % 1)
    return {
      at, yaw,
      motion: a.motion || (moving ? 'walk' : 'idle'),
      face: a.face || 'worry',
      u,
      visible: a.visible !== false,
      lookAt: a.lookAt ?? null,
      blink: a.blink ?? null,
      mouthOpen: a.mouthOpen ?? null,
      speak: a.speak ?? null,
    }
  }

  function wrapDeg(d) {
    let x = ((d + 180) % 360 + 360) % 360 - 180
    return x
  }

  // Deterministic lip-sync & micro-expression envelope evaluator (real WAV RMS -> speakCues -> idle)
  function evalSpeakEnvelope(cfg, f, fps = 24, voiceEnvelopes = {}, st = {}) {
    if (st.mouthOpen !== null && st.mouthOpen !== undefined) {
      return {mouthOpen: clamp(st.mouthOpen), faceOverride: null}
    }
    const wavEnv = voiceEnvelopes && cfg?.id && voiceEnvelopes[cfg.id]
    if (wavEnv && f >= 0 && f < wavEnv.length && wavEnv[f] > 0.01) {
      return {mouthOpen: clamp(wavEnv[f]), faceOverride: null}
    }
    for (const sc of (cfg?.speakCues || [])) {
      if (f >= sc.f0 && f < sc.f1) {
        const t = f / fps
        const env = 0.5 + 0.5 * Math.sin(t * 21.0 + Math.sin(t * 6.5) * 1.6) * (0.65 + 0.35 * Math.cos(t * 9.2))
        const edge = Math.min(1, (f - sc.f0 + 1) / 3, (sc.f1 - f) / 3)
        return {
          mouthOpen: clamp(env * (sc.intensity ?? 0.85) * edge),
          faceOverride: sc.face || null,
        }
      }
    }
    return {mouthOpen: 0, faceOverride: null}
  }

  function evalAutoBlink(cfg, f, fps = 24, st = {}) {
    if (st.blink !== null && st.blink !== undefined) return Boolean(st.blink)
    if (!cfg?.autoBlink) return false
    const idSeed = String(cfg?.id || 'actor').split('').reduce((a, ch) => a + ch.charCodeAt(0), 0)
    const period = 74 + (idSeed % 29)
    const phase = (f + (idSeed * 7) % period) % period
    return phase >= 0 && phase <= 2
  }

  // ---- Multi-Adapter Character Standee Binder (supports P9 F3 AND generic 2D PNG cutout!) ----
  function viewOf(yaw, dx, dz) {
    const bearing = (Math.atan2(dx, dz) * 180) / Math.PI
    return 45 * (Math.floor((yaw - bearing + 742.5) / 45) % 8)
  }
  function bleedAlpha(image, W) {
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

  function bindActor(T, world, cfg) {
    const name = cfg.id || cfg.pair || 'actor'
    const heightM = cfg.height ?? 1.72
    if (cfg.type === 'cutout' && cfg.image) {
      const tex = new T.Texture(cfg.image)
      tex.colorSpace = T.SRGBColorSpace
      tex.needsUpdate = true
      const aspect = cfg.image.width / Math.max(1, cfg.image.height)
      const mat = new T.MeshBasicMaterial({map: tex, transparent: true, alphaTest: 0.42, depthTest: true, depthWrite: true})
      const stand = new T.Mesh(new T.PlaneGeometry(heightM * aspect, heightM), mat)
      stand.name = name
      stand.castShadow = true
      stand.customDepthMaterial = new T.MeshDepthMaterial({depthPacking: T.RGBADepthPacking, map: tex, alphaTest: 0.42})
      stand.renderOrder = 3
      stand.userData.role = 'character_standee'
      world.add(stand)
      const shR = cfg.shadowRadius ?? 0.24
      const shOp = cfg.shadowOpacity ?? 0.30
      const sh = new T.Mesh(new T.CircleGeometry(shR, 20), new T.MeshBasicMaterial({
        color: '#040a12', transparent: true, opacity: shOp, depthWrite: false,
      }))
      sh.rotation.x = -Math.PI / 2
      sh.userData.role = 'contact_ao'
      world.add(sh)
      return {
        name, mesh: stand, mat,
        update(f, eye, st) {
          stand.visible = st.visible; sh.visible = st.visible && shOp > 0.01
          if (!st.visible) return
          const dx = eye[0] - st.at[0], dz = eye[2] - st.at[2]
          stand.position.set(st.at[0], st.at[1] + heightM * 0.5, st.at[2])
          stand.rotation.y = Math.atan2(dx, dz)
          sh.position.set(st.at[0], st.at[1] + 0.008, st.at[2])
        },
      }
    }

    // Default: What-if-Thailand P9 rig Smart Standee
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
    const stand = new T.Mesh(new T.PlaneGeometry(1, 1), mat)
    stand.name = name
    stand.castShadow = true
    stand.customDepthMaterial = new T.MeshDepthMaterial({
      depthPacking: T.RGBADepthPacking, map: tex, alphaTest: 0.42,
    })
    stand.renderOrder = 3
    stand.userData.role = 'character_standee'
    world.add(stand)

    const shR = cfg.shadowRadius ?? 0.24
    const shOp = cfg.shadowOpacity ?? 0.30
    const sh = new T.Mesh(new T.CircleGeometry(shR, 24), new T.MeshBasicMaterial({
      color: '#040a12', transparent: true, opacity: shOp, depthWrite: false,
      polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
    }))
    sh.rotation.x = -Math.PI / 2
    sh.userData.role = 'contact_ao'
    world.add(sh)

    const isZombie = Boolean(cfg.zombie || String(cfg.pair || '').includes('/Z'))
    let lastKey = '', lastBounds = null

    function sampleCheekSkin(candidates) {
      for (const [px, py] of candidates) {
        const cx = Math.max(0, Math.min(W - 1, Math.round(px)))
        const cy = Math.max(0, Math.min(W - 1, Math.round(py)))
        const d = g.getImageData(cx, cy, 1, 1).data
        if (d[3] > 200 && d[0] > 125 && d[0] > d[2]) return `rgb(${d[0]},${d[1]},${d[2]})`
      }
      return '#e8a264'
    }

    function paint(motion, view, face, t, u, expr = {}) {
      const uB = Math.round(clamp(u) * 24)
      const tB = Math.round(t * 24)
      const mouthOpen = clamp(expr.mouthOpen || 0)
      const mouthB = Math.round(mouthOpen * 8)
      const blinkFlag = expr.blink ? 1 : 0
      const key = `${motion}|${view}|${face}|${tB}|${uB}|${mouthB}|${blinkFlag}`
      if (key === lastKey && lastBounds) return lastBounds
      lastKey = key
      g.setTransform(1, 0, 0, 1, 0, 0)
      g.clearRect(0, 0, W, W)
      g.setTransform(density, 0, 0, density, X, Y)
      g.lineJoin = g.lineCap = 'round'
      const drawCfg = {
        pair: cfg.pair, rig: 'p9', motion, angle: view,
        face: isZombie ? 'infected' : face, phase: cfg.phase || 0, turn: 0, zombie: isZombie,
      }
      let headPt = null
      P9.draw(g, drawCfg, t, clamp(u), (partName, pt) => {
        if (partName === 'head') headPt = pt
      })

      // Deterministic Eye-Blink & 3-Stage Lip-Sync Mouth overlays matched to P9 portrait() branching & measured rig coords
      const straight = Math.cos((22.5 * Math.PI) / 180)
      const obliqueMin = Math.sin((22.5 * Math.PI) / 180)
      if (!isZombie && headPt && (mouthOpen > 0.14 || blinkFlag)) {
        const p = P9.pose(drawCfg, t, clamp(u))
        const facing = Math.cos(p.head)
        const lateral = Math.sin(p.head)
        const k = (p.m.headScale || 1) * (p.zHeadScale || 1)
        const headRoll = (p.m.tilt || 0) * 1.0
        if (facing > obliqueMin && (view === 0 || view === 45 || view === 315)) {
          const isFront = facing >= straight
          const dir = (!isFront && lateral < 0) ? -1 : 1
          const hx = headPt[0], hy = headPt[1]
          const skinCol = isFront
            ? sampleCheekSkin([
                [X + (hx - 5.2 * k) * density, Y + (hy + 4.2 * k) * density],
                [X + (hx + 5.2 * k) * density, Y + (hy + 4.2 * k) * density],
              ])
            : sampleCheekSkin([
                [X + (hx + dir * 7.5 * k) * density, Y + (hy + 4.2 * k) * density],
                [X + (hx + dir * 5.0 * k) * density, Y + (hy + 4.8 * k) * density],
              ])

          g.save()
          g.translate(hx, hy)
          g.rotate(headRoll)
          g.scale(dir * k, k)

          // Natural closed-eye blink (skip on wide-eyed shock/fear)
          if (blinkFlag && face !== 'shock' && face !== 'fear') {
            const eyes = isFront
              ? [{ex: -5.2, ey: -0.9, rx: 3.5, ry: 2.6}, {ex: 5.8, ey: -0.9, rx: 3.5, ry: 2.6}]
              : [{ex: 5.4, ey: -0.6, rx: 3.3, ry: 2.5}, {ex: 13.0, ey: -0.4, rx: 2.3, ry: 2.3}]
            g.fillStyle = skinCol
            g.strokeStyle = '#151421'
            g.lineWidth = 1.45
            for (const {ex, ey, rx, ry} of eyes) {
              g.beginPath()
              g.ellipse(ex, ey, rx, ry, 0, 0, Math.PI * 2)
              g.fill()
              g.beginPath()
              g.moveTo(ex - rx * 0.85, ey + 0.3)
              g.quadraticCurveTo(ex, ey + 1.9, ex + rx * 0.85, ey + 0.3)
              g.stroke()
            }
          }

          // 3-Stage F3 Anime Speaking Mouth (narrow / mid + teeth / wide + teeth & tongue)
          if (mouthOpen > 0.14) {
            const mx = isFront ? 0.2 : 11.4
            const my = isFront ? 7.7 : 8.0
            const mw = isFront ? (1.7 + mouthOpen * 1.45) : (1.45 + mouthOpen * 1.15)
            const mh = isFront ? (0.72 + mouthOpen * 1.65) : (0.68 + mouthOpen * 1.55)
            // Skin patch covering static closed mouth line (extra right margin clears worry mouth corner dot)
            const patchX = isFront ? (mx + 0.65) : mx
            const patchY = isFront ? (my + 0.45) : my
            const patchRx = isFront ? Math.max(4.4, mw * 1.32 + 1.2) : (mw * 1.25 + 0.8)
            const patchRy = isFront ? Math.max(2.9, mh * 1.18 + 0.55) : Math.max(1.9, mh * 1.12 + 0.4)
            g.fillStyle = skinCol
            g.beginPath()
            g.ellipse(patchX, patchY, patchRx, patchRy, 0, 0, Math.PI * 2)
            g.fill()
            // Dark oral cavity
            g.fillStyle = '#3b141a'
            g.strokeStyle = '#151421'
            g.lineWidth = 0.95
            g.beginPath()
            g.ellipse(mx, my, mw, mh, 0, 0, Math.PI * 2)
            g.fill()
            if (mouthOpen > 0.38) {
              g.fillStyle = '#fff5e4'
              g.fillRect(mx - mw * 0.62, my - mh * 0.78, mw * 1.24, mh * 0.38)
            }
            if (mouthOpen > 0.66) {
              g.fillStyle = '#e06c6e'
              g.beginPath()
              g.ellipse(mx, my + mh * 0.42, mw * 0.54, mh * 0.34, 0, 0, Math.PI * 2)
              g.fill()
            }
            g.beginPath()
            g.ellipse(mx, my, mw, mh, 0, 0, Math.PI * 2)
            g.stroke()
          }
          g.restore()
        }
      }

      const img = g.getImageData(0, 0, W, W)
      lastBounds = bleedAlpha(img, W)
      tex.image = img
      tex.needsUpdate = true
      return lastBounds
    }
    const ref = paint('idle', 0, isZombie ? 'infected' : 'worry', 0, 0)
    stand.scale.setScalar((heightM / Math.max(1, ref.bottom - ref.top + 1)) * W)

    return {
      name, mesh: stand, mat,
      update(f, eye, st, runtimeCtx = {}) {
        stand.visible = st.visible; sh.visible = st.visible
        if (!st.visible) return
        const dx = eye[0] - st.at[0], dz = eye[2] - st.at[2]
        const view = viewOf(st.yaw, dx, dz)

        let effMotion = st.motion
        let effU = st.u || 0
        if (!isZombie && st.lookAtPos && (st.motion === 'idle' || st.motion === 'look')) {
          const lx = st.lookAtPos[0] - st.at[0]
          const lz = st.lookAtPos[2] - st.at[2]
          if (Math.hypot(lx, lz) > 0.08) {
            const targetYawDeg = (Math.atan2(lx, lz) * 180) / Math.PI
            const deltaDeg = clamp(wrapDeg(targetYawDeg - (st.yaw || 0)), -55, 55)
            effMotion = 'look'
            effU = ((Math.asin(clamp(deltaDeg / 55, -1, 1)) / (2 * Math.PI)) + 1) % 1
          }
        }

        const sp = evalSpeakEnvelope(cfg, f, runtimeCtx.fps || 24, runtimeCtx.voiceEnvelopes || {}, st)
        const effFace = sp.faceOverride || st.face || 'worry'
        const blink = !isZombie && evalAutoBlink(cfg, f, runtimeCtx.fps || 24, st)

        const bounds = paint(effMotion, view, effFace, f / (runtimeCtx.fps || 24), effU, {
          mouthOpen: sp.mouthOpen,
          blink,
        })
        // Smart Standee orientation
        const camAngle = Math.atan2(dx, dz)
        const baseRad = ((st.yaw || 0) * Math.PI) / 180
        const delta = wrapPi(camAngle - baseRad)
        const absD = Math.abs(delta)
        stand.rotation.y = absD < 0.42
          ? baseRad + delta * 0.22
          : camAngle - Math.sign(delta) * (0.42 * 0.78 * Math.max(0, 1 - (absD - 0.42) / 0.5))
        stand.position.set(st.at[0], st.at[1], st.at[2])
        const vtx = stand.geometry.attributes.position
        for (let i = 0; i < 4; i++) vtx.setY(i, (bounds.bottom + 1) / W - (i >= 2 ? 1 : 0))
        vtx.needsUpdate = true
        stand.geometry.computeBoundingSphere()
        sh.position.set(st.at[0], st.at[1] + 0.008, st.at[2])
      },
    }
  }

  // ---- 7-Gate Scene-Graph Auditor (Gates 1, 2, 3-rain, 4-facade) ----
  const ALLOWED_PLANE_ROLES = new Set([
    'character_standee',
    'cloth_softbody',
    'ground_surface',
    'puddle_fx',
    'wet_reflection',
    'light_halo',
    'decal_on_3d',
    'contact_ao',
    'steam_fx',
    'glass_pane',
  ])

  function auditScene(world, {mode = 'outdoor', hasRain = false} = {}) {
    let hasSkydome360 = false
    let skylineCount = 0
    let rooftopCount = 0
    let indoorWalls = 0
    let hasCeiling = false
    let hasFloor = false
    let hasExteriorView = false
    let solid3DPropCount = 0
    let characterStandeeCount = 0
    let rainHasGroundSplashes = false
    const illegalFlatProps = []
    const standeesMissingDepthWrite = []
    const countedGroups = new Set()
    const facadeRows = []

    world.traverse((obj) => {
      if (obj.userData?.propType === '3d_solid' && !countedGroups.has(obj.uuid)) {
        countedGroups.add(obj.uuid)
        solid3DPropCount++
      }
      if (obj.userData?.hasGroundSplashes) rainHasGroundSplashes = true
      if (obj.userData?.shophouseRow) {
        facadeRows.push({
          name: obj.name || 'shophouse_row',
          facadeAligned: Boolean(obj.userData.facadeAligned),
          pilasterCount: obj.userData.pilasterCount || 0,
          daytimeOpaqueWindowBoxes: obj.userData.daytimeOpaqueWindowBoxes || 0,
        })
      }
      if (!obj.isMesh) return
      const role = obj.userData?.role || ''
      if (role === 'skydome_360' && obj.geometry?.type === 'SphereGeometry' && (obj.geometry.parameters?.radius || 0) >= 40) {
        hasSkydome360 = true
      }
      if (role === 'skyline_3d') skylineCount++
      if (role === 'rooftop_3d') rooftopCount++
      if (role === 'indoor_wall') indoorWalls++
      if (role === 'indoor_ceiling') hasCeiling = true
      if (role === 'indoor_floor') hasFloor = true
      if (role === 'exterior_view' || role === 'skydome_360') hasExteriorView = true
      if (role === 'character_standee') {
        characterStandeeCount++
        if (!obj.material?.depthWrite) {
          standeesMissingDepthWrite.push(obj.name || obj.uuid.slice(0, 8))
        }
      }

      if (obj.geometry?.type === 'PlaneGeometry' && !ALLOWED_PLANE_ROLES.has(role)) {
        illegalFlatProps.push(obj.name || role || obj.uuid.slice(0, 8))
      }
    })

    const isTransit = mode === 'transit' || mode === 'bts'
    const enclosurePassed = mode === 'indoor'
      ? (indoorWalls >= 4 && hasCeiling && hasFloor && hasExteriorView)
      : isTransit
        ? (hasFloor && (hasExteriorView || indoorWalls >= 2 || hasCeiling))
        : (hasSkydome360 && skylineCount >= 16 && rooftopCount >= 4)

    const min3DProps = isTransit ? 4 : 8
    const facadePassed = facadeRows.every(
      (r) => r.facadeAligned && r.pilasterCount >= 2 && r.daytimeOpaqueWindowBoxes === 0
    )

    return {
      enclosure: {
        mode, hasSkydome360, skylineCount, rooftopCount,
        indoorWalls, hasCeiling, hasFloor, hasExteriorView,
        passed: enclosurePassed,
      },
      propAudit: {
        solid3DPropCount, characterStandeeCount, illegalFlatProps, standeesMissingDepthWrite,
        passed: illegalFlatProps.length === 0 && standeesMissingDepthWrite.length === 0 && solid3DPropCount >= min3DProps,
      },
      rainSplashAudit: {
        hasRain, rainHasGroundSplashes,
        passed: !hasRain || rainHasGroundSplashes,
      },
      facadeAudit: {
        rows: facadeRows,
        passed: facadePassed,
      },
    }
  }

  function dumpLayout(T, world, camera) {
    const boxes = []
    const blockers = []
    const camPos = camera.position.clone()
    world.updateMatrixWorld(true)
    world.traverse((obj) => {
      if (!obj.userData || (!obj.userData.propType && obj.userData.role !== 'character_standee')) return
      if (!obj.name) return
      const b = new T.Box3().setFromObject(obj)
      if (b.isEmpty()) return
      const d = b.distanceToPoint(camPos)
      const entry = {
        name: obj.name,
        role: obj.userData.role || obj.userData.propType,
        min: [b.min.x, b.min.y, b.min.z].map((v) => +v.toFixed(2)),
        max: [b.max.x, b.max.y, b.max.z].map((v) => +v.toFixed(2)),
        distToCam: +d.toFixed(2),
      }
      boxes.push(entry)
      if (d < 0.25 && obj.userData.role !== 'indoor_floor' && obj.userData.role !== 'indoor_ceiling') {
        blockers.push(entry.name)
      }
    })
    return {
      cameraEye: [camPos.x, camPos.y, camPos.z].map((v) => +v.toFixed(2)),
      cameraFov: +camera.fov.toFixed(1),
      objectCount: boxes.length,
      nearLensBlockers: blockers,
      objects: boxes.slice(0, 40),
    }
  }

  root.OneSceneCore = {
    clamp, lerp, seeded, wrapPi,
    createToonGradientMap, makeToonMat, addInkOutline, enableShadow, tagRole,
    makeBox, makeCyl, makeCanvasTex, cropOpaqueCanvas, makeAwningTex, makeHazardTex,
    makeSkylineWinTex, createSkydome360, createSkylineRing3D,
    evalActorPath, bindActor,
    auditScene, dumpLayout,
  }
})(typeof window !== 'undefined' ? window : globalThis)
