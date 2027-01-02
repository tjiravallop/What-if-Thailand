/**
 * What If Thailand · TRUE F3 3D Thai Residential House & Phone-Insert Kit (f3_thai_house_kit.js)
 *
 * Reusable Bangkok/suburban Thai family home living-room 3D kit matched to T28/T29 TRUE F3 palette:
 * - Upper warm Thai cream-taupe plaster (#a38f74), lower vintage sage-mint wainscot (#5e9185),
 *   teak wood chair-rail & baseboard (#5b3620), warm terracotta square floor tiles (#966045)
 * - Animatable hollow Thai wooden louvered shutter windows (0..1) + hollow front door & sliding screen (0..1)
 * - Iconic T28/T29 amber enamel pendant lamp + volumetric warm cone + muted evening breaking-news TV glow
 * - Authentic Thai living room props: teak sofa set (seat-locked placeSeated()!), teak coffee table
 *   (herbal inhaler/ยาดม, remote, glass of water), teak TV console, Thai standing electric fan, wall clock,
 *   wall calendar, split A/C unit
 * - Hero 3D smartphones (S11 OTS, S12 Family Chat Voice Insert, S13 Match-Cut Commuter Van Group Chat)
 *   plus 3D Commuter Van interior backdrop for S13!
 * - Auto-calibrated Rig F standee helper with placeSeated() & 2-bone arm IK (zero motion.js edits).
 */
