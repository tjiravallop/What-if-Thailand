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
        scene.background.set('#0e1b21');
        scene.fog.color.set('#182c33');
        hemi.intensity = 0.78;
        key.intensity = 0.92;
        fill.intensity = 0.30;
      } else if (mood === 'night_2025') {
        scene.background.set('#13232a');
        scene.fog.color.set('#1d333a');
        hemi.intensity = 0.86;
        key.intensity = 0.98;
        fill.intensity = 0.34;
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
      exteriorAsphalt: f3('#2a3c42', { roughness: 0.65, metalness: 0.05, envMapIntensity: 0.45 }),
      busBody: f3('#dce7e2', { roughness: 0.52, metalness: 0.10, envMapIntensity: 0.50 }),
      busStripe: f3('#2f6e78', { roughness: 0.55, metalness: 0.08, envMapIntensity: 0.40 }),
      busWindow: f3('#1f3b44', { roughness: 0.16, metalness: 0.35, envMapIntensity: 1.25 }),
      tire: f3('#243035', { roughness: 0.92, envMapIntensity: 0.12 }),
      headlight: new THREE.MeshBasicMaterial({ color: '#fff3c4' }),
      cabinGlow: new THREE.MeshBasicMaterial({ color: '#cfece6' }),
      exitGreen: new THREE.MeshBasicMaterial({ color: '#58d698' }),
      glass: new THREE.MeshStandardMaterial({
        color: '#9ad0d4', roughness: 0.14, metalness: 0.12, transparent: true, opacity: 0.28, envMapIntensity: 1.35,
      }),
      glassClear: new THREE.MeshStandardMaterial({
        color: '#8cc4c8', roughness: 0.12, metalness: 0.10, transparent: true, opacity: 0.18, envMapIntensity: 1.25,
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

  /**
   * Full-height Thai hospital glass curtain wall + automatic sliding entrance doors.
   * Allows clear sightlines from interior waiting area to exterior driveway / shuttle bus (e.g. EP002 S23, S42).
   */
  function buildGlassEntryWall(parent, mats, { x = 0, z = 0, length = 9.4, height = 3.4, rotY = 0, doorCenter = 1.1, doorWidth = 2.2 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;

    // Top beam, transom bar (2.25m), bottom kick rail (0.14m)
    addF3Box(g, mats, mats.trimDark, 0, height - 0.14, 0, length, 0.28, 0.16, { castShadow: false });
    addF3Box(g, mats, mats.trimDark, 0, 2.26, 0, length, 0.10, 0.12, { castShadow: false });
    addF3Box(g, mats, mats.trimDark, 0, 0.07, 0, length, 0.14, 0.14, { castShadow: false });

    // Vertical aluminum mullions (avoiding door opening)
    const half = length / 2;
    const dMin = doorCenter - doorWidth / 2;
    const dMax = doorCenter + doorWidth / 2;
    const posts = [-half + 0.08, dMin, dMax, half - 0.08];
    for (let px = -half + 1.4; px < half - 0.8; px += 1.55) {
      if (px < dMin - 0.45 || px > dMax + 0.45) posts.push(px);
    }
    for (const px of posts) {
      addF3Box(g, mats, mats.trimDark, px, height / 2, 0, 0.09, height, 0.12, { castShadow: false });
    }

    // Translucent glass panes (upper transom + left/right side panels)
    addF3Box(g, mats, mats.glassClear, 0, 2.82, 0, length - 0.16, height - 2.48, 0.02, { outline: false, castShadow: false });
    const leftW = Math.max(0.2, dMin - (-half + 0.12));
    addF3Box(g, mats, mats.glassClear, -half + 0.12 + leftW / 2, 1.18, 0, leftW, 2.12, 0.02, { outline: false, castShadow: false });
    const rightW = Math.max(0.2, (half - 0.12) - dMax);
    addF3Box(g, mats, mats.glassClear, dMax + rightW / 2, 1.18, 0, rightW, 2.12, 0.02, { outline: false, castShadow: false });

    // Automatic sliding glass doors (slightly parted or closed) + safety frosting stripe @ 1.05m
    const leafW = doorWidth / 2 - 0.06;
    const leftLeaf = new THREE.Group();
    leftLeaf.position.set(doorCenter - leafW / 2 - 0.02, 0, 0.03);
    addF3Box(leftLeaf, mats, mats.glass, 0, 1.16, 0, leafW, 2.10, 0.02, { castShadow: false });
    addF3Box(leftLeaf, mats, mats.trimDark, 0, 2.18, 0, leafW, 0.06, 0.04, { castShadow: false });
    addF3Box(leftLeaf, mats, mats.stainless, 0, 1.05, 0.015, leafW - 0.08, 0.06, 0.01, { outline: false, castShadow: false });
    g.add(leftLeaf);

    const rightLeaf = new THREE.Group();
    rightLeaf.position.set(doorCenter + leafW / 2 + 0.02, 0, 0.03);
    addF3Box(rightLeaf, mats, mats.glass, 0, 1.16, 0, leafW, 2.10, 0.02, { castShadow: false });
    addF3Box(rightLeaf, mats, mats.trimDark, 0, 2.18, 0, leafW, 0.06, 0.04, { castShadow: false });
    addF3Box(rightLeaf, mats, mats.stainless, 0, 1.05, 0.015, leafW - 0.08, 0.06, 0.01, { outline: false, castShadow: false });
    g.add(rightLeaf);

    // Overhead motion sensor + glowing green EXIT / ทางออก box
    addF3Box(g, mats, mats.trimDark, doorCenter, 2.38, 0.10, 0.36, 0.08, 0.08, { castShadow: false });
    addF3Box(g, mats, mats.trimDark, doorCenter, 2.66, 0.09, 0.62, 0.22, 0.07, { castShadow: false });
    addF3Box(g, mats, mats.exitGreen, doorCenter, 2.66, 0.13, 0.54, 0.15, 0.015, { outline: false, castShadow: false });

    // Exterior wet driveway apron + sidewalk curb outside the glass (-z in wall local coords)
    const apron = new THREE.Mesh(new THREE.PlaneGeometry(length + 6, 8.5), mats.exteriorAsphalt);
    apron.rotation.x = -Math.PI / 2;
    apron.position.set(0, -0.02, -4.35);
    g.add(apron);
    addF3Box(g, mats, mats.wallLower, 0, 0.06, -1.25, length + 4, 0.12, 2.2, { castShadow: false });

    parent.add(g);
    return { group: g, leftLeaf, rightLeaf };
  }

  /**
   * Thai Hospital Circular Analog Wall Clock (0.44m diameter) with dynamic HH:MM hands.
   */
  function buildWallClock(parent, mats, { x = 0, y = 2.68, z = 0, rotY = 0, hour = 18, minute = 45 } = {}) {
    const cv = document.createElement('canvas');
    cv.width = 256; cv.height = 256;
    const ctx = cv.getContext('2d');
    const tex = new THREE.CanvasTexture(cv);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;

    function update(h, m) {
      ctx.clearRect(0, 0, 256, 256);
      ctx.fillStyle = '#1d3338';
      ctx.beginPath(); ctx.arc(128, 128, 124, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#eef8f6';
      ctx.beginPath(); ctx.arc(128, 128, 110, 0, Math.PI * 2); ctx.fill();
      // Hour ticks
      ctx.strokeStyle = '#1d3338';
      for (let i = 0; i < 12; i++) {
        const a = (i / 12) * Math.PI * 2 - Math.PI / 2;
        const r1 = i % 3 === 0 ? 84 : 94;
        ctx.lineWidth = i % 3 === 0 ? 6 : 3;
        ctx.beginPath();
        ctx.moveTo(128 + Math.cos(a) * r1, 128 + Math.sin(a) * r1);
        ctx.lineTo(128 + Math.cos(a) * 104, 128 + Math.sin(a) * 104);
        ctx.stroke();
      }
      // Digital readout at bottom for mobile readability
      ctx.fillStyle = '#1b3d44';
      ctx.font = 'bold 38px monospace';
      ctx.textAlign = 'center';
      ctx.fillText(`${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}`, 128, 198);
      // Hour hand
      const ha = (((h % 12) + m / 60) / 12) * Math.PI * 2 - Math.PI / 2;
      ctx.strokeStyle = '#14262b'; ctx.lineWidth = 13; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(128, 128); ctx.lineTo(128 + Math.cos(ha) * 58, 128 + Math.sin(ha) * 58); ctx.stroke();
      // Minute hand
      const ma = (m / 60) * Math.PI * 2 - Math.PI / 2;
      ctx.strokeStyle = '#1d3338'; ctx.lineWidth = 8;
      ctx.beginPath(); ctx.moveTo(128, 128); ctx.lineTo(128 + Math.cos(ma) * 84, 128 + Math.sin(ma) * 84); ctx.stroke();
      // Red center pin
      ctx.fillStyle = '#c85a48';
      ctx.beginPath(); ctx.arc(128, 128, 8, 0, Math.PI * 2); ctx.fill();
      tex.needsUpdate = true;
    }
    update(hour, minute);

    const g = new THREE.Group();
    g.position.set(x, y, z);
    g.rotation.y = rotY;
    const cyl = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.24, 0.07, 24), mats.trimDark);
    cyl.rotation.x = Math.PI / 2;
    g.add(cyl);
    const face = new THREE.Mesh(new THREE.CircleGeometry(0.23, 24), new THREE.MeshBasicMaterial({ map: tex }));
    face.position.z = 0.038;
    g.add(face);
    parent.add(g);
    return { group: g, update };
  }

  /**
   * Thai Factory Employee Shuttle Bus parked outside the hospital glass entrance (EP002 S42).
   * Real-world scale: length 7.4m, width 2.35m, height 2.95m.
   */
  function buildShuttleBus(parent, mats, { x = 0, z = 0, rotY = 0, visible = true } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;
    g.visible = visible;

    // Main body + teal company stripe + roof
    addF3Box(g, mats, mats.busBody, 0, 1.56, 0, 2.32, 2.36, 7.20);
    addF3Box(g, mats, mats.busStripe, 0, 1.12, 0, 2.36, 0.42, 7.24, { outline: false });
    addF3Box(g, mats, mats.trimDark, 0, 2.82, 0.2, 1.60, 0.22, 3.20); // roof AC unit
    // Side windows (glowing warm cabin interior visible through hospital glass at night!)
    const winSide = addF3Box(g, mats, mats.cabinGlow, 0, 1.98, 0.20, 2.37, 0.84, 5.60, { outline: false, castShadow: false });
    // Window pillar dividers
    for (let wz = -2.2; wz <= 2.6; wz += 1.2) {
      addF3Box(g, mats, mats.trimDark, -1.19, 1.98, wz, 0.04, 0.88, 0.10, { castShadow: false });
      addF3Box(g, mats, mats.trimDark,  1.19, 1.98, wz, 0.04, 0.88, 0.10, { castShadow: false });
    }
    // Front windshield & headlights (pointing -z or +z; here front is -z)
    addF3Box(g, mats, mats.busWindow, 0, 1.96, -3.61, 2.08, 0.96, 0.04);
    const hlL = addF3Box(g, mats, mats.headlight, -0.82, 0.86, -3.62, 0.36, 0.18, 0.04, { outline: false });
    const hlR = addF3Box(g, mats, mats.headlight,  0.82, 0.86, -3.62, 0.36, 0.18, 0.04, { outline: false });
    // Wheels
    for (const wx of [-1.05, 1.05]) {
      for (const wz of [-2.15, 2.05]) {
        addF3Box(g, mats, mats.tire, wx, 0.42, wz, 0.34, 0.84, 0.84);
      }
    }
    // Warm headlight cone light spilling onto wet driveway
    const busLight = new THREE.PointLight(0xffebb0, 2.4, 9.0, 1.6);
    busLight.position.set(0, 1.5, -4.1);
    g.add(busLight);

    // Side destination sign ("รถรับส่งพนักงาน 20:30")
    const signTex = makeCanvasTex(512, 96, (ctx, w, h) => {
      ctx.fillStyle = '#1b3d44'; ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = '#f6d04d';
      ctx.font = 'bold 42px "Noto Sans Thai", system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('รถรับส่งพนักงาน • 20:30', w / 2, 62);
    });
    const signL = new THREE.Mesh(new THREE.PlaneGeometry(2.2, 0.38), new THREE.MeshBasicMaterial({ map: signTex }));
    signL.position.set(-1.19, 1.12, -0.4);
    signL.rotation.y = -Math.PI / 2;
    g.add(signL);

    parent.add(g);
    return {
      group: g,
      setVisible(v) { g.visible = v; busLight.visible = v; },
      setNightLights(on) {
        hlL.visible = on; hlR.visible = on;
        winSide.material = on ? mats.cabinGlow : mats.busWindow;
        busLight.intensity = on ? 2.6 : 0.4;
      },
    };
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

  function buildPillarAndTrash(parent, mats, { x = 0, z = 0, height = 3.4, trashOffset = [0, 0.62], showTicket = false } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    addF3Box(g, mats, mats.wallUpper, 0, 1.16 + (height - 1.16) / 2, 0, 0.60, height - 1.16, 0.60);
    addF3Box(g, mats, mats.wallLower, 0, 0.58, 0, 0.62, 1.16, 0.62);
    addF3Box(g, mats, mats.stainless, 0, 1.16, 0, 0.66, 0.14, 0.66);
    addF3Box(g, mats, mats.trimDark, 0, 0.07, 0, 0.66, 0.14, 0.66);
    // Trash bin adjacent
    const [tx, tz] = trashOffset;
    addF3Box(g, mats, mats.trash, tx, 0.32, tz, 0.40, 0.64, 0.36);
    addF3Box(g, mats, mats.trimDark, tx, 0.65, tz, 0.44, 0.05, 0.40);
    const ticket = addF3Box(g, mats, mats.ticket, tx, 0.68, tz, 0.10, 0.01, 0.14, { ry: 0.4, outline: false });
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
   * Supports all F3Rig.actions (including 'walk', 'idleBreath', 'chair', 'walkSlow', 'hurtStagger')
   * without touching core motion.js, plus optional yellow-tape lanyard overlay (G03) and background dim tint.
   */
  function createRigFStandee(scene, pairId, realHeightM = 1.68, opts = {}) {
    const cv = document.createElement('canvas');
    cv.width = 640; cv.height = 640;
    const ctx = cv.getContext('2d');
    const tex = new THREE.CanvasTexture(cv);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    tex.minFilter = THREE.LinearFilter;
    tex.magFilter = THREE.LinearFilter;

    const tintHex = opts.dim ? '#b9ced2' : '#ffffff';
    const emissiveInt = opts.dim ? 0.42 : 0.58;

    const geo = new THREE.PlaneGeometry(1, 1);
    geo.translate(0, 0.5, 0);
    const mat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(tintHex),
      map: tex, alphaTest: 0.42, transparent: false, roughness: 0.92, metalness: 0.0,
      side: THREE.DoubleSide, emissive: new THREE.Color(tintHex), emissiveMap: tex,
      emissiveIntensity: emissiveInt, envMapIntensity: 0.18,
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
    let boundRig = null;
    let isSeatedLocked = false;
    let lockedRotY = 0;

    function getRig() {
      if (!boundRig) boundRig = F3Wardrobe.bind(...pairId.split('/'));
      return boundRig;
    }

    function drawLanyard(g, p) {
      if (!p.front) return;
      const nx = p.neck[0], ny = p.neck[1];
      const hx = p.hip[0],  hy = p.hip[1];
      const cx = nx + (hx - nx) * 0.48;
      const cy = ny + (hy - ny) * 0.48;
      // Dark lanyard strap from neck to chest
      g.save();
      g.strokeStyle = '#1d3338';
      g.lineWidth = 3.2;
      g.lineJoin = 'round';
      g.beginPath();
      g.moveTo(nx - 5, ny + 4);
      g.lineTo(cx, cy - 3);
      g.lineTo(nx + 5, ny + 4);
      g.stroke();
      // Signature yellow tape wrap on strap (G03 EP001–EP003 continuity prop)
      g.fillStyle = '#f6d04d';
      g.strokeStyle = '#1d3338';
      g.lineWidth = 1.6;
      g.beginPath();
      g.rect(cx - 5.5, cy - 12, 11, 7.5);
      g.fill(); g.stroke();
      // Employee ID badge card hanging below yellow tape
      g.fillStyle = '#f4f9f7';
      g.beginPath();
      g.rect(cx - 7.5, cy - 4, 15, 19);
      g.fill(); g.stroke();
      g.fillStyle = '#2d7a82';
      g.fillRect(cx - 6, cy - 2.5, 12, 4.5);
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
      if (opts.lanyard) drawLanyard(ctx, p);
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
      place(x, z, visible = true, yExtra = 0) {
        isSeatedLocked = false;
        mesh.visible = visible;
        ao.visible = visible;
        mesh.position.set(x, yGroundOffset + yExtra, z);
        ao.position.set(x, 0.012, z);
      },
      /**
       * Place a Rig F actor cleanly seated on a buildWaitingChairRow seat without Z-buffer slicing.
       * Offsets plane just past the 0.23m front seat lip and locks rotation parallel to the chair row.
       */
      placeSeated(chairX, chairZ, chairRotY = 0, visible = true, { seatClearance = 0.25, lateralOffset = 0 } = {}) {
        isSeatedLocked = true;
        lockedRotY = chairRotY;
        const sinR = Math.sin(chairRotY), cosR = Math.cos(chairRotY);
        const wx = chairX + lateralOffset * cosR + seatClearance * sinR;
        const wz = chairZ - lateralOffset * sinR + seatClearance * cosR;
        mesh.visible = visible;
        ao.visible = visible;
        mesh.position.set(wx, yGroundOffset, wz);
        mesh.rotation.y = chairRotY;
        ao.position.set(wx + 0.08 * sinR, 0.012, wz + 0.08 * cosR);
      },
      faceCamera(cam) {
        if (isSeatedLocked) {
          mesh.rotation.y = lockedRotY;
          return;
        }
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
    buildGlassEntryWall,
    buildWallClock,
    buildShuttleBus,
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
