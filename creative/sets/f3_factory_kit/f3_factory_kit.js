/**
 * What If Thailand · TRUE F3 3D Factory & Turnstile Gate Modular Kit (f3_factory_kit.js)
 *
 * Exact T47/T48 Samut Prakan Factory palette (cool industrial slate-teal walls/trusses,
 * smooth epoxy floor with iconic Thai green walkway & bold yellow safety stripes,
 * warm golden-amber high-bay dome pendant cones, wire-mesh safety cages, stainless tripod
 * RFID turnstile gates, roll-up factory steel gate with chain lock, and stainless break table
 * with readable Thai night-shift smartphone & lunch props).
 *
 * Follows .agents/skills/wit-f3-3d-set/SKILL.md:
 * - Procedural PMREM IBL (offline 100%, ACES Filmic, soft shadows)
 * - Crisp #0e1e26 TRUE F3 ink edges on architectural & prop geometry
 * - Auto-calibrated Rig F standees (1 Three.js unit = 1 real-world meter, feet at y=0.000)
 * - G03 signature yellow-tape lanyard + seated/silhouette support without touching motion.js
 */
(function (global) {
  'use strict';

  const PALETTE = {
    ink:          '#0e1e26',
    wallDark:     '#1b323b',
    wallMid:      '#2b4a55',
    wallLight:    '#3b616e',
    trussSteel:   '#203942',
    epoxyBase:    '#7d999e',
    walkGreen:    '#2f7d58',
    safetyYellow: '#f4c41c',
    hazardDark:   '#16262d',
    machineTop:   '#5c848c',
    machineBase:  '#1d353f',
    stainless:    '#8baeb7',
    stainlessDk:  '#4b6c76',
    lampAmber:    '#ffd175',
    lampGlow:     '#ffab40',
    ledRed:       '#ff3b30',
    ledGreen:     '#2ee67a',
    ledAmber:     '#f5b82e',
    fogNight:     '#12242c',
    fogAlarm:     '#172229',
  };

  function seeded(seed) {
    let s = seed % 2147483647;
    if (s <= 0) s += 2147483646;
    return () => (s = (s * 16807) % 2147483647) / 2147483647;
  }

  function makeCanvasTex(w, h, drawFn, rx = 1, ry = 1, repeat = true) {
    const cv = document.createElement('canvas');
    cv.width = w; cv.height = h;
    drawFn(cv.getContext('2d'), w, h);
    const tex = new THREE.CanvasTexture(cv);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    if (repeat) {
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(rx, ry);
    }
    return tex;
  }

  /**
   * Procedural PMREM IBL matching T47/T48: cool teal industrial hall + warm golden-amber high-bay lamps.
   */
  function buildProceduralIBL(renderer) {
    const cv = document.createElement('canvas');
    cv.width = 512; cv.height = 256;
    const g = cv.getContext('2d');
    const gr = g.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0.00, '#132730');
    gr.addColorStop(0.45, '#2b4f5a');
    gr.addColorStop(0.56, '#4d737a');
    gr.addColorStop(1.00, '#1a2f36');
    g.fillStyle = gr;
    g.fillRect(0, 0, 512, 256);
    // Warm amber high-bay dome reflection hotspots across upper band
    for (let x = 42; x < 512; x += 84) {
      const rg = g.createRadialGradient(x, 58, 2, x, 58, 34);
      rg.addColorStop(0, 'rgba(255, 224, 150, 0.95)');
      rg.addColorStop(0.5, 'rgba(255, 170, 68, 0.35)');
      rg.addColorStop(1, 'rgba(255, 170, 68, 0)');
      g.fillStyle = rg;
      g.fillRect(x - 36, 20, 72, 76);
    }
    const tex = new THREE.CanvasTexture(cv);
    tex.mapping = THREE.EquirectangularReflectionMapping;
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    const pmrem = new THREE.PMREMGenerator(renderer);
    pmrem.compileEquirectangularShader();
    const env = pmrem.fromEquirectangular(tex).texture;
    tex.dispose();
    pmrem.dispose();
    return env;
  }

  function createWorld(canvas, { width = 540, height = 960, fov = 48 } = {}) {
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    renderer.setSize(width, height, false);
    renderer.setPixelRatio(1);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.12;
    if ('outputColorSpace' in renderer && THREE.SRGBColorSpace) {
      renderer.outputColorSpace = THREE.SRGBColorSpace;
    }

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(PALETTE.fogNight);
    scene.fog = new THREE.FogExp2(PALETTE.fogNight, 0.018);
    scene.environment = buildProceduralIBL(renderer);

    const camera = new THREE.PerspectiveCamera(fov, width / height, 0.08, 120);

    // Core T47/T48 industrial lighting rig (cool ambient teal + warm high-bay directional key + rim)
    const hemi = new THREE.HemisphereLight(0x8ec8d1, 0x203940, 0.95);
    scene.add(hemi);

    const key = new THREE.DirectionalLight(0xffd796, 1.45);
    key.position.set(4.5, 11.5, 5.5);
    key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.camera.near = 1;
    key.shadow.camera.far = 36;
    const sc = 14;
    key.shadow.camera.left = -sc; key.shadow.camera.right = sc;
    key.shadow.camera.top = sc;   key.shadow.camera.bottom = -sc;
    key.shadow.bias = -0.0005;
    scene.add(key);

    const fill = new THREE.DirectionalLight(0x6ec2cf, 0.65);
    fill.position.set(-7, 5, -4);
    scene.add(fill);

    const accentWarm = new THREE.PointLight(0xffb854, 2.2, 16, 1.4);
    accentWarm.position.set(0, 4.6, 0.5);
    scene.add(accentWarm);

    function setMood(mood = 'night_shift_2230') {
      if (mood === 'alarm_2245') {
        scene.background.set(PALETTE.fogAlarm);
        scene.fog.color.set(PALETTE.fogAlarm);
        scene.fog.density = 0.022;
        hemi.intensity = 0.78;
        key.color.set(0xffc97a);
        key.intensity = 1.25;
        accentWarm.color.set(0xff9b42);
        accentWarm.intensity = 2.0;
      } else {
        scene.background.set(PALETTE.fogNight);
        scene.fog.color.set(PALETTE.fogNight);
        scene.fog.density = 0.015;
        hemi.intensity = 0.98;
        key.color.set(0xffd796);
        key.intensity = 1.48;
        accentWarm.color.set(0xffbc5c);
        accentWarm.intensity = 2.3;
      }
    }

    return { renderer, scene, camera, setMood, lights: { hemi, key, fill, accentWarm } };
  }

  function createMaterials() {
    const inkLine = new THREE.LineBasicMaterial({ color: PALETTE.ink });
    const f3 = (color, opts = {}) => new THREE.MeshStandardMaterial({
      color,
      roughness: opts.roughness ?? 0.82,
      metalness: opts.metalness ?? 0.05,
      envMapIntensity: opts.envMapIntensity ?? 0.30,
      ...opts,
    });

    // 1. T47/T48 Factory Epoxy Floor with Iconic Green Walkway + Bold Yellow Safety Lines + Sheen
    const floorTex = makeCanvasTex(1024, 1024, (g, w, h) => {
      const rnd = seeded(4701);
      g.fillStyle = PALETTE.epoxyBase; g.fillRect(0, 0, w, h);
      // Subtle industrial epoxy sheen & concrete slab expansion seams
      for (let i = 0; i < 24; i++) {
        g.fillStyle = i % 2 === 0 ? 'rgba(210, 240, 242, 0.07)' : 'rgba(18, 38, 46, 0.06)';
        g.fillRect(rnd() * w, rnd() * h, 80 + rnd() * 160, 80 + rnd() * 160);
      }
      g.strokeStyle = 'rgba(22, 44, 52, 0.32)'; g.lineWidth = 3;
      for (let y = 0; y < h; y += 256) {
        g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke();
      }
      for (let x = 0; x < w; x += 256) {
        g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke();
      }
      // Iconic Thai Factory Green Pedestrian Walkway centered on X (approx 3.0m wide on 14m floor)
      const gx0 = w * 0.38, gw = w * 0.24;
      g.fillStyle = PALETTE.walkGreen;
      g.fillRect(gx0, 0, gw, h);
      // Subtle painted sheen stripe along walkway center
      const wgr = g.createLinearGradient(gx0, 0, gx0 + gw, 0);
      wgr.addColorStop(0, 'rgba(14,30,38,0.12)');
      wgr.addColorStop(0.5, 'rgba(170,240,210,0.10)');
      wgr.addColorStop(1, 'rgba(14,30,38,0.12)');
      g.fillStyle = wgr; g.fillRect(gx0, 0, gw, h);
      // Bold yellow safety lines flanking the green walkway
      const lineW = 18;
      g.fillStyle = PALETTE.safetyYellow;
      g.fillRect(gx0 - lineW, 0, lineW, h);
      g.fillRect(gx0 + gw, 0, lineW, h);
      g.strokeStyle = PALETTE.ink; g.lineWidth = 2;
      g.strokeRect(gx0 - lineW, 0, lineW, h);
      g.strokeRect(gx0 + gw, 0, lineW, h);
    }, 1, 3);

    // 2. Corrugated Industrial Metal-Sheet Wall (เมทัลชีทลอน + แนวคานเหล็กแนวนอน T47/T48)
    const wallTex = makeCanvasTex(512, 512, (g, w, h) => {
      g.fillStyle = PALETTE.wallMid; g.fillRect(0, 0, w, h);
      // Vertical corrugated sheet ribs
      for (let x = 0; x < w; x += 24) {
        g.fillStyle = 'rgba(255,255,255,0.06)'; g.fillRect(x, 0, 8, h);
        g.fillStyle = 'rgba(10,22,28,0.22)'; g.fillRect(x + 12, 0, 8, h);
      }
      // Concrete lower dado wall (1.3m masonry curb painted dark industrial teal-grey)
      g.fillStyle = '#25424d'; g.fillRect(0, h * 0.72, w, h * 0.28);
      g.fillStyle = '#4c7580'; g.fillRect(0, h * 0.72 - 8, w, 10);
      // Horizontal steel girts
      for (const gy of [110, 235, 360]) {
        g.fillStyle = '#192f38'; g.fillRect(0, gy, w, 14);
        g.strokeStyle = PALETTE.ink; g.lineWidth = 2;
        g.beginPath(); g.moveTo(0, gy); g.lineTo(w, gy); g.stroke();
      }
    }, 4, 1);

    // 3. Roll-Up Corrugated Steel Factory Gate Texture (ประตูม้วนโรงงานขนาดใหญ่)
    const rollupTex = makeCanvasTex(512, 512, (g, w, h) => {
      g.fillStyle = '#385863'; g.fillRect(0, 0, w, h);
      for (let y = 0; y < h; y += 16) {
        g.fillStyle = 'rgba(255,255,255,0.07)'; g.fillRect(0, y, w, 4);
        g.fillStyle = 'rgba(10,22,28,0.28)'; g.fillRect(0, y + 11, w, 5);
      }
      // Center vertical lock seam & heavy steel latch plate
      g.fillStyle = '#1e343d'; g.fillRect(w / 2 - 4, 0, 8, h);
      g.fillStyle = '#233b45'; g.fillRect(w / 2 - 34, h - 120, 68, 56);
      g.strokeStyle = PALETTE.ink; g.lineWidth = 4; g.strokeRect(w / 2 - 34, h - 120, 68, 56);
      // Bottom safety hazard bar along floor edge of door
      g.fillStyle = PALETTE.safetyYellow; g.fillRect(0, h - 34, w, 34);
      g.fillStyle = PALETTE.hazardDark;
      for (let x = -40; x < w + 40; x += 48) {
        g.beginPath();
        g.moveTo(x, h - 34); g.lineTo(x + 22, h - 34);
        g.lineTo(x + 4, h);  g.lineTo(x - 18, h);
        g.closePath(); g.fill();
      }
      g.strokeStyle = PALETTE.ink; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6);
    }, 1, 1, false);

    // 4. Yellow-Black Diagonal Safety Hazard Tape (แถบเตือนความปลอดภัย)
    const hazardTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.fillStyle = PALETTE.safetyYellow; g.fillRect(0, 0, w, h);
      g.fillStyle = PALETTE.hazardDark;
      for (let i = -h; i < w + h; i += 48) {
        g.beginPath();
        g.moveTo(i, 0); g.lineTo(i + 24, 0);
        g.lineTo(i - h + 24, h); g.lineTo(i - h, h);
        g.closePath(); g.fill();
      }
    }, 4, 1);

    // 5. Industrial Wire-Mesh Safety Cage Texture (รั้วตาข่ายกั้นเครื่องจักร T47/T48)
    const wireMeshTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.clearRect(0, 0, w, h);
      g.strokeStyle = '#182d36'; g.lineWidth = 4;
      for (let i = 0; i <= w; i += 24) {
        g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke();
        g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke();
      }
      g.strokeStyle = '#4e7480'; g.lineWidth = 1.5;
      for (let i = 0; i <= w; i += 24) {
        g.beginPath(); g.moveTo(i + 2, 0); g.lineTo(i + 2, h); g.stroke();
      }
    }, 2, 2);

    // 6. Brushed Stainless Steel Texture (เครื่องกั้นสามขา + โต๊ะสแตนเลส S53)
    const steelTex = makeCanvasTex(256, 256, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, w, h);
      gr.addColorStop(0.0, '#9abbc4');
      gr.addColorStop(0.45, '#779aa4');
      gr.addColorStop(0.75, '#8db0b9');
      gr.addColorStop(1.0, '#62838d');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      for (let y = 0; y < h; y += 3) {
        g.fillStyle = y % 6 === 0 ? 'rgba(255,255,255,0.06)' : 'rgba(14,30,38,0.05)';
        g.fillRect(0, y, w, 1);
      }
      g.strokeStyle = 'rgba(14,30,38,0.35)'; g.lineWidth = 4; g.strokeRect(2, 2, w - 4, h - 4);
    }, 1, 1);

    // 7. CNC / Industrial Machine Control Panel Texture (T47/T48)
    const machineTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.fillStyle = PALETTE.machineTop; g.fillRect(0, 0, w, h);
      // Lower cabinet doors
      g.fillStyle = PALETTE.machineBase; g.fillRect(12, 134, w - 24, 110);
      g.strokeStyle = PALETTE.ink; g.lineWidth = 4;
      g.strokeRect(12, 134, (w - 28) / 2, 110);
      g.strokeRect(16 + (w - 28) / 2, 134, (w - 28) / 2, 110);
      // Upper inspection window + control HMI screen & emergency stop button
      g.fillStyle = '#32515c'; g.fillRect(18, 22, 126, 92);
      g.strokeRect(18, 22, 126, 92);
      g.fillStyle = '#15272e'; g.fillRect(160, 26, 76, 54);
      g.fillStyle = '#4ad4c4'; g.fillRect(168, 34, 60, 32);
      // Green / Red industrial push buttons
      g.fillStyle = '#2ee67a'; g.beginPath(); g.arc(178, 98, 9, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#ff4b3e'; g.beginPath(); g.arc(208, 98, 9, 0, Math.PI * 2); g.fill();
      g.strokeStyle = PALETTE.ink; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6);
    }, 1, 1, false);

    return {
      inkLine,
      floor:       f3('#ffffff', { map: floorTex, roughness: 0.42, metalness: 0.08, envMapIntensity: 0.85 }),
      wall:        f3('#ffffff', { map: wallTex, roughness: 0.82, metalness: 0.08, envMapIntensity: 0.30 }),
      rollupDoor:  f3('#ffffff', { map: rollupTex, roughness: 0.72, metalness: 0.18, envMapIntensity: 0.55 }),
      truss:       f3(PALETTE.trussSteel, { roughness: 0.78, metalness: 0.22, envMapIntensity: 0.35 }),
      wallDark:    f3(PALETTE.wallDark, { roughness: 0.86 }),
      hazard:      f3('#ffffff', { map: hazardTex, roughness: 0.75 }),
      wireMesh:    new THREE.MeshStandardMaterial({ map: wireMeshTex, transparent: true, alphaTest: 0.2, side: THREE.DoubleSide, roughness: 0.65, metalness: 0.3 }),
      stainless:   f3('#ffffff', { map: steelTex, roughness: 0.32, metalness: 0.55, envMapIntensity: 1.35 }),
      stainlessDk: f3(PALETTE.stainlessDk, { roughness: 0.45, metalness: 0.42, envMapIntensity: 0.95 }),
      machineTop:  f3(PALETTE.machineTop, { roughness: 0.74, metalness: 0.14, envMapIntensity: 0.42 }),
      machineBase: f3(PALETTE.machineBase, { roughness: 0.82, metalness: 0.10 }),
      machineFace: f3('#ffffff', { map: machineTex, roughness: 0.72, metalness: 0.14, envMapIntensity: 0.45 }),
      safetyYellow:f3(PALETTE.safetyYellow, { roughness: 0.62 }),
      lampShade:   f3('#263f48', { roughness: 0.55, metalness: 0.30 }),
      lampBulb:    new THREE.MeshBasicMaterial({ color: '#fff2c2' }),
      lampCone:    new THREE.MeshBasicMaterial({ color: '#ffbe55', transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide }),
      glass:       f3('#89c2cc', { roughness: 0.12, metalness: 0.10, transparent: true, opacity: 0.38, envMapIntensity: 1.5 }),
      ledRed:      new THREE.MeshBasicMaterial({ color: PALETTE.ledRed }),
      ledGreen:    new THREE.MeshBasicMaterial({ color: PALETTE.ledGreen }),
      ledAmber:    new THREE.MeshBasicMaterial({ color: PALETTE.ledAmber }),
      ledOff:      f3('#243840', { roughness: 0.7 }),
    };
  }

  function addF3Box(parent, mats, material, x, y, z, w, h, d, opts = {}) {
    const geo = new THREE.BoxGeometry(w, h, d);
    const mesh = new THREE.Mesh(geo, material);
    mesh.position.set(x, y, z);
    if (opts.rx) mesh.rotation.x = opts.rx;
    if (opts.ry) mesh.rotation.y = opts.ry;
    if (opts.rz) mesh.rotation.z = opts.rz;
    mesh.castShadow = opts.castShadow ?? true;
    mesh.receiveShadow = opts.receiveShadow ?? true;
    if (opts.outline !== false) {
      mesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, opts.threshold ?? 24), mats.inkLine));
    }
    parent.add(mesh);
    return mesh;
  }

  /**
   * 1. Samut Prakan Factory Hall Shell (T47/T48 exact look: ribbed walls, gable roof trusses,
   *    warm-amber high-bay dome pendant cones, green+yellow epoxy walkway, overhead cable trays,
   *    and HOLLOW back doorway with real animatable Roll-Up Steel Gate + night loading bay + chain lock!).
   */
  function buildFactoryHall(parent, mats, { width = 14.0, length = 30.0, wallH = 6.2, backZ = -18.0 } = {}) {
    const g = new THREE.Group();
    const cz = backZ + length / 2;

    // Epoxy floor with green pedestrian walkway + yellow safety borders
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(width, length), mats.floor);
    floor.rotation.x = -Math.PI / 2;
    floor.position.set(0, 0, cz);
    floor.receiveShadow = true;
    g.add(floor);

    // Side corrugated metal walls + steel I-beam columns
    for (const sx of [-1, 1]) {
      const wx = sx * (width / 2);
      const wMesh = new THREE.Mesh(new THREE.PlaneGeometry(length, wallH), mats.wall);
      wMesh.position.set(wx, wallH / 2, cz);
      wMesh.rotation.y = sx < 0 ? Math.PI / 2 : -Math.PI / 2;
      wMesh.receiveShadow = true;
      g.add(wMesh);

      for (let z = backZ + 2; z <= backZ + length - 2; z += 5.0) {
        addF3Box(g, mats, mats.truss, wx - sx * 0.16, wallH / 2, z, 0.28, wallH, 0.28, { castShadow: false });
      }
    }

    // Front wall behind entrance (at backZ + length) so panning 180°+ never sees empty void!
    const frontWall = new THREE.Mesh(new THREE.PlaneGeometry(width, wallH + 1.8), mats.wall);
    frontWall.position.set(0, (wallH + 1.8) / 2, backZ + length);
    frontWall.rotation.y = Math.PI;
    g.add(frontWall);

    // HOLLOW Back industrial wall split cleanly around the 4.6m x 4.2m Roll-Up Steel Factory Gate!
    const gateW = 4.6, gateH = 4.2;
    const wingW = (width - gateW) / 2; // 4.7m each side
    const backL = new THREE.Mesh(new THREE.PlaneGeometry(wingW, wallH + 1.8), mats.wall);
    backL.position.set(-(gateW / 2 + wingW / 2), (wallH + 1.8) / 2, backZ);
    g.add(backL);
    const backR = new THREE.Mesh(new THREE.PlaneGeometry(wingW, wallH + 1.8), mats.wall);
    backR.position.set( (gateW / 2 + wingW / 2), (wallH + 1.8) / 2, backZ);
    g.add(backR);
    const transomH = (wallH + 1.8) - gateH;
    const backTop = new THREE.Mesh(new THREE.PlaneGeometry(gateW, transomH), mats.wall);
    backTop.position.set(0, gateH + transomH / 2, backZ);
    g.add(backTop);

    // Exterior Samut Prakan Night Loading Bay behind the hollow doorway (visible when roll-up gate opens!)
    const extFloor = new THREE.Mesh(new THREE.PlaneGeometry(14, 10), new THREE.MeshStandardMaterial({ color: '#1b2d34', roughness: 0.72 }));
    extFloor.rotation.x = -Math.PI / 2;
    extFloor.position.set(0, -0.02, backZ - 5.0);
    g.add(extFloor);
    const extBack = new THREE.Mesh(new THREE.PlaneGeometry(16, 9), new THREE.MeshBasicMaterial({ color: '#0d1b24' }));
    extBack.position.set(0, 4.5, backZ - 9.8);
    g.add(extBack);
    addF3Box(g, mats, mats.truss, -3.2, 2.6, backZ - 4.2, 0.24, 5.2, 0.24, { castShadow: false });
    addF3Box(g, mats, mats.truss,  3.2, 2.6, backZ - 4.2, 0.24, 5.2, 0.24, { castShadow: false });
    addF3Box(g, mats, mats.wallDark, 0, 5.2, backZ - 2.6, 8.6, 0.22, 5.2, { castShadow: false });
    const extLamp = new THREE.PointLight(0xffb85c, 1.4, 12, 1.6);
    extLamp.position.set(0, 4.6, backZ - 2.2);
    g.add(extLamp);

    // Animatable Roll-Up Steel Factory Gate (rolls cleanly UP into overhead drum housing via setRollupDoorOpen(0..1)!)
    const shutterPivot = new THREE.Group();
    shutterPivot.position.set(0, gateH, backZ + 0.10);
    const shutterGeo = new THREE.BoxGeometry(gateW, gateH, 0.12);
    shutterGeo.translate(0, -gateH / 2, 0); // anchor top edge at y = gateH so scale.y rolls smoothly upward!
    const shutterMesh = new THREE.Mesh(shutterGeo, mats.rollupDoor);
    shutterMesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(shutterGeo, 28), mats.inkLine));
    shutterPivot.add(shutterMesh);
    g.add(shutterPivot);

    // Heavy overhead shutter roller drum housing + yellow-black safety jambs
    addF3Box(g, mats, mats.hazard, -2.42, gateH / 2, backZ + 0.14, 0.22, gateH, 0.18, { castShadow: false });
    addF3Box(g, mats, mats.hazard,  2.42, gateH / 2, backZ + 0.14, 0.22, gateH, 0.18, { castShadow: false });
    addF3Box(g, mats, mats.truss,   0,    gateH + 0.24, backZ + 0.18, 5.2, 0.48, 0.42, { castShadow: false });

    // Heavy Steel Chain & Brass Padlock Prop across closed gate center (toggleable via setChainLocked for S53 & EP003!)
    const chainGroup = new THREE.Group();
    chainGroup.position.set(0, 0.95, backZ + 0.24);
    for (let cx = -0.34; cx <= 0.34; cx += 0.085) {
      const link = new THREE.Mesh(new THREE.TorusGeometry(0.036, 0.011, 6, 12), mats.stainlessDk);
      link.position.set(cx, Math.sin(cx * 5) * 0.025, 0);
      link.rotation.y = (Math.round(cx * 12) % 2) * (Math.PI / 2);
      chainGroup.add(link);
    }
    addF3Box(chainGroup, mats, mats.safetyYellow, 0, -0.07, 0.03, 0.09, 0.11, 0.04, { castShadow: false });
    chainGroup.visible = false;
    g.add(chainGroup);

    // Industrial green EXIT / Gate sign + red lock alarm beacon above roll-up door
    const exitTex = makeCanvasTex(256, 72, (ctx, w, h) => {
      ctx.fillStyle = '#1b7a4e'; ctx.fillRect(0, 0, w, h);
      ctx.strokeStyle = '#eef8f5'; ctx.lineWidth = 6; ctx.strokeRect(4, 4, w - 8, h - 8);
      ctx.fillStyle = '#eef8f5'; ctx.font = 'bold 30px "Noto Sans Thai", sans-serif';
      ctx.textAlign = 'center'; ctx.fillText('ประตูโรงงาน 2', w / 2, 46);
    }, 1, 1, false);
    const exitPlane = new THREE.Mesh(new THREE.PlaneGeometry(1.65, 0.44), new THREE.MeshBasicMaterial({ map: exitTex }));
    exitPlane.position.set(0, 4.92, backZ + 0.20);
    g.add(exitPlane);
    const alarmBeacon = addF3Box(g, mats, mats.ledOff, 1.15, 4.92, backZ + 0.22, 0.14, 0.18, 0.14, { outline: true, castShadow: false });

    // Ceiling & Pitched Steel Roof Trusses (โครงหลังคาเหล็กถัก T47/T48!)
    const ceil = new THREE.Mesh(new THREE.PlaneGeometry(width, length), mats.wallDark);
    ceil.rotation.x = Math.PI / 2;
    ceil.position.set(0, wallH + 1.15, cz);
    g.add(ceil);

    for (let z = backZ + 2.5; z <= backZ + length - 2.5; z += 4.5) {
      addF3Box(g, mats, mats.truss, 0, wallH - 0.15, z, width - 0.4, 0.16, 0.16, { castShadow: false });
      addF3Box(g, mats, mats.truss, -width * 0.25, wallH + 0.45, z, width * 0.52, 0.14, 0.14, { rz:  0.16, castShadow: false });
      addF3Box(g, mats, mats.truss,  width * 0.25, wallH + 0.45, z, width * 0.52, 0.14, 0.14, { rz: -0.16, castShadow: false });
      for (const vx of [-4.4, -2.2, 0, 2.2, 4.4]) {
        const vh = 1.05 - Math.abs(vx) * 0.12;
        addF3Box(g, mats, mats.truss, vx, wallH - 0.08 + vh / 2, z, 0.10, vh, 0.10, { outline: false, castShadow: false });
      }
      for (const lx of [-3.2, 0.0, 3.2]) {
        addF3Box(g, mats, mats.truss, lx, wallH - 0.52, z, 0.04, 0.72, 0.04, { outline: false, castShadow: false });
        const shade = new THREE.Mesh(new THREE.CylinderGeometry(0.14, 0.38, 0.26, 14), mats.lampShade);
        shade.position.set(lx, wallH - 0.96, z);
        g.add(shade);
        const bulb = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.28, 0.05, 14), mats.lampBulb);
        bulb.position.set(lx, wallH - 1.10, z);
        g.add(bulb);
        const cone = new THREE.Mesh(new THREE.ConeGeometry(1.45, 2.65, 16, 1, true), mats.lampCone);
        cone.position.set(lx, wallH - 2.40, z);
        g.add(cone);
      }
    }

    // Overhead industrial steel cable tray running down right production line (T47/T48 iconic detail!)
    addF3Box(g, mats, mats.stainlessDk, 3.65, 4.15, cz, 0.65, 0.10, length - 2, { castShadow: false });
    addF3Box(g, mats, mats.truss,       3.35, 4.24, cz, 0.05, 0.18, length - 2, { outline: false, castShadow: false });
    addF3Box(g, mats, mats.truss,       3.95, 4.24, cz, 0.05, 0.18, length - 2, { outline: false, castShadow: false });

    function setRollupDoorOpen(u = 0) {
      const lv = Math.max(0, Math.min(1, u));
      shutterPivot.scale.y = Math.max(0.05, 1 - lv * 0.92);
    }
    function setChainLocked(locked = false) {
      chainGroup.visible = !!locked;
      alarmBeacon.material = locked ? mats.ledRed : mats.ledOff;
    }

    parent.add(g);
    return { group: g, setRollupDoorOpen, setChainLocked };
  }

  /**
   * 2. T47/T48 Industrial Production Line (CNC housings, conveyors, wire-mesh safety cages,
   *    yellow-black floor hazard borders & 3-tier tower indicator lights).
   */
  function buildProductionLine(parent, mats, { side = 1, zStart = -14.5, count = 3 } = {}) {
    const g = new THREE.Group();
    const xBase = side * 4.35;
    for (let i = 0; i < count; i++) {
      const z = zStart + i * 5.2;
      const hPad = new THREE.Mesh(new THREE.PlaneGeometry(2.8, 4.5), mats.hazard);
      hPad.rotation.x = -Math.PI / 2;
      hPad.position.set(xBase, 0.008, z);
      g.add(hPad);
      const innerPad = new THREE.Mesh(new THREE.PlaneGeometry(2.45, 4.15), mats.wallDark);
      innerPad.rotation.x = -Math.PI / 2;
      innerPad.position.set(xBase, 0.011, z);
      g.add(innerPad);

      addF3Box(g, mats, mats.machineBase, xBase, 0.55, z, 1.95, 1.10, 2.05);
      addF3Box(g, mats, mats.machineTop,  xBase, 1.55, z, 1.85, 0.96, 1.95);
      const face = new THREE.Mesh(new THREE.PlaneGeometry(1.88, 1.92), mats.machineFace);
      face.position.set(xBase - side * 0.99, 1.05, z);
      face.rotation.y = side > 0 ? -Math.PI / 2 : Math.PI / 2;
      g.add(face);

      const tx = xBase - side * 0.65;
      addF3Box(g, mats, mats.stainlessDk, tx, 2.22, z - 0.5, 0.06, 0.42, 0.06, { outline: false, castShadow: false });
      addF3Box(g, mats, i === 0 ? mats.ledAmber : mats.ledGreen, tx, 2.48, z - 0.5, 0.11, 0.12, 0.11, { outline: false, castShadow: false });
      addF3Box(g, mats, mats.ledAmber, tx, 2.61, z - 0.5, 0.11, 0.10, 0.11, { outline: false, castShadow: false });

      const cz = z + 2.55;
      addF3Box(g, mats, mats.machineTop, xBase + side * 0.1, 0.95, cz, 1.10, 0.16, 2.85, { castShadow: false });
      const fenceX = xBase - side * 1.18;
      addF3Box(g, mats, mats.truss, fenceX, 1.05, cz - 1.3, 0.06, 2.10, 0.06, { outline: false, castShadow: false });
      addF3Box(g, mats, mats.truss, fenceX, 1.05, cz + 1.3, 0.06, 2.10, 0.06, { outline: false, castShadow: false });
      addF3Box(g, mats, mats.truss, fenceX, 2.08, cz, 0.06, 0.06, 2.65, { outline: false, castShadow: false });
      const meshPlane = new THREE.Mesh(new THREE.PlaneGeometry(2.55, 1.98), mats.wireMesh);
      meshPlane.position.set(fenceX, 1.05, cz);
      meshPlane.rotation.y = side > 0 ? -Math.PI / 2 : Math.PI / 2;
      g.add(meshPlane);
    }
    parent.add(g);
    return g;
  }

  /**
   * 3. Wall-to-Wall Thai Factory Security Checkpoint & Tripod Turnstile Gate (S48–S51).
   *    ZERO bypass gap across the entire 14.0m factory hall width:
   *    - Left (-7.0..-1.40): Wire-mesh security wall + Glass-and-Steel Guard Booth (ป้อม รปภ.) + Hinged Emergency Swing Gate (0..1)
   *    - Center (-1.40..+1.40): 3 stainless RFID tripod turnstiles (2 gated lanes, setScanState + setLaneOpen(0..1))
   *    - Right (+1.40..+7.0): Stainless barrier railing + Wire-mesh fence + EP001-style Double Sliding Staff Doors (setSideDoorOpen(0..1))!
   */
  function buildTurnstileGate(parent, mats, { z = 2.0 } = {}) {
    const g = new THREE.Group();
    g.position.set(0, 0, z);

    // Overhead industrial steel entry gantry with Thai factory sign + digital clock 22:30!
    addF3Box(g, mats, mats.truss, -2.55, 1.80, 0, 0.16, 3.60, 0.16);
    addF3Box(g, mats, mats.truss,  2.55, 1.80, 0, 0.16, 3.60, 0.16);
    addF3Box(g, mats, mats.truss,  0.00, 3.55, 0, 5.30, 0.18, 0.18);
    addF3Box(g, mats, mats.hazard, -2.55, 0.55, 0, 0.22, 1.10, 0.22);
    addF3Box(g, mats, mats.hazard,  2.55, 0.55, 0, 0.22, 1.10, 0.22);

    const signTex = makeCanvasTex(512, 112, (ctx, w, h) => {
      ctx.fillStyle = '#183742'; ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = PALETTE.safetyYellow; ctx.fillRect(0, 0, w, 12); ctx.fillRect(0, h - 12, w, 12);
      ctx.fillStyle = '#eefaf8';
      ctx.font = 'bold 34px "Noto Sans Thai", system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('ทางเข้าฝ่ายผลิต • แตะบัตรเข้ากะ', w / 2, 56);
      ctx.fillStyle = '#8de0d6';
      ctx.font = 'bold 20px monospace';
      ctx.fillText('PRODUCTION GATE 02  •  NIGHT SHIFT', w / 2, 88);
      ctx.strokeStyle = PALETTE.ink; ctx.lineWidth = 6; ctx.strokeRect(3, 3, w - 6, h - 6);
    }, 1, 1, false);
    addF3Box(g, mats, mats.truss, 0, 3.28, 0, 3.62, 0.82, 0.14, { castShadow: false });
    const sf = new THREE.Mesh(new THREE.PlaneGeometry(3.52, 0.74), new THREE.MeshBasicMaterial({ map: signTex }));
    sf.position.set(0, 3.28, 0.078); g.add(sf);
    const sb = new THREE.Mesh(new THREE.PlaneGeometry(3.52, 0.74), new THREE.MeshBasicMaterial({ map: signTex }));
    sb.position.set(0, 3.28, -0.078); sb.rotation.y = Math.PI; g.add(sb);

    // Digital red LED factory wall clock (22:30)
    const clkTex = makeCanvasTex(192, 72, (ctx, w, h) => {
      ctx.fillStyle = '#0e181d'; ctx.fillRect(0, 0, w, h);
      ctx.strokeStyle = '#3b5c66'; ctx.lineWidth = 6; ctx.strokeRect(3, 3, w - 6, h - 6);
      ctx.fillStyle = '#ff4b3e'; ctx.font = 'bold 44px monospace'; ctx.textAlign = 'center';
      ctx.fillText('22:30', w / 2, 52);
    }, 1, 1, false);
    addF3Box(g, mats, mats.wallDark, -1.15, 2.66, 0.06, 0.78, 0.30, 0.10, { castShadow: false });
    const clkF = new THREE.Mesh(new THREE.PlaneGeometry(0.70, 0.24), new THREE.MeshBasicMaterial({ map: clkTex }));
    clkF.position.set(-1.15, 2.66, 0.115); g.add(clkF);

    // =========================================================================
    // WALL-TO-WALL SECURITY BARRIER LINE (x = -7.0 to +7.0 — ZERO BYPASS GAPS!)
    // =========================================================================
    function addSecurityFenceSpan(x0, x1, zPos = 0, h = 2.40) {
      const w = x1 - x0, cx = (x0 + x1) / 2;
      // Lower solid industrial steel dado kick-wall (h = 1.05m)
      addF3Box(g, mats, mats.machineBase, cx, 0.525, zPos, w, 1.05, 0.12, { castShadow: false });
      addF3Box(g, mats, mats.safetyYellow, cx, 1.06, zPos, w, 0.05, 0.14, { outline: false, castShadow: false });
      // Upper full-height wire-mesh security panel (y = 1.08..h)
      const meshH = h - 1.08;
      const mPlane = new THREE.Mesh(new THREE.PlaneGeometry(w, meshH), mats.wireMesh);
      mPlane.position.set(cx, 1.08 + meshH / 2, zPos);
      g.add(mPlane);
      addF3Box(g, mats, mats.truss, cx, h, zPos, w + 0.06, 0.07, 0.08, { castShadow: false });
      addF3Box(g, mats, mats.truss, x0, h / 2, zPos, 0.08, h, 0.08, { castShadow: false });
      addF3Box(g, mats, mats.truss, x1, h / 2, zPos, 0.08, h, 0.08, { castShadow: false });
    }

    // A. LEFT WING (-7.0..-1.40): Fence (-7.0..-4.3) + Guard Booth (-4.3..-2.25) + Hinged Emergency Gate (-2.25..-1.40)
    addSecurityFenceSpan(-7.0, -4.30, 0, 2.55);

    // Enclosed Glass-and-Steel Security Guard Booth (ป้อม รปภ. x = -4.30..-2.25, z = -0.90..+0.90)
    const booth = new THREE.Group();
    booth.position.set(-3.275, 0, 0);
    // Lower enclosed steel walls + roof canopy
    addF3Box(booth, mats, mats.machineBase, 0, 0.52,  0.86, 2.05, 1.04, 0.10, { castShadow: false });
    addF3Box(booth, mats, mats.machineBase, 0, 0.52, -0.86, 2.05, 1.04, 0.10, { castShadow: false });
    addF3Box(booth, mats, mats.machineBase,  0.98, 0.52, 0, 0.10, 1.04, 1.72, { castShadow: false });
    addF3Box(booth, mats, mats.machineBase, -0.98, 0.52, 0, 0.10, 1.04, 1.72, { castShadow: false });
    addF3Box(booth, mats, mats.truss, 0, 2.58, 0, 2.22, 0.16, 2.02, { castShadow: false });
    // Corner mullions + glass glazing panes
    for (const bx of [-0.98, 0.98]) {
      for (const bz of [-0.86, 0.86]) {
        addF3Box(booth, mats, mats.truss, bx, 1.80, bz, 0.09, 1.56, 0.09, { castShadow: false });
      }
    }
    const gFront = new THREE.Mesh(new THREE.PlaneGeometry(1.88, 1.38), mats.glass);
    gFront.position.set(0, 1.76, 0.86); booth.add(gFront);
    const gBack = new THREE.Mesh(new THREE.PlaneGeometry(1.88, 1.38), mats.glass);
    gBack.position.set(0, 1.76, -0.86); gBack.rotation.y = Math.PI; booth.add(gBack);
    const gRight = new THREE.Mesh(new THREE.PlaneGeometry(1.62, 1.38), mats.glass);
    gRight.position.set(0.98, 1.76, 0); gRight.rotation.y = Math.PI / 2; booth.add(gRight);
    // Stainless pass-through security counter + interior desk lamp
    addF3Box(booth, mats, mats.stainless, 0, 1.06, 0.65, 1.84, 0.06, 0.52, { castShadow: false });
    const boothGlow = new THREE.PointLight(0xffd796, 1.2, 4.0, 1.6);
    boothGlow.position.set(0, 2.25, 0);
    booth.add(boothGlow);
    // "จุดตรวจ รปภ." header sign on booth fascia
    const gbTex = makeCanvasTex(256, 56, (ctx, w, h) => {
      ctx.fillStyle = '#183742'; ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = PALETTE.safetyYellow; ctx.fillRect(0, 0, w, 6);
      ctx.fillStyle = '#eefaf8'; ctx.font = 'bold 26px "Noto Sans Thai", sans-serif';
      ctx.textAlign = 'center'; ctx.fillText('จุดตรวจ รปภ.', w / 2, 39);
    }, 1, 1, false);
    const gbSignF = new THREE.Mesh(new THREE.PlaneGeometry(1.65, 0.34), new THREE.MeshBasicMaterial({ map: gbTex }));
    gbSignF.position.set(0, 2.58, 1.02); booth.add(gbSignF);
    const gbSignB = new THREE.Mesh(new THREE.PlaneGeometry(1.65, 0.34), new THREE.MeshBasicMaterial({ map: gbTex }));
    gbSignB.position.set(0, 2.58, -1.02); gbSignB.rotation.y = Math.PI; booth.add(gbSignB);
    g.add(booth);

    // Hinged Stainless Emergency Bypass Swing Gate (-2.25..-1.40, closes completely flush into left turnstile!)
    const bypassGatePivot = new THREE.Group();
    bypassGatePivot.position.set(-2.22, 0, 0);
    addF3Box(bypassGatePivot, mats, mats.stainless, 0.41, 0.98, 0, 0.82, 0.05, 0.05, { castShadow: false });
    addF3Box(bypassGatePivot, mats, mats.stainless, 0.41, 0.42, 0, 0.82, 0.05, 0.05, { castShadow: false });
    addF3Box(bypassGatePivot, mats, mats.stainless, 0.02, 0.56, 0, 0.05, 1.02, 0.05, { castShadow: false });
    addF3Box(bypassGatePivot, mats, mats.stainless, 0.80, 0.56, 0, 0.05, 1.02, 0.05, { castShadow: false });
    const noPassTex = makeCanvasTex(256, 128, (ctx, w, h) => {
      ctx.fillStyle = '#c83228'; ctx.fillRect(0, 0, w, h);
      ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 8; ctx.strokeRect(6, 6, w - 12, h - 12);
      ctx.fillStyle = '#ffffff'; ctx.font = 'bold 34px "Noto Sans Thai", sans-serif';
      ctx.textAlign = 'center'; ctx.fillText('ห้ามผ่าน', w / 2, 56);
      ctx.font = 'bold 22px "Noto Sans Thai", sans-serif';
      ctx.fillText('เฉพาะเจ้าหน้าที่', w / 2, 98);
    }, 1, 1, false);
    const npF = new THREE.Mesh(new THREE.PlaneGeometry(0.58, 0.30), new THREE.MeshBasicMaterial({ map: noPassTex }));
    npF.position.set(0.41, 0.70, 0.032); bypassGatePivot.add(npF);
    const npB = new THREE.Mesh(new THREE.PlaneGeometry(0.58, 0.30), new THREE.MeshBasicMaterial({ map: noPassTex }));
    npB.position.set(0.41, 0.70, -0.032); npB.rotation.y = Math.PI; bypassGatePivot.add(npB);
    g.add(bypassGatePivot);

    // B. RIGHT WING (+1.40..+7.0): Flush Stainless Barrier + EP001-Style Double Sliding Industrial Doors + Security Fence!
    // Flush short barrier connecting right turnstile (+1.40) to portal frame (+2.20)
    addSecurityFenceSpan(1.40, 2.25, 0, 2.55);

    // Hollow Portal Frame for EP001-Style Double Sliding Staff/Equipment Doors (x = +2.25..+4.15, h = 2.20m)
    const sdCenterX = 3.20, sdHalfW = 0.90, sdH = 2.20;
    addF3Box(g, mats, mats.truss, sdCenterX - sdHalfW - 0.05, 1.28, 0, 0.10, 2.56, 0.14, { castShadow: false });
    addF3Box(g, mats, mats.truss, sdCenterX + sdHalfW + 0.05, 1.28, 0, 0.10, 2.56, 0.14, { castShadow: false });
    addF3Box(g, mats, mats.truss, sdCenterX, 2.38, 0, sdHalfW * 2 + 0.20, 0.36, 0.14, { castShadow: false });

    function makeSlidingLeaf() {
      const leaf = new THREE.Group();
      // Lower painted industrial door kick-panel + upper glass vision window + stainless push bar
      addF3Box(leaf, mats, mats.machineTop, 0, 0.50, 0, sdHalfW - 0.02, 1.00, 0.06, { castShadow: false });
      addF3Box(leaf, mats, mats.truss, -(sdHalfW / 2 - 0.04), 1.60, 0, 0.06, 1.20, 0.06, { castShadow: false });
      addF3Box(leaf, mats, mats.truss,  (sdHalfW / 2 - 0.04), 1.60, 0, 0.06, 1.20, 0.06, { castShadow: false });
      addF3Box(leaf, mats, mats.truss, 0, 2.17, 0, sdHalfW - 0.02, 0.06, 0.06, { castShadow: false });
      const pane = new THREE.Mesh(new THREE.PlaneGeometry(sdHalfW - 0.14, 1.12), mats.glass);
      pane.position.set(0, 1.58, 0);
      leaf.add(pane);
      addF3Box(leaf, mats, mats.safetyYellow, 0, 1.12, 0.036, sdHalfW - 0.10, 0.08, 0.01, { outline: false, castShadow: false });
      addF3Box(leaf, mats, mats.safetyYellow, 0, 1.12, -0.036, sdHalfW - 0.10, 0.08, 0.01, { outline: false, castShadow: false });
      return leaf;
    }
    const sideDoorL = makeSlidingLeaf();
    const sideDoorR = makeSlidingLeaf();
    sideDoorL.position.set(sdCenterX - sdHalfW / 2, 0, 0);
    sideDoorR.position.set(sdCenterX + sdHalfW / 2, 0, 0);
    g.add(sideDoorL);
    g.add(sideDoorR);

    // Remaining right-wing security fence sealing flush into right factory wall (+4.15..+7.0)
    addSecurityFenceSpan(4.15, 7.0, 0, 2.55);

    // =========================================================================
    // C. CENTER TURNSTILE BANK (3 Stainless RFID Tripod Cabinets: -1.25, 0.0, +1.25)
    // =========================================================================
    const cabXs = [-1.25, 0.0, 1.25];
    const readers = [];
    for (let i = 0; i < cabXs.length; i++) {
      const cx = cabXs[i];
      addF3Box(g, mats, mats.stainless, cx, 0.50, 0, 0.30, 1.00, 1.18);
      addF3Box(g, mats, mats.stainlessDk, cx, 0.06, 0, 0.36, 0.12, 1.24);
      const padGroup = new THREE.Group();
      padGroup.position.set(cx, 1.02, 0.38);
      addF3Box(padGroup, mats, mats.wallDark, 0, 0.03, 0, 0.24, 0.05, 0.32, { rx: 0.24, castShadow: false });

      const scrCv = document.createElement('canvas');
      scrCv.width = 256; scrCv.height = 192;
      const sctx = scrCv.getContext('2d');
      const scrTex = new THREE.CanvasTexture(scrCv);
      if ('colorSpace' in scrTex && THREE.SRGBColorSpace) scrTex.colorSpace = THREE.SRGBColorSpace;
      const scrMesh = new THREE.Mesh(new THREE.PlaneGeometry(0.20, 0.15), new THREE.MeshBasicMaterial({ map: scrTex }));
      scrMesh.position.set(0, 0.068, 0.04);
      scrMesh.rotation.x = -Math.PI / 2 + 0.24;
      padGroup.add(scrMesh);

      const ledBar = addF3Box(padGroup, mats, mats.ledAmber, 0, -0.06, 0.22, 0.20, 0.06, 0.04, { outline: false, castShadow: false });
      const ledGlow = new THREE.PointLight(0xf5b82e, 0.9, 2.2, 1.6);
      ledGlow.position.set(0, 0.16, 0.15);
      padGroup.add(ledGlow);

      function drawScreen(state) {
        sctx.fillStyle = '#0e1b22'; sctx.fillRect(0, 0, 256, 192);
        const col = state === 'ok' ? '#2ee67a' : (state === 'fail' ? '#ff3b30' : '#f4c41c');
        sctx.strokeStyle = col; sctx.lineWidth = 10; sctx.strokeRect(8, 8, 240, 176);
        sctx.strokeStyle = col; sctx.lineWidth = 6;
        for (const r of [18, 32, 46]) {
          sctx.beginPath(); sctx.arc(128, 72, r, -Math.PI * 0.78, -Math.PI * 0.22); sctx.stroke();
        }
        sctx.fillStyle = col;
        sctx.font = 'bold 34px "Noto Sans Thai", system-ui, sans-serif';
        sctx.textAlign = 'center';
        const label = state === 'ok' ? 'ผ่าน • 22:30' : (state === 'fail' ? 'แตะบัตรใหม่' : 'แตะบัตร');
        sctx.fillText(label, 128, 134);
        sctx.fillStyle = '#b9dfe4'; sctx.font = 'bold 20px monospace';
        sctx.fillText(state === 'ok' ? 'ACCESS GRANTED' : (state === 'fail' ? 'NO READ' : 'RFID READY'), 128, 166);
        scrTex.needsUpdate = true;

        ledBar.material = state === 'ok' ? mats.ledGreen : (state === 'fail' ? mats.ledRed : mats.ledAmber);
        ledGlow.color.set(col);
        ledGlow.intensity = state === 'idle' ? 0.7 : 1.8;
      }
      drawScreen('idle');
      g.add(padGroup);

      let armPivot = null;
      if (i < 2) {
        armPivot = new THREE.Group();
        armPivot.position.set(cx + 0.16, 0.78, 0.02);
        const arm1 = new THREE.Mesh(new THREE.CylinderGeometry(0.020, 0.020, 0.92, 10), mats.stainless);
        arm1.rotation.z = Math.PI / 2;
        arm1.position.set(0.46, 0, 0);
        armPivot.add(arm1);
        const arm2 = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.62, 10), mats.stainless);
        arm2.rotation.z = Math.PI / 2 - 0.95;
        arm2.position.set(0.24, -0.26, 0.16);
        armPivot.add(arm2);
        g.add(armPivot);
      }
      readers.push({ drawScreen, armPivot, x: cx });
    }

    const waitLine = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 0.22), mats.hazard);
    waitLine.rotation.x = -Math.PI / 2;
    waitLine.position.set(0, 0.009, 1.15);
    g.add(waitLine);

    // 3D Hero Badge + Yellow-Taped Lanyard Prop (toggleable for S49 miss / S50 tap!)
    const heroBadge = new THREE.Group();
    const cardTex = makeCanvasTex(160, 220, (ctx, w, h) => {
      ctx.fillStyle = '#eef8f7'; ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = '#2b7a9b'; ctx.fillRect(0, 0, w, 44);
      ctx.fillStyle = '#ffffff'; ctx.font = 'bold 20px "Noto Sans Thai", sans-serif';
      ctx.textAlign = 'center'; ctx.fillText('พนักงานกะดึก', w / 2, 30);
      ctx.fillStyle = '#9dbec7'; ctx.fillRect(42, 62, 76, 84);
      ctx.fillStyle = '#24414d'; ctx.fillRect(24, 162, 112, 14);
      ctx.fillStyle = '#5a7e8a'; ctx.fillRect(36, 186, 88, 10);
      ctx.strokeStyle = PALETTE.ink; ctx.lineWidth = 6; ctx.strokeRect(3, 3, w - 6, h - 6);
    }, 1, 1, false);
    addF3Box(heroBadge, mats, new THREE.MeshStandardMaterial({ map: cardTex, roughness: 0.45 }), 0, 0, 0, 0.095, 0.135, 0.008);
    addF3Box(heroBadge, mats, mats.safetyYellow, 0, 0.082, 0, 0.036, 0.038, 0.016);
    addF3Box(heroBadge, mats, mats.safetyYellow, -0.09, 0.16, 0.03, 0.014, 0.22, 0.006, { rz: 0.65, outline: false });
    heroBadge.visible = false;
    g.add(heroBadge);

    function setLaneOpen(laneIdx, u = 0) {
      const lv = Math.max(0, Math.min(1, u));
      if (readers[laneIdx] && readers[laneIdx].armPivot) {
        readers[laneIdx].armPivot.rotation.z = -lv * 1.15;
      }
    }
    function setBypassGateOpen(u = 0) {
      const lv = Math.max(0, Math.min(1, u));
      bypassGatePivot.rotation.y = lv * 1.48; // swings inward (-Z) up to 85 deg!
    }
    function setSideDoorOpen(u = 0) {
      const lv = Math.max(0, Math.min(1, u));
      const slide = lv * (sdHalfW - 0.12);
      sideDoorL.position.x = sdCenterX - sdHalfW / 2 - slide;
      sideDoorR.position.x = sdCenterX + sdHalfW / 2 + slide;
    }

    parent.add(g);
    return {
      group: g,
      heroBadge,
      setScanState(cabIdx, state = 'idle') {
        if (readers[cabIdx]) readers[cabIdx].drawScreen(state);
        if (cabIdx === 2) setLaneOpen(1, state === 'ok' ? 0.55 : 0);
      },
      setLaneOpen,
      setBypassGateOpen,
      setSideDoorOpen,
    };
  }

  /**
   * 4. S53 Stainless-Steel Factory Break Table + Readable Smartphone ("กลุ่มกะดึก: ใครล็อกประตูโรงงาน?")
   *    + Thai translucent lunch bag (ถุงข้าว) + iced Thai coffee cup & canned coffee tightly grouped for 9:16!
   */
  function buildFactoryBreakTable(parent, mats, { x = 0.0, z = -10.4, rotY = 0 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;

    // Brushed stainless-steel factory table (1.44m x 0.80m x 0.76m tall)
    addF3Box(g, mats, mats.stainless, 0, 0.74, 0, 1.44, 0.055, 0.80);
    addF3Box(g, mats, mats.stainlessDk, 0, 0.69, 0, 1.34, 0.06, 0.70, { outline: false });
    for (const lx of [-0.64, 0.64]) {
      for (const lz of [-0.32, 0.32]) {
        addF3Box(g, mats, mats.stainlessDk, lx, 0.36, lz, 0.048, 0.72, 0.048);
      }
    }
    addF3Box(g, mats, mats.stainlessDk, 0, 0.16, -0.32, 1.28, 0.03, 0.03, { outline: false });
    addF3Box(g, mats, mats.stainlessDk, 0, 0.16,  0.32, 1.28, 0.03, 0.03, { outline: false });

    // 1. Light-colored Smartphone lying face-up centered cleanly on table (LINE กลุ่มกะดึก!)
    const phoneGroup = new THREE.Group();
    phoneGroup.position.set(0.0, 0.778, 0.12);
    phoneGroup.rotation.y = 0.10;
    addF3Box(phoneGroup, mats, new THREE.MeshStandardMaterial({ color: '#e2ecee', roughness: 0.32, metalness: 0.2 }), 0, 0, 0, 0.165, 0.015, 0.310);

    const screenTex = makeCanvasTex(360, 680, (ctx, w, h) => {
      ctx.fillStyle = '#d4e6f2'; ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = '#1b3544'; ctx.fillRect(0, 0, w, 112);
      ctx.fillStyle = '#9fe8e3'; ctx.font = 'bold 26px monospace'; ctx.fillText('22:45', 22, 36);
      ctx.fillStyle = '#ffffff'; ctx.font = 'bold 40px "Noto Sans Thai", system-ui, sans-serif';
      ctx.fillText('‹ กลุ่มกะดึก (28)', 18, 90);
      ctx.fillStyle = '#ffffff'; ctx.fillRect(24, 140, 232, 70);
      ctx.fillStyle = '#334e5c'; ctx.font = 'bold 26px "Noto Sans Thai", sans-serif';
      ctx.fillText('เข้าไลน์กันครบยัง', 40, 184);
      ctx.fillStyle = 'rgba(20,40,52,0.45)'; ctx.fillRect(118, 228, 124, 34);
      ctx.fillStyle = '#ffffff'; ctx.font = 'bold 22px monospace'; ctx.textAlign = 'center';
      ctx.fillText('22:45', w / 2, 252);
      ctx.textAlign = 'left';
      // HERO MESSAGE BUBBLE
      ctx.fillStyle = '#ffffff';
      ctx.fillRect(16, 282, 328, 194);
      ctx.strokeStyle = '#ff3b30'; ctx.lineWidth = 8; ctx.strokeRect(16, 282, 328, 194);
      ctx.fillStyle = '#1d5e7a'; ctx.font = 'bold 26px "Noto Sans Thai", sans-serif';
      ctx.fillText('พี่เอก (ไลน์ B)', 34, 322);
      ctx.fillStyle = '#0e1e26'; ctx.font = 'bold 48px "Noto Sans Thai", sans-serif';
      ctx.fillText('ใครล็อกประตู', 32, 386);
      ctx.fillText('โรงงาน?', 32, 446);
      ctx.fillStyle = '#d62828'; ctx.font = 'bold 26px "Noto Sans Thai", sans-serif';
      ctx.fillText('● ข้อความใหม่ 3 ข้อความ', 22, 526);
      ctx.fillStyle = '#eef5f8'; ctx.fillRect(0, h - 76, w, 76);
      ctx.strokeStyle = '#9bb8c4'; ctx.lineWidth = 3; ctx.strokeRect(18, h - 60, w - 36, 44);
    }, 1, 1, false);
    const scrPlane = new THREE.Mesh(new THREE.PlaneGeometry(0.150, 0.288), new THREE.MeshBasicMaterial({ map: screenTex }));
    scrPlane.rotation.x = -Math.PI / 2;
    scrPlane.position.set(0, 0.009, 0);
    phoneGroup.add(scrPlane);
    const phoneGlow = new THREE.PointLight(0x9fe8ff, 1.1, 1.4, 1.5);
    phoneGlow.position.set(0, 0.16, 0);
    phoneGroup.add(phoneGlow);
    g.add(phoneGroup);

    // 2. Thai Lunch Bag (ถุงข้าวหิ้วพลาสติกใส + กล่องข้าวโฟม วางชิดขวาของมือถือให้เห็นครบในเฟรม 9:16!)
    const bagGroup = new THREE.Group();
    bagGroup.position.set(0.24, 0.77, -0.05);
    bagGroup.rotation.y = -0.22;
    addF3Box(bagGroup, mats, new THREE.MeshStandardMaterial({ color: '#f6f2e4', roughness: 0.72 }), 0, 0.045, 0, 0.19, 0.085, 0.14);
    const bagMat = new THREE.MeshStandardMaterial({ color: '#d8ecef', roughness: 0.38, transparent: true, opacity: 0.65 });
    addF3Box(bagGroup, mats, bagMat, 0, 0.095, 0, 0.22, 0.18, 0.17, { outline: true });
    addF3Box(bagGroup, mats, bagMat, -0.055, 0.215, 0, 0.036, 0.085, 0.036, { rz: 0.24, outline: false });
    addF3Box(bagGroup, mats, bagMat,  0.055, 0.215, 0, 0.036, 0.085, 0.036, { rz: -0.24, outline: false });
    g.add(bagGroup);

    // 3. Iced Thai Coffee Cup (แก้วกาแฟเย็น + ฝา + หลอดเหลือง) + Canned Coffee on LEFT of phone!
    const cupGroup = new THREE.Group();
    cupGroup.position.set(-0.23, 0.77, -0.06);
    const cupGeo = new THREE.CylinderGeometry(0.048, 0.035, 0.155, 14);
    const cup = new THREE.Mesh(cupGeo, new THREE.MeshStandardMaterial({ color: '#6b3e24', roughness: 0.42 }));
    cup.position.y = 0.078;
    cup.add(new THREE.LineSegments(new THREE.EdgesGeometry(cupGeo, 35), mats.inkLine));
    cupGroup.add(cup);
    const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.050, 0.050, 0.018, 14), new THREE.MeshStandardMaterial({ color: '#dce8ea', roughness: 0.35 }));
    lid.position.y = 0.162;
    cupGroup.add(lid);
    const straw = new THREE.Mesh(new THREE.CylinderGeometry(0.0045, 0.0045, 0.105, 8), mats.safetyYellow);
    straw.position.set(0.01, 0.21, 0); straw.rotation.z = -0.18;
    cupGroup.add(straw);
    const canGeo = new THREE.CylinderGeometry(0.028, 0.028, 0.105, 12);
    const can = new THREE.Mesh(canGeo, new THREE.MeshStandardMaterial({ color: '#c48636', roughness: 0.35, metalness: 0.45 }));
    can.position.set(0.095, 0.053, 0.06);
    can.add(new THREE.LineSegments(new THREE.EdgesGeometry(canGeo, 35), mats.inkLine));
    cupGroup.add(can);
    g.add(cupGroup);

    // Stainless factory stools tucked beside table
    for (const sx of [-0.45, 0.45]) {
      const st = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.035, 14), mats.stainless);
      st.position.set(sx, 0.46, 0.62); g.add(st);
      addF3Box(g, mats, mats.stainlessDk, sx - 0.10, 0.23, 0.62, 0.03, 0.46, 0.03, { outline: false });
      addF3Box(g, mats, mats.stainlessDk, sx + 0.10, 0.23, 0.62, 0.03, 0.46, 0.03, { outline: false });
    }

    parent.add(g);
    return { group: g, phoneGroup };
  }

  /**
   * 5. Auto-Calibrated Rig F Standee (identical verified F3Motion.pose/project/draw math to Hospital & Taxi Kits,
   *    supports G03 yellow-tape lanyard, standard worker lanyard, dimmed background workers, and S53 silhouettes).
   */
  function createRigFStandee(scene, pairId, realHeightM = 1.65, opts = {}) {
    const cv = document.createElement('canvas');
    cv.width = 640; cv.height = 640;
    const ctx = cv.getContext('2d');
    const tex = new THREE.CanvasTexture(cv);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;

    const mat = new THREE.MeshStandardMaterial({
      map: tex, transparent: true, alphaTest: 0.42,
      roughness: 0.85, metalness: 0.0, envMapIntensity: 0.18,
      side: THREE.DoubleSide,
    });
    if (opts.dim) mat.color.set('#b7ced4');
    if (opts.silhouette) {
      mat.color.set('#14252d');
      mat.roughness = 0.95;
    }

    const geo = new THREE.PlaneGeometry(1, 1);
    geo.translate(0, 0.5, 0);
    const mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = !opts.silhouette;
    mesh.receiveShadow = false;
    mesh.renderOrder = 3;
    mesh.customDepthMaterial = new THREE.MeshDepthMaterial({
      depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.42,
    });
    mesh.visible = false;
    scene.add(mesh);

    const aoTex = makeCanvasTex(128, 128, (g, w, h) => {
      const gr = g.createRadialGradient(w / 2, h / 2, 4, w / 2, h / 2, w / 2);
      gr.addColorStop(0, 'rgba(14,30,38,0.48)');
      gr.addColorStop(0.55, 'rgba(14,30,38,0.18)');
      gr.addColorStop(1, 'rgba(14,30,38,0)');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
    }, 1, 1, false);
    const ao = new THREE.Mesh(
      new THREE.PlaneGeometry(0.92, 0.46),
      new THREE.MeshBasicMaterial({ map: aoTex, transparent: true, depthWrite: false })
    );
    ao.rotation.x = -Math.PI / 2;
    ao.position.y = 0.015;
    ao.visible = false;
    scene.add(ao);

    let yGroundOffset = 0;
    let boundRig = null;
    let isLocked = false;
    let lockedRotY = 0;

    function getRig() {
      if (!boundRig) boundRig = F3Wardrobe.bind(...pairId.split('/'));
      return boundRig;
    }

    function drawLanyardOverlay(g, p, angleDeg) {
      if ((!opts.lanyard && !opts.workerLanyard) || opts.silhouette) return;
      const nk = p.neck || [0, -170];
      const nx = nk[0], ny = nk[1];
      const isBack = (angleDeg >= 135 && angleDeg <= 225);
      g.save();
      g.lineCap = 'round';
      if (!isBack) {
        g.strokeStyle = opts.lanyard ? '#f4c41c' : '#2f7896';
        g.lineWidth = opts.lanyard ? 3.8 : 2.6;
        g.beginPath();
        g.moveTo(nx - 10, ny + 4);
        g.lineTo(nx, ny + 40);
        g.lineTo(nx + 10, ny + 4);
        g.stroke();
        // Employee badge card at chest
        g.fillStyle = '#eef8f7';
        g.strokeStyle = '#0e1e26';
        g.lineWidth = 1.6;
        g.fillRect(nx - 7, ny + 39, 14, 18);
        g.strokeRect(nx - 7, ny + 39, 14, 18);
        if (opts.lanyard) {
          // Signature G03 yellow tape wrapped at clip!
          g.fillStyle = '#ffd22e';
          g.fillRect(nx - 9, ny + 35, 18, 6);
          g.strokeRect(nx - 9, ny + 35, 18, 6);
        }
      } else {
        // Yellow-tape strap clearly visible across collar from rear (S48 tracking shot!)
        g.strokeStyle = opts.lanyard ? '#f4c41c' : '#2f7896';
        g.lineWidth = opts.lanyard ? 4.4 : 2.8;
        g.beginPath();
        g.moveTo(nx - 12, ny + 5);
        g.quadraticCurveTo(nx, ny + 15, nx + 12, ny + 5);
        g.stroke();
        g.strokeStyle = '#0e1e26';
        g.lineWidth = 1.1;
        g.stroke();
      }
      g.restore();
    }

    function draw(angleDeg, u = 0, motion = 'walk') {
      ctx.clearRect(0, 0, 640, 640);
      ctx.save();
      const a = { pair: pairId, motion, angle: angleDeg, inPlace: true };
      let p;
      if (Object.hasOwn(F3Motion.names, motion)) {
        p = F3Motion.pose(a, u);
      } else {
        const rig = getRig();
        const phase = Math.max(0, Math.min(1, u));
        p = F3Motion.project(angleDeg, motion, phase, rig, rig.sample(motion, phase), { cycles: 0 });
      }
      const sc = 1.92;
      const slideX = motion === 'walk' ? p.travel * Math.sin(p.yaw) : 0;
      ctx.translate(320 - slideX * sc, 608);
      ctx.scale(sc, sc);
      F3Motion.draw(ctx, a, u, p);
      drawLanyardOverlay(ctx, p, angleDeg);
      ctx.restore();
      tex.needsUpdate = true;
    }

    function calibrate() {
      draw(0, 0, 'walk');
      const data = ctx.getImageData(0, 0, 640, 640).data;
      let minY = 640, maxY = 0;
      for (let y = 0; y < 640; y++) {
        for (let x = 0; x < 640; x++) {
          if (data[(y * 640 + x) * 4 + 3] > 108) {
            if (y < minY) minY = y;
            if (y > maxY) maxY = y;
          }
        }
      }
      const pxH = Math.max(100, maxY - minY);
      const bottomGapPx = 640 - maxY;
      const planeSize = realHeightM * (640 / pxH);
      mesh.scale.set(planeSize, planeSize, 1);
      yGroundOffset = -(bottomGapPx / 640) * planeSize;
    }

    return {
      pair: pairId, mesh, ao, calibrate, draw,
      place(x, z, visible = true, yExtra = 0) {
        isLocked = false;
        mesh.visible = visible;
        ao.visible = visible && !opts.silhouette && yExtra <= 0.05;
        mesh.position.set(x, yGroundOffset + yExtra, z);
        ao.position.set(x, 0.015 + Math.max(0, yExtra), z);
      },
      placeSeated(seatX, seatZ, seatRotY = 0, visible = true, { seatClearance = 0.25, lateralOffset = 0, yExtra = 0 } = {}) {
        isLocked = true;
        lockedRotY = seatRotY;
        const sinR = Math.sin(seatRotY), cosR = Math.cos(seatRotY);
        const wx = seatX + lateralOffset * cosR + seatClearance * sinR;
        const wz = seatZ - lateralOffset * sinR + seatClearance * cosR;
        mesh.visible = visible;
        ao.visible = false;
        mesh.position.set(wx, yGroundOffset + yExtra, wz);
        mesh.rotation.y = seatRotY;
      },
      faceCamera(cam) {
        if (!mesh.visible) return;
        if (isLocked) { mesh.rotation.y = lockedRotY; return; }
        mesh.rotation.y = Math.atan2(cam.position.x - mesh.position.x, cam.position.z - mesh.position.z);
      },
    };
  }

  global.F3FactoryKit = {
    PALETTE,
    createWorld,
    createMaterials,
    addF3Box,
    buildFactoryHall,
    buildProductionLine,
    buildTurnstileGate,
    buildFactoryBreakTable,
    createRigFStandee,
  };
})(window);
