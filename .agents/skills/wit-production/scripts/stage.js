async ({shot, images, layerSpecs = [], sceneMeta = null, width, series = {}, hookCode = null}) => {
  const W = series.width || 1080, H = series.height || 1920
  const canvas = document.createElement('canvas')
  canvas.width = width
  canvas.height = Math.round(width * H / W)
  const ctx = canvas.getContext('2d', {alpha: false})
  await F3Wardrobe.ready

  const pics = {}
  for (const [key, url] of Object.entries(images)) {
    const img = new Image()
    img.src = url
    await img.decode()
    pics[key] = img
  }

  const presetId = shot.colorPreset || series.colorPreset || (sceneMeta && sceneMeta.color_preset) || 'street_rush_hour'
  const preset = (typeof F3Scenes !== 'undefined' && (
    (F3Scenes.resolveColorPreset && F3Scenes.resolveColorPreset(presetId)) ||
    F3Scenes.colorPresets[presetId]
  )) || {
    tint: null, rimStrength: 1.0, rimColor: '#14b5b2', palette: 'dusk'
  }
  const rimStrength = shot.rimStrength ?? series.rimStrength ?? preset.rimStrength ?? 1.0
  const rimColor = shot.rimColor || series.rimColor || preset.rimColor || '#14b5b2'
  const palName = shot.silhouettePalette || preset.palette || 'dusk'
  const pal = (typeof F3Scenes !== 'undefined' && F3Scenes.silhouettePalettes[palName]) || {
    far: '#c89b82', mid: '#7a5e63', zombie: '#524957', eye: '#f4f0cf'
  }

  const hookFn = hookCode ? new Function('ctx', 'state', hookCode) : null

  // Pre-bind actors (support F3Scenes 54 actions + G5 aliases, legacy P9, and Master Rig)
  const actors = (shot.actors || []).map(a => {
    const resolvedScene = typeof F3Scenes !== 'undefined' ? F3Scenes.resolveMotion(a.motion) : null
    if (a.rig === 'scenes' || (!a.rig && resolvedScene)) {
      return {...a, _mode: 'scenes', _sceneId: resolvedScene || a.motion}
    }
    if (a.rig === 'p9' || (!a.rig && (a.motion === 'walk' || a.motion === 'walkSlow'))) {
      return {...a, _mode: 'p9', motion: a.motion === 'walkSlow' ? 'walk' : a.motion}
    }
    return {...a, _mode: 'master', rig: F3Wardrobe.bind(...a.pair.split('/'))}
  })

  function drawLayerImg(img, dx) {
    if (!img) return
    const scaleH = H / img.height
    const drawW = img.width * scaleH
    const baseX = (W - drawW) / 2
    ctx.drawImage(img, baseX + dx, 0, drawW, H)
  }

  function drawPropItem(p, panVal) {
    const img = pics[p._key]
    if (!img) return
    const px = p.parallax ?? (p.layer === 'near' ? 1.0 : p.layer === 'far' ? 0.25 : 0.6)
    const sc = p.scale ?? 1
    const dw = img.width * sc, dh = img.height * sc
    ctx.save()
    ctx.globalAlpha *= (p.alpha ?? 1)
    ctx.drawImage(img, (p.x || 0) + panVal * px, p.y || 0, dw, dh)
    ctx.restore()
  }

  function renderActor(a, f, u, panVal, contactsOut) {
    const px = a.parallax ?? (a.depthLayer === 'far' ? 0.35 : a.depthLayer === 'mid' ? 0.65 : 1.0)
    const baseShift = panVal * px
    if (a._mode === 'scenes') {
      const action = F3Scenes.index[a._sceneId]
      const travel = (a.cycles ?? (action.seconds ? shot.frames / 24 / action.seconds : 1)) * (f / shot.frames)
      const phase = (a.phase || 0) + (a.loop === false ? u : (travel % 1))
      const fr = F3Scenes.sample(a._sceneId, Math.min(1, Math.max(0, phase)), a.pair, {
        pair2: a.pair2,
        face: a.face,
        addons: a.addons,
        fallbackSide: a.fallbackSide ?? false,
      })
      const view = (((a.angle ?? action.angle ?? 90) + (a.turn || 0) * u * u * (3 - 2 * u)) % 360 + 360) % 360
      const ax = a.x + (a.dx || 0) * u + baseShift
      const ay = a.y + (a.dy || 0) * u
      const silMode = a.silhouette ?? (a.depthLayer === 'far' ? 'flat' : a.depthLayer === 'mid' && a.sil ? 'flat' : false)
      if (silMode) {
        const isZ = (a.pair || '').includes('/Z') || action.group === 12
        const col = a.silhouetteColor || (isZ ? pal.zombie : (a.depthLayer === 'far' ? pal.far : pal.mid))
        F3Scenes.silhouette(ctx, fr, view, {
          color: col,
          alpha: a.alpha ?? (a.depthLayer === 'far' ? 0.72 : 0.88),
          eyes: silMode === 'eyes',
          eyeColor: pal.eye,
          x: ax,
          y: ay,
          scale: a.scale || 1,
          canvasSize: a.canvasSize || 760,
        })
      } else {
        ctx.save()
        ctx.translate(ax, ay)
        ctx.scale(a.scale || 1, a.scale || 1)
        F3Scenes.action(ctx, fr, view, {rim: rimStrength > 0, rimStrength, rimColor})
        ctx.restore()
      }
      // Footstep contact detection for auto contacts.json
      if (contactsOut && fr.cast && fr.cast[0] && fr.cast[0].m && fr.cast[0].m.leg) {
        const m = fr.cast[0].m
        const onFloor = m.leg.some(l => Math.max(l.heel.y, l.toe.y) > -6)
        const idKey = a.id || a.pair + '_' + a._sceneId
        if (onFloor && !renderActor._floorState[idKey] && (a._sceneId === 'sneak' || a._sceneId === 'flee' || a._sceneId === 'drag' || a._sceneId === 'chase' || a._sceneId === 'lurch')) {
          contactsOut.push({frame: f, fx: 'step', actor: idKey})
        }
        renderActor._floorState[idKey] = onFloor
      }
      return
    }
    if (a._mode === 'p9') {
      const t = f / 24, b = P9.camera(a, u)
      ctx.save(); ctx.translate(b.x + baseShift, b.y); ctx.scale(b.scale, b.scale)
      if (a.camera === 'pov') {
        for (const s of [-1, 1]) {
          ctx.fillStyle = '#191826'
          ctx.beginPath(); ctx.ellipse(160 * s, 50 + 35 * s * Math.sin(t * 10), 28, 78, s * .4, 0, 7); ctx.fill()
        }
      } else P9.draw(ctx, a, t, u)
      ctx.restore()
      return
    }
    // Master Rig fallback
    const action = (a.rig.zombie ? F3Rig.zombieActions : F3Rig.actions)[a.motion]
    if (!action) throw Error('Unknown motion ' + a.motion)
    const travel = (a.cycles ?? (action.loop ? shot.frames / 24 / action.seconds : 1)) * (action.loop ? f / shot.frames : u)
    const phase = (a.phase || 0) + travel
    const m = a.rig.sample(a.motion, action.loop ? phase % 1 : Math.min(1, phase))
    const dx = a.dx === undefined ? (a.flip ? -1 : 1) * (m.cycleTravel || 0) * a.scale * travel : a.dx * u
    a.rig.draw(ctx, m, a.face || 'worry', {
      x: a.x + dx + baseShift, y: a.y + (a.dy || 0) * u,
      scale: a.scale, flip: !!a.flip, shadow: false,
      rim: rimStrength > 0, rimStrength, rimColor,
    })
  }
  renderActor._floorState = {}

  const propItems = (shot.props || []).map((p, idx) => ({...p, _key: 'prop_' + idx}))

  window.frameAt = f => {
    const u = shot.frames > 1 ? f / (shot.frames - 1) : 0
    const smooth = u * u * (3 - 2 * u)
    const interp = ([a, b]) => a + (b - a) * smooth
    const [fx, fy] = shot.focus || [W / 2, H / 2]
    const z = interp(shot.zoom || [1, 1])
    const panVal = interp(shot.pan || [0, 0])
    const contacts = []

    ctx.setTransform(width / W, 0, 0, width / W, 0, 0)
    ctx.fillStyle = '#111526'
    ctx.fillRect(0, 0, W, H)
    ctx.translate(fx, fy); ctx.scale(z, z); ctx.translate(-fx, -fy)

    // 1. Background layers (sky, far, mid) with multi-plane parallax
    const farLayers = layerSpecs.filter(l => l.role === 'sky' || l.role === 'far')
    const midLayers = layerSpecs.filter(l => l.role === 'mid')
    const nearLayers = layerSpecs.filter(l => l.role === 'near')

    for (const l of farLayers) drawLayerImg(pics[l._key], panVal * (l.pan_factor ?? l.parallax ?? 0.35))
    if (!layerSpecs.length && shot.bg && pics[shot.bg]) {
      const img = pics[shot.bg]
      ctx.drawImage(img, panVal, 0, img.width * H / img.height, H)
    }
    for (const p of propItems.filter(x => x.layer === 'far')) drawPropItem(p, panVal)
    for (const a of actors.filter(x => x.depthLayer === 'far')) renderActor(a, f, u, panVal, contacts)

    for (const l of midLayers) drawLayerImg(pics[l._key], panVal * (l.pan_factor ?? l.parallax ?? 0.65))
    for (const p of propItems.filter(x => !x.layer || x.layer === 'mid')) drawPropItem(p, panVal)
    for (const a of actors.filter(x => x.depthLayer === 'mid')) renderActor(a, f, u, panVal, contacts)

    // Hero / foreground actors
    for (const a of actors.filter(x => !x.depthLayer || x.depthLayer === 'hero')) renderActor(a, f, u, panVal, contacts)

    // 2. Near foreground PNG alpha layers (occlusion & parallax)
    for (const l of nearLayers) drawLayerImg(pics[l._key], panVal * (l.pan_factor ?? l.parallax ?? 1.0))
    for (const p of propItems.filter(x => x.layer === 'near')) drawPropItem(p, panVal)
    if (shot.front && pics[shot.front]) ctx.drawImage(pics[shot.front], 0, 0, W, H)

    // 3. Optional shot-specific JS Hook
    if (hookFn) hookFn(ctx, {shot, f, u, W, H, panVal, pics, actors, preset})

    // 4. Color preset atmospheric grade
    if (typeof F3Scenes !== 'undefined') F3Scenes.applyColorPreset(ctx, {...preset, rimStrength, rimColor}, W, H)

    return {png: canvas.toDataURL('image/png').split(',')[1], contacts}
  }
}
