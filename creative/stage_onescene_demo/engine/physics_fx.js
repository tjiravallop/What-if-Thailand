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
    count = 450,
    bounds = [-4.2, 4.2, 0.0, 9.5, -19.0, 5.5],
    slantX = -0.14,
    streakLen = 0.62,
    speed = 11.5,
    seed = 505,
    fps = 24,
  } = {}) {
    const rng = seeded(seed)
    const [x0, x1, y0, y1, z0, z1] = bounds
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
      color: '#cfe8ff',
      transparent: true,
      opacity: 0,
      depthWrite: false,
      blending: T.AdditiveBlending,
    })
    const mesh = new T.LineSegments(geo, mat)
    mesh.renderOrder = 7
    mesh.frustumCulled = false

    const spanY = y1 - y0
    const spanX = x1 - x0
    return {
      mesh,
      mat,
      update(f, intensity, tintHex) {
        mesh.visible = intensity > 0.01
        if (!mesh.visible) return
        mat.opacity = clamp(intensity) * 0.48
        if (tintHex) mat.color.set(tintHex)
        const t = f / fps
        for (let i = 0; i < count; i++) {
          const d = drops[i]
          const yRaw = d.y - t * d.sp
          const y = y0 + (((yRaw - y0) % spanY) + spanY) % spanY
          const xRaw = d.x + t * d.sp * slantX
          const x = x0 + (((xRaw - x0) % spanX) + spanX) % spanX
          const idx = i * 6
          positions[idx] = x
          positions[idx + 1] = y
          positions[idx + 2] = d.z
          positions[idx + 3] = x - slantX * d.len
          positions[idx + 4] = y + d.len
          positions[idx + 5] = d.z
        }
        geo.attributes.position.needsUpdate = true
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

  root.OneScenePhysics = {
    seeded,
    eulerNormal,
    simulateFlutterBody,
    applyPlateBend,
    simulateClothSheet,
    applyClothFrame,
    createRainSystem,
    createPuddleRipples,
  }
})(typeof window !== 'undefined' ? window : globalThis)
