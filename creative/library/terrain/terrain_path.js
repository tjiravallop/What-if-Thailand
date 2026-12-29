// WIT Terrain Motion Phase 2 — Universal Continuous Multi-Segment Terrain Path Engine (UMD).
// Chains arbitrary parametric segments (flat, stairs, ramp, landing w/ 90°/180° turns & brake, step_gap)
// into a single C0-continuous 3D world trajectory with:
//   - Zero hardcoded EP frames or actor constants (reuses WitTerrain + WitMotion 316b90b)
//   - Support-foot lock (0.0000mm slip) & seam-aware swing clearance across segment boundaries
//   - Shortest-angle smooth yaw interpolation through 90° L-turns and 180° switchback U-turns
//   - Camera-independent two-pass Lipschitz pelvis reach envelope (<= 0.024 m/f)
//   - Real contact event extraction (foot_contact, brake_stop, turn_pivot + additive terrain metadata)
//
// Dependencies (loaded before this file): F3Rig, F3Wardrobe, P9, WitMotion (316b90b), WitTerrain (Phase 1).
(function (root) {
  'use strict'
  const FPS = 24
  const RAD = Math.PI / 180
  const SEG_TYPES = Object.freeze(['flat', 'stairs', 'ramp', 'landing', 'step_gap'])
  const SURFACES = Object.freeze(['landing_tile', 'concrete_stairs', 'street_asphalt', 'train_floor', 'wet_tile'])
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x))
  const lerp = (a, b, t) => a + (b - a) * t
  const smooth = (t) => { const u = clamp(t); return u * u * (3 - 2 * u) }
  const wrapDeg = (d) => (((d + 180) % 360) + 360) % 360 - 180
  const dist3 = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2])
  const pulse = (t, a, b) => Math.sin(Math.PI * clamp((t - a) / Math.max(1e-6, b - a))) ** 2

  function validatePathConfig(cfg) {
    if (!cfg || typeof cfg !== 'object') throw Error('Path config must be an object')
    if (!cfg.id || typeof cfg.id !== 'string') throw Error('Path config requires string id')
    if (!cfg.pair || typeof cfg.pair !== 'string' || !cfg.pair.includes('/')) {
      throw Error('Path config requires actor pair "OUTFIT/HEAD": ' + cfg.pair)
    }
    const fps = cfg.fps ?? FPS
    if (fps !== FPS) throw Error('Terrain path requires 24 fps, got ' + fps)
    if (!Number.isFinite(cfg.heightM) || cfg.heightM <= 0.4 || cfg.heightM > 2.5) {
      throw Error('Path config heightM out of range (0.4..2.5]: ' + cfg.heightM)
    }
    if (!Array.isArray(cfg.start) || cfg.start.length !== 3 || !cfg.start.every(Number.isFinite)) {
      throw Error('Path config requires finite start [x, y, z]')
    }
    if (!Number.isFinite(cfg.startYawDeg)) throw Error('Path config requires finite startYawDeg')
    const leadFoot = cfg.leadFoot || 'R'
    if (leadFoot !== 'R' && leadFoot !== 'L') throw Error('leadFoot must be "R" or "L": ' + leadFoot)
    if (!Array.isArray(cfg.segments) || cfg.segments.length === 0) {
      throw Error('Path config requires non-empty segments[]')
    }
    if (cfg.endTarget !== undefined) {
      if (!Array.isArray(cfg.endTarget) || cfg.endTarget.length !== 3 || !cfg.endTarget.every(Number.isFinite)) {
        throw Error('endTarget must be finite [x, y, z] if supplied')
      }
    }

    const segments = cfg.segments.map((seg, idx) => {
      if (!seg || typeof seg !== 'object') throw Error(`Segment[${idx}] must be an object`)
      if (!SEG_TYPES.includes(seg.type)) throw Error(`Segment[${idx}] unsupported type: ${seg.type}`)
      if (!SURFACES.includes(seg.surface)) throw Error(`Segment[${idx}] unsupported/missing surface: ${seg.surface}`)
      const out = {...seg, idx}
      if (seg.type === 'flat') {
        if (!Number.isFinite(seg.lengthM) || seg.lengthM <= 0) throw Error(`Segment[${idx}] flat requires lengthM > 0`)
        out.gait = seg.gait || 'walk'
        if (!['walk', 'run', 'decel'].includes(out.gait)) throw Error(`Segment[${idx}] invalid gait: ${out.gait}`)
      } else if (seg.type === 'stairs') {
        if (!['down', 'up'].includes(seg.direction)) throw Error(`Segment[${idx}] stairs requires direction "down"|"up"`)
        if (!Number.isInteger(seg.stepCount) || seg.stepCount < 1 || seg.stepCount > 64) throw Error(`Segment[${idx}] invalid stepCount`)
        if (!Number.isFinite(seg.stepHeightM) || seg.stepHeightM <= 0 || seg.stepHeightM > 0.35) throw Error(`Segment[${idx}] invalid stepHeightM`)
        if (!Number.isFinite(seg.stepDepthM) || seg.stepDepthM < 0.12 || seg.stepDepthM > 1.2) throw Error(`Segment[${idx}] invalid stepDepthM`)
        if (seg.gait === 'run') throw Error(`Segment[${idx}] full-speed stair running is disabled in Terrain Phase 2`)
      } else if (seg.type === 'ramp') {
        if (!Number.isFinite(seg.lengthM) || seg.lengthM < 0.5) throw Error(`Segment[${idx}] ramp requires lengthM >= 0.5`)
        if (!Number.isFinite(seg.slopeDeg) || seg.slopeDeg === 0 || Math.abs(seg.slopeDeg) > 35) throw Error(`Segment[${idx}] ramp requires non-zero slopeDeg in [-35, 35]`)
      } else if (seg.type === 'landing') {
        if (!Number.isFinite(seg.lengthM) || seg.lengthM < 0.3) throw Error(`Segment[${idx}] landing requires lengthM >= 0.3`)
        out.turnDeg = seg.turnDeg ?? 0
        if (![0, 90, -90, 180, -180].includes(out.turnDeg)) throw Error(`Segment[${idx}] landing turnDeg must be 0, ±90, or ±180`)
        out.laneOffsetM = seg.laneOffsetM ?? 0
        if (Math.abs(out.turnDeg) === 180 && (!Number.isFinite(out.laneOffsetM) || Math.abs(out.laneOffsetM) < 0.45)) {
          throw Error(`Segment[${idx}] 180° U-turn landing requires |laneOffsetM| >= 0.45 for parallel stair clearance`)
        }
        out.gait = seg.gait || 'walk'
        if (!['walk', 'decel', 'brake_stop'].includes(out.gait)) throw Error(`Segment[${idx}] invalid landing gait: ${out.gait}`)
      } else if (seg.type === 'step_gap') {
        if (!Number.isFinite(seg.gapM) || seg.gapM < 0 || seg.gapM > 0.35) throw Error(`Segment[${idx}] invalid gapM`)
        if (!Number.isFinite(seg.stepHeightM) || Math.abs(seg.stepHeightM) > 0.35) throw Error(`Segment[${idx}] invalid stepHeightM`)
        if (!Number.isFinite(seg.postLengthM) || seg.postLengthM < 0.4) throw Error(`Segment[${idx}] step_gap requires postLengthM >= 0.4`)
        out.preSurface = seg.preSurface || seg.surface
        if (!SURFACES.includes(out.preSurface)) throw Error(`Segment[${idx}] invalid preSurface: ${out.preSurface}`)
      }
      return out
    })

    return {
      ...cfg,
      actor: cfg.actor || 'HERO',
      fps: FPS,
      leadFoot,
      defaultSpeedMps: cfg.defaultSpeedMps ?? 1.0,
      segments,
    }
  }

  // Chain segments C0-exact in 3D world space (metres, +Y up)
  function buildSegments(rawCfg) {
    const WT = root.WitTerrain
    const cfg = validatePathConfig(rawCfg)
    let cur = [...cfg.start]
    let curYaw = cfg.startYawDeg
    const built = []

    for (const seg of cfg.segments) {
      const basis = WT.headingBasis(curYaw)
      const startPt = [...cur]
      const startYaw = curYaw
      const widthM = seg.widthM ?? 1.4
      const item = {...seg, startPt, startYaw, basis, widthM}

      if (seg.type === 'flat') {
        item.endPt = [cur[0] + seg.lengthM * basis.fwd[0], cur[1], cur[2] + seg.lengthM * basis.fwd[2]]
        item.endYaw = curYaw
      } else if (seg.type === 'stairs') {
        const sign = seg.direction === 'up' ? 1 : -1
        const runLen = seg.stepCount * seg.stepDepthM
        item.sign = sign
        item.runLen = runLen
        item.endPt = [cur[0] + runLen * basis.fwd[0], cur[1] + sign * seg.stepCount * seg.stepHeightM, cur[2] + runLen * basis.fwd[2]]
        item.endYaw = curYaw
      } else if (seg.type === 'ramp') {
        const rise = seg.lengthM * Math.tan(seg.slopeDeg * RAD)
        item.rise = rise
        item.tanA = Math.tan(seg.slopeDeg * RAD)
        item.endPt = [cur[0] + seg.lengthM * basis.fwd[0], cur[1] + rise, cur[2] + seg.lengthM * basis.fwd[2]]
        item.endYaw = curYaw
      } else if (seg.type === 'step_gap') {
        const tot = seg.gapM + seg.postLengthM
        item.totalLen = tot
        item.endPt = [cur[0] + tot * basis.fwd[0], cur[1] + seg.stepHeightM, cur[2] + tot * basis.fwd[2]]
        item.endYaw = curYaw
      } else if (seg.type === 'landing') {
        if (seg.turnDeg === 0) {
          item.endPt = [cur[0] + seg.lengthM * basis.fwd[0], cur[1], cur[2] + seg.lengthM * basis.fwd[2]]
          item.endYaw = curYaw
        } else if (Math.abs(seg.turnDeg) === 90) {
          const half = Math.max(seg.lengthM * 0.5, widthM * 0.5)
          item.cornerHalf = half
          const pivotPt = [cur[0] + half * basis.fwd[0], cur[1], cur[2] + half * basis.fwd[2]]
          const nextYaw = wrapDeg(curYaw + seg.turnDeg)
          const nextBasis = WT.headingBasis(nextYaw)
          item.pivotPt = pivotPt
          item.nextBasis = nextBasis
          item.endPt = [pivotPt[0] + half * nextBasis.fwd[0], cur[1], pivotPt[2] + half * nextBasis.fwd[2]]
          item.endYaw = nextYaw
        } else {
          // 180° switchback U-turn onto parallel flight displaced by signed `laneOffsetM` along entry `basis.left`
          const depth = seg.lengthM
          const nextYaw = wrapDeg(curYaw + seg.turnDeg)
          const nextBasis = WT.headingBasis(nextYaw)
          item.depth = depth
          item.nextBasis = nextBasis
          item.endPt = [
            cur[0] + seg.laneOffsetM * basis.left[0],
            cur[1],
            cur[2] + seg.laneOffsetM * basis.left[2],
          ]
          item.endYaw = nextYaw
        }
      }
      built.push(item)
      cur = [...item.endPt]
      curYaw = item.endYaw
    }

    function evalInSegment(seg, wx, wz) {
      const dx = wx - seg.startPt[0], dz = wz - seg.startPt[2]
      const s = dx * seg.basis.fwd[0] + dz * seg.basis.fwd[2]
      const lat = dx * seg.basis.left[0] + dz * seg.basis.left[2]
      const hw = seg.widthM * 0.5 + 0.08
      if (seg.type === 'flat') {
        if (s < -0.04 || s > seg.lengthM + 0.04 || Math.abs(lat) > hw) return null
        return {y: seg.startPt[1], stepIndex: null, slopeDeg: 0, surface: seg.surface, segmentType: seg.gait === 'run' ? 'flat_run' : 'flat', inGap: false}
      }
      if (seg.type === 'landing') {
        let sMin = -0.04, sMax = seg.lengthM + 0.04, lMin = -hw, lMax = hw
        if (Math.abs(seg.turnDeg) === 90) {
          sMax = seg.cornerHalf * 2 + 0.04
          lMin = -seg.cornerHalf - 0.04; lMax = seg.cornerHalf + 0.04
        } else if (Math.abs(seg.turnDeg) === 180) {
          sMax = seg.depth + 0.04
          lMin = Math.min(-hw, seg.laneOffsetM - hw)
          lMax = Math.max(hw, seg.laneOffsetM + hw)
        }
        if (s < sMin || s > sMax || lat < lMin || lat > lMax) return null
        return {y: seg.startPt[1], stepIndex: null, slopeDeg: 0, surface: seg.surface, segmentType: 'landing', inGap: false}
      }
      if (seg.type === 'stairs') {
        if (s < -0.02 || s > seg.runLen + 0.02 || Math.abs(lat) > hw) return null
        const k = clamp(Math.floor(Math.max(0, s) / seg.stepDepthM) + 1, 1, seg.stepCount)
        return {
          y: seg.startPt[1] + seg.sign * k * seg.stepHeightM,
          stepIndex: k,
          slopeDeg: 0,
          surface: seg.surface,
          segmentType: seg.sign < 0 ? 'stair_down' : 'stair_up',
          inGap: false,
        }
      }
      if (seg.type === 'ramp') {
        if (s < -0.02 || s > seg.lengthM + 0.02 || Math.abs(lat) > hw) return null
        const cs = clamp(s, 0, seg.lengthM)
        return {
          y: seg.startPt[1] + cs * seg.tanA,
          stepIndex: null,
          slopeDeg: seg.slopeDeg,
          surface: seg.surface,
          segmentType: seg.slopeDeg > 0 ? 'ramp_up' : 'ramp_down',
          inGap: false,
        }
      }
      // step_gap
      if (s < -0.02 || s > seg.totalLen + 0.02 || Math.abs(lat) > hw) return null
      if (s < seg.gapM) {
        return {y: Math.min(seg.startPt[1], seg.endPt[1]), stepIndex: null, slopeDeg: 0, surface: seg.preSurface, segmentType: 'gap', inGap: true}
      }
      return {y: seg.endPt[1], stepIndex: 1, slopeDeg: 0, surface: seg.surface, segmentType: seg.surface === 'train_floor' ? 'train_floor' : 'step_landing', inGap: false}
    }

    function evalAt(wx, wz, hintIdx = -1) {
      if (hintIdx >= 0 && hintIdx < built.length) {
        const hit = evalInSegment(built[hintIdx], wx, wz)
        if (hit) return {...hit, segIdx: hintIdx}
        for (const nb of [hintIdx - 1, hintIdx + 1]) {
          if (nb >= 0 && nb < built.length) {
            const h2 = evalInSegment(built[nb], wx, wz)
            if (h2) return {...h2, segIdx: nb}
          }
        }
      }
      for (let i = 0; i < built.length; i++) {
        const hit = evalInSegment(built[i], wx, wz)
        if (hit) return {...hit, segIdx: i}
      }
      // Fallback: nearest segment elevation strictly for off-edge margin queries
      const idx = clamp(hintIdx, 0, built.length - 1)
      return {y: built[idx].endPt[1], stepIndex: null, slopeDeg: 0, surface: built[idx].surface, segmentType: built[idx].type, inGap: false, segIdx: idx}
    }

    function maxFloorNear(wx, wz, pad, hintIdx) {
      const offs = [[0, 0], [pad, 0], [-pad, 0], [0, pad], [0, -pad]]
      let m = -Infinity
      for (const [ox, oz] of offs) {
        const ev = evalAt(wx + ox, wz + oz, hintIdx)
        if (!ev.inGap && ev.y > m) m = ev.y
      }
      return Number.isFinite(m) ? m : evalAt(wx, wz, hintIdx).y
    }

    const endPos = built.at(-1).endPt
    if (cfg.endTarget && dist3(endPos, cfg.endTarget) > (cfg.endToleranceM ?? 0.35)) {
      throw Error(`Computed path end ${endPos.map((v) => v.toFixed(3))} exceeds endTarget ${cfg.endTarget} tolerance`)
    }

    return {cfg, segments: built, startPt: [...cfg.start], endPt: endPos, endYaw: curYaw, evalInSegment, evalAt, maxFloorNear}
  }

  // Plan continuous alternating footsteps across chained segments (never lands in gaps or on stair nosings!)
  function planPathFootsteps(built, metrics) {
    const WT = root.WitTerrain
    const {cfg, segments} = built
    const hRatio = cfg.heightM / 1.68
    const safeStrideMax = Math.min(0.68 * hRatio, metrics.maxLegM * 0.68)
    let nextSide = cfg.leadFoot === 'L' ? 1 : -1 // +1=L, -1=R
    const steps = []

    const pushStep = (center, yawDeg, opts) => {
      const side = nextSide
      nextSide = -nextSide
      const b = WT.headingBasis(yawDeg)
      const lat = side * metrics.stanceHalfM
      const world = [center[0] + lat * b.left[0], center[1], center[2] + lat * b.left[2]]
      steps.push({
        idx: steps.length,
        side,
        world,
        center: [...center],
        yawDeg,
        segIdx: opts.segIdx,
        surface: opts.surface,
        stepIndex: opts.stepIndex ?? null,
        slopeDeg: opts.slopeDeg ?? 0,
        segmentType: opts.segmentType,
        gait: opts.gait || 'walk',
        framesToNext: opts.framesToNext ?? 11,
        isBrake: !!opts.isBrake,
        isTurnPivot: !!opts.isTurnPivot,
      })
    }

    // Initial idle plant on segment 0 start
    const s0 = segments[0]
    pushStep(s0.startPt, s0.startYaw, {
      segIdx: 0,
      surface: s0.type === 'step_gap' ? s0.preSurface : s0.surface,
      segmentType: s0.type === 'flat' && s0.gait === 'run' ? 'flat_run' : s0.type,
      gait: s0.gait || 'walk',
      framesToNext: s0.type === 'flat' && s0.gait === 'run' ? 8 : 11,
    })

    for (let si = 0; si < segments.length; si++) {
      const seg = segments[si]
      const {basis, startPt, startYaw} = seg
      const segSpeed = seg.speedMps ?? (seg.gait === 'run' ? 2.40 : seg.type === 'stairs' ? 0.85 : cfg.defaultSpeedMps)

      if (seg.type === 'flat') {
        const isRun = seg.gait === 'run'
        const isDecel = seg.gait === 'decel'
        const targetStride = clamp(seg.strideLengthM ?? cfg.defaultStrideM ?? ((isRun ? 0.54 : 0.44) * metrics.strideScale), 0.28 * hRatio, safeStrideMax)
        const n = Math.max(2, Math.round(seg.lengthM / targetStride))
        for (let k = 1; k <= n; k++) {
          const s = (k / n) * seg.lengthM
          const pt = [startPt[0] + s * basis.fwd[0], startPt[1], startPt[2] + s * basis.fwd[2]]
          const fr = isRun
            ? Math.max(7, Math.round(FPS * (seg.lengthM / n) / Math.max(1.5, segSpeed)))
            : isDecel
              ? Math.round(lerp(8, 12, k / n))
              : Math.max(9, Math.round(FPS * (seg.lengthM / n) / Math.max(0.6, segSpeed)))
          pushStep(pt, startYaw, {
            segIdx: si,
            surface: seg.surface,
            segmentType: isRun ? 'flat_run' : (isDecel ? 'flat_decel' : 'flat'),
            gait: seg.gait,
            framesToNext: fr,
            isBrake: isDecel && k === n,
          })
        }
      } else if (seg.type === 'stairs') {
        const stepFr = Math.max(10, seg.stepFrames ?? Math.round(FPS * seg.stepDepthM / Math.max(0.45, segSpeed * 0.65)))
        for (let k = 0; k < seg.stepCount; k++) {
          const s = (k + 0.5) * seg.stepDepthM
          const y = startPt[1] + seg.sign * (k + 1) * seg.stepHeightM
          const pt = [startPt[0] + s * basis.fwd[0], y, startPt[2] + s * basis.fwd[2]]
          pushStep(pt, startYaw, {
            segIdx: si,
            surface: seg.surface,
            stepIndex: k + 1,
            segmentType: seg.sign < 0 ? 'stair_down' : 'stair_up',
            gait: 'walk',
            framesToNext: stepFr,
          })
        }
      } else if (seg.type === 'ramp') {
        const targetStride = clamp(seg.strideLengthM ?? cfg.defaultStrideM ?? (0.44 * metrics.strideScale), 0.28 * hRatio, safeStrideMax)
        const n = Math.max(2, Math.round(seg.lengthM / targetStride))
        const ds = seg.lengthM / n
        const fr = Math.max(10, Math.round(FPS * ds / Math.max(0.65, segSpeed)))
        for (let k = 1; k <= n; k++) {
          const s = k * ds
          const y = startPt[1] + s * seg.tanA
          const pt = [startPt[0] + s * basis.fwd[0], y, startPt[2] + s * basis.fwd[2]]
          pushStep(pt, startYaw, {
            segIdx: si,
            surface: seg.surface,
            slopeDeg: seg.slopeDeg,
            segmentType: seg.slopeDeg > 0 ? 'ramp_up' : 'ramp_down',
            gait: 'walk',
            framesToNext: fr,
          })
        }
      } else if (seg.type === 'step_gap') {
        const edgePad = clamp(0.10 + 0.045 * hRatio, 0.11, 0.18)
        const stepFr = Math.max(10, seg.stepFrames ?? 12)
        // Step just across gap onto new elevation
        const sLand = seg.gapM + edgePad
        pushStep([startPt[0] + sLand * basis.fwd[0], seg.endPt[1], startPt[2] + sLand * basis.fwd[2]], startYaw, {
          segIdx: si,
          surface: seg.surface,
          stepIndex: 1,
          segmentType: seg.surface === 'train_floor' ? 'train_floor' : 'step_landing',
          gait: 'walk',
          framesToNext: stepFr,
        })
        // Remaining walk across post-gap floor
        const remLen = Math.max(0.2, seg.postLengthM - edgePad)
        const nPost = Math.max(1, Math.round(remLen / clamp(0.40 * metrics.strideScale, 0.26 * hRatio, safeStrideMax)))
        for (let k = 1; k <= nPost; k++) {
          const s = sLand + (k / nPost) * remLen
          pushStep([startPt[0] + s * basis.fwd[0], seg.endPt[1], startPt[2] + s * basis.fwd[2]], startYaw, {
            segIdx: si,
            surface: seg.surface,
            stepIndex: 1,
            segmentType: seg.surface === 'train_floor' ? 'train_floor' : 'step_landing',
            gait: seg.stopAtEnd && k === nPost ? 'brake' : 'walk',
            framesToNext: k === nPost ? (seg.holdFrames ?? 12) : 11,
            isBrake: !!seg.stopAtEnd && k === nPost,
          })
        }
      } else if (seg.type === 'landing') {
        if (seg.turnDeg === 0) {
          const isDecel = seg.gait === 'decel'
          const isBrake = seg.gait === 'brake_stop'
          const n = Math.max(2, Math.round(seg.lengthM / clamp(0.38 * metrics.strideScale, 0.24 * hRatio, safeStrideMax)))
          for (let k = 1; k <= n; k++) {
            const s = (k / n) * seg.lengthM
            const pt = [startPt[0] + s * basis.fwd[0], startPt[1], startPt[2] + s * basis.fwd[2]]
            const fr = isDecel ? Math.round(lerp(8, 12, k / n)) : (isBrake && k === n ? (seg.holdFrames ?? 12) : 11)
            pushStep(pt, startYaw, {
              segIdx: si,
              surface: seg.surface,
              segmentType: 'landing',
              gait: (isDecel || isBrake) && k === n ? 'brake' : 'walk',
              framesToNext: fr,
              isBrake: (isBrake || isDecel) && k === n,
            })
          }
        } else if (Math.abs(seg.turnDeg) === 90) {
          // 90° L-turn across corner slab: smooth height-scaled entry -> center pivot (45°) -> exit -> threshold
          const piv = seg.pivotPt
          const midYaw = wrapDeg(startYaw + seg.turnDeg * 0.5)
          const half = seg.cornerHalf
          if (half > 0.34 * hRatio) {
            pushStep([startPt[0] + half * 0.45 * basis.fwd[0], startPt[1], startPt[2] + half * 0.45 * basis.fwd[2]], startYaw, {
              segIdx: si,
              surface: seg.surface,
              segmentType: 'landing',
              gait: 'walk',
              framesToNext: 11,
            })
          }
          pushStep(piv, midYaw, {
            segIdx: si,
            surface: seg.surface,
            segmentType: 'landing_turn90',
            gait: 'turn',
            framesToNext: 12,
            isTurnPivot: true,
          })
          if (half > 0.34 * hRatio) {
            pushStep([piv[0] + half * 0.52 * seg.nextBasis.fwd[0], startPt[1], piv[2] + half * 0.52 * seg.nextBasis.fwd[2]], seg.endYaw, {
              segIdx: si,
              surface: seg.surface,
              segmentType: 'landing',
              gait: 'walk',
              framesToNext: 11,
            })
          }
          pushStep(seg.endPt, seg.endYaw, {
            segIdx: si,
            surface: seg.surface,
            segmentType: 'landing',
            gait: 'walk',
            framesToNext: 12,
          })
        } else {
          // 180° Switchback U-turn: entry step -> height-scaled semicircle arc -> exit threshold
          const r = Math.abs(seg.laneOffsetM) * 0.5
          const latDir = Math.sign(seg.laneOffsetM)
          const centerS = Math.min(seg.depth * 0.22, 0.22)
          const cx = startPt[0] + centerS * basis.fwd[0] + (seg.laneOffsetM * 0.5) * basis.left[0]
          const cz = startPt[2] + centerS * basis.fwd[2] + (seg.laneOffsetM * 0.5) * basis.left[2]
          const arcLen = Math.PI * r
          const maxTurnStride = clamp(0.35 * metrics.strideScale, 0.24 * hRatio, safeStrideMax * 0.85)
          const stepsArc = Math.max(5, Math.ceil(arcLen / maxTurnStride))
          // Step cleanly onto landing before starting semicircle arc
          pushStep([startPt[0] + centerS * basis.fwd[0], startPt[1], startPt[2] + centerS * basis.fwd[2]], startYaw, {
            segIdx: si,
            surface: seg.surface,
            segmentType: 'landing',
            gait: 'walk',
            framesToNext: 11,
          })
          const pivotK = Math.ceil(stepsArc * 0.5)
          for (let k = 1; k <= stepsArc; k++) {
            const frac = k / stepsArc
            const ang = frac * Math.PI // 0 -> pi
            const ps = Math.sin(ang) * r
            const pl = -Math.cos(ang) * r * latDir
            const pt = [
              cx + ps * basis.fwd[0] + pl * basis.left[0],
              startPt[1],
              cz + ps * basis.fwd[2] + pl * basis.left[2],
            ]
            const ydeg = wrapDeg(startYaw + frac * seg.turnDeg)
            pushStep(pt, ydeg, {
              segIdx: si,
              surface: seg.surface,
              segmentType: 'landing_uturn180',
              gait: k === pivotK ? 'turn' : 'walk',
              framesToNext: 11,
              isTurnPivot: k === pivotK,
            })
          }
          // Step cleanly onto exit threshold of landing
          pushStep(seg.endPt, seg.endYaw, {
            segIdx: si,
            surface: seg.surface,
            segmentType: 'landing',
            gait: 'walk',
            framesToNext: 12,
          })
        }
      }
    }

    // Apply trailing hold on final step
    const lastSeg = segments.at(-1)
    const finalHold = Math.max(6, lastSeg.holdFrames ?? cfg.holdFrames ?? 10)
    steps.at(-1).framesToNext = finalHold

    // Recompute exact landing frame indices
    const landFrames = []
    let acc = 0
    for (let i = 0; i < steps.length; i++) {
      landFrames.push(acc)
      acc += Math.max(6, steps[i].framesToNext)
    }
    return {steps, landFrames, totalFrames: acc}
  }

  function compilePathTrack(rawCfg) {
    const WT = root.WitTerrain
    if (!WT || !root.WitMotion || !root.WitMotion.projectMaster) {
      throw Error('WitTerrain and WitMotion (316b90b) must be loaded before terrain_path.js')
    }
    const built = buildSegments(rawCfg)
    const {cfg} = built
    const [outfitId, headId] = cfg.pair.split('/')
    const rig = F3Wardrobe.bind(outfitId, headId)
    const metrics = WT.measureActorMetrics(rig, cfg.heightM)
    const {steps, landFrames, totalFrames} = planPathFootsteps(built, metrics)
    const hRatio = cfg.heightM / 1.68

    const rows = []
    const seamFrames = []
    for (let f = 0; f < totalFrames; f++) {
      let i = 0
      for (let k = 0; k < landFrames.length; k++) if (f >= landFrames[k]) i = k
      const cur = steps[i]
      const prev = steps[Math.max(0, i - 1)]
      const next = steps[Math.min(steps.length - 1, i + 1)]
      const startF = landFrames[i]
      const endF = landFrames[i + 1] ?? totalFrames
      const isFinalHold = i === steps.length - 1
      const phase = isFinalHold ? 0 : (f - startF) / Math.max(1, endF - startF)

      const fixed = cur.world
      const swingFrom = prev.world
      const swingTo = next.world
      const dyStep = swingTo[1] - swingFrom[1]
      let swing = [...fixed]
      let swingClearanceM = null
      let nosingCrossing = false

      if (!isFinalHold) {
        const u = clamp((phase - 0.04) / 0.92)
        const baseLift = (cur.gait === 'run' ? 0.072 : cur.segmentType.includes('ramp') ? 0.048 : 0.068) * hRatio
        let travelU, yLerpU
        if (dyStep > 0.04) {
          yLerpU = smooth(u / 0.58)
          travelU = smooth((u - 0.14) / 0.86)
        } else if (dyStep < -0.04) {
          travelU = smooth(u / 0.78)
          yLerpU = smooth((u - 0.20) / 0.76)
        } else {
          travelU = smooth(u)
          yLerpU = smooth(u)
        }
        const sx = lerp(swingFrom[0], swingTo[0], travelU)
        const sz = lerp(swingFrom[2], swingTo[2], travelU)
        const groundBelow = built.maxFloorNear(sx, sz, 0.032, cur.segIdx)
        const liftM = baseLift * Math.sin(Math.PI * u) ** 2
        const syInterp = lerp(swingFrom[1], swingTo[1], yLerpU)
        const sy = Math.max(syInterp + liftM, groundBelow + (u > 0.10 && u < 0.90 ? 0.015 : 0.0))
        swing = [sx, sy, sz]
        swingClearanceM = +(sy - groundBelow).toFixed(4)
        nosingCrossing = Math.abs(dyStep) > 0.04 && u > 0.12 && u < 0.88
      }

      // Smooth root XZ following step centers (C1 continuous through straight runs & turns)
      const cStart = [(prev.center[0] + cur.center[0]) * 0.5, (prev.center[2] + cur.center[2]) * 0.5]
      const cEnd = [(cur.center[0] + next.center[0]) * 0.5, (cur.center[2] + next.center[2]) * 0.5]
      const rootX = isFinalHold ? cur.center[0] : lerp(cStart[0], cEnd[0], smooth(phase))
      const rootZ = isFinalHold ? cur.center[2] : lerp(cStart[1], cEnd[1], smooth(phase))
      const weight = isFinalHold ? 0 : Math.sin(Math.PI * phase) ** 2
      const rx = rootX + (fixed[0] - rootX) * weight * 0.11
      const rz = rootZ + (fixed[2] - rootZ) * weight * 0.11

      // Shortest-angle smooth yaw interpolation through 90° and 180° turns
      const yA = cur.yawDeg
      const yB = isFinalHold ? cur.yawDeg : next.yawDeg
      const actorYawDeg = wrapDeg(yA + wrapDeg(yB - yA) * smooth(phase))

      // Initial continuous pelvis elevation + softplus reach fit
      const yStart = 0.5 * (swingFrom[1] + fixed[1])
      const yEnd = 0.5 * (fixed[1] + swingTo[1])
      const baseSurfaceY = isFinalHold ? fixed[1] : lerp(yStart, yEnd, smooth(phase))
      const settle = isFinalHold ? 0 : pulse(phase, 0, 0.55)
      const baseDropM = ((isFinalHold ? 3.5 : 5.5) + 1.5 * settle - 1.0 * weight) * hRatio / 90.0
      let pelvisWorldY = baseSurfaceY - baseDropM

      const hipWorldY = pelvisWorldY + metrics.hipLocalM
      const feetFit = isFinalHold ? [fixed] : [fixed, swing]
      const softScale = Math.max(metrics.mPerP9 * 3.0, 0.018)
      let expSum = 0
      for (const pt of feetFit) {
        const horiz = Math.hypot(pt[0] - rx, pt[2] - rz)
        const vertAnkle = hipWorldY - (pt[1] + metrics.soleOffM)
        const maxVert = Math.sqrt(Math.max(0.02, metrics.comfortableLegM * metrics.comfortableLegM - horiz * horiz))
        expSum += Math.exp(clamp((vertAnkle - maxVert) / softScale, -20, 20))
      }
      pelvisWorldY -= Math.log(1 + expSum) * softScale

      // Verify exact planted world height against segment evaluator
      const plantedEv = built.evalAt(fixed[0], fixed[2], cur.segIdx)
      const footContactErrorMm = +(Math.abs(fixed[1] - plantedEv.y) * 1000).toFixed(4)
      const prevRow = rows[f - 1]
      const plantedSlipMm = (prevRow && prevRow.support === cur.side && prevRow.stepIdx === i)
        ? +(dist3(fixed, prevRow.fixedWorld) * 1000).toFixed(6)
        : 0

      if (prevRow && prevRow.segIdx !== cur.segIdx) {
        seamFrames.push({frame: f, fromSeg: prevRow.segIdx, toSeg: cur.segIdx, fromType: prevRow.segmentType, toType: cur.segmentType})
      }

      rows.push({
        f,
        stepIdx: i,
        segIdx: cur.segIdx,
        phase,
        weight,
        gait: cur.gait,
        motion: 'path.' + cur.segmentType,
        root: [rx, pelvisWorldY, rz],
        pelvisWorldY,
        pelvisDeltaYM: 0,
        actorYawDeg,
        support: cur.side,
        fixedWorld: fixed,
        swingWorld: isFinalHold ? null : swing,
        plantedSlipMm,
        footContactErrorMm,
        swingClearanceM,
        nosingCrossing,
        surface: cur.surface,
        stepIndex: cur.stepIndex,
        slopeDeg: cur.slopeDeg,
        segmentType: cur.segmentType,
        inGap: plantedEv.inGap,
      })
    }

    // Camera-independent Two-Pass Lipschitz Reach Envelope (identical to proven Phase 1 guarantee)
    const safeLegM = metrics.fullLegP9 * 0.935 * metrics.mPerP9
    const biasPadM = 0.035 * hRatio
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

    const smoothY = pelY.map((_, f) => (
      0.2 * pelY[Math.max(0, f - 1)] +
      0.6 * pelY[f] +
      0.2 * pelY[Math.min(pelY.length - 1, f + 1)]
    ))
    const softPadM = 0.008 * hRatio
    pelY = smoothY.map((y, f) => Math.min(y, upperBound[f] + softPadM))
    const finalMaxStepY = 0.024
    for (let f = 1; f < pelY.length; f++) pelY[f] = Math.min(pelY[f], pelY[f - 1] + finalMaxStepY)
    for (let f = pelY.length - 2; f >= 0; f--) pelY[f] = Math.min(pelY[f], pelY[f + 1] + finalMaxStepY)

    for (let f = 0; f < rows.length; f++) {
      rows[f].pelvisWorldY = pelY[f]
      rows[f].root[1] = pelY[f]
      rows[f].pelvisDeltaYM = f === 0 ? 0 : +(pelY[f] - pelY[f - 1]).toFixed(5)
    }

    const holdStart = landFrames.at(-1) + 2
    const holdWindows = holdStart < totalFrames ? [[holdStart, totalFrames]] : []
    return {
      mode: 'terrain_path',
      id: cfg.id,
      cfg,
      built,
      rig,
      metrics,
      steps,
      landFrames,
      seamFrames,
      holdWindows,
      start: 0,
      end: totalFrames,
      fps: FPS,
      rows,
      unitM: metrics.mPerP9,
    }
  }

  function posePathFrame(track, f, camEye) {
    const WT = root.WitTerrain
    const WM = root.WitMotion
    const row = track.rows[f]
    if (!row) throw Error('Frame out of range: ' + f)
    const [rx, ry, rz] = row.root
    const camBearing = Math.atan2(camEye[0] - rx, camEye[2] - rz) / RAD
    const relYaw = wrapDeg(row.actorYawDeg - camBearing)

    const baseSample = {motion: 'idleBreath', sign: 1, root: 0, m: track.metrics.idleSample}
    const p = WM.projectMaster(track.rig, baseSample, relYaw)
    const m = track.metrics
    const strideWave = Math.cos(Math.PI * (row.stepIdx + row.phase))
    const isRun = row.gait === 'run'
    const isTurn = row.gait === 'turn'
    const leanBase = isRun ? 7.5 : row.slopeDeg * 0.25 + (row.segmentType === 'stair_up' ? 3.5 : row.segmentType === 'stair_down' ? -2.8 : row.gait === 'brake' ? -1.5 : 0)
    const leanScreenX = leanBase * (-Math.sin(p.yaw))

    p.neck[0] += leanScreenX
    p.face[0] += leanScreenX * 1.18
    const armAmp = isRun ? 22 : isTurn ? 6 : row.swingWorld ? 13 : 0
    for (const arm of p.arms) {
      const arc = arm.s * strideWave * (row.swingWorld ? 1.0 : 0.0)
      for (const j of [arm.sh, arm.elbow, arm.hand]) j[0] += leanScreenX
      arm.hand[0] += armAmp * arc * m.spec.limbWidth
      arm.elbow[0] += (armAmp * 0.5) * arc * m.spec.limbWidth
      arm.hand[1] -= (isRun ? 9 : 4) * arc * arc * m.spec.limbWidth
    }

    const swingTarget = row.swingWorld || [
      row.fixedWorld[0] - row.support * 2 * m.stanceHalfM * WT.headingBasis(row.actorYawDeg).left[0],
      row.fixedWorld[1],
      row.fixedWorld[2] - row.support * 2 * m.stanceHalfM * WT.headingBasis(row.actorYawDeg).left[2],
    ]

    let worstStretch = 0, worstResMm = 0, minKneeDot = 99, anyReversed = false, anyClamped = false
    for (const leg of p.legs) {
      const isPlanted = leg.s === row.support
      leg.h[0] = p.hip[0] + leg.s * m.hipHalfSpreadP9 * Math.abs(Math.cos(p.yaw))
      leg.h[1] = p.hip[1]
      const targetW = isPlanted ? row.fixedWorld : swingTarget
      const targetP9 = WT.projectWorldFootToP9(targetW, row.root, camEye, m.mPerP9)
      targetP9[0] += p.hip[0]
      const slopeAtFoot = isPlanted ? row.slopeDeg : 0
      const res = WT.solveTerrainLegIK(leg, targetP9, p.yaw, m, slopeAtFoot, 1)
      worstStretch = Math.max(worstStretch, res.stretchRatio)
      worstResMm = Math.max(worstResMm, res.ikResidualMm)
      minKneeDot = Math.min(minKneeDot, res.kneeForwardDot)
      if (res.kneeReversed) anyReversed = true
      if (res.clamped) anyClamped = true
    }

    let skirtCoverageOk = true
    if (m.hasSkirt) {
      p.drawSkirt = WT.makeSkirtDrawer(m.skirtColor)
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
    if (!jointsFinite) throw Error('Non-finite projected joint in path frame F' + f)

    return {
      p,
      relYaw,
      face: 'worry',
      telemetry: {
        frame: f,
        segIdx: row.segIdx,
        segmentType: row.segmentType,
        gait: row.gait,
        yawDeg: +row.actorYawDeg.toFixed(1),
        pelvisWorld: [rx, ry, rz],
        fixedWorld: row.fixedWorld,
        swingWorld: row.swingWorld,
        plantedSlipMm: row.plantedSlipMm,
        footContactErrorMm: row.footContactErrorMm,
        ikResidualMm: +worstResMm.toFixed(4),
        swingClearanceM: row.swingClearanceM,
        nosingCrossing: row.nosingCrossing,
        inGap: row.inGap,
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

  function extractPathEvents(track, {actor = null, panFn = null} = {}) {
    const actorId = actor || track.cfg.actor || 'HERO'
    const events = []
    let lastFrame = -999
    for (let i = 1; i < track.steps.length; i++) {
      const st = track.steps[i]
      const f = track.landFrames[i]
      if (f < 0 || f >= track.end || f - lastFrame < 4) continue
      const a = Math.max(0, f - 2), b = Math.min(track.end - 1, f + 2)
      const speed_mps = +(FPS * dist3(track.rows[b].root, track.rows[a].root) / Math.max(1, b - a)).toFixed(3)
      const foot = st.side < 0 ? 'R' : 'L'
      let type = 'foot_contact'
      let part = foot + (st.segmentType === 'stair_up' ? '.toe' : '.heel')
      if (st.isBrake) { type = 'brake_stop'; part = foot + '.heel' }
      else if (st.isTurnPivot) { type = 'turn_pivot'; part = foot + '.toe' }
      const at_m = st.world.map((v) => +v.toFixed(4))
      const pan = panFn ? panFn(f, at_m) : 0
      events.push({
        frame: f,
        actor: actorId,
        type,
        foot,
        part,
        surface: st.surface,
        speed_mps,
        pan,
        motion: 'path.' + st.segmentType,
        at_m,
        ground_height: +st.world[1].toFixed(4),
        step_index: st.stepIndex,
        slope_angle: +st.slopeDeg.toFixed(2),
        terrain_segment: st.segmentType,
        segment_idx: st.segIdx,
      })
      lastFrame = f
    }
    return {
      fps: FPS,
      pathId: track.id,
      events,
      hold_windows: {[actorId]: track.holdWindows},
    }
  }

  root.WitTerrainPath = Object.freeze({
    SEG_TYPES,
    SURFACES,
    FPS,
    validatePathConfig,
    buildSegments,
    compilePathTrack,
    posePathFrame,
    extractPathEvents,
  })
})(typeof window !== 'undefined' ? window : globalThis)
