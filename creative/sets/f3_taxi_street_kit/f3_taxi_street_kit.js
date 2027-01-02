/**
 * WIT TRUE F3 Modular 3D Thai Taxi & Sukhumvit Street Kit (v1.2 — Full TRUE F3 Painterly Surface Detail)
 * Follows .agents/skills/wit-f3-3d-set/SKILL.md + PRODUCTION_COMPLIANCE.md:
 * - Sampled T30 (Sukhumvit BTS street) + T32 (Thai Taxi interior) TRUE F3 palette
 * - Clean Telltale/TRUE F3 painterly canvas textures (panel seams, concrete joints, Thai shophouse shutters,
 *   blind-guide footpath tiles, wet rain-streaked asphalt, multi-spoke alloy rims, multi-chamber headlights,
 *   T32 cabin vents/screen, subtle raindrop glass reflections) — NO dirty Borderlands cross-hatching
 * - #102026 crisp EdgesGeometry ink outlines + Offline Procedural PMREM IBL
 * - Compliance-clean vehicles & signage: blank yellow taxi plates, zero real brand logos
 * - Auto-calibrated Rig F / P9 standee with calibrate(), placeSeated(), G02 bandage & shadow mode
 */
globalThis.F3TaxiStreetKit = (() => {
  const PALETTE = {
    ink: 0x102026,
    inkHex: '#102026',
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

  function makeCanvasTex(w, h, paint, rx = 1, ry = 1, repeat = true) {
    const c = document.createElement('canvas');
    c.width = w; c.height = h;
    paint(c.getContext('2d'), w, h);
    const tex = new THREE.CanvasTexture(c);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    if (repeat) {
      tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(rx, ry);
    } else {
      tex.wrapS = tex.wrapT = THREE.ClampToEdgeWrapping;
    }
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
    sky.addColorStop(0.49, '#c98e54');
    sky.addColorStop(0.55, '#253c45');
    sky.addColorStop(1.0, '#102026');
    g.fillStyle = sky; g.fillRect(0, 0, 512, 256);
    g.fillStyle = 'rgba(255, 200, 110, 0.88)';
    g.fillRect(40, 112, 85, 16);
    g.fillRect(210, 108, 110, 18);
    g.fillRect(390, 114, 75, 14);
    g.fillStyle = 'rgba(255, 70, 60, 0.72)';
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
    scene.fog = new THREE.FogExp2('#243b44', 0.015);
    scene.environment = buildRainyStreetEnv(renderer);

    const camera = new THREE.PerspectiveCamera(fov, width / height, 0.08, 120);

    const hemi = new THREE.HemisphereLight(0xaad0d8, 0x2a4049, 1.08);
    scene.add(hemi);

    const key = new THREE.DirectionalLight(0xffdfb8, 1.18);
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

    const fill = new THREE.DirectionalLight(0x74aeb8, 0.56);
    fill.position.set(-10, 6, -8);
    scene.add(fill);

    function setMood(mood = 'rain_dusk_1755') {
      if (mood === 'dusk_1855') {
        scene.background.set('#182a33');
        scene.fog.color.set('#1b303a');
        hemi.intensity = 0.88;
        key.intensity = 0.98;
        fill.intensity = 0.44;
      } else {
        scene.background.set('#28434e');
        scene.fog.color.set('#2b4854');
        hemi.intensity = 1.10;
        key.intensity = 1.20;
        fill.intensity = 0.56;
      }
    }

    return { renderer, scene, camera, lights: { hemi, key, fill }, setMood };
  }

  // Deterministic pseudo-random for crisp repeatable painterly surface variation
  function seeded(seed) {
    let s = seed % 2147483647;
    if (s <= 0) s += 2147483646;
    return () => (s = (s * 16807) % 2147483647) / 2147483647;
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

    // 1. Wet Sukhumvit asphalt (1024x1024): tire wear tracks, warm/cyan rain puddle sheen, drain grates, crisp Bangkok lane dashes
    const roadTex = makeCanvasTex(1024, 1024, (g, w, h) => {
      const rnd = seeded(101);
      g.fillStyle = PALETTE.asphalt; g.fillRect(0, 0, w, h);
      // Subtle painterly longitudinal asphalt bands & tire tracks
      const laneCenters = [170, 512, 854];
      for (const cx of laneCenters) {
        g.fillStyle = 'rgba(12, 24, 30, 0.45)';
        g.fillRect(cx - 88, 0, 42, h);
        g.fillRect(cx + 46, 0, 42, h);
        // Subtle wet sheen highlight center of lane
        const gr = g.createLinearGradient(cx - 40, 0, cx + 40, 0);
        gr.addColorStop(0, 'rgba(65,118,128,0)');
        gr.addColorStop(0.5, 'rgba(84,148,158,0.16)');
        gr.addColorStop(1, 'rgba(65,118,128,0)');
        g.fillStyle = gr; g.fillRect(cx - 40, 0, 80, h);
      }
      // Subtle rain puddle patches + warm amber streetlight reflection smears (T30 painterly style!)
      for (let i = 0; i < 36; i++) {
        const px = rnd() * w, py = rnd() * h;
        const rw = 26 + rnd() * 74, rh = 50 + rnd() * 140;
        g.fillStyle = i % 3 === 0 ? 'rgba(242, 168, 75, 0.085)' : 'rgba(102, 168, 178, 0.095)';
        g.beginPath(); g.ellipse(px, py, rw / 2, rh / 2, 0, 0, Math.PI * 2); g.fill();
      }
      // Subtle tarmac patch seams (clean F3 ink hairline)
      g.strokeStyle = 'rgba(16, 32, 38, 0.38)'; g.lineWidth = 2;
      g.beginPath(); g.moveTo(0, 310); g.lineTo(w, 318); g.stroke();
      g.beginPath(); g.moveTo(0, 760); g.lineTo(w, 752); g.stroke();

      // Storm drain grates along left & right curb edges
      for (const dy of [180, 690]) {
        for (const dx of [32, w - 72]) {
          g.fillStyle = '#132229'; g.fillRect(dx, dy, 40, 72);
          g.strokeStyle = '#385763'; g.lineWidth = 3;
          g.strokeRect(dx, dy, 40, 72);
          for (let gy = dy + 10; gy < dy + 68; gy += 12) {
            g.beginPath(); g.moveTo(dx + 4, gy); g.lineTo(dx + 36, gy); g.stroke();
          }
        }
      }

      // Dashed cyan-teal Bangkok lane lines with slight paint wear
      g.fillStyle = PALETTE.laneCyan;
      for (const lx of [340, 684]) {
        for (const ly of [50, 560]) {
          g.fillRect(lx - 7, ly, 14, 290);
          g.strokeStyle = '#102026'; g.lineWidth = 2;
          g.strokeRect(lx - 7, ly, 14, 290);
        }
      }
      // Edge solid lines
      g.fillStyle = '#92bac2';
      g.fillRect(14, 0, 12, h);
      g.fillRect(w - 26, 0, 12, h);
    }, 1, 7);

    // 2. Bangkok Sidewalk tiles + tactile yellow blind-guide strip + clean grout & wet sheen
    const walkTex = makeCanvasTex(512, 512, (g, w, h) => {
      const rnd = seeded(202);
      g.fillStyle = PALETTE.sidewalk; g.fillRect(0, 0, w, h);
      const sz = 64;
      const shades = ['#4b758a', '#466f83', '#507b90', '#487286', '#436a7d'];
      for (let y = 0; y < h; y += sz) {
        for (let x = 0; x < w; x += sz) {
          g.fillStyle = shades[Math.floor(rnd() * shades.length)];
          g.fillRect(x + 2, y + 2, sz - 4, sz - 4);
          // Subtle wet top-left highlight bevel on each tile
          g.fillStyle = 'rgba(195, 232, 240, 0.10)';
          g.fillRect(x + 3, y + 3, sz - 6, 4);
        }
      }
      // Tactile yellow Bangkok blind-guide blocks running down center-inner sidewalk!
      const tx = 192;
      g.fillStyle = '#d4ad3c';
      g.fillRect(tx, 0, 56, h);
      g.fillStyle = '#b48d28';
      for (let y = 0; y < h; y += 64) {
        for (let rx = tx + 8; rx < tx + 52; rx += 12) {
          g.fillRect(rx, y + 6, 5, 52);
        }
      }
      // Crisp F3 grout lines
      g.strokeStyle = PALETTE.sidewalkGrout; g.lineWidth = 3;
      for (let i = 0; i <= 512; i += sz) {
        g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 512); g.stroke();
        g.beginPath(); g.moveTo(0, i); g.lineTo(512, i); g.stroke();
      }
    }, 1, 16);

    // 3. Thai Red-White Curb with concrete texture & road-edge rain weathering
    const curbTex = makeCanvasTex(256, 512, (g, w, h) => {
      for (let i = 0; i < 8; i++) {
        g.fillStyle = i % 2 === 0 ? PALETTE.curbRed : PALETTE.curbWhite;
        g.fillRect(0, i * 64, w, 64);
        // Subtle painterly top highlight & bottom rain-splash shadow
        g.fillStyle = 'rgba(255,255,255,0.14)';
        g.fillRect(0, i * 64, w, 10);
        g.fillStyle = 'rgba(16,32,38,0.22)';
        g.fillRect(0, i * 64 + 54, w, 10);
        // Ink joint divider between curb blocks
        g.strokeStyle = '#102026'; g.lineWidth = 3;
        g.beginPath(); g.moveTo(0, i * 64); g.lineTo(w, i * 64); g.stroke();
      }
    }, 1, 10);

    // 4. BTS Precast Concrete texture (clean panel seams, bolt rivets, subtle rainwater tonal streaks)
    const btsTex = makeCanvasTex(512, 512, (g, w, h) => {
      const rnd = seeded(303);
      g.fillStyle = PALETTE.btsBeam; g.fillRect(0, 0, w, h);
      // Precast concrete segmental blocks
      for (let x = 0; x < w; x += 128) {
        g.fillStyle = x % 256 === 0 ? 'rgba(255,255,255,0.05)' : 'rgba(16,32,38,0.06)';
        g.fillRect(x, 0, 128, h);
        // Subtle clean vertical rainwater tonal bands (Telltale style, clean matte!)
        for (let d = 0; d < 4; d++) {
          const dx = x + 16 + rnd() * 96;
          const gr = g.createLinearGradient(0, 0, 0, 180 + rnd() * 240);
          gr.addColorStop(0, 'rgba(20, 40, 48, 0.28)');
          gr.addColorStop(1, 'rgba(20, 40, 48, 0)');
          g.fillStyle = gr; g.fillRect(dx, 0, 6 + rnd() * 8, 420);
        }
        // Ink concrete segment joint
        g.strokeStyle = '#1b353e'; g.lineWidth = 4;
        g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke();
      }
      // Horizontal form-tie band & bolt dots
      g.strokeStyle = 'rgba(16,32,38,0.35)'; g.lineWidth = 3;
      g.beginPath(); g.moveTo(0, 256); g.lineTo(w, 256); g.stroke();
      g.fillStyle = '#213a43';
      for (let x = 32; x < w; x += 64) {
        g.beginPath(); g.arc(x, 64, 4, 0, Math.PI * 2); g.fill();
        g.beginPath(); g.arc(x, 448, 4, 0, Math.PI * 2); g.fill();
      }
    }, 3, 1);

    // 5. Bangkok Shophouse Wall Concrete + Ledges + Subtle Plaster Bands (2 variants)
    function makeShophouseWallTex(baseHex, accentHex, seedNum) {
      return makeCanvasTex(512, 512, (g, w, h) => {
        const rnd = seeded(seedNum);
        g.fillStyle = baseHex; g.fillRect(0, 0, w, h);
        // Horizontal floor slab bands & subtle rain-drip shading under ledges
        for (const fy of [128, 256, 384]) {
          g.fillStyle = accentHex; g.fillRect(0, fy - 8, w, 16);
          const gr = g.createLinearGradient(0, fy + 8, 0, fy + 48);
          gr.addColorStop(0, 'rgba(16,32,38,0.28)');
          gr.addColorStop(1, 'rgba(16,32,38,0)');
          g.fillStyle = gr; g.fillRect(0, fy + 8, w, 40);
          g.strokeStyle = '#183038'; g.lineWidth = 3;
          g.beginPath(); g.moveTo(0, fy - 8); g.lineTo(w, fy - 8); g.stroke();
          g.beginPath(); g.moveTo(0, fy + 8); g.lineTo(w, fy + 8); g.stroke();
        }
        // Subtle vertical wall pilaster dividers
        for (const vx of [170, 340]) {
          g.fillStyle = 'rgba(255,255,255,0.06)'; g.fillRect(vx - 8, 0, 16, h);
          g.strokeStyle = 'rgba(16,32,38,0.35)'; g.lineWidth = 3;
          g.beginPath(); g.moveTo(vx - 8, 0); g.lineTo(vx - 8, h); g.stroke();
          g.beginPath(); g.moveTo(vx + 8, 0); g.lineTo(vx + 8, h); g.stroke();
        }
        // Subtle plaster tonal blocks
        for (let i = 0; i < 18; i++) {
          g.fillStyle = i % 2 === 0 ? 'rgba(255,255,255,0.04)' : 'rgba(16,32,38,0.05)';
          g.fillRect(rnd() * w, rnd() * h, 40 + rnd() * 60, 20 + rnd() * 35);
        }
      }, 1, 1);
    }

    // 6. Warm Shophouse Window Texture (glass mullions + warm interior curtain glow + dark frame)
    const winWarmTex = makeCanvasTex(256, 256, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0.0, '#ffd485');
      gr.addColorStop(0.55, '#f2a84b');
      gr.addColorStop(1.0, '#c87734');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      // Soft interior curtain / Venetian blind stripes
      g.fillStyle = 'rgba(120, 56, 24, 0.16)';
      for (let y = 16; y < 110; y += 14) g.fillRect(10, y, w - 20, 5);
      // Window frame & mullions in crisp F3 ink
      g.strokeStyle = '#183038'; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14);
      g.lineWidth = 8;
      g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, h); g.stroke();
      g.beginPath(); g.moveTo(0, h * 0.56); g.lineTo(w, h * 0.56); g.stroke();
      // Diagonal F3 window highlight
      g.fillStyle = 'rgba(255, 250, 224, 0.25)';
      g.beginPath(); g.moveTo(24, 16); g.lineTo(68, 16); g.lineTo(24, 130); g.closePath(); g.fill();
    }, 1, 1, false);

    // 7. Corrugated Thai Shopfront Roll-up Shutter Texture (ประตูเหล็กม้วน)
    const shutterTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.fillStyle = '#3b5c64'; g.fillRect(0, 0, w, h);
      for (let y = 0; y < h; y += 16) {
        g.fillStyle = '#4c737c'; g.fillRect(0, y, w, 6);
        g.fillStyle = '#253d44'; g.fillRect(0, y + 12, w, 4);
      }
      g.strokeStyle = '#102026'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
    }, 1, 1, false);

    // 8. Painted Sedan Body Texture (subtle F3 cel highlight band + crisp door/body seam accents)
    function makeCarPaintTex(mainHex, hiHex, lowHex) {
      return makeCanvasTex(512, 256, (g, w, h) => {
        const gr = g.createLinearGradient(0, 0, 0, h);
        gr.addColorStop(0.0, hiHex);
        gr.addColorStop(0.32, mainHex);
        gr.addColorStop(0.75, mainHex);
        gr.addColorStop(1.0, lowHex);
        g.fillStyle = gr; g.fillRect(0, 0, w, h);
        // Clean Telltale/F3 horizontal character crease line
        g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(0, h * 0.24, w, 5);
        g.fillStyle = 'rgba(16,32,38,0.16)'; g.fillRect(0, h * 0.27, w, 3);
      }, 1, 1);
    }

    // 9. Tinted Sedan Glass Texture (clean anime/Telltale diagonal reflection bands + faint rain streaks)
    const glassTintTex = makeCanvasTex(256, 256, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0.0, '#2a4d59');
      gr.addColorStop(0.45, '#19323c');
      gr.addColorStop(1.0, '#102129');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      // Clean crisp reflection streaks (T30/T32 style)
      g.fillStyle = 'rgba(155, 214, 222, 0.22)';
      g.beginPath(); g.moveTo(28, 0); g.lineTo(74, 0); g.lineTo(18, h); g.lineTo(0, h); g.closePath(); g.fill();
      g.fillStyle = 'rgba(242, 185, 110, 0.14)';
      g.beginPath(); g.moveTo(130, 0); g.lineTo(156, 0); g.lineTo(96, h); g.lineTo(74, h); g.closePath(); g.fill();
      // Subtle vertical raindrop streaks
      g.strokeStyle = 'rgba(195, 234, 240, 0.18)'; g.lineWidth = 2;
      for (const rx of [42, 92, 168, 218]) {
        g.beginPath(); g.moveTo(rx, 24); g.lineTo(rx - 4, 96); g.stroke();
        g.beginPath(); g.moveTo(rx + 12, 130); g.lineTo(rx + 8, 210); g.stroke();
      }
    }, 1, 1, false);

    // 10. 5-Spoke Alloy Rim Texture (crisp metallic spokes + dark brake cavity + ink outline)
    const alloyRimTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.fillStyle = '#142026'; g.fillRect(0, 0, w, h);
      g.strokeStyle = '#c5d7dc'; g.lineWidth = 18;
      g.beginPath(); g.arc(128, 128, 112, 0, Math.PI * 2); g.stroke();
      // 5 twin-style alloy spokes
      g.strokeStyle = '#b4c9cf'; g.lineWidth = 20; g.lineCap = 'round';
      for (let i = 0; i < 5; i++) {
        const a = (i / 5) * Math.PI * 2 - Math.PI / 2;
        g.beginPath();
        g.moveTo(128 + Math.cos(a) * 26, 128 + Math.sin(a) * 26);
        g.lineTo(128 + Math.cos(a) * 104, 128 + Math.sin(a) * 104);
        g.stroke();
      }
      // Center hubcap + 5 lug nuts
      g.fillStyle = '#8fa9b0';
      g.beginPath(); g.arc(128, 128, 30, 0, Math.PI * 2); g.fill();
      g.strokeStyle = '#102026'; g.lineWidth = 5; g.stroke();
      g.fillStyle = '#1b2e35';
      for (let i = 0; i < 5; i++) {
        const a = (i / 5) * Math.PI * 2;
        g.beginPath(); g.arc(128 + Math.cos(a) * 16, 128 + Math.sin(a) * 16, 4, 0, Math.PI * 2); g.fill();
      }
    }, 1, 1, false);

    // 11. Multi-chamber Taillight & Headlight Textures
    const taillightTex = makeCanvasTex(128, 64, (g, w, h) => {
      g.fillStyle = '#e02822'; g.fillRect(0, 0, w, h);
      g.fillStyle = '#ff6b57'; g.fillRect(8, 8, w - 16, 18); // glowing upper brake LED bar
      g.fillStyle = '#fff0d0'; g.fillRect(10, 36, 44, 18);   // reverse white lens
      g.fillStyle = '#f5a623'; g.fillRect(62, 36, 56, 18);   // amber turn signal chamber
      g.strokeStyle = '#102026'; g.lineWidth = 5; g.strokeRect(2, 2, w - 4, h - 4);
    }, 1, 1, false);

    const headlightTex = makeCanvasTex(128, 64, (g, w, h) => {
      g.fillStyle = '#fff7d6'; g.fillRect(0, 0, w, h);
      g.fillStyle = '#c8dde2'; g.fillRect(6, 6, 48, 36);
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(82, 28, 16, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#f5a623'; g.fillRect(w - 22, 6, 16, 36); // amber corner indicator
      g.fillStyle = '#ffffff'; g.fillRect(6, 48, w - 12, 10); // crisp LED DRL strip
      g.strokeStyle = '#102026'; g.lineWidth = 5; g.strokeRect(2, 2, w - 4, h - 4);
    }, 1, 1, false);

    // 12. T32 Cabin Dashboard Texture (AC vents, screen bezel, matte teal vinyl grain)
    const dashTex = makeCanvasTex(512, 256, (g, w, h) => {
      g.fillStyle = PALETTE.cabinMid; g.fillRect(0, 0, w, h);
      g.fillStyle = PALETTE.cabinLight; g.fillRect(0, 80, w, 44);
      // Center infotainment screen & AC vents (matching T32/far.png!)
      g.fillStyle = '#15252b'; g.fillRect(190, 86, 132, 86);
      g.strokeStyle = '#102026'; g.lineWidth = 5; g.strokeRect(190, 86, 132, 86);
      g.fillStyle = 'rgba(130,196,204,0.16)';
      g.beginPath(); g.moveTo(196, 92); g.lineTo(246, 92); g.lineTo(196, 164); g.closePath(); g.fill();
      // AC vent louvers left, center, right
      for (const [vx, vy, vw] of [[24, 92, 74], [194, 42, 56], [262, 42, 56], [414, 92, 74]]) {
        g.fillStyle = '#15262c'; g.fillRect(vx, vy, vw, 32);
        g.strokeStyle = '#4f7a84'; g.lineWidth = 2;
        for (let ly = vy + 7; ly < vy + 28; ly += 7) {
          g.beginPath(); g.moveTo(vx + 4, ly); g.lineTo(vx + vw - 4, ly); g.stroke();
        }
      }
      // Subtle horizontal T32 seam lines
      g.strokeStyle = '#102026'; g.lineWidth = 4;
      g.beginPath(); g.moveTo(0, 80); g.lineTo(w, 80); g.stroke();
      g.beginPath(); g.moveTo(0, 124); g.lineTo(w, 124); g.stroke();
    }, 1, 1, false);

    // 13. Pink Taxi B patterned seat cover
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

    // 14. Distant Bangkok High-Rise Curtain-Wall Glass Tower Texture (TRUE F3 cool slate + warm/cyan office lights)
    function makeSkyscraperTex(baseHex, ribHex, seedNum) {
      return makeCanvasTex(512, 1024, (g, w, h) => {
        const rnd = seeded(seedNum);
        const bg = g.createLinearGradient(0, 0, 0, h);
        bg.addColorStop(0.0, ribHex);
        bg.addColorStop(0.65, baseHex);
        bg.addColorStop(1.0, '#162830');
        g.fillStyle = bg; g.fillRect(0, 0, w, h);
        // Floor spandrel bands & vertical mullions
        const rows = 22, cols = 8;
        const rw = w / cols, rh = h / rows;
        for (let r = 1; r < rows - 1; r++) {
          for (let c = 0; c < cols; c++) {
            const v = rnd();
            if (v > 0.68) {
              g.fillStyle = v > 0.86 ? '#ffd88a' : (v > 0.77 ? '#e6a552' : '#7ec7cf');
            } else {
              g.fillStyle = 'rgba(18, 34, 42, 0.72)';
            }
            g.fillRect(c * rw + 5, r * rh + 6, rw - 10, rh - 14);
          }
          // Floor slab divider
          g.fillStyle = ribHex; g.fillRect(0, r * rh, w, 5);
        }
        // Vertical crisp ink curtain-wall ribs
        g.strokeStyle = '#102026'; g.lineWidth = 3;
        for (let c = 0; c <= cols; c++) {
          g.beginPath(); g.moveTo(c * rw, 0); g.lineTo(c * rw, h); g.stroke();
        }
      }, 1, 1, false);
    }

    // 15. Iconic Thai BTS Pillar Lower Base Texture (Yellow-Black Hazard Chevrons + Stencil Code + Rain Splash)
    const btsBaseTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.fillStyle = '#2d4b55'; g.fillRect(0, 0, w, h);
      // Lower rain splash darkening
      const gr = g.createLinearGradient(0, h * 0.65, 0, h);
      gr.addColorStop(0, 'rgba(16,32,38,0)'); gr.addColorStop(1, 'rgba(16,32,38,0.55)');
      g.fillStyle = gr; g.fillRect(0, h * 0.65, w, h * 0.35);
      // Yellow-black diagonal safety chevron band (middle)
      g.save();
      g.beginPath(); g.rect(0, 96, w, 72); g.clip();
      g.fillStyle = '#e8be3a'; g.fillRect(0, 96, w, 72);
      g.fillStyle = '#14242b';
      for (let x = -80; x < w + 80; x += 48) {
        g.beginPath();
        g.moveTo(x, 168); g.lineTo(x + 24, 168);
        g.lineTo(x + 56, 96); g.lineTo(x + 32, 96);
        g.closePath(); g.fill();
      }
      g.restore();
      g.strokeStyle = '#102026'; g.lineWidth = 5;
      g.strokeRect(2, 96, w - 4, 72);
      // Subtle Bangkok BTS pillar stencil number above chevrons
      g.fillStyle = '#d4e6e8';
      g.font = 'bold 28px monospace';
      g.textAlign = 'center';
      g.fillText('E4-12', w / 2, 62);
    }, 1, 1, false);

    // 16. Striped Thai Shopfront Fabric Awning Texture (กันสาดผ้าใบ)
    const awningTex = makeCanvasTex(256, 128, (g, w, h) => {
      for (let x = 0; x < w; x += 32) {
        g.fillStyle = (x / 32) % 2 === 0 ? '#2b6770' : '#dce8e4';
        g.fillRect(x, 0, 32, h);
      }
      g.fillStyle = 'rgba(16,32,38,0.22)'; g.fillRect(0, h - 18, w, 18);
      g.strokeStyle = '#102026'; g.lineWidth = 4; g.strokeRect(2, 2, w - 4, h - 4);
    }, 2, 1);

    return {
      inkLine,
      road: f3('#ffffff', { map: roadTex, roughness: 0.22, metalness: 0.16, envMapIntensity: 1.30 }),
      sidewalk: f3('#ffffff', { map: walkTex, roughness: 0.62, metalness: 0.06, envMapIntensity: 0.48 }),
      curb: f3('#ffffff', { map: curbTex, roughness: 0.70, envMapIntensity: 0.30 }),
      zebra: f3('#dce8e6', { roughness: 0.52, envMapIntensity: 0.45 }),
      bts: f3('#ffffff', { map: btsTex, roughness: 0.85, envMapIntensity: 0.24 }),
      btsBase: f3('#ffffff', { map: btsBaseTex, roughness: 0.80, envMapIntensity: 0.26 }),
      btsDark: f3('#233f48', { roughness: 0.88, envMapIntensity: 0.20 }),
      skyTowerA: f3('#ffffff', { map: makeSkyscraperTex('#223c47', '#355864', 501), roughness: 0.55, metalness: 0.22, envMapIntensity: 0.55 }),
      skyTowerB: f3('#ffffff', { map: makeSkyscraperTex('#2a4550', '#3f6370', 502), roughness: 0.55, metalness: 0.20, envMapIntensity: 0.50 }),
      awning: f3('#ffffff', { map: awningTex, roughness: 0.86, envMapIntensity: 0.18 }),
      shophouseA: f3('#ffffff', { map: makeShophouseWallTex('#4c7276', '#37585e', 401), roughness: 0.88, envMapIntensity: 0.20 }),
      shophouseB: f3('#ffffff', { map: makeShophouseWallTex('#628388', '#48686f', 402), roughness: 0.88, envMapIntensity: 0.20 }),
      windowWarm: new THREE.MeshBasicMaterial({ map: winWarmTex }),
      shutter: f3('#ffffff', { map: shutterTex, roughness: 0.72, metalness: 0.18, envMapIntensity: 0.40 }),
      windowDark: f3('#1a2f38', { map: glassTintTex, roughness: 0.20, metalness: 0.30, envMapIntensity: 0.95 }),
      taxiYellow: f3('#ffffff', { map: makeCarPaintTex('#f4c834', '#ffdf6b', '#cf9f1a'), roughness: 0.30, metalness: 0.18, envMapIntensity: 0.98 }),
      taxiGreen: f3('#ffffff', { map: makeCarPaintTex('#1a844a', '#2ca361', '#115e34'), roughness: 0.30, metalness: 0.18, envMapIntensity: 0.98 }),
      taxiPink: f3('#ffffff', { map: makeCarPaintTex('#e45a8e', '#f582ad', '#b83c6b'), roughness: 0.32, metalness: 0.16, envMapIntensity: 0.92 }),
      carSlate: f3('#ffffff', { map: makeCarPaintTex('#4b6672', '#698996', '#314752'), roughness: 0.36, metalness: 0.22, envMapIntensity: 0.88 }),
      carSilver: f3('#ffffff', { map: makeCarPaintTex('#9fb5bc', '#c4d7dd', '#70878f'), roughness: 0.30, metalness: 0.35, envMapIntensity: 1.08 }),
      carDark: f3('#ffffff', { map: makeCarPaintTex('#2c3d46', '#445c68', '#1a272e'), roughness: 0.34, metalness: 0.26, envMapIntensity: 0.92 }),
      tire: f3('#1a2429', { roughness: 0.92, envMapIntensity: 0.12 }),
      alloyRim: f3('#ffffff', { map: alloyRimTex, roughness: 0.26, metalness: 0.72, envMapIntensity: 1.35 }),
      chrome: f3('#c5d7dc', { roughness: 0.20, metalness: 0.85, envMapIntensity: 1.45 }),
      cabinDark: f3(PALETTE.cabinDark, { roughness: 0.84, envMapIntensity: 0.25 }),
      cabinMid: f3(PALETTE.cabinMid, { roughness: 0.78, envMapIntensity: 0.30 }),
      cabinDash: f3('#ffffff', { map: dashTex, roughness: 0.76, envMapIntensity: 0.30 }),
      cabinLight: f3(PALETTE.cabinLight, { roughness: 0.72, envMapIntensity: 0.32 }),
      cabinRim: f3(PALETTE.cabinRim, { roughness: 0.70, envMapIntensity: 0.35 }),
      seatDark: f3('#253740', { roughness: 0.86, envMapIntensity: 0.20 }),
      seatPattern: f3('#ffffff', { map: seatPatternTex, roughness: 0.86, envMapIntensity: 0.20 }),
      marigold: f3(PALETTE.marigold, { roughness: 0.68, envMapIntensity: 0.25 }),
      jasmine: f3(PALETTE.jasmine, { roughness: 0.72, envMapIntensity: 0.25 }),
      glassCar: new THREE.MeshStandardMaterial({
        color: '#6ca0aa', roughness: 0.12, metalness: 0.20, transparent: true, opacity: 0.26, envMapIntensity: 1.4,
      }),
      windowTint: f3('#ffffff', { map: glassTintTex, roughness: 0.10, metalness: 0.42, envMapIntensity: 1.55 }),
      headlight: new THREE.MeshBasicMaterial({ map: headlightTex }),
      brakeRed: new THREE.MeshBasicMaterial({ map: taillightTex }),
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
   * Sukhumvit / Asok 3-lane wet road + red-white curbs + concrete blind-guide sidewalks + crosswalk + street lamps.
   */
  function buildSukhumvitRoad(parent, mats, { length = 60, crosswalkZ = -12 } = {}) {
    const g = new THREE.Group();
    const road = new THREE.Mesh(new THREE.PlaneGeometry(9.6, length), mats.road);
    road.rotation.x = -Math.PI / 2;
    road.position.set(0, 0, -4);
    road.receiveShadow = true;
    g.add(road);

    for (const side of [-1, 1]) {
      const sx = side * 6.5;
      const sw = new THREE.Mesh(new THREE.PlaneGeometry(3.4, length), mats.sidewalk);
      sw.rotation.x = -Math.PI / 2;
      sw.position.set(sx, 0.16, -4);
      sw.receiveShadow = true;
      g.add(sw);
      addF3Box(g, mats, mats.curb, side * 4.86, 0.08, -4, 0.24, 0.16, length, { castShadow: false });
    }

    // Zebra crosswalk stripes + stop line
    for (let cx = -3.8; cx <= 3.8; cx += 0.95) {
      addF3Box(g, mats, mats.zebra, cx, 0.012, crosswalkZ, 0.48, 0.015, 2.8, { outline: false, castShadow: false });
    }
    addF3Box(g, mats, mats.zebra, 0, 0.012, crosswalkZ + 2.2, 9.0, 0.015, 0.32, { outline: false, castShadow: false });

    // Bangkok roadside street lamps along the right sidewalk edge (casting warm dusk pools)
    for (const lz of [-20, -4, 12]) {
      addF3Box(g, mats, mats.btsDark, 5.15, 2.75, lz, 0.14, 5.5, 0.14, { castShadow: false });
      addF3Box(g, mats, mats.btsDark, 4.45, 5.45, lz, 1.50, 0.10, 0.10, { castShadow: false });
      addF3Box(g, mats, mats.whiteSign, 3.85, 5.38, lz, 0.42, 0.07, 0.18, { outline: true, castShadow: false });
    }

    parent.add(g);
    return g;
  }

  /**
   * Elevated Bangkok BTS Skytrain Viaduct, textured precast pillars with yellow-black hazard bases,
   * ribbed under-deck cable trays, and distant BTS Station canopy (matching T30/far.png!).
   */
  function buildBTSViaduct(parent, mats, { x = -1.6, zStart = -38, zEnd = 20, spacing = 13, stationZ = -30 } = {}) {
    const g = new THREE.Group();
    const len = zEnd - zStart;
    const zMid = (zStart + zEnd) / 2;
    // Main concrete guideway beam + under-beam cable tray + acoustic parapet strips
    addF3Box(g, mats, mats.bts, x, 6.75, zMid, 4.6, 1.32, len, { castShadow: false });
    addF3Box(g, mats, mats.btsDark, x, 6.00, zMid, 3.6, 0.26, len, { castShadow: false });
    addF3Box(g, mats, mats.bts, x - 2.24, 7.68, zMid, 0.24, 0.68, len, { castShadow: false });
    addF3Box(g, mats, mats.bts, x + 2.24, 7.68, zMid, 0.24, 0.68, len, { castShadow: false });
    // Iconic Bangkok BTS teal-green exterior trim stripe along parapet
    addF3Box(g, mats, mats.cabinLight, x + 2.38, 7.55, zMid, 0.04, 0.16, len, { outline: false, castShadow: false });
    addF3Box(g, mats, mats.cabinLight, x - 2.38, 7.55, zMid, 0.04, 0.16, len, { outline: false, castShadow: false });

    // Concrete piers with yellow-black reflective hazard chevron base + flared T-capital + rib braces
    for (let z = zStart + 4; z <= zEnd - 4; z += spacing) {
      addF3Box(g, mats, mats.btsBase, x, 0.85, z, 1.34, 1.70, 1.34);            // yellow-black hazard base!
      addF3Box(g, mats, mats.bts,     x, 3.65, z, 1.24, 3.92, 1.24);            // precast shaft
      addF3Box(g, mats, mats.bts,     x, 5.72, z, 3.40, 0.72, 1.38);            // flared pier cap
      addF3Box(g, mats, mats.btsDark, x, 5.32, z, 2.25, 0.28, 1.28);            // structural corbel collar
      addF3Box(g, mats, mats.btsDark, x, 0.14, z, 1.56, 0.28, 1.56);            // plinth bumper
    }

    // Distant Bangkok BTS Station arched canopy & warm glowing platform concourse (at stationZ!)
    const st = new THREE.Group();
    st.position.set(x, 0, stationZ);
    // Concourse box & glowing platform band
    addF3Box(st, mats, mats.bts, 0, 9.10, 0, 8.2, 2.3, 12.0, { castShadow: false });
    addF3Box(st, mats, mats.windowWarm, 0, 8.85, 6.04, 6.4, 1.35, 0.08, { outline: true, castShadow: false });
    // Arched metal station roof shell
    addF3Box(st, mats, mats.btsDark, 0, 10.65, 0, 9.2, 0.72, 13.0, { castShadow: false });
    addF3Box(st, mats, mats.cabinLight, 0, 11.15, 0, 6.8, 0.42, 12.6, { castShadow: false });
    // Skywalk entry bridge to sidewalk right
    addF3Box(st, mats, mats.bts, 5.0, 6.45, 2.2, 4.4, 1.25, 2.4, { castShadow: false });
    addF3Box(st, mats, mats.windowWarm, 5.0, 6.55, 3.42, 3.6, 0.55, 0.06, { outline: true, castShadow: false });
    g.add(st);

    parent.add(g);
    return g;
  }

  /**
   * Distant Bangkok Sukhumvit / Asok High-Rise Skyline (textured glass office towers, warm lit grids,
   * rooftop beacons & subtle haze depth — matches TRUE F3 clean-ink architectural style).
   */
  function buildBangkokSkyline(parent, mats) {
    const g = new THREE.Group();
    const towers = [
      // Far horizon backdrop along the avenue vanishing point (visible in S03, S05, S22, S38!)
      { x: -13.5, z: -48, w: 11.0, h: 36, d: 10.0, mat: mats.skyTowerA, beacon: true },
      { x:  -1.5, z: -56, w: 13.0, h: 48, d: 11.0, mat: mats.skyTowerB, beacon: true },
      { x:  11.5, z: -46, w: 10.5, h: 34, d: 10.0, mat: mats.skyTowerA, beacon: true },
      { x:  21.5, z: -38, w: 12.0, h: 42, d: 11.0, mat: mats.skyTowerB, beacon: true },
      // Mid-distant towers rising behind the left & right shophouse rows
      { x: -19.0, z: -24, w: 10.0, h: 28, d: 12.0, mat: mats.skyTowerB, beacon: false },
      { x: -20.0, z:  -6, w: 11.0, h: 32, d: 12.0, mat: mats.skyTowerA, beacon: true },
      { x:  19.0, z: -22, w: 10.0, h: 30, d: 12.0, mat: mats.skyTowerA, beacon: true },
      { x:  20.5, z:  -4, w: 11.0, h: 26, d: 12.0, mat: mats.skyTowerB, beacon: false },
    ];
    const beaconMat = new THREE.MeshBasicMaterial({ color: '#ff453a' });
    for (const t of towers) {
      addF3Box(g, mats, t.mat, t.x, t.h / 2, t.z, t.w, t.h, t.d, { castShadow: false, receiveShadow: false });
      // Rooftop mechanical penthouse crown
      addF3Box(g, mats, mats.btsDark, t.x, t.h + 1.4, t.z, t.w * 0.56, 2.8, t.d * 0.56, { castShadow: false });
      if (t.beacon) {
        addF3Box(g, mats, mats.btsDark, t.x, t.h + 4.4, t.z, 0.25, 3.2, 0.25, { outline: false, castShadow: false });
        addF3Box(g, mats, beaconMat, t.x, t.h + 6.1, t.z, 0.45, 0.45, 0.45, { outline: false, castShadow: false });
      }
    }
    parent.add(g);
    return g;
  }

  /**
   * Bangkok Shophouses with roll-up shutters, striped awnings, AC condenser boxes, balcony ledges,
   * mullioned warm windows & compliance-clean generic Thai street signs!
   */
  function buildShophouseRow(parent, mats, { side = 1, zStart = -30, count = 6 } = {}) {
    const g = new THREE.Group();
    const bx = side * 10.6;
    const faceX = side * 8.15;
    const shopSigns = [
      { text: 'ร้านยา', bg: '#2d7a72', fg: '#f4faf8' },
      { text: 'ก๋วยเตี๋ยว', bg: '#c85842', fg: '#fff5d8' },
      { text: 'ซักรีด', bg: '#3e6e8a', fg: '#eef8fa' },
      { text: 'อาหารตามสั่ง', bg: '#c98838', fg: '#16282e' },
    ];
    for (let i = 0; i < count; i++) {
      const z = zStart + i * 7.6;
      const h = 9.2 + (i % 2) * 2.2;
      const mat = i % 2 === 0 ? mats.shophouseA : mats.shophouseB;
      addF3Box(g, mats, mat, bx, h / 2, z, 4.8, h, 7.4, { castShadow: false });
      // Ground-floor awning canopy + angled striped fabric awning (กันสาดผ้าใบ)
      addF3Box(g, mats, mats.btsDark, faceX - side * 0.45, 3.18, z, 1.15, 0.20, 7.2, { castShadow: false });
      addF3Box(g, mats, mats.awning, faceX - side * 0.62, 2.86, z - 1.55, 1.05, 0.08, 2.85, { rz: side * 0.34, castShadow: false });
      // Mix of lit shopfront window & corrugated Thai metal roll-up shutter
      addF3Box(g, mats, mats.windowWarm, faceX, 1.55, z - 1.55, 0.10, 2.25, 2.55, { outline: true, castShadow: false });
      addF3Box(g, mats, i % 2 === 0 ? mats.shutter : mats.windowWarm, faceX, 1.55, z + 1.55, 0.10, 2.25, 2.55, { outline: true, castShadow: false });

      // Generic compliance-clean Thai shop signboard protruding above awning
      const sg = shopSigns[i % shopSigns.length];
      const sTex = makeCanvasTex(256, 80, (ctx, w, h2) => {
        ctx.fillStyle = sg.bg; ctx.fillRect(0, 0, w, h2);
        ctx.strokeStyle = '#102026'; ctx.lineWidth = 6; ctx.strokeRect(3, 3, w - 6, h2 - 6);
        ctx.fillStyle = sg.fg;
        ctx.font = 'bold 34px "Noto Sans Thai", system-ui, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(sg.text, w / 2, 52);
      }, 1, 1, false);
      addF3Box(g, mats, mats.btsDark, faceX - side * 0.65, 3.68, z - 1.2, 0.14, 0.56, 1.75, { castShadow: false });
      const sPlane = new THREE.Mesh(new THREE.PlaneGeometry(1.66, 0.48), new THREE.MeshBasicMaterial({ map: sTex }));
      sPlane.position.set(faceX - side * 0.73, 3.68, z - 1.2);
      sPlane.rotation.y = side > 0 ? -Math.PI / 2 : Math.PI / 2;
      g.add(sPlane);

      // Upper floor balconies, mullioned windows, and iconic Thai AC compressor boxes!
      for (const wy of [4.85, 7.45]) {
        addF3Box(g, mats, mats.btsDark, faceX - side * 0.22, wy - 0.58, z, 0.48, 0.48, 6.8, { castShadow: false });
        addF3Box(g, mats, mats.carSilver, faceX - side * 0.24, wy - 0.24, z + 2.55, 0.34, 0.48, 0.64, { castShadow: false });
        for (const wz of [-2.0, 0.0, 1.7]) {
          const lit = ((i + Math.round(wy) + Math.round(wz)) % 3) !== 0;
          addF3Box(g, mats, lit ? mats.windowWarm : mats.windowDark, faceX, wy, z + wz, 0.10, 1.38, 1.35, { outline: true, castShadow: false });
        }
      }
    }
    parent.add(g);
    return g;
  }

  /**
   * Thai Intersection Traffic Signal Gantry with toggleable Red / Green light + overhead Thai road direction sign!
   */
  function buildTrafficLight(parent, mats, { x = 4.6, z = -14.5 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    addF3Box(g, mats, mats.btsDark, 0, 2.9, 0, 0.22, 5.8, 0.22);
    addF3Box(g, mats, mats.btsDark, -3.2, 5.55, 0, 6.4, 0.20, 0.20);

    // Classic green Thai overhead road direction sign (generic fictional directional arrow — compliance-clean!)
    const rdTex = makeCanvasTex(384, 128, (ctx, w, h) => {
      ctx.fillStyle = '#1b6e4a'; ctx.fillRect(0, 0, w, h);
      ctx.strokeStyle = '#eef7f4'; ctx.lineWidth = 8; ctx.strokeRect(8, 8, w - 16, h - 16);
      ctx.fillStyle = '#eef7f4';
      ctx.font = 'bold 34px "Noto Sans Thai", system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('↑ สุขุมวิท • อโศก', w / 2, 58);
      ctx.font = 'bold 22px monospace';
      ctx.fillText('SUKHUMVIT RD.', w / 2, 98);
    }, 1, 1, false);
    addF3Box(g, mats, mats.btsDark, -3.1, 6.28, 0.08, 2.30, 0.78, 0.08, { castShadow: false });
    const rdFace = new THREE.Mesh(new THREE.PlaneGeometry(2.22, 0.72), new THREE.MeshBasicMaterial({ map: rdTex }));
    rdFace.position.set(-3.1, 6.28, 0.125);
    g.add(rdFace);

    const lights = [];
    for (const hx of [-1.8, -4.4]) {
      addF3Box(g, mats, mats.cabinDark, hx, 5.15, 0.16, 0.56, 1.35, 0.34);
      const red = addF3Box(g, mats, new THREE.MeshBasicMaterial({ color: PALETTE.brakeRed }), hx, 5.54, 0.35, 0.30, 0.30, 0.06, { outline: false, castShadow: false });
      const amber = addF3Box(g, mats, mats.signalOff, hx, 5.15, 0.35, 0.30, 0.30, 0.06, { outline: false, castShadow: false });
      const green = addF3Box(g, mats, mats.signalOff, hx, 4.76, 0.35, 0.30, 0.30, 0.06, { outline: false, castShadow: false });
      lights.push({ red, amber, green });
    }
    const redMat = new THREE.MeshBasicMaterial({ color: PALETTE.brakeRed });
    const glow = new THREE.PointLight(0xff3b30, 3.0, 12, 1.5);
    glow.position.set(-3.1, 5.2, 0.9);
    g.add(glow);

    function setState(state = 'red') {
      const isGreen = state === 'green';
      for (const l of lights) {
        l.red.material = isGreen ? mats.signalOff : redMat;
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
    addF3Box(g, mats, mats.jasmine, 0, -0.025, 0, 0.012, 0.05, 0.012, { outline: false, castShadow: false });
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.042, 0.014, 8, 16), mats.jasmine);
    ring.position.set(0, -0.088, 0);
    g.add(ring);
    const m1 = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 8), mats.marigold);
    m1.position.set(-0.022, -0.128, 0); g.add(m1);
    const m2 = new THREE.Mesh(new THREE.SphereGeometry(0.018, 8, 8), mats.marigold);
    m2.position.set( 0.022, -0.128, 0); g.add(m2);
    const tail = new THREE.Mesh(new THREE.SphereGeometry(0.020, 8, 8), mats.marigold);
    tail.position.set(0, -0.165, 0); g.add(tail);
    addF3Box(g, mats, new THREE.MeshBasicMaterial({ color: '#d63838' }), 0, -0.195, 0, 0.014, 0.022, 0.014, { outline: false, castShadow: false });
    parent.add(g);
    return g;
  }

  function addExtrudedProfile(parent, mats, material, shape, { depth, bevel = 0.055, x = 0, y = 0, z = 0, outline = true, threshold = 32 } = {}) {
    const geo = new THREE.ExtrudeGeometry(shape, {
      depth,
      bevelEnabled: bevel > 0,
      bevelThickness: bevel,
      bevelSize: bevel * 0.85,
      bevelSegments: 3,
      curveSegments: 14,
    });
    geo.translate(0, 0, -depth / 2);
    geo.rotateY(-Math.PI / 2);
    const mesh = new THREE.Mesh(geo, material);
    mesh.position.set(x, y, z);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    if (outline) {
      mesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, threshold), mats.inkLine));
    }
    parent.add(mesh);
    return mesh;
  }

  function addRoundWheel(parent, mats, wx, wz, radius = 0.32, width = 0.22) {
    const g = new THREE.Group();
    g.position.set(wx, radius, wz);
    const tireGeo = new THREE.CylinderGeometry(radius, radius, width, 20);
    tireGeo.rotateZ(Math.PI / 2);
    const tire = new THREE.Mesh(tireGeo, mats.tire);
    tire.castShadow = true;
    tire.add(new THREE.LineSegments(new THREE.EdgesGeometry(tireGeo, 35), mats.inkLine));
    g.add(tire);
    // Detailed 5-spoke alloy wheel face!
    const sign = Math.sign(wx) || 1;
    const rimFace = new THREE.Mesh(new THREE.CircleGeometry(radius * 0.68, 20), mats.alloyRim);
    rimFace.position.x = sign * (width / 2 + 0.008);
    rimFace.rotation.y = sign > 0 ? Math.PI / 2 : -Math.PI / 2;
    g.add(rimFace);
    parent.add(g);
    return g;
  }

  function createSedanLowerShape() {
    const s = new THREE.Shape();
    s.moveTo(-2.22, 0.26);
    s.quadraticCurveTo(-2.30, 0.44, -2.24, 0.66);
    s.quadraticCurveTo(-1.90, 0.78, -1.10, 0.84);
    s.lineTo(1.55, 0.86);
    s.quadraticCurveTo(2.08, 0.85, 2.22, 0.76);
    s.quadraticCurveTo(2.30, 0.52, 2.20, 0.28);
    s.lineTo(1.74, 0.24);
    s.quadraticCurveTo(1.40, 0.72, 1.04, 0.24);
    s.lineTo(-1.02, 0.24);
    s.quadraticCurveTo(-1.38, 0.72, -1.74, 0.24);
    s.closePath();
    return s;
  }

  function createSedanUpperHoodAndRoofShape() {
    const s = new THREE.Shape();
    s.moveTo(-2.20, 0.66);
    s.quadraticCurveTo(-1.68, 0.85, -1.04, 0.90);
    s.quadraticCurveTo(-0.62, 1.24, -0.26, 1.43);
    s.quadraticCurveTo(0.24, 1.48, 0.78, 1.42);
    s.quadraticCurveTo(1.24, 1.24, 1.62, 0.96);
    s.quadraticCurveTo(2.02, 0.94, 2.20, 0.80);
    s.lineTo(2.20, 0.74);
    s.lineTo(-2.20, 0.62);
    s.closePath();
    return s;
  }

  function createSideGlassShape() {
    const s = new THREE.Shape();
    s.moveTo(-0.88, 0.94);
    s.quadraticCurveTo(-0.54, 1.23, -0.22, 1.37);
    s.quadraticCurveTo(0.26, 1.41, 0.72, 1.36);
    s.quadraticCurveTo(1.06, 1.22, 1.32, 0.98);
    s.lineTo(-0.88, 0.94);
    s.closePath();
    return s;
  }

  /**
   * Add crisp TRUE F3 door seams, chrome door handles & rub-strip accents on both sides of any sedan!
   */
  function addSedanSideDetails(g, mats) {
    for (const sx of [-0.87, 0.87]) {
      // Front & rear door seam vertical ink strips + chrome door handles
      addF3Box(g, mats, mats.cabinDark, sx, 0.62, -0.78, 0.012, 0.50, 0.018, { outline: false, castShadow: false });
      addF3Box(g, mats, mats.cabinDark, sx, 0.62,  0.14, 0.012, 0.52, 0.018, { outline: false, castShadow: false });
      addF3Box(g, mats, mats.cabinDark, sx, 0.64,  1.00, 0.012, 0.44, 0.018, { outline: false, castShadow: false });
      // Sleek horizontal side body trim molding
      addF3Box(g, mats, mats.cabinDark, sx, 0.44,  0.08, 0.016, 0.035, 1.84, { outline: false, castShadow: false });
      // Chrome door handles (front & rear doors)
      addF3Box(g, mats, mats.chrome, sx + Math.sign(sx) * 0.012, 0.78, -0.05, 0.025, 0.035, 0.14, { outline: true, castShadow: false });
      addF3Box(g, mats, mats.chrome, sx + Math.sign(sx) * 0.012, 0.79,  0.80, 0.025, 0.035, 0.14, { outline: true, castShadow: false });
    }
  }

  /**
   * Compliance-clean TRUE F3 3D Thai Taxi (Sleek curved Altis-style sedan + full surface details).
   */
  function buildThaiTaxi(parent, mats, { x = 0, z = 0, rotY = 0, variant = 'green_yellow' } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;

    const isPink = variant === 'pink';
    const lowerMat = isPink ? mats.taxiPink : mats.taxiGreen;
    const upperMat = isPink ? mats.taxiPink : mats.taxiYellow;

    addExtrudedProfile(g, mats, lowerMat, createSedanLowerShape(), { depth: 1.62, bevel: 0.06, threshold: 34 });
    addExtrudedProfile(g, mats, upperMat, createSedanUpperHoodAndRoofShape(), { depth: 1.42, bevel: 0.065, threshold: 32 });
    addSedanSideDetails(g, mats);

    for (const wz of [-1.38, 1.38]) {
      addF3Box(g, mats, mats.cabinDark, 0, 0.36, wz, 1.56, 0.42, 0.74, { outline: false, castShadow: false });
    }

    const glassShape = createSideGlassShape();
    addExtrudedProfile(g, mats, mats.windowTint, glassShape, { depth: 1.56, bevel: 0.008, outline: true, threshold: 25 });
    for (const sx of [-0.79, 0.79]) {
      addF3Box(g, mats, mats.cabinDark, sx, 1.15, 0.14, 0.03, 0.44, 0.10, { outline: false, castShadow: false });
      addF3Box(g, mats, upperMat, sx + Math.sign(sx) * 0.11, 0.96, -0.78, 0.16, 0.09, 0.12, { ry: Math.sign(sx) * -0.25 });
    }

    addF3Box(g, mats, mats.windowTint, 0, 1.24, -0.68, 1.32, 0.78, 0.03, { rx:  0.97, outline: true, castShadow: false });
    addF3Box(g, mats, mats.windowTint, 0, 1.24,  1.26, 1.30, 0.78, 0.03, { rx: -1.06, outline: true, castShadow: false });

    // Aerodynamic TAXI-METER roof dome
    const domeShape = new THREE.Shape();
    domeShape.moveTo(-0.15, 0);
    domeShape.quadraticCurveTo(-0.12, 0.17, -0.05, 0.18);
    domeShape.lineTo(0.05, 0.18);
    domeShape.quadraticCurveTo(0.12, 0.17, 0.15, 0);
    domeShape.closePath();
    addExtrudedProfile(g, mats, upperMat, domeShape, { depth: 0.62, bevel: 0.02, y: 1.46, z: -0.10, threshold: 35 });
    const signTex = makeCanvasTex(256, 80, (ctx, w, h) => {
      ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, w, h);
      ctx.strokeStyle = '#102026'; ctx.lineWidth = 6; ctx.strokeRect(3, 3, w - 6, h - 6);
      ctx.fillStyle = '#d62828';
      ctx.font = 'bold 34px system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('TAXI-METER', w / 2, 52);
    }, 1, 1, false);
    const signMat = new THREE.MeshBasicMaterial({ map: signTex });
    const signF = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.135), signMat);
    signF.position.set(0, 1.55, -0.265); signF.rotation.y = Math.PI; signF.rotation.x = -0.20; g.add(signF);
    const signB = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.135), signMat);
    signB.position.set(0, 1.55,  0.065); signB.rotation.x = 0.20; g.add(signB);

    // Front grille, blank oval emblem, multi-chamber headlights, rear taillights, chrome strip & blank yellow plates
    addF3Box(g, mats, mats.cabinDark, 0, 0.62, -2.28, 0.92, 0.16, 0.05, { outline: true });
    addF3Box(g, mats, mats.chrome,    0, 0.65, -2.30, 0.90, 0.035, 0.03, { outline: false });
    const embGeo = new THREE.CylinderGeometry(0.065, 0.065, 0.03, 14);
    embGeo.rotateX(Math.PI / 2);
    const emb = new THREE.Mesh(embGeo, mats.cabinMid);
    emb.position.set(0, 0.64, -2.30);
    g.add(emb);
    addF3Box(g, mats, mats.headlight, -0.62, 0.66, -2.24, 0.36, 0.12, 0.12, { ry:  0.24, outline: true });
    addF3Box(g, mats, mats.headlight,  0.62, 0.66, -2.24, 0.36, 0.12, 0.12, { ry: -0.24, outline: true });
    addF3Box(g, mats, mats.cabinDark,  0,    0.34, -2.29, 1.18, 0.14, 0.04, { outline: false });
    addF3Box(g, mats, mats.plateYellow, 0, 0.44, -2.31, 0.34, 0.13, 0.02);

    const blL = addF3Box(g, mats, mats.brakeRed, -0.62, 0.76, 2.24, 0.42, 0.14, 0.10, { ry: -0.22, outline: true });
    const blR = addF3Box(g, mats, mats.brakeRed,  0.62, 0.76, 2.24, 0.42, 0.14, 0.10, { ry:  0.22, outline: true });
    addF3Box(g, mats, mats.chrome, 0, 0.78, 2.26, 0.64, 0.03, 0.02, { outline: false });
    addF3Box(g, mats, mats.plateYellow, 0, 0.56, 2.28, 0.34, 0.13, 0.02);

    // Interior seats & garland
    const seatMat = isPink ? mats.seatPattern : mats.seatDark;
    addF3Box(g, mats, seatMat, -0.36, 0.72, -0.05, 0.48, 0.50, 0.44, { outline: false });
    addF3Box(g, mats, seatMat,  0.36, 0.72, -0.05, 0.48, 0.50, 0.44, { outline: false });
    addF3Box(g, mats, seatMat,  0,    0.72,  0.76, 1.32, 0.54, 0.48, { outline: false });
    if (!isPink) buildMarigoldGarland(g, mats, 0, 1.34, -0.60);

    // Openable contoured doors with handle & interior panel trim
    function makeDoor(sideX, hingeZ, len) {
      const piv = new THREE.Group();
      piv.position.set(sideX, 0, hingeZ);
      const cz = len / 2;
      addF3Box(piv, mats, lowerMat, 0, 0.56, cz, 0.06, 0.48, len);
      addF3Box(piv, mats, upperMat, 0, 0.85, cz, 0.06, 0.10, len);
      addF3Box(piv, mats, mats.chrome, Math.sign(sideX) * 0.04, 0.78, cz + 0.24, 0.02, 0.03, 0.14, { outline: true, castShadow: false });
      const win = addF3Box(piv, mats, mats.windowTint, 0, 1.12, cz, 0.025, 0.40, len - 0.12, { outline: true, castShadow: false });
      piv.visible = false;
      g.add(piv);
      return { pivot: piv, window: win };
    }
    const doors = {
      fl: makeDoor(-0.84, -0.82, 0.94),
      fr: makeDoor( 0.84, -0.82, 0.94),
      rl: makeDoor(-0.84,  0.14, 0.90),
      rr: makeDoor( 0.84,  0.14, 0.90),
    };

    addRoundWheel(g, mats, -0.80, -1.38);
    addRoundWheel(g, mats,  0.80, -1.38);
    addRoundWheel(g, mats, -0.80,  1.40);
    addRoundWheel(g, mats,  0.80,  1.40);

    parent.add(g);
    return {
      group: g,
      doors,
      setDoorOpen(key, rad) {
        if (!doors[key]) return;
        const sign = key.endsWith('l') ? -1 : 1;
        doors[key].pivot.visible = Math.abs(rad) > 0.02;
        doors[key].pivot.rotation.y = sign * rad;
      },
      setWindowLevel(key, level = 1) {
        if (!doors[key]) return;
        const h = Math.max(0.02, 0.40 * level);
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
   * Detailed TRUE F3 Right-Hand-Drive Taxi Cabin Interior (T32/far.png textured dash, vents, screen, garland, mirror).
   */
  function buildTaxiCabinInterior(parent, mats, { x = 0, z = 0, variant = 'green_yellow' } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    const isPink = variant === 'pink';

    addF3Box(g, mats, mats.cabinDark, 0, 1.50, 0.05, 1.64, 0.08, 2.25, { castShadow: false });
    addF3Box(g, mats, mats.cabinDark, 0, 0.24, 0.05, 1.64, 0.08, 2.25, { castShadow: false });
    for (const sx of [-0.79, 0.79]) {
      addF3Box(g, mats, mats.cabinDark, sx, 0.56, 0.05, 0.08, 0.64, 2.20, { castShadow: false });
      addF3Box(g, mats, mats.cabinLight, sx - Math.sign(sx) * 0.05, 0.84, 0.05, 0.04, 0.08, 2.10, { castShadow: false });
      addF3Box(g, mats, mats.cabinMid, sx, 1.18, -0.84, 0.10, 0.66, 0.12, { rx: 0.34, castShadow: false });
      addF3Box(g, mats, mats.cabinRim, sx - Math.sign(sx) * 0.045, 1.18, -0.82, 0.02, 0.64, 0.03, { rx: 0.34, outline: false, castShadow: false });
    }

    // Textured T32 Dashboard (AC vents, screen bezel, warm sunset rim!)
    addF3Box(g, mats, mats.cabinDash, 0, 0.68, -0.82, 1.58, 0.44, 0.46, { castShadow: false });
    addF3Box(g, mats, mats.cabinMid,  0, 0.91, -0.84, 1.56, 0.08, 0.44, { castShadow: false });
    addF3Box(g, mats, mats.cabinRim,  0, 0.955, -1.02, 1.54, 0.02, 0.04, { outline: false, castShadow: false });

    addF3Box(g, mats, mats.cabinDark, 0, 0.48, -0.35, 0.28, 0.44, 0.85, { castShadow: false });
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
    }, 1, 1, false);
    addF3Box(g, mats, mats.cabinDark, 0, 0.86, -0.66, 0.26, 0.11, 0.10, { castShadow: false });
    const meterFace = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.08), new THREE.MeshBasicMaterial({ map: meterTex }));
    meterFace.position.set(0, 0.86, -0.608);
    g.add(meterFace);

    if (!isPink) {
      const cardTex = makeCanvasTex(256, 96, (ctx, w, h) => {
        ctx.fillStyle = '#fff5d8'; ctx.fillRect(0, 0, w, h);
        ctx.strokeStyle = '#102026'; ctx.lineWidth = 8; ctx.strokeRect(4, 4, w - 8, h - 8);
        ctx.fillStyle = '#c82828';
        ctx.font = 'bold 40px "Noto Sans Thai", system-ui, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('ส่งรถ 18:00', w / 2, 62);
      }, 1, 1, false);
      const card = new THREE.Mesh(new THREE.PlaneGeometry(0.28, 0.105), new THREE.MeshBasicMaterial({ map: cardTex }));
      card.position.set(-0.34, 0.99, -0.90);
      card.rotation.y = 0.12;
      g.add(card);
    }

    // Steering wheel with center horn hub & spokes
    const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.175, 0.024, 10, 22), mats.cabinDark);
    wheel.position.set(0.42, 0.92, -0.52);
    wheel.rotation.x = -0.28;
    g.add(wheel);
    addF3Box(g, mats, mats.cabinMid, 0.42, 0.92, -0.52, 0.12, 0.10, 0.04, { rx: -0.28, castShadow: false });

    // Dynamic Rearview Mirror with rain-streaked back glass & glowing bokeh
    const mirCv = document.createElement('canvas');
    mirCv.width = 256; mirCv.height = 96;
    const mctx = mirCv.getContext('2d');
    const mirTex = new THREE.CanvasTexture(mirCv);
    if ('colorSpace' in mirTex && THREE.SRGBColorSpace) mirTex.colorSpace = THREE.SRGBColorSpace;

    function setMirrorMode(mode = 'shadow') {
      mctx.fillStyle = '#192d36'; mctx.fillRect(0, 0, 256, 96);
      // Rainy rear window reflection + warm amber streetlight bokeh behind car
      const gr = mctx.createLinearGradient(0, 10, 0, 62);
      gr.addColorStop(0, '#446a75'); gr.addColorStop(1, '#223c45');
      mctx.fillStyle = gr; mctx.fillRect(14, 12, 228, 46);
      mctx.fillStyle = 'rgba(242, 168, 75, 0.45)';
      mctx.beginPath(); mctx.arc(46, 30, 8, 0, Math.PI * 2); mctx.fill();
      mctx.beginPath(); mctx.arc(212, 34, 7, 0, Math.PI * 2); mctx.fill();
      if (mode === 'shadow' || mode === 'white_eyes') {
        mctx.fillStyle = '#121720';
        mctx.beginPath(); mctx.ellipse(134, 64, 48, 38, 0, 0, Math.PI * 2); mctx.fill();
        mctx.beginPath(); mctx.arc(134, 34, 22, 0, Math.PI * 2); mctx.fill();
        // Subtle blue-teal rim light on G02's hair/shoulders
        mctx.strokeStyle = 'rgba(130, 200, 210, 0.35)'; mctx.lineWidth = 2;
        mctx.beginPath(); mctx.arc(134, 34, 22, -Math.PI * 0.85, -Math.PI * 0.15); mctx.stroke();
        if (mode === 'white_eyes') {
          mctx.fillStyle = '#f2f7c8';
          mctx.beginPath(); mctx.ellipse(126, 34, 4.5, 2.8, 0, 0, Math.PI * 2); mctx.fill();
          mctx.beginPath(); mctx.ellipse(142, 34, 4.5, 2.8, 0, 0, Math.PI * 2); mctx.fill();
        }
      }
      mctx.strokeStyle = 'rgba(200,235,240,0.32)'; mctx.lineWidth = 4;
      mctx.beginPath(); mctx.moveTo(20, 88); mctx.lineTo(54, 10); mctx.stroke();
      mirTex.needsUpdate = true;
    }
    setMirrorMode('shadow');

    addF3Box(g, mats, mats.cabinDark, 0, 1.36, -0.78, 0.30, 0.10, 0.04, { castShadow: false });
    const mirFace = new THREE.Mesh(new THREE.PlaneGeometry(0.27, 0.082), new THREE.MeshBasicMaterial({ map: mirTex }));
    mirFace.position.set(0, 1.36, -0.756);
    g.add(mirFace);

    let garland = null;
    if (!isPink) garland = buildMarigoldGarland(g, mats, 0, 1.31, -0.74);

    const seatMat = isPink ? mats.seatPattern : mats.seatDark;
    addF3Box(g, mats, seatMat, -0.40, 0.66, -0.02, 0.54, 0.62, 0.14);
    addF3Box(g, mats, seatMat, -0.40, 1.08, -0.02, 0.24, 0.20, 0.11);
    addF3Box(g, mats, seatMat,  0.40, 0.66, -0.02, 0.54, 0.62, 0.14);
    addF3Box(g, mats, seatMat,  0.40, 1.08, -0.02, 0.24, 0.20, 0.11);
    addF3Box(g, mats, seatMat,  0,    0.58,  0.86, 1.48, 0.58, 0.54);

    const bandagedHand = new THREE.Group();
    bandagedHand.position.set(0.22, 0.99, 0.03);
    addF3Box(bandagedHand, mats, mats.whiteSign, 0, 0, 0, 0.12, 0.07, 0.12);
    addF3Box(bandagedHand, mats, mats.cabinRim, 0, 0.005, -0.055, 0.09, 0.04, 0.05, { outline: true });
    bandagedHand.visible = false;
    g.add(bandagedHand);

    parent.add(g);
    return { group: g, garland, bandagedHand, setMirrorMode };
  }

  /**
   * Sculpted modern background traffic sedan with full surface details, panel seams & 5-spoke alloy rims.
   */
  function buildTrafficCar(parent, mats, { x = 0, z = 0, rotY = 0, color = 'slate', brakeOn = true, doorOpen = false } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;
    const bodyMat = color === 'silver' ? mats.carSilver : color === 'dark' ? mats.carDark : mats.carSlate;

    addExtrudedProfile(g, mats, bodyMat, createSedanLowerShape(), { depth: 1.60, bevel: 0.055, threshold: 34 });
    addExtrudedProfile(g, mats, bodyMat, createSedanUpperHoodAndRoofShape(), { depth: 1.40, bevel: 0.06, threshold: 32 });
    addSedanSideDetails(g, mats);
    addExtrudedProfile(g, mats, mats.windowTint, createSideGlassShape(), { depth: 1.54, bevel: 0.008, outline: true, threshold: 25 });
    for (const sx of [-0.78, 0.78]) {
      addF3Box(g, mats, mats.cabinDark, sx, 1.15, 0.14, 0.03, 0.44, 0.10, { outline: false, castShadow: false });
      addF3Box(g, mats, bodyMat, sx + Math.sign(sx) * 0.10, 0.96, -0.78, 0.15, 0.08, 0.11, { ry: Math.sign(sx) * -0.25 });
    }
    addF3Box(g, mats, mats.windowTint, 0, 1.24, -0.68, 1.30, 0.78, 0.03, { rx:  0.97, outline: true, castShadow: false });
    addF3Box(g, mats, mats.windowTint, 0, 1.24,  1.26, 1.28, 0.78, 0.03, { rx: -1.06, outline: true, castShadow: false });

    addRoundWheel(g, mats, -0.79, -1.38, 0.31, 0.21);
    addRoundWheel(g, mats,  0.79, -1.38, 0.31, 0.21);
    addRoundWheel(g, mats, -0.79,  1.40, 0.31, 0.21);
    addRoundWheel(g, mats,  0.79,  1.40, 0.31, 0.21);

    const blMat = brakeOn ? mats.brakeRed : mats.brakeDim;
    addF3Box(g, mats, blMat, -0.62, 0.76, 2.24, 0.40, 0.14, 0.08, { ry: -0.22, outline: true });
    addF3Box(g, mats, blMat,  0.62, 0.76, 2.24, 0.40, 0.14, 0.08, { ry:  0.22, outline: true });
    addF3Box(g, mats, mats.chrome, 0, 0.78, 2.26, 0.60, 0.025, 0.02, { outline: false });
    addF3Box(g, mats, mats.whiteSign, 0, 0.56, 2.27, 0.32, 0.12, 0.02); // blank white private plate
    addF3Box(g, mats, mats.headlight, -0.62, 0.66, -2.24, 0.36, 0.12, 0.10, { ry:  0.24, outline: true });
    addF3Box(g, mats, mats.headlight,  0.62, 0.66, -2.24, 0.36, 0.12, 0.10, { ry: -0.24, outline: true });
    if (doorOpen) {
      addF3Box(g, mats, bodyMat, 1.18, 0.72, -0.35, 0.07, 0.58, 0.90, { ry: 0.72 });
    }
    parent.add(g);
    return g;
  }

  /**
   * Auto-calibrated Rig F Standee (matches wit-f3-3d-set SKILL.md including calibrate() + placeSeated()).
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
    }, 1, 1, false);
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
    buildBangkokSkyline,
    buildShophouseRow,
    buildTrafficLight,
    buildMarigoldGarland,
    buildThaiTaxi,
    buildTaxiCabinInterior,
    buildTrafficCar,
    createRigFStandee,
  };
})();
