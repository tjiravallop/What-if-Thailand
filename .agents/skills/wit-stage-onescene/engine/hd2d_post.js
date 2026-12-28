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
      ctx.font = `900 ${fSize}px "Noto Sans Thai", "Noto Looped Thai", sans-serif`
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
      ctx.font = `bold ${fSize}px "Noto Sans Thai", "Noto Looped Thai", sans-serif`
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

    function applyChromaSplit(ctx, output, shiftPx) {
      const sh = Math.round(shiftPx)
      if (sh <= 0) return
      const src = ctx.getImageData(0, 0, width, height)
      const d = src.data
      const out = ctx.createImageData(width, height)
      const o = out.data
      for (let y = 0; y < height; y++) {
        const row = y * width
        for (let x = 0; x < width; x++) {
          const i = (row + x) * 4
          const rx = Math.min(width - 1, Math.max(0, x + sh))
          const bx = Math.min(width - 1, Math.max(0, x - sh))
          o[i] = d[(row + rx) * 4]
          o[i + 1] = d[i + 1]
          o[i + 2] = d[(row + bx) * 4 + 2]
          o[i + 3] = 255
        }
      }
      ctx.putImageData(out, 0, 0)
    }

    // High-contrast anime Micro Impact-Frame (B&W silhouette punch + radial burst + flare + RGB split)
    function applyImpactFrame(ctx, output, impact) {
      if (!impact || impact.df < 0) return
      const df = impact.df
      const style = impact.flashStyle || 'white_black'
      const str = impact.strength ?? 1.0

      if ((style === 'white_black' || style === 'invert_punch') && df === 0) {
        tmpCtx.drawImage(output, 0, 0)
        const img = tmpCtx.getImageData(0, 0, width, height)
        const d = img.data
        let lumSum = 0, lumCnt = 0
        for (let i = 0; i < d.length; i += 16) {
          lumSum += 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]
          lumCnt++
        }
        const avgLum = lumCnt > 0 ? lumSum / lumCnt : 118
        const thresh = Math.max(115, Math.min(172, avgLum * 1.22))
        for (let i = 0; i < d.length; i += 4) {
          const lum = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]
          if (lum > thresh) {
            d[i] = 7; d[i + 1] = 11; d[i + 2] = 18
          } else {
            d[i] = 252; d[i + 1] = 250; d[i + 2] = 242
          }
          d[i + 3] = 255
        }
        tmpCtx.putImageData(img, 0, 0)
        // Radial anime impact speedlines alternating crisp ink and cream-white so both dark & bright edges pop
        const lrng = seeded(4001 + impact.frame)
        const cx = width * 0.5, cy = height * 0.48
        tmpCtx.save()
        for (let k = 0; k < 40; k++) {
          const ang = (k / 40) * Math.PI * 2 + lrng() * 0.09
          const r0 = width * (0.28 + lrng() * 0.18)
          const r1 = height * 0.75
          tmpCtx.strokeStyle = k % 2 === 0 ? '#070b12' : '#fcfaf2'
          tmpCtx.lineWidth = Math.max(2, width * (0.004 + lrng() * 0.011))
          tmpCtx.beginPath()
          tmpCtx.moveTo(cx + Math.cos(ang) * r0, cy + Math.sin(ang) * r0)
          tmpCtx.lineTo(cx + Math.cos(ang) * r1, cy + Math.sin(ang) * r1)
          tmpCtx.stroke()
        }
        tmpCtx.restore()
        ctx.save()
        ctx.globalAlpha = Math.min(0.96, 0.94 * str)
        ctx.drawImage(tmpCv, 0, 0)
        ctx.restore()
        return
      }

      if (style === 'invert_punch') return

      if (style === 'white_black' && df === 1) {
        applyChromaSplit(ctx, output, Math.max(2, Math.round(width * 0.010 * str)))
        ctx.save()
        ctx.fillStyle = `rgba(255,248,230,${Math.min(0.75, 0.54 * str).toFixed(3)})`
        ctx.fillRect(0, 0, width, height)
        ctx.restore()
        return
      }

      if (style === 'flash_chroma' && df === 0) {
        applyChromaSplit(ctx, output, Math.max(2, Math.round(width * 0.011 * str)))
        ctx.save()
        ctx.fillStyle = `rgba(255,252,240,${Math.min(0.80, 0.62 * str).toFixed(3)})`
        ctx.fillRect(0, 0, width, height)
        ctx.restore()
        return
      }

      if (df >= 1 && df <= 4) {
        const shift = Math.max(1, Math.round((5 - df) * width * 0.0022 * str))
        applyChromaSplit(ctx, output, shift)
      }
    }

    return {
      applyWhipBlur, applyShallowDoF, applyLensRaindrops, applyGradeAndVignette,
      applyImpactFrame, draw2DInsert, drawSafeZoneSubtitle,
    }
  }

  /**
   * True 3D hardware Depth-Buffer Bokeh DoF pass (16-tap Vogel golden-angle disk).
   * Isolated postScene so world Gate 2 PlaneGeometry audit stays completely clean!
   */
  function createDepthDoFPass(T, width, height) {
    const sceneRT = new T.WebGLRenderTarget(width, height, {
      minFilter: T.LinearFilter, magFilter: T.LinearFilter, type: T.UnsignedByteType,
    })
    sceneRT.depthTexture = new T.DepthTexture(width, height)
    sceneRT.depthTexture.format = T.DepthFormat
    sceneRT.depthTexture.type = T.UnsignedIntType

    const postScene = new T.Scene()
    const postCam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1)
    const uniforms = {
      tColor: {value: sceneRT.texture},
      tDepth: {value: sceneRT.depthTexture},
      uRes: {value: new T.Vector2(width, height)},
      uNear: {value: 0.05},
      uFar: {value: 115.0},
      uFocusDist: {value: 4.0},
      uFocusRange: {value: 0.65},
      uFalloff: {value: 2.4},
      uMaxBlurPx: {value: 6.5},
      uBokehBoost: {value: 0.35},
    }
    const mat = new T.ShaderMaterial({
      uniforms,
      depthTest: false,
      depthWrite: false,
      vertexShader: `
        varying vec2 vUv;
        void main() {
          vUv = uv;
          gl_Position = vec4(position.xy, 0.0, 1.0);
        }
      `,
      fragmentShader: `
        uniform sampler2D tColor;
        uniform sampler2D tDepth;
        uniform vec2 uRes;
        uniform float uNear;
        uniform float uFar;
        uniform float uFocusDist;
        uniform float uFocusRange;
        uniform float uFalloff;
        uniform float uMaxBlurPx;
        uniform float uBokehBoost;
        varying vec2 vUv;

        float linearizeDepth(float z) {
          float ndc = z * 2.0 - 1.0;
          return (2.0 * uNear * uFar) / max(0.0001, uFar + uNear - ndc * (uFar - uNear));
        }
        float calcCoc(float dist) {
          return clamp((abs(dist - uFocusDist) - uFocusRange) / max(0.05, uFalloff), 0.0, 1.0);
        }
        void main() {
          vec4 baseCol = texture2D(tColor, vUv);
          float cDepth = linearizeDepth(texture2D(tDepth, vUv).r);
          float cCoc = calcCoc(cDepth);
          vec2 texel = 1.0 / uRes;
          if (cCoc * uMaxBlurPx < 0.25) {
            gl_FragColor = baseCol;
            #include <colorspace_fragment>
            return;
          }
          float radiusPx = cCoc * uMaxBlurPx;
          vec3 acc = baseCol.rgb;
          float wSum = 1.0;
          const float GOLDEN = 2.39996323;
          for (int i = 1; i <= 16; i++) {
            float fi = float(i);
            float rNorm = sqrt(fi / 16.0);
            float ang = fi * GOLDEN;
            vec2 off = vec2(cos(ang), sin(ang)) * rNorm * radiusPx * texel;
            vec2 suv = clamp(vUv + off, vec2(0.001), vec2(0.999));
            float sDepth = linearizeDepth(texture2D(tDepth, suv).r);
            float sCoc = calcCoc(sDepth);
            // Protect sharp foreground silhouettes from bleeding into blurred background
            float w = 1.0;
            if (sDepth < cDepth - 0.15 && sCoc < cCoc * 0.65) {
              w = sCoc * 0.25;
            }
            vec3 sCol = texture2D(tColor, suv).rgb;
            float luma = dot(sCol, vec3(0.299, 0.587, 0.114));
            w *= 1.0 + uBokehBoost * smoothstep(0.55, 1.05, luma);
            acc += sCol * w;
            wSum += w;
          }
          gl_FragColor = vec4(acc / max(0.0001, wSum), 1.0);
          #include <colorspace_fragment>
        }
      `,
    })
    const quad = new T.Mesh(new T.PlaneGeometry(2, 2), mat)
    postScene.add(quad)

    return {
      renderWithDoF(renderer, world, camera, dofParams) {
        uniforms.uNear.value = camera.near
        uniforms.uFar.value = camera.far
        uniforms.uFocusDist.value = dofParams.focusDist ?? 4.0
        uniforms.uFocusRange.value = dofParams.focusRange ?? 0.65
        uniforms.uFalloff.value = dofParams.falloff ?? 2.4
        uniforms.uMaxBlurPx.value = dofParams.maxBlurPx ?? 6.5
        uniforms.uBokehBoost.value = dofParams.bokehBoost ?? 0.35
        renderer.setRenderTarget(sceneRT)
        renderer.clear()
        renderer.render(world, camera)
        renderer.setRenderTarget(null)
        renderer.render(postScene, postCam)
      },
      dispose() {
        sceneRT.depthTexture.dispose()
        sceneRT.dispose()
        mat.dispose()
        quad.geometry.dispose()
      },
    }
  }

  root.OneScenePost = {createPost, createDepthDoFPass}
})(typeof window !== 'undefined' ? window : globalThis)
