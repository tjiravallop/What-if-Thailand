// Reusable HD-2D post-processing, 2d_insert cutaway, and Safe-Zone Thai subtitle compositor.
// Attaches window.OneScenePost. Deterministic, half-res DoF + Rack Focus + whip blur + rain bokeh.
(function (root) {
  function seeded(seed) {
    let s = (seed >>> 0) || 1
    return () => {
      s = (s * 1664525 + 1013904223) >>> 0
      return s / 4294967296
    }
  }

  function createPost(width, height) {
    const bw = Math.max(96, Math.round(width * 0.5))
    const bh = Math.max(170, Math.round(height * 0.5))

    const blurCv = document.createElement('canvas')
    blurCv.width = bw; blurCv.height = bh
    const blurCtx = blurCv.getContext('2d')

    const dofMaskCv = document.createElement('canvas')
    dofMaskCv.width = bw; dofMaskCv.height = bh
    const dofMaskCtx = dofMaskCv.getContext('2d')

    const tmpCv = document.createElement('canvas')
    tmpCv.width = width; tmpCv.height = height
    const tmpCtx = tmpCv.getContext('2d')

    const rng = seeded(909)
    const bokehDrops = Array.from({length: 14}, () => ({
      x: rng(), y: rng(), r: 0.018 + rng() * 0.032, sp: 0.008 + rng() * 0.012,
    }))

    function applyWhipBlur(ctx, output, panVel, vx, vy, {threshold = 0.045, maxStreak = 22} = {}) {
      if (panVel <= threshold) return
      tmpCtx.clearRect(0, 0, width, height)
      tmpCtx.drawImage(output, 0, 0)
      const streak = Math.min(maxStreak, panVel * width * 0.30)
      const dx = -(vx / panVel) * streak
      const dy = (vy / panVel) * streak
      const taps = [-0.6, -0.35, -0.15, 0.15, 0.35, 0.6]
      ctx.save()
      taps.forEach((m, i) => {
        ctx.globalAlpha = (i === 2 || i === 3) ? 0.22 : (i === 1 || i === 4 ? 0.15 : 0.09)
        ctx.drawImage(tmpCv, dx * m, dy * m)
      })
      ctx.restore()
    }

    function applyShallowDoF(ctx, output, {
      amount = 0.28, blurPx = 2.8, focalX = 0.5, focalY = 0.5, innerR = 0.24, outerR = 0.56,
    } = {}) {
      if (amount <= 0.01) return
      blurCtx.save()
      blurCtx.clearRect(0, 0, bw, bh)
      blurCtx.filter = `blur(${blurPx.toFixed(1)}px)`
      blurCtx.drawImage(output, 0, 0, bw, bh)
      blurCtx.restore()

      dofMaskCtx.clearRect(0, 0, bw, bh)
      dofMaskCtx.drawImage(blurCv, 0, 0)
      dofMaskCtx.save()
      dofMaskCtx.globalCompositeOperation = 'destination-in'
      const mg = dofMaskCtx.createRadialGradient(
        bw * focalX, bh * focalY, bw * innerR,
        bw * focalX, bh * focalY, bh * outerR
      )
      mg.addColorStop(0, 'rgba(0,0,0,0)')
      mg.addColorStop(0.55, `rgba(0,0,0,${(amount * 0.45).toFixed(3)})`)
      mg.addColorStop(1, `rgba(0,0,0,${amount.toFixed(3)})`)
      dofMaskCtx.fillStyle = mg
      dofMaskCtx.fillRect(0, 0, bw, bh)
      dofMaskCtx.restore()
      ctx.drawImage(dofMaskCv, 0, 0, width, height)
    }

    function applyLensRaindrops(ctx, f, intensity) {
      if (intensity <= 0.02) return
      ctx.save()
      for (const d of bokehDrops) {
        const y = ((d.y + f * d.sp) % 1.1) - 0.05
        const x = d.x * width, yy = y * height, rr = d.r * width
        const gr = ctx.createRadialGradient(x, yy, rr * 0.1, x, yy, rr)
        gr.addColorStop(0, `rgba(210, 236, 255, ${(0.08 * intensity).toFixed(3)})`)
        gr.addColorStop(0.7, `rgba(175, 220, 255, ${(0.03 * intensity).toFixed(3)})`)
        gr.addColorStop(1, 'rgba(175, 220, 255, 0)')
        ctx.fillStyle = gr
        ctx.beginPath(); ctx.arc(x, yy, rr, 0, Math.PI * 2); ctx.fill()
      }
      ctx.restore()
    }

    function applyGradeAndVignette(ctx, {
      tintRgba = null, flashRgba = null, bloom = null, vignetteAlpha = 0.28,
    } = {}) {
      if (tintRgba) { ctx.fillStyle = tintRgba; ctx.fillRect(0, 0, width, height) }
      if (bloom) {
        const rg = ctx.createRadialGradient(
          width * bloom.x, height * bloom.y, width * (bloom.r0 ?? 0.03),
          width * bloom.x, height * bloom.y, width * (bloom.r1 ?? 0.85)
        )
        rg.addColorStop(0, bloom.c0)
        rg.addColorStop(0.5, bloom.c1 || 'rgba(0,0,0,0)')
        rg.addColorStop(1, 'rgba(0,0,0,0)')
        ctx.fillStyle = rg; ctx.fillRect(0, 0, width, height)
      }
      if (flashRgba) { ctx.fillStyle = flashRgba; ctx.fillRect(0, 0, width, height) }
      if (vignetteAlpha > 0.01) {
        const vig = ctx.createRadialGradient(width * 0.5, height * 0.5, width * 0.28, width * 0.5, height * 0.5, height * 0.66)
        vig.addColorStop(0, 'rgba(0,0,0,0)')
        vig.addColorStop(1, `rgba(5, 10, 18, ${vignetteAlpha.toFixed(3)})`)
        ctx.fillStyle = vig; ctx.fillRect(0, 0, width, height)
      }
    }

    // Stylized F3 2D cutaway card (2d_insert) embedded inside unified 2.5D timeline!
    function draw2DInsert(ctx, spec, u, imgMap = {}, f = 0, fps = 24) {
      ctx.save()
      const cx = width * 0.5, cy = height * 0.46
      const tSec = f / Math.max(1, fps)
      const THAI_FONT = '"Noto Sans Thai", "Noto Looped Thai", "Loma", sans-serif'

      // Helper: draw real P9 character cleanly inside 2D/Picture-in-Phone viewport
      function drawP9InPhone(pair, x, footY, scaleH, {motion = 'idle', angle = 0, face = 'worry', zombie = false, phase = 0} = {}) {
        if (typeof P9 === 'undefined' || !P9.draw) return
        const sc = (scaleH / 265)
        ctx.save()
        ctx.fillStyle = 'rgba(6, 12, 20, 0.42)'
        ctx.beginPath()
        ctx.ellipse(x, footY, scaleH * 0.16, scaleH * 0.045, 0, 0, Math.PI * 2)
        ctx.fill()
        ctx.translate(x, footY)
        ctx.scale(sc, sc)
        ctx.lineJoin = ctx.lineCap = 'round'
        P9.draw(ctx, {pair, rig: 'p9', motion, angle, face: zombie ? 'infected' : face, phase, turn: 0, zombie}, tSec, (tSec % 1))
        ctx.restore()
      }

      // Helper: detailed F3 comic-inked Thai security walkie-talkie wrapped with diagonal pink tape/cloth!
      function drawPinkTapedWalkieTalkie(x, y, bodyH, rotRad = 0) {
        const bw = bodyH * 0.54
        const bh = bodyH
        const inkW = Math.max(1.8, bodyH * 0.042)
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(rotRad)
        ctx.lineJoin = 'round'; ctx.lineCap = 'round'

        // Tall tapered rubber whip antenna (top-right) + knurled collar
        ctx.fillStyle = '#141a21'; ctx.strokeStyle = '#0B1C29'; ctx.lineWidth = inkW
        ctx.beginPath()
        ctx.moveTo(bw * 0.16, -bh * 0.48)
        ctx.lineTo(bw * 0.21, -bh * 1.28)
        ctx.lineTo(bw * 0.31, -bh * 1.28)
        ctx.lineTo(bw * 0.36, -bh * 0.48)
        ctx.closePath(); ctx.fill(); ctx.stroke()
        ctx.fillStyle = '#475566'
        ctx.fillRect(bw * 0.13, -bh * 0.58, bw * 0.26, bh * 0.11)
        ctx.strokeRect(bw * 0.13, -bh * 0.58, bw * 0.26, bh * 0.11)

        // Two top rotary knobs (volume & channel)
        for (const [kx, kw, kh] of [[-bw * 0.34, bw * 0.20, bh * 0.12], [-bw * 0.08, bw * 0.18, bh * 0.10]]) {
          ctx.fillStyle = '#2c3642'
          ctx.beginPath(); ctx.roundRect(kx, -bh * 0.50 - kh, kw, kh + 2, 2); ctx.fill(); ctx.stroke()
        }

        // Side PTT (Push-To-Talk) rubber button on left edge
        ctx.fillStyle = '#d9483b'
        ctx.beginPath(); ctx.roundRect(-bw * 0.62, -bh * 0.30, bw * 0.14, bh * 0.24, 2); ctx.fill(); ctx.stroke()

        // Main rugged matte-charcoal walkie-talkie chassis (tapered shoulder + bevel highlight)
        ctx.fillStyle = '#222b35'
        ctx.beginPath()
        ctx.roundRect(-bw * 0.5, -bh * 0.5, bw, bh, bw * 0.14)
        ctx.fill(); ctx.stroke()
        ctx.fillStyle = '#334150'
        ctx.fillRect(-bw * 0.40, -bh * 0.44, bw * 0.12, bh * 0.86)

        // Upper perforated speaker grille slits + red TX LED
        ctx.strokeStyle = '#0B1C29'; ctx.lineWidth = Math.max(1.2, bodyH * 0.026)
        for (let i = 0; i < 4; i++) {
          const sy = -bh * 0.38 + i * bh * 0.055
          ctx.beginPath(); ctx.moveTo(-bw * 0.32, sy); ctx.lineTo(bw * 0.28, sy); ctx.stroke()
        }
        ctx.fillStyle = '#ff3b3b'
        ctx.beginPath(); ctx.arc(bw * 0.34, -bh * 0.38, Math.max(1.8, bw * 0.065), 0, Math.PI * 2); ctx.fill()

        // Green-lit mini LCD display ('CH04')
        ctx.fillStyle = '#8fd694'; ctx.strokeStyle = '#0B1C29'; ctx.lineWidth = Math.max(1.3, inkW * 0.75)
        ctx.fillRect(-bw * 0.36, -bh * 0.14, bw * 0.72, bh * 0.15)
        ctx.strokeRect(-bw * 0.36, -bh * 0.14, bw * 0.72, bh * 0.15)

        // MULTI-WRAP DIAGONAL PINK TAPE / CLOTH BAND (3 overlapping criss-cross wraps + loose tail flap!)
        ctx.strokeStyle = '#0B1C29'; ctx.lineWidth = Math.max(1.5, inkW * 0.82)
        // Loose fluttering pink cloth/tape tail sticking out right side
        ctx.fillStyle = '#d63384'
        ctx.beginPath()
        ctx.moveTo(bw * 0.48, bh * 0.10)
        ctx.lineTo(bw * 0.88, bh * 0.24)
        ctx.lineTo(bw * 0.78, bh * 0.40)
        ctx.lineTo(bw * 0.48, bh * 0.28)
        ctx.closePath(); ctx.fill(); ctx.stroke()

        // Wrap layer 1 (angled down-right)
        ctx.fillStyle = '#e84393'
        ctx.beginPath()
        ctx.moveTo(-bw * 0.54, bh * 0.03); ctx.lineTo(bw * 0.54, bh * 0.14)
        ctx.lineTo(bw * 0.54, bh * 0.31); ctx.lineTo(-bw * 0.54, bh * 0.20)
        ctx.closePath(); ctx.fill(); ctx.stroke()

        // Wrap layer 2 (angled up-right criss-cross)
        ctx.fillStyle = '#ff6bb5'
        ctx.beginPath()
        ctx.moveTo(-bw * 0.54, bh * 0.22); ctx.lineTo(bw * 0.54, bh * 0.08)
        ctx.lineTo(bw * 0.54, bh * 0.23); ctx.lineTo(-bw * 0.54, bh * 0.37)
        ctx.closePath(); ctx.fill(); ctx.stroke()

        // Wrap layer 3 (tight lower wrap + bright cloth highlight fold)
        ctx.fillStyle = '#ff85c2'
        ctx.beginPath()
        ctx.moveTo(-bw * 0.53, bh * 0.30); ctx.lineTo(bw * 0.53, bh * 0.35)
        ctx.lineTo(bw * 0.53, bh * 0.44); ctx.lineTo(-bw * 0.53, bh * 0.39)
        ctx.closePath(); ctx.fill(); ctx.stroke()

        // Subtle cloth fold crease lines
        ctx.strokeStyle = '#9c1b5b'; ctx.lineWidth = Math.max(1.0, inkW * 0.5)
        ctx.beginPath()
        ctx.moveTo(-bw * 0.38, bh * 0.24); ctx.lineTo(bw * 0.36, bh * 0.14)
        ctx.moveTo(-bw * 0.34, bh * 0.12); ctx.lineTo(bw * 0.32, bh * 0.24)
        ctx.stroke()
        ctx.restore()
      }

      if (spec.preset === 'custom_image' && spec.imageKey && imgMap[spec.imageKey]) {
        ctx.fillStyle = '#0c1420'; ctx.fillRect(0, 0, width, height)
        const img = imgMap[spec.imageKey]
        const sc = Math.max(width / img.width, height / img.height) * (1.0 + 0.04 * u)
        ctx.drawImage(img, cx - img.width * sc * 0.5, height * 0.5 - img.height * sc * 0.5, img.width * sc, img.height * sc)
        ctx.restore(); return
      }

      // ---- Live Animated Picture-in-Phone #1: 17:50 BTS Asok Platform Viral Clip (REAL P9 actors on T15!) ----
      if (spec.preset === 'phone_clip_1750') {
        ctx.fillStyle = '#0a0f18'; ctx.fillRect(0, 0, width, height)
        const px = width * 0.055, py = height * 0.115, pw = width * 0.89, ph = height * 0.54
        // Phone bezel
        ctx.fillStyle = '#19212c'; ctx.strokeStyle = '#5a6e82'; ctx.lineWidth = Math.max(2, width * 0.006)
        ctx.beginPath(); ctx.roundRect(px - 4, py - 4, pw + 8, ph + 8, width * 0.045); ctx.fill(); ctx.stroke()
        ctx.save()
        ctx.beginPath(); ctx.roundRect(px, py, pw, ph, width * 0.036); ctx.clip()

        // Handheld shaky camera transform inside phone screen (100% deterministic from f)
        const shakeX = Math.sin(tSec * 9.5) * width * 0.008 + Math.cos(tSec * 4.2) * width * 0.005
        const shakeY = Math.cos(tSec * 8.1) * height * 0.004
        const zoom = (spec.part === 2 ? 1.12 : 1.04) + 0.08 * u
        const vpX = px, vpY = py + ph * 0.10, vpW = pw, vpH = ph * 0.72
        ctx.save()
        ctx.beginPath(); ctx.rect(vpX, vpY, vpW, vpH); ctx.clip()
        ctx.translate(vpX + vpW * 0.5 + shakeX, vpY + vpH * 0.5 + shakeY)
        ctx.scale(zoom, zoom)
        const bg = imgMap[spec.bgKey || 't15_platform']
        if (bg) {
          const bsc = Math.max(vpW / bg.width, vpH / bg.height)
          ctx.drawImage(bg, -bg.width * bsc * 0.5, -bg.height * bsc * 0.5, bg.width * bsc, bg.height * bsc)
        } else {
          ctx.fillStyle = '#26384a'; ctx.fillRect(-vpW * 0.5, -vpH * 0.5, vpW, vpH)
        }

        // REAL P9 ACTORS animated inside T15 BTS Asok Platform (zero blood/gore, Hybrid F-2 canon!)
        const floorY = vpH * 0.36
        const drift = spec.part === 2 ? (0.45 + 0.55 * u) : (0.45 * u)
        // Guard Zombie (05/Z05) staggering out of open train door on the left!
        drawP9InPhone('05/Z05', -vpW * (0.28 - 0.14 * drift), floorY + vpH * 0.02, vpH * 0.52, {
          motion: 'stagger', angle: 90, zombie: true, phase: 0.2,
        })
        // G01 (26/26A Orange shirt) recoiling right + clutching left arm
        drawP9InPhone('26/26A', vpW * (0.04 + 0.06 * drift), floorY, vpH * 0.48, {
          motion: spec.part === 2 ? 'run' : 'walk', angle: 270, face: 'shock', phase: 0.1,
        })
        // G02 (W08/T08 Grey suit) backing away right (unbandaged right hand at 17:50!)
        drawP9InPhone('W08/T08', vpW * (0.19 + 0.07 * drift), floorY + vpH * 0.01, vpH * 0.48, {
          motion: spec.part === 2 ? 'run' : 'walk', angle: 270, face: 'fear', phase: 0.5,
        })
        // G03 (W16/T16 Factory worker) on right edge (F-2!) with visible YELLOW-TAPE badge lanyard
        const g3x = vpW * (0.34 + 0.04 * drift)
        drawP9InPhone('W16/T16', g3x, floorY + vpH * 0.02, vpH * 0.46, {
          motion: spec.part === 2 ? 'walk' : 'idle', angle: 270, face: 'strain', phase: 0.8,
        })
        // Crisp yellow-tape lanyard marker on G03 chest (canon F-2 visual anchor!)
        ctx.strokeStyle = '#ffe040'; ctx.lineWidth = Math.max(2, width * 0.005)
        ctx.beginPath(); ctx.moveTo(g3x, floorY - vpH * 0.30); ctx.lineTo(g3x, floorY - vpH * 0.21); ctx.stroke()
        ctx.fillStyle = '#ffea66'; ctx.strokeStyle = '#0B1C29'; ctx.lineWidth = 1.5
        ctx.fillRect(g3x - width * 0.012, floorY - vpH * 0.22, width * 0.024, width * 0.030)
        ctx.strokeRect(g3x - width * 0.012, floorY - vpH * 0.22, width * 0.024, width * 0.030)

        // Tumbling / dropped PINK-TAPED WALKIE-TALKIE on yellow safety strip + crisp F3 magnifying loupe!
        const dropT = Math.min(1, drift * 1.5)
        const radX = -vpW * 0.10 + vpW * 0.05 * dropT
        const radY = floorY - vpH * 0.22 * (1 - dropT * dropT) + vpH * 0.03
        drawPinkTapedWalkieTalkie(radX, radY, width * 0.105, -0.35 + 1.55 * dropT)
        const ringR = width * (0.078 + 0.010 * Math.sin(tSec * 12))
        ctx.strokeStyle = '#ffe052'; ctx.lineWidth = Math.max(2.5, width * 0.007)
        ctx.beginPath(); ctx.arc(radX, radY, ringR, 0, Math.PI * 2); ctx.stroke()
        ctx.restore() // end viewport clip

        // Phone top REC bar
        ctx.fillStyle = 'rgba(11, 17, 26, 0.94)'; ctx.fillRect(px, py, pw, ph * 0.105)
        if (Math.floor(tSec * 3) % 2 === 0) {
          ctx.fillStyle = '#ef3b3b'; ctx.beginPath(); ctx.arc(px + pw * 0.055, py + ph * 0.052, width * 0.013, 0, Math.PI * 2); ctx.fill()
        }
        const secTick = String(Math.min(59, Math.floor((spec.part === 2 ? 7 : 1) + u * 5))).padStart(2, '0')
        ctx.fillStyle = '#ffffff'; ctx.font = `bold ${Math.round(width * 0.032)}px ${THAI_FONT}`; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'
        ctx.fillText(`CLIP 17:50:${secTick} น. · ชานชาลาอโศก`, px + pw * 0.095, py + ph * 0.054)

        // Phone bottom live chat bar + moving red scrub bar
        const botY = py + ph * 0.82
        ctx.fillStyle = 'rgba(12, 18, 28, 0.96)'; ctx.fillRect(px, botY, pw, ph * 0.18)
        ctx.font = `bold ${Math.round(width * 0.029)}px ${THAI_FONT}`
        ctx.fillStyle = '#ffd966'
        ctx.fillText(spec.part === 2 ? '@asok_live: วิทยุผ้าพันสีชมพูหล่น! ทุกคนถอยด่วน!!' : '@bkk_commuter: เฮ้ย! อย่าขึ้นขบวนนี้!!', px + pw * 0.045, botY + ph * 0.048)
        ctx.fillStyle = '#c8d8e8'; ctx.font = `${Math.round(width * 0.026)}px ${THAI_FONT}`
        ctx.fillText('@sukhumvit_now: ประตูเปิดแล้วคนวิ่งกรูลงบันไดเลย', px + pw * 0.045, botY + ph * 0.10)
        ctx.fillStyle = '#38485a'; ctx.fillRect(px + pw * 0.045, botY + ph * 0.145, pw * 0.91, Math.max(3, height * 0.004))
        ctx.fillStyle = '#ef4444'; ctx.fillRect(px + pw * 0.045, botY + ph * 0.145, pw * 0.91 * (spec.part === 2 ? (0.5 + 0.45 * u) : (0.1 + 0.4 * u)), Math.max(3, height * 0.004))
        ctx.restore(); ctx.restore(); return
      }

      // ---- Live Animated Picture-in-Phone #2: 17:45 Earlier Train Cabin Clip (REAL P9 Guard on T17!) ----
      if (spec.preset === 'phone_clip_1745') {
        ctx.fillStyle = '#090b12'; ctx.fillRect(0, 0, width, height)
        const px = width * 0.055, py = height * 0.115, pw = width * 0.89, ph = height * 0.54
        ctx.fillStyle = '#22151b'; ctx.strokeStyle = '#e54545'; ctx.lineWidth = Math.max(2.5, width * 0.007)
        ctx.beginPath(); ctx.roundRect(px - 4, py - 4, pw + 8, ph + 8, width * 0.045); ctx.fill(); ctx.stroke()
        ctx.save()
        ctx.beginPath(); ctx.roundRect(px, py, pw, ph, width * 0.036); ctx.clip()

        const vpX = px, vpY = py + ph * 0.105, vpW = pw, vpH = ph * 0.62
        ctx.save()
        ctx.beginPath(); ctx.rect(vpX, vpY, vpW, vpH); ctx.clip()
        const shakeX = Math.sin(tSec * 7.2) * width * 0.009
        const shakeY = Math.cos(tSec * 6.4) * height * 0.005
        const zoom = (spec.part === 2 ? 1.18 : 1.04) + 0.08 * u
        ctx.translate(vpX + vpW * 0.5 + shakeX, vpY + vpH * 0.5 + shakeY)
        ctx.scale(zoom, zoom)
        const bg = imgMap[spec.bgKey || 't17_cabin']
        if (bg) {
          const bsc = Math.max(vpW / bg.width, vpH / bg.height)
          ctx.drawImage(bg, -bg.width * bsc * 0.5, -bg.height * bsc * 0.5, bg.width * bsc, bg.height * bsc)
        } else {
          ctx.fillStyle = '#1e2b38'; ctx.fillRect(-vpW * 0.5, -vpH * 0.5, vpW, vpH)
        }
        // REAL P9 Security Guard (05/05A) inside BTS train cabin calling for help!
        drawP9InPhone('05/05A', -vpW * 0.14, vpH * 0.44, vpH * 0.70, {
          motion: 'idle', angle: 0, face: 'fear', zombie: false, phase: 0.3,
        })
        // Small walkie-talkie at guard's chest/hand + callout leader line to crisp close-up magnifying loupe on right!
        const hx = -vpW * 0.04, hy = vpH * 0.04
        drawPinkTapedWalkieTalkie(hx, hy, width * 0.085, -0.18)

        const lx = vpW * 0.22, ly = -vpH * 0.02
        const lR = width * 0.155
        const pulse = 1.0 + 0.04 * Math.sin(tSec * 12)
        ctx.strokeStyle = '#ff4747'; ctx.lineWidth = Math.max(2, width * 0.006)
        ctx.setLineDash([6, 4])
        ctx.beginPath(); ctx.moveTo(hx + width * 0.03, hy); ctx.lineTo(lx - lR * 0.82, ly); ctx.stroke()
        ctx.setLineDash([])
        // Magnifying zoom circle backdrop + large unmistakable F3 pink-taped walkie-talkie!
        ctx.save()
        ctx.fillStyle = 'rgba(14, 20, 30, 0.92)'
        ctx.beginPath(); ctx.arc(lx, ly, lR * pulse, 0, Math.PI * 2); ctx.fill()
        ctx.clip()
        drawPinkTapedWalkieTalkie(lx - width * 0.012, ly + width * 0.045, width * 0.165, -0.14)
        ctx.restore()
        ctx.strokeStyle = '#ff3b3b'; ctx.lineWidth = Math.max(3, width * 0.009)
        ctx.beginPath(); ctx.arc(lx, ly, lR * pulse, 0, Math.PI * 2); ctx.stroke()
        ctx.restore() // end cabin clip

        // Top timestamp bar showing EARLIER 17:45 timestamp!
        ctx.fillStyle = 'rgba(16, 16, 24, 0.95)'; ctx.fillRect(px, py, pw, ph * 0.105)
        ctx.fillStyle = '#ffc85c'; ctx.font = `bold ${Math.round(width * 0.033)}px ${THAI_FONT}`; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'
        ctx.fillText('คลิปถ่ายก่อนหน้า · 17:45 น. (บนรถไฟฟ้า)', px + pw * 0.045, py + ph * 0.054)

        // Live animated audio PA waveform box at bottom of phone
        const wY = py + ph * 0.725, wH = ph * 0.275
        ctx.fillStyle = '#10141e'; ctx.fillRect(px, wY, pw, wH)
        ctx.strokeStyle = '#ef4444'; ctx.lineWidth = Math.max(1.5, width * 0.004)
        ctx.strokeRect(px + 2, wY + 2, pw - 4, wH - 4)
        ctx.textAlign = 'center'
        ctx.fillStyle = '#ffa6d4'; ctx.font = `bold ${Math.round(width * 0.031)}px ${THAI_FONT}`
        ctx.fillText(spec.part === 2 ? 'เสียงประกาศเบา ๆ ในคลิป…' : 'วิทยุพันเทปสีชมพูเครื่องเดิม!', cx, wY + wH * 0.20)
        // Deterministic bouncing waveform bars driven by f
        const bars = 18
        const bw = pw * 0.025, gap = pw * 0.044
        const bx0 = cx - (bars - 1) * gap * 0.5
        for (let i = 0; i < bars; i++) {
          const env = Math.sin(((i + 0.5) / bars) * Math.PI)
          const wave = 0.28 + 0.72 * Math.abs(Math.sin(tSec * (spec.part === 2 ? 11.5 : 5.0) + i * 0.75))
          const bh = Math.max(4, wH * 0.44 * env * wave)
          ctx.fillStyle = spec.part === 2 ? '#ff4747' : '#ff99cc'
          ctx.beginPath(); ctx.roundRect(bx0 + i * gap - bw * 0.5, wY + wH * 0.62 - bh * 0.5, bw, bh, 3); ctx.fill()
        }
        ctx.restore(); ctx.restore(); return
      }

      // ---- Animated Progressive 6-Station BTS Map (lights up 1 -> 6 with u!) ----
      if (spec.preset === 'bts_6stations_anim') {
        ctx.fillStyle = '#0b121c'; ctx.fillRect(0, 0, width, height)
        const stations = [
          ['1', 'E10', 'บางจาก'],
          ['2', 'E9',  'อ่อนนุช'],
          ['3', 'E8',  'พระโขนง'],
          ['4', 'E7',  'เอกมัย'],
          ['5', 'E6',  'ทองหล่อ'],
          ['6', 'E5',  'พร้อมพงษ์  << คุณลงที่นี่'],
          ['!', 'E4',  'อโศก (จุดเกิดคลิป)'],
        ]
        const litCount = spec.part === 2 ? 6 : Math.max(1, Math.min(6, Math.ceil(u * 6)))
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle'
        ctx.fillStyle = '#cfe0f0'; ctx.font = `bold ${Math.round(width * 0.040)}px ${THAI_FONT}`
        ctx.fillText('ก่อนถึงอโศก… เปิดประตูไปแล้ว', cx, height * 0.135)
        ctx.fillStyle = '#ff4b4b'; ctx.font = `900 ${Math.round(width * 0.095)}px ${THAI_FONT}`
        ctx.fillText(`${litCount} / 6 สถานี`, cx, height * 0.195)

        const lx = width * 0.21, y0 = height * 0.252, dy = height * 0.049
        ctx.strokeStyle = '#334356'; ctx.lineWidth = Math.max(4, width * 0.012)
        ctx.beginPath(); ctx.moveTo(lx, y0); ctx.lineTo(lx, y0 + dy * 6); ctx.stroke()
        ctx.strokeStyle = '#e83a3a'
        ctx.beginPath(); ctx.moveTo(lx, y0); ctx.lineTo(lx, y0 + dy * (litCount - 1)); ctx.stroke()

        stations.forEach(([num, code, label], idx) => {
          const sy = y0 + idx * dy
          const active = idx < litCount
          const isAsok = idx === 6
          const isPP = idx === 5
          ctx.fillStyle = isAsok ? '#ffce3e' : (active ? '#e83838' : '#243242')
          ctx.strokeStyle = active || isAsok ? '#ffffff' : '#56697d'
          ctx.lineWidth = Math.max(2, width * 0.005)
          ctx.beginPath(); ctx.arc(lx, sy, width * 0.028, 0, Math.PI * 2); ctx.fill(); ctx.stroke()
          ctx.fillStyle = isAsok ? '#0b121c' : '#ffffff'
          ctx.font = `bold ${Math.round(width * 0.029)}px ${THAI_FONT}`; ctx.textAlign = 'center'
          ctx.fillText(num, lx, sy + 1)

          ctx.fillStyle = (isPP && active) ? '#3a161e' : (active ? '#1d2d42' : '#131d2b')
          ctx.strokeStyle = (isPP && active) ? '#ffe052' : (active ? '#ff6464' : '#324357')
          ctx.lineWidth = Math.max(1.5, width * 0.004)
          ctx.beginPath(); ctx.roundRect(width * 0.27, sy - dy * 0.38, width * 0.66, dy * 0.76, 8); ctx.fill(); ctx.stroke()
          ctx.fillStyle = (isPP && active) ? '#ffe66d' : (active ? '#ffffff' : '#6c8096')
          ctx.font = `bold ${Math.round(width * 0.030)}px ${THAI_FONT}`; ctx.textAlign = 'left'
          ctx.fillText(`${code}  ${label}`, width * 0.30, sy + 1)
        })

        // Bottom Status Flip Stamp (clean gap below E4 and above subtitle zone!)
        if (spec.part === 2) {
          ctx.fillStyle = '#c82626'; ctx.strokeStyle = '#ffe052'; ctx.lineWidth = Math.max(2.5, width * 0.006)
          ctx.beginPath(); ctx.roundRect(width * 0.08, height * 0.592, width * 0.84, height * 0.056, 10); ctx.fill(); ctx.stroke()
          ctx.fillStyle = '#fff9d6'; ctx.textAlign = 'center'; ctx.font = `bold ${Math.round(width * 0.034)}px ${THAI_FONT}`
          ctx.fillText('ทางรอด #2: ลงพร้อมพงษ์  [พังแล้ว!]', cx, height * 0.621)
        }
        ctx.restore(); return
      }

      // ---- Survival Game Status Card (0.3s readable, inspired by 3.6M/1.5M refs) ----
      if (spec.preset === 'status_card') {
        const failed = spec.status === 'fail'
        ctx.fillStyle = failed ? '#180d12' : '#0c1a16'; ctx.fillRect(0, 0, width, height)
        const cardY = height * 0.24, cardH = height * 0.34
        ctx.fillStyle = failed ? '#2a1218' : '#122b23'
        ctx.strokeStyle = failed ? '#ff4c4c' : '#43d182'
        ctx.lineWidth = Math.max(3.5, width * 0.009)
        ctx.beginPath(); ctx.roundRect(width * 0.07, cardY, width * 0.86, cardH, 20); ctx.fill(); ctx.stroke()

        ctx.textAlign = 'center'; ctx.textBaseline = 'middle'
        ctx.fillStyle = failed ? '#ff9e9e' : '#96f2be'
        ctx.font = `bold ${Math.round(width * 0.038)}px ${THAI_FONT}`
        ctx.fillText(spec.kicker || 'สถานะทางรอด', cx, cardY + cardH * 0.20)

        ctx.fillStyle = '#ffffff'
        ctx.font = `900 ${Math.round(width * 0.062)}px ${THAI_FONT}`
        ctx.fillText(spec.headline || '', cx, cardY + cardH * 0.44)

        // Stamp pop-in scale driven by u
        const stScale = Math.min(1.0, 0.72 + u * 0.85)
        ctx.save()
        ctx.translate(cx, cardY + cardH * 0.76)
        ctx.rotate(failed ? -0.04 : 0.02)
        ctx.scale(stScale, stScale)
        ctx.fillStyle = failed ? '#d62828' : '#26a65b'
        ctx.strokeStyle = '#ffffff'; ctx.lineWidth = Math.max(2, width * 0.005)
        ctx.beginPath(); ctx.roundRect(-width * 0.36, -height * 0.038, width * 0.72, height * 0.076, 12); ctx.fill(); ctx.stroke()
        ctx.fillStyle = '#fff9d6'
        ctx.font = `900 ${Math.round(width * 0.042)}px ${THAI_FONT}`
        ctx.fillText(spec.stamp || (failed ? 'ไม่รอด!' : 'ปลอดภัย?'), 0, 2)
        ctx.restore()
        ctx.restore(); return
      }

      // Default preset: 'tea_splash_alert' (high-impact F3 anime cutaway of tipping Thai tea glass!)
      const bgGrad = ctx.createRadialGradient(cx, cy, width * 0.08, cx, cy, height * 0.68)
      bgGrad.addColorStop(0, '#ffecd0')
      bgGrad.addColorStop(0.45, '#d9483b')
      bgGrad.addColorStop(1, '#1a1220')
      ctx.fillStyle = bgGrad
      ctx.fillRect(0, 0, width, height)

      // Deterministic manga/F3 radial speedlines
      const lrng = seeded(1234)
      ctx.strokeStyle = 'rgba(11,28,41,0.72)'
      for (let i = 0; i < 42; i++) {
        const ang = (i / 42) * Math.PI * 2 + u * 0.14
        const r0 = width * (0.28 + lrng() * 0.18)
        const r1 = height * 0.78
        ctx.lineWidth = Math.max(1.5, width * (0.004 + lrng() * 0.011))
        ctx.beginPath()
        ctx.moveTo(cx + Math.cos(ang) * r0, cy + Math.sin(ang) * r0)
        ctx.lineTo(cx + Math.cos(ang) * r1, cy + Math.sin(ang) * r1)
        ctx.stroke()
      }

      // Tipping tall Thai iced tea glass with ink outline + splashing droplets
      ctx.save()
      ctx.translate(cx, cy + height * 0.04)
      ctx.rotate(-0.42 - 0.16 * u)
      const gw = width * 0.34, gh = height * 0.25
      ctx.fillStyle = 'rgba(218, 240, 250, 0.85)'
      ctx.strokeStyle = '#0B1C29'
      ctx.lineWidth = Math.max(4, width * 0.014)
      ctx.beginPath()
      ctx.moveTo(-gw * 0.5, -gh * 0.5)
      ctx.lineTo(gw * 0.5, -gh * 0.5)
      ctx.lineTo(gw * 0.38, gh * 0.5)
      ctx.lineTo(-gw * 0.38, gh * 0.5)
      ctx.closePath(); ctx.fill(); ctx.stroke()
      // Amber Thai tea liquid inside tilted horizontally
      ctx.fillStyle = '#e06c1f'
      ctx.beginPath()
      ctx.moveTo(-gw * 0.44, -gh * 0.12)
      ctx.lineTo(gw * 0.45, gh * 0.08)
      ctx.lineTo(gw * 0.36, gh * 0.48)
      ctx.lineTo(-gw * 0.36, gh * 0.48)
      ctx.closePath(); ctx.fill(); ctx.stroke()
      // Creamy milk swirl highlight
      ctx.fillStyle = '#ffeed1'
      ctx.fillRect(-gw * 0.34, gh * 0.04, gw * 0.65, gh * 0.09)
      // Ice cubes tumbling inside
      for (const [ix, iy, ir] of [[-0.18, -0.02, 0.2], [0.12, -0.14, -0.3], [0.02, 0.2, 0.5]]) {
        ctx.save()
        ctx.translate(gw * ix, gh * iy + u * gh * 0.05)
        ctx.rotate(ir + u * 0.4)
        const s = gw * 0.22
        ctx.fillStyle = '#e4f6ff'
        ctx.fillRect(-s / 2, -s / 2, s, s)
        ctx.strokeRect(-s / 2, -s / 2, s, s)
        ctx.restore()
      }
      ctx.restore()

      // Dynamic splashing droplets arcing out of rim
      for (let i = 0; i < 14; i++) {
        const ang = -2.2 + i * 0.22
        const dist = width * (0.16 + u * (0.18 + (i % 3) * 0.08))
        const dx = cx - Math.cos(ang) * dist * 0.9
        const dy = cy - height * 0.08 + Math.sin(ang) * dist * 0.8 + u * u * height * 0.07
        const rr = width * (0.014 + (i % 4) * 0.006)
        ctx.fillStyle = i % 3 === 0 ? '#fff0d6' : '#e67822'
        ctx.strokeStyle = '#0B1C29'
        ctx.lineWidth = Math.max(2, width * 0.006)
        ctx.beginPath(); ctx.arc(dx, dy, rr, 0, Math.PI * 2); ctx.fill(); ctx.stroke()
      }

      // Bold F3 callout badge inside Safe-Zone
      const label = spec.label || 'เพล้ง!!'
      const fSize = Math.round(width * 0.14)
      ctx.font = `900 ${fSize}px "Noto Sans Thai", "Noto Looped Thai", "Loma", sans-serif`
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.save()
      ctx.translate(cx, height * 0.22)
      ctx.rotate(-0.08)
      ctx.lineWidth = Math.max(6, fSize * 0.22)
      ctx.strokeStyle = '#0B1C29'
      ctx.strokeText(label, 0, 0)
      ctx.fillStyle = '#ffe052'
      ctx.fillText(label, 0, 0)
      ctx.restore()

      // Brief white impact flash on first 2 frames
      if (u < 0.14) {
        ctx.fillStyle = `rgba(255,252,240,${(1 - u / 0.14) * 0.58})`
        ctx.fillRect(0, 0, width, height)
      }
      ctx.restore()
    }

    // Cinema-Clean Thai Subtitles locked inside TikTok/Reels Safe-Zone (top>=12%, bottom<=78%, right<=85%)
    function drawSafeZoneSubtitle(ctx, text, {
      yFrac = 0.72, maxWidthFrac = 0.76, fontFrac = 0.056, accentColor = '#fffdf2',
    } = {}) {
      if (!text) return null
      ctx.save()
      const fSize = Math.max(16, Math.round(width * fontFrac))
      ctx.font = `bold ${fSize}px "Noto Sans Thai", "Noto Looped Thai", "Loma", sans-serif`
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      const safeRight = width * 0.85
      const safeLeft = width * 0.06
      const centerX = Math.min(safeRight - width * 0.38, Math.max(safeLeft + width * 0.38, width * 0.455))
      const maxW = Math.min(width * maxWidthFrac, (safeRight - safeLeft))

      // Simple word/char wrapping for Thai + spaces
      const words = text.split(' ')
      const lines = []
      let cur = ''
      for (const w of words) {
        const test = cur ? `${cur} ${w}` : w
        if (ctx.measureText(test).width <= maxW) {
          cur = test
        } else {
          if (cur) lines.push(cur)
          cur = w
        }
      }
      if (cur) lines.push(cur)

      const lineH = fSize * 1.32
      const totalH = lines.length * lineH
      const maxCenterY = height * 0.77 - totalH * 0.5
      const minCenterY = height * 0.13 + totalH * 0.5
      const startY = Math.max(minCenterY, Math.min(maxCenterY, height * yFrac)) - (totalH - lineH) * 0.5

      let maxMeasuredW = 0
      lines.forEach((ln, i) => {
        const mw = ctx.measureText(ln).width
        if (mw > maxMeasuredW) maxMeasuredW = mw
        const ly = startY + i * lineH
        ctx.shadowColor = 'rgba(0,0,0,0.68)'
        ctx.shadowBlur = Math.max(4, fSize * 0.25)
        ctx.shadowOffsetY = Math.max(2, fSize * 0.09)
        ctx.lineJoin = 'round'
        ctx.lineWidth = Math.max(4, fSize * 0.22)
        ctx.strokeStyle = '#0B1C29'
        ctx.strokeText(ln, centerX, ly)
        ctx.shadowColor = 'transparent'
        ctx.fillStyle = accentColor
        ctx.fillText(ln, centerX, ly)
      })
      ctx.restore()

      const topFrac = (startY - lineH * 0.5) / height
      const bottomFrac = (startY + (lines.length - 0.5) * lineH) / height
      const leftFrac = (centerX - maxMeasuredW * 0.5) / width
      const rightFrac = (centerX + maxMeasuredW * 0.5) / width
      const passed = topFrac >= 0.12 && bottomFrac <= 0.78 && leftFrac >= 0.04 && rightFrac <= 0.85
      return {text, topFrac: +topFrac.toFixed(3), bottomFrac: +bottomFrac.toFixed(3), leftFrac: +leftFrac.toFixed(3), rightFrac: +rightFrac.toFixed(3), passed}
    }

    // Minimal Reels-safe top HUD (compliance fiction badge + live timeline clock)
    function drawHUD(ctx, hudCfg, f) {
      if (!hudCfg) return
      ctx.save()
      const padX = Math.round(width * 0.042)
      const topY = Math.round(height * 0.055)
      const fSize = Math.max(11, Math.round(width * 0.029))
      ctx.font = `bold ${fSize}px "Noto Sans Thai", "Noto Looped Thai", "Loma", sans-serif`
      ctx.textBaseline = 'middle'

      if (hudCfg.topLeftBadge) {
        const txt = hudCfg.topLeftBadge
        const tw = ctx.measureText(txt).width
        const bw = tw + fSize * 1.15
        const bh = fSize * 1.75
        ctx.fillStyle = 'rgba(11, 20, 32, 0.76)'
        ctx.strokeStyle = 'rgba(255, 224, 92, 0.75)'
        ctx.lineWidth = Math.max(1.5, width * 0.003)
        ctx.beginPath(); ctx.roundRect(padX, topY, bw, bh, bh * 0.35); ctx.fill(); ctx.stroke()
        ctx.fillStyle = '#fff5cc'
        ctx.textAlign = 'left'
        ctx.fillText(txt, padX + fSize * 0.58, topY + bh * 0.52)
      }

      const events = hudCfg.clockEvents || []
      let clockTxt = hudCfg.topRightClock || ''
      for (const ev of events) {
        if (f >= (ev.f0 ?? 0)) clockTxt = ev.text
      }
      if (clockTxt) {
        const tw = ctx.measureText(clockTxt).width
        const bw = tw + fSize * 1.25
        const bh = fSize * 1.75
        const bx = width - padX - bw
        ctx.fillStyle = 'rgba(11, 20, 32, 0.80)'
        ctx.strokeStyle = 'rgba(255, 110, 96, 0.72)'
        ctx.lineWidth = Math.max(1.5, width * 0.003)
        ctx.beginPath(); ctx.roundRect(bx, topY, bw, bh, bh * 0.35); ctx.fill(); ctx.stroke()
        ctx.fillStyle = '#ffffff'
        ctx.textAlign = 'right'
        ctx.fillText(clockTxt, width - padX - fSize * 0.62, topY + bh * 0.52)
      }
      ctx.restore()
    }

    return {applyWhipBlur, applyShallowDoF, applyLensRaindrops, applyGradeAndVignette, draw2DInsert, drawSafeZoneSubtitle, drawHUD}
  }

  root.OneScenePost = {createPost}
})(typeof window !== 'undefined' ? window : globalThis)
