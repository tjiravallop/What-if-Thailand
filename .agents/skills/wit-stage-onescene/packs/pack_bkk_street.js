// Pluggable Bangkok Street 3D Prop Pack (window.OneScenePackBkkStreet).
// Permanent fixes baked in:
//   - createShophouseRow3D locks uniform floor-to-floor height across ALL bays (zero step seams!),
//     adds solid 3D concrete party-wall pilasters at every bay boundary, varies skyline only on rooftops,
//     and hides night window overlays completely in daytime (zero black rectangles!).
(function (root) {
  function createShophouseRow3D(T, gradientMap, {
    facadeImg, side = -1, zStart = 6.5, zEnd = -20.5, xFront = 3.72, depth = 7.4,
    facadeH = 7.4, bayCount = 4, maxAniso = 4, name = null,
  } = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = name || (side < 0 ? 'shophouse_row_left' : 'shophouse_row_right')
    group.userData.propType = '3d_solid'
    group.userData.shophouseRow = true
    group.userData.facadeAligned = true
    group.userData.pilasterCount = bayCount + 1
    group.userData.daytimeOpaqueWindowBoxes = 0

    const cropCv = C.cropOpaqueCanvas(facadeImg, 0.28, '#6a7a80')
    const baseWallMat = C.makeToonMat(T, gradientMap, {color: '#738286'})
    const pilasterMat = C.makeToonMat(T, gradientMap, {color: '#88949a'})
    const roofMat = C.makeToonMat(T, gradientMap, {color: '#4e5963'})
    const parapetMat = C.makeToonMat(T, gradientMap, {color: '#637178'})
    const steelMat = C.makeToonMat(T, gradientMap, {color: '#a6b6bf'})
    const darkMetal = C.makeToonMat(T, gradientMap, {color: '#263038'})
    const acMat = C.makeToonMat(T, gradientMap, {color: '#d4dbe0'})
    const awningTexA = C.makeAwningTex(T, side < 0 ? '#2b6cb0' : '#c0392b', '#ebe6dc', maxAniso)
    const awningTexB = C.makeAwningTex(T, side < 0 ? '#1f7a5c' : '#d68224', '#ebe6dc', maxAniso)

    const totalLen = Math.abs(zStart - zEnd)
    const lenZ = totalLen / bayCount
    const parapetHeights = [0.52, 0.92, 0.64, 1.12]
    const winMeshes = []

    const xFace = side * xFront
    const dirIn = -side
    const xCenter = side * (xFront + depth * 0.5)

    // Continuous uniform horizontal concrete floor cornices locking ALL bays visually
    for (const cy of [2.98, 5.28, facadeH - 0.14]) {
      const band = C.makeBox(T, gradientMap, 0.26, 0.16, totalLen + 0.12, pilasterMat, {opacity: 0.72})
      band.position.set(xFace + dirIn * 0.11, cy, (zStart + zEnd) * 0.5)
      group.add(band)
    }

    // Solid 3D party-wall pilasters at EVERY bay boundary (bayCount + 1)
    for (let pi = 0; pi <= bayCount; pi++) {
      const pz = zStart - pi * lenZ
      const pil = C.makeBox(T, gradientMap, 0.30, facadeH + 0.35, 0.28, pilasterMat, {opacity: 0.80})
      pil.position.set(xFace + dirIn * 0.12, (facadeH + 0.35) * 0.5, pz)
      group.add(pil)
    }

    for (let bi = 0; bi < bayCount; bi++) {
      const zCenter = zStart - (bi + 0.5) * lenZ
      const u0 = bi / bayCount, u1 = (bi + 1) / bayCount
      const bx0 = Math.floor(u0 * cropCv.width)
      const bw = Math.max(16, Math.ceil((u1 - u0) * cropCv.width))
      const sliceCv = document.createElement('canvas')
      sliceCv.width = bw; sliceCv.height = cropCv.height
      sliceCv.getContext('2d').drawImage(cropCv, bx0, 0, bw, cropCv.height, 0, 0, bw, cropCv.height)
      const sliceTex = C.makeCanvasTex(T, sliceCv, maxAniso, false)
      const facadeMat = C.makeToonMat(T, gradientMap, {map: sliceTex, color: '#e6e8e8'})

      // Uniform facadeH = 7.4m on EVERY bay -> floor lines & cornices match seamlessly!
      const mats = [
        side < 0 ? facadeMat : baseWallMat,
        side > 0 ? facadeMat : baseWallMat,
        roofMat, baseWallMat, baseWallMat, baseWallMat,
      ]
      const bldg = new T.Mesh(new T.BoxGeometry(depth, facadeH, lenZ), mats)
      bldg.position.set(xCenter, facadeH * 0.5, zCenter)
      bldg.userData.role = 'solid_3d_prop'
      C.addInkOutline(T, bldg, {thresholdDeg: 35, opacity: 0.65})
      group.add(bldg)

      // Vary silhouette ONLY above the roofline via parapet heights, tanks & sheds!
      const pH = parapetHeights[bi % parapetHeights.length]
      const parapet = C.makeBox(T, gradientMap, depth + 0.14, pH, lenZ - 0.10, parapetMat, {opacity: 0.68})
      parapet.position.set(xCenter, facadeH + pH * 0.5, zCenter)
      parapet.userData.role = 'rooftop_3d'
      group.add(parapet)

      const tank = C.makeCyl(T, gradientMap, 0.50, 0.50, 1.20, 10, steelMat)
      tank.position.set(side * (xFront + 2.2), facadeH + pH + 0.60, zCenter + (bi % 2 === 0 ? -0.9 : 0.8))
      tank.userData.role = 'rooftop_3d'
      group.add(tank)

      // Balcony slabs, railings, AC units, striped awnings
      for (const by of [3.08, 5.38]) {
        const bal = C.makeBox(T, gradientMap, 0.54, 0.14, lenZ * 0.82, {color: '#7f8c91'})
        bal.position.set(xFace + dirIn * 0.27, by, zCenter)
        group.add(bal)
        const rail = C.makeBox(T, gradientMap, 0.05, 0.06, lenZ * 0.82, darkMetal, false)
        rail.position.set(xFace + dirIn * 0.51, by + 0.70, zCenter)
        group.add(rail)
      }
      const ac = C.makeBox(T, gradientMap, 0.34, 0.46, 0.66, acMat, {opacity: 0.8})
      ac.position.set(xFace + dirIn * 0.20, 3.55, zCenter + (bi % 2 === 0 ? -1.4 : 1.4))
      group.add(ac)

      const awMat = C.makeToonMat(T, gradientMap, {map: bi % 2 === 0 ? awningTexA : awningTexB, side: T.DoubleSide})
      const aw = new T.Mesh(new T.BoxGeometry(0.92, 0.07, lenZ * 0.86), awMat)
      aw.position.set(xFace + dirIn * 0.45, 2.52, zCenter)
      aw.rotation.z = side < 0 ? -0.32 : 0.32
      aw.userData.role = 'solid_3d_prop'
      C.addInkOutline(T, aw, {opacity: 0.7})
      group.add(aw)

      // Nighttime emissive window overlay ONLY (hidden completely in daytime -> zero black boxes!)
      for (let wi = 0; wi < 2; wi++) {
        const wMat = new T.MeshBasicMaterial({
          color: (bi + wi) % 2 === 0 ? '#ffd080' : '#ffaa55',
          transparent: true, opacity: 0.82, depthWrite: false,
        })
        const pane = new T.Mesh(new T.PlaneGeometry(0.88, 0.76), wMat)
        pane.position.set(xFace + dirIn * 0.05, wi === 0 ? 3.92 : 6.08, zCenter + (wi === 0 ? -1.15 : 1.15))
        pane.rotation.y = side < 0 ? Math.PI / 2 : -Math.PI / 2
        pane.visible = false
        pane.userData.role = 'decal_on_3d'
        group.add(pane)
        winMeshes.push(pane)
      }
    }

    C.enableShadow(group, true, true)
    return {
      group,
      setNight(isNight) {
        winMeshes.forEach((m) => { m.visible = isNight })
      },
    }
  }

  function createBTSViaduct3D(T, gradientMap, {asokSignTex = null, z = -18.5, maxAniso = 4} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'bts_viaduct_3d'
    group.userData.propType = '3d_solid'
    const concMat = C.makeToonMat(T, gradientMap, {color: '#8f989c'})
    const darkConc = C.makeToonMat(T, gradientMap, {color: '#636d73'})
    const steelMat = C.makeToonMat(T, gradientMap, {color: '#2c353d'})
    const hazMat = C.makeToonMat(T, gradientMap, {map: C.makeHazardTex(T, maxAniso)})

    for (const px of [-12.2, -4.15, 4.15, 12.2]) {
      const plinth = C.makeBox(T, gradientMap, 1.55, 0.72, 1.55, hazMat)
      plinth.position.set(px, 0.36, z); group.add(plinth)
      const col = C.makeCyl(T, gradientMap, 0.62, 0.72, 4.2, 8, concMat, {thresholdDeg: 24})
      col.position.set(px, 2.8, z); group.add(col)
      const cap = C.makeBox(T, gradientMap, 2.9, 0.78, 3.8, darkConc)
      cap.position.set(px, 5.15, z); group.add(cap)
    }
    const deck = C.makeBox(T, gradientMap, 52, 1.55, 4.8, concMat)
    deck.position.set(0, 6.28, z); group.add(deck)
    for (const sz of [-2.25, 2.25]) {
      const wall = C.makeBox(T, gradientMap, 52, 1.05, 0.30, {color: '#a3adb2'})
      wall.position.set(0, 7.55, z + sz); group.add(wall)
    }
    let signMat = null
    if (asokSignTex) {
      const gantry = new T.Group()
      gantry.position.set(0, 4.70, z + 2.42)
      const box = C.makeBox(T, gradientMap, 2.52, 1.72, 0.24, steelMat)
      gantry.add(box)
      signMat = new T.MeshBasicMaterial({map: asokSignTex, color: '#dcd8d2', transparent: true, alphaTest: 0.05})
      const face = new T.Mesh(new T.PlaneGeometry(2.38, 1.58), signMat)
      face.position.z = 0.128; face.userData.role = 'decal_on_3d'
      gantry.add(face); group.add(gantry)
    }
    C.enableShadow(group, true, true)
    return {
      group,
      setNight(isNight) { if (signMat) signMat.color.set(isNight ? '#ffffff' : '#dcd8d2') },
    }
  }

  function createUtilityPolesAndCables3D(T, gradientMap, {
    poleZ = [-5.5, -10.5, -15.5], xPole = 2.98, lampCoords = [[2.92, -5.5], [-2.92, -11.5]],
  } = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'utility_poles_cables_3d'
    group.userData.propType = '3d_solid'
    const concMat = C.makeToonMat(T, gradientMap, {color: '#8f9698'})
    const steelMat = C.makeToonMat(T, gradientMap, {color: '#343c45'})
    const cableMat = new T.MeshBasicMaterial({color: '#0e161d'})

    poleZ.forEach((pz) => {
      for (const side of [-1, 1]) {
        const pole = C.makeBox(T, gradientMap, 0.22, 7.1, 0.22, concMat)
        pole.position.set(side * xPole, 3.55, pz); group.add(pole)
        const arm = C.makeBox(T, gradientMap, 1.25, 0.10, 0.10, steelMat)
        arm.position.set(side * (xPole - 0.30), 6.25, pz); group.add(arm)
      }
      for (let k = 0; k < 4; k++) {
        const yOff = 6.08 + k * 0.14
        const curve = new T.CatmullRomCurve3([
          new T.Vector3(-xPole, yOff, pz),
          new T.Vector3(0, yOff - 0.38 - k * 0.06, pz),
          new T.Vector3(xPole, yOff, pz),
        ])
        const cMesh = new T.Mesh(new T.TubeGeometry(curve, 12, 0.02, 5, false), cableMat)
        cMesh.userData.role = 'solid_3d_prop'
        group.add(cMesh)
      }
    })
    const bulbMats = []
    lampCoords.forEach(([lx, lz]) => {
      const dirIn = lx > 0 ? -1 : 1
      const shaft = C.makeCyl(T, gradientMap, 0.055, 0.075, 4.4, 8, steelMat)
      shaft.position.set(lx, 2.2, lz); group.add(shaft)
      const head = C.makeBox(T, gradientMap, 0.42, 0.14, 0.24, steelMat)
      head.position.set(lx + dirIn * 1.15, 4.55, lz); group.add(head)
      const bm = new T.MeshBasicMaterial({color: '#ffe299'})
      bulbMats.push(bm)
      const bulb = new T.Mesh(new T.BoxGeometry(0.30, 0.05, 0.16), bm)
      bulb.position.set(lx + dirIn * 1.15, 4.46, lz); bulb.userData.role = 'solid_3d_prop'; group.add(bulb)
    })
    C.enableShadow(group, true, true)
    return {
      group,
      setNight(isNight) { bulbMats.forEach((m) => m.color.set(isNight ? '#fff0bd' : '#c8c4b8')) },
    }
  }

  function createShopLightbox3D(T, gradientMap, {tex, w = 1.56, h = 0.62, d = 0.18, side = -1, emissive = true} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.userData.propType = '3d_solid'
    const frameMat = C.makeToonMat(T, gradientMap, {color: '#2c353d'})
    group.add(C.makeBox(T, gradientMap, w, h, d, frameMat))
    const faceMat = new T.MeshBasicMaterial({map: tex, color: '#d8d3cc', transparent: true, alphaTest: 0.05})
    for (const fz of [d * 0.5 + 0.006, -(d * 0.5 + 0.006)]) {
      const f = new T.Mesh(new T.PlaneGeometry(w - 0.08, h - 0.08), faceMat)
      f.position.z = fz; if (fz < 0) f.rotation.y = Math.PI
      f.userData.role = 'decal_on_3d'; group.add(f)
    }
    C.enableShadow(group, true, true)
    return {group, setNight(isNight) { if (emissive) faceMat.color.set(isNight ? '#ffffff' : '#d8d2ca') }}
  }

  function createThaiNoodleCart3D(T, gradientMap, {variant = 'noodle', maxAniso = 4} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = `thai_${variant}_cart_3d`
    group.userData.propType = '3d_solid'
    const steelMat = C.makeToonMat(T, gradientMap, {color: '#b8c4cc'})
    const darkMat = C.makeToonMat(T, gradientMap, {color: '#253038'})
    const body = C.makeBox(T, gradientMap, 1.48, 0.72, 0.76, {color: variant === 'noodle' ? '#2e7d8a' : '#b8422b'})
    body.position.set(0, 0.66, 0); group.add(body)
    const top = C.makeBox(T, gradientMap, 1.62, 0.07, 0.86, steelMat)
    top.position.set(0, 1.04, 0); group.add(top)
    const awMat = C.makeToonMat(T, gradientMap, {map: C.makeAwningTex(T, variant === 'noodle' ? '#c9382e' : '#2563a6', '#f2ede2', maxAniso)})
    for (const s of [-1, 1]) {
      const roof = new T.Mesh(new T.BoxGeometry(1.76, 0.06, 0.64), awMat)
      roof.position.set(0, 2.08, s * 0.27); roof.rotation.x = s * 0.30
      roof.userData.role = 'solid_3d_prop'; C.addInkOutline(T, roof, {opacity: 0.72}); group.add(roof)
    }
    for (const px of [-0.70, 0.70]) for (const pz of [-0.36, 0.36]) {
      const p = C.makeBox(T, gradientMap, 0.045, 0.98, 0.045, steelMat, false)
      p.position.set(px, 1.54, pz); group.add(p)
    }
    for (const wz of [-0.43, 0.43]) {
      const tire = new T.Mesh(new T.TorusGeometry(0.32, 0.036, 8, 18), darkMat)
      tire.position.set(-0.28, 0.34, wz); tire.userData.role = 'solid_3d_prop'; group.add(tire)
    }
    C.enableShadow(group, true, true)
    return {group}
  }

  function createThaiSpiritShrine3D(T, gradientMap) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'thai_spirit_shrine_3d'
    group.userData.propType = '3d_solid'
    const cream = C.makeToonMat(T, gradientMap, {color: '#e6dfd0'})
    const gold = C.makeToonMat(T, gradientMap, {color: '#d9a428'})
    const red = C.makeToonMat(T, gradientMap, {color: '#a82c24'})
    const b = C.makeBox(T, gradientMap, 0.86, 0.14, 0.86, cream); b.position.y = 0.07; group.add(b)
    const c = C.makeCyl(T, gradientMap, 0.12, 0.15, 0.92, 8, cream); c.position.y = 0.60; group.add(c)
    const h = C.makeBox(T, gradientMap, 0.44, 0.38, 0.44, gold); h.position.y = 1.25; group.add(h)
    const r = new T.Mesh(new T.ConeGeometry(0.46, 0.32, 4), red)
    r.position.y = 1.60; r.rotation.y = Math.PI / 4; r.userData.role = 'solid_3d_prop'; C.addInkOutline(T, r); group.add(r)
    C.enableShadow(group, true, true)
    return {group}
  }

  function createBMATrashBins3D(T, gradientMap) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'bma_trash_bins_3d'
    group.userData.propType = '3d_solid'
    const binColors = ['#e0b624', '#2d8a4e', '#2a6fb8', '#c93632']
    binColors.forEach((hex, i) => {
      const m = C.makeBox(T, gradientMap, 0.30, 0.74, 0.29, {color: hex})
      m.position.set(0, 0.37, (i - 1.5) * 0.34); group.add(m)
    })
    C.enableShadow(group, true, true)
    return {group}
  }

  function createBangkokTaxi3D(T, gradientMap, {maxAniso = 4} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'bangkok_taxi_3d'
    group.userData.propType = '3d_solid'
    const INK = '#0B1C29'
    const TAXI_YELLOW = '#f4c424'
    const TAXI_GREEN = '#1f8f46'
    const yellowMat = C.makeToonMat(T, gradientMap, {color: TAXI_YELLOW})
    const greenMat = C.makeToonMat(T, gradientMap, {color: TAXI_GREEN})
    const darkMat = C.makeToonMat(T, gradientMap, {color: '#1b2026'})
    const chromeMat = C.makeToonMat(T, gradientMap, {color: '#dce4ea'})

    // High-res F3 inked side livery texture (Yellow upper + Emerald Green lower + door seams + TAXI-METER)
    function makeTaxiSideTex(flip = false) {
      const cv = document.createElement('canvas'); cv.width = 512; cv.height = 192
      const g = cv.getContext('2d')
      if (flip) { g.translate(512, 0); g.scale(-1, 1) }
      // Upper Taxi Yellow + Lower Emerald Green (authentic Bangkok Green-Yellow Taxi!)
      g.fillStyle = TAXI_YELLOW; g.fillRect(0, 0, 512, 76)
      g.fillStyle = TAXI_GREEN; g.fillRect(0, 76, 512, 116)
      // Lower skirt shadow strip
      g.fillStyle = '#156a33'; g.fillRect(0, 166, 512, 26)
      // Bold F3 ink horizontal beltline & panel seams
      g.strokeStyle = INK; g.lineWidth = 5
      g.strokeRect(3, 3, 506, 186)
      g.beginPath(); g.moveTo(0, 76); g.lineTo(512, 76); g.stroke()
      // Front/rear door vertical seams + hood/trunk cuts
      for (const sx of [118, 252, 386]) {
        g.beginPath(); g.moveTo(sx, 6); g.lineTo(sx, 174); g.stroke()
      }
      // Door handles with dark ink borders
      for (const hx of [146, 282]) {
        g.fillStyle = TAXI_YELLOW; g.fillRect(hx, 88, 30, 11); g.strokeRect(hx, 88, 30, 11)
      }
      // Crisp Thai taxi door lettering (TAXI-METER)
      g.fillStyle = '#fff9d6'; g.font = 'bold 20px "Loma", "Noto Sans Thai", sans-serif'; g.textAlign = 'center'
      g.fillText('TAXI-METER', 318, 134)
      g.fillStyle = '#d8f5e0'; g.font = 'bold 14px "Loma", "Noto Sans Thai", sans-serif'
      g.fillText('ส่วนบุคคล · กรุงเทพฯ', 318, 154)
      // Wheel arch dark cutouts
      for (const wx of [96, 412]) {
        g.fillStyle = '#141a20'; g.beginPath(); g.arc(wx, 188, 46, Math.PI, 0); g.fill(); g.stroke()
      }
      return C.makeCanvasTex(T, cv, maxAniso, false)
    }

    // High-res F3 inked top texture (Yellow hood + trunk + comic ink panel seams)
    const topCv = document.createElement('canvas'); topCv.width = 512; topCv.height = 256
    const tg = topCv.getContext('2d')
    tg.fillStyle = TAXI_YELLOW; tg.fillRect(0, 0, 512, 256)
    tg.strokeStyle = INK; tg.lineWidth = 6
    tg.strokeRect(3, 3, 506, 250)
    // Hood crease lines & trunk seams (visible in crane shots f0024 & f0850!)
    tg.lineWidth = 4
    tg.beginPath(); tg.moveTo(372, 16); tg.lineTo(372, 240); tg.stroke()
    tg.beginPath(); tg.moveTo(96, 16); tg.lineTo(96, 240); tg.stroke()
    tg.strokeStyle = 'rgba(11,28,41,0.45)'; tg.lineWidth = 3
    tg.beginPath(); tg.moveTo(382, 46); tg.lineTo(494, 58); tg.moveTo(382, 210); tg.lineTo(494, 198); tg.stroke()
    const bodyTopMat = C.makeToonMat(T, gradientMap, {map: C.makeCanvasTex(T, topCv, maxAniso, false)})

    // High-res Front & Rear bumper/grille/light textures
    const frontCv = document.createElement('canvas'); frontCv.width = 256; frontCv.height = 160
    const fg = frontCv.getContext('2d')
    fg.fillStyle = TAXI_YELLOW; fg.fillRect(0, 0, 256, 62)
    fg.fillStyle = TAXI_GREEN; fg.fillRect(0, 62, 256, 98)
    fg.strokeStyle = INK; fg.lineWidth = 6; fg.strokeRect(3, 3, 250, 154)
    fg.fillStyle = '#1d252d'; fg.fillRect(68, 58, 120, 42); fg.strokeRect(68, 58, 120, 42)
    // Chrome grille slats
    fg.strokeStyle = '#c8d4dc'; fg.lineWidth = 3
    for (const gy of [70, 80, 90]) { fg.beginPath(); fg.moveTo(74, gy); fg.lineTo(182, gy); fg.stroke() }
    // Headlights with bold ink border
    fg.fillStyle = '#fff9d0'; fg.strokeStyle = INK; fg.lineWidth = 5
    fg.fillRect(14, 54, 46, 28); fg.strokeRect(14, 54, 46, 28)
    fg.fillRect(196, 54, 46, 28); fg.strokeRect(196, 54, 46, 28)
    // Yellow Thai taxi license plate (fictional)
    fg.fillStyle = '#ffdf40'; fg.fillRect(96, 114, 64, 28); fg.strokeRect(96, 114, 64, 28)
    fg.fillStyle = '#111'; fg.font = 'bold 14px sans-serif'; fg.textAlign = 'center'; fg.fillText('มช 4821', 128, 133)
    const frontMat = C.makeToonMat(T, gradientMap, {map: C.makeCanvasTex(T, frontCv, maxAniso, false)})

    const rearCv = document.createElement('canvas'); rearCv.width = 256; rearCv.height = 160
    const rg = rearCv.getContext('2d')
    rg.fillStyle = TAXI_YELLOW; rg.fillRect(0, 0, 256, 66)
    rg.fillStyle = TAXI_GREEN; rg.fillRect(0, 66, 256, 94)
    rg.strokeStyle = INK; rg.lineWidth = 6; rg.strokeRect(3, 3, 250, 154)
    rg.fillStyle = '#e02828'; rg.fillRect(14, 52, 52, 30); rg.strokeRect(14, 52, 52, 30)
    rg.fillRect(190, 52, 52, 30); rg.strokeRect(190, 52, 52, 30)
    rg.fillStyle = '#ffdf40'; rg.fillRect(96, 108, 64, 28); rg.strokeRect(96, 108, 64, 28)
    const rearMat = C.makeToonMat(T, gradientMap, {map: C.makeCanvasTex(T, rearCv, maxAniso, false)})

    const sideMatA = C.makeToonMat(T, gradientMap, {map: makeTaxiSideTex(false)})
    const sideMatB = C.makeToonMat(T, gradientMap, {map: makeTaxiSideTex(true)})

    // Main lower+mid sculpted body box with textured faces & bold F3 ink outline
    const body = new T.Mesh(new T.BoxGeometry(4.32, 0.78, 1.76), [
      frontMat, rearMat, bodyTopMat, darkMat, sideMatA, sideMatB,
    ])
    body.position.set(0, 0.66, 0)
    body.userData.role = 'solid_3d_prop'
    C.addInkOutline(T, body, {thresholdDeg: 25, opacity: 0.92})
    group.add(body)

    // Upper Cabin Greenhouse with F3 inked windows + windshield + glowing red 'ว่าง' LED!
    const cabSideCv = document.createElement('canvas'); cabSideCv.width = 384; cabSideCv.height = 128
    const csg = cabSideCv.getContext('2d')
    csg.fillStyle = TAXI_YELLOW; csg.fillRect(0, 0, 384, 128)
    csg.strokeStyle = INK; csg.lineWidth = 6; csg.strokeRect(3, 3, 378, 122)
    // Two framed tinted side windows + black B-pillar + comic glare
    for (const [wx, ww] of [[24, 152], [198, 162]]) {
      csg.fillStyle = '#223648'; csg.fillRect(wx, 18, ww, 94)
      csg.fillStyle = 'rgba(180,224,255,0.22)'
      csg.beginPath(); csg.moveTo(wx + 18, 18); csg.lineTo(wx + 56, 18); csg.lineTo(wx + 24, 112); csg.lineTo(wx, 112); csg.fill()
      csg.strokeStyle = INK; csg.lineWidth = 6; csg.strokeRect(wx, 18, ww, 94)
    }
    const cabSideMat = C.makeToonMat(T, gradientMap, {map: C.makeCanvasTex(T, cabSideCv, maxAniso, false)})

    const windCv = document.createElement('canvas'); windCv.width = 256; windCv.height = 128
    const wg = windCv.getContext('2d')
    wg.fillStyle = TAXI_YELLOW; wg.fillRect(0, 0, 256, 128)
    wg.fillStyle = '#1f3346'; wg.fillRect(16, 16, 224, 96)
    wg.fillStyle = 'rgba(185,226,255,0.24)'
    wg.beginPath(); wg.moveTo(46, 16); wg.lineTo(108, 16); wg.lineTo(66, 112); wg.lineTo(24, 112); wg.fill()
    wg.strokeStyle = INK; wg.lineWidth = 6; wg.strokeRect(16, 16, 224, 96)
    // Glowing red 'ว่าง' Thai taxi LED sign on passenger dashboard corner!
    wg.fillStyle = '#ff2a2a'; wg.fillRect(28, 76, 54, 24)
    wg.fillStyle = '#fff0f0'; wg.font = 'bold 16px "Loma", sans-serif'; wg.textAlign = 'center'; wg.fillText('ว่าง', 55, 93)
    const windMat = C.makeToonMat(T, gradientMap, {map: C.makeCanvasTex(T, windCv, maxAniso, false)})

    const rearWindCv = document.createElement('canvas'); rearWindCv.width = 256; rearWindCv.height = 128
    const rwg = rearWindCv.getContext('2d')
    rwg.fillStyle = TAXI_YELLOW; rwg.fillRect(0, 0, 256, 128)
    rwg.fillStyle = '#1f3346'; rwg.fillRect(16, 16, 224, 96)
    rwg.fillStyle = 'rgba(185,226,255,0.20)'
    rwg.beginPath(); rwg.moveTo(46, 16); rwg.lineTo(108, 16); rwg.lineTo(66, 112); rwg.lineTo(24, 112); rwg.fill()
    rwg.strokeStyle = INK; rwg.lineWidth = 6; rwg.strokeRect(16, 16, 224, 96)
    const rearWindMat = C.makeToonMat(T, gradientMap, {map: C.makeCanvasTex(T, rearWindCv, maxAniso, false)})

    const cabTopCv = document.createElement('canvas'); cabTopCv.width = 256; cabTopCv.height = 192
    const ctg = cabTopCv.getContext('2d')
    ctg.fillStyle = TAXI_YELLOW; ctg.fillRect(0, 0, 256, 192)
    ctg.strokeStyle = INK; ctg.lineWidth = 6; ctg.strokeRect(3, 3, 250, 186)
    const cabTopMat = C.makeToonMat(T, gradientMap, {map: C.makeCanvasTex(T, cabTopCv, maxAniso, false)})

    const cabin = new T.Mesh(new T.BoxGeometry(2.26, 0.54, 1.56), [
      windMat, rearWindMat, cabTopMat, darkMat, cabSideMat, cabSideMat,
    ])
    cabin.position.set(-0.16, 1.32, 0)
    cabin.userData.role = 'solid_3d_prop'
    C.addInkOutline(T, cabin, {thresholdDeg: 25, opacity: 0.92})
    group.add(cabin)

    // Side mirrors
    for (const pz of [-0.94, 0.94]) {
      const mir = C.makeBox(T, gradientMap, 0.16, 0.12, 0.14, yellowMat, {opacity: 0.92})
      mir.position.set(0.68, 1.06, pz); group.add(mir)
    }

    // Glowing authentic Thai TAXI-METER roof pod with crisp dark ink frame
    const signCv = document.createElement('canvas'); signCv.width = 256; signCv.height = 96
    const sg = signCv.getContext('2d')
    sg.fillStyle = '#ffdf4d'; sg.fillRect(0, 0, 256, 96)
    sg.strokeStyle = INK; sg.lineWidth = 10; sg.strokeRect(5, 5, 246, 86)
    sg.fillStyle = '#c81e1e'; sg.font = 'bold 46px sans-serif'; sg.textAlign = 'center'; sg.fillText('TAXI', 128, 56)
    sg.fillStyle = '#141820'; sg.font = 'bold 20px sans-serif'; sg.fillText('METER', 128, 82)
    const podMat = new T.MeshBasicMaterial({map: C.makeCanvasTex(T, signCv, maxAniso, false)})
    const pod = C.makeBox(T, gradientMap, 0.64, 0.25, 0.34, podMat, {opacity: 0.95})
    pod.position.set(-0.08, 1.71, 0); group.add(pod)

    // 4 3D Wheels with inked tires & chrome rims
    for (const wx of [-1.34, 1.34]) for (const wz of [-0.84, 0.84]) {
      const tire = C.makeCyl(T, gradientMap, 0.32, 0.32, 0.22, 12, darkMat, {opacity: 0.90})
      tire.rotation.x = Math.PI / 2; tire.position.set(wx, 0.32, wz); group.add(tire)
      const rim = C.makeCyl(T, gradientMap, 0.18, 0.18, 0.24, 10, chromeMat, {opacity: 0.85})
      rim.rotation.x = Math.PI / 2; rim.position.set(wx, 0.32, wz); group.add(rim)
    }
    C.enableShadow(group, true, true)
    return {group}
  }

  function createBangkokBus3D(T, gradientMap, {maxAniso = 4} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'bangkok_bus_3d'
    group.userData.propType = '3d_solid'
    const INK = '#0B1C29'
    const BMTA_CREAM = '#f3e7c9'
    const BMTA_RED = '#c6282b'
    const darkMat = C.makeToonMat(T, gradientMap, {color: '#1f252b'})
    const chromeMat = C.makeToonMat(T, gradientMap, {color: '#c8d2d8'})

    // High-res Authentic Thai BMTA Cream-Red Bus Side Texture (1024x384) with crisp F3 comic ink outlines!
    function makeBusSideTex(flip = false) {
      const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 384
      const g = cv.getContext('2d')
      if (flip) { g.translate(1024, 0); g.scale(-1, 1) }

      // Iconic Thai BMTA Cream-Red livery: Cream top + Red lower + crisp cream pinstripe + dark steel bumper
      g.fillStyle = BMTA_CREAM; g.fillRect(0, 0, 1024, 210)
      g.fillStyle = BMTA_RED; g.fillRect(0, 210, 1024, 144)
      // Classic BMTA cream horizontal beltline pinstripe & thin upper red accent line
      g.fillStyle = '#faf2dd'; g.fillRect(0, 232, 1024, 14)
      g.fillStyle = BMTA_RED; g.fillRect(0, 198, 1024, 9)
      // Lower charcoal skirt / bumper bar
      g.fillStyle = '#28313a'; g.fillRect(0, 352, 1024, 32)

      // Outer & horizontal bold F3 comic ink borders
      g.strokeStyle = INK; g.lineWidth = 6
      g.strokeRect(3, 3, 1018, 378)
      g.lineWidth = 4
      g.beginPath(); g.moveTo(0, 210); g.lineTo(1024, 210); g.moveTo(0, 232); g.lineTo(1024, 232); g.moveTo(0, 246); g.lineTo(1024, 246); g.moveTo(0, 352); g.lineTo(1024, 352); g.stroke()

      // Front folding passenger door (right side of side-panel near front +X)
      const dx = 858, dw = 112
      g.fillStyle = '#d8ccb0'; g.fillRect(dx, 42, dw, 310)
      g.fillStyle = '#213547'; g.fillRect(dx + 10, 56, 42, 132); g.fillRect(dx + 60, 56, 42, 132)
      g.strokeStyle = INK; g.lineWidth = 5
      g.strokeRect(dx, 42, dw, 310)
      g.beginPath(); g.moveTo(dx + dw * 0.5, 42); g.lineTo(dx + dw * 0.5, 352); g.stroke()
      g.strokeRect(dx + 10, 56, 42, 132); g.strokeRect(dx + 60, 56, 42, 132)

      // 7 individual Thai sliding bus windows with aluminum frames, sliding divider bar & comic reflection!
      for (let i = 0; i < 7; i++) {
        const wx = 34 + i * 114, wy = 48, ww = 98, wh = 128
        g.fillStyle = '#d4dce2'; g.fillRect(wx - 4, wy - 4, ww + 8, wh + 8)
        g.fillStyle = '#1e3346'; g.fillRect(wx, wy, ww, wh)
        // Diagonal F3 comic window reflection highlight
        g.fillStyle = 'rgba(200,232,255,0.20)'
        g.beginPath(); g.moveTo(wx + 12, wy); g.lineTo(wx + 42, wy); g.lineTo(wx + 18, wy + wh); g.lineTo(wx, wy + wh); g.fill()
        // Horizontal sliding pane bar & vertical center divider
        g.strokeStyle = '#9aa8b4'; g.lineWidth = 3
        g.beginPath(); g.moveTo(wx, wy + wh * 0.54); g.lineTo(wx + ww, wy + wh * 0.54); g.stroke()
        g.beginPath(); g.moveTo(wx + ww * 0.5, wy + wh * 0.54); g.lineTo(wx + ww * 0.5, wy + wh); g.stroke()
        // Thick F3 dark ink frame
        g.strokeStyle = INK; g.lineWidth = 5; g.strokeRect(wx, wy, ww, wh)
        // Vertical body panel seam below every other window
        if (i % 2 === 1) {
          g.strokeStyle = 'rgba(11,28,41,0.55)'; g.lineWidth = 3
          g.beginPath(); g.moveTo(wx - 8, 212); g.lineTo(wx - 8, 352); g.stroke()
        }
      }

      // Authentic white-blue side destination route board ('สาย 25 · ปากน้ำ - อโศก')
      g.fillStyle = '#f8f5ec'; g.strokeStyle = INK; g.lineWidth = 4
      g.fillRect(540, 260, 290, 56); g.strokeRect(540, 260, 290, 56)
      g.fillStyle = '#164d94'; g.fillRect(544, 264, 72, 48)
      g.fillStyle = '#ffffff'; g.font = 'bold 30px sans-serif'; g.textAlign = 'center'; g.fillText('25', 580, 299)
      g.fillStyle = '#122234'; g.font = 'bold 21px "Loma", "Noto Sans Thai", sans-serif'; g.textAlign = 'left'
      g.fillText('ปากน้ำ - อโศก - สนามหลวง', 626, 296)

      // BMTA emblem badge on red panel
      g.fillStyle = '#f8f2dc'; g.font = 'bold 24px "Loma", "Noto Sans Thai", sans-serif'; g.textAlign = 'center'
      g.fillText('ขสมก.', 170, 298)

      // Wheel arch dark cutouts with rubber fenders
      for (const wx of [224, 760]) {
        g.fillStyle = '#151b22'; g.strokeStyle = INK; g.lineWidth = 6
        g.beginPath(); g.arc(wx, 380, 66, Math.PI, 0); g.fill(); g.stroke()
      }
      return C.makeCanvasTex(T, cv, maxAniso, false)
    }

    // Authentic Thai BMTA Bus Front Face (split windshield + top blue/white route box + twin round headlights)
    const frontCv = document.createElement('canvas'); frontCv.width = 384; frontCv.height = 448
    const fg = frontCv.getContext('2d')
    fg.fillStyle = BMTA_CREAM; fg.fillRect(0, 0, 384, 250)
    fg.fillStyle = BMTA_RED; fg.fillRect(0, 250, 384, 158)
    fg.fillStyle = '#faf2dd'; fg.fillRect(0, 272, 384, 14)
    fg.fillStyle = '#28313a'; fg.fillRect(0, 408, 384, 40)
    fg.strokeStyle = INK; fg.lineWidth = 7; fg.strokeRect(4, 4, 376, 440)
    // Top route lightbox
    fg.fillStyle = '#f8f5ec'; fg.fillRect(46, 22, 292, 54); fg.strokeRect(46, 22, 292, 54)
    fg.fillStyle = '#164d94'; fg.fillRect(50, 26, 76, 46)
    fg.fillStyle = '#ffffff'; fg.font = 'bold 34px sans-serif'; fg.textAlign = 'center'; fg.fillText('25', 88, 62)
    fg.fillStyle = '#122234'; fg.font = 'bold 24px "Loma", "Noto Sans Thai", sans-serif'; fg.fillText('อโศก - สุขุมวิท', 230, 58)
    // Split front windshields with wiper lines & reflection
    for (const wx of [24, 198]) {
      fg.fillStyle = '#1e3346'; fg.fillRect(wx, 94, 162, 132)
      fg.fillStyle = 'rgba(200,232,255,0.22)'; fg.beginPath(); fg.moveTo(wx + 20, 94); fg.lineTo(wx + 66, 94); fg.lineTo(wx + 32, 226); fg.lineTo(wx, 226); fg.fill()
      fg.strokeStyle = INK; fg.lineWidth = 6; fg.strokeRect(wx, 94, 162, 132)
    }
    // Slatted front grille + classic round headlights
    fg.fillStyle = '#222b33'; fg.fillRect(102, 304, 180, 74); fg.strokeRect(102, 304, 180, 74)
    fg.strokeStyle = '#9aa6b2'; fg.lineWidth = 3
    for (const gy of [320, 336, 352, 366]) { fg.beginPath(); fg.moveTo(110, gy); fg.lineTo(274, gy); fg.stroke() }
    for (const hx of [54, 330]) {
      fg.fillStyle = '#fff4c2'; fg.strokeStyle = INK; fg.lineWidth = 5
      fg.beginPath(); fg.arc(hx, 342, 24, 0, Math.PI * 2); fg.fill(); fg.stroke()
    }
    // Yellow commercial plate
    fg.fillStyle = '#ffdf40'; fg.fillRect(142, 412, 100, 28); fg.strokeRect(142, 412, 100, 28)
    const frontMat = C.makeToonMat(T, gradientMap, {map: C.makeCanvasTex(T, frontCv, maxAniso, false)})

    // Rear face with brake lights + engine vents
    const rearCv = document.createElement('canvas'); rearCv.width = 384; rearCv.height = 448
    const rg = rearCv.getContext('2d')
    rg.fillStyle = BMTA_CREAM; rg.fillRect(0, 0, 384, 250)
    rg.fillStyle = BMTA_RED; rg.fillRect(0, 250, 384, 158)
    rg.fillStyle = '#faf2dd'; rg.fillRect(0, 272, 384, 14)
    rg.fillStyle = '#28313a'; rg.fillRect(0, 408, 384, 40)
    rg.strokeStyle = INK; rg.lineWidth = 7; rg.strokeRect(4, 4, 376, 440)
    rg.fillStyle = '#1e3346'; rg.fillRect(36, 56, 312, 142); rg.strokeRect(36, 56, 312, 142)
    rg.fillStyle = '#e02828'; rg.fillRect(26, 316, 48, 36); rg.strokeRect(26, 316, 48, 36)
    rg.fillRect(310, 316, 48, 36); rg.strokeRect(310, 316, 48, 36)
    rg.fillStyle = '#222b33'; rg.fillRect(102, 310, 180, 76); rg.strokeRect(102, 310, 180, 76)
    const rearMat = C.makeToonMat(T, gradientMap, {map: C.makeCanvasTex(T, rearCv, maxAniso, false)})

    // Cream roof with metallic ink rib lines (looks crisp in high crane shot f0850!)
    const roofCv = document.createElement('canvas'); roofCv.width = 512; roofCv.height = 192
    const rfg = roofCv.getContext('2d')
    rfg.fillStyle = '#e6dcc2'; rfg.fillRect(0, 0, 512, 192)
    rfg.strokeStyle = INK; rfg.lineWidth = 6; rfg.strokeRect(3, 3, 506, 186)
    rfg.strokeStyle = 'rgba(11,28,41,0.42)'; rfg.lineWidth = 3
    for (let rx = 64; rx < 512; rx += 64) { rfg.beginPath(); rfg.moveTo(rx, 8); rfg.lineTo(rx, 184); rfg.stroke() }
    const roofMat = C.makeToonMat(T, gradientMap, {map: C.makeCanvasTex(T, roofCv, maxAniso, false)})

    const sideA = C.makeToonMat(T, gradientMap, {map: makeBusSideTex(false)})
    const sideB = C.makeToonMat(T, gradientMap, {map: makeBusSideTex(true)})

    const body = new T.Mesh(new T.BoxGeometry(8.6, 2.48, 2.34), [
      frontMat, rearMat, roofMat, darkMat, sideA, sideB,
    ])
    body.position.set(0, 1.56, 0)
    body.userData.role = 'solid_3d_prop'
    C.addInkOutline(T, body, {thresholdDeg: 25, opacity: 0.94})
    group.add(body)

    // 3D Roof ventilation hatches with crisp dark ink outlines
    for (const vx of [-2.4, 0.2, 2.4]) {
      const vent = C.makeBox(T, gradientMap, 0.92, 0.14, 0.78, {color: '#d8ceb2'}, {opacity: 0.92})
      vent.position.set(vx, 2.86, 0); group.add(vent)
    }
    // 3D Side mirrors
    for (const mz of [-1.26, 1.26]) {
      const mir = C.makeBox(T, gradientMap, 0.16, 0.36, 0.12, darkMat, {opacity: 0.92})
      mir.position.set(4.15, 1.85, mz); group.add(mir)
    }
    // 4 3D Bus Wheels
    for (const wx of [-2.6, 2.4]) for (const wz of [-1.08, 1.08]) {
      const tire = C.makeCyl(T, gradientMap, 0.44, 0.44, 0.28, 12, darkMat, {opacity: 0.90})
      tire.rotation.x = Math.PI / 2; tire.position.set(wx, 0.44, wz); group.add(tire)
      const rim = C.makeCyl(T, gradientMap, 0.22, 0.22, 0.30, 10, chromeMat, {opacity: 0.85})
      rim.rotation.x = Math.PI / 2; rim.position.set(wx, 0.44, wz); group.add(rim)
    }
    C.enableShadow(group, true, true)
    return {group}
  }

  function createSkywalkStairs3D(T, gradientMap, {x = -2.95, zTop = -16.2, zBottom = -10.8, yTop = 5.45} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'bts_skywalk_stairs_3d'
    group.userData.propType = '3d_solid'
    const concMat = C.makeToonMat(T, gradientMap, {color: '#889399'})
    const steelMat = C.makeToonMat(T, gradientMap, {color: '#2d3740'})
    const yellowMat = C.makeToonMat(T, gradientMap, {color: '#e5b82e'})

    const steps = 16
    const w = 1.65
    for (let i = 0; i < steps; i++) {
      const t = i / (steps - 1)
      const sy = 0.22 + (1 - t) * (yTop - 0.35)
      const sz = zTop + t * (zBottom - zTop)
      const step = C.makeBox(T, gradientMap, w, 0.26, 0.42, concMat)
      step.position.set(x, sy, sz); group.add(step)
      if (i % 4 === 0) {
        const edge = C.makeBox(T, gradientMap, w + 0.02, 0.04, 0.06, yellowMat, false)
        edge.position.set(x, sy + 0.14, sz + 0.19); group.add(edge)
      }
    }
    const landing = C.makeBox(T, gradientMap, w + 0.25, 0.34, 1.5, concMat)
    landing.position.set(x, yTop, zTop - 0.65); group.add(landing)
    const canopy = C.makeBox(T, gradientMap, w + 0.4, 0.14, Math.abs(zBottom - zTop) + 1.4, steelMat)
    canopy.position.set(x, yTop * 0.5 + 2.35, (zTop + zBottom) * 0.5)
    canopy.rotation.x = Math.atan2(yTop - 0.35, Math.abs(zBottom - zTop))
    group.add(canopy)
    for (const sx of [-w * 0.5 + 0.06, w * 0.5 - 0.06]) {
      for (const frac of [0.15, 0.5, 0.85]) {
        const py = 0.22 + (1 - frac) * (yTop - 0.35)
        const pz = zTop + frac * (zBottom - zTop)
        const post = C.makeBox(T, gradientMap, 0.08, 1.15, 0.08, steelMat, false)
        post.position.set(x + sx, py + 0.65, pz); group.add(post)
      }
    }
    C.enableShadow(group, true, true)
    return {group}
  }

  function createWinMotoStand3D(T, gradientMap, {maxAniso = 4} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'win_moto_stand_3d'
    group.userData.propType = '3d_solid'
    const orangeMat = C.makeToonMat(T, gradientMap, {color: '#e85d1a'})
    const steelMat = C.makeToonMat(T, gradientMap, {color: '#2c353d'})
    const seatMat = C.makeToonMat(T, gradientMap, {color: '#20262c'})
    const blueMat = C.makeToonMat(T, gradientMap, {color: '#2466a8'})

    // Orange Thai Win-Moto signboard on twin posts
    const cv = document.createElement('canvas'); cv.width = 512; cv.height = 192
    const g = cv.getContext('2d')
    g.fillStyle = '#eb5e1a'; g.fillRect(0, 0, 512, 192)
    g.strokeStyle = '#0B1C29'; g.lineWidth = 10; g.strokeRect(6, 6, 500, 180)
    g.fillStyle = '#fff9e6'; g.font = 'bold 58px "Loma", "Noto Sans Thai", sans-serif'; g.textAlign = 'center'
    g.fillText('วินมอเตอร์ไซค์', 256, 86)
    g.fillStyle = '#ffe259'; g.font = 'bold 40px "Loma", "Noto Sans Thai", sans-serif'
    g.fillText('ปากซอยอโศก • คิวรับจ้าง', 256, 148)
    const signTex = C.makeCanvasTex(T, cv, maxAniso, false)
    const signFaceMat = new T.MeshBasicMaterial({map: signTex, color: '#e2dcd4'})
    const board = C.makeBox(T, gradientMap, 1.48, 0.58, 0.12, steelMat)
    board.position.set(0, 2.25, 0); group.add(board)
    for (const fz of [0.068, -0.068]) {
      const face = new T.Mesh(new T.PlaneGeometry(1.40, 0.50), signFaceMat)
      face.position.set(0, 2.25, fz); if (fz < 0) face.rotation.y = Math.PI
      face.userData.role = 'decal_on_3d'; group.add(face)
    }
    for (const px of [-0.58, 0.58]) {
      const p = C.makeBox(T, gradientMap, 0.08, 2.25, 0.08, steelMat); p.position.set(px, 1.12, 0); group.add(p)
    }
    // Bench + parked 3D scooter silhouette
    const bench = C.makeBox(T, gradientMap, 1.42, 0.44, 0.46, blueMat); bench.position.set(0, 0.22, -0.35); group.add(bench)
    const scBody = C.makeBox(T, gradientMap, 1.45, 0.46, 0.44, orangeMat); scBody.position.set(0.1, 0.62, 0.65); group.add(scBody)
    const scSeat = C.makeBox(T, gradientMap, 0.72, 0.16, 0.36, seatMat); scSeat.position.set(-0.15, 0.88, 0.65); group.add(scSeat)
    const scHead = C.makeBox(T, gradientMap, 0.24, 0.42, 0.52, steelMat); scHead.position.set(0.62, 1.02, 0.65); group.add(scHead)
    for (const wx of [-0.48, 0.50]) {
      const w = C.makeCyl(T, gradientMap, 0.26, 0.26, 0.14, 10, seatMat)
      w.rotation.x = Math.PI / 2; w.position.set(wx + 0.1, 0.26, 0.65); group.add(w)
    }
    C.enableShadow(group, true, true)
    return {
      group,
      setNight(isNight) { signFaceMat.color.set(isNight ? '#ffffff' : '#ded8d0') },
    }
  }

  root.OneScenePackBkkStreet = {
    createShophouseRow3D,
    createBTSViaduct3D,
    createUtilityPolesAndCables3D,
    createShopLightbox3D,
    createThaiNoodleCart3D,
    createThaiSpiritShrine3D,
    createBMATrashBins3D,
    createBangkokTaxi3D,
    createBangkokBus3D,
    createSkywalkStairs3D,
    createWinMotoStand3D,
  }
})(typeof window !== 'undefined' ? window : globalThis)
