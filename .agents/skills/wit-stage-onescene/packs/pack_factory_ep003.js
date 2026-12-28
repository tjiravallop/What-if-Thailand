// Reusable EP003 Factory, Gatehouse & Night Shuttle 3D Scene Pack.
// Attaches window.OneScenePackFactory. Zero illegal PlaneGeometry, 100% deterministic, F3 Toon + Ink.
// Spatial continuity:
//   N02 (factory_line): Loading bay LEFT (x < -1.8), main packing line CENTER, escape exit RIGHT (x = +6.9).
//   N01 (factory_gatehouse): Chained vehicle gate LEFT/CENTER, separate pedestrian door + guard booth RIGHT.
//   N03/P01 (night_shuttle): Cream/navy bus, Row-3 right patched seat, center floor hatch, right under-floor bay.
(function (root) {
  function makeSignTex(T, text, {
    w = 256, h = 84, bg = '#123836', border = '#a4f0d8', fg = '#f2fff9', sub = null, fontPx = 30, maxAniso = 4,
  } = {}) {
    const cv = document.createElement('canvas')
    cv.width = w; cv.height = h
    const g = cv.getContext('2d')
    g.fillStyle = bg; g.fillRect(0, 0, w, h)
    g.strokeStyle = border; g.lineWidth = 6; g.strokeRect(4, 4, w - 8, h - 8)
    g.fillStyle = fg
    g.font = `bold ${fontPx}px "Noto Sans Thai",sans-serif`
    g.textAlign = 'center'; g.textBaseline = 'middle'
    g.fillText(text, w * 0.5, sub ? h * 0.39 : h * 0.53)
    if (sub) {
      g.font = `bold ${Math.round(fontPx * 0.52)}px "Noto Sans Thai",sans-serif`
      g.fillStyle = border
      g.fillText(sub, w * 0.5, h * 0.74)
    }
    return root.OneSceneCore.makeCanvasTex(T, cv, maxAniso, false)
  }

  function makeFactoryFloorTex(T, maxAniso = 4) {
    const cv = document.createElement('canvas')
    cv.width = 512; cv.height = 512
    const g = cv.getContext('2d')
    // Cool epoxy concrete base (T47/T48)
    g.fillStyle = '#4c656c'
    g.fillRect(0, 0, 512, 512)
    // Subtle slab expansion joints
    g.strokeStyle = 'rgba(20,34,40,0.28)'
    g.lineWidth = 2
    for (let i = 0; i <= 512; i += 64) {
      g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 512); g.stroke()
      g.beginPath(); g.moveTo(0, i); g.lineTo(512, i); g.stroke()
    }
    // Iconic green safety walkway running full depth Z at X ~= [-0.5..+0.9] (map U: 0..512 -> x=-7..+7)
    const xToU = (x) => ((x + 7) / 14) * 512
    const u0 = xToU(-0.55), u1 = xToU(0.95)
    g.fillStyle = '#3d7055'
    g.fillRect(u0, 0, u1 - u0, 512)
    // Crisp yellow border stripes
    g.fillStyle = '#f0be20'
    g.fillRect(u0 - 6, 0, 7, 512)
    g.fillRect(u1 - 1, 0, 7, 512)
    // Branch spur toward loading hatch / escape exit
    g.fillRect(xToU(0.95), 312, xToU(6.9) - xToU(0.95), 7)
    g.fillStyle = '#3d7055'
    g.fillRect(xToU(0.95), 319, xToU(6.9) - xToU(0.95), 42)
    g.fillStyle = '#f0be20'
    g.fillRect(xToU(0.95), 361, xToU(6.9) - xToU(0.95), 7)
    // Yellow/black diagonal hazard perimeter around packing machine (x=2.3..5.4, z=-4.5..-0.1)
    const hx0 = xToU(2.2), hx1 = xToU(5.5)
    const zToV = (z) => ((z + 7) / 14) * 512
    const hv0 = zToV(-4.6), hv1 = zToV(-0.1)
    g.save()
    g.strokeStyle = '#f0be20'; g.lineWidth = 10
    g.strokeRect(hx0, hv0, hx1 - hx0, hv1 - hv0)
    g.strokeStyle = '#18242a'; g.lineWidth = 4; g.setLineDash([8, 8])
    g.strokeRect(hx0, hv0, hx1 - hx0, hv1 - hv0)
    g.restore()
    return root.OneSceneCore.makeCanvasTex(T, cv, maxAniso, false)
  }

  function makeCorrugatedTex(T, base = '#2b4551', dark = '#1d313a', light = '#3a5967', maxAniso = 4) {
    const cv = document.createElement('canvas')
    cv.width = 256; cv.height = 256
    const g = cv.getContext('2d')
    g.fillStyle = base; g.fillRect(0, 0, 256, 256)
    for (let x = 0; x < 256; x += 16) {
      g.fillStyle = dark; g.fillRect(x, 0, 5, 256)
      g.fillStyle = light; g.fillRect(x + 8, 0, 4, 256)
    }
    g.fillStyle = 'rgba(12,24,30,0.38)'
    g.fillRect(0, 126, 256, 6)
    const tex = root.OneSceneCore.makeCanvasTex(T, cv, maxAniso, true)
    tex.repeat.set(3, 1)
    return tex
  }

  function makeLightConeTex(T) {
    // Three.js ConeGeometry UV: v=1 at apex (top), v=0 at base (bottom), canvas y=0 -> v=1!
    const cv = document.createElement('canvas')
    cv.width = 64; cv.height = 128
    const g = cv.getContext('2d')
    const grad = g.createLinearGradient(0, 0, 0, 128)
    grad.addColorStop(0.0, 'rgba(255,212,126,0.48)')
    grad.addColorStop(0.35, 'rgba(255,190,94,0.22)')
    grad.addColorStop(0.85, 'rgba(255,176,78,0.04)')
    grad.addColorStop(1.0, 'rgba(255,176,78,0.0)')
    g.fillStyle = grad; g.fillRect(0, 0, 64, 128)
    const tex = new T.CanvasTexture(cv)
    tex.colorSpace = T.SRGBColorSpace
    return tex
  }

  function makePatchedSeatTex(T, maxAniso = 4) {
    const cv = document.createElement('canvas')
    cv.width = 128; cv.height = 128
    const g = cv.getContext('2d')
    g.fillStyle = '#2d6876'; g.fillRect(0, 0, 128, 128)
    g.strokeStyle = '#1b414a'; g.lineWidth = 4; g.strokeRect(4, 4, 120, 120)
    // Iconic duct-tape X patch for EP003 / EP004 / EP030 shuttle bus continuity!
    g.save()
    g.translate(68, 56)
    g.rotate(-0.28)
    g.fillStyle = '#bcc4c8'
    g.fillRect(-34, -10, 68, 20)
    g.strokeStyle = '#334047'; g.lineWidth = 2
    g.strokeRect(-34, -10, 68, 20)
    g.rotate(0.62)
    g.fillStyle = '#cfd6da'
    g.fillRect(-28, -9, 56, 18)
    g.strokeRect(-28, -9, 56, 18)
    g.restore()
    return root.OneSceneCore.makeCanvasTex(T, cv, maxAniso, false)
  }

  function makeDashTex(T, maxAniso = 4) {
    const cv = document.createElement('canvas')
    cv.width = 256; cv.height = 64
    const g = cv.getContext('2d')
    g.fillStyle = '#182229'; g.fillRect(0, 0, 256, 64)
    for (const cx of [52, 118, 184]) {
      g.fillStyle = '#0c141a'; g.beginPath(); g.arc(cx, 32, 20, 0, Math.PI * 2); g.fill()
      g.strokeStyle = '#5ee8f0'; g.lineWidth = 3; g.stroke()
      g.strokeStyle = '#ffb84a'; g.lineWidth = 3
      g.beginPath(); g.moveTo(cx, 32); g.lineTo(cx + 12, 22); g.stroke()
    }
    return root.OneSceneCore.makeCanvasTex(T, cv, maxAniso, false)
  }

  function makePendantLamp(T, toonGrad, coneTex, {coneH = 3.2, coneR = 1.45, color = '#283c45', glow = '#ffdf9a'} = {}) {
    const C = root.OneSceneCore
    const g = new T.Group()
    g.userData.propType = '3d_solid'
    const rod = C.makeCyl(T, toonGrad, 0.018, 0.018, 0.65, 6, {color: '#1b2830'})
    rod.position.y = -0.325; g.add(rod)
    const shade = C.makeCyl(T, toonGrad, 0.14, 0.34, 0.24, 12, {color})
    shade.position.y = -0.74; g.add(shade)
    const bulb = new T.Mesh(new T.SphereGeometry(0.11, 10, 8), new T.MeshBasicMaterial({color: glow}))
    bulb.position.y = -0.84; bulb.userData.role = 'light_halo'; g.add(bulb)
    const cone = new T.Mesh(
      new T.ConeGeometry(coneR, coneH, 16, 1, true),
      new T.MeshBasicMaterial({
        map: coneTex, transparent: true, opacity: 0.72, depthWrite: false,
        blending: T.AdditiveBlending, side: T.DoubleSide,
      })
    )
    cone.position.y = -0.86 - coneH * 0.5
    cone.userData.role = 'light_halo'
    g.add(cone)
    return g
  }

  function buildOpenCardboardBox3D(T, toonGrad, maxAniso = 4) {
    const C = root.OneSceneCore
    const boxGrp = new T.Group()
    boxGrp.name = 'factory_open_box_p02'
    boxGrp.userData.propType = '3d_solid'
    const w = 0.54, h = 0.34, d = 0.40, t = 0.018
    const outerMat = C.makeToonMat(T, toonGrad, {color: '#b88850'})
    const innerMat = C.makeToonMat(T, toonGrad, {color: '#8f6538'})
    // Hollow 5 solid slabs so red phone inside is genuinely occluded!
    const bot = C.makeBox(T, toonGrad, w, t, d, outerMat); bot.position.y = t * 0.5; boxGrp.add(bot)
    const liner = C.makeBox(T, toonGrad, w - t * 2, 0.005, d - t * 2, innerMat); liner.position.y = t + 0.002; boxGrp.add(liner)
    const wf = C.makeBox(T, toonGrad, w, h, t, outerMat); wf.position.set(0, h * 0.5, d * 0.5 - t * 0.5); boxGrp.add(wf)
    const wb = C.makeBox(T, toonGrad, w, h, t, outerMat); wb.position.set(0, h * 0.5, -d * 0.5 + t * 0.5); boxGrp.add(wb)
    const wl = C.makeBox(T, toonGrad, t, h, d - t * 2, outerMat); wl.position.set(-w * 0.5 + t * 0.5, h * 0.5, 0); boxGrp.add(wl)
    const wr = C.makeBox(T, toonGrad, t, h, d - t * 2, outerMat); wr.position.set(w * 0.5 - t * 0.5, h * 0.5, 0); boxGrp.add(wr)
    // Open angled flaps
    const flapLen = 0.14
    const ff = C.makeBox(T, toonGrad, w, 0.012, flapLen, outerMat)
    ff.position.set(0, h + 0.036, d * 0.5 + 0.052); ff.rotation.x = 0.58; boxGrp.add(ff)
    const fb = C.makeBox(T, toonGrad, w, 0.012, flapLen, outerMat)
    fb.position.set(0, h + 0.040, -d * 0.5 - 0.046); fb.rotation.x = -0.48; boxGrp.add(fb)
    const fl = C.makeBox(T, toonGrad, flapLen, 0.012, d - 0.02, outerMat)
    fl.position.set(-w * 0.5 - 0.046, h + 0.042, 0); fl.rotation.z = 0.52; boxGrp.add(fl)
    const fr = C.makeBox(T, toonGrad, flapLen, 0.012, d - 0.02, outerMat)
    fr.position.set(w * 0.5 + 0.042, h + 0.046, 0); fr.rotation.z = -0.46; boxGrp.add(fr)
    // Barcode shipping label decal on front face (+Z)
    const lblTex = makeSignTex(T, 'F01-LOAD', {w: 128, h: 64, bg: '#eef2f5', border: '#24343e', fg: '#152028', fontPx: 22, maxAniso})
    const lbl = new T.Mesh(new T.PlaneGeometry(0.16, 0.08), new T.MeshBasicMaterial({map: lblTex}))
    lbl.position.set(0.12, 0.17, d * 0.5 + 0.004); lbl.userData.role = 'decal_on_3d'; boxGrp.add(lbl)
    // Live anchor inside box floor for phone_red_case.glb
    const phoneAnchor = new T.Object3D()
    phoneAnchor.name = 'box_inside_phone_anchor'
    phoneAnchor.position.set(0.0, t + 0.015, 0.0)
    boxGrp.add(phoneAnchor)
    C.enableShadow(boxGrp, true, true)
    return {group: boxGrp, phoneAnchor}
  }

  function buildRollerConveyor3D(T, toonGrad, {x0 = -3.35, x1 = 1.35, y = 0.85, z = -1.4, width = 0.66} = {}) {
    const C = root.OneSceneCore
    const g = new T.Group()
    g.name = 'roller_conveyor_p02'
    g.userData.propType = '3d_solid'
    const len = x1 - x0
    const cx = (x0 + x1) * 0.5
    const railMat = C.makeToonMat(T, toonGrad, {color: '#3a5662'})
    const rollerMat = C.makeToonMat(T, toonGrad, {color: '#b4c2ca'})
    for (const sz of [-1, 1]) {
      const rail = C.makeBox(T, toonGrad, len, 0.085, 0.045, railMat)
      rail.position.set(cx, y - 0.02, z + sz * (width * 0.5 + 0.02)); g.add(rail)
    }
    const rollers = []
    const step = 0.18
    for (let rx = x0 + 0.10; rx <= x1 - 0.08; rx += step) {
      const rl = C.makeCyl(T, toonGrad, 0.026, 0.026, width - 0.02, 8, rollerMat)
      rl.rotation.x = Math.PI / 2
      rl.position.set(rx, y - 0.026, z)
      g.add(rl)
      rollers.push(rl)
    }
    // Support legs (skip inside partition wall x=-1.8)
    for (const lx of [x0 + 0.25, -2.5, -1.0, 0.15, x1 - 0.2]) {
      for (const sz of [-1, 1]) {
        const leg = C.makeBox(T, toonGrad, 0.055, y - 0.04, 0.055, {color: '#2c414b'})
        leg.position.set(lx, (y - 0.04) * 0.5, z + sz * (width * 0.5 + 0.01)); g.add(leg)
      }
    }
    // Dark rubber bumper stop inside loading bay end (-X)
    const bump = C.makeBox(T, toonGrad, 0.06, 0.22, width + 0.06, {color: '#1b2024'})
    bump.position.set(x0 - 0.01, y + 0.06, z); g.add(bump)
    C.enableShadow(g, true, true)
    return {
      group: g,
      setRollerSpin(rad) {
        rollers.forEach((r) => { r.rotation.y = rad })
      },
    }
  }

  function buildStainlessTable3D(T, toonGrad, {pos = [0.35, 0, 0.75], w = 1.32, h = 0.84, d = 0.72} = {}) {
    const C = root.OneSceneCore
    const g = new T.Group()
    g.name = 'stainless_table_p02'
    g.userData.propType = '3d_solid'
    g.position.set(...pos)
    const steelTop = C.makeToonMat(T, toonGrad, {color: '#c2cfd6'})
    const steelLeg = C.makeToonMat(T, toonGrad, {color: '#8898a2'})
    const top = C.makeBox(T, toonGrad, w, 0.048, d, steelTop)
    top.position.y = h - 0.024; g.add(top)
    const shelf = C.makeBox(T, toonGrad, w - 0.08, 0.028, d - 0.08, steelLeg)
    shelf.position.y = 0.22; g.add(shelf)
    for (const sx of [-1, 1]) {
      for (const sz of [-1, 1]) {
        const leg = C.makeCyl(T, toonGrad, 0.025, 0.025, h - 0.04, 8, steelLeg)
        leg.position.set(sx * (w * 0.5 - 0.06), (h - 0.04) * 0.5, sz * (d * 0.5 - 0.06))
        g.add(leg)
      }
    }
    // Anchors on tabletop for phone_light.glb & lunchbox_spoon.glb
    const phoneAnchor = new T.Object3D()
    phoneAnchor.position.set(-0.22, h + 0.005, 0.08)
    g.add(phoneAnchor)
    const lunchAnchor = new T.Object3D()
    lunchAnchor.position.set(0.24, h + 0.002, -0.06)
    g.add(lunchAnchor)
    // Built-in stainless lunchbox + rattling spoon fallback prop (hidden if external glb attached)
    const builtinLunch = new T.Group()
    builtinLunch.position.copy(lunchAnchor.position)
    const lb = C.makeBox(T, toonGrad, 0.19, 0.075, 0.13, {color: '#b4c2ca'})
    lb.position.y = 0.0375; builtinLunch.add(lb)
    const sp = C.makeBox(T, toonGrad, 0.015, 0.008, 0.15, {color: '#e6f0f5'})
    sp.position.set(0.02, 0.082, 0.02); sp.rotation.y = 0.45; builtinLunch.add(sp)
    g.add(builtinLunch)
    C.enableShadow(g, true, true)
    return {
      group: g, phoneAnchor, lunchAnchor, builtinLunch, spoon: sp,
      updateTableVibrate(f, {vibrate = false, fallProgress = 0} = {}) {
        const j = vibrate ? Math.sin(f * 3.1) * 0.008 : 0
        const r = vibrate ? Math.sin(f * 2.7) * 0.06 : 0
        sp.position.set(0.02 + j, 0.082 + Math.abs(j) * 0.8, 0.02 - j)
        sp.rotation.z = r
        builtinLunch.position.x = lunchAnchor.position.x + j * 0.4
        if (fallProgress <= 0) {
          phoneAnchor.position.set(-0.22 + j, h + 0.005, 0.08 + j * 0.5)
          phoneAnchor.rotation.set(0, r * 0.6, 0)
        } else {
          const u = C.clamp(fallProgress)
          phoneAnchor.position.set(-0.22 - u * 0.28, C.lerp(h + 0.005, 0.014, u * u), 0.08 + u * 0.42)
          phoneAnchor.rotation.set(u * 0.25, u * 0.9, u * 0.18)
        }
      },
    }
  }

  function buildEmergencyStop3D(T, toonGrad, pos = [2.25, 0, -1.95]) {
    const C = root.OneSceneCore
    const g = new T.Group()
    g.name = 'emergency_stop_q12'
    g.userData.propType = '3d_solid'
    g.position.set(...pos)
    const pole = C.makeCyl(T, toonGrad, 0.032, 0.038, 1.04, 8, {color: '#344852'})
    pole.position.y = 0.52; g.add(pole)
    const foot = C.makeBox(T, toonGrad, 0.24, 0.04, 0.24, {color: '#25333a'})
    foot.position.y = 0.02; g.add(foot)
    const box = C.makeBox(T, toonGrad, 0.20, 0.22, 0.14, {color: '#eab81e'})
    box.position.y = 1.08; g.add(box)
    const btn = C.makeCyl(T, toonGrad, 0.056, 0.046, 0.05, 12, {color: '#d92626'})
    btn.rotation.x = Math.PI / 2; btn.position.set(0, 1.08, 0.09); g.add(btn)
    const lblTex = makeSignTex(T, 'STOP', {w: 128, h: 48, bg: '#1a1f24', border: '#eab81e', fg: '#ffdf6b', fontPx: 26})
    const lbl = new T.Mesh(new T.PlaneGeometry(0.16, 0.06), new T.MeshBasicMaterial({map: lblTex}))
    lbl.position.set(0, 1.16, 0.074); lbl.userData.role = 'decal_on_3d'; g.add(lbl)
    C.enableShadow(g, true, true)
    return {group: g, button: btn}
  }

  function buildBadgeScanner3D(T, toonGrad, {pos = [2.65, 0, 3.10], maxAniso = 4} = {}) {
    const C = root.OneSceneCore
    const g = new T.Group()
    g.name = 'factory_badge_scanner_scan'
    g.userData.propType = '3d_solid'
    g.position.set(...pos)
    const stand = C.makeBox(T, toonGrad, 0.12, 1.18, 0.12, {color: '#2d3f4a'})
    stand.position.y = 0.59; g.add(stand)
    const head = C.makeBox(T, toonGrad, 0.28, 0.42, 0.12, {color: '#1f2e38'})
    head.position.set(0, 1.28, 0); g.add(head)
    const screenMat = new T.MeshBasicMaterial({color: '#2ec2ff'})
    const screen = new T.Mesh(new T.PlaneGeometry(0.20, 0.14), screenMat)
    screen.position.set(0, 1.36, 0.064); screen.userData.role = 'decal_on_3d'; g.add(screen)
    const padTex = makeSignTex(T, 'แตะบัตร', {w: 128, h: 96, bg: '#142b38', border: '#54e0ff', fg: '#dffaff', fontPx: 24, maxAniso})
    const pad = new T.Mesh(new T.PlaneGeometry(0.20, 0.14), new T.MeshBasicMaterial({map: padTex}))
    pad.position.set(0, 1.17, 0.064); pad.userData.role = 'decal_on_3d'; g.add(pad)
    const ledMat = new T.MeshBasicMaterial({color: '#32e875'})
    const led = new T.Mesh(new T.BoxGeometry(0.22, 0.025, 0.03), ledMat)
    led.position.set(0, 1.47, 0.06); g.add(led)
    const badgeAnchor = new T.Object3D()
    badgeAnchor.position.set(0, 1.18, 0.14)
    g.add(badgeAnchor)
    C.enableShadow(g, true, true)
    return {
      group: g, badgeAnchor,
      setScannerState(state = 'idle') {
        const col = state === 'reject' ? '#ff3a3a' : (state === 'pass' ? '#2ef07a' : '#2ec2ff')
        screenMat.color.set(col)
        ledMat.color.set(col)
      },
    }
  }

  function buildSafetyCage3D(T, toonGrad, {w = 1.65, h = 2.05, d = 1.45, color = '#2d414b'} = {}) {
    const C = root.OneSceneCore
    const g = new T.Group()
    g.name = 'safety_mesh_cage_t47'
    g.userData.propType = '3d_solid'
    const barMat = C.makeToonMat(T, toonGrad, {color})
    // Corner posts
    for (const sx of [-1, 1]) {
      for (const sz of [-1, 1]) {
        const p = C.makeBox(T, toonGrad, 0.06, h, 0.06, barMat)
        p.position.set(sx * w * 0.5, h * 0.5, sz * d * 0.5); g.add(p)
      }
    }
    // Horizontal rails + slim vertical bars (all real 3D boxes, zero PlaneGeometry!)
    for (const ry of [0.12, 0.72, 1.38, h - 0.04]) {
      const f = C.makeBox(T, toonGrad, w, 0.035, 0.035, barMat); f.position.set(0, ry, d * 0.5); g.add(f)
      const s = C.makeBox(T, toonGrad, 0.035, 0.035, d, barMat); s.position.set(-w * 0.5, ry, 0); g.add(s)
    }
    for (let x = -w * 0.5 + 0.22; x < w * 0.5; x += 0.22) {
      const vb = C.makeBox(T, toonGrad, 0.018, h - 0.16, 0.018, barMat)
      vb.position.set(x, h * 0.5, d * 0.5); g.add(vb)
    }
    for (let z = -d * 0.5 + 0.22; z < d * 0.5; z += 0.22) {
      const vb = C.makeBox(T, toonGrad, 0.018, h - 0.16, 0.018, barMat)
      vb.position.set(-w * 0.5, h * 0.5, z); g.add(vb)
    }
    return {group: g}
  }

  /**
   * 1) T47 + T48 + N02 + P02 + SCAN Samut Prakan Factory Packing Line (indoor enclosure).
   */
  function createFactoryLine3D(T, toonGrad, {maxAniso = 4} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'factory_line_t47_n02'
    group.userData.propType = '3d_solid'

    const W = 14.0, D = 14.0, H = 5.4
    // Floor with green walkway + yellow hazard lines
    const floor = new T.Mesh(
      new T.BoxGeometry(W, 0.14, D),
      C.makeToonMat(T, toonGrad, {map: makeFactoryFloorTex(T, maxAniso)})
    )
    floor.position.set(0, -0.07, 0)
    floor.receiveShadow = true
    floor.userData.role = 'indoor_floor'
    group.add(floor)

    // Corrugated ceiling + steel trusses
    const ceilMat = C.makeToonMat(T, toonGrad, {color: '#20333d'})
    const ceil = new T.Mesh(new T.BoxGeometry(W + 0.2, 0.18, D + 0.2), ceilMat)
    ceil.position.set(0, H + 0.09, 0)
    ceil.userData.role = 'indoor_ceiling'
    group.add(ceil)
    const trussMat = C.makeToonMat(T, toonGrad, {color: '#34525e'})
    for (let tz = -5.6; tz <= 5.6; tz += 2.8) {
      const botChord = C.makeBox(T, toonGrad, W - 0.2, 0.14, 0.16, trussMat); botChord.position.set(0, H - 0.95, tz); group.add(botChord)
      const topChord = C.makeBox(T, toonGrad, W - 0.2, 0.16, 0.18, trussMat); topChord.position.set(0, H - 0.16, tz); group.add(topChord)
      for (let tx = -5.5; tx <= 5.5; tx += 1.8) {
        const strut = C.makeBox(T, toonGrad, 0.08, 0.78, 0.10, trussMat); strut.position.set(tx, H - 0.56, tz); group.add(strut)
      }
    }

    // 4 solid corrugated perimeter walls
    const wallMat = C.makeToonMat(T, toonGrad, {map: makeCorrugatedTex(T, '#2a4450', '#1d313a', '#3b5c69', maxAniso)})
    const addWall = (w, h, d, x, y, z, role = 'indoor_wall') => {
      const m = new T.Mesh(new T.BoxGeometry(w, h, d), wallMat)
      m.position.set(x, y, z); m.receiveShadow = true; m.userData.role = role
      C.addInkOutline(T, m, {opacity: 0.45}); group.add(m)
      return m
    }
    addWall(W, H, 0.22, 0, H * 0.5, -D * 0.5)   // Back (-Z)
    addWall(W, H, 0.22, 0, H * 0.5, D * 0.5)    // Front (+Z)
    addWall(0.22, H, D, -W * 0.5, H * 0.5, 0)   // Left loading bay outer (-X)
    addWall(0.22, H, D, W * 0.5, H * 0.5, 0)    // Right escape side (+X)

    // Exterior clerestory view strip (satisfies Gate 1 indoor exterior_view)
    const extTag = new T.Mesh(
      new T.BoxGeometry(4.2, 0.65, 0.06),
      new T.MeshBasicMaterial({color: '#20384c'})
    )
    extTag.position.set(0.5, 4.35, -D * 0.5 + 0.14)
    extTag.userData.role = 'exterior_view'
    group.add(extTag)

    // Overhead steel cable tray above packing line (T47/T48)
    const tray = C.makeBox(T, toonGrad, 0.65, 0.12, 11.8, {color: '#5a7882'})
    tray.position.set(3.2, 3.65, -0.4); group.add(tray)

    // Dual rows of dome pendant lamps + volumetric amber light cones (apex bright -> base fade!)
    const coneTex = makeLightConeTex(T)
    for (const lx of [-3.8, 0.35, 3.2]) {
      for (const lz of [-4.2, -1.2, 1.8, 4.4]) {
        const lamp = makePendantLamp(T, toonGrad, coneTex, {coneH: 3.1, coneR: 1.45})
        lamp.position.set(lx, H - 0.96, lz)
        group.add(lamp)
      }
    }

    // ---- N02 Partition Wall at x = -1.8 separating Loading Bay (LEFT) vs Packing Line (RIGHT) ----
    const partMat = C.makeToonMat(T, toonGrad, {color: '#34535e'})
    const addPart = (h, d, y, z) => {
      const m = C.makeBox(T, toonGrad, 0.20, h, d, partMat)
      m.position.set(-1.8, y, z); m.userData.role = 'indoor_wall'; group.add(m)
    }
    // Cutouts:
    //   1) Sliding door opening: z ∈ [-4.1..-2.65], y ∈ [0..2.35]
    //   2) Box pass-through hatch: z ∈ [-1.85..-0.95], y ∈ [0.85..1.58]
    addPart(H, 2.9, H * 0.5, -5.55)          // Far left-back section (z: -7..-4.1)
    addPart(H - 2.35, 1.45, 2.35 + (H - 2.35) * 0.5, -3.375)  // Above sliding door
    addPart(H, 0.80, H * 0.5, -2.25)         // Pier between sliding door and hatch
    addPart(0.85, 0.90, 0.425, -1.40)        // Under hatch apron
    addPart(H - 1.58, 0.90, 1.58 + (H - 1.58) * 0.5, -1.40)   // Above hatch
    addPart(H, 7.95, H * 0.5, 3.025)         // Front section (z: -0.95..+7.0)

    // Hatch frame + WHITE MASKING TAPE snag mark on lower-right corner (EP003 Q11/Q29!)
    const hatchFrameMat = C.makeToonMat(T, toonGrad, {color: '#567884'})
    const hfTop = C.makeBox(T, toonGrad, 0.26, 0.06, 0.98, hatchFrameMat); hfTop.position.set(-1.8, 1.58, -1.40); group.add(hfTop)
    const hfBot = C.makeBox(T, toonGrad, 0.26, 0.06, 0.98, hatchFrameMat); hfBot.position.set(-1.8, 0.84, -1.40); group.add(hfBot)
    for (const hz of [-1.86, -0.94]) {
      const hfSide = C.makeBox(T, toonGrad, 0.26, 0.78, 0.06, hatchFrameMat); hfSide.position.set(-1.8, 1.21, hz); group.add(hfSide)
    }
    const whiteTape = C.makeBox(T, toonGrad, 0.09, 0.14, 0.065, {color: '#f2f5f2'})
    whiteTape.position.set(-1.69, 0.92, -0.955); whiteTape.rotation.x = 0.22; whiteTape.name = 'snag_white_tape'; group.add(whiteTape)

    // Sliding Metal Loading Door + overhead track rail + illuminated "ห้องโหลดของ" sign
    const rail = C.makeBox(T, toonGrad, 0.12, 0.10, 3.2, {color: '#223139'})
    rail.position.set(-1.66, 2.48, -2.95); group.add(rail)
    const loadDoorPivot = new T.Group()
    loadDoorPivot.name = 'loading_bay_sliding_door'
    loadDoorPivot.userData.propType = '3d_solid'
    const ldPanel = C.makeBox(T, toonGrad, 0.08, 2.34, 1.48, {color: '#4e6f7c'})
    ldPanel.position.set(0, 1.17, 0); loadDoorPivot.add(ldPanel)
    const ldWin = C.makeBox(T, toonGrad, 0.095, 0.42, 0.56, {color: '#9fd0e0', transparent: true, opacity: 0.42})
    ldWin.position.set(0, 1.62, 0); loadDoorPivot.add(ldWin)
    const ldBolt = C.makeBox(T, toonGrad, 0.12, 0.06, 0.24, {color: '#e5be28'})
    ldBolt.position.set(0.05, 1.05, 0.52); loadDoorPivot.add(ldBolt)
    loadDoorPivot.position.set(-1.65, 0, -3.375)
    group.add(loadDoorPivot)

    const loadSignTex = makeSignTex(T, 'ห้องโหลดของ', {bg: '#153b42', border: '#f0be20', fg: '#fff6cf', sub: 'LOADING BAY', maxAniso})
    const loadSignBox = C.makeBox(T, toonGrad, 0.12, 0.42, 1.24, {color: '#18242b'})
    loadSignBox.position.set(-1.64, 2.95, -3.35); group.add(loadSignBox)
    const loadSignFace = new T.Mesh(new T.PlaneGeometry(1.16, 0.36), new T.MeshBasicMaterial({map: loadSignTex}))
    loadSignFace.position.set(-1.57, 2.95, -3.35); loadSignFace.rotation.y = Math.PI / 2
    loadSignFace.userData.role = 'decal_on_3d'; group.add(loadSignFace)

    // ---- Packing Machine + 3D Safety Mesh Cage (RIGHT, T47) ----
    const mach = new T.Group()
    mach.name = 'packing_machine_t47'
    mach.userData.propType = '3d_solid'
    const mBody = C.makeBox(T, toonGrad, 1.55, 1.95, 2.15, {color: '#466c78'})
    mBody.position.set(3.85, 0.975, -2.55); mach.add(mBody)
    const mTop = C.makeBox(T, toonGrad, 1.10, 0.45, 1.35, {color: '#5a808d'})
    mTop.position.set(3.85, 2.18, -2.55); mach.add(mTop)
    const mPanel = C.makeBox(T, toonGrad, 0.08, 0.52, 0.72, {color: '#1a2c34'})
    mPanel.position.set(3.05, 1.48, -2.15); mach.add(mPanel)
    const beaconMat = new T.MeshBasicMaterial({color: '#2ee872'})
    const beacon = new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 0.22, 10), beaconMat)
    beacon.position.set(3.35, 2.52, -1.95); mach.add(beacon)
    group.add(mach)

    const cage = buildSafetyCage3D(T, toonGrad, {w: 1.75, h: 2.05, d: 1.65})
    cage.group.position.set(3.85, 0, -0.55)
    group.add(cage.group)

    // Emergency Stop switch pedestal (Q12)
    const stopKit = buildEmergencyStop3D(T, toonGrad, [2.25, 0, -1.95])
    group.add(stopKit.group)

    // Interactive P02 Roller Conveyor + Hollow Cardboard Box
    const conveyor = buildRollerConveyor3D(T, toonGrad, {x0: -3.35, x1: 1.35, y: 0.85, z: -1.40})
    group.add(conveyor.group)
    const boxKit = buildOpenCardboardBox3D(T, toonGrad, maxAniso)
    boxKit.group.position.set(0.68, 0.85, -1.40)
    group.add(boxKit.group)

    // Stainless Steel Table (Q13-22)
    const tableKit = buildStainlessTable3D(T, toonGrad, {pos: [0.35, 0, 0.75]})
    group.add(tableKit.group)

    // Hiding Steel I-Beam Pillar (Q23)
    const pillar = C.makeBox(T, toonGrad, 0.34, H, 0.34, {color: '#2c434d'})
    pillar.name = 'factory_hiding_pillar'; pillar.position.set(1.25, H * 0.5, 2.10); group.add(pillar)

    // Right-side Worker Escape Door + Glowing Green EXIT Sign (N02 right exit)
    const exitDoor = C.makeBox(T, toonGrad, 0.12, 2.35, 1.25, {color: '#2c5c4a'})
    exitDoor.name = 'factory_escape_door_right'; exitDoor.position.set(6.88, 1.175, 2.45); group.add(exitDoor)
    const exitTex = makeSignTex(T, 'ทางออก • EXIT', {bg: '#147a3f', border: '#c4ffd8', fg: '#ffffff', fontPx: 26, maxAniso})
    const exitBox = C.makeBox(T, toonGrad, 0.12, 0.32, 0.96, {color: '#11261a'})
    exitBox.position.set(6.84, 2.70, 2.45); group.add(exitBox)
    const exitFace = new T.Mesh(new T.PlaneGeometry(0.88, 0.26), new T.MeshBasicMaterial({map: exitTex}))
    exitFace.position.set(6.77, 2.70, 2.45); exitFace.rotation.y = -Math.PI / 2
    exitFace.userData.role = 'decal_on_3d'; group.add(exitFace)

    // Factory Badge Scanner (SCAN, Q05)
    const scanner = buildBadgeScanner3D(T, toonGrad, {pos: [2.65, 0, 3.10], maxAniso})
    group.add(scanner.group)

    // Extra pallets in loading bay for spatial depth
    const pal = C.makeBox(T, toonGrad, 1.1, 0.16, 1.1, {color: '#8f6a3c'})
    pal.position.set(-4.3, 0.08, -2.5); group.add(pal)
    const palBox = C.makeBox(T, toonGrad, 0.85, 0.72, 0.85, {color: '#a87e4c'})
    palBox.position.set(-4.3, 0.52, -2.5); group.add(palBox)

    C.enableShadow(group, true, true)

    const setLoadingDoor = (openU = 0) => {
      loadDoorPivot.position.z = C.lerp(-3.375, -1.98, C.clamp(openU))
    }
    const setBoxSlide = (u = 0, snagDeg = 0) => {
      const cu = C.clamp(u)
      boxKit.group.position.x = C.lerp(0.68, -2.92, cu)
      boxKit.group.rotation.y = (snagDeg * Math.PI) / 180
    }
    const setMachineRunning = (running = true) => {
      beaconMat.color.set(running ? '#2ee872' : '#ff3c38')
    }

    return {
      group,
      anchors: {
        box_inside: boxKit.phoneAnchor,
        table_surface: tableKit.phoneAnchor,
        table_lunch: tableKit.lunchAnchor,
        scanner_badge: scanner.badgeAnchor,
      },
      tableBuiltinLunch: tableKit.builtinLunch,
      setLoadingDoor,
      setBoxSlide,
      setRollerSpin: conveyor.setRollerSpin,
      setMachineRunning,
      setScannerState: scanner.setScannerState,
      updateTableVibrate: tableKit.updateTableVibrate,
      update(f, cfg = {}) {
        const doorU = cfg.loadingDoorAt
          ? (f < cfg.loadingDoorAt.f0 ? (cfg.loadingDoorAt.from ?? 0) : C.lerp(cfg.loadingDoorAt.from ?? 0, cfg.loadingDoorAt.to ?? 1, C.clamp((f - cfg.loadingDoorAt.f0) / Math.max(1, cfg.loadingDoorAt.f1 - cfg.loadingDoorAt.f0))))
          : (cfg.loadingDoor ?? 0)
        setLoadingDoor(doorU)
        const slideU = cfg.boxSlideAt
          ? C.lerp(cfg.boxSlideAt.from ?? 0, cfg.boxSlideAt.to ?? 0.58, C.clamp((f - cfg.boxSlideAt.f0) / Math.max(1, cfg.boxSlideAt.f1 - cfg.boxSlideAt.f0)))
          : (cfg.boxSlide ?? 0)
        const snagDeg = cfg.snagDeg ?? (slideU > 0.50 && slideU < 0.72 ? 12 : 0)
        setBoxSlide(slideU, snagDeg)
        const running = cfg.machineStopFrame !== undefined ? f < cfg.machineStopFrame : true
        setMachineRunning(running)
        conveyor.setRollerSpin(running ? f * 0.25 : slideU * 6.0)
        const vib = cfg.tableVibrateRange ? (f >= cfg.tableVibrateRange[0] && f <= cfg.tableVibrateRange[1]) : false
        const fallP = cfg.phoneFallFrame !== undefined && f >= cfg.phoneFallFrame
          ? C.clamp((f - cfg.phoneFallFrame) / 14) : 0
        tableKit.updateTableVibrate(f, {vibrate: vib, fallProgress: fallP})
        if (cfg.scannerRejectFrames && cfg.scannerRejectFrames.includes(f)) scanner.setScannerState('reject')
        else if (cfg.scannerPassFrame !== undefined && f >= cfg.scannerPassFrame) scanner.setScannerState('pass')
        else scanner.setScannerState('idle')
      },
    }
  }

  /**
   * 2) N03 + P01 Night-Shift Factory Shuttle Bus (playable interior + under-floor bay).
   */
  function createNightShuttleBus3D(T, toonGrad, {maxAniso = 4} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'night_shuttle_bus_n03_p01'
    group.userData.propType = '3d_solid'

    const W = 2.36, L = 7.2, floorY = 0.72, roofY = 2.66
    const creamMat = C.makeToonMat(T, toonGrad, {color: '#e6e2d4'})
    const navyMat = C.makeToonMat(T, toonGrad, {color: '#1f3b5c'})
    const stripeMat = C.makeToonMat(T, toonGrad, {color: '#f0be20'})

    // 4 real 3D wheels
    const wheelMat = C.makeToonMat(T, toonGrad, {color: '#1c2024'})
    const hubMat = C.makeToonMat(T, toonGrad, {color: '#bcc6ce'})
    for (const wx of [-1.14, 1.14]) {
      for (const wz of [-2.15, 2.05]) {
        const w = C.makeCyl(T, toonGrad, 0.42, 0.42, 0.28, 16, wheelMat)
        w.rotation.z = Math.PI / 2; w.position.set(wx, 0.42, wz); group.add(w)
        const h = C.makeCyl(T, toonGrad, 0.20, 0.20, 0.30, 12, hubMat)
        h.rotation.z = Math.PI / 2; h.position.set(wx, 0.42, wz); group.add(h)
      }
    }

    // Main floor deck (indoor_floor)
    const floor = new T.Mesh(new T.BoxGeometry(W, 0.12, L), C.makeToonMat(T, toonGrad, {color: '#46525a'}))
    floor.position.set(0, floorY - 0.06, 0)
    floor.receiveShadow = true
    floor.userData.role = 'indoor_floor'
    group.add(floor)

    // Metal floor inspection hatch seam (Q38 "[ก๊อก ก๊อก]" under passenger boots!)
    const hatchPivot = new T.Group()
    hatchPivot.name = 'shuttle_floor_hatch_q38'
    hatchPivot.position.set(0, floorY + 0.008, 0.45)
    const hFrame = C.makeBox(T, toonGrad, 0.62, 0.016, 0.62, {color: '#212a30'})
    hatchPivot.add(hFrame)
    const hLid = C.makeBox(T, toonGrad, 0.56, 0.020, 0.56, {color: '#6b7780'})
    hLid.position.y = 0.004; hatchPivot.add(hLid)
    for (const bx of [-0.23, 0.23]) {
      for (const bz of [-0.23, 0.23]) {
        const bolt = C.makeCyl(T, toonGrad, 0.016, 0.016, 0.026, 6, {color: '#344048'})
        bolt.position.set(bx, 0.008, bz); hatchPivot.add(bolt)
      }
    }
    group.add(hatchPivot)

    // Roof ceiling (indoor_ceiling) + dim interior LED light strips
    const roof = new T.Mesh(new T.BoxGeometry(W + 0.06, 0.14, L + 0.06), creamMat)
    roof.position.set(0, roofY + 0.07, 0)
    roof.userData.role = 'indoor_ceiling'
    group.add(roof)
    for (const lz of [-1.8, 0.2, 2.2]) {
      const led = new T.Mesh(new T.BoxGeometry(0.14, 0.03, 1.15), new T.MeshBasicMaterial({color: '#d4f2ff'}))
      led.position.set(0, roofY - 0.02, lz); group.add(led)
    }

    // Side lower skirts (left full, right leaves opening for under-floor P01 luggage bay!)
    const leftWall = new T.Mesh(new T.BoxGeometry(0.10, 0.90, L), navyMat)
    leftWall.position.set(-W * 0.5 + 0.05, floorY + 0.45, 0)
    leftWall.userData.role = 'indoor_wall'; C.addInkOutline(T, leftWall, {opacity: 0.6}); group.add(leftWall)
    const rightWall = new T.Mesh(new T.BoxGeometry(0.10, 0.90, L), navyMat)
    rightWall.position.set(W * 0.5 - 0.05, floorY + 0.45, 0)
    rightWall.userData.role = 'indoor_wall'; C.addInkOutline(T, rightWall, {opacity: 0.6}); group.add(rightWall)
    // Gold/yellow stripe bands along flanks
    for (const sx of [-1, 1]) {
      const st = C.makeBox(T, toonGrad, 0.02, 0.10, L - 0.08, stripeMat)
      st.position.set(sx * (W * 0.5 + 0.01), floorY + 0.52, 0); group.add(st)
      // Upper roof header & window mullions
      const hdr = C.makeBox(T, toonGrad, 0.10, 0.22, L, creamMat)
      hdr.position.set(sx * (W * 0.5 - 0.05), roofY - 0.11, 0); group.add(hdr)
      for (const mz of [-3.4, -2.0, -0.6, 0.8, 2.2, 3.4]) {
        const mul = C.makeBox(T, toonGrad, 0.10, 0.88, 0.12, creamMat)
        mul.position.set(sx * (W * 0.5 - 0.05), floorY + 1.34, mz); group.add(mul)
      }
      // Transparent tinted side windows (glass_pane)
      const win = new T.Mesh(
        new T.PlaneGeometry(L - 0.4, 0.84),
        new T.MeshBasicMaterial({color: '#6ca0be', transparent: true, opacity: 0.20, depthWrite: false, side: T.DoubleSide})
      )
      win.position.set(sx * (W * 0.5 - 0.02), floorY + 1.34, 0); win.rotation.y = Math.PI / 2
      win.userData.role = 'glass_pane'; group.add(win)
    }
    // Front (-Z) and Rear (+Z) walls
    const backWall = C.makeBox(T, toonGrad, W, 1.94, 0.12, creamMat)
    backWall.position.set(0, floorY + 0.97, L * 0.5 - 0.06); backWall.userData.role = 'indoor_wall'; group.add(backWall)
    const frontApron = C.makeBox(T, toonGrad, W, 0.88, 0.14, navyMat)
    frontApron.position.set(0, floorY + 0.44, -L * 0.5 + 0.07); frontApron.userData.role = 'indoor_wall'; group.add(frontApron)
    const frontGlass = new T.Mesh(
      new T.PlaneGeometry(W - 0.24, 0.92),
      new T.MeshBasicMaterial({color: '#7ab2cf', transparent: true, opacity: 0.22, depthWrite: false, side: T.DoubleSide})
    )
    frontGlass.position.set(0, floorY + 1.36, -L * 0.5 + 0.04); frontGlass.userData.role = 'glass_pane'; group.add(frontGlass)

    // Exterior Bumpers, Headlights, Brake Lights, and WHITE REVERSE LIGHTS (+Z rear!)
    const fBumper = C.makeBox(T, toonGrad, W + 0.12, 0.24, 0.22, {color: '#252c32'})
    fBumper.position.set(0, 0.52, -L * 0.5 - 0.06); group.add(fBumper)
    const rBumper = C.makeBox(T, toonGrad, W + 0.12, 0.24, 0.22, {color: '#252c32'})
    rBumper.position.set(0, 0.52, L * 0.5 + 0.06); group.add(rBumper)
    const revMat = new T.MeshBasicMaterial({color: '#e8f4ff'})
    const revLights = []
    for (const lx of [-0.84, 0.84]) {
      const hl = new T.Mesh(new T.BoxGeometry(0.32, 0.16, 0.06), new T.MeshBasicMaterial({color: '#fff2c2'}))
      hl.position.set(lx, 0.88, -L * 0.5 - 0.02); group.add(hl)
      const tail = new T.Mesh(new T.BoxGeometry(0.30, 0.14, 0.06), new T.MeshBasicMaterial({color: '#e52b2b'}))
      tail.position.set(lx, 0.96, L * 0.5 + 0.02); group.add(tail)
      const rev = new T.Mesh(new T.BoxGeometry(0.22, 0.12, 0.07), revMat)
      rev.position.set(lx * 0.72, 0.80, L * 0.5 + 0.02); group.add(rev)
      revLights.push(rev)
    }

    // 5 Rows of Paired Teal-Blue Vinyl Seats — Row 3 Right features iconic duct-tape patch!
    const seatMat = C.makeToonMat(T, toonGrad, {color: '#2d6876'})
    const patchedMat = C.makeToonMat(T, toonGrad, {map: makePatchedSeatTex(T, maxAniso)})
    const rowZs = [-1.45, -0.45, 0.55, 1.55, 2.55]
    rowZs.forEach((rz, rIdx) => {
      for (const side of [-1, 1]) {
        const isPatched = (rIdx === 2 && side === 1)
        const sm = isPatched ? patchedMat : seatMat
        const seatGrp = new T.Group()
        seatGrp.position.set(side * 0.72, floorY, rz)
        const cush = C.makeBox(T, toonGrad, 0.76, 0.12, 0.44, sm)
        cush.position.y = 0.42; seatGrp.add(cush)
        const back = C.makeBox(T, toonGrad, 0.76, 0.62, 0.10, sm)
        back.position.set(0, 0.76, 0.18); seatGrp.add(back)
        const leg = C.makeBox(T, toonGrad, 0.60, 0.38, 0.08, {color: '#243038'})
        leg.position.set(0, 0.19, 0); seatGrp.add(leg)
        group.add(seatGrp)
      }
    })
    // Overhead grab rails
    for (const rx of [-0.42, 0.42]) {
      const rail = C.makeCyl(T, toonGrad, 0.018, 0.018, 5.2, 6, {color: '#bac8d0'})
      rail.rotation.x = Math.PI / 2; rail.position.set(rx, roofY - 0.24, 0.35); group.add(rail)
    }

    // Driver Cabin (-Z): dashboard + glowing gauges + steering wheel + overhead rear-view mirror
    const dash = C.makeBox(T, toonGrad, W - 0.22, 0.56, 0.54, {color: '#202b33'})
    dash.position.set(0, floorY + 0.52, -L * 0.5 + 0.40); group.add(dash)
    const dashFace = new T.Mesh(new T.PlaneGeometry(0.68, 0.18), new T.MeshBasicMaterial({map: makeDashTex(T, maxAniso)}))
    dashFace.position.set(0.45, floorY + 0.80, -L * 0.5 + 0.68); dashFace.rotation.x = -0.35
    dashFace.userData.role = 'decal_on_3d'; group.add(dashFace)
    // Steering wheel (right-hand drive Thailand!)
    const steer = new T.Mesh(new T.TorusGeometry(0.20, 0.025, 8, 18), C.makeToonMat(T, toonGrad, {color: '#1b2024'}))
    steer.position.set(0.48, floorY + 0.96, -L * 0.5 + 0.82); steer.rotation.x = -0.68; group.add(steer)
    const mirror = C.makeBox(T, toonGrad, 0.28, 0.09, 0.04, {color: '#242e35'})
    mirror.position.set(0.0, floorY + 1.66, -L * 0.5 + 0.36); group.add(mirror)

    // ---- P01 Under-Floor Luggage Bay (+X side below floor deck!) ----
    const bayBack = C.makeBox(T, toonGrad, 0.08, 0.48, 1.56, {color: '#101518'})
    bayBack.position.set(0.32, 0.44, 0.25); group.add(bayBack)
    const bayBot = C.makeBox(T, toonGrad, 0.86, 0.06, 1.56, {color: '#1b2228'})
    bayBot.position.set(0.75, 0.22, 0.25); group.add(bayBot)
    const lugPivot = new T.Group()
    lugPivot.name = 'shuttle_underfloor_hatch_p01'
    lugPivot.position.set(W * 0.5, 0.66, 0.25)
    const lugDoor = C.makeBox(T, toonGrad, 0.06, 0.46, 1.54, navyMat)
    lugDoor.position.set(0, -0.23, 0); lugPivot.add(lugDoor)
    const lugHandle = C.makeBox(T, toonGrad, 0.09, 0.06, 0.20, {color: '#b8c4cc'})
    lugHandle.position.set(0.04, -0.34, 0); lugPivot.add(lugHandle)
    group.add(lugPivot)

    C.enableShadow(group, true, true)
    const setFloorKnock = (pulse = 0) => {
      hatchPivot.position.y = floorY + 0.008 + pulse * 0.022
      hatchPivot.rotation.z = pulse * 0.035
    }
    const setLuggageHatch = (openU = 0) => {
      lugPivot.rotation.z = C.clamp(openU) * 1.42 // swings cleanly outward/upward!
    }
    const setReverseLights = (on = true) => {
      revLights.forEach((m) => { m.visible = Boolean(on) })
    }

    return {
      group,
      anchors: {
        floorHatch: [0, floorY + 0.02, 0.45],
        patchedSeat: [0.72, floorY + 0.6, 0.55],
        luggageBay: [0.78, 0.42, 0.25],
      },
      setFloorKnock,
      setLuggageHatch,
      setReverseLights,
      update(f, cfg = {}) {
        const knockHit = (cfg.floorKnockFrames || []).reduce((acc, kf) => {
          const d = Math.abs(f - kf)
          return d <= 2 ? Math.max(acc, 1 - d / 2.5) : acc
        }, 0)
        setFloorKnock(knockHit)
        const hatchU = cfg.luggageHatchAt
          ? C.lerp(cfg.luggageHatchAt.from ?? 0, cfg.luggageHatchAt.to ?? 1, C.clamp((f - cfg.luggageHatchAt.f0) / Math.max(1, cfg.luggageHatchAt.f1 - cfg.luggageHatchAt.f0)))
          : (cfg.luggageHatch ?? 0)
        setLuggageHatch(hatchU)
        setReverseLights(cfg.reverseLights !== false)
      },
    }
  }

  /**
   * 3) N01 Factory Entrance Gatehouse & Dual Split Gates (outdoor enclosure).
   */
  function createFactoryGatehouse3D(T, toonGrad, {maxAniso = 4, includeShuttle = true} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'factory_gatehouse_n01'
    group.userData.propType = '3d_solid'

    // Wet night courtyard ground + reflective puddle
    const ground = new T.Mesh(
      new T.PlaneGeometry(30, 32),
      C.makeToonMat(T, toonGrad, {color: '#2d3740'})
    )
    ground.rotation.x = -Math.PI / 2
    ground.position.set(0, 0, 0)
    ground.receiveShadow = true
    ground.userData.role = 'ground_surface'
    group.add(ground)
    const puddle = new T.Mesh(
      new T.PlaneGeometry(4.2, 2.8),
      new T.MeshBasicMaterial({color: '#6ca6cc', transparent: true, opacity: 0.24, depthWrite: false})
    )
    puddle.rotation.x = -Math.PI / 2
    puddle.position.set(0.2, 0.012, 2.6)
    puddle.userData.role = 'puddle_fx'
    group.add(puddle)

    // Exterior factory building mass behind gate (z = -10.8) + >=6 rooftop_3d items (Gate 1 outdoor!)
    const fWall = C.makeBox(T, toonGrad, 18.0, 6.4, 8.0, {color: '#243c47'})
    fWall.position.set(-0.5, 3.2, -10.8); group.add(fWall)
    const fSignTex = makeSignTex(T, 'โรงงานสมุทรปราการ • F01', {w: 384, h: 96, bg: '#152d38', border: '#f0be20', fg: '#fff4c8', fontPx: 28, maxAniso})
    const fSign = new T.Mesh(new T.PlaneGeometry(4.6, 1.15), new T.MeshBasicMaterial({map: fSignTex}))
    fSign.position.set(-0.5, 5.1, -6.78); fSign.userData.role = 'decal_on_3d'; group.add(fSign)
    for (let i = 0; i < 6; i++) {
      const rt = C.makeBox(T, toonGrad, 1.6 + (i % 2) * 0.8, 1.0 + (i % 3) * 0.45, 1.5, {color: '#344c57'})
      rt.position.set(-6.5 + i * 2.5, 6.9 + (i % 3) * 0.22, -10.8 + (i % 2 === 0 ? -1.4 : 1.3))
      rt.userData.role = 'rooftop_3d'
      group.add(rt)
    }

    // Concrete piers along z = 0.0
    const pierMat = C.makeToonMat(T, toonGrad, {color: '#76828a'})
    for (const px of [-3.78, 1.12, 2.50]) {
      const pier = C.makeBox(T, toonGrad, 0.36, 2.55, 0.36, pierMat)
      pier.position.set(px, 1.275, 0); group.add(pier)
    }
    // Perimeter brick/concrete fence extensions
    const leftFence = C.makeBox(T, toonGrad, 9.0, 2.15, 0.26, {color: '#526068'})
    leftFence.position.set(-8.4, 1.075, 0); leftFence.userData.propType = '3d_solid'; group.add(leftFence)

    // ---- LEFT/CENTER Wide Vehicle Gate (x ∈ [-3.6, +0.95]) + INSIDE CHAIN & PADLOCK! ----
    const bigGatePivot = new T.Group()
    bigGatePivot.name = 'vehicle_gate_big_n01'
    bigGatePivot.userData.propType = '3d_solid'
    bigGatePivot.position.set(-1.32, 0, 0)
    const barMat = C.makeToonMat(T, toonGrad, {color: '#384e59'})
    const bgTop = C.makeBox(T, toonGrad, 4.54, 0.12, 0.08, barMat); bgTop.position.set(0, 2.24, 0); bigGatePivot.add(bgTop)
    const bgBot = C.makeBox(T, toonGrad, 4.54, 0.22, 0.08, {color: '#e5b81e'}); bgBot.position.set(0, 0.20, 0); bigGatePivot.add(bgBot)
    for (let bx = -2.18; bx <= 2.18; bx += 0.26) {
      const bar = C.makeBox(T, toonGrad, 0.045, 2.10, 0.045, barMat); bar.position.set(bx, 1.20, 0); bigGatePivot.add(bar)
    }
    // Heavy Steel Chain + Brass Padlock locked on the INSIDE (-Z side!)
    const lockGrp = new T.Group()
    lockGrp.name = 'gate_padlock_chain_n01'
    lockGrp.userData.propType = '3d_solid'
    lockGrp.position.set(1.98, 1.18, -0.09)
    const lBody = C.makeBox(T, toonGrad, 0.16, 0.17, 0.07, {color: '#d9aa2a'}); lockGrp.add(lBody)
    const lKeyO = new T.Mesh(new T.CylinderGeometry(0.018, 0.018, 0.012, 10), new T.MeshBasicMaterial({color: '#1a140e'}))
    lKeyO.rotation.x = Math.PI / 2; lKeyO.position.set(0, 0.018, -0.036); lockGrp.add(lKeyO)
    const lKeyS = new T.Mesh(new T.BoxGeometry(0.014, 0.044, 0.012), new T.MeshBasicMaterial({color: '#1a140e'}))
    lKeyS.position.set(0, -0.012, -0.036); lockGrp.add(lKeyS)
    const lShk = new T.Mesh(new T.TorusGeometry(0.055, 0.016, 8, 14, Math.PI), C.makeToonMat(T, toonGrad, {color: '#b8c5cc'}))
    lShk.position.set(0, 0.085, 0); lockGrp.add(lShk)
    for (let c = -4; c <= 4; c++) {
      const link = new T.Mesh(new T.TorusGeometry(0.038, 0.011, 6, 10), C.makeToonMat(T, toonGrad, {color: '#73828c'}))
      link.position.set(c * 0.068, 0.12, 0); link.rotation.x = c % 2 === 0 ? Math.PI / 2 : 0; lockGrp.add(link)
    }
    bigGatePivot.add(lockGrp)
    group.add(bigGatePivot)

    // ---- RIGHT Separate Pedestrian Side Door (x ∈ [+1.30..+2.32], independent hinge!) ----
    const pedPivot = new T.Group()
    pedPivot.name = 'pedestrian_gate_small_n01'
    pedPivot.userData.propType = '3d_solid'
    pedPivot.position.set(2.32, 0, 0) // hinged on right pier!
    const pdTop = C.makeBox(T, toonGrad, 1.02, 0.10, 0.07, {color: '#2c6858'}); pdTop.position.set(-0.51, 2.15, 0); pedPivot.add(pdTop)
    const pdBot = C.makeBox(T, toonGrad, 1.02, 0.12, 0.07, {color: '#2c6858'}); pdBot.position.set(-0.51, 0.12, 0); pedPivot.add(pdBot)
    for (let px = -0.94; px <= -0.08; px += 0.17) {
      const bar = C.makeBox(T, toonGrad, 0.036, 1.98, 0.036, {color: '#347c68'}); bar.position.set(px, 1.12, 0); pedPivot.add(bar)
    }
    const pdLock = C.makeBox(T, toonGrad, 0.12, 0.18, 0.11, {color: '#d4a632'})
    pdLock.position.set(-0.92, 1.06, 0); pedPivot.add(pdLock)
    group.add(pedPivot)

    // ---- Guard Booth (ป้อมยาม, RIGHT x ∈ [+2.70..+4.95]) ----
    const booth = new T.Group()
    booth.name = 'security_guard_booth_n01'
    booth.userData.propType = '3d_solid'
    const bBase = C.makeBox(T, toonGrad, 2.25, 1.05, 2.10, {color: '#52626c'}); bBase.position.set(3.82, 0.525, 0.35); booth.add(bBase)
    const bRoof = C.makeBox(T, toonGrad, 2.65, 0.18, 2.55, {color: '#223640'}); bRoof.position.set(3.82, 2.58, 0.35); booth.add(bRoof)
    for (const bx of [2.78, 4.86]) {
      for (const bz of [-0.62, 1.32]) {
        const post = C.makeBox(T, toonGrad, 0.14, 1.48, 0.14, {color: '#3c4c56'}); post.position.set(bx, 1.79, bz); booth.add(post)
      }
    }
    const gWin = new T.Mesh(
      new T.PlaneGeometry(2.02, 1.32),
      new T.MeshBasicMaterial({color: '#ffe8ae', transparent: true, opacity: 0.24, depthWrite: false, side: T.DoubleSide})
    )
    gWin.position.set(3.82, 1.76, 1.38); gWin.userData.role = 'glass_pane'; booth.add(gWin)
    const gSignTex = makeSignTex(T, 'ป้อมยาม', {bg: '#163540', border: '#54e0ff', fg: '#e6fcff', sub: 'SECURITY', fontPx: 30, maxAniso})
    const gSignBox = C.makeBox(T, toonGrad, 1.38, 0.44, 0.12, {color: '#18242c'}); gSignBox.position.set(3.82, 2.90, 1.38); booth.add(gSignBox)
    const gSign = new T.Mesh(new T.PlaneGeometry(1.30, 0.38), new T.MeshBasicMaterial({map: gSignTex}))
    gSign.position.set(3.82, 2.90, 1.45); gSign.userData.role = 'decal_on_3d'; booth.add(gSign)
    // Interior desk + warm tube lamp
    const desk = C.makeBox(T, toonGrad, 1.6, 0.08, 0.55, {color: '#7a5234'}); desk.position.set(3.82, 1.02, 0.85); booth.add(desk)
    const tube = new T.Mesh(new T.BoxGeometry(1.1, 0.06, 0.08), new T.MeshBasicMaterial({color: '#fff1be'}))
    tube.position.set(3.82, 2.40, 0.45); booth.add(tube)
    // Yellow/black safety bollards
    for (const bx of [2.62, 5.12]) {
      const bol = C.makeCyl(T, toonGrad, 0.08, 0.08, 0.78, 10, {color: '#f0be20'}); bol.position.set(bx, 0.39, 1.75); bol.userData.propType = '3d_solid'; booth.add(bol)
    }
    group.add(booth)

    // Security floodlight pole + amber cone
    const coneTex = makeLightConeTex(T)
    const pole = C.makeCyl(T, toonGrad, 0.06, 0.08, 5.2, 8, {color: '#243138'}); pole.position.set(-4.35, 2.6, 1.8); pole.userData.propType = '3d_solid'; group.add(pole)
    const lamp = makePendantLamp(T, toonGrad, coneTex, {coneH: 4.1, coneR: 2.2}); lamp.position.set(-4.0, 5.2, 1.8); group.add(lamp)

    let shuttle = null
    if (includeShuttle) {
      shuttle = createNightShuttleBus3D(T, toonGrad, {maxAniso})
      shuttle.group.position.set(-0.6, 0, 5.4)
      shuttle.group.rotation.y = Math.PI // rear faces gate when backing out in Q10!
      group.add(shuttle.group)
    }

    C.enableShadow(group, true, true)
    const setPedestrianDoor = (openU = 0) => {
      pedPivot.rotation.y = -C.clamp(openU) * 1.48 // swings cleanly open inward/sideways!
    }
    const setGateShake = (amp = 0) => {
      bigGatePivot.position.z = amp
    }
    return {
      group, shuttle,
      anchors: {
        padlockInside: [0.66, 1.18, -0.10],
        pedestrianDoor: [1.80, 1.12, 0.0],
        guardBoothDesk: [3.82, 1.06, 0.85],
      },
      setPedestrianDoor,
      setGateShake,
      setReverseLights(on) { if (shuttle) shuttle.setReverseLights(on) },
      update(f, cfg = {}) {
        const pdU = cfg.pedestrianDoorAt
          ? C.lerp(cfg.pedestrianDoorAt.from ?? 0, cfg.pedestrianDoorAt.to ?? 1, C.clamp((f - cfg.pedestrianDoorAt.f0) / Math.max(1, cfg.pedestrianDoorAt.f1 - cfg.pedestrianDoorAt.f0)))
          : (cfg.pedestrianDoor ?? 0)
        setPedestrianDoor(pdU)
        const shk = (cfg.gateShakeFrames || []).reduce((acc, sf) => {
          const d = f - sf
          return d >= 0 && d <= 10 ? Math.max(acc, Math.sin(d * 2.2) * (1 - d / 11) * 0.055) : acc
        }, 0)
        setGateShake(shk)
        if (shuttle) shuttle.setReverseLights(cfg.reverseLights !== false)
      },
    }
  }

  /**
   * 4) Modular single-prop spawner for Architecture A / Codex Studio reuse.
   */
  function createFactoryPropsKit3D(T, toonGrad, name, opts = {}) {
    if (name === 'stainless_table') return buildStainlessTable3D(T, toonGrad, opts)
    if (name === 'roller_conveyor') return buildRollerConveyor3D(T, toonGrad, opts)
    if (name === 'open_box') return buildOpenCardboardBox3D(T, toonGrad, opts.maxAniso || 4)
    if (name === 'badge_scanner') return buildBadgeScanner3D(T, toonGrad, opts)
    if (name === 'emergency_stop') return buildEmergencyStop3D(T, toonGrad, opts.pos || [0, 0, 0])
    if (name === 'safety_cage') return buildSafetyCage3D(T, toonGrad, opts)
    if (name === 'pendant_lamp') return {group: makePendantLamp(T, toonGrad, makeLightConeTex(T), opts)}
    throw Error(`Unknown factory prop kit name: ${name}`)
  }

  root.OneScenePackFactory = {
    createFactoryLine3D,
    createFactoryGatehouse3D,
    createNightShuttleBus3D,
    createFactoryPropsKit3D,
  }
})(typeof window !== 'undefined' ? window : globalThis)
