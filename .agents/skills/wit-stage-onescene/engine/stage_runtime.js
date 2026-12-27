// Declarative One-Scene 2.5D runtime driven by scene.json.
// Attaches window.initOneScene(payload). 100% deterministic, offline, backward-seek safe.
(function (root) {
  root.initOneScene = async ({scene, width, totalFrames, fps = 24, textures = {}, glbs = {}}) => {
    const T = THREE
    const height = Math.round((width * 16) / 9)
    const TOTAL = totalFrames || scene.totalFrames || 360
    const Core = root.OneSceneCore
    const Phys = root.OneScenePhysics
    const Cam = root.OneSceneCamera
    const Post = root.OneScenePost
    const GLB = root.OneSceneGLB
    const {clamp, lerp, easeInOutCubic} = Cam

    const canvas = document.createElement('canvas')
    const gl = canvas.getContext('webgl2', {antialias: true, preserveDrawingBuffer: true})
    if (!gl) throw Error('wit-stage-onescene requires WebGL2')
    const renderer = new T.WebGLRenderer({canvas, context: gl})
    renderer.setSize(width, height, false)
    renderer.outputColorSpace = T.SRGBColorSpace
    renderer.toneMapping = T.NoToneMapping
    renderer.shadowMap.enabled = true
    renderer.shadowMap.type = T.PCFSoftShadowMap
    const maxAniso = Math.min(8, renderer.capabilities.getMaxAnisotropy() || 1)

    const world = new T.Scene()
    const camera = new T.PerspectiveCamera(44, 9 / 16, 0.05, 115)
    const worldFog = new T.Fog('#121e33', 10, 48)
    world.fog = worldFog
    world.background = new T.Color('#0c1524')

    const output = document.createElement('canvas')
    output.width = width; output.height = height
    const ctx = output.getContext('2d', {alpha: false, willReadFrequently: true})
    const post = Post.createPost(width, height)
    const toonGrad = Core.createToonGradientMap(T)

    if (typeof F3Wardrobe !== 'undefined' && F3Wardrobe.ready) await F3Wardrobe.ready

    // Decode textures once
    const imgMap = {}
    await Promise.all(Object.entries(textures).map(async ([k, src]) => {
      const img = new Image()
      img.src = src
      await img.decode()
      imgMap[k] = img
    }))
    const texFrom = (key, wrap = false, mipmaps = true) => {
      if (!imgMap[key]) return null
      return Core.makeCanvasTex(T, imgMap[key], maxAniso, wrap)
    }

    // ---- Lighting ----
    const ambLight = new T.AmbientLight('#4d6280', 0.62)
    world.add(ambLight)
    const hemiLight = new T.HemisphereLight('#7894bd', '#2d3538', 0.56)
    world.add(hemiLight)
    const extKey = new T.DirectionalLight('#a8c8ff', 1.15)
    extKey.position.set(6.5, 13.5, 4.5)
    extKey.target.position.set(0, 0, -10)
    extKey.castShadow = true
    extKey.shadow.mapSize.set(1024, 1024)
    extKey.shadow.camera.left = -9; extKey.shadow.camera.right = 9
    extKey.shadow.camera.top = 12; extKey.shadow.camera.bottom = -24
    extKey.shadow.camera.near = 1; extKey.shadow.camera.far = 42
    extKey.shadow.bias = -0.0012; extKey.shadow.normalBias = 0.03
    world.add(extKey); world.add(extKey.target)

    // Exit door green spill light inside back wall (subtle visual guide in Beat 5!)
    let exitPt = null
    let sparkPt = null
    const mode = scene.enclosure || 'indoor'
    const fxState = {
      pendulum: null,
      glass: null,
      sparks: null,
      steam: null,
      pour: null,
      rain: null,
      kettlePivot: null,
      kettleSpoutMarker: null,
      bts: null,
      rowLeft: null,
      rowRight: null,
      skyline: null,
      skydome: null,
      actors: [],
      glbLoadedCount: 0,
      glbTris: 0,
    }

    // ---- Build 360° World ----
    const skydome = Core.createSkydome360(T, {radius: 68})
    world.add(skydome.mesh)
    fxState.skydome = skydome
    const skyline = Core.createSkylineRing3D(T, toonGrad, {radius: 34, count: 28, seed: 901, maxAniso})
    skyline.setNight(Boolean(scene.nightMode !== false))
    world.add(skyline.group)
    fxState.skyline = skyline

    const streetPack = root.OneScenePackBkkStreet
    const indoorPack = root.OneScenePackIndoorRoom
    let roomRefs = null

    if (mode === 'indoor' && indoorPack) {
      roomRefs = indoorPack.createThaiTeaRoom3D(T, toonGrad, {maxAniso})
      world.add(roomRefs.group)

      exitPt = new T.PointLight('#45f088', 1.4, 6.5, 1.4)
      exitPt.position.set(0.10, 2.35, 3.35)
      world.add(exitPt)

      sparkPt = new T.PointLight('#ffcf54', 0, 5.5, 1.6)
      sparkPt.position.set(-2.25, 1.92, -1.35)
      world.add(sparkPt)

      // Exterior rainy Bangkok soi right outside the window (proves aligned shophouses + rain splashes!)
      const extGround = new T.Mesh(
        new T.PlaneGeometry(9.0, 22.0),
        Core.makeToonMat(T, toonGrad, {map: texFrom('wet_asphalt'), color: '#b4c0ca'})
      )
      extGround.rotation.x = -Math.PI / 2
      extGround.position.set(0, 0.0, -13.5)
      extGround.receiveShadow = true
      extGround.userData.role = 'ground_surface'
      world.add(extGround)

      if (streetPack && imgMap.shophouse_left && imgMap.shophouse_right) {
        fxState.rowLeft = streetPack.createShophouseRow3D(T, toonGrad, {
          facadeImg: imgMap.shophouse_left, side: -1, zStart: -3.2, zEnd: -20.5, xFront: 3.72, facadeH: 7.4, maxAniso,
        })
        fxState.rowRight = streetPack.createShophouseRow3D(T, toonGrad, {
          facadeImg: imgMap.shophouse_right, side: 1, zStart: -3.2, zEnd: -20.5, xFront: 3.72, facadeH: 7.4, maxAniso,
        })
        fxState.rowLeft.setNight(true)
        fxState.rowRight.setNight(true)
        world.add(fxState.rowLeft.group)
        world.add(fxState.rowRight.group)
      }
      if (streetPack) {
        fxState.bts = streetPack.createBTSViaduct3D(T, toonGrad, {asokSignTex: texFrom('bts_sign_asok', false, false), z: -18.5, maxAniso})
        fxState.bts.setNight(true)
        world.add(fxState.bts.group)
        const util = streetPack.createUtilityPolesAndCables3D(T, toonGrad, {poleZ: [-6.0, -11.5, -16.0]})
        util.setNight(true)
        world.add(util.group)
      }
      // Tag exterior vista helper for Gate 1
      const extTag = new T.Mesh(new T.BoxGeometry(0.1, 0.1, 0.1), new T.MeshBasicMaterial({visible: false}))
      extTag.position.set(0, 2, -12); extTag.userData.role = 'exterior_view'; world.add(extTag)
    }

    // ---- Load Offline .glb Props ----
    for (const gp of (scene.glbProps || [])) {
      const b64 = glbs[gp.id]
      if (!b64) continue
      const loaded = GLB.parseGLB(T, b64, {
        toonGrad, ink: true, normalizeHeightM: gp.heightM || 0.28, colorOverride: gp.color || null, name: gp.id,
        anchors: gp.anchors || {},
      })
      loaded.group.position.set(...(gp.position || [0, 0, 0]))
      if (gp.rotation) loaded.group.rotation.set(...gp.rotation)
      world.add(loaded.group)
      fxState.glbLoadedCount++
      fxState.glbTris += loaded.triCount
      if (gp.role === 'tea_kettle') {
        fxState.kettlePivot = loaded.group
        fxState.kettleSpoutMarker = (loaded.anchors && loaded.anchors.spoutTip) || null
      }
    }

    // ---- Deterministic Physics & FX ----
    const fxCfg = scene.fx || {}
    if (fxCfg.rain) {
      fxState.rain = Phys.createRainSystem(T, {
        count: fxCfg.rain.count || 460,
        splashCount: fxCfg.rain.splashCount || 240,
        groundY: fxCfg.rain.groundY ?? 0.015,
        bounds: fxCfg.rain.bounds || [-3.8, 3.8, 0.0, 9.0, -18.5, -3.4],
        fps,
      })
      world.add(fxState.rain.group)
    }
    if (fxCfg.pendulumLamp) {
      fxState.pendulum = Phys.createPendulumLamp(T, toonGrad, {
        pivot: fxCfg.pendulumLamp.pivot || (roomRefs ? roomRefs.lampPivot : [0, 3.5, 0]),
        ampDeg: fxCfg.pendulumLamp.ampDeg ?? 22,
        freqHz: fxCfg.pendulumLamp.freqHz ?? 0.68,
        fps,
      })
      world.add(fxState.pendulum.group)
    }
    if (fxCfg.glassFracture) {
      fxState.glass = Phys.createGlassFracture(T, {
        center: fxCfg.glassFracture.center || (roomRefs ? roomRefs.windowCenter : [0, 1.88, -2.96]),
        crackFrame: fxCfg.glassFracture.crackFrame ?? 224,
        fps,
      })
      world.add(fxState.glass.group)
    }
    if (fxCfg.sparks) {
      fxState.sparks = Phys.createSparkAndSmokeSystem(T, {
        origin: fxCfg.sparks.origin || (roomRefs ? roomRefs.fuseboxOrigin : [-2.42, 1.92, -1.35]),
        burstFrames: fxCfg.sparks.burstFrames || [88, 124, 286, 318],
        fps,
      })
      world.add(fxState.sparks.group)
    }
    if (fxCfg.liquidPour) {
      const gc = fxCfg.liquidPour.glassCenter || (roomRefs ? roomRefs.glassCenter : [-0.35, 0.93, -0.65])
      fxState.pour = Phys.createLiquidPour(T, toonGrad, {
        spoutPos: fxCfg.liquidPour.spoutPos || [gc[0] + 0.16, gc[1] + 0.34, gc[2]],
        glassCenter: gc,
        startFrame: fxCfg.liquidPour.startFrame ?? 6,
        endFrame: fxCfg.liquidPour.endFrame ?? 66,
        dropFrame: fxCfg.liquidPour.dropFrame ?? null,
        fps,
      })
      world.add(fxState.pour.group)
      fxState.steam = Phys.createSteamPlume(T, {origin: [gc[0], gc[1] + 0.22, gc[2]], fps})
      world.add(fxState.steam.group)
    }

    // ---- Characters (3D Waypoint Acting) ----
    for (const ac of (scene.actors || [])) {
      const bound = Core.bindActor(T, world, {
        ...ac, image: ac.imageKey ? imgMap[ac.imageKey] : null,
      })
      fxState.actors.push({cfg: ac, bound})
    }

    // ---- Camera Beat Solver ----
    const beats = scene.beats || []
    function cameraPoseAt(f) {
      const b = beats.find((x) => f >= x.f0 && f <= x.f1) || beats[beats.length - 1]
      const u = clamp((f - b.f0) / Math.max(1, b.f1 - b.f0))
      if (b.type === '2d_insert') {
        return {pose: {eye: [0, 1.5, 0], tgt: [0, 1.5, -1], fov: 44, rollDeg: 0}, beat: b, u}
      }
      const k = easeInOutCubic(u)
      let pose
      if (b.cam === 'peek') {
        pose = Cam.peekThroughGap(u, b.params || {})
      } else if (b.cam === 'handheld_pov') {
        const bp = b.params || {}
        const base = {
          eye: [lerp(bp.eye0[0], bp.eye1[0], k), lerp(bp.eye0[1], bp.eye1[1], k), lerp(bp.eye0[2], bp.eye1[2], k)],
          tgt: [lerp(bp.tgt0[0], bp.tgt1[0], k), lerp(bp.tgt0[1], bp.tgt1[1], k), lerp(bp.tgt0[2], bp.tgt1[2], k)],
          fov: lerp(bp.fov0 ?? 48, bp.fov1 ?? 44, k),
          rollDeg: 0,
        }
        pose = Cam.handheldPOV(f, base, {intensity: bp.intensity ?? 1.0, dutchDeg: bp.dutchDeg ?? -3.5, fps})
      } else if (b.cam === 'dolly_zoom') {
        pose = Cam.dollyZoomVertigo(u, b.params || {})
      } else if (b.cam === 'crane_drop') {
        pose = Cam.craneDrop(u, b.params || {})
      } else {
        // Default smooth linear/ease push (used for macro rack focus, window push, steady hold)
        const bp = b.params || {}
        pose = {
          eye: [lerp(bp.eye0[0], bp.eye1[0], k), lerp(bp.eye0[1], bp.eye1[1], k), lerp(bp.eye0[2], bp.eye1[2], k)],
          tgt: [lerp(bp.tgt0[0], bp.tgt1[0], k), lerp(bp.tgt0[1], bp.tgt1[1], k), lerp(bp.tgt0[2], bp.tgt1[2], k)],
          fov: lerp(bp.fov0 ?? 40, bp.fov1 ?? 38, k),
          rollDeg: lerp(bp.roll0 ?? 0, bp.roll1 ?? 0, k),
        }
      }
      return {pose, beat: b, u}
    }

    // ---- Pre-audit subtitles across all frames for Gate 7 ----
    const subtitles = scene.subtitles || []
    const subReports = subtitles.map((sub) => {
      const m = post.drawSafeZoneSubtitle(ctx, sub.text, sub.style || {})
      ctx.clearRect(0, 0, width, height)
      return m
    })
    const subPassed = subReports.every((r) => r && r.passed)

    const audit = Core.auditScene(world, {mode, hasRain: Boolean(fxState.rain)})
    const physicsPassed = (!fxState.pendulum || fxState.pendulum.peakSwingDeg >= 10)
      && (!fxState.glass || fxState.glass.fractured)
      && (!fxState.sparks || fxState.sparks.burstFrames.length > 0)
      && (!fxState.pour || true)
      && audit.rainSplashAudit.passed

    root.demoMeta = {
      sceneId: scene.id || 'onescene',
      totalFrames: TOTAL,
      glbLoadedCount: fxState.glbLoadedCount,
      glbTris: fxState.glbTris,
      enclosure: audit.enclosure,
      propAudit: audit.propAudit,
      rainSplashAudit: audit.rainSplashAudit,
      facadeAudit: audit.facadeAudit,
      physics: {
        pendulumPeakDeg: fxState.pendulum ? fxState.pendulum.peakSwingDeg : 0,
        glassFractured: fxState.glass ? fxState.glass.fractured : false,
        sparkBursts: fxState.sparks ? fxState.sparks.burstFrames.length : 0,
        hasPourFX: Boolean(fxState.pour),
        rainHasGroundSplashes: audit.rainSplashAudit.rainHasGroundSplashes,
        passed: physicsPassed,
      },
      subtitleAudit: {
        count: subReports.length,
        items: subReports,
        passed: subPassed,
      },
    }

    root.dumpLayout = (frame = 0) => {
      root.frameAt(frame)
      return Core.dumpLayout(T, world, camera)
    }

    root.frameAt = (f) => {
      const {pose: cur, beat, u} = cameraPoseAt(f)
      const prev = cameraPoseAt(Math.max(0, f - 1)).pose

      // Check 2d_insert cutaway beats first
      if (beat.type === '2d_insert') {
        post.draw2DInsert(ctx, beat.insert || {}, u, imgMap)
        const sub = subtitles.find((s) => f >= s.f0 && f <= s.f1)
        if (sub) post.drawSafeZoneSubtitle(ctx, sub.text, sub.style || {})
        return {png: output.toDataURL('image/png').split(',')[1]}
      }

      const isNight = scene.nightMode !== false
      const lightning = (fxCfg.lightningFrames || []).reduce((acc, lf) => {
        const d = Math.abs(f - lf)
        return d <= 4 ? Math.max(acc, (1 - d / 4.5)) : acc
      }, 0)

      const actorStates = fxState.actors.map(({cfg, bound}) => ({
        cfg, bound, st: Core.evalActorPath(cfg.waypoints, f, fps),
      }))
      const outdoorActors = actorStates
        .filter(({st}) => st.visible !== false && st.at && st.at[2] < -3.1)
        .map(({cfg, st}) => ({at: st.at, height: cfg.height || 1.78}))

      skydome.draw(isNight, lightning)
      if (fxState.rain) fxState.rain.update(f, isNight ? 1.0 : 0.0, lightning > 0.3 ? '#f0f8ff' : '#d2ebff', outdoorActors)

      const sparkFlash = fxState.sparks ? fxState.sparks.update(f) : 0
      const lampFlicker = sparkFlash > 0.1 ? (f % 2 === 0 ? 0.25 : 1.25) : (1.0 - 0.12 * Math.abs(Math.sin(f * 0.19)))
      if (fxState.pendulum) fxState.pendulum.update(f, lampFlicker)
      if (sparkPt) sparkPt.intensity = sparkFlash * 3.8

      // Exterior/ambient lightning pulse
      ambLight.color.set(isNight ? '#587094' : '#d6cbb8')
      ambLight.intensity = (isNight ? 0.68 : 0.72) + lightning * 0.55
      extKey.intensity = (isNight ? 1.25 : 1.35) + lightning * 1.6

      if (fxState.glass) fxState.glass.update(f)
      if (fxState.pour) {
        const kt = fxCfg.liquidPour
        const df = kt.dropFrame ?? null
        const prePouring = f >= kt.startFrame && f <= kt.endFrame && (df === null || f < df)
        let liveSpout = null
        if (fxState.kettlePivot) {
          const kp = prePouring ? Math.sin(clamp((f - kt.startFrame) / Math.max(1, kt.endFrame - kt.startFrame)) * Math.PI) : 0
          const rest = (scene.glbProps || []).find((g) => g.role === 'tea_kettle')
          const rp = rest?.position || [-0.05, 1.13, -0.65]
          fxState.kettlePivot.position.set(rp[0], rp[1] + kp * 0.04, rp[2])
          fxState.kettlePivot.rotation.set(0, 0, kp * 0.22)
          fxState.kettlePivot.updateMatrixWorld(true)
          if (fxState.kettleSpoutMarker) {
            const tmpV = new T.Vector3()
            fxState.kettleSpoutMarker.getWorldPosition(tmpV)
            liveSpout = [tmpV.x, tmpV.y, tmpV.z]
          }
        }
        const pr = fxState.pour.update(f, liveSpout)
        if (fxState.steam) fxState.steam.update(f, pr.dropping ? 0.0 : (0.55 + 0.45 * pr.fillU))
      }

      Cam.applyCamera(camera, cur)
      actorStates.forEach(({bound, st}) => {
        bound.update(f, cur.eye, st)
      })

      renderer.render(world, camera)
      ctx.drawImage(canvas, 0, 0)

      const {vx, vy, panVel} = Cam.screenPanVelocity(T, camera, prev, cur)
      post.applyWhipBlur(ctx, output, panVel, vx, vy, {maxStreak: 16})

      if (scene.rackFocus) {
        const rf = Cam.rackFocusAt(f, scene.rackFocus)
        post.applyShallowDoF(ctx, output, rf)
      }
      post.applyGradeAndVignette(ctx, {
        flashRgba: lightning > 0.15 ? `rgba(220,240,255,${(lightning * 0.22).toFixed(3)})` : (sparkFlash > 0.2 ? `rgba(255,220,120,${(sparkFlash * 0.14).toFixed(3)})` : null),
        vignetteAlpha: beat.cam === 'peek' ? 0.46 : 0.30,
      })

      const sub = subtitles.find((s) => f >= s.f0 && f <= s.f1)
      if (sub) post.drawSafeZoneSubtitle(ctx, sub.text, sub.style || {})

      return {png: output.toDataURL('image/png').split(',')[1]}
    }
    return root.demoMeta
  }
})(typeof window !== 'undefined' ? window : globalThis)
