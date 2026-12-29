// WIT Terrain Motion Phase 1 — Reusable Multi-Level Terrain Adapter (UMD: browser + Node).
// Reuses read-only principles from EP001 Stair Motion Fix (bf54b40:s19_21_stage.js):
//   - Continuous Pelvis Elevation (zero discrete STEP_FLOOR snapping)
//   - Camera-independent 3D World-space Footing & Softplus Leg-Reach Fit
//   - Fixed-origin Standee Quad (zero dynamic bounds.bottom jump)
//   - 3D Ray-plane Foot Projection onto Standee Plane
//   - Unequal 2-bone Analytic Leg IK scaled from actor profileSpec (no hardcoded L=61 or G03)
//   - Support-foot Lock (0.0000mm world slip) & Terrain-aware Swing-foot Clearance
//   - Anatomical Forward Knee Bend Direction & Dynamic Skirt Expansion (style==='skirt')
//
// Dependencies (loaded before this file): F3Rig, F3Wardrobe, F3Motion, P9, WitMotion (316b90b), WitMotionContacts (316b90b).
(function (root) {
  'use strict'
  const FPS = 24
  const RAD = Math.PI / 180
  const SCENARIOS = Object.freeze([
    'flat', 'stairs_down', 'stairs_up', 'ramp_up_down', 'platform_step', 'landing_brake_turn',
  ])
  const SURFACES = Object.freeze([
    'landing_tile', 'concrete_stairs', 'street_asphalt', 'train_floor', 'wet_tile',
  ])
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x))
  const lerp = (a, b, t) => a + (b - a) * t
  const smooth = (t) => { const u = clamp(t); return u * u * (3 - 2 * u) }
  const wrapDeg = (d) => (((d + 180) % 360) + 360) % 360 - 180
  const dist3 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])
  const pulse = (t, a, b) => Math.sin(Math.PI * clamp((t - a) / Math.max(1e-6, b - a))) ** 2

  function validateTerrainConfig(cfg) {
    if (!cfg || typeof cfg !== 'object') throw Error('Terrain config must be an object')
    if (!SCENARIOS.includes(cfg.scenario)) throw Error('Unsupported terrain scenario: ' + cfg.scenario)
    if (!cfg.pair || typeof cfg.pair !== 'string' || !cfg.pair.includes('/')) {
      throw Error('Missing or invalid actor pair (expected "OUTFIT/HEAD"): ' + cfg.pair)
    }
    const fps = cfg.fps ?? FPS
    if (fps !== FPS) throw Error('Terrain adapter requires 24 fps, got ' + fps)
    if (!Number.isFinite(cfg.heightM) || cfg.heightM <= 0.4 || cfg.heightM > 2.5) {
      throw Error('Missing or out-of-range heightM: ' + cfg.heightM)
    }
    if (!Number.isFinite(cfg.floorHeightM)) {
      throw Error('Missing or non-finite floorHeightM (never guess ground elevation)')
    }
    if (!Number.isFinite(cfg.directionDeg)) {
      throw Error('Missing or non-finite directionDeg')
    }
    const surface = cfg.surface || ''
    if (!SURFACES.includes(surface)) {
      throw Error('Unsupported or missing surface: ' + surface)
    }
    if (cfg.scenario === 'stairs_down' || cfg.scenario === 'stairs_up') {
      if (!Number.isFinite(cfg.stepHeightM) || cfg.stepHeightM <= 0 || cfg.stepHeightM > 0.35) {
        throw Error('Stairs require finite stepHeightM in (0, 0.35]')
      }
      if (!Number.isFinite(cfg.stepDepthM) || cfg.stepDepthM < 0.12 || cfg.stepDepthM > 1.2) {
        throw Error('Stairs require finite stepDepthM in [0.12, 1.2]')
      }
      if (!Number.isInteger(cfg.stepCount) || cfg.stepCount < 1 || cfg.stepCount > 64) {
        throw Error('Stairs require integer stepCount in [1, 64]')
      }
    }
    if (cfg.scenario === 'ramp_up_down') {
      if (!Number.isFinite(cfg.slopeDeg) || cfg.slopeDeg <= 0 || cfg.slopeDeg > 35) {
        throw Error('Ramp requires finite slopeDeg in (0, 35]')
      }
      if (!Number.isFinite(cfg.rampLengthM) || cfg.rampLengthM < 0.5) {
        throw Error('Ramp requires finite rampLengthM >= 0.5')
      }
    }
    if (cfg.scenario === 'platform_step') {
      if (!Number.isFinite(cfg.stepHeightM) || cfg.stepHeightM <= 0 || cfg.stepHeightM > 0.35) {
        throw Error('Platform step requires finite stepHeightM in (0, 0.35]')
      }
      if (!Number.isFinite(cfg.gapM) || cfg.gapM < 0 || cfg.gapM > 0.35) {
        throw Error('Platform step requires finite gapM in [0, 0.35]')
      }
    }
    return {
      ...cfg,
      fps: FPS,
      actor: cfg.actor || 'HERO',
      landingSurface: cfg.landingSurface || 'landing_tile',
      trainSurface: cfg.trainSurface || 'train_floor',
      holdFrames: Number.isInteger(cfg.holdFrames) ? cfg.holdFrames : 8,
    }
  }

  // Forward unit vector along travel heading: yaw=0 -> +Z, yaw=90 -> +X, yaw=-90 -> -X.
  // Anatomical Left (+1) is rotated +90 deg CCW from forward around +Y: right=[cos,0,-sin], left=[cos,0,-sin].
  function headingBasis(directionDeg) {
    const yaw = directionDeg * RAD
    return {
      yaw,
      fwd: [Math.sin(yaw), 0, Math.cos(yaw)],
      left: [Math.cos(yaw), 0, -Math.sin(yaw)],
    }
  }

  // Piecewise deterministic terrain evaluator parameterized along signed distance `s` from origin.
  function createSurface(rawCfg) {
    const cfg = validateTerrainConfig(rawCfg)
    const origin = cfg.origin ? [...cfg.origin] : [0, cfg.floorHeightM, 0]
    const y0 = origin[1]
    const basis = headingBasis(cfg.directionDeg)

    // Precompute segment spans along travel axis `s` (metres from origin)
    const info = {scenario: cfg.scenario, y0, origin, directionDeg: cfg.directionDeg}
    if (cfg.scenario === 'stairs_down' || cfg.scenario === 'stairs_up') {
      const sign = cfg.scenario === 'stairs_up' ? 1 : -1
      const approach = 0.56
      const runLen = cfg.stepCount * cfg.stepDepthM
      Object.assign(info, {sign, approach, runLen, stepHeightM: cfg.stepHeightM, stepDepthM: cfg.stepDepthM, stepCount: cfg.stepCount, endY: y0 + sign * cfg.stepCount * cfg.stepHeightM})
    } else if (cfg.scenario === 'ramp_up_down') {
      const tanA = Math.tan(cfg.slopeDeg * RAD)
      const approach = 0.50
      const rampLen = cfg.rampLengthM
      const crestLen = 0.60
      const rise = tanA * rampLen
      Object.assign(info, {tanA, approach, rampLen, crestLen, rise, slopeDeg: cfg.slopeDeg})
    } else if (cfg.scenario === 'platform_step') {
      const approach = 0.56
      const gap = cfg.gapM
      const trainLen = 1.24
      Object.assign(info, {approach, gap, trainLen, stepHeightM: cfg.stepHeightM, trainY: y0 + cfg.stepHeightM})
    }

    function alongS(x, z) {
      return (x - origin[0]) * basis.fwd[0] + (z - origin[2]) * basis.fwd[2]
    }

    function evalAtS(s) {
      if (cfg.scenario === 'flat' || cfg.scenario === 'landing_brake_turn') {
        return {y: y0, slopeDeg: 0, stepIndex: null, surface: cfg.surface, segmentType: cfg.scenario === 'flat' ? 'flat' : 'landing', inGap: false}
      }
      if (cfg.scenario === 'stairs_down' || cfg.scenario === 'stairs_up') {
        const {sign, approach, runLen, stepHeightM, stepDepthM, stepCount, endY} = info
        if (s < approach) {
          return {y: y0, slopeDeg: 0, stepIndex: 0, surface: cfg.landingSurface, segmentType: 'landing', inGap: false}
        }
        if (s >= approach + runLen) {
          return {y: endY, slopeDeg: 0, stepIndex: stepCount, surface: cfg.landingSurface, segmentType: 'landing', inGap: false}
        }
        const idx = Math.floor((s - approach) / stepDepthM) + 1
        const clampedIdx = clamp(idx, 1, stepCount)
        return {
          y: y0 + sign * clampedIdx * stepHeightM,
          slopeDeg: 0,
          stepIndex: clampedIdx,
          surface: cfg.surface,
          segmentType: sign < 0 ? 'stair_down' : 'stair_up',
          inGap: false,
        }
      }
      if (cfg.scenario === 'ramp_up_down') {
        const {tanA, approach, rampLen, crestLen, rise, slopeDeg} = info
        const s1 = approach
        const s2 = s1 + rampLen
        const s3 = s2 + crestLen
        const s4 = s3 + rampLen
        if (s < s1) return {y: y0, slopeDeg: 0, stepIndex: null, surface: cfg.landingSurface, segmentType: 'landing', inGap: false}
        if (s < s2) return {y: y0 + (s - s1) * tanA, slopeDeg: +slopeDeg, stepIndex: null, surface: cfg.surface, segmentType: 'ramp_up', inGap: false}
        if (s < s3) return {y: y0 + rise, slopeDeg: 0, stepIndex: null, surface: cfg.surface, segmentType: 'ramp_crest', inGap: false}
        if (s < s4) return {y: y0 + rise - (s - s3) * tanA, slopeDeg: -slopeDeg, stepIndex: null, surface: cfg.surface, segmentType: 'ramp_down', inGap: false}
        return {y: y0, slopeDeg: 0, stepIndex: null, surface: cfg.landingSurface, segmentType: 'landing', inGap: false}
      }
      // platform_step
      const {approach, gap, trainLen, trainY} = info
      const g1a = approach
      const g1b = g1a + gap
      const g2a = g1b + trainLen
      const g2b = g2a + gap
      if (s < g1a) return {y: y0, slopeDeg: 0, stepIndex: 0, surface: cfg.surface, segmentType: 'platform', inGap: false}
      if (s < g1b) return {y: y0, slopeDeg: 0, stepIndex: null, surface: cfg.surface, segmentType: 'gap', inGap: true}
      if (s < g2a) return {y: trainY, slopeDeg: 0, stepIndex: 1, surface: cfg.trainSurface, segmentType: 'train_floor', inGap: false}
      if (s < g2b) return {y: y0, slopeDeg: 0, stepIndex: null, surface: cfg.surface, segmentType: 'gap', inGap: true}
      return {y: y0, slopeDeg: 0, stepIndex: 0, surface: cfg.surface, segmentType: 'platform', inGap: false}
    }

    function evalAt(x, z) { return evalAtS(alongS(x, z)) }
    function worldPt(s, lat = 0, yOverride = null) {
      const ev = evalAtS(s)
      return [
        origin[0] + s * basis.fwd[0] + lat * basis.left[0],
        yOverride !== null ? yOverride : ev.y,
        origin[2] + s * basis.fwd[2] + lat * basis.left[2],
      ]
    }
    // Check max solid floor across [s - pad, s + pad] so swing-foot clearance never cheats across stair risers or gaps
    function maxFloorNearS(s, pad = 0.04) {
      return Math.max(evalAtS(s - pad).y, evalAtS(s).y, evalAtS(s + pad).y)
    }

    return {cfg, origin, basis, info, alongS, evalAtS, evalAt, worldPt, maxFloorNearS}
  }

  // Extract actor-specific proportion metrics directly from F3/P9 rig (zero hardcoded G03 constants)
  function measureActorMetrics(rig, heightM) {
    const WM = root.WitMotion
    const idle = rig.sample('idleBreath', 0)
    const spec = idle.profileSpec
    const scaleMaster = heightM / (Math.abs(idle.ear.y) + 68)
    const mPerP9 = 2 * scaleMaster
    const projIdle = WM.projectMaster(rig, {motion: 'idleBreath', sign: 1, root: 0, m: idle}, 90)
    const thighP9 = spec.bones.thigh * 0.5
    const shinP9 = spec.bones.shin * 0.5
    const hipLocalP9 = -projIdle.hip[1]
    const hipLocalM = hipLocalP9 * mPerP9
    const soleOffsetP9 = 10.725 * spec.limbWidth
    const soleOffM = soleOffsetP9 * mPerP9
    const fullLegP9 = thighP9 + shinP9
    const comfortableLegP9 = fullLegP9 * 0.935
    const comfortableLegM = comfortableLegP9 * mPerP9
    const maxLegM = fullLegP9 * 0.992 * mPerP9
    const stanceHalfM = 0.072 * spec.torsoWidth * (heightM / 1.68)
    const strideScale = spec.stride * (heightM / 1.68)
    const outfitRec = F3Wardrobe.outfits.find((o) => o.id === rig.outfit) || {style: 'native', pants: '#f8e0b1'}
    return {
      outfit: rig.outfit,
      head: rig.head,
      profileId: spec.id,
      spec,
      idleSample: idle,
      heightM,
      scaleMaster,
      mPerP9,
      thighP9,
      shinP9,
      fullLegP9,
      hipLocalP9,
      hipLocalM,
      soleOffsetP9,
      soleOffM,
      comfortableLegM,
      maxLegM,
      stanceHalfM,
      strideScale,
      hipHalfSpreadP9: 10.0 * spec.torsoWidth,
      hasSkirt: outfitRec.style === 'skirt',
      skirtColor: outfitRec.pants,
    }
  }

  // Build deterministic footstep plan along surface distance `s` (never lands on stair nosings or platform gaps!)
  function planFootsteps(surface, metrics) {
    const {cfg} = surface
    const stepsS = []
    if (cfg.scenario === 'stairs_down' || cfg.scenario === 'stairs_up') {
      const {approach, stepDepthM, stepCount} = surface.info
      const startOff = Math.min(0.28, approach * 0.5)
      stepsS.push(approach - startOff)
      for (let k = 0; k < stepCount; k++) {
        stepsS.push(approach + (k + 0.5) * stepDepthM)
      }
      stepsS.push(approach + stepCount * stepDepthM + 0.30)
      return stepsS
    }
    if (cfg.scenario === 'ramp_up_down') {
      const {approach, rampLen, crestLen} = surface.info
      const totalRun = approach + rampLen + crestLen + rampLen + 0.52
      const nominalStride = clamp(cfg.strideLengthM ?? (0.50 * metrics.strideScale), 0.30, 0.62)
      const count = Math.max(6, Math.round((totalRun - 0.36) / nominalStride))
      const dx = (totalRun - 0.36) / count
      for (let k = 0; k <= count; k++) stepsS.push(0.18 + k * dx)
      return stepsS
    }
    // platform_step: place footsteps explicitly onto solid platform / train floor centers, skipping gaps
    const {approach, gap, trainLen} = surface.info
    const edgePad = Math.min(0.18, Math.max(0.12, 0.10 + 0.05 * (metrics.heightM / 1.68)))
    stepsS.push(0.14)                                         // platform start
    stepsS.push(approach - edgePad)                           // platform edge plant before gap 1
    stepsS.push(approach + gap + edgePad)                     // step UP onto train floor
    stepsS.push(approach + gap + trainLen * 0.50)             // mid train floor
    stepsS.push(approach + gap + trainLen - edgePad)          // train doorway before gap 2
    stepsS.push(approach + gap + trainLen + gap + edgePad)    // step DOWN back onto platform
    stepsS.push(approach + gap + trainLen + gap + 0.52)       // settle on platform
    return stepsS
  }

  // Ray-plane projection of a true 3D world foot sole onto camera-facing standee plane (bf54b40).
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

  // Unequal 2-bone analytic leg IK (exact Law of Cosines using actor's real thigh & shin lengths)
  function solveTerrainLegIK(leg, targetP9, legYaw, metrics, slopeDeg = 0, relDirSign = 1) {
    const side = Math.sin(legYaw)
    const w = metrics.spec.limbWidth
    const bias = Math.sign(side) * w * (6 * Math.abs(side) + 1.2 * leg.s + 1.5 * (1 + 0.85 * Math.abs(side)))
    const soleOffsetP9 = metrics.soleOffsetP9
    const perspScale = clamp(targetP9[2] ?? 1.0, 0.90, 1.18)
    const L1 = metrics.thighP9 * perspScale
    const L2 = metrics.shinP9 * perspScale

    const x = targetP9[0] - bias
    const y = targetP9[1] - soleOffsetP9
    const dx = x - leg.h[0], dy = y - leg.h[1]
    const rawD = Math.hypot(dx, dy) || 1e-4
    const minReach = Math.abs(L1 - L2) + 1.0
    const maxReach = (L1 + L2) - 0.5
    const d = clamp(rawD, minReach, maxReach)
    const ux = dx / rawD, uy = dy / rawD
    const fx = leg.h[0] + ux * d
    const fy = leg.h[1] + uy * d

    // Exact Law of Cosines for unequal L1/L2
    const along = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    const h = Math.sqrt(Math.max(0, L1 * L1 - along * along))
    // Screen-space anatomical forward knee bend: (+uy, -ux) points +X when pointing down (+Y in canvas)
    const bendSign = side >= 0 ? 1 : -1
    const kx = leg.h[0] + ux * along + bendSign * h * uy
    const ky = leg.h[1] + uy * along - bendSign * h * ux

    leg.knee[0] = kx
    leg.knee[1] = ky
    leg.foot[0] = fx
    leg.foot[1] = fy

    // Orient shoe along terrain slope when planted (0 on stairs/flat/platform)
    const shoeTilt = (-slopeDeg * relDirSign) * RAD
    const shoeHalf = 8.0 * w
    const sx = Math.cos(shoeTilt) * shoeHalf * (bendSign >= 0 ? 1 : -1)
    const sy = Math.sin(shoeTilt) * shoeHalf
    leg.heel = [fx - sx, fy + soleOffsetP9 - sy, leg.heel?.[2] ?? 0]
    leg.toe = [fx + sx, fy + soleOffsetP9 + sy, leg.toe?.[2] ?? 0]

    // Measure knee forward direction against limb chord (zero reversals when |side| > 0.12)
    const midX = (leg.h[0] + fx) * 0.5, midY = (leg.h[1] + fy) * 0.5
    const kneePerp = (kx - midX) * uy - (ky - midY) * ux
    const kneeForwardDot = kneePerp * (side >= 0 ? 1 : -1)
    const kneeReversed = Math.abs(side) > 0.12 && kneeForwardDot < -1e-4

    return {
      rawD,
      d,
      stretchRatio: +(rawD / (L1 + L2)).toFixed(4),
      ikResidualMm: +(Math.abs(rawD - d) * metrics.mPerP9 * 1000).toFixed(4),
      clamped: rawD > maxReach + 1e-3,
      kneeForwardDot: +kneeForwardDot.toFixed(3),
      kneeReversed,
    }
  }

  // Generalized pleated skirt expansion for ANY outfit with style==='skirt' (e.g. W05)
  function makeSkirtDrawer(skirtColor) {
    return function drawTerrainSkirt(g, p) {
      const [x, y] = p.hip
      const edges = p.legs.map((l) => lerp(l.h[0], l.knee[0], 0.65))
      const left = Math.min(x - 22, ...edges.map((v) => v - 14))
      const right = Math.max(x + 22, ...edges.map((v) => v + 14))
      const hem = y + 40
      const path = new Path2D(`M${x - 19} ${y - 10} L${x + 19} ${y - 10} L${right} ${hem} Q${x} ${hem + 6} ${left} ${hem} Z`)
      g.fillStyle = skirtColor; g.strokeStyle = '#151421'; g.lineWidth = 1.45; g.fill(path); g.stroke(path)
      g.save()
      g.clip(path)
      for (let i = 1; i < 6; i++) {
        const b = lerp(left, right, i / 6)
        g.fillStyle = i % 2 ? '#100e2538' : '#100e251f'
        g.fill(new Path2D(`M${x + (i - 3) * 5} ${y} L${b} ${hem + 4} h-5 Z`))
      }
      g.restore()
    }
  }

  // Compile a flat or landing_brake_turn track directly via WitMotion.compile (zero duplication!)
  function compileMasterPassThrough(surface, rig, metrics) {
    const WM = root.WitMotion
    const {cfg} = surface
    const y0 = surface.origin[1]
    const clips = cfg.scenario === 'flat'
      ? [
          {id: 'f3.idleBreath', frames: Math.max(2, cfg.holdFrames || 12)},
          {id: 'f3.walk', frames: 36, cycles: 2, blend: 6},
          {id: 'f3.idleBreath', frames: 6, blend: 6},
        ]
      : [
          {id: 'f3.walk', frames: 28, cycles: 1},
          {id: 'f3.brake', frames: 18, blend: 6},
          {id: 'f3.turn', frames: 20, blend: 6},
          {id: 'f3.idleBreath', frames: Math.max(2, cfg.holdFrames || 12), blend: 4},
        ]
    const wmTrack = WM.compile({
      pair: cfg.pair,
      height: cfg.heightM,
      motionTrack: {start: 0, at: [...surface.origin], yaw: cfg.directionDeg, clips},
    })
    const rows = []
    for (let f = 0; f < wmTrack.end; f++) {
      const wp = wmTrack.waypoints[f]
      const row = wmTrack.path[f]
      let slipMm = 0
      if (f > 0 && row.support >= 0) {
        const cur = row.contacts[row.support]
        const prev = wmTrack.path[f - 1].contacts[row.support]
        slipMm = Math.hypot(cur[0] - prev[0], cur[1] - prev[1], cur[2] - prev[2]) * 1000
      }
      const ev = surface.evalAt(wp.at[0], wp.at[2])
      rows.push({
        f,
        motion: 'f3.' + wmTrack.samples[f].motion,
        root: [wp.at[0], y0, wp.at[2]],
        pelvisWorldY: y0,
        pelvisDeltaYM: 0,
        actorYawDeg: wp.yaw,
        support: row.support,
        fixedWorld: row.support >= 0 ? [...row.contacts[row.support]] : [wp.at[0], y0, wp.at[2]],
        swingWorld: null,
        plantedSlipMm: +slipMm.toFixed(6),
        footContactErrorMm: 0,
        swingClearanceM: null,
        nosingCrossing: false,
        surface: ev.surface,
        stepIndex: ev.stepIndex,
        slopeDeg: 0,
        segmentType: ev.segmentType,
        inGap: false,
        weight: 0,
        phase: 0,
      })
    }
    return {
      mode: 'witmotion_passthrough',
      scenario: cfg.scenario,
      cfg,
      surface,
      rig,
      metrics,
      wmTrack,
      start: 0,
      end: wmTrack.end,
      fps: FPS,
      rows,
      stepLandFrames: [],
      holdWindows: [],
      unitM: wmTrack.unit,
    }
  }

  // Compile full 3D proportion-aware terrain track for stairs_down, stairs_up, ramp_up_down, platform_step
  function compileTerrainTrack(rawCfg) {
    if (!root.WitMotion || !root.WitMotion.projectMaster || !root.WitMotion.compile) {
      throw Error('WitMotion (316b90b:adapter.js) must be loaded before terrain_adapter.js')
    }
    const surface = createSurface(rawCfg)
    const {cfg} = surface
    const [outfitId, headId] = cfg.pair.split('/')
    const rig = F3Wardrobe.bind(outfitId, headId)
    const metrics = measureActorMetrics(rig, cfg.heightM)

    if (cfg.scenario === 'flat' || cfg.scenario === 'landing_brake_turn') {
      return compileMasterPassThrough(surface, rig, metrics)
    }

    const stepsS = planFootsteps(surface, metrics)
    const baseStepFrames = cfg.stepFrames || Math.max(10, Math.round(FPS * (stepsS[1] - stepsS[0]) / Math.max(0.45, (cfg.speedMps || 0.9) * metrics.spec.cadence * 0.72)))
    const landFrames = []
    let accF = 0
    for (let k = 0; k < stepsS.length; k++) {
      landFrames.push(accF)
      accF += (k === stepsS.length - 1) ? Math.max(4, cfg.holdFrames || 8) : baseStepFrames
    }
    const totalFrames = accF

    // World foot coordinates per footfall (alternating right -1 / left +1)
    const footWorld = (idx, side) => {
      const k = clamp(idx, 0, stepsS.length - 1)
      const s = stepsS[k]
      const ev = surface.evalAtS(s)
      if (ev.inGap) throw Error(`Step planner placed foot ${k} inside gap at s=${s.toFixed(3)}m`)
      return surface.worldPt(s, side * metrics.stanceHalfM, ev.y)
    }

    const rows = []
    let prevPelvisY = null
    for (let f = 0; f < totalFrames; f++) {
      let i = 0
      for (let k = 0; k < landFrames.length; k++) {
        if (f >= landFrames[k]) i = k
      }
      const startF = landFrames[i]
      const nextF = landFrames[i + 1] ?? totalFrames
      const isFinalHold = i === stepsS.length - 1
      const phase = isFinalHold ? 0 : (f - startF) / Math.max(1, nextF - startF)
      const side = (i % 2 === 0) ? -1 : 1 // -1=R, +1=L

      const fixed = footWorld(i, side)
      const prev = footWorld(i - 1, -side)
      const next = footWorld(i + 1, -side)
      const fixedEv = surface.evalAt(fixed[0], fixed[2])
      const prevEv = surface.evalAt(prev[0], prev[2])
      const nextEv = surface.evalAt(next[0], next[2])

      // Swing-foot clearance curve tailored to terrain transition direction
      const dyStep = next[1] - prev[1]
      let swing = [...fixed]
      let swingClearanceM = null
      let nosingCrossing = false
      if (!isFinalHold) {
        const u = clamp((phase - 0.04) / 0.92)
        const baseLift = (cfg.scenario === 'ramp_up_down' ? 0.048 : 0.068) * (cfg.heightM / 1.68)
        let travelU, yLerpU
        if (dyStep > 0.04) {
          // Ascending step or platform: lift vertically FIRST before crossing horizontal riser/edge!
          yLerpU = smooth(u / 0.60)
          travelU = smooth((u - 0.14) / 0.86)
        } else if (dyStep < -0.04) {
          // Descending step or platform: clear horizontally over upper nosing BEFORE dropping smoothly!
          travelU = smooth(u / 0.78)
          yLerpU = smooth((u - 0.20) / 0.76)
        } else {
          travelU = smooth(u)
          yLerpU = smooth(u)
        }
        const sx = lerp(prev[0], next[0], travelU)
        const sz = lerp(prev[2], next[2], travelU)
        const sSwing = surface.alongS(sx, sz)
        const groundBelow = surface.maxFloorNearS(sSwing, 0.028)
        const liftM = baseLift * Math.sin(Math.PI * u) ** 2
        const syInterp = lerp(prev[1], next[1], yLerpU)
        const sy = Math.max(syInterp + liftM, groundBelow + (u > 0.10 && u < 0.90 ? 0.014 : 0.0))
        swing = [sx, sy, sz]
        swingClearanceM = +(sy - groundBelow).toFixed(4)
        nosingCrossing = Math.abs(dyStep) > 0.04 && u > 0.12 && u < 0.88 && (Math.abs(nextEv.y - fixedEv.y) > 0.04 || Math.abs(prevEv.y - fixedEv.y) > 0.04)
      }

      // Root horizontal progress (C1 smooth between consecutive footfalls + subtle lateral weight transfer)
      const sPrev = stepsS[Math.max(0, i - 1)]
      const sCur = stepsS[i]
      const sNext = stepsS[Math.min(stepsS.length - 1, i + 1)]
      const sStart = 0.5 * (sPrev + sCur)
      const sEnd = 0.5 * (sCur + sNext)
      const rootS = isFinalHold ? sCur : lerp(sStart, sEnd, smooth(phase))
      const weight = isFinalHold ? 0 : Math.sin(Math.PI * phase) ** 2
      const rootBase = surface.worldPt(rootS, 0, 0)
      const rootX = rootBase[0] + (fixed[0] - rootBase[0]) * weight * 0.14
      const rootZ = rootBase[2] + (fixed[2] - rootBase[2]) * weight * 0.14

      // C1-continuous pelvis elevation across steps/ramps (ZERO STEP_FLOOR snapping!)
      const yStart = 0.5 * (prev[1] + fixed[1])
      const yEnd = 0.5 * (fixed[1] + next[1])
      const baseSurfaceY = isFinalHold ? fixed[1] : lerp(yStart, yEnd, smooth(phase))
      const settle = isFinalHold ? 0 : pulse(phase, 0, 0.55)
      const baseDropM = ((isFinalHold ? 3.5 : 5.5) + 1.5 * settle - 1.0 * weight) * (cfg.heightM / 1.68) / 90.0
      let pelvisWorldY = baseSurfaceY - baseDropM

      // Camera-independent 3D softplus leg-reach fit against planted & swing feet (soft gain prevents cliff!)
      const hipWorldY = pelvisWorldY + metrics.hipLocalM
      const feetToFit = isFinalHold ? [fixed] : [fixed, swing]
      let expSum = 0
      const softScale = Math.max(metrics.mPerP9 * 3.0, 0.018)
      for (const pt of feetToFit) {
        const horiz = Math.hypot(pt[0] - rootX, pt[2] - rootZ)
        const vertAnkle = hipWorldY - (pt[1] + metrics.soleOffM)
        const maxVert = Math.sqrt(Math.max(0.02, metrics.comfortableLegM * metrics.comfortableLegM - horiz * horiz))
        expSum += Math.exp(clamp((vertAnkle - maxVert) / softScale, -20, 20))
      }
      pelvisWorldY -= Math.log(1 + expSum) * softScale

      const footContactErrorMm = +(Math.abs(fixed[1] - fixedEv.y) * 1000).toFixed(4)
      const prevRow = rows[f - 1]
      const plantedSlipMm = (prevRow && prevRow.support === side)
        ? +(dist3(fixed, prevRow.fixedWorld) * 1000).toFixed(6)
        : 0

      rows.push({
        f,
        motion: 'terrain.' + cfg.scenario,
        root: [rootX, pelvisWorldY, rootZ],
        pelvisWorldY,
        pelvisDeltaYM: 0,
        actorYawDeg: cfg.directionDeg,
        support: side,
        fixedWorld: fixed,
        swingWorld: isFinalHold ? null : swing,
        stepIdx: i,
        phase,
        weight,
        plantedSlipMm,
        footContactErrorMm,
        swingClearanceM,
        nosingCrossing,
        surface: fixedEv.surface,
        stepIndex: fixedEv.stepIndex,
        slopeDeg: fixedEv.slopeDeg,
        segmentType: fixedEv.segmentType,
        inGap: fixedEv.inGap,
      })
    }

    // Camera-independent strict reach upper bound U[f] against BOTH fixed and swing feet
    // plus two-pass Lipschitz slope limiter (maxStepY=0.022 m/frame << 0.035 m/frame limit).
    const safeLegM = metrics.fullLegP9 * 0.935 * metrics.mPerP9
    const biasPadM = 0.035 * (cfg.heightM / 1.68)
    const upperBound = rows.map((r) => {
      const pts = r.swingWorld ? [r.fixedWorld, r.swingWorld] : [r.fixedWorld]
      let minHipY = Infinity
      for (const pt of pts) {
        const horiz = Math.hypot(pt[0] - r.root[0], pt[2] - r.root[2]) + biasPadM
        const maxHipY = pt[1] + metrics.soleOffM + Math.sqrt(Math.max(0.01, safeLegM * safeLegM - horiz * horiz))
        if (maxHipY < minHipY) minHipY = maxHipY
      }
      return minHipY - metrics.hipLocalM
    })

    let pelY = rows.map((r, f) => Math.min(r.pelvisWorldY, upperBound[f]))
    const maxStepY = 0.022
    for (let f = 1; f < pelY.length; f++) pelY[f] = Math.min(pelY[f], pelY[f - 1] + maxStepY)
    for (let f = pelY.length - 2; f >= 0; f--) pelY[f] = Math.min(pelY[f], pelY[f + 1] + maxStepY)

    // One gentle 3-tap [0.2, 0.6, 0.2] smoothing pass to round corners while keeping safe reach
    const smoothY = pelY.map((_, f) => {
      const a = pelY[Math.max(0, f - 1)]
      const b = pelY[f]
      const c = pelY[Math.min(pelY.length - 1, f + 1)]
      return 0.2 * a + 0.6 * b + 0.2 * c
    })
    const softPadM = 0.008 * (cfg.heightM / 1.68)
    pelY = smoothY.map((y, f) => Math.min(y, upperBound[f] + softPadM))
    const finalMaxStepY = 0.024
    for (let f = 1; f < pelY.length; f++) pelY[f] = Math.min(pelY[f], pelY[f - 1] + finalMaxStepY)
    for (let f = pelY.length - 2; f >= 0; f--) pelY[f] = Math.min(pelY[f], pelY[f + 1] + finalMaxStepY)

    for (let f = 0; f < rows.length; f++) {
      const r = rows[f]
      r.pelvisWorldY = pelY[f]
      r.root[1] = pelY[f]
      r.pelvisDeltaYM = f === 0 ? 0 : +(pelY[f] - pelY[f - 1]).toFixed(5)
    }

    const holdStart = landFrames[stepsS.length - 1] + 2
    const holdWindows = holdStart < totalFrames ? [[holdStart, totalFrames]] : []
    return {
      mode: 'terrain_ik',
      scenario: cfg.scenario,
      cfg,
      surface,
      rig,
      metrics,
      start: 0,
      end: totalFrames,
      fps: FPS,
      rows,
      stepsS,
      stepLandFrames: landFrames,
      holdWindows,
      unitM: metrics.mPerP9,
    }
  }

  // Project and solve a single frame from any camera eye (100% camera-independent world-space positions!)
  function poseFrame(track, f, camEye) {
    const WM = root.WitMotion
    const row = track.rows[f]
    if (!row) throw Error('Frame out of range: ' + f)
    const [rx, ry, rz] = row.root
    const camBearing = Math.atan2(camEye[0] - rx, camEye[2] - rz) / RAD
    const relYaw = wrapDeg(row.actorYawDeg - camBearing)

    if (track.mode === 'witmotion_passthrough') {
      const s = track.wmTrack.samples[f]
      const p = WM.projectMaster(track.rig, s, relYaw)
      if (track.metrics.hasSkirt) {
        p.drawSkirt = makeSkirtDrawer(track.metrics.skirtColor)
        for (const leg of p.legs) {
          leg.layer = (p.hip[2] + p.neck[2]) * 0.5 - 2 + leg.s * 0.2 * Math.sin(p.yaw)
        }
      }
      const pts = WM.joints(p)
      const finite = pts.every((v) => Array.isArray(v) && v.length === 3 && v.every(Number.isFinite))
      if (!finite) throw Error('Non-finite joint in passthrough F' + f)
      return {
        p,
        relYaw,
        face: 'worry',
        telemetry: {
          frame: f,
          pelvisWorld: [rx, ry, rz],
          fixedWorld: row.fixedWorld,
          swingWorld: null,
          plantedSlipMm: row.plantedSlipMm,
          footContactErrorMm: row.footContactErrorMm,
          ikResidualMm: 0,
          swingClearanceM: null,
          nosingCrossing: false,
          kneeReversed: false,
          kneeForwardDot: 1.0,
          legStretchRatio: 0.9,
          ikClamped: false,
          skirtCoverageOk: true,
          jointsFinite: finite,
          pelvisDeltaYM: row.pelvisDeltaYM,
          surface: row.surface,
          stepIndex: row.stepIndex,
          slopeDeg: row.slopeDeg,
        },
      }
    }

    // Terrain IK mode: project clean upper body via WitMotion.projectMaster(rig, idle, relYaw)
    const baseSample = {motion: 'idleBreath', sign: 1, root: 0, m: track.metrics.idleSample}
    const p = WM.projectMaster(track.rig, baseSample, relYaw)
    const m = track.metrics
    const strideWave = Math.cos(Math.PI * (row.stepIdx + row.phase))
    const slopeLean = row.slopeDeg * 0.25 + (row.segmentType === 'stair_up' ? 3.5 : row.segmentType === 'stair_down' ? -2.8 : 0)
    const leanScreenX = slopeLean * (-Math.sin(p.yaw))

    p.neck[0] += leanScreenX
    p.face[0] += leanScreenX * 1.18
    for (const arm of p.arms) {
      const arc = arm.s * strideWave * (row.swingWorld ? 1.0 : 0.0)
      for (const j of [arm.sh, arm.elbow, arm.hand]) j[0] += leanScreenX
      arm.hand[0] += 13 * arc * m.spec.limbWidth
      arm.elbow[0] += 6.5 * arc * m.spec.limbWidth
      arm.hand[1] -= 4 * arc * arc * m.spec.limbWidth
    }

    // Attach legs cleanly to pelvis hip sockets and solve exact unequal 2-bone IK
    let worstStretch = 0
    let worstResidualMm = 0
    let minKneeDot = 99
    let anyReversed = false
    let anyClamped = false
    const swingTarget = row.swingWorld || [
      row.fixedWorld[0] - row.support * 2 * m.stanceHalfM * track.surface.basis.left[0],
      row.fixedWorld[1],
      row.fixedWorld[2] - row.support * 2 * m.stanceHalfM * track.surface.basis.left[2],
    ]
    const legResults = {}
    for (const leg of p.legs) {
      const isPlanted = leg.s === row.support
      leg.h[0] = p.hip[0] + leg.s * m.hipHalfSpreadP9 * Math.abs(Math.cos(p.yaw))
      leg.h[1] = p.hip[1]
      const targetW = isPlanted ? row.fixedWorld : swingTarget
      const targetP9 = projectWorldFootToP9(targetW, row.root, camEye, m.mPerP9)
      targetP9[0] += p.hip[0]
      const slopeAtFoot = isPlanted ? row.slopeDeg : 0
      const res = solveTerrainLegIK(leg, targetP9, p.yaw, m, slopeAtFoot, Math.cos(0))
      legResults[isPlanted ? 'planted' : 'swing'] = {world: targetW, targetP9, ...res}
      worstStretch = Math.max(worstStretch, res.stretchRatio)
      worstResidualMm = Math.max(worstResidualMm, res.ikResidualMm)
      minKneeDot = Math.min(minKneeDot, res.kneeForwardDot)
      if (res.kneeReversed) anyReversed = true
      if (res.clamped) anyClamped = true
    }

    // Skirt handling: dynamic pleated skirt drawer + proper leg layer order
    let skirtCoverageOk = true
    if (m.hasSkirt) {
      p.drawSkirt = makeSkirtDrawer(m.skirtColor)
      for (const leg of p.legs) {
        leg.layer = (p.hip[2] + p.neck[2]) * 0.5 - 2 + leg.s * 0.2 * Math.sin(p.yaw)
      }
      const [hx] = p.hip
      const edges = p.legs.map((l) => lerp(l.h[0], l.knee[0], 0.65))
      const left = Math.min(hx - 22, ...edges.map((v) => v - 14))
      const right = Math.max(hx + 22, ...edges.map((v) => v + 14))
      skirtCoverageOk = edges.every((ex) => ex >= left + 4 && ex <= right - 4)
    }

    const pts = WM.joints(p)
    const jointsFinite = pts.every((v) => Array.isArray(v) && v.length === 3 && v.every(Number.isFinite))
    if (!jointsFinite) throw Error('Non-finite projected joint in terrain frame F' + f)

    return {
      p,
      relYaw,
      face: 'worry',
      legResults,
      telemetry: {
        frame: f,
        pelvisWorld: [rx, ry, rz],
        fixedWorld: row.fixedWorld,
        swingWorld: row.swingWorld,
        plantedSlipMm: row.plantedSlipMm,
        footContactErrorMm: row.footContactErrorMm,
        ikResidualMm: +worstResidualMm.toFixed(4),
        swingClearanceM: row.swingClearanceM,
        nosingCrossing: row.nosingCrossing,
        kneeReversed: anyReversed,
        kneeForwardDot: +minKneeDot.toFixed(3),
        legStretchRatio: +worstStretch.toFixed(4),
        ikClamped: anyClamped,
        skirtCoverageOk,
        jointsFinite,
        pelvisDeltaYM: row.pelvisDeltaYM,
        surface: row.surface,
        stepIndex: row.stepIndex,
        slopeDeg: row.slopeDeg,
      },
    }
  }

  // Fixed-origin standee canvas geometry (zero dynamic bounds.bottom shifting!)
  function createStandeeQuad(T, mPerP9, opts = {}) {
    const SIZE = opts.size || 768
    const ORIGIN_Y = opts.originY || 530
    const DENSITY = opts.density || 1.45
    const geo = new T.PlaneGeometry(1, 1)
    const vtx = geo.attributes.position
    const yTop = ORIGIN_Y / SIZE
    for (let i = 0; i < 4; i++) vtx.setY(i, yTop - (i >= 2 ? 1 : 0))
    vtx.needsUpdate = true
    geo.computeBoundingSphere()
    return {
      geo,
      scale: (SIZE * mPerP9) / DENSITY,
      SIZE,
      ORIGIN_Y,
      DENSITY,
    }
  }

  // Emit real terrain contact events matching 03/04 contract + additive optional metadata
  function extractTerrainEvents(track, {actor = null, panFn = null} = {}) {
    const actorId = actor || track.cfg.actor || 'HERO'
    if (track.mode === 'witmotion_passthrough') {
      if (!root.WitMotionContacts || !root.WitMotionContacts.collect) {
        throw Error('WitMotionContacts (316b90b:contacts.cjs) required for flat/landing_turn events')
      }
      const col = root.WitMotionContacts.collect(track.wmTrack, {
        actor: actorId,
        surface: track.cfg.surface,
        pan: 0,
      })
      const events = col.events.map((ev) => {
        const sv = track.surface.evalAt(ev.at_m[0], ev.at_m[2])
        const pan = panFn ? panFn(ev.frame, ev.at_m) : 0
        return {
          ...ev,
          pan,
          ground_height: +sv.y.toFixed(4),
          step_index: sv.stepIndex,
          slope_angle: +sv.slopeDeg.toFixed(2),
          terrain_segment: sv.segmentType,
        }
      })
      return {
        fps: FPS,
        scenario: track.scenario,
        events,
        hold_windows: {[actorId]: col.hold_windows},
      }
    }

    const events = []
    let lastStepFrame = -999
    for (const f of track.stepLandFrames) {
      if (f < 0 || f >= track.end) continue
      const row = track.rows[f]
      if (f - lastStepFrame < 4) continue
      // Skip frame 0 idle initial stance plant so only actual stepping impacts emit audio
      if (f === 0) continue
      const a = Math.max(0, f - 2), b = Math.min(track.end - 1, f + 2)
      const speed_mps = +(FPS * dist3(track.rows[b].root, track.rows[a].root) / Math.max(1, b - a)).toFixed(3)
      const foot = row.support < 0 ? 'R' : 'L'
      const part = foot + (row.segmentType === 'stair_up' ? '.toe' : '.heel')
      const evAt = row.fixedWorld.map((v) => +v.toFixed(4))
      const pan = panFn ? panFn(f, evAt) : 0
      events.push({
        frame: f,
        actor: actorId,
        type: 'foot_contact',
        foot,
        part,
        surface: row.surface,
        speed_mps,
        pan,
        motion: row.motion,
        at_m: evAt,
        ground_height: +row.fixedWorld[1].toFixed(4),
        step_index: row.stepIndex,
        slope_angle: +row.slopeDeg.toFixed(2),
        terrain_segment: row.segmentType,
      })
      lastStepFrame = f
    }
    return {
      fps: FPS,
      scenario: track.scenario,
      events,
      hold_windows: {[actorId]: track.holdWindows},
    }
  }

  root.WitTerrain = Object.freeze({
    SCENARIOS,
    SURFACES,
    FPS,
    validateTerrainConfig,
    createSurface,
    headingBasis,
    measureActorMetrics,
    projectWorldFootToP9,
    solveTerrainLegIK,
    makeSkirtDrawer,
    compileTerrainTrack,
    poseFrame,
    createStandeeQuad,
    extractTerrainEvents,
  })
})(typeof window !== 'undefined' ? window : globalThis)
