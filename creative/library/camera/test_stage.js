// Central Lightweight Test Stage for Camera Library Phase 2 (WebGL2 Three.js).
// Uses existing F3Rig/F3Wardrobe/P9 (W05/T05) + OneSceneCamera (read-only) + WITCameraAdapters.
// Zero edits to shared Engine or EP001 files.
(function (root) {
  const rad = Math.PI / 180
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x))
  const lerp = (a, b, t) => a + (b - a) * t
  const wrapDeg = (d) => (((d + 180) % 360) + 360) % 360 - 180

  function bleedAlpha(img, W) {
    const d = img.data
    let top = W, bottom = -1
    for (let i = 3; i < d.length; i += 4) {
      if (!d[i]) continue
      const y = (i / 4 / W) | 0
      if (y < top) top = y
      if (y > bottom) bottom = y
      if (d[i] < 32) continue
      for (const j of [i - 4, i + 4, i - 4 * W, i + 4 * W]) {
        if (j >= 3 && j < d.length && d[j] === 0) {
          d[j - 3] = d[i - 3]; d[j - 2] = d[i - 2]; d[j - 1] = d[i - 1]
        }
      }
    }
    return {top, bottom: bottom >= 0 ? bottom : W - 1}
  }

  function drawW05Skirt(g, p) {
    const [x, y] = p.hip
    const edges = p.legs.map((l) => lerp(l.h[0], l.knee[0], 0.62))
    const left = Math.min(x - 21, ...edges.map((v) => v - 13))
    const right = Math.max(x + 21, ...edges.map((v) => v + 13))
    const hem = y + 39
    const path = new Path2D(`M${x - 19} ${y - 10} L${x + 19} ${y - 10} L${right} ${hem} Q${x} ${hem + 6} ${left} ${hem} Z`)
    g.fillStyle = '#f8e0b1'; g.strokeStyle = '#151421'; g.lineWidth = 1.45; g.fill(path); g.stroke(path)
    g.save(); g.clip(path)
    for (let i = 1; i < 6; i++) {
      const b = lerp(left, right, i / 6)
      g.fillStyle = i % 2 ? '#100e2538' : '#100e251f'
      g.fill(new Path2D(`M${x + (i - 3) * 5} ${y} L${b} ${hem + 4} h-5 Z`))
    }
    g.restore()
  }

  root.initCameraLibStage = async ({width = 540, height = 960} = {}) => {
    const T = THREE
    const canvas = document.createElement('canvas')
    const gl = canvas.getContext('webgl2', {antialias: true, preserveDrawingBuffer: true})
    if (!gl) throw Error('Camera Library test stage requires WebGL2')
    const renderer = new T.WebGLRenderer({canvas, context: gl})
    renderer.setSize(width, height, false)
    renderer.outputColorSpace = T.SRGBColorSpace
    renderer.toneMapping = T.NoToneMapping

    const output = document.createElement('canvas')
    output.width = width; output.height = height
    const ctx = output.getContext('2d', {alpha: false, willReadFrequently: true})

    const scene = new T.Scene()
    scene.background = new T.Color('#1d2a3a')
    scene.fog = new T.Fog('#1d2a3a', 10, 26)
    const camera = new T.PerspectiveCamera(48, width / height, 0.05, 50)

    await F3Wardrobe.ready

    // Obstacle AABBs for automated camera-vs-scene clipping QA
    const obstacles = []
    const edgeMat = new T.LineBasicMaterial({color: '#0b1c29'})
    function addBox(w, h, d, x, y, z, col, parent = scene, trackObstacle = false) {
      const m = new T.Mesh(new T.BoxGeometry(w, h, d), new T.MeshBasicMaterial({color: col}))
      m.position.set(x, y, z)
      parent.add(m)
      m.add(new T.LineSegments(new T.EdgesGeometry(m.geometry), edgeMat))
      if (trackObstacle) {
        obstacles.push({min: [x - w / 2, y - h / 2, z - d / 2], max: [x + w / 2, y + h / 2, z + d / 2]})
      }
      return m
    }

    // 1. Floor + 1-metre yellow distance stripes (for tracking, parallax, and top-down clarity)
    addBox(9.0, 0.16, 11.0, 0, -0.08, 0.5, '#68737b')
    for (let z = -3; z <= 4; z++) {
      addBox(8.6, 0.008, 0.06, 0, 0.004, z, z === 0 ? '#e7ad28' : '#4a5661')
    }
    for (let x = -3; x <= 3; x += 2) {
      addBox(0.06, 0.008, 9.5, x, 0.005, 0.5, '#4e5b66')
    }

    // 2. 360-degree bay walls & architectural columns (no empty void from any angle)
    addBox(9.0, 4.2, 0.18, 0, 2.1, -4.4, '#2d3b4b', scene, true) // back wall
    addBox(9.0, 4.2, 0.18, 0, 2.1, 5.6, '#283442', scene, true)  // behind-cam wall
    addBox(0.18, 4.2, 10.2, -4.4, 2.1, 0.6, '#324152', scene, true) // left wall
    addBox(0.18, 4.2, 10.2, 4.4, 2.1, 0.6, '#324152', scene, true)  // right wall

    // Removable roof group (hidden automatically by CAM-AC-04 Top-Down Cutaway!)
    const roofGroup = new T.Group()
    addBox(9.0, 0.14, 10.2, 0, 4.15, 0.6, '#202b36', roofGroup)
    for (const pz of [-2.4, 0.0, 2.4]) {
      addBox(1.8, 0.05, 0.24, 0, 4.02, pz, '#fff1cc', roofGroup)
    }
    scene.add(roofGroup)

    // Side structural columns (for Dolly-Zoom / Parallax visual proof)
    for (const [cx, cz] of [[-2.1, -2.6], [2.1, -2.6], [-2.5, 0.8], [2.5, 0.8]]) {
      addBox(0.36, 4.0, 0.36, cx, 2.0, cz, '#50606d', scene, true)
    }

    // Foreground Reveal/Peek occluder pillar & near-plane Rack Focus prop (toggleable per shot)
    const peekPillar = addBox(0.46, 3.8, 0.34, 0.56, 1.9, 1.15, '#415362', scene, true)
    const nearPropGrp = new T.Group()
    addBox(0.36, 0.88, 0.36, -0.34, 0.44, 1.25, '#594538', nearPropGrp)
    addBox(0.12, 0.20, 0.12, -0.34, 0.98, 1.25, '#e7ad28', nearPropGrp) // yellow cup/prop near plane
    scene.add(nearPropGrp)

    // Background Thai reference sign on back wall (reads clearly in Dolly-Zoom & Wide)
    const signCv = document.createElement('canvas')
    signCv.width = 512; signCv.height = 128
    const sg = signCv.getContext('2d')
    sg.fillStyle = '#112233'; sg.fillRect(0, 0, 512, 128)
    sg.fillStyle = '#e7ad28'; sg.fillRect(0, 114, 512, 14)
    sg.fillStyle = '#edf4f6'; sg.font = 'bold 42px sans-serif'; sg.textAlign = 'center'
    sg.fillText('WIT CAMERA BAY 01', 256, 62)
    sg.fillStyle = '#8ad4f5'; sg.font = 'bold 26px sans-serif'
    sg.fillText('9:16  •  24 FPS  •  HD-2D', 256, 100)
    const signTex = new T.CanvasTexture(signCv)
    signTex.colorSpace = T.SRGBColorSpace
    const signMesh = new T.Mesh(new T.PlaneGeometry(2.6, 0.65), new T.MeshBasicMaterial({map: signTex}))
    signMesh.position.set(0, 2.25, -4.28)
    scene.add(signMesh)

    // 3. Existing F3/P9 Hero Standee (W05/T05)
    const W = 512, X = 256, Y = 455, density = 1.325
    const aCanvas = document.createElement('canvas')
    aCanvas.width = aCanvas.height = W
    const ag = aCanvas.getContext('2d', {alpha: true, willReadFrequently: true})
    const aTex = new T.CanvasTexture(aCanvas)
    aTex.colorSpace = T.SRGBColorSpace
    aTex.generateMipmaps = false; aTex.minFilter = T.LinearFilter; aTex.premultiplyAlpha = false
    const aMesh = new T.Mesh(
      new T.PlaneGeometry(1, 1),
      new T.MeshBasicMaterial({map: aTex, transparent: true, alphaTest: 0.42, depthTest: true, depthWrite: true})
    )
    aMesh.renderOrder = 3
    scene.add(aMesh)
    const sh = new T.Mesh(
      new T.CircleGeometry(0.22, 20),
      new T.MeshBasicMaterial({color: '#081018', transparent: true, opacity: 0.25, depthWrite: false})
    )
    sh.rotation.x = -Math.PI / 2; sh.position.y = 0.008; sh.renderOrder = 2
    scene.add(sh)

    // Calibrate once
    ag.setTransform(density, 0, 0, density, X, Y)
    const refPose = P9.pose({pair: 'W05/T05', angle: 0, motion: 'idle', turn: 0}, 0, 0)
    refPose.drawSkirt = drawW05Skirt
    P9.drawPart(ag, {pair: 'W05/T05', angle: 0, motion: 'idle', turn: 0}, refPose, null)
    const refBounds = bleedAlpha(ag.getImageData(0, 0, W, W), W)
    aMesh.scale.setScalar((1.68 / Math.max(1, refBounds.bottom - refBounds.top + 1)) * W)

    function drawActor(pos, actorYawDeg, motion, phase, camEye) {
      const camBearing = Math.atan2(camEye[0] - pos[0], camEye[2] - pos[2]) / rad
      const relYaw = wrapDeg(actorYawDeg - camBearing)
      ag.setTransform(1, 0, 0, 1, 0, 0); ag.clearRect(0, 0, W, W)
      ag.setTransform(density, 0, 0, density, X, Y); ag.lineJoin = ag.lineCap = 'round'
      const a = {pair: 'W05/T05', angle: relYaw, motion, turn: 0}
      const p = P9.pose(a, phase, phase)
      p.front = Math.cos(p.yaw) >= 0
      p.drawSkirt = drawW05Skirt
      P9.drawPart(ag, a, p, null)
      const img = ag.getImageData(0, 0, W, W)
      const bounds = bleedAlpha(img, W)
      aTex.image = img; aTex.needsUpdate = true
      aMesh.position.set(pos[0], 0, pos[2])
      aMesh.rotation.y = Math.atan2(camEye[0] - pos[0], camEye[2] - pos[2])
      const vtx = aMesh.geometry.attributes.position
      for (let i = 0; i < 4; i++) vtx.setY(i, (bounds.bottom + 1) / W - (i >= 2 ? 1 : 0))
      vtx.needsUpdate = true
      aMesh.geometry.computeBoundingSphere()
      sh.position.set(pos[0], 0.008, pos[2])
      return {relYaw: +relYaw.toFixed(1)}
    }

    function checkClipping(eye) {
      if (eye[1] < 0.16) return {clipped: true, reason: 'floor_penetration', minClearanceM: +(eye[1]).toFixed(3)}
      let minClear = 99
      for (const b of obstacles) {
        const dx = Math.max(b.min[0] - eye[0], 0, eye[0] - b.max[0])
        const dy = Math.max(b.min[1] - eye[1], 0, eye[1] - b.max[1])
        const dz = Math.max(b.min[2] - eye[2], 0, eye[2] - b.max[2])
        const dist = Math.hypot(dx, dy, dz)
        if (dist < minClear) minClear = dist
      }
      return {clipped: minClear < 0.08, reason: minClear < 0.08 ? 'obstacle_clip' : 'ok', minClearanceM: +minClear.toFixed(3)}
    }

    function renderShotFrame(spec, localF) {
      const A = root.WITCameraAdapters
      const opts = {...(spec.opts || {}), duration: spec.frames || 20}
      const res = spec.adapter === 'orbit8ViewQA'
        ? A.orbit8ViewQA(localF, opts)
        : A[spec.adapter](localF, opts)
      const pose = res.pose
      const meta = res.meta || {}

      roofGroup.visible = !meta.hideRoof
      peekPillar.visible = Boolean(spec.showPeekPillar)
      nearPropGrp.visible = Boolean(spec.showNearProp)

      const simF = meta.simFrame !== undefined ? meta.simFrame : localF
      const actorX = meta.actorX !== undefined ? meta.actorX : (spec.actorX ?? 0)
      const actorZ = spec.actorZ ?? 0
      const actorYaw = spec.actorYaw ?? 0
      const motion = spec.motion || 'idle'
      const phase = motion === 'idle' ? 0 : (simF / 24) * 1.4
      const actorInfo = drawActor([actorX, 0, actorZ], actorYaw, motion, phase, pose.eye)

      root.OneSceneCamera.applyCamera(camera, pose)
      renderer.render(scene, camera)

      ctx.clearRect(0, 0, width, height)
      ctx.drawImage(canvas, 0, 0)
      if (meta.blurPx > 0) A.applyWhipBlur(ctx, canvas, meta.blurPx, meta.whipDir)
      if (meta.dof) A.applyRackFocusOverlay(ctx, canvas, meta.dof, width, height)
      if (meta.overlay) A.applyPhonePeepholeOverlay(ctx, width, height, meta.overlay, localF)
      if (meta.impactFlash > 0) {
        ctx.fillStyle = `rgba(255,255,255,${meta.impactFlash.toFixed(2)})`
        ctx.fillRect(0, 0, width, height)
      }

      // Clean HUD banner with Camera ID + Label + DIR link
      ctx.save()
      ctx.fillStyle = 'rgba(11, 24, 38, 0.84)'
      ctx.fillRect(10, 10, width - 20, 46)
      ctx.fillStyle = '#e7ad28'
      ctx.font = 'bold 17px monospace'
      ctx.fillText(`${spec.camId}  |  ${spec.label}`, 20, 31)
      ctx.fillStyle = '#d4e4ee'
      ctx.font = 'bold 12px monospace'
      const extra = meta.viewDeg !== undefined ? `view=${meta.viewDeg}°` : `dir=${spec.dirLink || '-'}  fov=${pose.fov.toFixed(1)}°  f=${localF}/${(spec.frames || 8) - 1}`
      ctx.fillText(extra, 20, 48)
      ctx.restore()

      const clip = checkClipping(pose.eye)
      const projHead = new T.Vector3(actorX, 1.55, actorZ).project(camera)
      const projFoot = new T.Vector3(actorX, 0.0, actorZ).project(camera)
      return {
        png: output.toDataURL('image/png').split(',')[1],
        audit: {
          camId: spec.camId,
          label: spec.label,
          localFrame: localF,
          eye: pose.eye.map((v) => +v.toFixed(3)),
          tgt: pose.tgt.map((v) => +v.toFixed(3)),
          fov: +pose.fov.toFixed(2),
          rollDeg: +(pose.rollDeg || 0).toFixed(2),
          clip,
          actorInFrame: Math.abs(projHead.x) <= 1.05 && Math.abs(projHead.y) <= 1.05 && Math.abs(projFoot.y) <= 1.15,
          actorHeadNormY: +((1 - projHead.y) * 0.5).toFixed(3),
          actorRelYaw: actorInfo.relYaw,
        },
      }
    }

    // Programmatic parameterization test (Item 3: speed, intensity, distance, direction, duration)
    function runParamSensitivityTest() {
      const A = root.WITCameraAdapters
      const diff = (p1, p2) => +(
        Math.hypot(p1.eye[0] - p2.eye[0], p1.eye[1] - p2.eye[1], p1.eye[2] - p2.eye[2]) +
        Math.abs((p1.rollDeg || 0) - (p2.rollDeg || 0)) * 0.05 +
        Math.abs(p1.fov - p2.fov) * 0.05
      ).toFixed(4)
      const adapters = ['handheld', 'panicRun', 'cameraFall', 'impactShake', 'whipCut', 'dollyZoom', 'rackFocus', 'revealPeek', 'phonePeepholePOV', 'trackingShot', 'topDownCutaway']
      const report = {}
      for (const name of adapters) {
        const base = A[name](10, {duration: 20, speed: 1.0, intensity: 1.0, distance: 2.6, direction: 1}).pose
        const dSpeed = diff(base, A[name](10, {duration: 20, speed: 1.6, intensity: 1.0, distance: 2.6, direction: 1}).pose)
        const dInt = diff(base, A[name](10, {duration: 20, speed: 1.0, intensity: 1.8, distance: 2.6, direction: 1}).pose)
        const dDist = diff(base, A[name](10, {duration: 20, speed: 1.0, intensity: 1.0, distance: 3.4, direction: 1}).pose)
        const dDir = diff(base, A[name](10, {duration: 20, speed: 1.0, intensity: 1.0, distance: 2.6, direction: -1}).pose)
        const dDur = diff(base, A[name](10, {duration: 36, speed: 1.0, intensity: 1.0, distance: 2.6, direction: 1}).pose)
        report[name] = {dSpeed, dInt, dDist, dDir, dDur}
      }
      return report
    }

    root.renderShotFrame = renderShotFrame
    root.runParamSensitivityTest = runParamSensitivityTest
    return {ok: true, width, height}
  }
})(typeof window !== 'undefined' ? window : globalThis)
