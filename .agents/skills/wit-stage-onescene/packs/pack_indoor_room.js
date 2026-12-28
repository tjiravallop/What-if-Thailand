// Pluggable 360° Enclosed Thai Indoor Room Pack ("ห้องชาไทยตึกแถวคืนฝนตก").
// Attaches window.OneScenePackIndoorRoom. All 4 walls + ceiling + floor + open street window.
(function (root) {
  function makeTileFloorTex(T, maxAniso = 4) {
    const cv = document.createElement('canvas')
    cv.width = 256; cv.height = 256
    const g = cv.getContext('2d')
    for (let r = 0; r < 8; r++) {
      for (let c = 0; c < 8; c++) {
        g.fillStyle = (r + c) % 2 === 0 ? '#3e5c52' : '#d8d0be'
        g.fillRect(c * 32, r * 32, 32, 32)
        g.strokeStyle = 'rgba(11,28,41,0.28)'
        g.lineWidth = 2
        g.strokeRect(c * 32, r * 32, 32, 32)
      }
    }
    const tex = root.OneSceneCore.makeCanvasTex(T, cv, maxAniso, true)
    tex.repeat.set(4, 5)
    return tex
  }

  function makeWainscotWallTex(T, maxAniso = 4) {
    const cv = document.createElement('canvas')
    cv.width = 256; cv.height = 256
    const g = cv.getContext('2d')
    g.fillStyle = '#c8bca6'; g.fillRect(0, 0, 256, 152) // Vintage cream plaster upper
    g.fillStyle = '#385f57'; g.fillRect(0, 152, 256, 104) // Classic Thai teal wainscot lower
    g.fillStyle = '#5c3c24'; g.fillRect(0, 146, 256, 10) // Teak chair rail
    g.fillStyle = '#2c2017'; g.fillRect(0, 244, 256, 12) // Baseboard
    // Subtle plaster grain
    g.fillStyle = 'rgba(40,35,28,0.06)'
    for (let i = 0; i < 60; i++) {
      g.fillRect((i * 47) % 256, (i * 29) % 140, 12, 3)
    }
    return root.OneSceneCore.makeCanvasTex(T, cv, maxAniso, false)
  }

  function createThaiTeaRoom3D(T, toonGrad, {maxAniso = 4} = {}) {
    const C = root.OneSceneCore
    const group = new T.Group()
    group.name = 'thai_tea_room_360'
    group.userData.propType = '3d_solid'

    const W = 5.4, D = 6.8, H = 3.6
    const zBack = 3.8, zFront = -3.0 // window wall at z = -3.0, escape door wall at z = +3.8

    // Floor (indoor_floor)
    const floorMat = C.makeToonMat(T, toonGrad, {map: makeTileFloorTex(T, maxAniso)})
    const floor = new T.Mesh(new T.BoxGeometry(W, 0.12, D), floorMat)
    floor.position.set(0, -0.06, (zFront + zBack) * 0.5)
    floor.receiveShadow = true
    floor.userData.role = 'indoor_floor'
    group.add(floor)

    // Ceiling + teak timber rafters (indoor_ceiling)
    const ceilMat = C.makeToonMat(T, toonGrad, {color: '#4c4640'})
    const beamMat = C.makeToonMat(T, toonGrad, {color: '#3a271b'})
    const ceil = new T.Mesh(new T.BoxGeometry(W + 0.2, 0.16, D + 0.2), ceilMat)
    ceil.position.set(0, H + 0.08, (zFront + zBack) * 0.5)
    ceil.receiveShadow = true
    ceil.userData.role = 'indoor_ceiling'
    group.add(ceil)
    for (let bz = zFront + 0.8; bz <= zBack - 0.6; bz += 1.35) {
      const beam = C.makeBox(T, toonGrad, W, 0.18, 0.16, beamMat, {opacity: 0.72})
      beam.position.set(0, H - 0.09, bz); group.add(beam)
    }

    // 4 Solid 3D Walls (indoor_wall)
    const wallTex = makeWainscotWallTex(T, maxAniso)
    const wallMat = C.makeToonMat(T, toonGrad, {map: wallTex})
    const leftWall = new T.Mesh(new T.BoxGeometry(0.18, H, D), wallMat)
    leftWall.position.set(-W * 0.5 - 0.09, H * 0.5, (zFront + zBack) * 0.5)
    leftWall.userData.role = 'indoor_wall'; C.addInkOutline(T, leftWall, {opacity: 0.6}); group.add(leftWall)

    const rightWall = new T.Mesh(new T.BoxGeometry(0.18, H, D), wallMat)
    rightWall.position.set(W * 0.5 + 0.09, H * 0.5, (zFront + zBack) * 0.5)
    rightWall.userData.role = 'indoor_wall'; C.addInkOutline(T, rightWall, {opacity: 0.6}); group.add(rightWall)

    // Back wall with recessed rear wooden escape door + warm green EXIT sign
    const backWall = new T.Mesh(new T.BoxGeometry(W, H, 0.18), wallMat)
    backWall.position.set(0, H * 0.5, zBack + 0.09)
    backWall.userData.role = 'indoor_wall'; C.addInkOutline(T, backWall, {opacity: 0.6}); group.add(backWall)
    const door = C.makeBox(T, toonGrad, 1.05, 2.25, 0.10, {color: '#5a3620'})
    door.position.set(0.10, 1.125, zBack - 0.02); door.name = 'rear_escape_door'; group.add(door)
    const knob = C.makeCyl(T, toonGrad, 0.04, 0.04, 0.08, 8, {color: '#e5bf52'})
    knob.rotation.x = Math.PI / 2; knob.position.set(-0.28, 1.06, zBack - 0.08); group.add(knob)
    // Glowing green EXIT lightbox above escape door
    const exitCv = document.createElement('canvas')
    exitCv.width = 192; exitCv.height = 64
    const eg = exitCv.getContext('2d')
    eg.fillStyle = '#188a48'; eg.fillRect(0, 0, 192, 64)
    eg.strokeStyle = '#d4ffe2'; eg.lineWidth = 4; eg.strokeRect(4, 4, 184, 56)
    eg.fillStyle = '#ffffff'; eg.font = 'bold 34px sans-serif'; eg.textAlign = 'center'
    eg.fillText('EXIT', 96, 44)
    const exitMat = new T.MeshBasicMaterial({map: C.makeCanvasTex(T, exitCv, maxAniso, false)})
    const exitBox = C.makeBox(T, toonGrad, 0.72, 0.24, 0.10, {color: '#1b2620'})
    exitBox.position.set(0.10, 2.52, zBack - 0.05); group.add(exitBox)
    const exitFace = new T.Mesh(new T.PlaneGeometry(0.66, 0.20), exitMat)
    exitFace.position.set(0.10, 2.52, zBack - 0.108); exitFace.rotation.y = Math.PI
    exitFace.userData.role = 'decal_on_3d'; group.add(exitFace)

    // Front street-facing wall framed around open 2.2m x 1.65m window (x=[-1.1..1.1], y=[1.05..2.70])
    const frontWallGrp = new T.Group()
    frontWallGrp.name = 'front_window_wall'
    const addPier = (w, h, x, y) => {
      const m = new T.Mesh(new T.BoxGeometry(w, h, 0.22), wallMat)
      m.position.set(x, y, zFront)
      m.userData.role = 'indoor_wall'; C.addInkOutline(T, m, {opacity: 0.65})
      frontWallGrp.add(m)
    }
    addPier(1.6, H, -1.9, H * 0.5)   // Left pier
    addPier(1.6, H, 1.9, H * 0.5)    // Right pier
    addPier(2.2, 1.05, 0, 0.525)     // Under-window apron
    addPier(2.2, 0.90, 0, 3.15)      // Header above window
    // Deep wooden window frame & sill
    const woodMat = C.makeToonMat(T, toonGrad, {color: '#5a3a22'})
    const sill = C.makeBox(T, toonGrad, 2.38, 0.10, 0.38, woodMat)
    sill.position.set(0, 1.05, zFront + 0.04); frontWallGrp.add(sill)
    const head = C.makeBox(T, toonGrad, 2.38, 0.10, 0.32, woodMat)
    head.position.set(0, 2.70, zFront + 0.02); frontWallGrp.add(head)
    for (const sx of [-1.12, 1.12]) {
      const jamb = C.makeBox(T, toonGrad, 0.10, 1.72, 0.32, woodMat)
      jamb.position.set(sx, 1.88, zFront + 0.02); frontWallGrp.add(jamb)
    }
    group.add(frontWallGrp)

    // ---- Solid 3D Indoor Hero Props ----
    // 1. Wooden Thai Tea Counter
    const counter = new T.Group()
    counter.name = 'thai_tea_counter'
    counter.userData.propType = '3d_solid'
    const cBody = C.makeBox(T, toonGrad, 2.05, 0.88, 0.72, {color: '#5f3b22'})
    cBody.position.set(-0.35, 0.44, -0.65); counter.add(cBody)
    const cTop = C.makeBox(T, toonGrad, 2.18, 0.06, 0.84, {color: '#c8bfb0'})
    cTop.position.set(-0.35, 0.90, -0.65); counter.add(cTop)
    // Iconic red vintage Thai tea canister + condensed milk tins + stacked steel cups
    const teaTin = C.makeBox(T, toonGrad, 0.16, 0.24, 0.16, {color: '#c82824'})
    teaTin.position.set(-0.78, 1.05, -0.74); counter.add(teaTin)
    const tinLid = C.makeBox(T, toonGrad, 0.17, 0.04, 0.17, {color: '#e5b828'})
    tinLid.position.set(-0.78, 1.18, -0.74); counter.add(tinLid)
    for (let i = 0; i < 2; i++) {
      const can = C.makeCyl(T, toonGrad, 0.045, 0.045, 0.11, 10, {color: '#f0e7cf'})
      can.position.set(-0.56 + i * 0.12, 0.985, -0.78); counter.add(can)
    }
    const cup = C.makeCyl(T, toonGrad, 0.05, 0.042, 0.11, 10, {color: '#b8c4cc'})
    cup.position.set(0.08, 0.985, -0.72); counter.add(cup)
    group.add(counter)

    // 2. Slatted Wooden Divider Shelf specifically engineered for Beat 2 Peek Cam!
    // Vertical slats leave a wide cinematic window gap at x = [0.22..1.02], y = [1.28..1.98]
    const shelf = new T.Group()
    shelf.name = 'peek_divider_shelf'
    shelf.userData.propType = '3d_solid'
    const sWood = C.makeToonMat(T, toonGrad, {color: '#4e311d'})
    for (const px of [-0.14, 0.14, 1.06, 1.40]) {
      const post = C.makeBox(T, toonGrad, 0.08, 2.55, 0.24, sWood)
      post.position.set(px, 1.275, 0.52); shelf.add(post)
    }
    for (const sy of [0.65, 1.24, 2.02, 2.52]) {
      const plank = C.makeBox(T, toonGrad, 1.50, 0.07, 0.30, sWood)
      plank.position.set(0.62, sy, 0.52); shelf.add(plank)
    }
    // Ceramic teapots/jars flanking the Peek gap
    const jar1 = C.makeCyl(T, toonGrad, 0.09, 0.11, 0.24, 10, {color: '#8f472e'})
    jar1.position.set(0.08, 1.39, 0.52); shelf.add(jar1)
    const jar2 = C.makeCyl(T, toonGrad, 0.08, 0.09, 0.28, 10, {color: '#46747a'})
    jar2.position.set(1.12, 1.41, 0.52); shelf.add(jar2)
    group.add(shelf)

    // 3. Wall Electrical Fusebox (source of Beat 2/5 sparks + smoke!)
    const fuse = new T.Group()
    fuse.name = 'electrical_fusebox_3d'
    fuse.userData.propType = '3d_solid'
    const fBox = C.makeBox(T, toonGrad, 0.18, 0.52, 0.42, {color: '#5a6670'})
    fBox.position.set(-2.59, 1.92, -1.35); fuse.add(fBox)
    const fLid = C.makeBox(T, toonGrad, 0.04, 0.48, 0.38, {color: '#465058'})
    fLid.position.set(-2.40, 1.92, -1.52); fLid.rotation.y = -0.65; fuse.add(fLid)
    const pipe = C.makeCyl(T, toonGrad, 0.025, 0.025, 1.45, 6, {color: '#343c45'})
    pipe.position.set(-2.61, 2.86, -1.35); fuse.add(pipe)
    const boltCv = document.createElement('canvas'); boltCv.width = 64; boltCv.height = 64
    const bg = boltCv.getContext('2d')
    bg.fillStyle = '#f2c922'; bg.fillRect(0, 0, 64, 64)
    bg.fillStyle = '#181818'; bg.font = 'bold 42px sans-serif'; bg.textAlign = 'center'; bg.fillText('⚡', 32, 48)
    const hazFace = new T.Mesh(new T.PlaneGeometry(0.18, 0.18), new T.MeshBasicMaterial({map: C.makeCanvasTex(T, boltCv, 4)}))
    hazFace.position.set(-2.49, 1.92, -1.35); hazFace.rotation.y = Math.PI / 2
    hazFace.userData.role = 'decal_on_3d'; fuse.add(hazFace)
    group.add(fuse)

    // 4. Vintage Café Table + 2 Wooden Stools + Menu Board on right wall
    const cafe = new T.Group()
    cafe.name = 'cafe_table_stools'
    cafe.userData.propType = '3d_solid'
    const tblTop = C.makeBox(T, toonGrad, 0.88, 0.06, 0.88, {color: '#784c2c'})
    tblTop.position.set(1.78, 0.74, 1.45); cafe.add(tblTop)
    const tblLeg = C.makeCyl(T, toonGrad, 0.06, 0.08, 0.72, 8, {color: '#2c353d'})
    tblLeg.position.set(1.78, 0.36, 1.45); cafe.add(tblLeg)
    for (const sz of [0.82, 2.08]) {
      const seat = C.makeCyl(T, toonGrad, 0.20, 0.20, 0.05, 10, {color: '#8c5a34'})
      seat.position.set(1.78, 0.48, sz); cafe.add(seat)
      const sLeg = C.makeCyl(T, toonGrad, 0.04, 0.06, 0.46, 6, {color: '#3a271b'})
      sLeg.position.set(1.78, 0.23, sz); cafe.add(sLeg)
    }
    const menuBox = C.makeBox(T, toonGrad, 0.08, 0.82, 1.25, {color: '#28322c'})
    menuBox.position.set(2.65, 2.05, -0.35); cafe.add(menuBox)
    const menuCv = document.createElement('canvas'); menuCv.width = 256; menuCv.height = 172
    const mg = menuCv.getContext('2d')
    mg.fillStyle = '#1d2b24'; mg.fillRect(0, 0, 256, 172)
    mg.strokeStyle = '#c89b54'; mg.lineWidth = 8; mg.strokeRect(4, 4, 248, 164)
    mg.fillStyle = '#fff0c8'; mg.font = 'bold 34px "Noto Sans Thai",sans-serif'; mg.textAlign = 'center'
    mg.fillText('ชาไทยเย็น 45.-', 128, 66)
    mg.fillText('โอเลี้ยง 35.-', 128, 124)
    const menuFace = new T.Mesh(new T.PlaneGeometry(1.16, 0.74), new T.MeshBasicMaterial({map: C.makeCanvasTex(T, menuCv, maxAniso)}))
    menuFace.position.set(2.60, 2.05, -0.35); menuFace.rotation.y = -Math.PI / 2
    menuFace.userData.role = 'decal_on_3d'; cafe.add(menuFace)
    group.add(cafe)

    C.enableShadow(group, true, true)
    return {
      group,
      glassCenter: [-0.35, 0.93, -0.65],
      kettleAnchor: [-0.04, 1.18, -0.65],
      fuseboxOrigin: [-2.42, 1.92, -1.35],
      windowCenter: [0, 1.88, -2.96],
      lampPivot: [-0.25, 3.55, -0.85],
    }
  }

  root.OneScenePackIndoorRoom = {createThaiTeaRoom3D}
})(typeof window !== 'undefined' ? window : globalThis)
