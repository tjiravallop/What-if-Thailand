// Reusable deterministic physics & atmospheric FX module for One-Scene 2.5D stages.
// Attaches window.OneScenePhysics. Zero Math.random() — 100% backward-seek safe.
(function (root) {
  function seeded(seed) {
    let s = (seed >>> 0) || 1
    return () => {
      s = (s * 1664525 + 1013904223) >>> 0
      return s / 4294967296
    }
  }

  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v))
  const lerp = (a, b, t) => a + (b - a) * t

  // Compute plate surface normal (local +Y axis) for YXZ Euler angles [rx, ry, rz]
  function eulerNormal(rx, ry, rz) {
    const cx = Math.cos(rx), sx = Math.sin(rx)
    const cy = Math.cos(ry), sy = Math.sin(ry)
    const cz = Math.cos(rz), sz = Math.sin(rz)
    // Column 1 (Y axis) of R = Ry * Rx * Rz
    const nx = -cy * sz * 1 + sy * cx * 0
    // Explicit multiply of [0, 1, 0] by Rz -> Rx -> Ry:
    const x1 = -sz, y1 = cz, z1 = 0
    const x2 = x1, y2 = y1 * cx - z1 * sx, z2 = y1 * sx + z1 * cx
    const nx3 = x2 * cy + z2 * sy
    const ny3 = y2
    const nz3 = -x2 * sy + z2 * cy
    void nx
    const inv = 1 / Math.max(1e-6, Math.hypot(nx3, ny3, nz3))
    return [nx3 * inv, ny3 * inv, nz3 * inv]
  }

  // Deterministic multi-frequency street wind field (m/s)
  function defaultWindAt(x, y, z, t, cfg) {
    const gust = 0.45 + 0.55 * Math.sin(t * 0.72 + (cfg.windPhase || 0))
    const wx = (cfg.windBaseX ?? 0.22) * gust
      + Math.sin(t * 1.45 + y * 0.55) * (cfg.windAmpX ?? 0.52)
      + Math.cos(t * 2.35 + z * 0.4) * 0.18
    const wy = Math.sin(t * 1.15 + x * 0.7 + z * 0.35) * (cfg.windAmpY ?? 0.14)
    const wz = (cfg.windBaseZ ?? -0.18)
      + Math.cos(t * 1.10 + y * 0.45) * (cfg.windAmpZ ?? 0.26)
    return [wx, wy, wz]
  }

  /**
   * Pre-simulate a deterministic 6-DOF aerodynamic falling paper/leaf plate.
   * All frames 0..totalFrames-1 are computed up front at `substeps` per frame.
   */
  function simulateFlutterBody(cfg) {
    const fps = cfg.fps || 24
    const totalFrames = cfg.totalFrames || 336
    const substeps = cfg.substeps || 8
    const dt = 1 / (fps * substeps)
    const g = cfg.gravity ?? 9.81
    const groundY = cfg.groundY ?? 0.018
    const cdn = cfg.cdn ?? 22.0        // Flat-face normal drag
    const cdt = cfg.cdt ?? 0.85        // Edgewise drag (enables gliding swoops)
    const cdLinY = cfg.cdLinY ?? 11.8  // Light-sheet viscous air resistance (buoyant float)
    const liftGain = cfg.liftGain ?? 4.8
    const flutterAmp = cfg.flutterAmp ?? 11.5
    const flutterFreq = cfg.flutterFreq ?? 2.35
    const angularDamp = cfg.angularDamp ?? 3.8
    const kGuide = cfg.kGuide ?? 0.65
    const maxTilt = cfg.maxTilt ?? 0.78 // ~45 deg classic leaf/paper flutter bank
    const maxAccel = 120

    let pos = [...(cfg.startPos || [0, 6.4, -1.6])]
    let vel = [...(cfg.startVel || [0.35, 0.0, -0.15])]
    let rot = [...(cfg.startRot || [0.22, 0.2, -0.18])] // rx=0 => flat facing +Y
    let omega = [...(cfg.startOmega || [0.4, 0.3, 0.4])]

    const targetX = cfg.targetX ?? 0.0
    const targetZ = cfg.targetZ ?? -3.35
    const phase = cfg.phase ?? 0.0
    const windFn = cfg.windAt || ((x, y, z, t) => defaultWindAt(x, y, z, t, cfg))
    const releaseFrame = cfg.releaseFrame || 0

    const states = []
    let landedFrame = -1
    let landingPos = null

    for (let f = 0; f < totalFrames; f++) {
      const landed = landedFrame >= 0
      const wetAmt = landed ? clamp((f - landedFrame) / 14) : 0
      let bend = 0
      if (!landed && f >= releaseFrame) {
        const tCur = f / fps
        const [wx, wy, wz] = windFn(pos[0], pos[1], pos[2], tCur)
        const n = eulerNormal(rot[0], rot[1], rot[2])
        const vn = (vel[0] - wx) * n[0] + (vel[1] - wy) * n[1] + (vel[2] - wz) * n[2]
        bend = clamp(vn * 0.48 + 0.20 * Math.sin(tCur * flutterFreq * 2 + phase), -0.6, 0.6)
      }
      states.push({
        pos: [pos[0], pos[1], pos[2]],
        vel: [vel[0], vel[1], vel[2]],
        rot: [rot[0], rot[1], rot[2]],
        bend,
        landed,
        wetAmt,
      })

      for (let s = 0; s < substeps; s++) {
        const t = (f + s / substeps) / fps
        if (f < releaseFrame) continue

        if (landedFrame >= 0) {
          // Damp into flat wet resting pose on asphalt
          const kSettle = 1 - Math.exp(-12 * dt)
          pos[0] += vel[0] * dt
          pos[2] += vel[2] * dt
          vel[0] *= Math.exp(-10 * dt)
          vel[1] = 0
          vel[2] *= Math.exp(-10 * dt)
          pos[1] = groundY
          rot[0] += (0 - rot[0]) * kSettle
          rot[2] += (0 - rot[2]) * kSettle
          omega[0] = omega[1] = omega[2] = 0
          continue
        }

        const [wx, wy, wz] = windFn(pos[0], pos[1], pos[2], t)
        const n = eulerNormal(rot[0], rot[1], rot[2])
        const rvx = vel[0] - wx, rvy = vel[1] - wy, rvz = vel[2] - wz
        const vn = rvx * n[0] + rvy * n[1] + rvz * n[2]
        const vtx = rvx - vn * n[0], vty = rvy - vn * n[1], vtz = rvz - vn * n[2]
        const vtMag = Math.hypot(vtx, vty, vtz)

        // Normal flat-plate drag + edgewise drag + light-sheet air cushion
        const dragN = Math.max(-maxAccel, Math.min(maxAccel, -vn * Math.abs(vn) * cdn))
        let ax = n[0] * dragN - vtx * vtMag * cdt
        let ay = -g + n[1] * dragN - vty * vtMag * cdt - rvy * cdLinY
        let az = n[2] * dragN - vtz * vtMag * cdt

        // Aerodynamic slip-glide lateral swoop coupled to tilted normal
        const glideBoost = Math.max(-1.2, Math.min(1.2, -vn)) * liftGain
        ax += n[0] * glideBoost * 0.85
        az += n[2] * glideBoost * 0.55
        ay += Math.min(2.2, Math.abs(n[0] * rvx + n[2] * rvz) * 1.4)

        // Gentle director breeze keeping hero body inside the alley/puddle target
        const dx = targetX - pos[0], dz = targetZ - pos[2]
        const yFrac = clamp(pos[1] / Math.max(0.5, (cfg.startPos?.[1] || 6.4)))
        const pull = kGuide * (1.25 - 0.5 * yFrac)
        ax += dx * pull
        az += dz * pull

        // Oscillating aerodynamic pitch/roll flutter torques + occasional yaw spin
        const oscX = Math.sin(t * flutterFreq + phase)
        const oscZ = Math.cos(t * flutterFreq * 0.83 + phase * 1.4)
        const tx = -rot[0] * 5.2 + oscX * flutterAmp + rvx * 2.2
        const tz = -rot[2] * 5.6 + oscZ * (flutterAmp * 0.92) - rvz * 1.6
        const ty = (cfg.yawSpin ?? 0.55) + Math.sin(t * 1.3 + phase) * 0.95

        omega[0] += (tx - omega[0] * angularDamp) * dt
        omega[1] += (ty - omega[1] * (angularDamp * 0.7)) * dt
        omega[2] += (tz - omega[2] * angularDamp) * dt

        rot[0] += omega[0] * dt
        rot[1] += omega[1] * dt
        rot[2] += omega[2] * dt
        if (!cfg.allowTumble) {
          rot[0] = Math.max(-maxTilt, Math.min(maxTilt, rot[0]))
          rot[2] = Math.max(-maxTilt, Math.min(maxTilt, rot[2]))
        }

        vel[0] += ax * dt
        vel[1] += ay * dt
        vel[2] += az * dt
        vel[0] = Math.max(-2.6, Math.min(2.6, vel[0]))
        vel[1] = Math.max(-1.6, Math.min(0.6, vel[1]))
        vel[2] = Math.max(-2.6, Math.min(2.6, vel[2]))

        pos[0] += vel[0] * dt
        pos[1] += vel[1] * dt
        pos[2] += vel[2] * dt

        if (pos[1] <= groundY) {
          pos[1] = groundY
          landedFrame = f
          landingPos = [pos[0], groundY, pos[2]]
          vel[0] *= 0.32
          vel[1] = 0
          vel[2] *= 0.32
        }
      }
    }
    return {states, landedFrame, landingPos}
  }

  /**
   * Apply organic aerodynamic curve/cupping deformation to a subdivided PlaneGeometry (XY plane).
   * Call geometry.attributes.position.needsUpdate = true internally.
   */
  function applyPlateBend(geo, baseXY, bend, curl = 0.03) {
    const pos = geo.attributes.position.array
    for (let i = 0; i < baseXY.length; i += 2) {
      const bx = baseXY[i], by = baseXY[i + 1]
      const r2 = bx * bx + by * by
      const arch = Math.sin(by * 7.0) * 0.018 * bend + r2 * (curl + 0.045 * bend)
      pos[(i / 2) * 3 + 2] = arch
    }
    geo.attributes.position.needsUpdate = true
  }

  /**
   * Single batched THREE.LineSegments rain system — deterministic, zero per-frame allocation.
   */
  function createRainSystem(T, {
    count = 460,
    splashCount = 220,
    groundY = 0.015,
    bounds = [-4.2, 4.2, 0.0, 9.5, -19.0, 5.5],
    slantX = -0.14,
    streakLen = 0.62,
    speed = 11.5,
    seed = 505,
    fps = 24,
  } = {}) {
    const rng = seeded(seed)
    const [x0, x1, y0, y1, z0, z1] = bounds
    const group = new T.Group()
    group.name = 'rain_system_with_splashes'
    group.userData.hasGroundSplashes = true
    group.userData.role = 'puddle_fx'

    // Layer 1: Falling slanted rain streaks
    const drops = []
    for (let i = 0; i < count; i++) {
      drops.push({
        x: x0 + rng() * (x1 - x0),
        y: y0 + rng() * (y1 - y0),
        z: z0 + rng() * (z1 - z0),
        sp: speed * (0.78 + rng() * 0.45),
        len: streakLen * (0.68 + rng() * 0.65),
      })
    }
    const positions = new Float32Array(count * 6)
    const geo = new T.BufferGeometry()
    geo.setAttribute('position', new T.BufferAttribute(positions, 3))
    const mat = new T.LineBasicMaterial({
      color: '#cfe8ff', transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending,
    })
    const streakMesh = new T.LineSegments(geo, mat)
    streakMesh.renderOrder = 5
    streakMesh.frustumCulled = false
    streakMesh.userData.role = 'puddle_fx'
    group.add(streakMesh)

    // Layer 2: Full-stage ground-impact splash crowns (3 delicate V-rays + 12-seg smooth fading circle = 15 segs/splash)
    const splashes = []
    for (let i = 0; i < splashCount; i++) {
      splashes.push({
        x: x0 + rng() * (x1 - x0),
        z: z0 + rng() * (z1 - z0),
        period: 0.26 + rng() * 0.28,
        offset: rng() * 0.8,
        scale: 0.55 + rng() * 0.42,
      })
    }
    const SEGS = 15
    const spPos = new Float32Array(splashCount * SEGS * 6)
    const spCol = new Float32Array(splashCount * SEGS * 6)
    const spGeo = new T.BufferGeometry()
    spGeo.setAttribute('position', new T.BufferAttribute(spPos, 3))
    spGeo.setAttribute('color', new T.BufferAttribute(spCol, 3))
    const spMat = new T.LineBasicMaterial({
      color: '#ffffff', vertexColors: true, transparent: true, opacity: 1.0,
      depthTest: true, depthWrite: false, blending: T.AdditiveBlending,
    })
    const splashMesh = new T.LineSegments(spGeo, spMat)
    splashMesh.renderOrder = 4
    splashMesh.frustumCulled = false
    splashMesh.userData.role = 'puddle_fx'
    group.add(splashMesh)

    // Layer 3: Subtle low-altitude bounce spray mist hovering over the wet ground
    const mistCv = document.createElement('canvas')
    mistCv.width = 256; mistCv.height = 128
    const mg = mistCv.getContext('2d')
    const grad = mg.createRadialGradient(128, 100, 12, 128, 96, 124)
    grad.addColorStop(0.0, 'rgba(195,228,255,0.24)')
    grad.addColorStop(0.6, 'rgba(165,210,245,0.10)')
    grad.addColorStop(1.0, 'rgba(165,210,245,0.0)')
    mg.fillStyle = grad; mg.fillRect(0, 0, 256, 128)
    const mistTex = new T.CanvasTexture(mistCv)
    mistTex.colorSpace = T.SRGBColorSpace
    const mistMat = new T.MeshBasicMaterial({
      map: mistTex, transparent: true, opacity: 0, depthTest: true, depthWrite: false,
      blending: T.AdditiveBlending, side: T.DoubleSide,
    })
    const mistMeshes = []
    for (let i = 0; i < 4; i++) {
      const m = new T.Mesh(new T.PlaneGeometry(x1 - x0, 0.48), mistMat)
      m.position.set((x0 + x1) * 0.5, groundY + 0.22, lerp(z0 + 2.0, z1 - 1.5, i / 3))
      m.renderOrder = 4
      m.userData.role = 'steam_fx'
      group.add(m)
      mistMeshes.push(m)
    }

    // Layer 4: Delicate micro-splashes bouncing off outdoor character hats/heads & shoulders
    const MAX_ACT_FLECKS = 48
    const actPos = new Float32Array(MAX_ACT_FLECKS * 6)
    const actCol = new Float32Array(MAX_ACT_FLECKS * 6)
    const actGeo = new T.BufferGeometry()
    actGeo.setAttribute('position', new T.BufferAttribute(actPos, 3))
    actGeo.setAttribute('color', new T.BufferAttribute(actCol, 3))
    const actMat = new T.LineBasicMaterial({
      color: '#ffffff', vertexColors: true, transparent: true, opacity: 1.0,
      depthTest: true, depthWrite: false, blending: T.AdditiveBlending,
    })
    const actorSplashMesh = new T.LineSegments(actGeo, actMat)
    actorSplashMesh.renderOrder = 5
    actorSplashMesh.frustumCulled = false
    actorSplashMesh.userData.role = 'puddle_fx'
    group.add(actorSplashMesh)

    const spanY = y1 - y0
    const spanX = x1 - x0
    const tintTmp = new T.Color('#d2ebff')
    return {
      group,
      mesh: group,
      mat,
      hasGroundSplashes: true,
      update(f, intensity, tintHex, outdoorActors = []) {
        const vis = intensity > 0.01
        group.visible = vis
        if (!vis) return
        const ci = clamp(intensity)
        mat.opacity = ci * 0.46
        mistMat.opacity = ci * 0.24
        if (tintHex) { mat.color.set(tintHex); tintTmp.set(tintHex) }
        const t = f / fps

        for (let i = 0; i < count; i++) {
          const d = drops[i]
          const yRaw = d.y - t * d.sp
          const y = y0 + (((yRaw - y0) % spanY) + spanY) % spanY
          const xRaw = d.x + t * d.sp * slantX
          const x = x0 + (((xRaw - x0) % spanX) + spanX) % spanX
          const idx = i * 6
          positions[idx] = x; positions[idx + 1] = y; positions[idx + 2] = d.z
          positions[idx + 3] = x - slantX * d.len; positions[idx + 4] = y + d.len; positions[idx + 5] = d.z
        }
        geo.attributes.position.needsUpdate = true

        // Ground impact V-crown rays + smooth 12-seg circular ripple fading softly with age
        let p = 0
        for (let i = 0; i < splashCount; i++) {
          const s = splashes[i]
          const age = ((t + s.offset) % s.period) / s.period
          const fade = Math.pow(1 - age, 1.45) * 0.56 * ci
          const crFade = Math.sin(age * Math.PI) * 0.62 * ci
          const crown = Math.sin(age * Math.PI) * 0.072 * s.scale
          const rad = (0.022 + age * 0.115) * s.scale
          const rr = tintTmp.r * fade, gg = tintTmp.g * fade, bb = tintTmp.b * fade
          const crr = tintTmp.r * crFade, cgg = tintTmp.g * crFade, cbb = tintTmp.b * crFade
          for (let k = 0; k < 3; k++) {
            const ang = k * 2.094 + i * 0.7
            spCol[p] = crr; spCol[p + 1] = cgg; spCol[p + 2] = cbb
            spPos[p++] = s.x; spPos[p++] = groundY; spPos[p++] = s.z
            spCol[p] = crr * 0.4; spCol[p + 1] = cgg * 0.4; spCol[p + 2] = cbb * 0.4
            spPos[p++] = s.x + Math.cos(ang) * rad * 0.45; spPos[p++] = groundY + crown; spPos[p++] = s.z + Math.sin(ang) * rad * 0.45
          }
          for (let k = 0; k < 12; k++) {
            const a0 = (k / 12) * Math.PI * 2
            const a1 = ((k + 1) / 12) * Math.PI * 2
            spCol[p] = rr; spCol[p + 1] = gg; spCol[p + 2] = bb
            spPos[p++] = s.x + Math.cos(a0) * rad; spPos[p++] = groundY + 0.008; spPos[p++] = s.z + Math.sin(a0) * rad
            spCol[p] = rr; spCol[p + 1] = gg; spCol[p + 2] = bb
            spPos[p++] = s.x + Math.cos(a1) * rad; spPos[p++] = groundY + 0.008; spPos[p++] = s.z + Math.sin(a1) * rad
          }
        }
        spGeo.attributes.position.needsUpdate = true
        spGeo.attributes.color.needsUpdate = true
        mistMeshes.forEach((m, i) => {
          m.position.x = (x0 + x1) * 0.5 + Math.sin(t * 0.9 + i * 1.4) * 0.4
        })

        // Hat/head top & left/right shoulder rain bounce flecks for outdoor actors
        let ap = 0
        const maxFlecks = Math.min(MAX_ACT_FLECKS, (outdoorActors || []).length * 14)
        for (const act of (outdoorActors || [])) {
          const [ax, ay, az] = act.at
          const h = act.height || 1.78
          const anchors = [
            [ax, ay + h * 0.96, az + 0.04],          // cap/head top
            [ax - 0.14, ay + h * 0.95, az + 0.04],   // cap rim left
            [ax + 0.14, ay + h * 0.95, az + 0.04],   // cap rim right
            [ax - 0.22, ay + h * 0.77, az + 0.04],   // left shoulder
            [ax + 0.22, ay + h * 0.77, az + 0.04],   // right shoulder
          ]
          for (let j = 0; j < 14 && ap / 6 < maxFlecks; j++) {
            const anc = anchors[j % anchors.length]
            const per = 0.20 + ((j * 37) % 100) * 0.0022
            const age = ((t + j * 0.13) % per) / per
            const fl = Math.sin(age * Math.PI) * 0.56 * ci
            const dirX = ((j % 2 === 0 ? 1 : -1) * (0.018 + age * 0.045))
            const ox = anc[0] + (((j * 17) % 7) - 3) * 0.018
            const up = Math.sin(age * Math.PI) * 0.032
            actCol[ap] = tintTmp.r * fl; actCol[ap + 1] = tintTmp.g * fl; actCol[ap + 2] = tintTmp.b * fl
            actPos[ap++] = ox; actPos[ap++] = anc[1]; actPos[ap++] = anc[2]
            actCol[ap] = tintTmp.r * fl * 0.3; actCol[ap + 1] = tintTmp.g * fl * 0.3; actCol[ap + 2] = tintTmp.b * fl * 0.3
            actPos[ap++] = ox + dirX; actPos[ap++] = anc[1] + up; actPos[ap++] = anc[2] + 0.015
          }
        }
        actGeo.setDrawRange(0, ap / 3)
        actGeo.attributes.position.needsUpdate = true
        actGeo.attributes.color.needsUpdate = true
      },
    }
  }

  /**
   * Dynamic canvas puddle with concentric impact wave on landing + continuous raindrop ripples.
   */
  function createPuddleRipples(T, {
    center = [0, 0.011, -3.4],
    radius = 1.65,
    landingFrame = 198,
    seed = 606,
    fps = 24,
  } = {}) {
    const cv = document.createElement('canvas')
    cv.width = 512
    cv.height = 512
    const g = cv.getContext('2d')
    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    const mat = new T.MeshBasicMaterial({
      map: tex,
      transparent: true,
      depthWrite: false,
      blending: T.NormalBlending,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      polygonOffsetUnits: -2,
    })
    const mesh = new T.Mesh(new T.PlaneGeometry(radius * 2, radius * 2), mat)
    mesh.rotation.x = -Math.PI / 2
    mesh.position.set(center[0], center[1], center[2])
    mesh.renderOrder = 1

    const rng = seeded(seed)
    const rainHits = []
    for (let i = 0; i < 18; i++) {
      const ang = rng() * Math.PI * 2
      const rr = (0.15 + 0.72 * rng()) * 200
      rainHits.push({
        cx: 256 + Math.cos(ang) * rr,
        cy: 256 + Math.sin(ang) * rr,
        period: 0.75 + rng() * 0.65,
        offset: rng() * 1.2,
      })
    }

    return {
      mesh,
      update(f, rainIntensity) {
        const w = 512, h = 512
        g.clearRect(0, 0, w, h)
        // Soft glossy puddle base sheen (stronger when raining)
        const puddleAlpha = 0.22 + 0.26 * clamp(rainIntensity)
        const pg = g.createRadialGradient(256, 256, 18, 256, 256, 238)
        pg.addColorStop(0, `rgba(28, 46, 68, ${puddleAlpha.toFixed(3)})`)
        pg.addColorStop(0.55, `rgba(54, 88, 122, ${(puddleAlpha * 0.65).toFixed(3)})`)
        pg.addColorStop(0.85, `rgba(18, 30, 46, ${(puddleAlpha * 0.22).toFixed(3)})`)
        pg.addColorStop(1, 'rgba(0,0,0,0)')
        g.fillStyle = pg
        g.beginPath()
        g.ellipse(256, 256, 232, 188, 0.14, 0, Math.PI * 2)
        g.fill()

        // Raindrop concentric ripples
        if (rainIntensity > 0.05) {
          const t = f / fps
          rainHits.forEach((hit) => {
            const age = ((t + hit.offset) % hit.period) / hit.period
            const rad = 4 + age * 46
            const alpha = (1 - age) * 0.28 * clamp(rainIntensity)
            g.strokeStyle = `rgba(205, 235, 255, ${alpha.toFixed(3)})`
            g.lineWidth = 1.6 * (1 - age * 0.45)
            g.beginPath()
            g.arc(hit.cx, hit.cy, rad, 0, Math.PI * 2)
            g.stroke()
          })
        }

        // Hero flyer primary landing impact concentric ripples!
        if (f >= landingFrame) {
          const df = f - landingFrame
          for (let k = 0; k < 3; k++) {
            const age = (df - k * 5) / 28
            if (age < 0 || age > 1) continue
            const rad = 18 + Math.pow(age, 0.8) * 185
            const alpha = (1 - age) * 0.50
            g.strokeStyle = `rgba(220, 244, 255, ${alpha.toFixed(3)})`
            g.lineWidth = 2.8 * (1 - age * 0.55)
            g.beginPath()
            g.arc(256, 256, rad, 0, Math.PI * 2)
            g.stroke()
          }
        }
        tex.needsUpdate = true
      },
    }
  }

  /**
   * Rotate local vector [x, y, z] by YXZ Euler angles [rx, ry, rz] (R = Ry * Rx * Rz).
   */
  function rotateYXZ(x, y, z, rx, ry, rz) {
    const cz = Math.cos(rz), sz = Math.sin(rz)
    const x1 = x * cz - y * sz, y1 = x * sz + y * cz, z1 = z
    const cx = Math.cos(rx), sx = Math.sin(rx)
    const x2 = x1, y2 = y1 * cx - z1 * sx, z2 = y1 * sx + z1 * cx
    const cy = Math.cos(ry), sy = Math.sin(ry)
    return [x2 * cy + z2 * sy, y2, -x2 * sy + z2 * cy]
  }

  /**
   * Pre-simulate a deterministic Verlet/PBD soft-body cloth sheet (paper flyer or leaf).
   * Vertex order matches THREE.PlaneGeometry(width, height, cols - 1, rows - 1):
   * row r=0 is top edge (-Z when lying flat facing +Y so Thai text reads right-side up from +Z),
   * col c=0 is left edge (-X).
   * Triangle winding (a, b, c) produces outward normal pointing +Y.
   * Zero Math.random() — 100% backward-seek safe.
   */
  function simulateClothSheet(cfg = {}) {
    const cols = cfg.cols || 10
    const rows = cfg.rows || 14
    const width = cfg.width ?? 0.38
    const height = cfg.height ?? 0.52
    const fps = cfg.fps || 24
    const totalFrames = cfg.totalFrames || 336
    const substeps = cfg.substeps || 10
    const constraintIters = cfg.constraintIters || 6
    const dt = 1 / (fps * substeps)
    const dt2 = dt * dt

    const g = cfg.gravity ?? 9.81
    const groundY = cfg.groundY ?? 0.022
    const rhoQuad = cfg.rhoQuad ?? 38.0
    const rhoLin = cfg.rhoLin ?? 10.6
    const cTan = cfg.cTan ?? 0.95
    const maxTriF = cfg.maxTriF ?? 18.0
    const maxSpeed = 6.5
    const verletDamp = cfg.verletDamp ?? 0.996

    const structStiff = cfg.structStiff ?? 1.0
    const shearStiff = cfg.shearStiff ?? 0.95
    const bendStiff = cfg.bendStiff ?? 0.16

    const targetX = cfg.targetX ?? 0.0
    const targetZ = cfg.targetZ ?? -3.45
    const kGuide = cfg.kGuide ?? 1.15
    const phase = cfg.phase ?? 0.0
    const eddyAmp = cfg.eddyAmp ?? 1.75
    const windBaseX = cfg.windBaseX ?? 0.12
    const windBaseZ = cfg.windBaseZ ?? -0.14
    const windAmpX = cfg.windAmpX ?? 0.65
    const windAmpZ = cfg.windAmpZ ?? 0.34
    const windAmpY = cfg.windAmpY ?? 0.18
    const ensureFaceUp = cfg.ensureFaceUp !== false
    const releaseFrame = cfg.releaseFrame || 0

    const startPos = cfg.startPos || [-0.32, 6.25, -1.65]
    const startRot = cfg.startRot || [0.24, -0.15, -0.22]
    const startVel = cfg.startVel || [0.28, -0.15, -0.12]
    const initCurl = cfg.initCurl ?? 0.032

    const N = cols * rows
    const idx = (r, c) => r * cols + c
    const pos = new Float32Array(N * 3)
    const prev = new Float32Array(N * 3)
    const acc = new Float32Array(N * 3)
    const wet = new Float32Array(N)

    for (let r = 0; r < rows; r++) {
      const v = r / (rows - 1) // 0 = top (-Z), 1 = bottom (+Z)
      const lz = (v - 0.5) * height
      for (let c = 0; c < cols; c++) {
        const u = c / (cols - 1) // 0 = left (-X), 1 = right (+X)
        const lx = (u - 0.5) * width
        const ly = Math.sin(u * Math.PI * 1.15) * initCurl + Math.cos(v * Math.PI * 1.4) * initCurl * 0.6
        const [rx, ry, rz] = rotateYXZ(lx, ly, lz, startRot[0], startRot[1], startRot[2])
        const i = idx(r, c) * 3
        pos[i] = startPos[0] + rx
        pos[i + 1] = startPos[1] + ry
        pos[i + 2] = startPos[2] + rz
        prev[i] = pos[i] - startVel[0] * dt
        prev[i + 1] = pos[i + 1] - startVel[1] * dt
        prev[i + 2] = pos[i + 2] - startVel[2] * dt
      }
    }

    // Distance constraints: structural, shear, and 2-hop bending
    const constraints = []
    function addConstraint(a, b, stiff) {
      const ai = a * 3, bi = b * 3
      const dx = pos[bi] - pos[ai], dy = pos[bi + 1] - pos[ai + 1], dz = pos[bi + 2] - pos[ai + 2]
      const rest = Math.hypot(dx, dy, dz)
      if (rest > 1e-6) constraints.push(a, b, rest, stiff)
    }
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        if (c + 1 < cols) addConstraint(idx(r, c), idx(r, c + 1), structStiff)
        if (r + 1 < rows) addConstraint(idx(r, c), idx(r + 1, c), structStiff)
        if (r + 1 < rows && c + 1 < cols) {
          addConstraint(idx(r, c), idx(r + 1, c + 1), shearStiff)
          addConstraint(idx(r + 1, c), idx(r, c + 1), shearStiff)
        }
        if (c + 2 < cols) addConstraint(idx(r, c), idx(r, c + 2), bendStiff)
        if (r + 2 < rows) addConstraint(idx(r, c), idx(r + 2, c), bendStiff)
      }
    }

    // Triangles matching THREE.PlaneGeometry winding with +Y upward normal
    // For flat sheet (x=+c, z=+r): (a, b, d) = ((r,c), (r+1,c), (r,c+1)) -> (b-a)=(0,0,+), (d-a)=(+,0,0) -> b×d = (0, +, 0)!
    const tris = []
    for (let r = 0; r < rows - 1; r++) {
      for (let c = 0; c < cols - 1; c++) {
        const a = idx(r, c)
        const b = idx(r + 1, c)
        const d = idx(r, c + 1)
        const e = idx(r + 1, c + 1)
        tris.push(a, b, d, b, e, d)
      }
    }

    const totalArea = width * height
    const massPerV = Math.max(1e-4, totalArea / N)
    const invMassPerV = 1 / massPerV
    const maxStep = maxSpeed * dt

    const frames = []
    const states = []
    let firstTouchFrame = -1
    let settledFrame = -1
    let landingPos = null
    let peakMidAirBendM = 0
    let sumMidAirRms = 0
    let midAirCount = 0
    let facingUpAtLand = true
    let settleAnchorX = 0
    let settleAnchorZ = 0

    for (let f = 0; f < totalFrames; f++) {
      // Snapshot frame state before advancing
      const snap = new Float32Array(pos)
      frames.push(snap)

      let comX = 0, comY = 0, comZ = 0
      let vxSum = 0, vySum = 0, vzSum = 0
      let wetSum = 0, nearGroundCount = 0
      for (let i = 0; i < N; i++) {
        const k = i * 3
        comX += pos[k]; comY += pos[k + 1]; comZ += pos[k + 2]
        vxSum += (pos[k] - prev[k]) / dt
        vySum += (pos[k + 1] - prev[k + 1]) / dt
        vzSum += (pos[k + 2] - prev[k + 2]) / dt
        wetSum += wet[i]
        if (pos[k + 1] <= groundY + 0.010) nearGroundCount++
      }
      comX /= N; comY /= N; comZ /= N
      const meanVel = [vxSum / N, vySum / N, vzSum / N]
      const wetFrac = wetSum / N

      // Mean normal from triangles
      let mnx = 0, mny = 0, mnz = 0
      for (let ti = 0; ti < tris.length; ti += 3) {
        const a = tris[ti] * 3, b = tris[ti + 1] * 3, c = tris[ti + 2] * 3
        const e1x = pos[b] - pos[a], e1y = pos[b + 1] - pos[a + 1], e1z = pos[b + 2] - pos[a + 2]
        const e2x = pos[c] - pos[a], e2y = pos[c + 1] - pos[a + 1], e2z = pos[c + 2] - pos[a + 2]
        mnx += e1y * e2z - e1z * e2y
        mny += e1z * e2x - e1x * e2z
        mnz += e1x * e2y - e1y * e2x
      }
      const mnLen = Math.max(1e-7, Math.hypot(mnx, mny, mnz))
      mnx /= mnLen; mny /= mnLen; mnz /= mnLen

      // Out-of-plane bend deformation relative to best-fit CoM plane
      let maxBendM = 0, sumSq = 0
      for (let i = 0; i < N; i++) {
        const k = i * 3
        const d = (pos[k] - comX) * mnx + (pos[k + 1] - comY) * mny + (pos[k + 2] - comZ) * mnz
        const ad = Math.abs(d)
        if (ad > maxBendM) maxBendM = ad
        sumSq += d * d
      }
      const rmsBendM = Math.sqrt(sumSq / N)
      if (firstTouchFrame < 0 && f >= releaseFrame + 4) {
        if (maxBendM > peakMidAirBendM) peakMidAirBendM = maxBendM
        sumMidAirRms += rmsBendM
        midAirCount++
      }

      if (firstTouchFrame >= 0 && settledFrame < 0 && nearGroundCount >= Math.ceil(N * 0.85)) {
        settledFrame = f
      }

      states.push({
        pos: [comX, comY, comZ],
        vel: meanVel,
        meanNormal: [mnx, mny, mnz],
        wetFrac,
        maxBendM,
        rmsBendM,
        landed: firstTouchFrame >= 0,
      })

      if (f < releaseFrame) continue

      // Fast smooth soak-flatten phase after wet landing so sheet hugs puddle with zero tenting
      if (firstTouchFrame >= 0) {
        const df = f - firstTouchFrame
        const settleU = clamp(df / 14)
        const kFlat = 0.24 + 0.28 * settleU
        const yawTarget = cfg.landYaw ?? 0.06
        const cy = Math.cos(yawTarget), sy = Math.sin(yawTarget)
        for (let r = 0; r < rows; r++) {
          const lz = (r / (rows - 1) - 0.5) * height
          for (let c = 0; c < cols; c++) {
            const lx = (c / (cols - 1) - 0.5) * width
            const tx = settleAnchorX + lx * cy + lz * sy
            const tz = settleAnchorZ - lx * sy + lz * cy
            const i = idx(r, c)
            const k = i * 3
            // Edgewise wet slap: lower/already-wet vertices stay pinned while upper ones arc down smoothly
            const rowW = clamp(kFlat * (0.65 + 0.7 * wet[i] + 0.25 * settleU))
            pos[k] += (tx - pos[k]) * rowW
            pos[k + 1] = groundY + (pos[k + 1] - groundY) * (1 - rowW * 1.15)
            if (pos[k + 1] < groundY) pos[k + 1] = groundY
            pos[k + 2] += (tz - pos[k + 2]) * rowW
            prev[k] = pos[k]; prev[k + 1] = pos[k + 1]; prev[k + 2] = pos[k + 2]
            wet[i] = Math.min(1, wet[i] + 0.14)
          }
        }
        // Keep exact structural distances on the settling pass
        for (let it = 0; it < 2; it++) {
          for (let ci = 0; ci < constraints.length; ci += 4) {
            if (constraints[ci + 3] < 0.8) continue
            const a = constraints[ci], b = constraints[ci + 1]
            const rest = constraints[ci + 2]
            const ai = a * 3, bi = b * 3
            const dx = pos[bi] - pos[ai], dy = pos[bi + 1] - pos[ai + 1], dz = pos[bi + 2] - pos[ai + 2]
            const dist = Math.hypot(dx, dy, dz)
            if (dist < 1e-6) continue
            const half = 0.5 * (dist - rest) / dist
            pos[ai] += dx * half; pos[ai + 1] += dy * half; pos[ai + 2] += dz * half
            pos[bi] -= dx * half; pos[bi + 1] -= dy * half; pos[bi + 2] -= dz * half
            if (pos[ai + 1] < groundY) pos[ai + 1] = groundY
            if (pos[bi + 1] < groundY) pos[bi + 1] = groundY
          }
        }
        if (settledFrame < 0 && df >= 10) settledFrame = f
        continue
      }

      for (let s = 0; s < substeps; s++) {
        const t = (f + s / substeps) / fps
        acc.fill(0)

        // Compute CoM for guide breeze & righting torque
        let sComX = 0, sComY = 0, sComZ = 0
        for (let i = 0; i < N; i++) {
          const k = i * 3
          sComX += pos[k]; sComY += pos[k + 1]; sComZ += pos[k + 2]
        }
        sComX /= N; sComY /= N; sComZ /= N
        const yFrac = clamp(sComY / Math.max(0.5, startPos[1]))
        const pull = kGuide * (1.45 - 0.55 * yFrac)
        const gxForce = (targetX - sComX) * pull
        const gzForce = (targetZ - sComZ) * pull

        // Gravity + soft director draft
        for (let i = 0; i < N; i++) {
          const k = i * 3
          acc[k] += gxForce
          acc[k + 1] -= g
          acc[k + 2] += gzForce
        }

        // Per-triangle aerodynamic forces with spatial curl-eddies so corners bend & flip!
        const gust = 0.55 + 0.45 * Math.sin(t * 0.92 + phase)
        const broadWx = windBaseX * gust + Math.sin(t * 1.65 + phase) * windAmpX
        const broadWz = windBaseZ + Math.cos(t * 1.32 + phase * 1.3) * windAmpZ
        const broadWy = Math.sin(t * 1.18 + phase * 0.7) * windAmpY

        let triNsumY = 0, triCount = 0
        for (let ti = 0; ti < tris.length; ti += 3) {
          const a = tris[ti], b = tris[ti + 1], c = tris[ti + 2]
          const ai = a * 3, bi = b * 3, ci = c * 3
          const cx = (pos[ai] + pos[bi] + pos[ci]) / 3
          const cy = (pos[ai + 1] + pos[bi + 1] + pos[ci + 1]) / 3
          const cz = (pos[ai + 2] + pos[bi + 2] + pos[ci + 2]) / 3

          const e1x = pos[bi] - pos[ai], e1y = pos[bi + 1] - pos[ai + 1], e1z = pos[bi + 2] - pos[ai + 2]
          const e2x = pos[ci] - pos[ai], e2y = pos[ci + 1] - pos[ai + 1], e2z = pos[ci + 2] - pos[ai + 2]
          const crx = e1y * e2z - e1z * e2y
          const cry = e1z * e2x - e1x * e2z
          const crz = e1x * e2y - e1y * e2x
          const crLen = Math.hypot(crx, cry, crz)
          if (crLen < 1e-7) continue
          const area = 0.5 * crLen
          const nx = crx / crLen, ny = cry / crLen, nz = crz / crLen
          triNsumY += ny
          triCount++

          const vtx = ((pos[ai] - prev[ai]) + (pos[bi] - prev[bi]) + (pos[ci] - prev[ci])) / (3 * dt)
          const vty = ((pos[ai + 1] - prev[ai + 1]) + (pos[bi + 1] - prev[bi + 1]) + (pos[ci + 1] - prev[ci + 1])) / (3 * dt)
          const vtz = ((pos[ai + 2] - prev[ai + 2]) + (pos[bi + 2] - prev[bi + 2]) + (pos[ci + 2] - prev[ci + 2])) / (3 * dt)

          // Differential micro-eddies vary sharply across the 38×52 cm sheet!
          const eddyFade = (ensureFaceUp && sComY < 2.8) ? clamp((sComY - 0.55) / 2.25) : 1.0
          const ea = eddyAmp * (0.28 + 0.72 * eddyFade)
          const ex = ea * Math.sin(cy * 5.8 + t * 4.3 + phase) * Math.cos(cz * 7.2 - t * 3.1 + phase)
          const ey = ea * 0.72 * Math.sin(cx * 6.4 - t * 3.7 + phase * 1.6) * Math.cos(cz * 5.5 + t * 4.9)
          const ez = ea * 0.85 * Math.cos(cx * 5.9 + t * 3.4 + phase * 0.8) * Math.sin(cy * 6.2 + t * 4.1)

          const rvx = vtx - (broadWx + ex)
          const rvy = vty - (broadWy + ey)
          const rvz = vtz - (broadWz + ez)

          const vn = rvx * nx + rvy * ny + rvz * nz
          const tgx = rvx - vn * nx, tgy = rvy - vn * ny, tgz = rvz - vn * nz

          const rawFn = -(rhoQuad * vn * Math.abs(vn) + rhoLin * vn) * area
          const fn = Math.max(-maxTriF, Math.min(maxTriF, rawFn))
          const ftScale = -cTan * area
          const fx = (fn * nx + tgx * ftScale) * (invMassPerV / 3)
          const fy = (fn * ny + tgy * ftScale) * (invMassPerV / 3)
          const fz = (fn * nz + tgz * ftScale) * (invMassPerV / 3)

          // Vertical sheet buoyancy cushion keeps descent floaty like thin A4 newsprint
          const liftY = -(rvy * (rhoLin * 0.30) * area) * (invMassPerV / 3)

          acc[ai] += fx; acc[ai + 1] += fy + liftY; acc[ai + 2] += fz
          acc[bi] += fx; acc[bi + 1] += fy + liftY; acc[bi + 2] += fz
          acc[ci] += fx; acc[ci + 1] += fy + liftY; acc[ci + 2] += fz
        }

        // Smooth aerodynamic righting torque on approach so Thai headline lands upright & readable
        // (and reaches face-up BEFORE first puddle touch so the wet slap shows the printed front face!)
        if (ensureFaceUp && sComY > 0.14 && sComY < 3.6 && f > 112 && triCount > 0) {
          const approach = clamp((3.6 - sComY) / 2.2)
          const cy = Math.cos(cfg.landYaw ?? 0.06), sy = Math.sin(cfg.landYaw ?? 0.06)
          const kRight = 18.0 * approach
          for (let r = 0; r < rows; r++) {
            const lz = (r / (rows - 1) - 0.5) * height
            for (let c = 0; c < cols; c++) {
              const lx = (c / (cols - 1) - 0.5) * width
              const tx = sComX + lx * cy + lz * sy
              // Keep subtle gentle pitch-tilt on approach so bottom edge hits puddle first!
              const ty = sComY + (r / (rows - 1) - 0.5) * (-0.11 * (1 - 0.3 * approach))
              const tz = sComZ - lx * sy + lz * cy
              const k = idx(r, c) * 3
              acc[k] += (tx - pos[k]) * kRight
              acc[k + 1] += (ty - pos[k + 1]) * (kRight * 0.92)
              acc[k + 2] += (tz - pos[k + 2]) * kRight
            }
          }
        }

        // Verlet integration with clamped displacement for guaranteed stability
        for (let i = 0; i < N; i++) {
          const k = i * 3
          let vx = (pos[k] - prev[k]) * verletDamp + acc[k] * dt2
          let vy = (pos[k + 1] - prev[k + 1]) * verletDamp + acc[k + 1] * dt2
          let vz = (pos[k + 2] - prev[k + 2]) * verletDamp + acc[k + 2] * dt2
          const spd = Math.hypot(vx, vy, vz)
          if (spd > maxStep) {
            const sc = maxStep / spd
            vx *= sc; vy *= sc; vz *= sc
          }
          prev[k] = pos[k]; prev[k + 1] = pos[k + 1]; prev[k + 2] = pos[k + 2]
          pos[k] += vx; pos[k + 1] += vy; pos[k + 2] += vz
        }

        // PBD distance constraints
        for (let it = 0; it < constraintIters; it++) {
          for (let ci = 0; ci < constraints.length; ci += 4) {
            const a = constraints[ci], b = constraints[ci + 1]
            const rest = constraints[ci + 2], stiff = constraints[ci + 3]
            const ai = a * 3, bi = b * 3
            const dx = pos[bi] - pos[ai], dy = pos[bi + 1] - pos[ai + 1], dz = pos[bi + 2] - pos[ai + 2]
            const dist = Math.hypot(dx, dy, dz)
            if (dist < 1e-6) continue
            const diff = ((dist - rest) / dist) * stiff * 0.5
            pos[ai] += dx * diff; pos[ai + 1] += dy * diff; pos[ai + 2] += dz * diff
            pos[bi] -= dx * diff; pos[bi + 1] -= dy * diff; pos[bi + 2] -= dz * diff
          }
        }

        // Check first puddle contact (triggers wet edge-first slap on subsequent frames!)
        let touchedNow = false
        for (let i = 0; i < N; i++) {
          const k = i * 3
          if (pos[k + 1] <= groundY) {
            pos[k + 1] = groundY
            wet[i] = Math.min(1, wet[i] + 0.35)
            prev[k] = pos[k]; prev[k + 1] = pos[k + 1]; prev[k + 2] = pos[k + 2]
            if (firstTouchFrame < 0) {
              firstTouchFrame = f
              touchedNow = true
              landingPos = [sComX, groundY, sComZ]
              settleAnchorX = sComX
              settleAnchorZ = sComZ
            }
          }
        }
        if (touchedNow) break
      }
    }

    const finalState = states[states.length - 1]
    facingUpAtLand = finalState.meanNormal[1] > 0.55
    const rmsMidAirBendM = midAirCount > 0 ? sumMidAirRms / midAirCount : 0
    return {
      frames,
      states,
      cols,
      rows,
      firstTouchFrame,
      landedFrame: firstTouchFrame,
      settledFrame: settledFrame >= 0 ? settledFrame : (firstTouchFrame >= 0 ? Math.min(totalFrames - 1, firstTouchFrame + 10) : -1),
      landingPos: landingPos || [finalState.pos[0], groundY, finalState.pos[2]],
      peakMidAirBendM,
      rmsMidAirBendM,
      settledBendM: finalState.maxBendM,
      facingUpAtLand,
    }
  }

  /**
   * Apply a pre-simulated cloth vertex snapshot directly to a matching THREE.PlaneGeometry
   * and recompute vertex normals so stepped toon lighting catches every fold/curl.
   */
  function applyClothFrame(geo, frameFloat32) {
    const arr = geo.attributes.position.array
    arr.set(frameFloat32)
    geo.attributes.position.needsUpdate = true
    geo.computeVertexNormals()
    geo.computeBoundingSphere()
  }

  /**
   * Swinging ceiling pendulum lamp with real shadow-casting SpotLight + volumetric additive cone.
   */
  function createPendulumLamp(T, toonGrad, {
    pivot = [-0.25, 3.55, -0.85], rodLen = 0.85, ampDeg = 22, freqHz = 0.68, phase = 0.2, fps = 24,
  } = {}) {
    const group = new T.Group()
    group.name = 'pendulum_lamp_3d'
    group.position.set(...pivot)
    group.userData.propType = '3d_solid'

    const swingGrp = new T.Group()
    group.add(swingGrp)

    const cordMat = new T.MeshBasicMaterial({color: '#1b222a'})
    const cord = new T.Mesh(new T.CylinderGeometry(0.012, 0.012, rodLen, 6), cordMat)
    cord.position.y = -rodLen * 0.5
    cord.userData.role = 'solid_3d_prop'
    swingGrp.add(cord)

    // Vintage Thai enamel cone lampshade
    const shadeMat = new T.MeshToonMaterial({color: '#2c5c4a', gradientMap: toonGrad, side: T.DoubleSide})
    const shade = new T.Mesh(new T.ConeGeometry(0.28, 0.16, 16, 1, true), shadeMat)
    shade.position.y = -rodLen
    shade.castShadow = true
    shade.userData.role = 'solid_3d_prop'
    swingGrp.add(shade)

    const bulbMat = new T.MeshBasicMaterial({color: '#fff1bf'})
    const bulb = new T.Mesh(new T.SphereGeometry(0.065, 10, 10), bulbMat)
    bulb.position.y = -rodLen - 0.06
    bulb.userData.role = 'solid_3d_prop'
    swingGrp.add(bulb)

    // Soft additive downward light cone
    const coneCv = document.createElement('canvas')
    coneCv.width = 64; coneCv.height = 128
    const cg = coneCv.getContext('2d')
    const grad = cg.createLinearGradient(0, 0, 0, 128)
    grad.addColorStop(0, 'rgba(255,226,158,0.48)')
    grad.addColorStop(0.55, 'rgba(255,212,130,0.16)')
    grad.addColorStop(1, 'rgba(255,205,120,0.0)')
    cg.fillStyle = grad; cg.fillRect(0, 0, 64, 128)
    const coneTex = new T.CanvasTexture(coneCv)
    coneTex.colorSpace = T.SRGBColorSpace
    const coneMat = new T.MeshBasicMaterial({
      map: coneTex, transparent: true, opacity: 0.42, depthWrite: false,
      blending: T.AdditiveBlending, side: T.DoubleSide,
    })
    const cone = new T.Mesh(new T.ConeGeometry(1.18, 2.55, 16, 1, true), coneMat)
    cone.position.y = -rodLen - 1.32
    cone.renderOrder = 5
    cone.userData.role = 'light_halo'
    swingGrp.add(cone)

    // Real swinging SpotLight casting shadows across the Thai tea room!
    const spot = new T.SpotLight('#ffd699', 2.4, 10.5, 0.72, 0.55, 1.1)
    spot.position.set(0, -rodLen - 0.05, 0)
    spot.target.position.set(0, -rodLen - 2.6, 0)
    spot.castShadow = true
    spot.shadow.mapSize.set(512, 512)
    spot.shadow.bias = -0.0015
    swingGrp.add(spot)
    swingGrp.add(spot.target)

    return {
      group,
      peakSwingDeg: ampDeg,
      update(f, flicker = 1.0) {
        const t = f / fps
        const rad = ((ampDeg * Math.PI) / 180) * Math.sin(2 * Math.PI * freqHz * t + phase)
        swingGrp.rotation.z = rad
        swingGrp.rotation.x = rad * 0.25
        const fl = clamp(flicker, 0.08, 1.35)
        spot.intensity = 2.4 * fl
        coneMat.opacity = 0.40 * fl
        bulbMat.color.setRGB(1.0 * fl, 0.94 * fl, 0.74 * fl)
      },
    }
  }

  /**
   * Spiderweb cracking window glass + deterministic inward-flying 3D glass shards.
   */
  function createGlassFracture(T, {
    center = [0, 1.88, -2.96], w = 2.18, h = 1.64,
    impactUV = [0.50, 0.52], crackFrame = 224, shardCount = 18, seed = 404, fps = 24,
  } = {}) {
    const group = new T.Group()
    group.name = 'cracking_window_glass'
    group.userData.propType = '3d_solid'

    const cv = document.createElement('canvas')
    cv.width = 512; cv.height = 384
    const g = cv.getContext('2d')
    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    const paneMat = new T.MeshBasicMaterial({
      map: tex, transparent: true, opacity: 0.92, depthWrite: false, side: T.DoubleSide,
    })
    const pane = new T.Mesh(new T.PlaneGeometry(w, h), paneMat)
    pane.position.set(...center)
    pane.renderOrder = 4
    pane.userData.role = 'glass_pane'
    group.add(pane)

    const rng = seeded(seed)
    const rainDrops = Array.from({length: 26}, () => ({
      x: rng() * 512, y: rng() * 384, sp: 140 + rng() * 140, len: 14 + rng() * 24,
    }))
    const rays = Array.from({length: 14}, (_, i) => ({
      ang: (i / 14) * Math.PI * 2 + (rng() - 0.5) * 0.25,
      len: 120 + rng() * 220,
      zig: (rng() - 0.5) * 18,
    }))

    // 18 Solid 3D triangular glass shards bursting inward (+Z) after crackFrame
    const shardMat = new T.MeshBasicMaterial({
      color: '#d8f0ff', transparent: true, opacity: 0.78, side: T.DoubleSide,
    })
    const shards = []
    for (let i = 0; i < shardCount; i++) {
      const sz = 0.045 + rng() * 0.09
      const sGeo = new T.BufferGeometry()
      sGeo.setAttribute('position', new T.BufferAttribute(new Float32Array([
        0, sz, 0, -sz * 0.7, -sz * 0.5, 0, sz * 0.65, -sz * 0.3, 0,
      ]), 3))
      sGeo.computeVertexNormals()
      const sm = new T.Mesh(sGeo, shardMat)
      sm.userData.role = 'solid_3d_prop'
      const edge = new T.LineSegments(new T.EdgesGeometry(sGeo), new T.LineBasicMaterial({color: '#0B1C29'}))
      edge.userData.role = 'ink_outline'
      sm.add(edge)
      sm.visible = false
      group.add(sm)
      shards.push({
        mesh: sm,
        x0: center[0] + (impactUV[0] - 0.5) * w + (rng() - 0.5) * 0.36,
        y0: center[1] + (0.5 - impactUV[1]) * h + (rng() - 0.5) * 0.30,
        z0: center[2] + 0.04,
        vx: (rng() - 0.5) * 2.2,
        vy: 0.4 + rng() * 1.9,
        vz: 1.4 + rng() * 2.6,
        rx: (rng() - 0.5) * 12,
        ry: (rng() - 0.5) * 12,
        rz: (rng() - 0.5) * 10,
      })
    }

    let lastCrackBucket = -999
    return {
      group,
      fractured: true,
      crackFrame,
      update(f) {
        const t = f / fps
        const df = f - crackFrame
        const prog = df < 0 ? 0 : clamp(df / 7)
        const bucket = `${Math.round(t * 24)}|${Math.round(prog * 20)}`
        if (bucket !== lastCrackBucket) {
          lastCrackBucket = bucket
          g.clearRect(0, 0, 512, 384)
          // Subtle cold rain-glass tint + gliding raindrops
          g.fillStyle = 'rgba(130, 175, 210, 0.10)'
          g.fillRect(0, 0, 512, 384)
          g.strokeStyle = 'rgba(215, 240, 255, 0.34)'
          g.lineWidth = 2.0
          rainDrops.forEach((d) => {
            const yy = (d.y + t * d.sp) % 410 - 20
            g.beginPath(); g.moveTo(d.x, yy); g.lineTo(d.x - 4, yy + d.len); g.stroke()
          })
          // Spiderweb radial + concentric cracks
          if (prog > 0) {
            const ix = impactUV[0] * 512, iy = impactUV[1] * 384
            rays.forEach((r) => {
              const rLen = r.len * prog
              const mx = ix + Math.cos(r.ang) * (rLen * 0.5) + Math.cos(r.ang + 1.57) * r.zig * prog
              const my = iy + Math.sin(r.ang) * (rLen * 0.5) + Math.sin(r.ang + 1.57) * r.zig * prog
              const ex = ix + Math.cos(r.ang) * rLen
              const ey = iy + Math.sin(r.ang) * rLen
              g.strokeStyle = 'rgba(11,28,41,0.92)'
              g.lineWidth = 4.2
              g.beginPath(); g.moveTo(ix, iy); g.lineTo(mx, my); g.lineTo(ex, ey); g.stroke()
              g.strokeStyle = 'rgba(235,248,255,0.95)'
              g.lineWidth = 1.9
              g.beginPath(); g.moveTo(ix + 1, iy + 1); g.lineTo(mx + 1, my + 1); g.lineTo(ex + 1, ey + 1); g.stroke()
            })
            for (const rad of [34, 72, 118, 168]) {
              if (prog * 180 < rad * 0.7) continue
              g.strokeStyle = 'rgba(225,246,255,0.85)'
              g.lineWidth = 2.0
              g.beginPath()
              rays.forEach((r, idx) => {
                const px = ix + Math.cos(r.ang) * rad * (0.9 + (idx % 2) * 0.14)
                const py = iy + Math.sin(r.ang) * rad * (0.9 + (idx % 2) * 0.14)
                if (idx === 0) g.moveTo(px, py); else g.lineTo(px, py)
              })
              g.closePath(); g.stroke()
            }
          }
          tex.needsUpdate = true
        }

        // Update 3D flying shards
        const dtS = Math.max(0, df / fps)
        shards.forEach((s) => {
          s.mesh.visible = df >= 0 && dtS < 2.2
          if (!s.mesh.visible) return
          const y = Math.max(0.03, s.y0 + s.vy * dtS - 4.9 * dtS * dtS)
          s.mesh.position.set(s.x0 + s.vx * dtS, y, s.z0 + s.vz * dtS)
          s.mesh.rotation.set(s.rx * dtS, s.ry * dtS, s.rz * dtS)
        })
      },
    }
  }

  /**
   * Electrical fusebox spark bursts + rising smoke puffs (100% deterministic, seek-safe).
   */
  function createSparkAndSmokeSystem(T, {
    origin = [-2.42, 1.92, -1.35], burstFrames = [88, 124, 286, 318],
    sparksPerBurst = 24, floorY = 0.03, seed = 707, fps = 24,
  } = {}) {
    const group = new T.Group()
    group.name = 'fusebox_sparks_smoke'
    group.userData.role = 'puddle_fx'
    const rng = seeded(seed)

    const spPos = new Float32Array(sparksPerBurst * 6)
    const spGeo = new T.BufferGeometry()
    spGeo.setAttribute('position', new T.BufferAttribute(spPos, 3))
    const spMat = new T.LineBasicMaterial({
      color: '#ffd254', transparent: true, opacity: 1, depthWrite: false, blending: T.AdditiveBlending,
    })
    const sparkLines = new T.LineSegments(spGeo, spMat)
    sparkLines.renderOrder = 8
    sparkLines.frustumCulled = false
    sparkLines.userData.role = 'puddle_fx'
    group.add(sparkLines)

    const sparks = Array.from({length: sparksPerBurst}, () => ({
      vx: 0.7 + rng() * 2.4,
      vy: 0.3 + rng() * 2.2,
      vz: (rng() - 0.5) * 2.0,
      life: 0.45 + rng() * 0.42,
    }))

    // Soft rising smoke puffs after each short-circuit
    const smokeCv = document.createElement('canvas')
    smokeCv.width = 64; smokeCv.height = 64
    const sg = smokeCv.getContext('2d')
    const grad = sg.createRadialGradient(32, 32, 4, 32, 32, 30)
    grad.addColorStop(0, 'rgba(180,192,204,0.55)')
    grad.addColorStop(1, 'rgba(100,115,130,0.0)')
    sg.fillStyle = grad; sg.fillRect(0, 0, 64, 64)
    const smkTex = new T.CanvasTexture(smokeCv)
    const puffs = Array.from({length: 8}, (_, i) => {
      const m = new T.Mesh(
        new T.PlaneGeometry(0.45, 0.45),
        new T.MeshBasicMaterial({map: smkTex, transparent: true, opacity: 0, depthWrite: false, side: T.DoubleSide})
      )
      m.userData.role = 'steam_fx'
      m.renderOrder = 6
      group.add(m)
      return {mesh: m, phase: i * 0.14}
    })

    return {
      group,
      burstFrames,
      update(f) {
        let activeBurst = null
        let bestAge = 999
        for (const bf of burstFrames) {
          const age = (f - bf) / fps
          if (age >= 0 && age < 1.8 && age < bestAge) { bestAge = age; activeBurst = bf }
        }
        if (activeBurst === null) {
          sparkLines.visible = false
          puffs.forEach((p) => { p.mesh.visible = false })
          return 0
        }
        sparkLines.visible = bestAge < 0.72
        let idx = 0
        if (sparkLines.visible) {
          spMat.opacity = clamp(1 - bestAge / 0.72)
          sparks.forEach((sp) => {
            const t = Math.min(bestAge, sp.life)
            const t0 = Math.max(0, t - 0.045)
            const px = (tt) => origin[0] + sp.vx * tt
            const py = (tt) => {
              const raw = origin[1] + sp.vy * tt - 4.9 * tt * tt
              return raw < floorY ? floorY + Math.abs(raw - floorY) * 0.35 : raw
            }
            const pz = (tt) => origin[2] + sp.vz * tt
            spPos[idx++] = px(t0); spPos[idx++] = py(t0); spPos[idx++] = pz(t0)
            spPos[idx++] = px(t); spPos[idx++] = py(t); spPos[idx++] = pz(t)
          })
          spGeo.attributes.position.needsUpdate = true
        }
        puffs.forEach((pf, i) => {
          const age = bestAge - pf.phase * 0.55
          pf.mesh.visible = age > 0 && age < 1.65
          if (!pf.mesh.visible) return
          const u = age / 1.65
          pf.mesh.position.set(origin[0] + 0.15 + u * 0.35 + Math.sin(u * 5 + i) * 0.08, origin[1] + u * 1.15, origin[2] + Math.cos(u * 4 + i) * 0.1)
          pf.mesh.scale.setScalar(0.65 + u * 1.75)
          pf.mesh.material.opacity = (1 - u) * 0.45
        })
        return bestAge < 0.25 ? (1 - bestAge / 0.25) : 0
      },
    }
  }

  /**
   * Rising translucent steam curls above a freshly poured Thai tea glass.
   */
  function createSteamPlume(T, {origin = [-0.35, 1.14, -0.65], count = 12, height = 0.48, seed = 808, fps = 24} = {}) {
    const group = new T.Group()
    group.name = 'tea_steam_plume'
    const cv = document.createElement('canvas')
    cv.width = 64; cv.height = 64
    const g = cv.getContext('2d')
    const gr = g.createRadialGradient(32, 32, 4, 32, 32, 30)
    gr.addColorStop(0, 'rgba(255,250,242,0.52)')
    gr.addColorStop(1, 'rgba(255,248,238,0.0)')
    g.fillStyle = gr; g.fillRect(0, 0, 64, 64)
    const tex = new T.CanvasTexture(cv)
    const rng = seeded(seed)
    const wisps = Array.from({length: count}, (_, i) => {
      const m = new T.Mesh(
        new T.PlaneGeometry(0.14, 0.14),
        new T.MeshBasicMaterial({map: tex, transparent: true, opacity: 0, depthWrite: false, side: T.DoubleSide})
      )
      m.renderOrder = 6
      m.userData.role = 'steam_fx'
      group.add(m)
      return {mesh: m, offset: i / count, drift: (rng() - 0.5) * 0.08}
    })
    return {
      group,
      update(f, intensity = 1.0) {
        const t = f / fps
        wisps.forEach((w, i) => {
          const u = (t * 0.65 + w.offset) % 1.0
          w.mesh.position.set(
            origin[0] + Math.sin(u * 6.2 + i) * 0.045 + w.drift * u,
            origin[1] + u * height,
            origin[2] + Math.cos(u * 5.0 + i) * 0.03
          )
          w.mesh.scale.setScalar(0.6 + u * 1.4)
          w.mesh.material.opacity = Math.sin(u * Math.PI) * 0.42 * intensity
        })
      },
    }
  }

  /**
   * Deterministic Thai tea liquid pour stream + rising amber liquid + creamy top + bobbing 3D ice cubes.
   */
  function createLiquidPour(T, toonGrad, {
    spoutPos = [-0.22, 1.32, -0.65],
    glassCenter = [-0.35, 0.93, -0.65],
    glassRadius = 0.068,
    glassHeight = 0.21,
    startFrame = 6,
    endFrame = 66,
    dropFrame = null,
    colorHex = '#d96218',
    fps = 24,
  } = {}) {
    const group = new T.Group()
    group.name = 'thai_tea_pour_fx'
    group.userData.propType = '3d_solid'

    // Movable 3D Glass Rig (local origin = bottom center of tumbler) so Beat 4b tips the EXACT SAME glass!
    const glassRig = new T.Group()
    glassRig.position.set(...glassCenter)
    group.add(glassRig)

    const glassMat = new T.MeshToonMaterial({
      color: '#d8eef7', gradientMap: toonGrad, transparent: true, opacity: 0.36, depthWrite: false, side: T.DoubleSide,
    })
    const glass = new T.Mesh(new T.CylinderGeometry(glassRadius * 1.08, glassRadius * 0.90, glassHeight, 18, 1, true), glassMat)
    glass.position.set(0, glassHeight * 0.5, 0)
    glass.renderOrder = 4
    glass.userData.role = 'solid_3d_prop'
    const rim = new T.Mesh(new T.TorusGeometry(glassRadius * 1.08, 0.0028, 6, 28), new T.MeshBasicMaterial({color: '#0B1C29'}))
    rim.rotation.x = Math.PI / 2
    rim.position.y = glassHeight * 0.5
    rim.userData.role = 'ink_outline'
    glass.add(rim)
    glassRig.add(glass)

    const bottomDisc = new T.Mesh(new T.CylinderGeometry(glassRadius * 0.90, glassRadius * 0.90, 0.012, 20), glassMat)
    bottomDisc.position.set(0, 0.006, 0)
    bottomDisc.userData.role = 'solid_3d_prop'
    glassRig.add(bottomDisc)

    // Rising amber Thai tea cylinder + creamy condensed milk top ring inside glassRig
    const teaMat = new T.MeshToonMaterial({
      color: '#eb7420', emissive: '#6e2505', emissiveIntensity: 0.45, gradientMap: toonGrad,
    })
    const teaCyl = new T.Mesh(new T.CylinderGeometry(glassRadius * 0.94, glassRadius * 0.84, 1.0, 22), teaMat)
    teaCyl.userData.role = 'solid_3d_prop'
    teaCyl.renderOrder = 3
    glassRig.add(teaCyl)

    const creamMat = new T.MeshToonMaterial({
      color: '#fff1d8', emissive: '#543c20', emissiveIntensity: 0.25, gradientMap: toonGrad,
    })
    const creamDisc = new T.Mesh(new T.CylinderGeometry(glassRadius * 0.95, glassRadius * 0.95, 0.013, 22), creamMat)
    creamDisc.userData.role = 'solid_3d_prop'
    creamDisc.renderOrder = 3
    glassRig.add(creamDisc)

    // Frothy pour impact foam ring pulsing on the meniscus
    const foamMat = new T.MeshBasicMaterial({color: '#fff6e4', transparent: true, opacity: 0.78, side: T.DoubleSide})
    const foamRing = new T.Mesh(new T.RingGeometry(0.010, 0.028, 14), foamMat)
    foamRing.rotation.x = -Math.PI / 2
    foamRing.renderOrder = 4
    foamRing.userData.role = 'puddle_fx'
    glassRig.add(foamRing)

    // 6 real 3D ice cubes (parented in world group so they detach and tumble freely on slow-mo glass tip!)
    const iceMat = new T.MeshToonMaterial({
      color: '#e6f7ff', gradientMap: toonGrad, transparent: true, opacity: 0.82,
    })
    const iceCubes = Array.from({length: 6}, (_, i) => {
      const m = new T.Mesh(new T.BoxGeometry(0.036, 0.036, 0.036), iceMat)
      m.userData.role = 'solid_3d_prop'
      const edge = new T.LineSegments(new T.EdgesGeometry(m.geometry), new T.LineBasicMaterial({color: '#4e839c'}))
      edge.userData.role = 'ink_outline'
      m.add(edge)
      group.add(m)
      return {
        mesh: m, ang: (i / 6) * Math.PI * 2, rad: 0.022 + (i % 2) * 0.018, phase: i * 1.1,
        evx: -0.35 + (i - 2.5) * 0.16, evy: 0.55 + (i % 3) * 0.24, evz: 0.42 + (i % 2) * 0.22,
      }
    })

    // Glossy scrolling Thai tea stream texture (amber core + bright vertical specular highlight + bubbles)
    const stCv = document.createElement('canvas')
    stCv.width = 64; stCv.height = 256
    const sg = stCv.getContext('2d')
    const hGrad = sg.createLinearGradient(0, 0, 64, 0)
    hGrad.addColorStop(0.0, 'rgba(182,70,12,0.88)')
    hGrad.addColorStop(0.28, 'rgba(232,110,28,0.96)')
    hGrad.addColorStop(0.52, 'rgba(255,232,190,0.92)')
    hGrad.addColorStop(0.72, 'rgba(225,98,22,0.95)')
    hGrad.addColorStop(1.0, 'rgba(170,62,10,0.88)')
    sg.fillStyle = hGrad; sg.fillRect(0, 0, 64, 256)
    const bRng = seeded(314)
    for (let i = 0; i < 24; i++) {
      sg.fillStyle = i % 2 === 0 ? 'rgba(255,244,218,0.52)' : 'rgba(150,52,8,0.34)'
      sg.beginPath()
      sg.ellipse(bRng() * 64, bRng() * 256, 2 + bRng() * 4, 8 + bRng() * 20, 0, 0, Math.PI * 2)
      sg.fill()
    }
    const streamTex = new T.CanvasTexture(stCv)
    streamTex.colorSpace = T.SRGBColorSpace
    streamTex.wrapS = T.RepeatWrapping
    streamTex.wrapT = T.RepeatWrapping

    // Dynamic tapered ballistic tube mesh (20 length segs × 8 radial segs) updated every frame from liveSpoutPos
    const N_LEN = 20, N_RAD = 8
    const sVerts = new Float32Array((N_LEN + 1) * (N_RAD + 1) * 3)
    const sUvs = new Float32Array((N_LEN + 1) * (N_RAD + 1) * 2)
    const sIdx = []
    for (let i = 0; i <= N_LEN; i++) {
      for (let j = 0; j <= N_RAD; j++) {
        const k = i * (N_RAD + 1) + j
        sUvs[k * 2] = j / N_RAD
        sUvs[k * 2 + 1] = i / N_LEN
      }
    }
    for (let i = 0; i < N_LEN; i++) {
      for (let j = 0; j < N_RAD; j++) {
        const a = i * (N_RAD + 1) + j
        const b = a + 1
        const c = (i + 1) * (N_RAD + 1) + j
        const d = c + 1
        sIdx.push(a, c, b, b, c, d)
      }
    }
    const streamGeo = new T.BufferGeometry()
    streamGeo.setAttribute('position', new T.BufferAttribute(sVerts, 3))
    streamGeo.setAttribute('uv', new T.BufferAttribute(sUvs, 2))
    streamGeo.setIndex(sIdx)
    const streamMat = new T.MeshBasicMaterial({
      map: streamTex, transparent: true, opacity: 0.94, side: T.DoubleSide,
    })
    const streamMesh = new T.Mesh(streamGeo, streamMat)
    streamMesh.userData.role = 'solid_3d_prop'
    streamMesh.renderOrder = 5
    group.add(streamMesh)

    // 12 Meniscus pour micro-splash beads leaping from impact point
    const pRng = seeded(409)
    const amberBeadMat = new T.MeshBasicMaterial({color: '#e57220'})
    const creamBeadMat = new T.MeshBasicMaterial({color: '#fff1d6'})
    const pourBeads = Array.from({length: 12}, (_, i) => {
      const m = new T.Mesh(new T.SphereGeometry(0.0065 + (i % 3) * 0.002, 6, 6), i % 3 === 0 ? creamBeadMat : amberBeadMat)
      m.userData.role = 'solid_3d_prop'
      m.renderOrder = 5
      group.add(m)
      return {mesh: m, ang: (i / 12) * Math.PI * 2 + pRng() * 0.4, spd: 0.14 + pRng() * 0.14, up: 0.34 + pRng() * 0.24, off: pRng() * 0.4}
    })

    // 24 Sleek slow-motion 3D tea splash droplets fanning diagonally off the tipping mouth!
    const dRng = seeded(512)
    const dropAmberMat = new T.MeshToonMaterial({color: '#ef761f', emissive: '#6e2606', emissiveIntensity: 0.45, gradientMap: toonGrad})
    const dropCreamMat = new T.MeshToonMaterial({color: '#fff4df', emissive: '#664a28', emissiveIntensity: 0.30, gradientMap: toonGrad})
    const dropBeads = Array.from({length: 26}, (_, i) => {
      const mat = i % 3 === 0 ? dropCreamMat : dropAmberMat
      const r = 0.0055 + (i % 4) * 0.0024
      const m = new T.Mesh(new T.SphereGeometry(r, 8, 8), mat)
      m.userData.role = 'solid_3d_prop'
      m.renderOrder = 5
      m.visible = false
      group.add(m)
      return {
        mesh: m,
        vx: -0.42 - dRng() * 0.85,
        vy: 0.25 + dRng() * 0.72,
        vz: (dRng() - 0.55) * 0.52,
        delay: dRng() * 0.06,
      }
    })

    function rebuildStream(p0, p1, t) {
      // Natural ballistic gravity arc exiting slightly downward/horizontal from spout mouth straight into glass center!
      const v0y = -0.018
      const c2 = -(v0y + (p0[1] - p1[1]))
      const evalP = (u) => [
        lerp(p0[0], p1[0], u),
        p0[1] + v0y * u + c2 * u * u,
        lerp(p0[2], p1[2], u),
      ]
      for (let i = 0; i <= N_LEN; i++) {
        const u = i / N_LEN
        const c = evalP(u)
        const cNext = evalP(Math.min(1, u + 0.02))
        const cPrev = evalP(Math.max(0, u - 0.02))
        let tx = cNext[0] - cPrev[0], ty = cNext[1] - cPrev[1], tz = cNext[2] - cPrev[2]
        const tl = Math.max(1e-6, Math.hypot(tx, ty, tz))
        tx /= tl; ty /= tl; tz /= tl
        // Side axis perpendicular to tangent (Z axis in side-on view)
        let bx = 0, by = 0, bz = 1
        let nx = ty * bz - tz * by, ny = tz * bx - tx * bz, nz = tx * by - ty * bx
        const nl = Math.max(1e-6, Math.hypot(nx, ny, nz))
        nx /= nl; ny /= nl; nz /= nl
        bx = ny * tz - nz * ty; by = nz * tx - nx * tz; bz = nx * ty - ny * tx

        // Gravity thinning taper + fast downward surface-tension wave
        const rad = lerp(0.0105, 0.0046, Math.pow(u, 0.68)) * (1 + 0.14 * Math.sin(u * 26 - t * 38))
        for (let j = 0; j <= N_RAD; j++) {
          const ang = (j / N_RAD) * Math.PI * 2
          const ca = Math.cos(ang), sa = Math.sin(ang)
          const k = (i * (N_RAD + 1) + j) * 3
          sVerts[k] = c[0] + (ca * nx + sa * bx) * rad
          sVerts[k + 1] = c[1] + (ca * ny + sa * by) * rad
          sVerts[k + 2] = c[2] + (ca * nz + sa * bz) * rad
        }
      }
      streamGeo.attributes.position.needsUpdate = true
      streamGeo.computeVertexNormals()
      streamGeo.computeBoundingSphere()
      streamTex.offset.y = -(t * 4.2) % 1
    }

    const mouthLocal = new T.Vector3(0, glassHeight - 0.01, 0)
    const mouthWorld = new T.Vector3()

    return {
      group,
      glassCenter,
      update(f, liveSpoutPos = null) {
        const t = f / fps
        const pouring = f >= startFrame && f <= endFrame && (dropFrame === null || f < dropFrame)
        const dropping = dropFrame !== null && f >= dropFrame
        const fillU = clamp((f - startFrame) / Math.max(1, endFrame - startFrame))
        const fillH = glassHeight * (dropping ? lerp(0.86, 0.42, clamp((f - dropFrame) / 16)) : (0.18 + 0.68 * fillU))

        teaCyl.scale.set(1, fillH, 1)
        teaCyl.position.set(0, fillH * 0.5, 0)
        creamDisc.position.set(0, fillH, 0)
        foamRing.visible = pouring
        if (pouring) {
          foamRing.position.set(0, fillH + 0.009, 0)
          foamRing.scale.setScalar(0.85 + 0.28 * Math.sin(t * 22))
        }

        // Flowing ballistic tea stream locked to live world spout marker!
        streamMesh.visible = pouring
        if (pouring) {
          const p0 = liveSpoutPos || spoutPos
          const p1 = [glassCenter[0], glassCenter[1] + fillH - 0.012, glassCenter[2]]
          rebuildStream(p0, p1, t)
        }

        // Meniscus splash beads popping during pour
        pourBeads.forEach((pb) => {
          pb.mesh.visible = pouring
          if (!pouring) return
          const age = ((t + pb.off) % 0.22) / 0.22
          const tau = age * 0.16
          pb.mesh.position.set(
            glassCenter[0] + Math.cos(pb.ang) * pb.spd * tau,
            glassCenter[1] + fillH + pb.up * tau - 4.9 * tau * tau,
            glassCenter[2] + Math.sin(pb.ang) * pb.spd * tau
          )
        })

        if (!dropping) {
          glassRig.position.set(...glassCenter)
          glassRig.rotation.set(0, 0, 0)
          iceCubes.forEach((ic, i) => {
            const bob = pouring ? Math.sin(t * 7.5 + ic.phase) * 0.007 : Math.sin(t * 2.2 + ic.phase) * 0.002
            ic.mesh.position.set(
              glassCenter[0] + Math.cos(ic.ang + t * (pouring ? 1.2 : 0.25)) * ic.rad,
              glassCenter[1] + fillH - 0.012 + bob,
              glassCenter[2] + Math.sin(ic.ang + t * (pouring ? 1.2 : 0.25)) * ic.rad
            )
            ic.mesh.rotation.set(t * (0.4 + i * 0.1), ic.ang + t * 0.5, Math.sin(t + i) * 0.35)
          })
          dropBeads.forEach((db) => { db.mesh.visible = false })
        } else {
          // Real 3D slow-motion glass tip diagonally left-forward across the counter!
          const dt = (f - dropFrame) / (fps * 2.2) // ~0.0..0.32s across 18f
          const gz = Math.min(-0.36, glassCenter[2] + dt * 0.65)
          const gx = glassCenter[0] - dt * 0.14
          const gy = glassCenter[1] + Math.sin(Math.min(1, dt * 3.8) * Math.PI * 0.5) * 0.075
          glassRig.position.set(gx, gy, gz)
          glassRig.rotation.set(Math.min(0.55, dt * 1.6), -dt * 0.28, Math.min(1.28, dt * 3.6))
          glassRig.updateMatrixWorld(true)
          mouthWorld.copy(mouthLocal).applyMatrix4(glassRig.matrixWorld)
          const rimX = mouthWorld.x
          const rimY = mouthWorld.y
          const rimZ = mouthWorld.z

          // Scatter exact same 6 ice cubes in a crisp readable fan out of the tipping mouth!
          iceCubes.forEach((ic, i) => {
            const s = Math.max(0, dt - i * 0.012)
            ic.mesh.position.set(
              rimX - (0.28 + i * 0.16) * s,
              Math.max(0.955, rimY + (0.48 + (i % 3) * 0.24) * s - 2.1 * s * s),
              rimZ + ((i % 2 === 0 ? 1 : -1) * 0.26 + 0.08) * s
            )
            ic.mesh.rotation.set(s * (7 + i * 2), s * 5 + ic.ang, s * 8)
          })

          // Dramatic elongated glossy amber & cream splash droplets fanning out sideways from the rim!
          dropBeads.forEach((db, i) => {
            const s = dt - db.delay
            db.mesh.visible = s > 0 && s < 1.1
            if (!db.mesh.visible) return
            const vx = db.vx * 0.85, vy = (db.vy + 0.18) - 2.8 * s, vz = db.vz * 0.9
            db.mesh.position.set(rimX + vx * s, Math.max(0.94, rimY + (db.vy + 0.18) * s - 1.4 * s * s), rimZ + vz * s)
            db.mesh.scale.set(0.85, 1.0 + Math.min(1.3, Math.hypot(vx, vy, vz) * 0.65), 0.85)
            db.mesh.rotation.z = -Math.atan2(vx, vy)
          })
        }

        return {fillU, pouring, dropping}
      },
    }
  }

  /**
   * Multi-layer fluted Volumetric God Rays + deterministic 3D floating dust motes.
   * All cones and points carry userData.role = 'light_halo' for Gate 2 compliance.
   */
  function createVolumetricLightShaft(T, {
    origin = [0, 3.4, -0.8],
    target = [0, 0.2, -0.8],
    radiusTop = 0.14,
    radiusBottom = 1.45,
    color = '#ffd27a',
    intensity = 0.85,
    dustCount = 110,
    dustSize = 0.045,
    seed = 707,
    fps = 24,
  } = {}) {
    const group = new T.Group()
    group.name = 'volumetric_god_ray'
    const oV = new T.Vector3(...origin)
    const tV = new T.Vector3(...target)
    const dir = tV.clone().sub(oV)
    const len = Math.max(0.2, dir.length())
    group.position.copy(oV)
    group.quaternion.setFromUnitVectors(new T.Vector3(0, -1, 0), dir.normalize())

    function makeRayStreakTex(seedOff) {
      const cv = document.createElement('canvas')
      cv.width = 128; cv.height = 256
      const g = cv.getContext('2d')
      const img = g.createImageData(128, 256)
      const d = img.data
      for (let y = 0; y < 256; y++) {
        const v = y / 255 // 0 = apex (top), 1 = base (bottom)
        const vFade = Math.pow(1 - v, 1.55) * (0.35 + 0.65 * Math.min(1, v * 8.0))
        for (let x = 0; x < 128; x++) {
          const u = (x / 128) * Math.PI * 2
          const streak = 0.42
            + 0.28 * Math.sin(u * 5.0 + seedOff)
            + 0.20 * Math.cos(u * 11.0 - seedOff * 1.4)
            + 0.10 * Math.sin(u * 19.0 + seedOff * 0.7)
          const a = Math.max(0, Math.min(1, vFade * streak * 0.78))
          const i = (y * 128 + x) * 4
          d[i] = 255; d[i + 1] = 250; d[i + 2] = 238; d[i + 3] = Math.round(a * 255)
        }
      }
      g.putImageData(img, 0, 0)
      const tex = new T.CanvasTexture(cv)
      tex.colorSpace = T.SRGBColorSpace
      tex.wrapS = T.RepeatWrapping
      tex.wrapT = T.ClampToEdgeWrapping
      return tex
    }

    const rayTex1 = makeRayStreakTex(0.6)
    const rayTex2 = makeRayStreakTex(2.9)
    const mat1 = new T.MeshBasicMaterial({
      map: rayTex1, color, transparent: true, opacity: 0.42 * intensity,
      depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide,
    })
    const mat2 = new T.MeshBasicMaterial({
      map: rayTex2, color, transparent: true, opacity: 0.34 * intensity,
      depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide,
    })
    const outerCone = new T.Mesh(new T.CylinderGeometry(radiusTop, radiusBottom, len, 20, 1, true), mat1)
    outerCone.position.y = -len * 0.5
    outerCone.renderOrder = 6
    outerCone.userData.role = 'light_halo'
    group.add(outerCone)

    const innerCone = new T.Mesh(new T.CylinderGeometry(radiusTop * 0.55, radiusBottom * 0.58, len * 0.94, 16, 1, true), mat2)
    innerCone.position.y = -len * 0.47
    innerCone.renderOrder = 6
    innerCone.userData.role = 'light_halo'
    group.add(innerCone)

    // 3D floating dust motes glowing softly inside cone frustum
    const rng = seeded(seed)
    const motes = Array.from({length: dustCount}, () => ({
      u: 0.06 + rng() * 0.89,
      rFrac: Math.sqrt(rng()) * 0.88,
      ang: rng() * Math.PI * 2,
      driftSpd: 0.28 + rng() * 0.45,
      twinkleSpd: 1.5 + rng() * 2.8,
      phase: rng() * Math.PI * 2,
      lift: 0.04 + rng() * 0.09,
    }))
    const dotCv = document.createElement('canvas')
    dotCv.width = 64; dotCv.height = 64
    const dg = dotCv.getContext('2d')
    const dGrad = dg.createRadialGradient(32, 32, 2, 32, 32, 30)
    dGrad.addColorStop(0.0, 'rgba(255,252,240,1.0)')
    dGrad.addColorStop(0.38, 'rgba(255,235,190,0.65)')
    dGrad.addColorStop(1.0, 'rgba(255,220,160,0.0)')
    dg.fillStyle = dGrad; dg.fillRect(0, 0, 64, 64)
    const dotTex = new T.CanvasTexture(dotCv)
    dotTex.colorSpace = T.SRGBColorSpace

    const pPos = new Float32Array(dustCount * 3)
    const pCol = new Float32Array(dustCount * 3)
    const pGeo = new T.BufferGeometry()
    pGeo.setAttribute('position', new T.BufferAttribute(pPos, 3))
    pGeo.setAttribute('color', new T.BufferAttribute(pCol, 3))
    const pMat = new T.PointsMaterial({
      map: dotTex, size: dustSize, vertexColors: true, transparent: true, opacity: 0.92,
      blending: T.AdditiveBlending, depthTest: true, depthWrite: false, sizeAttenuation: true,
    })
    const dustPts = new T.Points(pGeo, pMat)
    dustPts.renderOrder = 6
    dustPts.frustumCulled = false
    dustPts.userData.role = 'light_halo'
    group.add(dustPts)

    const tintCol = new T.Color(color)
    return {
      group,
      update(f, mult = 1.0) {
        const t = f / fps
        const shim = (0.90 + 0.10 * Math.sin(t * 1.4)) * mult
        mat1.opacity = 0.42 * intensity * shim
        mat2.opacity = 0.34 * intensity * shim
        rayTex1.offset.x = (t * 0.025) % 1
        rayTex2.offset.x = -(t * 0.018) % 1

        for (let i = 0; i < dustCount; i++) {
          const m = motes[i]
          const u = 0.06 + (((m.u - t * 0.015 * m.driftSpd) % 0.89) + 0.89) % 0.89
          const rAtU = lerp(radiusTop, radiusBottom, u) * m.rFrac
          const ang = m.ang + Math.sin(t * m.driftSpd + m.phase) * 0.35
          const dx = Math.sin(t * 0.7 + m.phase) * m.lift
          const dy = Math.cos(t * 0.55 + m.phase) * m.lift
          const dz = Math.cos(t * 0.62 + m.phase * 1.3) * m.lift
          const idx = i * 3
          pPos[idx] = Math.cos(ang) * rAtU + dx
          pPos[idx + 1] = -u * len + dy
          pPos[idx + 2] = Math.sin(ang) * rAtU + dz
          const edgeFade = Math.sin(Math.min(1, u / 0.89) * Math.PI) * (1.0 - m.rFrac * 0.35)
          const tw = 0.35 + 0.65 * (0.5 + 0.5 * Math.sin(t * m.twinkleSpd + m.phase))
          const br = edgeFade * tw * Math.min(1.2, intensity * mult)
          pCol[idx] = tintCol.r * br
          pCol[idx + 1] = tintCol.g * br
          pCol[idx + 2] = tintCol.b * br
        }
        pGeo.attributes.position.needsUpdate = true
        pGeo.attributes.color.needsUpdate = true
      },
    }
  }

  /**
   * Real-time half-res planar water/wet-floor reflection shader with multi-ring rain ripple
   * distortion, 7-tap vertical glossy smear blur, organic puddle noise, and Fresnel grazing boost.
   */
  function createPlanarReflection(T, {
    width = 540,
    height = 960,
    planeY = 0.012,
    center = [0, -10.0],
    size = [9.0, 20.0],
    reflectivity = 0.52,
    roughness = 0.008,
    rippleAmp = 0.009,
    puddleNoise = 0.55,
    tint = '#8cbce0',
    fps = 24,
  } = {}) {
    const rw = Math.max(128, Math.round(width * 0.5))
    const rh = Math.max(170, Math.round(height * 0.5))
    const reflRT = new T.WebGLRenderTarget(rw, rh, {
      minFilter: T.LinearFilter, magFilter: T.LinearFilter, type: T.UnsignedByteType,
    })
    const reflCam = new T.PerspectiveCamera(44, width / height, 0.05, 115)
    const uniforms = {
      tReflection: {value: reflRT.texture},
      uRes: {value: new T.Vector2(width, height)},
      uTime: {value: 0},
      uReflectivity: {value: reflectivity},
      uRoughness: {value: roughness},
      uRippleAmp: {value: rippleAmp},
      uPuddleNoise: {value: puddleNoise},
      uTint: {value: new T.Color(tint)},
    }
    const mat = new T.ShaderMaterial({
      uniforms,
      transparent: true,
      depthTest: true,
      depthWrite: false,
      vertexShader: `
        varying vec2 vWorldXZ;
        varying vec3 vViewDir;
        void main() {
          vec4 wp = modelMatrix * vec4(position, 1.0);
          vWorldXZ = wp.xz;
          vViewDir = normalize(cameraPosition - wp.xyz);
          gl_Position = projectionMatrix * viewMatrix * wp;
        }
      `,
      fragmentShader: `
        uniform sampler2D tReflection;
        uniform vec2 uRes;
        uniform float uTime;
        uniform float uReflectivity;
        uniform float uRoughness;
        uniform float uRippleAmp;
        uniform float uPuddleNoise;
        uniform vec3 uTint;
        varying vec2 vWorldXZ;
        varying vec3 vViewDir;

        float puddleMask(vec2 p) {
          float n = 0.5 + 0.25 * sin(p.x * 1.15 + 0.4) * cos(p.y * 0.62 - 0.8)
                  + 0.16 * sin(p.x * 2.4 - p.y * 1.3 + 1.1)
                  + 0.09 * cos(p.x * 3.8 + p.y * 2.1);
          return smoothstep(0.24, 0.72, n);
        }

        void main() {
          vec2 uv = vec2(gl_FragCoord.x / uRes.x, 1.0 - gl_FragCoord.y / uRes.y);
          // Multi-ring deterministic rain ripple waves in world space
          float r1 = sin(length(vWorldXZ - vec2(-0.8, -6.5)) * 18.0 - uTime * 9.5);
          float r2 = sin(length(vWorldXZ - vec2(1.1, -9.2)) * 15.0 - uTime * 8.2 + 1.7);
          float r3 = sin(length(vWorldXZ - vec2(-0.2, -12.6)) * 16.5 - uTime * 10.1 + 3.4);
          float shimmerX = sin(vWorldXZ.y * 9.0 + uTime * 4.5) * 0.45 + (r1 + r2 + r3) * 0.24;
          float shimmerY = cos(vWorldXZ.x * 7.5 - uTime * 3.8) * 0.35 + (r1 - r2) * 0.20;
          vec2 dUv = vec2(shimmerX, shimmerY) * uRippleAmp;

          // 7-tap vertical/radial glossy blur smearing neon signs & headlights on wet street
          vec3 col = vec3(0.0);
          float wSum = 0.0;
          for (int k = -3; k <= 3; k++) {
            float fk = float(k);
            float w = 1.0 - abs(fk) * 0.20;
            vec2 off = vec2(fk * uRoughness * 0.32, fk * uRoughness * 1.45);
            vec2 suv = clamp(uv + dUv + off, vec2(0.002), vec2(0.998));
            col += texture2D(tReflection, suv).rgb * w;
            wSum += w;
          }
          col /= max(0.0001, wSum);

          float pm = mix(1.0, mix(0.32, 1.0, puddleMask(vWorldXZ)), uPuddleNoise);
          float fresnel = mix(0.55, 1.0, pow(1.0 - clamp(abs(vViewDir.y), 0.0, 1.0), 2.0));
          float alpha = clamp(uReflectivity * pm * fresnel, 0.0, 0.88);
          gl_FragColor = vec4(col * uTint, alpha);
          #include <colorspace_fragment>
        }
      `,
    })
    const mesh = new T.Mesh(new T.PlaneGeometry(size[0], size[1]), mat)
    mesh.rotation.x = -Math.PI / 2
    mesh.position.set(center[0], planeY, center[1])
    mesh.renderOrder = 2
    mesh.userData.role = 'wet_reflection'

    const HIDE_ROLES = new Set(['indoor_floor', 'ground_surface', 'puddle_fx', 'wet_reflection', 'contact_ao'])
    return {
      mesh,
      uniforms,
      render(renderer, world, mainCam, pose, f) {
        reflCam.fov = mainCam.fov
        reflCam.aspect = mainCam.aspect
        reflCam.near = mainCam.near
        reflCam.far = mainCam.far
        reflCam.position.set(pose.eye[0], 2 * planeY - pose.eye[1], pose.eye[2])
        reflCam.up.set(0, 1, 0)
        reflCam.lookAt(pose.tgt[0], 2 * planeY - pose.tgt[1], pose.tgt[2])
        if (pose.rollDeg) reflCam.rotateZ((-pose.rollDeg * Math.PI) / 180)
        reflCam.updateProjectionMatrix()
        reflCam.updateMatrixWorld()

        const saved = []
        world.traverse((obj) => {
          if (obj.isMesh && HIDE_ROLES.has(obj.userData?.role)) {
            saved.push([obj, obj.visible])
            obj.visible = false
          }
        })
        const prevRT = renderer.getRenderTarget()
        renderer.setRenderTarget(reflRT)
        renderer.clear()
        renderer.render(world, reflCam)
        renderer.setRenderTarget(prevRT)
        for (const [obj, vis] of saved) obj.visible = vis
        uniforms.uTime.value = f / fps
      },
      dispose() {
        reflRT.dispose()
        mat.dispose()
        mesh.geometry.dispose()
      },
    }
  }

  root.OneScenePhysics = {
    seeded,
    eulerNormal,
    simulateFlutterBody,
    applyPlateBend,
    simulateClothSheet,
    applyClothFrame,
    createRainSystem,
    createPuddleRipples,
    createPendulumLamp,
    createGlassFracture,
    createSparkAndSmokeSystem,
    createSteamPlume,
    createLiquidPour,
    createVolumetricLightShaft,
    createPlanarReflection,
  }
})(typeof window !== 'undefined' ? window : globalThis)
