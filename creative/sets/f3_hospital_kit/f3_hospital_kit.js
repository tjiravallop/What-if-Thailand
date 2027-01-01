/**
 * WIT TRUE F3 Modular 3D Hospital Kit (v1.0)
 * Follows .agents/skills/wit-f3-3d-set/SKILL.md:
 * - Sampled T37 TRUE F3 palette + #1D3338 crisp EdgesGeometry ink outlines (Telltale clean-ink feel)
 * - Offline Procedural PMREM IBL + ACESFilmicToneMapping + PCFSoftShadowMap (2048px)
 * - 1 Three.js unit = 1 real-world meter (doors 2.15m, counters 0.95m, chairs 0.42/0.81m)
 * - Auto-calibrated Rig F / P9 Smart Standee helper (exact sole-to-crown meters, grounded at y=0)
 *
 * Reusable across Waiting Room (H01), Corridor, Triage, and Exam Rooms (EP002–EP006 & Standalones).
 */
globalThis.F3HospitalKit = (() => {
  const PALETTE = {
    ink: 0x1d3338,
    wallUpper: '#c8d6cf',
    wallLower: '#7fa298',
    trimDark: '#3a575d',
    stainless: '#b9cbd0',
    floorBase: '#7b9aa6',
    floorGrout: '#3f5b65',
    ceilBase: '#92adaa',
    ceilGrid: '#2d474d',
    counterTop: '#d8e4e0',
    counterBody: '#6d9189',
    chairSeat: '#547e88',
    doorLeaf: '#a2bab6',
    kiosk: '#dce8e4',
    trash: '#5d7b82',
    bedSheet: '#e4efec',
    bedBlanket: '#5b8a91',
    terracotta: '#c88f7b',
    screenBg: '#7ad2ce',
    fluor: '#e9fbfa',
  };

  function makeCanvasTex(w, h, paint, rx = 1, ry = 1) {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    paint(c.getContext('2d'), w, h);
    const tex = new THREE.CanvasTexture(c);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(rx, ry);
    tex.anisotropy = 4;
    return tex;
  }

  function buildHospitalEnv(renderer) {
    const c = document.createElement('canvas');
    c.width = 512;
    c.height = 256;
    const g = c.getContext('2d');
    const sky = g.createLinearGradient(0, 0, 0, 256);
    sky.addColorStop(0.0, '#cfe8e6');
    sky.addColorStop(0.32, '#8cb0ad');
    sky.addColorStop(0.50, '#72949c');
    sky.addColorStop(0.56, '#48646c');
    sky.addColorStop(1.0, '#2a3e45');
    g.fillStyle = sky;
    g.fillRect(0, 0, 512, 256);
    g.fillStyle = 'rgba(238, 253, 252, 0.95)';
    g.fillRect(64, 24, 150, 32);
    g.fillRect(280, 24, 150, 32);
    g.fillStyle = 'rgba(130, 214, 208, 0.65)';
    g.fillRect(170, 82, 160, 22);

    const tex = new THREE.CanvasTexture(c);
    tex.mapping = THREE.EquirectangularReflectionMapping;
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    const pmrem = new THREE.PMREMGenerator(renderer);
    pmrem.compileEquirectangularShader();
    const rt = pmrem.fromEquirectangular(tex);
    pmrem.dispose();
    tex.dispose();
    return rt.texture;
  }

  function createWorld(canvas, { width = 540, height = 960, fov = 46, exposure = 1.06 } = {}) {
    const renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: false,
      preserveDrawingBuffer: true,
      powerPreference: 'high-performance',
    });
    renderer.setPixelRatio(1);
    renderer.setSize(width, height, false);
    if ('outputColorSpace' in renderer && THREE.SRGBColorSpace) {
      renderer.outputColorSpace = THREE.SRGBColorSpace;
    } else {
      renderer.outputEncoding = THREE.sRGBEncoding;
    }
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = exposure;
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#27434a');
    scene.fog = new THREE.FogExp2('#4b6d74', 0.018);
    scene.environment = buildHospitalEnv(renderer);

    const camera = new THREE.PerspectiveCamera(fov, width / height, 0.1, 60);

    const hemi = new THREE.HemisphereLight(0xe2f5f3, 0x5c7c85, 1.05);
    scene.add(hemi);

    const key = new THREE.DirectionalLight(0xf2fffd, 1.15);
    key.position.set(2.5, 8.5, 4.5);
    key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.camera.near = 0.5;
    key.shadow.camera.far = 26;
    key.shadow.camera.left = -7.5;
    key.shadow.camera.right = 7.5;
    key.shadow.camera.top = 7.5;
    key.shadow.camera.bottom = -7.5;
    key.shadow.bias = -0.0004;
    key.shadow.normalBias = 0.02;
    scene.add(key);

    const fill = new THREE.DirectionalLight(0xaad5d6, 0.45);
    fill.position.set(-5.0, 4.5, -3.5);
    scene.add(fill);

    function setMood(mood = 'dusk_1845') {
      if (mood === 'night_2044') {
        scene.background.set('#14252b');
        scene.fog.color.set('#223b42');
        hemi.intensity = 0.72;
        key.intensity = 0.85;
        fill.intensity = 0.28;
      } else if (mood === 'daylight') {
        scene.background.set('#385a63');
        scene.fog.color.set('#628890');
        hemi.intensity = 1.22;
        key.intensity = 1.25;
        fill.intensity = 0.55;
      } else {
        scene.background.set('#27434a');
        scene.fog.color.set('#4b6d74');
        hemi.intensity = 1.05;
        key.intensity = 1.15;
        fill.intensity = 0.45;
      }
    }

    return { renderer, scene, camera, lights: { hemi, key, fill }, setMood };
  }

  function createMaterials() {
    const inkLine = new THREE.LineBasicMaterial({ color: PALETTE.ink });
    const f3 = (color, opts = {}) => new THREE.MeshStandardMaterial({
      color,
      roughness: opts.roughness ?? 0.86,
      metalness: opts.metalness ?? 0.02,
      envMapIntensity: opts.envMapIntensity ?? 0.28,
      ...opts,
    });

    const floorTex = makeCanvasTex(512, 512, (g, w, h) => {
      g.fillStyle = PALETTE.floorBase;
      g.fillRect(0, 0, w, h);
      const shades = ['#7b9aa6', '#7594a0', '#7f9eaa', '#73919e'];
      const n = 2, sz = w / n;
      for (let y = 0; y < n; y++) {
        for (let x = 0; x < n; x++) {
          g.fillStyle = shades[(x + y * 2) % shades.length];
          g.fillRect(x * sz + 2, y * sz + 2, sz - 4, sz - 4);
        }
      }
      g.strokeStyle = PALETTE.floorGrout;
      g.lineWidth = 4;
      for (let i = 0; i <= n; i++) {
        g.beginPath(); g.moveTo(i * sz, 0); g.lineTo(i * sz, h); g.stroke();
        g.beginPath(); g.moveTo(0, i * sz); g.lineTo(w, i * sz); g.stroke();
      }
    }, 5, 6);

    const ceilTex = makeCanvasTex(512, 512, (g, w, h) => {
      g.fillStyle = PALETTE.ceilBase;
      g.fillRect(0, 0, w, h);
      g.strokeStyle = PALETTE.ceilGrid;
      g.lineWidth = 5;
      for (let i = 0; i <= w; i += 128) {
        g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke();
        g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke();
      }
    }, 3, 4);

    return {
      inkLine,
      wallUpper: f3(PALETTE.wallUpper, { roughness: 0.90, envMapIntensity: 0.22 }),
      wallLower: f3(PALETTE.wallLower, { roughness: 0.88, envMapIntensity: 0.25 }),
      trimDark: f3(PALETTE.trimDark, { roughness: 0.72, envMapIntensity: 0.35 }),
      stainless: f3(PALETTE.stainless, { roughness: 0.24, metalness: 0.82, envMapIntensity: 1.45 }),
      floor: f3('#ffffff', { map: floorTex, roughness: 0.34, metalness: 0.08, envMapIntensity: 0.85 }),
      ceil: f3('#ffffff', { map: ceilTex, roughness: 0.92, envMapIntensity: 0.15 }),
      counterTop: f3(PALETTE.counterTop, { roughness: 0.45, metalness: 0.06, envMapIntensity: 0.55 }),
      counterBody: f3(PALETTE.counterBody, { roughness: 0.82, envMapIntensity: 0.25 }),
      chairSeat: f3(PALETTE.chairSeat, { roughness: 0.65, metalness: 0.08, envMapIntensity: 0.45 }),
      doorLeaf: f3(PALETTE.doorLeaf, { roughness: 0.72, envMapIntensity: 0.35 }),
      kiosk: f3(PALETTE.kiosk, { roughness: 0.42, metalness: 0.12, envMapIntensity: 0.55 }),
      trash: f3(PALETTE.trash, { roughness: 0.55, metalness: 0.22, envMapIntensity: 0.55 }),
      bedSheet: f3(PALETTE.bedSheet, { roughness: 0.90, envMapIntensity: 0.18 }),
      bedBlanket: f3(PALETTE.bedBlanket, { roughness: 0.88, envMapIntensity: 0.20 }),
      accent: f3(PALETTE.terracotta, { roughness: 0.82, envMapIntensity: 0.24 }),
      glass: new THREE.MeshStandardMaterial({
        color: '#9ad0d4', roughness: 0.14, metalness: 0.12, transparent: true, opacity: 0.30, envMapIntensity: 1.35,
      }),
      fluor: new THREE.MeshBasicMaterial({ color: PALETTE.fluor }),
      ticket: new THREE.MeshBasicMaterial({ color: '#fff7e6' }),
    };
  }

  function addF3Box(parent, mats, material, x, y, z, w, h, d, opts = {}) {
    const geo = new THREE.BoxGeometry(w, h, d);
    const mesh = new THREE.Mesh(geo, material);
    mesh.position.set(x, y, z);
    if (opts.ry) mesh.rotation.y = opts.ry;
    if (opts.rx) mesh.rotation.x = opts.rx;
    mesh.castShadow = opts.castShadow ?? !material.isMeshBasicMaterial;
    mesh.receiveShadow = opts.receiveShadow ?? !material.isMeshBasicMaterial;
    if (opts.outline !== false) {
      mesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, 24), mats.inkLine));
    }
    parent.add(mesh);
    return mesh;
  }

  function buildRoomShell(parent, mats, { width = 8.4, depth = 9.6, height = 3.4, lightZ = [-2.6, 0.0, 2.4] } = {}) {
    const g = new THREE.Group();
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(width + 0.4, depth + 0.4), mats.floor);
    fl.rotation.x = -Math.PI / 2;
    fl.receiveShadow = true;
    g.add(fl);

    const cl = new THREE.Mesh(new THREE.PlaneGeometry(width + 0.4, depth + 0.4), mats.ceil);
    cl.rotation.x = Math.PI / 2;
    cl.position.y = height;
    g.add(cl);

    for (const lz of lightZ) {
      addF3Box(g, mats, mats.trimDark, 0, height - 0.03, lz, 1.80, 0.05, 0.54, { castShadow: false });
      addF3Box(g, mats, mats.fluor, 0, height - 0.06, lz, 1.66, 0.02, 0.42, { outline: false, castShadow: false });
    }
    parent.add(g);
    return g;
  }

  function buildHospitalWall(parent, mats, { x = 0, z = 0, length = 8.4, height = 3.4, rotY = 0, hasBumperRail = true } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;
    const lowerH = 1.16;
    const upperH = height - lowerH;
    addF3Box(g, mats, mats.wallUpper, 0, lowerH + upperH / 2, 0, length, upperH, 0.20, { castShadow: false });
    addF3Box(g, mats, mats.wallLower, 0, lowerH / 2, 0.01, length, lowerH, 0.20, { castShadow: false });
    if (hasBumperRail) {
      addF3Box(g, mats, mats.stainless, 0, lowerH, 0.12, length - 0.04, 0.14, 0.06);
    }
    addF3Box(g, mats, mats.trimDark, 0, 0.07, 0.11, length - 0.04, 0.14, 0.05);
    addF3Box(g, mats, mats.trimDark, 0, height - 0.12, 0.10, length - 0.04, 0.24, 0.07);
    parent.add(g);
    return g;
  }

  function buildDoubleOPDDoor(parent, mats, { x = 0, z = 0, rotY = 0 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;
    // Real-world height 2.18m frame, 2.12m door leaves
    addF3Box(g, mats, mats.trimDark, 0, 1.10, 0, 2.04, 2.20, 0.10);
    addF3Box(g, mats, mats.doorLeaf, -0.48, 1.07, 0.04, 0.92, 2.12, 0.06);
    addF3Box(g, mats, mats.doorLeaf,  0.48, 1.07, 0.04, 0.92, 2.12, 0.06);
    addF3Box(g, mats, mats.stainless, -0.48, 0.16, 0.08, 0.88, 0.26, 0.02);
    addF3Box(g, mats, mats.stainless,  0.48, 0.16, 0.08, 0.88, 0.26, 0.02);
    addF3Box(g, mats, mats.stainless, -0.13, 1.05, 0.09, 0.05, 0.32, 0.04);
    addF3Box(g, mats, mats.stainless,  0.13, 1.05, 0.09, 0.05, 0.32, 0.04);
    addF3Box(g, mats, mats.glass, -0.48, 1.50, 0.08, 0.40, 0.64, 0.02);
    addF3Box(g, mats, mats.glass,  0.48, 1.50, 0.08, 0.40, 0.64, 0.02);
    parent.add(g);
    return g;
  }

  function buildQueueScreen(parent, mats, { x = 0, y = 2.68, z = 0, rotY = 0, queueNum = '061', channelText = 'เชิญช่องตรวจ 1', timeText = '18:45' } = {}) {
    const cv = document.createElement('canvas');
    cv.width = 512; cv.height = 256;
    const ctx = cv.getContext('2d');
    const tex = new THREE.CanvasTexture(cv);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;

    function update(q, ch, tm) {
      ctx.fillStyle = '#18333a'; ctx.fillRect(0, 0, 512, 256);
      ctx.fillStyle = PALETTE.screenBg; ctx.fillRect(14, 14, 484, 228);
      ctx.fillStyle = '#1b3d44'; ctx.fillRect(14, 14, 484, 56);
      ctx.fillStyle = '#e8faf8';
      ctx.font = 'bold 26px "Noto Sans Thai", system-ui, sans-serif';
      ctx.textAlign = 'left'; ctx.fillText('คิวตรวจผู้ป่วยนอก (OPD)', 32, 52);
      ctx.textAlign = 'right'; ctx.fillStyle = '#9fe8e3';
      ctx.font = 'bold 24px monospace'; ctx.fillText(tm, 480, 51);
      ctx.fillStyle = '#102930'; ctx.textAlign = 'center';
      ctx.font = 'bold 116px system-ui, sans-serif'; ctx.fillText(q, 256, 178);
      ctx.fillStyle = '#1e4a52';
      ctx.font = 'bold 30px "Noto Sans Thai", system-ui, sans-serif'; ctx.fillText(ch, 256, 226);
      tex.needsUpdate = true;
    }
    update(queueNum, channelText, timeText);

    const g = new THREE.Group();
    g.position.set(x, y, z);
    g.rotation.y = rotY;
    addF3Box(g, mats, mats.trimDark, 0, 0, 0, 1.62, 0.82, 0.10);
    const scr = new THREE.Mesh(new THREE.PlaneGeometry(1.50, 0.72), new THREE.MeshBasicMaterial({ map: tex }));
    scr.position.z = 0.056;
    g.add(scr);
    parent.add(g);
    return { group: g, update };
  }

  function buildTriageCounter(parent, mats, { x = 0, z = 0, width = 2.6, rotY = 0, monitorSide = 'right' } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;
    // Real height 0.95m (adult nurse 1.62m stands clearly visible above!)
    addF3Box(g, mats, mats.counterBody, 0, 0.46, 0, width, 0.92, 0.70);
    addF3Box(g, mats, mats.counterTop, 0, 0.95, 0, width + 0.08, 0.06, 0.78);
    addF3Box(g, mats, mats.stainless, 0, 0.09, 0.36, width - 0.04, 0.14, 0.03);
    const mx = monitorSide === 'left' ? -width * 0.34 : width * 0.34;
    addF3Box(g, mats, mats.trimDark, mx, 1.20, 0.02, 0.42, 0.28, 0.05, { ry: monitorSide === 'left' ? -0.25 : 0.25 });
    addF3Box(g, mats, mats.glass, 0, 1.30, 0.32, width - 0.35, 0.66, 0.02);
    parent.add(g);
    return g;
  }

  function buildWaitingChairRow(parent, mats, { x = 0, z = 0, count = 4, rotY = 0 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;
    const sp = 0.56, totalW = count * sp;
    addF3Box(g, mats, mats.stainless, 0, 0.35, 0, totalW - 0.18, 0.06, 0.08);
    addF3Box(g, mats, mats.stainless, -totalW / 2 + 0.24, 0.175, 0, 0.06, 0.35, 0.42);
    addF3Box(g, mats, mats.stainless,  totalW / 2 - 0.24, 0.175, 0, 0.06, 0.35, 0.42);
    for (let i = 0; i < count; i++) {
      const sx = -totalW / 2 + (i + 0.5) * sp;
      addF3Box(g, mats, mats.chairSeat, sx, 0.42, 0.02, 0.46, 0.06, 0.42);  // seat 0.42m
      addF3Box(g, mats, mats.chairSeat, sx, 0.64, -0.17, 0.46, 0.34, 0.06); // backrest top 0.81m
    }
    parent.add(g);
    return g;
  }

  function buildQueueKiosk(parent, mats, { x = 0, z = 0, rotY = 0 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;
    addF3Box(g, mats, mats.kiosk, 0, 0.72, 0, 0.50, 1.44, 0.40);
    addF3Box(g, mats, mats.trimDark, 0, 1.12, 0.21, 0.34, 0.24, 0.04);
    addF3Box(g, mats, mats.fluor, 0, 1.12, 0.235, 0.28, 0.18, 0.015, { outline: false });
    addF3Box(g, mats, mats.accent, 0, 0.84, 0.21, 0.22, 0.06, 0.03);
    parent.add(g);
    return g;
  }

  function buildPillarAndTrash(parent, mats, { x = 0, z = 0, height = 3.4, showTicket = false } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    addF3Box(g, mats, mats.wallUpper, 0, 1.16 + (height - 1.16) / 2, 0, 0.60, height - 1.16, 0.60);
    addF3Box(g, mats, mats.wallLower, 0, 0.58, 0, 0.62, 1.16, 0.62);
    addF3Box(g, mats, mats.stainless, 0, 1.16, 0, 0.66, 0.14, 0.66);
    addF3Box(g, mats, mats.trimDark, 0, 0.07, 0, 0.66, 0.14, 0.66);
    // Trash bin adjacent
    addF3Box(g, mats, mats.trash, 0, 0.32, 0.62, 0.40, 0.64, 0.36);
    addF3Box(g, mats, mats.trimDark, 0, 0.65, 0.62, 0.44, 0.05, 0.40);
    const ticket = addF3Box(g, mats, mats.ticket, 0, 0.68, 0.62, 0.10, 0.01, 0.14, { ry: 0.4, outline: false });
    ticket.visible = showTicket;
    parent.add(g);
    return { group: g, ticket };
  }

  function buildExamBed(parent, mats, { x = 0, z = 0, rotY = 0 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;
    // Real Thai hospital exam bed: 2.00m x 0.85m, mattress top @ 0.68m
    for (const lx of [-0.88, 0.88]) {
      for (const lz of [-0.36, 0.36]) {
        addF3Box(g, mats, mats.stainless, lx, 0.28, lz, 0.05, 0.56, 0.05);
      }
    }
    addF3Box(g, mats, mats.stainless, 0, 0.55, 0, 1.94, 0.07, 0.82);
    addF3Box(g, mats, mats.bedSheet, 0, 0.64, 0, 1.88, 0.12, 0.78);
    addF3Box(g, mats, mats.bedBlanket, 0.30, 0.66, 0, 1.18, 0.11, 0.80);
    addF3Box(g, mats, mats.bedSheet, -0.72, 0.74, 0, 0.34, 0.10, 0.56, { rx: 0.0 });
    // Headboard & side stainless guard rail
    addF3Box(g, mats, mats.kiosk, -0.98, 0.82, 0, 0.05, 0.54, 0.84);
    addF3Box(g, mats, mats.stainless, -0.20, 0.82, 0.42, 0.90, 0.04, 0.03);
    parent.add(g);
    return g;
  }

  function buildIVStand(parent, mats, { x = 0, z = 0 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    addF3Box(g, mats, mats.stainless, 0, 0.04, 0, 0.44, 0.04, 0.06);
    addF3Box(g, mats, mats.stainless, 0, 0.04, 0, 0.06, 0.04, 0.44);
    addF3Box(g, mats, mats.stainless, 0, 0.98, 0, 0.03, 1.90, 0.03);
    addF3Box(g, mats, mats.stainless, 0, 1.92, 0, 0.34, 0.025, 0.025);
    addF3Box(g, mats, mats.glass, 0.13, 1.72, 0, 0.09, 0.22, 0.06);
    parent.add(g);
    return g;
  }

  /**
   * Auto-calibrated Rig F / P9 Smart Standee (per wit-f3-3d-set/SKILL.md).
   * Guarantees exact real-world height (crown-to-sole) and grounded shoes at y = 0.
   */
  function createRigFStandee(scene, pairId, realHeightM = 1.68) {
    const cv = document.createElement('canvas');
    cv.width = 640; cv.height = 640;
    const ctx = cv.getContext('2d');
    const tex = new THREE.CanvasTexture(cv);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    tex.minFilter = THREE.LinearFilter;
    tex.magFilter = THREE.LinearFilter;

    const geo = new THREE.PlaneGeometry(1, 1);
    geo.translate(0, 0.5, 0);
    const mat = new THREE.MeshStandardMaterial({
      map: tex, alphaTest: 0.42, transparent: false, roughness: 0.92, metalness: 0.0,
      side: THREE.DoubleSide, emissive: new THREE.Color('#ffffff'), emissiveMap: tex,
      emissiveIntensity: 0.58, envMapIntensity: 0.18,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = true; mesh.receiveShadow = true; mesh.renderOrder = 3;
    mesh.customDepthMaterial = new THREE.MeshDepthMaterial({
      depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.42,
    });
    scene.add(mesh);

    const aoTex = makeCanvasTex(128, 128, (g, w, h) => {
      const gr = g.createRadialGradient(w/2, h/2, 4, w/2, h/2, w/2);
      gr.addColorStop(0, 'rgba(20,42,48,0.44)');
      gr.addColorStop(0.55, 'rgba(20,42,48,0.16)');
      gr.addColorStop(1, 'rgba(20,42,48,0)');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
    });
    const ao = new THREE.Mesh(
      new THREE.PlaneGeometry(0.95, 0.48),
      new THREE.MeshBasicMaterial({ map: aoTex, transparent: true, depthWrite: false })
    );
    ao.rotation.x = -Math.PI / 2;
    ao.position.y = 0.012;
    scene.add(ao);

    let yGroundOffset = 0;

    function draw(angleDeg, u = 0, motion = 'walk') {
      ctx.clearRect(0, 0, 640, 640);
      ctx.save();
      const a = { pair: pairId, motion, angle: angleDeg };
      const p = F3Motion.pose(a, u);
      const sc = 1.92;
      const slideX = motion === 'walk' ? p.travel * Math.sin(p.yaw) : 0;
      ctx.translate(320 - slideX * sc, 608);
      ctx.scale(sc, sc);
      F3Motion.draw(ctx, a, u, p);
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
      pair: pairId,
      mesh,
      ao,
      calibrate,
      draw,
      place(x, z, visible = true) {
        mesh.visible = visible;
        ao.visible = visible;
        mesh.position.set(x, yGroundOffset, z);
        ao.position.set(x, 0.012, z);
      },
      faceCamera(cam) {
        mesh.rotation.y = Math.atan2(cam.position.x - mesh.position.x, cam.position.z - mesh.position.z);
      },
    };
  }

  return {
    PALETTE,
    createWorld,
    createMaterials,
    addF3Box,
    buildRoomShell,
    buildHospitalWall,
    buildDoubleOPDDoor,
    buildQueueScreen,
    buildTriageCounter,
    buildWaitingChairRow,
    buildQueueKiosk,
    buildPillarAndTrash,
    buildExamBed,
    buildIVStand,
    createRigFStandee,
  };
})();