(function (global) {
  'use strict';

  const PALETTE = {
    ink:        '#1f1916',
    wallUpper:  '#a59074',
    wallLower:  '#5f9286',
    ceiling:    '#23353b',
    teakDark:   '#4a2b19',
    teakMid:    '#6c4026',
    teakWarm:   '#825030',
    tileTerra:  '#9a6144',
    tileDusk:   '#688f96',
    lampOrange: '#e38c28',
    sofaFabric: '#c6a478',
    pillowRed:  '#9c463c',
    fanBlue:    '#5ea2b4',
    acWhite:    '#dce6e2',
    duskSky:    '#182d38',
    tvGlow:     '#68b8d4',
    phoneRose:  '#8f4852',
    phoneDark:  '#1d2830',
  };

  function makeCanvasTex(w, h, drawFn, rx = 1, ry = 1, repeat = true) {
    const cv = document.createElement('canvas');
    cv.width = w; cv.height = h;
    drawFn(cv.getContext('2d'), w, h);
    const tex = new THREE.CanvasTexture(cv);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    if (repeat) {
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      tex.repeat.set(rx, ry);
    }
    return tex;
  }

  function createHouseWorld(canvas, { width = 540, height = 960, fov = 46 } = {}) {
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    renderer.setSize(width, height, false);
    renderer.setPixelRatio(1);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.04;
    if ('outputColorSpace' in renderer && THREE.SRGBColorSpace) {
      renderer.outputColorSpace = THREE.SRGBColorSpace;
    }

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#13242c');
    scene.fog = new THREE.FogExp2('#152832', 0.018);

    // Selective Procedural PMREM IBL matching T28 warm amber lamp + T29 cool dusk window balance
    const pmrem = new THREE.PMREMGenerator(renderer);
    const envCv = document.createElement('canvas');
    envCv.width = 512; envCv.height = 256;
    const eg = envCv.getContext('2d');
    const gr = eg.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0.0, '#2a3d46');
    gr.addColorStop(0.42, '#6d5c48');
    gr.addColorStop(0.65, '#465d5c');
    gr.addColorStop(1.0, '#261d18');
    eg.fillStyle = gr; eg.fillRect(0, 0, 512, 256);
    // Warm amber pendant lamp hotspot + cool twilight window panel
    eg.fillStyle = '#ffbe66'; eg.beginPath(); eg.arc(256, 56, 44, 0, Math.PI * 2); eg.fill();
    eg.fillStyle = '#7bb8cc'; eg.fillRect(380, 72, 92, 84);
    const envTex = new THREE.CanvasTexture(envCv);
    envTex.mapping = THREE.EquirectangularReflectionMapping;
    if ('colorSpace' in envTex && THREE.SRGBColorSpace) envTex.colorSpace = THREE.SRGBColorSpace;
    scene.environment = pmrem.fromEquirectangular(envTex).texture;
    pmrem.dispose();

    const camera = new THREE.PerspectiveCamera(fov, width / height, 0.05, 80);

    // Warm Thai home key lighting + cool 18:10 rainy window rim + soft muted TV bounce
    const hemi = new THREE.HemisphereLight('#f2d6b0', '#2b3d42', 0.68);
    scene.add(hemi);

    const lampKey = new THREE.SpotLight('#ffbe6a', 3.4, 14, Math.PI * 0.42, 0.55, 1.3);
    lampKey.position.set(0.0, 2.52, -0.35);
    lampKey.target.position.set(0.0, 0.0, -0.35);
    lampKey.castShadow = true;
    lampKey.shadow.mapSize.set(2048, 2048);
    lampKey.shadow.bias = -0.0005;
    scene.add(lampKey);
    scene.add(lampKey.target);

    const duskFill = new THREE.DirectionalLight('#6eb0c8', 0.72);
    duskFill.position.set(5.5, 2.4, -1.2);
    scene.add(duskFill);

    const tvBounce = new THREE.PointLight('#64b4d2', 1.35, 6.5, 1.6);
    tvBounce.position.set(-0.25, 1.25, -2.05);
    scene.add(tvBounce);

    function setMood(mode = 'evening_1810') {
      if (mode === 'van_night') {
        scene.background.set('#0e1c24');
        hemi.intensity = 0.42;
        lampKey.intensity = 0.0;
        duskFill.intensity = 0.85;
        tvBounce.intensity = 0.0;
      } else {
        scene.background.set('#13242c');
        hemi.intensity = 0.72;
        lampKey.intensity = 3.6;
        duskFill.intensity = 0.76;
        tvBounce.intensity = 1.45;
      }
    }

    return { renderer, scene, camera, setMood, lights: { hemi, lampKey, duskFill, tvBounce } };
  }

  function createHouseMaterials() {
    const inkLine = new THREE.LineBasicMaterial({ color: PALETTE.ink });
    const f3 = (color, opts = {}) => new THREE.MeshStandardMaterial({
      color,
      roughness: opts.roughness ?? 0.84,
      metalness: opts.metalness ?? 0.04,
      envMapIntensity: opts.envMapIntensity ?? 0.28,
      ...opts,
    });

    // Subtle painterly plaster wall texture (upper cream-taupe & lower sage-mint)
    function makePlasterTex(hex, shadeHex, seed) {
      return makeCanvasTex(256, 256, (g, w, h) => {
        g.fillStyle = hex; g.fillRect(0, 0, w, h);
        let s = seed;
        const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
        for (let i = 0; i < 42; i++) {
          g.fillStyle = i % 2 === 0 ? 'rgba(255,250,238,0.045)' : shadeHex;
          g.fillRect(rnd() * w, rnd() * h, 24 + rnd() * 64, 16 + rnd() * 48);
        }
        const gr = g.createLinearGradient(0, 0, 0, h);
        gr.addColorStop(0, 'rgba(31,25,22,0.12)');
        gr.addColorStop(0.5, 'rgba(255,255,255,0)');
        gr.addColorStop(1, 'rgba(31,25,22,0.16)');
        g.fillStyle = gr; g.fillRect(0, 0, w, h);
      }, 2, 1);
    }

    // Iconic T28 Thai Terracotta Ceramic Floor Tiles with warm variation & crisp F3 ink grout
    const floorTex = makeCanvasTex(512, 512, (g, w, h) => {
      const n = 4, sz = w / n;
      const tones = ['#9d6447', '#925c40', '#a66b4c', '#8b553b'];
      for (let iy = 0; iy < n; iy++) {
        for (let ix = 0; ix < n; ix++) {
          g.fillStyle = tones[(ix * 3 + iy * 5) % tones.length];
          g.fillRect(ix * sz, iy * sz, sz, sz);
          // Subtle handcrafted tile bevel highlight
          g.fillStyle = 'rgba(255,235,210,0.08)';
          g.fillRect(ix * sz + 4, iy * sz + 4, sz - 8, 8);
          g.strokeStyle = '#2b1e19';
          g.lineWidth = 5;
          g.strokeRect(ix * sz + 2.5, iy * sz + 2.5, sz - 5, sz - 5);
        }
      }
    }, 4, 4);

    // Rich Thai teak wood grain texture
    const teakTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.fillStyle = PALETTE.teakMid; g.fillRect(0, 0, w, h);
      g.strokeStyle = 'rgba(42,22,12,0.28)'; g.lineWidth = 3;
      for (let y = 8; y < h; y += 14) {
        g.beginPath(); g.moveTo(0, y);
        g.bezierCurveTo(w * 0.3, y + 3, w * 0.7, y - 3, w, y);
        g.stroke();
      }
    }, 1, 1);

    // Woven Thai sofa cushion texture
    const cushionTex = makeCanvasTex(128, 128, (g, w, h) => {
      g.fillStyle = PALETTE.sofaFabric; g.fillRect(0, 0, w, h);
      g.strokeStyle = 'rgba(92,62,42,0.16)'; g.lineWidth = 2;
      for (let i = 0; i < w; i += 8) {
        g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke();
        g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke();
      }
    }, 3, 2);

    // Wire fan cage texture (transparent circular radial mesh!)
    const fanCageTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.clearRect(0, 0, w, h);
      const cx = w / 2, cy = h / 2;
      g.strokeStyle = '#365058'; g.lineWidth = 5;
      for (const r of [118, 92, 66, 40]) {
        g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.stroke();
      }
      g.lineWidth = 3;
      for (let i = 0; i < 16; i++) {
        const a = (i / 16) * Math.PI * 2;
        g.beginPath(); g.moveTo(cx + Math.cos(a) * 26, cy + Math.sin(a) * 26);
        g.lineTo(cx + Math.cos(a) * 118, cy + Math.sin(a) * 118); g.stroke();
      }
      g.fillStyle = '#dce8ea'; g.beginPath(); g.arc(cx, cy, 26, 0, Math.PI * 2); g.fill();
      g.strokeStyle = PALETTE.ink; g.lineWidth = 4; g.stroke();
    }, 1, 1, false);

    // Evening rainy Bangkok neighborhood dusk backdrop outside windows
    const duskWindowTex = makeCanvasTex(256, 384, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, '#132631');
      gr.addColorStop(0.58, '#234654');
      gr.addColorStop(1, '#1a323c');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      // Neighboring Thai shophouse roof silhouette + warm evening windows
      g.fillStyle = '#14242c';
      g.fillRect(0, 175, 118, 210);
      g.fillRect(132, 138, 124, 246);
      g.fillStyle = '#e8b468';
      g.fillRect(24, 210, 32, 42);
      g.fillRect(68, 210, 32, 42);
      g.fillRect(156, 176, 36, 46);
      g.fillRect(204, 176, 30, 46);
      // Diagonal soft rain streaks
      g.strokeStyle = 'rgba(186,228,236,0.28)'; g.lineWidth = 2;
      for (let i = 0; i < 38; i++) {
        const x = (i * 47) % w, y = (i * 73) % h;
        g.beginPath(); g.moveTo(x, y); g.lineTo(x - 10, y + 48); g.stroke();
      }
    }, 1, 1, false);

    // Muted Breaking News TV Screen (S11 background — Asok 17:50 + MUTE icon + "เหตุการณ์สมมติ"!)
    const tvScreenTex = makeCanvasTex(512, 288, (g, w, h) => {
      g.fillStyle = '#142a34'; g.fillRect(0, 0, w, h);
      // Evening Asok traffic scene graphic on TV
      const sky = g.createLinearGradient(0, 0, 0, 180);
      sky.addColorStop(0, '#1e4250'); sky.addColorStop(1, '#3b6c78');
      g.fillStyle = sky; g.fillRect(0, 0, w, 185);
      // BTS silhouette + stuck red tail lights
      g.fillStyle = '#172b34'; g.fillRect(0, 58, w, 28);
      for (let x = 40; x < w; x += 130) g.fillRect(x, 84, 24, 100);
      g.fillStyle = '#253842'; g.fillRect(0, 172, w, 60);
      for (let x = 28; x < w - 40; x += 82) {
        g.fillStyle = '#314b56'; g.fillRect(x, 162, 58, 30);
        g.fillStyle = '#ff4b3e'; g.fillRect(x + 6, 176, 14, 7); g.fillRect(x + 38, 176, 14, 7);
      }
      // Top-left compliance tag "เหตุการณ์สมมติ" + Top-right MUTE badge
      g.fillStyle = 'rgba(16,32,38,0.88)'; g.fillRect(14, 14, 152, 32);
      g.fillStyle = '#f5d442'; g.font = 'bold 17px "Noto Sans Thai", sans-serif';
      g.fillText('เหตุการณ์สมมติ', 24, 36);
      // Red MUTE icon badge (ทีวีปิดเสียง!)
      g.fillStyle = 'rgba(186,38,34,0.92)'; g.fillRect(w - 118, 14, 104, 34);
      g.fillStyle = '#ffffff'; g.font = 'bold 17px "Noto Sans Thai", sans-serif';
      g.fillText('ปิดเสียง ✕', w - 106, 37);
      // Bottom Breaking News ticker bar
      g.fillStyle = '#c8342e'; g.fillRect(0, 212, 138, 42);
      g.fillStyle = '#ffffff'; g.font = 'bold 20px "Noto Sans Thai", sans-serif';
      g.fillText('ข่าวด่วน', 26, 240);
      g.fillStyle = '#eef5f4'; g.fillRect(138, 212, w - 138, 42);
      g.fillStyle = '#14262e'; g.font = 'bold 18px "Noto Sans Thai", sans-serif';
      g.fillText('จราจรติดขัดย่านอโศก 17:50 น. เร่งระบาย', 148, 240);
      g.fillStyle = '#183642'; g.fillRect(0, 254, w, 34);
      g.fillStyle = '#9fe2de'; g.font = '600 15px "Noto Sans Thai", sans-serif';
      g.fillText('LIVE • สภาพการจราจรเย็นนี้ ถนนสุขุมวิทขาเข้า-ขาออกเคลื่อนตัวช้า', 16, 276);
    }, 1, 1, false);

    return {
      inkLine,
      wallUpper:  f3('#ffffff', { map: makePlasterTex(PALETTE.wallUpper, 'rgba(92,74,52,0.06)', 101), roughness: 0.90, envMapIntensity: 0.22 }),
      wallLower:  f3('#ffffff', { map: makePlasterTex(PALETTE.wallLower, 'rgba(28,60,52,0.07)', 202), roughness: 0.88, envMapIntensity: 0.22 }),
      ceiling:    f3(PALETTE.ceiling,   { roughness: 0.92, envMapIntensity: 0.15 }),
      floor:      f3('#ffffff', { map: floorTex, roughness: 0.64, metalness: 0.05, envMapIntensity: 0.55 }),
      teakDark:   f3(PALETTE.teakDark,  { roughness: 0.72, metalness: 0.06, envMapIntensity: 0.42 }),
      teakWood:   f3('#ffffff', { map: teakTex, roughness: 0.66, metalness: 0.06, envMapIntensity: 0.48 }),
      lampOrange: f3(PALETTE.lampOrange,{ roughness: 0.38, metalness: 0.18, envMapIntensity: 0.85, side: THREE.DoubleSide }),
      bulbGlow:   new THREE.MeshBasicMaterial({ color: '#fff2be' }),
      lampCone:   new THREE.MeshBasicMaterial({ color: '#ffbe62', transparent: true, opacity: 0.11, depthWrite: false, side: THREE.DoubleSide }),
      sofaFabric: f3('#ffffff', { map: cushionTex, roughness: 0.88, envMapIntensity: 0.18 }),
      pillowRed:  f3(PALETTE.pillowRed, { roughness: 0.86, envMapIntensity: 0.18 }),
      glassClear: f3('#b8dce4', { roughness: 0.12, metalness: 0.10, transparent: true, opacity: 0.38, envMapIntensity: 1.4 }),
      duskWindow: new THREE.MeshBasicMaterial({ map: duskWindowTex }),
      tvBody:     f3('#172329', { roughness: 0.52, metalness: 0.25, envMapIntensity: 0.75 }),
      tvScreen:   new THREE.MeshBasicMaterial({ map: tvScreenTex }),
      fanBlue:    f3(PALETTE.fanBlue,   { roughness: 0.46, metalness: 0.10, envMapIntensity: 0.65 }),
      fanBlade:   f3('#7ac4d4', { roughness: 0.32, transparent: true, opacity: 0.78 }),
      fanCage:    new THREE.MeshStandardMaterial({ map: fanCageTex, transparent: true, alphaTest: 0.22, side: THREE.DoubleSide, roughness: 0.5 }),
      chrome:     f3('#c4d8de', { roughness: 0.24, metalness: 0.74, envMapIntensity: 1.45 }),
      acWhite:    f3(PALETTE.acWhite,   { roughness: 0.58, metalness: 0.05 }),
      screenMesh: f3('#20343c', { roughness: 0.8, transparent: true, opacity: 0.36, side: THREE.DoubleSide }),
      phoneRose:  f3(PALETTE.phoneRose, { roughness: 0.44, metalness: 0.12, envMapIntensity: 0.75 }),
      phoneDark:  f3(PALETTE.phoneDark, { roughness: 0.42, metalness: 0.22, envMapIntensity: 0.85 }),
      vanSeat:    f3('#2c4452', { roughness: 0.78, metalness: 0.04 }),
      vanWall:    f3('#1d303a', { roughness: 0.84, metalness: 0.06 }),
    };
  }

  function addBox(parent, hm, mat, x, y, z, w, h, d, opts = {}) {
    const geo = new THREE.BoxGeometry(w, h, d);
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    if (opts.rx) m.rotation.x = opts.rx;
    if (opts.ry) m.rotation.y = opts.ry;
    if (opts.rz) m.rotation.z = opts.rz;
    m.castShadow = opts.castShadow ?? true;
    m.receiveShadow = opts.receiveShadow ?? true;
    if (opts.outline !== false) {
      m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, opts.threshold ?? 28), hm.inkLine));
    }
    parent.add(m);
    return m;
  }

  function addCyl(parent, hm, mat, x, y, z, rTop, rBot, h, segs = 12, opts = {}) {
    const geo = new THREE.CylinderGeometry(rTop, rBot, h, segs);
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    if (opts.rx) m.rotation.x = opts.rx;
    if (opts.ry) m.rotation.y = opts.ry;
    if (opts.rz) m.rotation.z = opts.rz;
    m.castShadow = opts.castShadow ?? true;
    m.receiveShadow = opts.receiveShadow ?? true;
    if (opts.outline) {
      m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, opts.threshold ?? 34), hm.inkLine));
    }
    parent.add(m);
    return m;
  }

  /**
   * 1. Classic Thai Wooden Louvered Shutter Window (animatable 0..1 — exact T28/T29 signature!).
   */
  function buildLouverWindow(parent, hm, { x = 0, y = 1.55, z = 0, rotY = 0, open = 0.85 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    g.rotation.y = rotY;

    const winW = 1.24, winH = 1.38, transH = 0.34;
    // Outer teak frame + sill + transom divider
    addBox(g, hm, hm.teakDark, 0,  (winH + transH) / 2 + 0.04, 0, winW + 0.14, 0.08, 0.14);
    addBox(g, hm, hm.teakDark, 0, -(winH + transH) / 2 - 0.04, 0.02, winW + 0.18, 0.08, 0.18);
    addBox(g, hm, hm.teakDark, -(winW / 2 + 0.04), 0, 0, 0.08, winH + transH + 0.08, 0.14);
    addBox(g, hm, hm.teakDark,  (winW / 2 + 0.04), 0, 0, 0.08, winH + transH + 0.08, 0.14);
    addBox(g, hm, hm.teakDark, 0, winH / 2 - transH / 2, 0, winW, 0.06, 0.12);

    // Rainy evening Bangkok dusk backdrop recessed cleanly behind the open window!
    const sky = new THREE.Mesh(new THREE.PlaneGeometry(winW, winH + transH), hm.duskWindow);
    sky.position.set(0, 0, -0.07);
    g.add(sky);
    // Frosted glass transom at top
    const transGlass = new THREE.Mesh(new THREE.PlaneGeometry(winW - 0.04, transH - 0.04), hm.glassClear);
    transGlass.position.set(0, winH / 2 + 0.02, -0.01);
    g.add(transGlass);

    // Decorative thin Thai white iron security bars (เหล็กดัดหน้าต่าง)
    for (const bx of [-0.38, 0, 0.38]) {
      addBox(g, hm, hm.acWhite, bx, -transH / 2, -0.02, 0.016, winH, 0.016, { outline: false, castShadow: false });
    }
    for (const by of [-0.45, -0.08, 0.28]) {
      addBox(g, hm, hm.acWhite, 0, by, -0.02, winW, 0.016, 0.016, { outline: false, castShadow: false });
    }

    // Two hinged wooden louvered shutters swinging inward/outward with setOpen(0..1)
    function makeShutter(side) {
      const pivot = new THREE.Group();
      pivot.position.set(side * (winW / 2), -transH / 2, 0.04);
      const sw = winW / 2 - 0.01;
      const sh = winH - 0.02;
      const cx = -side * (sw / 2);
      // Outer teak shutter stiles & rails
      addBox(pivot, hm, hm.teakWood, cx,  sh / 2 - 0.04, 0, sw, 0.08, 0.045);
      addBox(pivot, hm, hm.teakWood, cx, -sh / 2 + 0.04, 0, sw, 0.08, 0.045);
      addBox(pivot, hm, hm.teakWood, cx,  0,             0, sw, 0.07, 0.045);
      addBox(pivot, hm, hm.teakWood, cx - sw / 2 + 0.04, 0, 0, 0.08, sh, 0.045);
      addBox(pivot, hm, hm.teakWood, cx + sw / 2 - 0.04, 0, 0, 0.08, sh, 0.045);
      // Angled wooden louver slats inside top & bottom panels!
      for (let ly = -sh / 2 + 0.12; ly < sh / 2 - 0.10; ly += 0.075) {
        if (Math.abs(ly) < 0.06) continue;
        addBox(pivot, hm, hm.teakDark, cx, ly, 0, sw - 0.14, 0.042, 0.026, { rx: 0.42, outline: false, castShadow: false });
      }
      g.add(pivot);
      return pivot;
    }
    const leftLeaf = makeShutter(-1);
    const rightLeaf = makeShutter(1);

    function setOpen(t = 0.85) {
      const k = Math.max(0, Math.min(1, t));
      leftLeaf.rotation.y  =  k * 1.45;
      rightLeaf.rotation.y = -k * 1.45;
    }
    setOpen(open);

    parent.add(g);
    return { group: g, setOpen };
  }

  /**
   * 2. Complete TRUE F3 Thai Living Room Shell (T28/T29 exact colors + hollow front door & louver windows!).
   *    Dimensions: 6.2m wide (x: -3.1..+3.1) x 5.4m deep (z: -2.7..+2.7) x 3.05m ceiling.
   */
  function buildThaiLivingRoom(parent, hm) {
    const g = new THREE.Group();
    const W = 6.2, D = 5.4, H = 3.05, wainH = 1.05;

    // Terracotta ceramic tile floor + dark teal ceiling
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(W, D), hm.floor);
    floor.rotation.x = -Math.PI / 2;
    floor.receiveShadow = true;
    g.add(floor);
    const ceil = new THREE.Mesh(new THREE.PlaneGeometry(W, D), hm.ceiling);
    ceil.rotation.x = Math.PI / 2;
    ceil.position.y = H;
    g.add(ceil);

    // Helper for two-tone T28/T29 wall segment (sage-mint lower + teak chair rail + cream-taupe upper + moldings)
    function addTwoToneWall(x, z, len, rotY) {
      const wg = new THREE.Group();
      wg.position.set(x, 0, z);
      wg.rotation.y = rotY;
      // Lower sage-mint wainscot
      addBox(wg, hm, hm.wallLower, 0, wainH / 2, 0, len, wainH, 0.14, { castShadow: false });
      // Upper cream-taupe plaster
      addBox(wg, hm, hm.wallUpper, 0, wainH + (H - wainH) / 2, 0, len, H - wainH, 0.14, { castShadow: false });
      // Iconic T28 teak chair-rail, floor baseboard & ceiling crown trim!
      addBox(wg, hm, hm.teakDark, 0, wainH, 0.085, len, 0.085, 0.045, { castShadow: false });
      addBox(wg, hm, hm.teakDark, 0, 0.07,  0.080, len, 0.14,  0.035, { castShadow: false });
      addBox(wg, hm, hm.teakDark, 0, H - 0.05, 0.080, len, 0.10, 0.04, { castShadow: false });
      g.add(wg);
    }

    // Back wall (z = -2.7, TV wall!)
    addTwoToneWall(0, -D / 2, W, 0);
    // South wall behind sofa/camera (z = +2.7)
    addTwoToneWall(0,  D / 2, W, Math.PI);

    // Right wall (x = +3.1) split cleanly around hollow louvered window at z = -0.35!
    addTwoToneWall(W / 2, -1.90, 1.65, -Math.PI / 2); // north section
    addTwoToneWall(W / 2,  1.50, 2.45, -Math.PI / 2); // south section
    // Below & above the right window opening (z: -1.07 .. +0.28)
    addBox(g, hm, hm.wallLower, W / 2, 0.44, -0.35, 0.14, 0.88, 1.38, { castShadow: false });
    addBox(g, hm, hm.teakDark,  W / 2 - 0.08, 0.07, -0.35, 0.035, 0.14, 1.38, { castShadow: false });
    addBox(g, hm, hm.wallUpper, W / 2, 2.74, -0.35, 0.14, 0.62, 1.38, { castShadow: false });
    const rightWin = buildLouverWindow(g, hm, { x: W / 2 - 0.03, y: 1.72, z: -0.35, rotY: -Math.PI / 2, open: 0.85 });

    // Left wall (x = -3.1) with hollow animatable Thai wooden front door + sliding screen (z = -1.15)!
    addTwoToneWall(-W / 2,  1.02, 3.36, Math.PI / 2); // south section
    addTwoToneWall(-W / 2, -2.22, 0.96, Math.PI / 2); // north corner
    addBox(g, hm, hm.wallUpper, -W / 2, 2.62, -1.20, 0.14, 0.86, 1.12, { castShadow: false });
    // Door frame + exterior twilight porch backdrop behind hollow opening
    const porchSky = new THREE.Mesh(new THREE.PlaneGeometry(1.12, 2.22), hm.duskWindow);
    porchSky.position.set(-W / 2 - 0.12, 1.11, -1.20);
    porchSky.rotation.y = Math.PI / 2;
    g.add(porchSky);
    addBox(g, hm, hm.teakDark, -W / 2 + 0.02, 2.20, -1.20, 0.16, 0.08, 1.16);
    addBox(g, hm, hm.teakDark, -W / 2 + 0.02, 1.10, -1.75, 0.16, 2.22, 0.08);
    addBox(g, hm, hm.teakDark, -W / 2 + 0.02, 1.10, -0.65, 0.16, 2.22, 0.08);
    // Hinged Thai 4-panel carved wooden front door (animatable 0..1!)
    const doorPivot = new THREE.Group();
    doorPivot.position.set(-W / 2 + 0.04, 0, -1.71);
    addBox(doorPivot, hm, hm.teakWood, 0, 1.09, 0.51, 0.055, 2.16, 1.00);
    addBox(doorPivot, hm, hm.teakDark, 0.032, 1.56, 0.51, 0.015, 0.72, 0.72, { outline: true, castShadow: false });
    addBox(doorPivot, hm, hm.teakDark, 0.032, 0.62, 0.51, 0.015, 0.72, 0.72, { outline: true, castShadow: false });
    addCyl(doorPivot, hm, hm.chrome, 0.055, 1.00, 0.90, 0.030, 0.030, 0.06, 10, { rz: Math.PI / 2, castShadow: false });
    g.add(doorPivot);
    // Sliding aluminum mosquito screen door (มุ้งลวดบานเลื่อน)
    const screenDoor = new THREE.Group();
    screenDoor.position.set(-W / 2 - 0.03, 1.09, -1.20);
    const sMesh = new THREE.Mesh(new THREE.PlaneGeometry(0.98, 2.12), hm.screenMesh);
    sMesh.rotation.y = Math.PI / 2;
    screenDoor.add(sMesh);
    addBox(screenDoor, hm, hm.acWhite, 0, 0, 0, 0.03, 2.14, 1.00, { outline: true, castShadow: false, wireframe: false });
    // Replace solid frame with 4 thin aluminum frame bars so screen stays translucent!
    screenDoor.remove(screenDoor.children[1]);
    addBox(screenDoor, hm, hm.acWhite, 0,  1.05, 0, 0.035, 0.05, 1.00, { castShadow: false });
    addBox(screenDoor, hm, hm.acWhite, 0, -1.05, 0, 0.035, 0.05, 1.00, { castShadow: false });
    addBox(screenDoor, hm, hm.acWhite, 0,  0, -0.48, 0.035, 2.12, 0.05, { castShadow: false });
    addBox(screenDoor, hm, hm.acWhite, 0,  0,  0.48, 0.035, 2.12, 0.05, { castShadow: false });
    g.add(screenDoor);

    function setDoorOpen(t = 0) {
      const k = Math.max(0, Math.min(1, t));
      doorPivot.rotation.y = -k * 1.48;
      screenDoor.position.z = -1.20 + k * 0.92;
    }

    // Iconic T28/T29 Warm Amber Enamel Pendant Hanging Lamp in center!
    const lampG = new THREE.Group();
    lampG.position.set(0.0, H, -0.35);
    addCyl(lampG, hm, hm.teakDark, 0, -0.26, 0, 0.012, 0.012, 0.52, 8, { castShadow: false });
    addCyl(lampG, hm, hm.lampOrange, 0, -0.52, 0, 0.055, 0.085, 0.09, 14, { outline: true, castShadow: false });
    const shadeGeo = new THREE.SphereGeometry(0.24, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.54);
    const shade = new THREE.Mesh(shadeGeo, hm.lampOrange);
    shade.position.y = -0.68;
    shade.scale.set(1.0, 0.72, 1.0);
    lampG.add(shade);
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.052, 10, 10), hm.bulbGlow);
    bulb.position.y = -0.64;
    lampG.add(bulb);
    // Subtle signature T28/T29 painterly warm light cone!
    const cone = new THREE.Mesh(new THREE.ConeGeometry(1.75, 2.35, 24, 1, true), hm.lampCone);
    cone.position.y = -1.82;
    lampG.add(cone);
    g.add(lampG);

    parent.add(g);
    return { group: g, rightWin, setDoorOpen, setWindowOpen: rightWin.setOpen };
  }

  /**
   * 3. Classic Thai Teak Living-Room Sofa & Coffee Table (ชุดรับแขกไม้สักเบาะผ้า + โต๊ะกลาง).
   */
  function buildThaiLivingFurniture(parent, hm) {
    const g = new THREE.Group();

    // A. 3-Seater Thai Teak Wooden Sofa facing the TV (-Z) at (x = 0.25, z = 1.05)
    const sofa = new THREE.Group();
    sofa.position.set(0.25, 0, 1.05);
    sofa.rotation.y = Math.PI; // faces -Z toward TV!
    // Teak wooden frame base, legs & slatted armrests
    addBox(sofa, hm, hm.teakWood,  0,     0.26, 0.0,  1.96, 0.08, 0.76);
    addBox(sofa, hm, hm.teakDark, -0.94,  0.34, 0.0,  0.09, 0.68, 0.78); // left arm frame
    addBox(sofa, hm, hm.teakDark,  0.94,  0.34, 0.0,  0.09, 0.68, 0.78); // right arm frame
    addBox(sofa, hm, hm.teakWood, -0.94,  0.66, 0.0,  0.13, 0.055, 0.82); // left arm cap
    addBox(sofa, hm, hm.teakWood,  0.94,  0.66, 0.0,  0.13, 0.055, 0.82); // right arm cap
    addBox(sofa, hm, hm.teakDark,  0,     0.64, -0.35, 1.94, 0.68, 0.07); // rear teak backrest
    // 3 plush woven fabric seat cushions (top surface y = 0.43m) & backrests
    for (const cx of [-0.60, 0.0, 0.60]) {
      addBox(sofa, hm, hm.sofaFabric, cx, 0.365,  0.03, 0.58, 0.13, 0.66);
      addBox(sofa, hm, hm.sofaFabric, cx, 0.66,  -0.25, 0.58, 0.42, 0.14, { rx: -0.14 });
    }
    // Warm maroon throw pillow resting cleanly on far corner
    addBox(sofa, hm, hm.pillowRed, -0.68, 0.56, -0.12, 0.32, 0.28, 0.12, { ry: 0.32, rz: 0.12 });
    g.add(sofa);

    // B. Teak Glass-Top Coffee Table (x = 0.15, z = -0.25) with Thai household props!
    const tbl = new THREE.Group();
    tbl.position.set(0.15, 0, -0.25);
    addBox(tbl, hm, hm.teakWood, 0, 0.42, 0, 1.12, 0.055, 0.58);
    const glassTop = new THREE.Mesh(new THREE.BoxGeometry(0.96, 0.015, 0.44), hm.glassClear);
    glassTop.position.set(0, 0.452, 0); tbl.add(glassTop);
    addBox(tbl, hm, hm.teakDark, 0, 0.18, 0, 0.96, 0.035, 0.44);
    for (const lx of [-0.48, 0.48]) {
      for (const lz of [-0.22, 0.22]) {
        addBox(tbl, hm, hm.teakDark, lx, 0.21, lz, 0.055, 0.42, 0.055);
      }
    }
    // Thai household coffee-table details: TV remote, yellow-white herbal inhaler (ยาดม), glass of water, tissue box!
    addBox(tbl, hm, hm.tvBody, -0.26, 0.47, 0.05, 0.05, 0.022, 0.17, { ry: 0.28, castShadow: false });
    addCyl(tbl, hm, hm.acWhite, -0.12, 0.485, 0.11, 0.012, 0.012, 0.068, 8, { rz: Math.PI / 2, ry: -0.4, castShadow: false });
    addCyl(tbl, hm, hm.glassClear, 0.30, 0.515, -0.06, 0.038, 0.032, 0.11, 12, { castShadow: false });
    addBox(tbl, hm, hm.pillowRed, 0.22, 0.495, 0.10, 0.20, 0.085, 0.11, { ry: -0.15 });
    g.add(tbl);

    // C. Teak TV Console + 43" Flat-Screen Muted Breaking News TV (z = -2.35!)
    const tvU = new THREE.Group();
    tvU.position.set(-0.20, 0, -2.32);
    addBox(tvU, hm, hm.teakWood, 0, 0.34, 0, 1.72, 0.58, 0.46);
    addBox(tvU, hm, hm.teakDark, -0.52, 0.34, 0.235, 0.52, 0.44, 0.02);
    addBox(tvU, hm, hm.teakDark,  0.52, 0.34, 0.235, 0.52, 0.44, 0.02);
    // Digital set-top box with green power dot
    addBox(tvU, hm, hm.tvBody, 0, 0.66, 0.05, 0.28, 0.045, 0.18);
    // 43" Flat-screen TV on pedestal stand
    addBox(tvU, hm, hm.tvBody, 0, 0.68, -0.04, 0.42, 0.03, 0.22);
    addBox(tvU, hm, hm.tvBody, 0, 0.78, -0.05, 0.10, 0.18, 0.06);
    addBox(tvU, hm, hm.tvBody, 0, 1.24, -0.04, 1.18, 0.68, 0.055);
    const screen = new THREE.Mesh(new THREE.PlaneGeometry(1.10, 0.61), hm.tvScreen);
    screen.position.set(0, 1.24, -0.008);
    tvU.add(screen);
    // Framed family photo + ceramic flower vase beside TV
    addBox(tvU, hm, hm.teakDark, -0.70, 0.74, 0.06, 0.16, 0.21, 0.03, { ry: 0.28 });
    addCyl(tvU, hm, hm.acWhite, 0.70, 0.75, 0.04, 0.045, 0.065, 0.22, 10, { outline: true });
    g.add(tvU);

    // D. Classic Thai Standing Electric Fan (พัดลมตั้งพื้นสีฟ้าอมเทา) at (x = 1.85, z = -1.65)
    const fan = new THREE.Group();
    fan.position.set(1.85, 0, -1.65);
    fan.rotation.y = -0.58;
    addCyl(fan, hm, hm.acWhite, 0, 0.045, 0, 0.20, 0.23, 0.09, 14, { outline: true });
    addBox(fan, hm, hm.fanBlue, 0, 0.095, 0.10, 0.16, 0.035, 0.08, { outline: false });
    addCyl(fan, hm, hm.chrome,  0, 0.56,  0, 0.020, 0.024, 0.96, 10);
    addCyl(fan, hm, hm.fanBlue, 0, 1.06, -0.06, 0.085, 0.075, 0.18, 12, { rx: Math.PI / 2, outline: true });
    const cageF = new THREE.Mesh(new THREE.CircleGeometry(0.24, 22), hm.fanCage);
    cageF.position.set(0, 1.06, 0.09); fan.add(cageF);
    const cageB = new THREE.Mesh(new THREE.CircleGeometry(0.24, 22), hm.fanCage);
    cageB.position.set(0, 1.06, 0.02); cageB.rotation.y = Math.PI; fan.add(cageB);
    const rimGeo = new THREE.TorusGeometry(0.24, 0.015, 8, 22);
    const rim = new THREE.Mesh(rimGeo, hm.acWhite);
    rim.position.set(0, 1.06, 0.055); fan.add(rim);
    // 3 cyan blades inside cage
    for (let i = 0; i < 3; i++) {
      const bl = new THREE.Mesh(new THREE.BoxGeometry(0.085, 0.19, 0.008), hm.fanBlade);
      const a = (i / 3) * Math.PI * 2 + 0.3;
      bl.position.set(Math.sin(a) * 0.10, 1.06 + Math.cos(a) * 0.10, 0.055);
      bl.rotation.z = -a;
      fan.add(bl);
    }
    g.add(fan);

    // E. Thai Wall Props: Clock (18:10), Thai Wall Calendar, Split Air-Conditioner!
    // Wall clock showing 18:10 cleanly on back wall above TV
    const clockTex = makeCanvasTex(256, 256, (c, w, h) => {
      const cx = w / 2, cy = h / 2;
      c.fillStyle = '#f2efe6'; c.beginPath(); c.arc(cx, cy, 118, 0, Math.PI * 2); c.fill();
      c.strokeStyle = PALETTE.teakDark; c.lineWidth = 14; c.stroke();
      c.fillStyle = '#1f1916';
      for (let i = 0; i < 12; i++) {
        const a = (i / 12) * Math.PI * 2 - Math.PI / 2;
        c.beginPath(); c.arc(cx + Math.cos(a) * 92, cy + Math.sin(a) * 92, i % 3 === 0 ? 7 : 4, 0, Math.PI * 2); c.fill();
      }
      // 18:10 -> hour hand at ~6:08 (slightly past 6), minute hand at 2!
      c.strokeStyle = '#1f1916'; c.lineCap = 'round';
      c.lineWidth = 10; c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx - 12, cy + 56); c.stroke();
      c.lineWidth = 6;  c.beginPath(); c.moveTo(cx, cy); c.lineTo(cx + 68, cy - 38); c.stroke();
      c.fillStyle = '#c8342e'; c.beginPath(); c.arc(cx, cy, 8, 0, Math.PI * 2); c.fill();
    }, 1, 1, false);
    const clk = new THREE.Mesh(new THREE.CircleGeometry(0.22, 24), new THREE.MeshBasicMaterial({ map: clockTex }));
    clk.position.set(-0.20, 2.22, -2.61); g.add(clk);

    // Classic Thai Wall Calendar next to TV wall
    const calTex = makeCanvasTex(192, 256, (c, w, h) => {
      c.fillStyle = '#f6f3ea'; c.fillRect(0, 0, w, h);
      c.fillStyle = '#b8322a'; c.fillRect(0, 0, w, 78);
      c.fillStyle = '#f5d442'; c.font = 'bold 28px "Noto Sans Thai", sans-serif'; c.textAlign = 'center';
      c.fillText('ปฏิทินบ้าน', w / 2, 48);
      c.fillStyle = '#1f1916'; c.font = 'bold 16px monospace';
      for (let r = 0; r < 5; r++) {
        for (let col = 0; col < 7; col++) {
          const day = r * 7 + col + 1;
          if (day <= 30) {
            c.fillStyle = col === 0 ? '#c8342e' : '#24201e';
            c.fillText(String(day), 20 + col * 25, 114 + r * 28);
          }
        }
      }
      c.strokeStyle = PALETTE.ink; c.lineWidth = 6; c.strokeRect(3, 3, w - 6, h - 6);
    }, 1, 1, false);
    const cal = new THREE.Mesh(new THREE.PlaneGeometry(0.36, 0.48), new THREE.MeshBasicMaterial({ map: calTex }));
    cal.position.set(1.42, 1.72, -2.61); g.add(cal);

    // Wall-mounted Split A/C Unit near ceiling
    addBox(g, hm, hm.acWhite, 1.55, 2.58, -2.50, 0.96, 0.28, 0.24);
    addBox(g, hm, hm.tvBody,  1.55, 2.48, -2.37, 0.86, 0.04, 0.02, { outline: false, castShadow: false });

    parent.add(g);
    return { group: g, sofaPos: { x: 0.25, z: 1.05, seatY: 0.43, rotY: Math.PI } };
  }

  /**
   * 4. Hero 3D Smartphone Prop with High-Res Thai Chat UI Canvas for S11 / S12 / S13!
   *    CRITICAL MATCH-CUT: In both `s12_voice` and `s13_van_chat`, the focal keyword phrase
   *    ("ก่อนเขาปิด" in S12 -> "ปิดแล้ว!" in S13) sits at the EXACT SAME normalized Y band (y = 540px of 1024px)!
   */
  function buildSmartphoneProp(parent, hm, { mode = 's12_voice', scale = 1.0 } = {}) {
    const g = new THREE.Group();
    g.scale.setScalar(scale);

    const caseMat = mode === 's13_van_chat' ? hm.phoneDark : hm.phoneRose;

    // 3D Smartphone body + camera bump + side buttons
    const pw = 0.080, ph = 0.168, pd = 0.010;
    addBox(g, hm, caseMat, 0, 0, 0, pw, ph, pd);
    addBox(g, hm, hm.tvBody, 0, 0, pd * 0.48, pw - 0.006, ph - 0.008, 0.002, { outline: false, castShadow: false });

    const screenTex = makeCanvasTex(512, 1024, (c, w, h) => {
      // Status bar
      const isVan = mode === 's13_van_chat';
      c.fillStyle = isVan ? '#111d24' : '#e6f0ec';
      c.fillRect(0, 0, w, h);

      // Top Chat App Header
      c.fillStyle = isVan ? '#1a3644' : '#1f6c58';
      c.fillRect(0, 0, w, 134);
      c.fillStyle = '#ffffff';
      c.font = 'bold 22px monospace';
      c.fillText('18:10', 26, 42);
      c.textAlign = 'right';
      c.fillText('5G  84%', w - 26, 42);
      c.textAlign = 'left';
      c.font = 'bold 30px "Noto Sans Thai", system-ui, sans-serif';
      c.fillText(isVan ? '‹  กลุ่มรถตู้สายสุขุมวิท (12)' : '‹  กลุ่มครอบครัวบ้านเรา (4)', 22, 102);

      // Mandatory Compliance Badge inside chat screen ("เหตุการณ์สมมติ")
      c.fillStyle = 'rgba(16,32,38,0.88)';
      c.fillRect(24, 152, 184, 38);
      c.fillStyle = '#f5d442';
      c.font = 'bold 20px "Noto Sans Thai", sans-serif';
      c.fillText('เหตุการณ์สมมติ', 38, 178);

      if (mode === 's11_chat' || mode === 's12_voice') {
        // Forwarded Asok 17:50 Video Clip Thumbnail Card
        c.fillStyle = '#ffffff';
        c.fillRect(108, 208, 378, 232);
        c.strokeStyle = '#1f363c'; c.lineWidth = 3; c.strokeRect(108, 208, 378, 232);
        // Mini Asok clip preview inside card
        c.fillStyle = '#1c3e4c'; c.fillRect(120, 220, 354, 152);
        c.fillStyle = '#14262e'; c.fillRect(120, 250, 354, 24); // BTS girder
        c.fillStyle = '#e8c432'; c.fillRect(160, 318, 72, 34);   // yellow taxi
        c.fillStyle = '#ff4838'; c.fillRect(256, 322, 68, 30);   // red brake car
        c.fillStyle = 'rgba(0,0,0,0.58)'; c.beginPath(); c.arc(297, 296, 30, 0, Math.PI * 2); c.fill();
        c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(288, 282); c.lineTo(314, 296); c.lineTo(288, 310); c.fill();
        c.fillStyle = '#14262e'; c.font = 'bold 21px "Noto Sans Thai", sans-serif';
        c.fillText('ส่งต่อคลิป: อโศก 17:50 น. (0:18)', 124, 404);
        c.fillStyle = '#5a7278'; c.font = '600 17px "Noto Sans Thai", sans-serif';
        c.fillText('ป้าจิ๋ม • 18:10 ✓✓', 124, 430);

        if (mode === 's11_chat') {
          // S11: Active live recording waveform bubble + bright red mic pulse at bottom!
          c.fillStyle = '#c9f2c7';
          c.fillRect(92, 476, 394, 134);
          c.strokeStyle = '#1f4a3c'; c.lineWidth = 3; c.strokeRect(92, 476, 394, 134);
          c.fillStyle = '#14262e'; c.font = 'bold 26px "Noto Sans Thai", sans-serif';
          c.fillText('ลูก ดูคลิปที่แม่ส่งไปยัง...', 114, 530);
          c.fillStyle = '#c93832'; c.font = 'bold 22px "Noto Sans Thai", sans-serif';
          c.fillText('● กำลังอัดข้อความเสียง 0:02', 114, 578);
        } else {
          // S12: HERO VOICE MESSAGE + FOCAL TRANSCRIPT LOCKED AT Y = 540px!
          // Voice waveform bar bubble
          c.fillStyle = '#baf0b8';
          c.fillRect(68, 466, 418, 214);
          c.strokeStyle = '#17382e'; c.lineWidth = 4; c.strokeRect(68, 466, 418, 214);
          // Play icon + audio waveform bars
          c.fillStyle = '#1d6b52'; c.beginPath(); c.arc(108, 506, 22, 0, Math.PI * 2); c.fill();
          c.fillStyle = '#ffffff'; c.beginPath(); c.moveTo(102, 496); c.lineTo(120, 506); c.lineTo(102, 516); c.fill();
          const bars = [14, 26, 34, 20, 38, 28, 16, 36, 30, 22, 34, 18, 26, 14];
          c.fillStyle = '#1d6b52';
          bars.forEach((bh, i) => c.fillRect(144 + i * 18, 506 - bh / 2, 10, bh));
          c.fillStyle = '#1a4236'; c.font = 'bold 20px monospace'; c.fillText('0:04', 406, 514);

          // FOCAL MATCH-CUT BAND (y = 548..636): "รีบกลับนะ ก่อนเขาปิดทางด่วน"
          c.fillStyle = '#14262e'; c.font = 'bold 31px "Noto Sans Thai", sans-serif';
          c.fillText('“รีบกลับนะ', 92, 566);
          // Highlight pill right behind "ก่อนเขาปิด" (matched identically in S13!)
          c.fillStyle = '#f5c838';
          c.fillRect(88, 582, 204, 52);
          c.strokeStyle = '#14262e'; c.lineWidth = 3; c.strokeRect(88, 582, 204, 52);
          c.fillStyle = '#14262e'; c.font = 'bold 35px "Noto Sans Thai", sans-serif';
          c.fillText('ก่อนเขาปิด', 100, 620);
          c.fillText('ทางด่วน”', 304, 620);
          c.fillStyle = '#2d5a4c'; c.font = '600 18px "Noto Sans Thai", sans-serif';
          c.fillText('ส่งแล้ว • 18:10 ✓✓', 310, 666);
        }

        // Bottom Voice-Mic Bar
        c.fillStyle = '#d4e2dc'; c.fillRect(0, h - 146, w, 146);
        c.fillStyle = '#ffffff'; c.fillRect(24, h - 118, 358, 72);
        c.strokeStyle = '#8aa29c'; c.lineWidth = 2; c.strokeRect(24, h - 118, 358, 72);
        c.fillStyle = '#6c847e'; c.font = '600 22px "Noto Sans Thai", sans-serif';
        c.fillText(mode === 's11_chat' ? 'กดค้างเพื่ออัดเสียง...' : 'ปล่อยปุ่มเพื่อส่งแล้ว ✓', 44, h - 74);
        c.fillStyle = mode === 's11_chat' ? '#d93c32' : '#1f8a58';
        c.beginPath(); c.arc(w - 64, h - 82, 40, 0, Math.PI * 2); c.fill();
        c.fillStyle = '#ffffff'; c.font = 'bold 30px sans-serif'; c.textAlign = 'center';
        c.fillText(mode === 's11_chat' ? '●' : '➤', w - 64, h - 72);
        c.textAlign = 'left';
      } else {
        // S13: COMMUTER VAN GROUP CHAT MATCH-CUT!
        // Previous messages from van passengers
        c.fillStyle = '#223844';
        c.fillRect(24, 214, 344, 112);
        c.strokeStyle = '#3c5e6e'; c.lineWidth = 2; c.strokeRect(24, 214, 344, 112);
        c.fillStyle = '#8cc8d4'; c.font = 'bold 19px "Noto Sans Thai", sans-serif';
        c.fillText('เบาะหน้า (รถตู้รอบ 18:00)', 40, 246);
        c.fillStyle = '#e6f4f6'; c.font = '600 24px "Noto Sans Thai", sans-serif';
        c.fillText('ข้างหน้าติดหนักเลยครับ', 40, 286);
        c.fillText('ใครรู้บ้างว่าทางด่วนโล่งไหม?', 40, 314);

        c.fillStyle = '#223844';
        c.fillRect(24, 346, 310, 88);
        c.fillStyle = '#8cc8d4'; c.font = 'bold 19px "Noto Sans Thai", sans-serif';
        c.fillText('พี่แอน • 18:10', 40, 376);
        c.fillStyle = '#e6f4f6'; c.font = '600 24px "Noto Sans Thai", sans-serif';
        c.fillText('เงียบเลย ยังขยับไม่ได้', 40, 414);

        // EXACT MATCH-CUT FOCAL BAND (y = 548..636 — identical Y position as S12 "ก่อนเขาปิด"!)
        c.fillStyle = '#2b8a62';
        c.fillRect(54, 488, 434, 192);
        c.strokeStyle = '#9ef0c4'; c.lineWidth = 4; c.strokeRect(54, 488, 434, 192);
        c.fillStyle = '#e8fff2'; c.font = 'bold 31px "Noto Sans Thai", sans-serif';
        c.fillText('แม่บอกทางด่วน', 82, 558);
        // Highlight pill right at Y = 582..634 matching S12's exact position!
        c.fillStyle = '#f54c3e';
        c.fillRect(88, 582, 188, 52);
        c.strokeStyle = '#ffffff'; c.lineWidth = 3; c.strokeRect(88, 582, 188, 52);
        c.fillStyle = '#ffffff'; c.font = 'bold 37px "Noto Sans Thai", sans-serif';
        c.fillText('ปิดแล้ว!', 110, 620);
        c.fillStyle = '#c8f5dc'; c.font = '600 18px "Noto Sans Thai", sans-serif';
        c.fillText('ส่งทันที • อ่านแล้ว 11 • 18:10 ✓✓', 206, 666);

        // Bottom dark keyboard/send bar
        c.fillStyle = '#182832'; c.fillRect(0, h - 146, w, 146);
        c.fillStyle = '#243a46'; c.fillRect(24, h - 118, 358, 72);
        c.fillStyle = '#8cb2be'; c.font = '600 22px "Noto Sans Thai", sans-serif';
        c.fillText('พิมพ์ข้อความในกลุ่มรถตู้...', 44, h - 74);
        c.fillStyle = '#32a874';
        c.beginPath(); c.arc(w - 64, h - 82, 40, 0, Math.PI * 2); c.fill();
        c.fillStyle = '#ffffff'; c.font = 'bold 30px sans-serif'; c.textAlign = 'center';
        c.fillText('➤', w - 64, h - 72);
        c.textAlign = 'left';
      }
    }, 1, 1, false);

    const screenMesh = new THREE.Mesh(
      new THREE.PlaneGeometry(pw - 0.008, ph - 0.012),
      new THREE.MeshBasicMaterial({ map: screenTex })
    );
    screenMesh.position.set(0, 0, pd * 0.5 + 0.002);
    g.add(screenMesh);

    // =========================================================================
    // AUTHENTIC TRUE F3 INKED HAND GRIP (2-Layer 2.5D Cel-Shaded Canvas Art!)
    // - Back layer behind phone: palm + wrist + character sleeve cuff
    // - Front layer over bezel: curved fingertips gripping left edge + natural
    //   angled thumb pressing/releasing the bottom-right voice/send button!
    // (Matches Rig F ink line weight & cel shading — ZERO 3D sausage cylinders!)
    // =========================================================================
    const isVan = mode === 's13_van_chat';
    const skinBase  = isVan ? '#c98e64' : '#c6885e';
    const skinShade = isVan ? '#9e6742' : '#9c623d';
    const skinHi    = isVan ? '#dfb08a' : '#dda984';
    const nailCol   = '#f0cfb5';
    const sleeveCol = isVan ? '#243c4a' : '#9c4274'; // Son's dark shirt vs Auntie Jim's plum blouse!
    const sleeveSh  = isVan ? '#15252e' : '#6e2850';

    const handG = new THREE.Group();

    // 1. Back layer: Palm cradle + continuous forearm/sleeve extending cleanly off-frame
    const backHandTex = makeCanvasTex(512, 512, (c, w, h) => {
      c.clearRect(0, 0, w, h);
      c.lineJoin = 'round';
      c.lineCap = 'round';

      // Soft palm silhouette cradling back of phone (hugged close behind phone body!)
      c.beginPath();
      c.moveTo(168, 195);
      c.quadraticCurveTo(154, 285, 205, 338);
      c.quadraticCurveTo(270, 368, 355, 344);
      c.quadraticCurveTo(388, 304, 378, 232);
      c.quadraticCurveTo(352, 192, 168, 195);
      c.closePath();
      c.fillStyle = skinShade; c.fill();
      c.strokeStyle = PALETTE.ink; c.lineWidth = 6; c.stroke();

      // Wrist & forearm entering cleanly from bottom-right corner
      const wristPath = new Path2D();
      wristPath.moveTo(275, 325);
      wristPath.quadraticCurveTo(345, 370, 412, 512);
      wristPath.lineTo(512, 512);
      wristPath.lineTo(512, 348);
      wristPath.quadraticCurveTo(432, 298, 368, 255);
      wristPath.closePath();
      c.fillStyle = skinBase; c.fill(wristPath);
      c.strokeStyle = PALETTE.ink; c.lineWidth = 6.5; c.stroke(wristPath);

      // Sleeve cuff covering lower-right forearm smoothly to edge
      const cuffPath = new Path2D();
      cuffPath.moveTo(350, 408);
      cuffPath.quadraticCurveTo(422, 360, 496, 332);
      cuffPath.lineTo(512, 348);
      cuffPath.lineTo(512, 512);
      cuffPath.lineTo(400, 512);
      cuffPath.closePath();
      c.fillStyle = sleeveCol; c.fill(cuffPath);
      c.save(); c.clip(cuffPath);
      c.fillStyle = sleeveSh;
      c.fillRect(380, 425, 160, 120);
      c.restore();
      c.strokeStyle = PALETTE.ink; c.lineWidth = 6.5; c.stroke(cuffPath);
    }, 1, 1, false);

    const backHandPlane = new THREE.Mesh(
      new THREE.PlaneGeometry(0.195, 0.215),
      new THREE.MeshBasicMaterial({ map: backHandTex, transparent: true, alphaTest: 0.08, side: THREE.DoubleSide })
    );
    backHandPlane.position.set(0.016, -0.056, -pd * 0.5 - 0.004);
    handG.add(backHandPlane);

    // 2. Front layer: Crisp TRUE F3 cel-shaded curved fingertips (hugging bezel!) + thumb (proper outer ink stroke!)
    const frontHandTex = makeCanvasTex(512, 512, (c, w, h) => {
      c.clearRect(0, 0, w, h);
      c.lineJoin = 'round';
      c.lineCap = 'round';

      // Helper: crisp F3 inked curved fingertip gripping ONLY the left bezel edge (never covering chat text!)
      function drawLeftTip(x, y, rw, rh, tilt) {
        c.save();
        c.translate(x, y);
        c.rotate(tilt);
        const fp = new Path2D();
        fp.moveTo(-rw * 0.85, -rh * 0.72);
        fp.quadraticCurveTo(rw * 0.90, -rh * 0.82, rw * 0.95, 0);
        fp.quadraticCurveTo(rw * 0.90,  rh * 0.84, -rw * 0.85, rh * 0.74);
        fp.quadraticCurveTo(-rw * 1.15, 0, -rw * 0.85, -rh * 0.72);
        fp.closePath();
        c.fillStyle = skinBase; c.fill(fp);
        c.save();
        c.clip(fp);
        c.fillStyle = skinShade;
        c.fillRect(-rw * 1.2, rh * 0.24, rw * 2.5, rh);
        c.fillStyle = skinHi;
        c.fillRect(-rw * 0.45, -rh * 0.74, rw * 1.15, rh * 0.34);
        c.restore();
        c.strokeStyle = PALETTE.ink; c.lineWidth = 5.5; c.stroke(fp);
        // Subtle knuckle crease
        c.strokeStyle = PALETTE.ink; c.lineWidth = 2.6;
        c.beginPath(); c.moveTo(-rw * 0.12, -rh * 0.38); c.quadraticCurveTo(-rw * 0.02, 0, -rw * 0.12, rh * 0.38); c.stroke();
        c.restore();
      }

      // 3 compact curved fingertips hugging the left edge of the phone bezel (x ≈ 106px -> clear of chat bubbles!)
      drawLeftTip(104, 198, 22, 14,  0.07);
      drawLeftTip(102, 232, 23, 15,  0.02);
      drawLeftTip(106, 266, 20, 13, -0.04);

      // Natural anatomical right-hand THUMB sweeping cleanly from right edge toward bottom-right button!
      const thumbPath = new Path2D();
      thumbPath.moveTo(436, 338);
      thumbPath.quadraticCurveTo(374, 334, 326, 352); // upper thumb ridge
      thumbPath.quadraticCurveTo(298, 362, 300, 384); // rounded thumb tip near send/mic button
      thumbPath.quadraticCurveTo(304, 408, 342, 410); // soft thumb pad
      thumbPath.quadraticCurveTo(392, 412, 442, 434); // lower palm curve
      thumbPath.lineTo(476, 406);
      thumbPath.closePath();

      c.fillStyle = skinBase; c.fill(thumbPath);
      c.save();
      c.clip(thumbPath);
      c.fillStyle = skinShade;
      c.beginPath();
      c.moveTo(296, 390);
      c.quadraticCurveTo(362, 390, 456, 412);
      c.lineTo(465, 450); c.lineTo(292, 440);
      c.closePath();
      c.fill();
      c.fillStyle = skinHi;
      c.beginPath();
      c.ellipse(356, 362, 28, 6.5, -0.18, 0, Math.PI * 2);
      c.fill();
      c.restore();

      // Proper outer F3 ink contour along thumbPath (NOT the highlight ellipse!)
      c.strokeStyle = PALETTE.ink; c.lineWidth = 6.0; c.stroke(thumbPath);

      // Clean stylized F3 thumbnail near thumb tip
      c.beginPath();
      c.ellipse(319, 372, 12, 8.5, -0.22, 0, Math.PI * 2);
      c.fillStyle = nailCol; c.fill();
      c.strokeStyle = PALETTE.ink; c.lineWidth = 2.8; c.stroke();

      // Subtle thumb knuckle crease lines
      c.strokeStyle = PALETTE.ink; c.lineWidth = 2.8;
      c.beginPath();
      c.moveTo(364, 354); c.quadraticCurveTo(360, 372, 368, 386);
      c.stroke();
      c.beginPath();
      c.moveTo(374, 357); c.quadraticCurveTo(371, 370, 377, 380);
      c.stroke();
    }, 1, 1, false);

    const frontHandPlane = new THREE.Mesh(
      new THREE.PlaneGeometry(0.185, 0.185),
      new THREE.MeshBasicMaterial({ map: frontHandTex, transparent: true, alphaTest: 0.08, side: THREE.DoubleSide })
    );
    frontHandPlane.position.set(0.014, -0.025, pd * 0.5 + 0.005);
    frontHandPlane.renderOrder = 5;
    handG.add(frontHandPlane);

    handG.visible = false;
    g.add(handG);

    parent.add(g);
    return { group: g, hand: handG };
  }

  /**
   * 5. Commuter Van Interior Backdrop for S13 Match-Cut (รถตู้โดยสารยามเย็นฝนตก — มุมหลังเบาะ!).
   */
  function buildVanInteriorBackdrop(parent, hm, { x = 20, y = 0, z = 0 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, y, z);

    // Cabin shell (1.85m wide x 3.2m deep x 1.55m high)
    addBox(g, hm, hm.vanWall,  0,    0.0,  0,    1.90, 0.08, 3.2, { castShadow: false });
    addBox(g, hm, hm.vanWall,  0,    1.55, 0,    1.90, 0.08, 3.2, { castShadow: false });
    addBox(g, hm, hm.vanWall, -0.94, 0.42, 0,    0.08, 0.84, 3.2, { castShadow: false });
    addBox(g, hm, hm.vanWall,  0.94, 0.42, 0,    0.08, 0.84, 3.2, { castShadow: false });

    // Rainy Sukhumvit night window views with passing brake/street bokeh outside!
    const vanWinTex = makeCanvasTex(512, 256, (c, w, h) => {
      c.fillStyle = '#0f202a'; c.fillRect(0, 0, w, h);
      // Warm sodium highway glow + red brake light bokeh circles
      const bokeh = [
        [80, 140, 28, 'rgba(255,80,58,0.52)'],
        [152, 132, 22, 'rgba(255,190,90,0.45)'],
        [260, 146, 32, 'rgba(255,70,50,0.55)'],
        [360, 128, 24, 'rgba(255,210,120,0.42)'],
        [440, 142, 28, 'rgba(255,78,56,0.48)'],
      ];
      for (const [bx, by, br, col] of bokeh) {
        c.fillStyle = col; c.beginPath(); c.arc(bx, by, br, 0, Math.PI * 2); c.fill();
      }
      // Diagonal rain drops on glass
      c.strokeStyle = 'rgba(182,226,236,0.34)'; c.lineWidth = 2;
      for (let i = 0; i < 42; i++) {
        const rx = (i * 61) % w, ry = (i * 37) % h;
        c.beginPath(); c.moveTo(rx, ry); c.lineTo(rx - 14, ry + 36); c.stroke();
      }
    }, 1, 1, false);
    const vanWinMat = new THREE.MeshBasicMaterial({ map: vanWinTex });
    const winL = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 0.72), vanWinMat);
    winL.position.set(-0.90, 1.16, 0); winL.rotation.y = Math.PI / 2; g.add(winL);
    const winR = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 0.72), vanWinMat);
    winR.position.set( 0.90, 1.16, 0); winR.rotation.y = -Math.PI / 2; g.add(winR);
    const wind = new THREE.Mesh(new THREE.PlaneGeometry(1.80, 0.72), vanWinMat);
    wind.position.set(0, 1.16, -1.55); g.add(wind);

    // Classic Thai commuter van white triangle sticker at lower-left of front windshield (EP002 S14 foreshadow!)
    const triShape = new THREE.Shape();
    triShape.moveTo(0, 0); triShape.lineTo(0.16, 0); triShape.lineTo(0.08, 0.14); triShape.closePath();
    const tri = new THREE.Mesh(new THREE.ShapeGeometry(triShape), new THREE.MeshBasicMaterial({ color: '#eef7f6' }));
    tri.position.set(-0.76, 0.84, -1.52);
    g.add(tri);

    // High-back vinyl commuter van passenger seats in front of the son
    for (const sz of [-0.65, 0.18]) {
      for (const sx of [-0.46, 0.14, 0.62]) {
        addBox(g, hm, hm.vanSeat, sx, 0.56, sz, 0.44, 0.78, 0.14);
        addBox(g, hm, hm.vanSeat, sx, 1.02, sz, 0.30, 0.18, 0.12); // headrest
      }
    }
    // Overhead grab rail & subtle cool dome light
    addCyl(g, hm, hm.chrome, -0.78, 1.44, 0, 0.015, 0.015, 2.8, 8, { rx: Math.PI / 2, castShadow: false });
    addCyl(g, hm, hm.chrome,  0.78, 1.44, 0, 0.015, 0.015, 2.8, 8, { rx: Math.PI / 2, castShadow: false });
    const domeL = new THREE.PointLight('#7ec6dc', 1.4, 4.5, 1.6);
    domeL.position.set(0, 1.42, 0.25);
    g.add(domeL);

    parent.add(g);
    return g;
  }

  /**
   * 6. Auto-Calibrated Rig F Standee Helper with Seat-Locked placeSeated() & 2-Bone Arm IK!
   */
  function createHouseStandee(scene, pairId, realHeightM = 1.60, opts = {}) {
    const cv = document.createElement('canvas');
    cv.width = 640; cv.height = 640;
    const ctx = cv.getContext('2d');
    const tex = new THREE.CanvasTexture(cv);
    if ('colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;

    const mat = new THREE.MeshStandardMaterial({
      map: tex, transparent: true, alphaTest: 0.42,
      roughness: 0.85, metalness: 0.0, envMapIntensity: 0.20,
      side: THREE.DoubleSide,
    });

    const geo = new THREE.PlaneGeometry(1, 1);
    geo.translate(0, 0.5, 0);
    const mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = true;
    mesh.receiveShadow = false;
    mesh.renderOrder = 3;
    mesh.customDepthMaterial = new THREE.MeshDepthMaterial({
      depthPacking: THREE.RGBADepthPacking, map: tex, alphaTest: 0.42,
    });
    mesh.visible = false;
    scene.add(mesh);

    const aoTex = makeCanvasTex(128, 128, (g, w, h) => {
      const gr = g.createRadialGradient(w / 2, h / 2, 4, w / 2, h / 2, w / 2);
      gr.addColorStop(0, 'rgba(31,25,22,0.45)');
      gr.addColorStop(0.55, 'rgba(31,25,22,0.16)');
      gr.addColorStop(1, 'rgba(31,25,22,0)');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
    }, 1, 1, false);
    const ao = new THREE.Mesh(
      new THREE.PlaneGeometry(0.88, 0.44),
      new THREE.MeshBasicMaterial({ map: aoTex, transparent: true, depthWrite: false })
    );
    ao.rotation.x = -Math.PI / 2;
    ao.position.y = 0.012;
    ao.visible = false;
    scene.add(ao);

    let yGroundOffset = 0;
    let boundRig = null;
    let isSeatedLocked = false;

    function getRig() {
      if (!boundRig) boundRig = F3Wardrobe.bind(...pairId.split('/'));
      return boundRig;
    }

    function applyArmIK(p, armReach) {
      if (!armReach || !p.arms) return;
      const list = Array.isArray(armReach) ? armReach : [armReach];
      for (const r of list) {
        const l = p.arms[r.armIdx ?? 1];
        if (!l || !l.sh) continue;
        const tx = l.sh[0] + (r.dx || 0);
        const ty = l.sh[1] + (r.dy || 0);
        const dx = tx - l.sh[0], dy = ty - l.sh[1];
        const d = Math.max(1, Math.hypot(dx, dy));
        const b = Math.sqrt(Math.max(0, 38 * 38 - (d / 2) * (d / 2))) * (r.bend ?? 0.55);
        l.hand[0] = tx; l.hand[1] = ty;
        l.elbow[0] = l.sh[0] + dx * 0.5 - (dy * b) / d;
        l.elbow[1] = l.sh[1] + dy * 0.5 + (dx * b) / d;
        l.layer = 1000;
      }
    }

    function draw(angleDeg, u = 0, motion = 'idleBreath', armReach = null) {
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
      if (armReach) applyArmIK(p, armReach);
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
      pair: pairId, mesh, ao, calibrate, draw,
      place(x, z, visible = true, yExtra = 0) {
        isSeatedLocked = false;
        mesh.visible = visible;
        ao.visible = visible && yExtra <= 0.10;
        mesh.position.set(x, yGroundOffset + yExtra, z);
        ao.position.set(x, 0.012 + Math.max(0, yExtra), z);
      },
      // wit-f3-3d-set Section 2.1 mandatory seat-locked placement (ZERO sofa Z-clipping!)
      placeSeated(seatX, seatZ, seatRotY = Math.PI, { seatClearance = 0.36, lateralOffset = 0, yExtra = 0 } = {}) {
        isSeatedLocked = true;
        mesh.visible = true;
        ao.visible = true;
        const fx = Math.sin(seatRotY), fz = Math.cos(seatRotY);
        const rx = Math.cos(seatRotY), rz = -Math.sin(seatRotY);
        const px = seatX + fx * seatClearance + rx * lateralOffset;
        const pz = seatZ + fz * seatClearance + rz * lateralOffset;
        mesh.position.set(px, yGroundOffset + yExtra, pz);
        mesh.rotation.y = seatRotY;
        ao.position.set(px, 0.012, pz);
      },
      faceCamera(cam) {
        if (!mesh.visible || isSeatedLocked) return;
        mesh.rotation.y = Math.atan2(cam.position.x - mesh.position.x, cam.position.z - mesh.position.z);
      },
    };
  }

  global.F3ThaiHouseKit = {
    PALETTE,
    createHouseWorld,
    createHouseMaterials,
    buildLouverWindow,
    buildThaiLivingRoom,
    buildThaiLivingFurniture,
    buildSmartphoneProp,
    buildVanInteriorBackdrop,
    createHouseStandee,
  };
})(window);
