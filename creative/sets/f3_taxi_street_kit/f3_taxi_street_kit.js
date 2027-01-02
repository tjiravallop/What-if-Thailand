/**
 * WIT TRUE F3 Modular 3D Thai Taxi & Sukhumvit Street Kit (v1.0)
 * Follows .agents/skills/wit-f3-3d-set/SKILL.md + PRODUCTION_COMPLIANCE.md:
 * - Sampled T30 (Sukhumvit BTS street) + T32 (Thai Taxi interior) TRUE F3 palette
 * - #102026 crisp EdgesGeometry ink outlines (Telltale clean-ink feel)
 * - Offline Procedural PMREM IBL + wet asphalt reflections + ACESFilmicToneMapping
 * - Compliance-clean vehicles: blank yellow taxi plates, zero real brand logos
 * - Auto-calibrated Rig F / P9 standee with calibrate(), placeSeated(), G02 bandage & shadow mode
 *
 * Reusable across EP001 (Asok), EP002 (Taxi A/B & Sukhumvit S01–S10, S21–S22, S30–S38), EP004–EP006.
 */
globalThis.F3TaxiStreetKit = (() => {
  const PALETTE = {
    ink: 0x102026,
    skyDusk: '#253d47',
    skyRain: '#1b2f38',
    asphalt: '#1a323a',
    laneCyan: '#4d8a94',
    sidewalk: '#4b758a',
    sidewalkGrout: '#264352',
    curbRed: '#d63838',
    curbWhite: '#eef5f4',
    btsBeam: '#3e6873',
    btsHighlight: '#669aa4',
    shophouseA: '#4c7276',
    shophouseB: '#628388',
    windowWarm: '#f2a84b',
    cabinDark: '#1c343c',
    cabinMid: '#436b74',
    cabinLight: '#6d979e',
    cabinRim: '#e2a25e',
    taxiYellow: '#f4c834',
    taxiGreen: '#1a844a',
    taxiPink: '#e45a8e',
    marigold: '#f5a623',
    jasmine: '#fff5d6',
    brakeRed: '#ff3b30',
    signalGreen: '#2ee66b',
    headlight: '#fff2be',
  };

  function makeCanvasTex(w, h, paint, rx = 1, ry = 1) {
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    paint(c.getContext('2d'), w, h);
    const tex = new THREE.CanvasTexture(c);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(rx, ry);
    tex.anisotropy = 4;
    return tex;
  }

  function buildRainyStreetEnv(renderer) {
    const c = document.createElement('canvas');
    c.width = 512; c.height = 256;
    const g = c.getContext('2d');
    const sky = g.createLinearGradient(0, 0, 0, 256);
    sky.addColorStop(0.0, '#2a4a56');
    sky.addColorStop(0.38, '#4e7580');
    sky.addColorStop(0.49, '#c98e54'); // warm Bangkok dusk horizon strip
    sky.addColorStop(0.55, '#253c45');
    sky.addColorStop(1.0, '#102026');
    g.fillStyle = sky; g.fillRect(0, 0, 512, 256);
    // Warm shop & streetlight bokeh bands for wet asphalt & car glass reflections
    g.fillStyle = 'rgba(255, 200, 110, 0.85)';
    g.fillRect(40, 112, 85, 16);
    g.fillRect(210, 108, 110, 18);
    g.fillRect(390, 114, 75, 14);
    g.fillStyle = 'rgba(255, 70, 60, 0.70)';
    g.fillRect(145, 122, 45, 10);
    g.fillRect(335, 122, 45, 10);

    const tex = new THREE.CanvasTexture(c);
    tex.mapping = THREE.EquirectangularReflectionMapping;
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    const pmrem = new THREE.PMREMGenerator(renderer);
    pmrem.compileEquirectangularShader();
    const rt = pmrem.fromEquirectangular(tex);
    pmrem.dispose(); tex.dispose();
    return rt.texture;
  }

  function createWorld(canvas, { width = 540, height = 960, fov = 48, exposure = 1.08 } = {}) {
    const renderer = new THREE.WebGLRenderer({
      canvas, antialias: true, alpha: false, preserveDrawingBuffer: true, powerPreference: 'high-performance',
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
    scene.background = new THREE.Color(PALETTE.skyDusk);
    scene.fog = new THREE.FogExp2('#243b44', 0.016);
    scene.environment = buildRainyStreetEnv(renderer);

    const camera = new THREE.PerspectiveCamera(fov, width / height, 0.08, 120);

    const hemi = new THREE.HemisphereLight(0xaad0d8, 0x2a4049, 1.05);
    scene.add(hemi);

    const key = new THREE.DirectionalLight(0xffdfb8, 1.15); // warm dusk streetlamp / sunset rim
    key.position.set(8, 14, 10);
    key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.camera.near = 1;
    key.shadow.camera.far = 45;
    key.shadow.camera.left = -16;
    key.shadow.camera.right = 16;
    key.shadow.camera.top = 16;
    key.shadow.camera.bottom = -16;
    key.shadow.bias = -0.0005;
    key.shadow.normalBias = 0.02;
    scene.add(key);

    const fill = new THREE.DirectionalLight(0x74aeb8, 0.55);
    fill.position.set(-10, 6, -8);
    scene.add(fill);

    function setMood(mood = 'rain_dusk_1755') {
      if (mood === 'dusk_1855') {
        scene.background.set('#182a33');
        scene.fog.color.set('#1b303a');
        hemi.intensity = 0.85;
        key.intensity = 0.95;
        fill.intensity = 0.42;
      } else {
        scene.background.set('#28434e');
        scene.fog.color.set('#2b4854');
        hemi.intensity = 1.08;
        key.intensity = 1.18;
        fill.intensity = 0.55;
      }
    }

    return { renderer, scene, camera, lights: { hemi, key, fill }, setMood };
  }

  function createMaterials() {
    const inkLine = new THREE.LineBasicMaterial({ color: PALETTE.ink });
    const f3 = (color, opts = {}) => new THREE.MeshStandardMaterial({
      color,
      roughness: opts.roughness ?? 0.82,
      metalness: opts.metalness ?? 0.04,
      envMapIntensity: opts.envMapIntensity ?? 0.30,
      ...opts,
    });

    // Wet Sukhumvit asphalt with subtle puddles & lane markings
    const roadTex = makeCanvasTex(512, 512, (g, w, h) => {
      g.fillStyle = PALETTE.asphalt; g.fillRect(0, 0, w, h);
      g.fillStyle = '#203b45';
      for (let i = 0; i < 6; i++) g.fillRect(0, i * 86, w, 24);
      // Dashed cyan-teal Bangkok lane lines
      g.fillStyle = PALETTE.laneCyan;
      for (const lx of [170, 340]) {
        g.fillRect(lx - 5, 36, 10, 175);
        g.fillRect(lx - 5, 290, 10, 175);
      }
      // Edge solid lines
      g.fillStyle = '#8eb5bd';
      g.fillRect(10, 0, 8, h);
      g.fillRect(w - 18, 0, 8, h);
    }, 1, 7);

    // Sidewalk concrete tiles (T30)
    const walkTex = makeCanvasTex(512, 512, (g, w, h) => {
      g.fillStyle = PALETTE.sidewalk; g.fillRect(0, 0, w, h);
      g.strokeStyle = PALETTE.sidewalkGrout; g.lineWidth = 4;
      for (let i = 0; i <= 512; i += 128) {
        g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 512); g.stroke();
        g.beginPath(); g.moveTo(0, i); g.lineTo(512, i); g.stroke();
      }
    }, 2, 18);

    // Red-white Thai curb texture
    const curbTex = makeCanvasTex(256, 512, (g, w, h) => {
      for (let i = 0; i < 8; i++) {
        g.fillStyle = i % 2 === 0 ? PALETTE.curbRed : PALETTE.curbWhite;
        g.fillRect(0, i * 64, w, 64);
      }
    }, 1, 10);

    // Pink Taxi B patterned seat cover
    const seatPatternTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.fillStyle = '#47364c'; g.fillRect(0, 0, w, h);
      g.strokeStyle = '#c8688c'; g.lineWidth = 6;
      for (let y = 0; y < 256; y += 32) {
        for (let x = 0; x < 256; x += 32) {
          g.beginPath();
          g.moveTo(x + 16, y + 4); g.lineTo(x + 28, y + 16);
          g.lineTo(x + 16, y + 28); g.lineTo(x + 4, y + 16);
          g.closePath(); g.stroke();
        }
      }
    }, 2, 2);

    return {
      inkLine,
      road: f3('#ffffff', { map: roadTex, roughness: 0.24, metalness: 0.14, envMapIntensity: 1.25 }),
      sidewalk: f3('#ffffff', { map: walkTex, roughness: 0.65, metalness: 0.05, envMapIntensity: 0.45 }),
      curb: f3('#ffffff', { map: curbTex, roughness: 0.72, envMapIntensity: 0.30 }),
      zebra: f3('#dce8e6', { roughness: 0.55, envMapIntensity: 0.45 }),
      bts: f3(PALETTE.btsBeam, { roughness: 0.85, envMapIntensity: 0.25 }),
      btsDark: f3('#233f48', { roughness: 0.88, envMapIntensity: 0.20 }),
      shophouseA: f3(PALETTE.shophouseA, { roughness: 0.88, envMapIntensity: 0.20 }),
      shophouseB: f3(PALETTE.shophouseB, { roughness: 0.88, envMapIntensity: 0.20 }),
      windowWarm: new THREE.MeshBasicMaterial({ color: PALETTE.windowWarm }),
      windowDark: f3('#1a2f38', { roughness: 0.25, metalness: 0.25, envMapIntensity: 0.9 }),
      taxiYellow: f3(PALETTE.taxiYellow, { roughness: 0.32, metalness: 0.18, envMapIntensity: 0.95 }),
      taxiGreen: f3(PALETTE.taxiGreen, { roughness: 0.32, metalness: 0.18, envMapIntensity: 0.95 }),
      taxiPink: f3(PALETTE.taxiPink, { roughness: 0.34, metalness: 0.16, envMapIntensity: 0.90 }),
      carSlate: f3('#4b6672', { roughness: 0.38, metalness: 0.22, envMapIntensity: 0.85 }),
      carSilver: f3('#9fb5bc', { roughness: 0.32, metalness: 0.35, envMapIntensity: 1.05 }),
      carDark: f3('#2c3d46', { roughness: 0.36, metalness: 0.25, envMapIntensity: 0.90 }),
      tire: f3('#1a2429', { roughness: 0.92, envMapIntensity: 0.12 }),
      chrome: f3('#c5d7dc', { roughness: 0.20, metalness: 0.85, envMapIntensity: 1.45 }),
      cabinDark: f3(PALETTE.cabinDark, { roughness: 0.84, envMapIntensity: 0.25 }),
      cabinMid: f3(PALETTE.cabinMid, { roughness: 0.78, envMapIntensity: 0.30 }),
      cabinLight: f3(PALETTE.cabinLight, { roughness: 0.72, envMapIntensity: 0.32 }),
      cabinRim: f3(PALETTE.cabinRim, { roughness: 0.70, envMapIntensity: 0.35 }),
      seatDark: f3('#253740', { roughness: 0.86, envMapIntensity: 0.20 }),
      seatPattern: f3('#ffffff', { map: seatPatternTex, roughness: 0.86, envMapIntensity: 0.20 }),
      marigold: f3(PALETTE.marigold, { roughness: 0.68, envMapIntensity: 0.25 }),
      jasmine: f3(PALETTE.jasmine, { roughness: 0.72, envMapIntensity: 0.25 }),
      glassCar: new THREE.MeshStandardMaterial({
        color: '#6ca0aa', roughness: 0.12, metalness: 0.20, transparent: true, opacity: 0.26, envMapIntensity: 1.4,
      }),
      headlight: new THREE.MeshBasicMaterial({ color: PALETTE.headlight }),
      brakeRed: new THREE.MeshBasicMaterial({ color: PALETTE.brakeRed }),
      brakeDim: f3('#5a1e22', { roughness: 0.5, envMapIntensity: 0.3 }),
      signalGreen: new THREE.MeshBasicMaterial({ color: PALETTE.signalGreen }),
      signalOff: f3('#1e2c32', { roughness: 0.7 }),
      plateYellow: f3('#f2c844', { roughness: 0.5, envMapIntensity: 0.4 }),
      whiteSign: new THREE.MeshBasicMaterial({ color: '#f4faf8' }),
    };
  }

  function addF3Box(parent, mats, material, x, y, z, w, h, d, opts = {}) {
    const geo = new THREE.BoxGeometry(w, h, d);
    const mesh = new THREE.Mesh(geo, material);
    mesh.position.set(x, y, z);
    if (opts.ry) mesh.rotation.y = opts.ry;
    if (opts.rx) mesh.rotation.x = opts.rx;
    if (opts.rz) mesh.rotation.z = opts.rz;
    mesh.castShadow = opts.castShadow ?? !material.isMeshBasicMaterial;
    mesh.receiveShadow = opts.receiveShadow ?? !material.isMeshBasicMaterial;
    if (opts.outline !== false) {
      mesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, 24), mats.inkLine));
    }
    parent.add(mesh);
    return mesh;
  }

  /**
   * Sukhumvit / Asok 3-lane wet road + red-white curbs + concrete sidewalks + crosswalk.
   * Road runs along Z (-32 to +24). Right sidewalk is at x > +4.8, Left sidewalk at x < -4.8.
   */
  function buildSukhumvitRoad(parent, mats, { length = 60, crosswalkZ = -12 } = {}) {
    const g = new THREE.Group();
    const road = new THREE.Mesh(new THREE.PlaneGeometry(9.6, length), mats.road);
    road.rotation.x = -Math.PI / 2;
    road.position.set(0, 0, -4);
    road.receiveShadow = true;
    g.add(road);

    // Sidewalks left & right (height 0.16m) + red-white curbs
    for (const side of [-1, 1]) {
      const sx = side * 6.5;
      const sw = new THREE.Mesh(new THREE.PlaneGeometry(3.4, length), mats.sidewalk);
      sw.rotation.x = -Math.PI / 2;
      sw.position.set(sx, 0.16, -4);
      sw.receiveShadow = true;
      g.add(sw);
      addF3Box(g, mats, mats.curb, side * 4.86, 0.08, -4, 0.24, 0.16, length, { castShadow: false });
    }

    // Zebra crosswalk stripes at intersection (crosswalkZ)
    for (let cx = -3.8; cx <= 3.8; cx += 0.95) {
      addF3Box(g, mats, mats.zebra, cx, 0.012, crosswalkZ, 0.48, 0.015, 2.8, { outline: false, castShadow: false });
    }
    // Stop line before crosswalk
    addF3Box(g, mats, mats.zebra, 0, 0.012, crosswalkZ + 2.2, 9.0, 0.015, 0.32, { outline: false, castShadow: false });

    parent.add(g);
    return g;
  }

  /**
   * Elevated Bangkok BTS Skytrain Viaduct & flared concrete pillars (T30 signature silhouette).
   */
  function buildBTSViaduct(parent, mats, { x = -1.6, zStart = -34, zEnd = 20, spacing = 14 } = {}) {
    const g = new THREE.Group();
    const len = zEnd - zStart;
    const zMid = (zStart + zEnd) / 2;
    // Main concrete guideway beam @ y = 6.6m
    addF3Box(g, mats, mats.bts, x, 6.75, zMid, 4.6, 1.35, len, { castShadow: false });
    addF3Box(g, mats, mats.btsDark, x, 6.02, zMid, 3.8, 0.24, len, { castShadow: false });
    // Side parapet rails
    addF3Box(g, mats, mats.bts, x - 2.22, 7.65, zMid, 0.24, 0.65, len, { castShadow: false });
    addF3Box(g, mats, mats.bts, x + 2.22, 7.65, zMid, 0.24, 0.65, len, { castShadow: false });

    for (let z = zStart + 4; z <= zEnd - 4; z += spacing) {
      // Flared BTS column (center median / side)
      addF3Box(g, mats, mats.bts, x, 2.85, z, 1.25, 5.7, 1.25);
      addF3Box(g, mats, mats.bts, x, 5.65, z, 3.20, 0.72, 1.35);
      addF3Box(g, mats, mats.btsDark, x, 0.40, z, 1.50, 0.80, 1.50);
    }
    parent.add(g);
    return g;
  }

  /**
   * Bangkok Shophouse buildings along sidewalk with warm amber glowing windows.
   */
  function buildShophouseRow(parent, mats, { side = 1, zStart = -30, count = 6 } = {}) {
    const g = new THREE.Group();
    const bx = side * 10.6;
    const faceX = side * 8.15;
    for (let i = 0; i < count; i++) {
      const z = zStart + i * 7.6;
      const h = 9.2 + (i % 2) * 2.2;
      const mat = i % 2 === 0 ? mats.shophouseA : mats.shophouseB;
      addF3Box(g, mats, mat, bx, h / 2, z, 4.8, h, 7.4, { castShadow: false });
      // Ground-floor awning canopy
      addF3Box(g, mats, mats.btsDark, faceX - side * 0.45, 3.15, z, 1.15, 0.18, 7.2, { castShadow: false });
      // Ground-floor warm glowing shopfront
      addF3Box(g, mats, mats.windowWarm, faceX, 1.55, z - 1.5, 0.08, 2.2, 2.6, { outline: false, castShadow: false });
      addF3Box(g, mats, mats.windowWarm, faceX, 1.55, z + 1.5, 0.08, 2.2, 2.6, { outline: false, castShadow: false });
      // Upper floor windows (mix of warm lit & dark)
      for (const wy of [4.8, 7.4]) {
        for (const wz of [-2.0, 0.0, 2.0]) {
          const lit = ((i + Math.round(wy) + Math.round(wz)) % 3) !== 0;
          addF3Box(g, mats, lit ? mats.windowWarm : mats.windowDark, faceX, wy, z + wz, 0.08, 1.35, 1.35, { outline: true, castShadow: false });
        }
      }
    }
    parent.add(g);
    return g;
  }

  /**
   * Thai Intersection Traffic Signal Gantry with toggleable Red / Green light (EP002 S37–S38).
   */
  function buildTrafficLight(parent, mats, { x = 4.6, z = -14.5 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    // Vertical steel pole & horizontal cantilever arm over roadway
    addF3Box(g, mats, mats.btsDark, 0, 2.9, 0, 0.22, 5.8, 0.22);
    addF3Box(g, mats, mats.btsDark, -3.2, 5.55, 0, 6.4, 0.20, 0.20);

    const lights = [];
    for (const hx of [-1.8, -4.4]) {
      addF3Box(g, mats, mats.cabinDark, hx, 5.15, 0.16, 0.56, 1.35, 0.34);
      const red = addF3Box(g, mats, mats.brakeRed, hx, 5.54, 0.35, 0.30, 0.30, 0.06, { outline: false, castShadow: false });
      const amber = addF3Box(g, mats, mats.signalOff, hx, 5.15, 0.35, 0.30, 0.30, 0.06, { outline: false, castShadow: false });
      const green = addF3Box(g, mats, mats.signalOff, hx, 4.76, 0.35, 0.30, 0.30, 0.06, { outline: false, castShadow: false });
      lights.push({ red, amber, green });
    }
    const glow = new THREE.PointLight(0xff3b30, 3.0, 12, 1.5);
    glow.position.set(-3.1, 5.2, 0.9);
    g.add(glow);

    function setState(state = 'red') {
      const isGreen = state === 'green';
      for (const l of lights) {
        l.red.material = isGreen ? mats.signalOff : mats.brakeRed;
        l.green.material = isGreen ? mats.signalGreen : mats.signalOff;
      }
      glow.color.set(isGreen ? PALETTE.signalGreen : PALETTE.brakeRed);
    }

    parent.add(g);
    return { group: g, setState };
  }

  /**
   * 3D Thai Marigold + Jasmine Garland (พวงมาลัยดอกไม้ — signature prop of Taxi A!).
   */
  function buildMarigoldGarland(parent, mats, x, y, z) {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    // Hanging cord
    addF3Box(g, mats, mats.jasmine, 0, -0.025, 0, 0.012, 0.05, 0.012, { outline: false, castShadow: false });
    // Circular white jasmine wreath (พวงมะลิ)
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.042, 0.014, 8, 16), mats.jasmine);
    ring.position.set(0, -0.088, 0);
    g.add(ring);
    // Orange marigold crown & hanging dual tails (อุบะดาวเรือง)
    const m1 = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 8), mats.marigold);
    m1.position.set(-0.022, -0.128, 0); g.add(m1);
    const m2 = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 8), mats.marigold);
    m2.position.set( 0.022, -0.128, 0); g.add(m2);
    const tail = new THREE.Mesh(new THREE.SphereGeometry(0.020, 8, 8), mats.marigold);
    tail.position.set(0, -0.165, 0); g.add(tail);
    addF3Box(g, mats, mats.brakeRed, 0, -0.195, 0, 0.014, 0.022, 0.014, { outline: false, castShadow: false });
    parent.add(g);
    return g;
  }

  /**
   * Compliance-clean TRUE F3 3D Thai Taxi (Exterior + openable doors & windows + interior seats).
   * Real dimensions: length 4.55m (front at -Z, rear at +Z), width 1.76m, height 1.48m.
   * Right-hand drive (driver is at +X = +0.42m, passenger front at -X = -0.42m).
   */
  function buildThaiTaxi(parent, mats, { x = 0, z = 0, rotY = 0, variant = 'green_yellow' } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;

    const isPink = variant === 'pink';
    const lowerMat = isPink ? mats.taxiPink : mats.taxiGreen;
    const upperMat = isPink ? mats.taxiPink : mats.taxiYellow;

    // Lower chassis / front hood / rear trunk
    addF3Box(g, mats, lowerMat, 0, 0.56, -1.60, 1.74, 0.54, 1.32); // front bumper/hood base
    addF3Box(g, mats, upperMat, 0, 0.86, -1.55, 1.70, 0.14, 1.24); // hood top
    addF3Box(g, mats, lowerMat, 0, 0.56,  1.66, 1.74, 0.56, 1.18); // rear trunk base
    addF3Box(g, mats, upperMat, 0, 0.88,  1.64, 1.70, 0.14, 1.12); // trunk lid
    addF3Box(g, mats, mats.cabinDark, 0, 0.30, 0, 1.66, 0.12, 2.25); // cabin floor pan

    // Roof + pillars (front windshield & rear window)
    addF3Box(g, mats, upperMat, 0, 1.44, 0.08, 1.50, 0.08, 1.92);
    // A, B, C pillars
    for (const sx of [-0.76, 0.76]) {
      addF3Box(g, mats, upperMat, sx, 1.16, -0.82, 0.07, 0.56, 0.10, { rx: 0.36 });
      addF3Box(g, mats, mats.cabinDark, sx, 1.16, 0.04, 0.07, 0.56, 0.12);
      addF3Box(g, mats, upperMat, sx, 1.16,  0.96, 0.07, 0.56, 0.14, { rx: -0.34 });
    }
    // Front & rear windshields
    addF3Box(g, mats, mats.glassCar, 0, 1.16, -0.88, 1.48, 0.58, 0.03, { rx: 0.42, outline: false, castShadow: false });
    addF3Box(g, mats, mats.glassCar, 0, 1.16,  1.02, 1.48, 0.56, 0.03, { rx: -0.38, outline: false, castShadow: false });

    // TAXI-METER roof sign (compliance-clean)
    const signTex = makeCanvasTex(256, 80, (ctx, w, h) => {
      ctx.fillStyle = '#f8fdfc'; ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = '#d62828';
      ctx.font = 'bold 34px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('TAXI-METER', w / 2, 52);
    });
    const signMat = new THREE.MeshBasicMaterial({ map: signTex });
    addF3Box(g, mats, upperMat, 0, 1.56, -0.25, 0.62, 0.16, 0.22);
    const signFront = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.13), signMat);
    signFront.position.set(0, 1.56, -0.365); signFront.rotation.y = Math.PI; g.add(signFront);
    const signBack = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.13), signMat);
    signBack.position.set(0, 1.56, -0.135); g.add(signBack);

    // Interior seats, dashboard, right-hand steering wheel & garland
    const seatMat = isPink ? mats.seatPattern : mats.seatDark;
    addF3Box(g, mats, mats.cabinDark, 0, 0.78, -0.78, 1.54, 0.34, 0.42); // dash
    addF3Box(g, mats, mats.cabinMid, 0.42, 0.96, -0.56, 0.32, 0.32, 0.06); // steering wheel (RHD right!)
    addF3Box(g, mats, seatMat, -0.38, 0.66, -0.12, 0.56, 0.58, 0.48); // front left seat
    addF3Box(g, mats, seatMat,  0.38, 0.66, -0.12, 0.56, 0.58, 0.48); // front right driver seat
    addF3Box(g, mats, seatMat,  0,    0.68,  0.76, 1.44, 0.64, 0.52); // rear bench seat
    if (!isPink) {
      buildMarigoldGarland(g, mats, 0, 1.32, -0.74);
    }

    // Openable doors (pivot at front hinge of each door) + rollable glass window!
    function makeDoor(sideX, hingeZ, len, isFront) {
      const piv = new THREE.Group();
      piv.position.set(sideX, 0, hingeZ);
      const cz = len / 2;
      addF3Box(piv, mats, lowerMat, 0, 0.58, cz, 0.08, 0.52, len);
      addF3Box(piv, mats, upperMat, 0, 0.88, cz, 0.08, 0.10, len);
      const win = addF3Box(piv, mats, mats.glassCar, 0, 1.15, cz, 0.03, 0.46, len - 0.10, { outline: false, castShadow: false });
      g.add(piv);
      return { pivot: piv, window: win };
    }
    const doors = {
      fl: makeDoor(-0.84, -0.92, 0.96, true),
      fr: makeDoor( 0.84, -0.92, 0.96, true),
      rl: makeDoor(-0.84,  0.08, 0.94, false),
      rr: makeDoor( 0.84,  0.08, 0.94, false),
    };

    // Wheels (4x)
    for (const wx of [-0.82, 0.82]) {
      for (const wz of [-1.38, 1.38]) {
        addF3Box(g, mats, mats.tire, wx, 0.32, wz, 0.24, 0.64, 0.64);
        addF3Box(g, mats, mats.chrome, wx + Math.sign(wx) * 0.125, 0.32, wz, 0.02, 0.36, 0.36, { outline: false });
      }
    }

    // Compliance-clean headlights, brake lights & blank yellow license plates (NO real numbers/logos!)
    addF3Box(g, mats, mats.headlight, -0.64, 0.66, -2.27, 0.34, 0.14, 0.04, { outline: false });
    addF3Box(g, mats, mats.headlight,  0.64, 0.66, -2.27, 0.34, 0.14, 0.04, { outline: false });
    addF3Box(g, mats, mats.plateYellow, 0, 0.44, -2.27, 0.36, 0.14, 0.02);
    const blL = addF3Box(g, mats, mats.brakeRed, -0.64, 0.72, 2.26, 0.36, 0.16, 0.04, { outline: false });
    const blR = addF3Box(g, mats, mats.brakeRed,  0.64, 0.72, 2.26, 0.36, 0.16, 0.04, { outline: false });
    addF3Box(g, mats, mats.plateYellow, 0, 0.50, 2.26, 0.36, 0.14, 0.02);

    parent.add(g);
    return {
      group: g,
      doors,
      setDoorOpen(key, rad) {
        if (!doors[key]) return;
        const sign = key.endsWith('l') ? -1 : 1;
        doors[key].pivot.rotation.y = sign * rad;
      },
      setWindowLevel(key, level = 1) {
        // level 0 = fully rolled down, 1 = fully up
        if (!doors[key]) return;
        const h = Math.max(0.02, 0.46 * level);
        doors[key].window.scale.y = Math.max(0.04, level);
        doors[key].window.position.y = 0.92 + h / 2;
      },
      setBrakeLights(on) {
        blL.material = on ? mats.brakeRed : mats.brakeDim;
        blR.material = on ? mats.brakeRed : mats.brakeDim;
      },
    };
  }

  /**
   * Detailed TRUE F3 Right-Hand-Drive Taxi Cabin Interior (sampled from T32/far.png)
   * Positioned at world coords so looking out the windshield shows the real 3D Sukhumvit traffic jam!
   */
  function buildTaxiCabinInterior(parent, mats, { x = 0, z = 0, variant = 'green_yellow' } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    const isPink = variant === 'pink';

    // Cabin ceiling, floor, A/B pillars, warm dusk rim trim
    addF3Box(g, mats, mats.cabinDark, 0, 1.50, 0.05, 1.64, 0.08, 2.25, { castShadow: false });
    addF3Box(g, mats, mats.cabinDark, 0, 0.24, 0.05, 1.64, 0.08, 2.25, { castShadow: false });
    for (const sx of [-0.79, 0.79]) {
      addF3Box(g, mats, mats.cabinDark, sx, 0.56, 0.05, 0.08, 0.64, 2.20, { castShadow: false });
      addF3Box(g, mats, mats.cabinLight, sx - Math.sign(sx) * 0.05, 0.84, 0.05, 0.04, 0.08, 2.10, { castShadow: false });
      // Angled A-pillar with T32 warm sunset rim accent!
      addF3Box(g, mats, mats.cabinMid, sx, 1.18, -0.84, 0.10, 0.66, 0.12, { rx: 0.34, castShadow: false });
      addF3Box(g, mats, mats.cabinRim, sx - Math.sign(sx) * 0.045, 1.18, -0.82, 0.02, 0.64, 0.03, { rx: 0.34, outline: false, castShadow: false });
    }

    // Dashboard (T32 layered teal + warm top rim)
    addF3Box(g, mats, mats.cabinDark, 0, 0.68, -0.82, 1.58, 0.42, 0.46, { castShadow: false });
    addF3Box(g, mats, mats.cabinMid,  0, 0.90, -0.84, 1.56, 0.08, 0.44, { castShadow: false });
    addF3Box(g, mats, mats.cabinLight, 0, 0.78, -0.60, 1.52, 0.12, 0.04, { castShadow: false });
    addF3Box(g, mats, mats.cabinRim,  0, 0.945, -1.02, 1.54, 0.02, 0.04, { outline: false, castShadow: false });

    // Center console & gear shifter + Taxi Meter box
    addF3Box(g, mats, mats.cabinDark, 0, 0.48, -0.35, 0.28, 0.44, 0.85, { castShadow: false });
    // Taxi Meter display (ON red digits for Taxi A, OFF dark for Taxi B!)
    const meterTex = makeCanvasTex(256, 96, (ctx, w, h) => {
      ctx.fillStyle = '#101c22'; ctx.fillRect(0, 0, w, h);
      if (!isPink) {
        ctx.fillStyle = '#ff4b3e';
        ctx.font = 'bold 44px monospace';
        ctx.textAlign = 'right';
        ctx.fillText('185', 165, 62);
        ctx.fillStyle = '#58d698';
        ctx.font = 'bold 20px monospace';
        ctx.fillText('BAHT', 238, 62);
      } else {
        ctx.fillStyle = '#24353d';
        ctx.font = 'bold 34px monospace';
        ctx.textAlign = 'center';
        ctx.fillText('---  OFF', 128, 58);
      }
    });
    addF3Box(g, mats, mats.cabinDark, 0, 0.86, -0.66, 0.26, 0.11, 0.10, { castShadow: false });
    const meterFace = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.08), new THREE.MeshBasicMaterial({ map: meterTex }));
    meterFace.position.set(0, 0.86, -0.608);
    g.add(meterFace);

    // "ส่งรถ 18:00" windshield sign on Taxi A
    if (!isPink) {
      const cardTex = makeCanvasTex(256, 96, (ctx, w, h) => {
        ctx.fillStyle = '#fff5d8'; ctx.fillRect(0, 0, w, h);
        ctx.strokeStyle = '#102026'; ctx.lineWidth = 8; ctx.strokeRect(4, 4, w - 8, h - 8);
        ctx.fillStyle = '#c82828';
        ctx.font = 'bold 40px "Noto Sans Thai", system-ui, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('ส่งรถ 18:00', w / 2, 62);
      });
      const card = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 0.105), new THREE.MeshBasicMaterial({ map: cardTex }));
      card.position.set(-0.34, 0.99, -0.90);
      card.rotation.y = 0.12;
      g.add(card);
    }

    // Right-hand steering wheel (+X = +0.42)
    const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.175, 0.024, 10, 22), mats.cabinDark);
    wheel.position.set(0.42, 0.92, -0.52);
    wheel.rotation.x = -0.28;
    g.add(wheel);

    // Dynamic Rearview Mirror (for S01 / S30 / S31 shadow & white-eyes reflection!)
    const mirCv = document.createElement('canvas');
    mirCv.width = 256; mirCv.height = 96;
    const mctx = mirCv.getContext('2d');
    const mirTex = new THREE.CanvasTexture(mirCv);
    if ('colorSpace' in mirTex && THREE.SRGBColorSpace) mirTex.colorSpace = THREE.SRGBColorSpace;

    function setMirrorMode(mode = 'shadow') {
      mctx.fillStyle = '#1c323b'; mctx.fillRect(0, 0, 256, 96);
      // Back window glow
      mctx.fillStyle = '#3c5e69'; mctx.fillRect(14, 12, 228, 42);
      if (mode === 'shadow' || mode === 'white_eyes') {
        // Dark hunched silhouette of G02 in back seat
        mctx.fillStyle = '#141923';
        mctx.beginPath(); mctx.ellipse(134, 62, 46, 36, 0, 0, Math.PI * 2); mctx.fill();
        mctx.beginPath(); mctx.arc(134, 34, 22, 0, Math.PI * 2); mctx.fill();
        if (mode === 'white_eyes') {
          // Pale infected eyes catching brake light (S31!)
          mctx.fillStyle = '#f2f7c8';
          mctx.beginPath(); mctx.ellipse(126, 34, 4.5, 2.8, 0, 0, Math.PI * 2); mctx.fill();
          mctx.beginPath(); mctx.ellipse(142, 34, 4.5, 2.8, 0, 0, Math.PI * 2); mctx.fill();
        }
      }
      // Subtle mirror glass gleam
      mctx.strokeStyle = 'rgba(200,235,240,0.35)'; mctx.lineWidth = 4;
      mctx.beginPath(); mctx.moveTo(20, 88); mctx.lineTo(54, 10); mctx.stroke();
      mirTex.needsUpdate = true;
    }
    setMirrorMode('shadow');

    addF3Box(g, mats, mats.cabinDark, 0, 1.36, -0.78, 0.30, 0.10, 0.04, { castShadow: false });
    const mirFace = new THREE.Mesh(new THREE.PlaneGeometry(0.27, 0.082), new THREE.MeshBasicMaterial({ map: mirTex }));
    mirFace.position.set(0, 1.36, -0.756);
    g.add(mirFace);

    // Hanging marigold flower garland right under rearview mirror (Taxi A)
    let garland = null;
    if (!isPink) {
      garland = buildMarigoldGarland(g, mats, 0, 1.31, -0.74);
    }

    // Front headrests + seat backs + rear bench (with optional bandaged hand gripping driver backrest!)
    const seatMat = isPink ? mats.seatPattern : mats.seatDark;
    addF3Box(g, mats, seatMat, -0.40, 0.66, -0.02, 0.54, 0.62, 0.14);
    addF3Box(g, mats, seatMat, -0.40, 1.08, -0.02, 0.24, 0.20, 0.11);
    addF3Box(g, mats, seatMat,  0.40, 0.66, -0.02, 0.54, 0.62, 0.14);
    addF3Box(g, mats, seatMat,  0.40, 1.08, -0.02, 0.24, 0.20, 0.11);
    addF3Box(g, mats, seatMat,  0,    0.58,  0.86, 1.48, 0.58, 0.54);

    // Bandaged right hand gripping front seat shoulder (S01 / S02 / S30 key visual prop!)
    const bandagedHand = new THREE.Group();
    bandagedHand.position.set(0.22, 0.99, 0.03);
    addF3Box(bandagedHand, mats, mats.whiteSign, 0, 0, 0, 0.12, 0.07, 0.12);
    addF3Box(bandagedHand, mats, mats.cabinRim, 0, 0.005, -0.055, 0.09, 0.04, 0.05, { outline: true });
    bandagedHand.visible = false;
    g.add(bandagedHand);

    parent.add(g);
    return {
      group: g,
      garland,
      bandagedHand,
      setMirrorMode,
    };
  }

  /**
   * Background Sukhumvit traffic sedan (compliance-clean, brake lights glowing red).
   */
  function buildTrafficCar(parent, mats, { x = 0, z = 0, rotY = 0, color = 'slate', brakeOn = true, doorOpen = false } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;
    const bodyMat = color === 'silver' ? mats.carSilver : color === 'dark' ? mats.carDark : mats.carSlate;
    addF3Box(g, mats, bodyMat, 0, 0.58, 0, 1.76, 0.58, 4.40);
    addF3Box(g, mats, bodyMat, 0, 1.14, 0.15, 1.48, 0.56, 2.10);
    addF3Box(g, mats, mats.glassCar, 0, 1.14, 0.15, 1.50, 0.44, 1.90, { outline: false, castShadow: false });
    for (const wx of [-0.82, 0.82]) {
      for (const wz of [-1.32, 1.32]) addF3Box(g, mats, mats.tire, wx, 0.30, wz, 0.24, 0.60, 0.60);
    }
    const blMat = brakeOn ? mats.brakeRed : mats.brakeDim;
    addF3Box(g, mats, blMat, -0.62, 0.72, 2.21, 0.36, 0.14, 0.04, { outline: false });
    addF3Box(g, mats, blMat,  0.62, 0.72, 2.21, 0.36, 0.14, 0.04, { outline: false });
    addF3Box(g, mats, mats.headlight, -0.62, 0.64, -2.21, 0.34, 0.14, 0.04, { outline: false });
    addF3Box(g, mats, mats.headlight,  0.62, 0.64, -2.21, 0.34, 0.14, 0.04, { outline: false });
    if (doorOpen) {
      addF3Box(g, mats, bodyMat, 1.18, 0.72, -0.35, 0.08, 0.62, 0.92, { ry: 0.72 });
    }
    parent.add(g);
    return g;
  }

  /**
   * Auto-calibrated Rig F Standee (matches wit-f3-3d-set SKILL.md including calibrate() + placeSeated()).
   * Adds optional bandageRightHand (for G02) and silhouetteDark (for mysterious backseat G02 shadow).
   */
  function createRigFStandee(scene, pairId, realHeightM = 1.68, opts = {}) {
    const cv = document.createElement('canvas');
    cv.width = 640; cv.height = 640;
    const ctx = cv.getContext('2d');
    const tex = new THREE.CanvasTexture(cv);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    tex.minFilter = THREE.LinearFilter; tex.magFilter = THREE.LinearFilter;

    const tintHex = opts.silhouette ? '#1a202e' : (opts.dim ? '#b6cbd0' : '#ffffff');
    const emInt = opts.silhouette ? 0.08 : (opts.dim ? 0.42 : 0.58);

    const geo = new THREE.PlaneGeometry(1, 1);
    geo.translate(0, 0.5, 0);
    const mat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(tintHex),
      map: tex, alphaTest: 0.42, transparent: false, roughness: 0.92, metalness: 0.0,
      side: THREE.DoubleSide, emissive: new THREE.Color(tintHex), emissiveMap: tex,
      emissiveIntensity: emInt, envMapIntensity: 0.18,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = true; mesh.receiveShadow = true; mesh.renderOrder = 3;
    mesh.customDepthMaterial = new THREE.MeshDepthMaterial({
      depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.42,
    });
    scene.add(mesh);

    const aoTex = makeCanvasTex(128, 128, (g, w, h) => {
      const gr = g.createRadialGradient(w/2, h/2, 4, w/2, h/2, w/2);
      gr.addColorStop(0, 'rgba(16,32,38,0.48)');
      gr.addColorStop(0.55, 'rgba(16,32,38,0.18)');
      gr.addColorStop(1, 'rgba(16,32,38,0)');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
    });
    const ao = new THREE.Mesh(
      new THREE.PlaneGeometry(0.95, 0.48),
      new THREE.MeshBasicMaterial({ map: aoTex, transparent: true, depthWrite: false })
    );
    ao.rotation.x = -Math.PI / 2;
    ao.position.y = 0.015;
    scene.add(ao);

    let yGroundOffset = 0;
    let boundRig = null;
    let isLocked = false;
    let lockedRotY = 0;

    function getRig() {
      if (!boundRig) boundRig = F3Wardrobe.bind(...pairId.split('/'));
      return boundRig;
    }

    function drawRightBandage(g, p) {
      // Draw crisp clean white gauze wrap around right wrist/hand (G02 continuity prop)
      const arm = p.arms && p.arms[1];
      if (!arm || !arm.hand) return;
      const hx = arm.hand[0], hy = arm.hand[1];
      g.save();
      g.fillStyle = '#f5f7f2';
      g.strokeStyle = '#102026';
      g.lineWidth = 2.0;
      g.beginPath();
      g.ellipse(hx, hy, 8.5, 6.5, 0.25, 0, Math.PI * 2);
      g.fill(); g.stroke();
      g.strokeStyle = '#9bb2b8'; g.lineWidth = 1.2;
      g.beginPath(); g.moveTo(hx - 6, hy - 1); g.lineTo(hx + 6, hy + 2); g.stroke();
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
      if (opts.bandageRightHand) drawRightBandage(ctx, p);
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
        ao.visible = visible && yExtra <= 0.05;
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
        if (isLocked) { mesh.rotation.y = lockedRotY; return; }
        mesh.rotation.y = Math.atan2(cam.position.x - mesh.position.x, cam.position.z - mesh.position.z);
      },
    };
  }

  return {
    PALETTE,
    createWorld,
    createMaterials,
    addF3Box,
    buildSukhumvitRoad,
    buildBTSViaduct,
    buildShophouseRow,
    buildTrafficLight,
    buildMarigoldGarland,
    buildThaiTaxi,
    buildTaxiCabinInterior,
    buildTrafficCar,
    createRigFStandee,
  };
})();
