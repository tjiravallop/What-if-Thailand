// Reusable HD-2D canvas post-processing pipeline for One-Scene 2.5D stages.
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
      amount = 0.28,
      blurPx = 2.8,
      focalX = 0.5,
      focalY = 0.5,
      innerR = 0.24,
      outerR = 0.56,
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
        const x = d.x * width
        const yy = y * height
        const rr = d.r * width
        const gr = ctx.createRadialGradient(x, yy, rr * 0.1, x, yy, rr)
        gr.addColorStop(0, `rgba(210, 236, 255, ${(0.08 * intensity).toFixed(3)})`)
        gr.addColorStop(0.7, `rgba(175, 220, 255, ${(0.03 * intensity).toFixed(3)})`)
        gr.addColorStop(1, 'rgba(175, 220, 255, 0)')
        ctx.fillStyle = gr
        ctx.beginPath()
        ctx.arc(x, yy, rr, 0, Math.PI * 2)
        ctx.fill()
      }
      ctx.restore()
    }

    function applyGradeAndVignette(ctx, {
      tintRgba = null,
      flashRgba = null,
      bloom = null,
      vignetteAlpha = 0.28,
    } = {}) {
      if (tintRgba) {
        ctx.fillStyle = tintRgba
        ctx.fillRect(0, 0, width, height)
      }
      if (bloom) {
        const rg = ctx.createRadialGradient(
          width * bloom.x, height * bloom.y, width * (bloom.r0 ?? 0.03),
          width * bloom.x, height * bloom.y, width * (bloom.r1 ?? 0.85)
        )
        rg.addColorStop(0, bloom.c0)
        rg.addColorStop(0.5, bloom.c1 || 'rgba(0,0,0,0)')
        rg.addColorStop(1, 'rgba(0,0,0,0)')
        ctx.fillStyle = rg
        ctx.fillRect(0, 0, width, height)
      }
      if (flashRgba) {
        ctx.fillStyle = flashRgba
        ctx.fillRect(0, 0, width, height)
      }
      if (vignetteAlpha > 0.01) {
        const vig = ctx.createRadialGradient(width * 0.5, height * 0.5, width * 0.28, width * 0.5, height * 0.5, height * 0.66)
        vig.addColorStop(0, 'rgba(0,0,0,0)')
        vig.addColorStop(1, `rgba(5, 10, 18, ${vignetteAlpha.toFixed(3)})`)
        ctx.fillStyle = vig
        ctx.fillRect(0, 0, width, height)
      }
    }

    return {applyWhipBlur, applyShallowDoF, applyLensRaindrops, applyGradeAndVignette}
  }

  root.OneScenePost = {createPost}
})(typeof window !== 'undefined' ? window : globalThis)
