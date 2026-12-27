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
    ['#e0b624', '#2d8a4e', '#2a6fb8', '#c93632'].forEach((hex, i) => {
      const m = C.makeBox(T, gradientMap, 0.30, 0.74, 0.29, {color: hex})
      m.position.set(0, 0.37, (i - 1.5) * 0.34); group.add(m)
    })
    C.enableShadow(group, true, true)
    return {group}
  }

  root.OneScenePackBkkStreet = {
    createShophouseRow3D,
    createBTSViaduct3D,
    createUtilityPolesAndCables3D,
    createShopLightbox3D,
    createThaiNoodleCart3D,
    createThaiSpiritShrine3D,
    createBMATrashBins3D,
  }
})(typeof window !== 'undefined' ? window : globalThis)
