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
    function draw2DInsert(ctx, spec, u, imgMap = {}) {
      ctx.save()
      const cx = width * 0.5, cy = height * 0.46
      if (spec.preset === 'custom_image' && spec.imageKey && imgMap[spec.imageKey]) {
        ctx.fillStyle = '#0c1420'; ctx.fillRect(0, 0, width, height)
        const img = imgMap[spec.imageKey]
        const sc = Math.max(width / img.width, height / img.height) * (1.0 + 0.06 * u)
        ctx.drawImage(img, cx - img.width * sc * 0.5, height * 0.5 - img.height * sc * 0.5, img.width * sc, img.height * sc)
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
