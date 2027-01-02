/**
 * What If Thailand · TRUE F3 3D Bangkok Expressway On-Ramp & Thai Commuter Van Kit (f3_expressway_kit.js)
 *
 * Reusable central 3D library kit (layered cleanly with f3_taxi_street_kit.js) for Bangkok
 * elevated expressway (ทางด่วนยกระดับ), sloped on-ramp bottlenecks, and Thai HiAce commuter vans:
 * - Sculpted curved Thai Commuter Van (Toyota HiAce Commuter silhouette via Bezier ExtrudeGeometry,
 *   blue-yellow Bangkok commuter stripes, blank yellow commercial plate, white triangle windshield
 *   sticker at lower-left corner for EP002 S14/S20 continuity, blinking amber turn/hazard lamps,
 *   animatable sliding side door 0..1)
 * - Elevated Bangkok Expressway Viaduct (y = 7.8m) running left-to-right on fluted concrete T-piers
 *   seated on raised black-and-white Jersey median islands, arched highway lamps, blue/green Thai
 *   expressway overhead gantry sign, flowing upper-deck traffic
 * - Sloped concrete expressway on-ramp + bottleneck mouth (yellow-black crash chevrons, yellow
 *   hatched keep-clear box, orange traffic cones, green illuminated "ทางขึ้นทางด่วน • เปิดใช้งาน" sign)
 */
(function (global) {
  'use strict';

  const PALETTE = {
    ink:          '#102026',
    vanWhite:     '#e4eceb',
    vanStripeB:   '#1e5c8c',
    vanStripeY:   '#e8b82e',
    vanGlass:     '#172a33',
    concreteDeck: '#6e8388',
    concretePier: '#5d7379',
    asphaltWet:   '#24363e',
    chevronY:     '#f0c428',
    coneOrange:   '#ee6620',
    signBlue:     '#1b5b8c',
    signGreen:    '#1f7c54',
    amberBlink:   '#ffaa1d',
    brakeRed:     '#ff3328',
    headlight:    '#fff4cc',
    plateYellow:  '#f0c638',
    chrome:       '#bed4da',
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

  function createExpresswayMaterials() {
    const inkLine = new THREE.LineBasicMaterial({ color: PALETTE.ink });
    const f3 = (color, opts = {}) => new THREE.MeshStandardMaterial({
      color,
      roughness: opts.roughness ?? 0.80,
      metalness: opts.metalness ?? 0.06,
      envMapIntensity: opts.envMapIntensity ?? 0.35,
      ...opts,
    });

    // Fluted raw concrete pier texture (matching Bangkok Si Rat / Chalerm Maha Nakhon piers!)
    const pierTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.fillStyle = PALETTE.concretePier; g.fillRect(0, 0, w, h);
      for (let x = 0; x < w; x += 24) {
        g.fillStyle = 'rgba(16,32,38,0.16)'; g.fillRect(x, 0, 7, h);
        g.fillStyle = 'rgba(255,255,255,0.06)'; g.fillRect(x + 8, 0, 4, h);
      }
      const gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, 'rgba(16,32,38,0.28)');
      gr.addColorStop(0.5, 'rgba(16,32,38,0)');
      gr.addColorStop(1, 'rgba(16,32,38,0.34)');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
    }, 1, 2);

    // Concrete deck parapet panels with rain weathering streaks
    const deckTex = makeCanvasTex(256, 128, (g, w, h) => {
      g.fillStyle = PALETTE.concreteDeck; g.fillRect(0, 0, w, h);
      g.strokeStyle = 'rgba(16,32,38,0.25)'; g.lineWidth = 3;
      for (let x = 0; x < w; x += 64) {
        g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke();
      }
      g.fillStyle = 'rgba(16,32,38,0.14)';
      g.fillRect(0, h * 0.72, w, h * 0.28);
    }, 8, 1);

    // Wet Bangkok arterial & expressway asphalt with lane markings & rain sheen
    const rampRoadTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.fillStyle = PALETTE.asphaltWet; g.fillRect(0, 0, w, h);
      // Tire wear tracks
      g.fillStyle = 'rgba(12,22,28,0.34)';
      g.fillRect(36, 0, 56, h);
      g.fillRect(164, 0, 56, h);
      // Dashed white center line + yellow edge lines
      g.fillStyle = '#d8e4e2';
      for (let y = 16; y < h; y += 64) g.fillRect(w / 2 - 4, y, 8, 36);
      g.fillStyle = '#e8c034';
      g.fillRect(8, 0, 6, h);
      g.fillRect(w - 14, 0, 6, h);
    }, 1, 6);

    // Yellow-black diagonal chevron hazard stripes (หัวเกาะทางขึ้นทางด่วน)
    const chevronTex = makeCanvasTex(256, 128, (g, w, h) => {
      g.fillStyle = PALETTE.chevronY; g.fillRect(0, 0, w, h);
      g.fillStyle = '#142026';
      for (let x = -128; x < w + 128; x += 48) {
        g.beginPath();
        g.moveTo(x, h); g.lineTo(x + 24, h); g.lineTo(x + 76, 0); g.lineTo(x + 52, 0);
        g.closePath(); g.fill();
      }
      g.strokeStyle = PALETTE.ink; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6);
    }, 2, 1);

    // Yellow hatched keep-clear road box (เส้นทแยงเหลืองห้ามจอดขวางปากทางขึ้น!)
    const hatchBoxTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.clearRect(0, 0, w, h);
      g.strokeStyle = 'rgba(240, 196, 40, 0.85)';
      g.lineWidth = 10;
      g.strokeRect(8, 8, w - 16, h - 16);
      g.lineWidth = 7;
      for (let i = -h; i < w + h; i += 36) {
        g.beginPath(); g.moveTo(i, 0); g.lineTo(i + h, h); g.stroke();
        g.beginPath(); g.moveTo(i, h); g.lineTo(i + h, 0); g.stroke();
      }
    }, 1, 1, false);

    // Thai Commuter Van Side Livery (White body + iconic Bangkok Blue & Yellow stripes + windows!)
    const vanSideTex = makeCanvasTex(512, 256, (g, w, h) => {
      g.fillStyle = PALETTE.vanWhite; g.fillRect(0, 0, w, h);
      // Iconic Bangkok public commuter van blue & yellow lower stripes
      g.fillStyle = PALETTE.vanStripeB; g.fillRect(0, 152, w, 24);
      g.fillStyle = PALETTE.vanStripeY; g.fillRect(0, 178, w, 14);
      g.fillStyle = PALETTE.ink; g.fillRect(0, 151, w, 2); g.fillRect(0, 192, w, 2);
      // Subtle panel & sliding door vertical seams
      g.strokeStyle = 'rgba(16,32,38,0.45)'; g.lineWidth = 3;
      for (const sx of [136, 286, 412]) {
        g.beginPath(); g.moveTo(sx, 20); g.lineTo(sx, 232); g.stroke();
      }
      // Subtle shadow band at rocker sill
      g.fillStyle = 'rgba(16,32,38,0.16)'; g.fillRect(0, 224, w, 32);
    }, 1, 1, false);

    // 5-spoke commuter van rim texture
    const vanWheelTex = makeCanvasTex(128, 128, (g, w, h) => {
      const cx = w / 2, cy = h / 2;
      g.fillStyle = '#18242a'; g.beginPath(); g.arc(cx, cy, 62, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#a4bcc2'; g.beginPath(); g.arc(cx, cy, 42, 0, Math.PI * 2); g.fill();
      g.strokeStyle = PALETTE.ink; g.lineWidth = 4; g.stroke();
      g.fillStyle = '#2c424c';
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        g.beginPath(); g.arc(cx + Math.cos(a) * 24, cy + Math.sin(a) * 24, 7, 0, Math.PI * 2); g.fill();
      }
      g.fillStyle = '#dce8ea'; g.beginPath(); g.arc(cx, cy, 10, 0, Math.PI * 2); g.fill();
    }, 1, 1, false);

    return {
      inkLine,
      vanBody:     f3('#ffffff', { map: vanSideTex, roughness: 0.42, metalness: 0.14, envMapIntensity: 0.90 }),
      vanWhite:    f3(PALETTE.vanWhite, { roughness: 0.42, metalness: 0.14, envMapIntensity: 0.90 }),
      vanDark:     f3('#1a2c34', { roughness: 0.80, metalness: 0.10 }),
      vanGlass:    f3(PALETTE.vanGlass, { roughness: 0.14, metalness: 0.18, envMapIntensity: 1.55 }),
      vanTire:     f3('#141f24', { roughness: 0.90, metalness: 0.02 }),
      vanRim:      f3('#ffffff', { map: vanWheelTex, roughness: 0.35, metalness: 0.55 }),
      pier:        f3('#ffffff', { map: pierTex, roughness: 0.88, envMapIntensity: 0.20 }),
      deck:        f3('#ffffff', { map: deckTex, roughness: 0.86, envMapIntensity: 0.22 }),
      rampRoad:    f3('#ffffff', { map: rampRoadTex, roughness: 0.48, metalness: 0.08, envMapIntensity: 0.72 }),
      chevron:     f3('#ffffff', { map: chevronTex, roughness: 0.72 }),
      hatchBox:    new THREE.MeshBasicMaterial({ map: hatchBoxTex, transparent: true, depthWrite: false }),
      coneOrange:  f3(PALETTE.coneOrange, { roughness: 0.55 }),
      coneWhite:   new THREE.MeshBasicMaterial({ color: '#eef5f4' }),
      steelPole:   f3('#6c848c', { roughness: 0.52, metalness: 0.48 }),
      lampGlow:    new THREE.MeshBasicMaterial({ color: '#ffe4a2' }),
      headlight:   new THREE.MeshBasicMaterial({ color: PALETTE.headlight }),
      brakeRed:    new THREE.MeshBasicMaterial({ color: PALETTE.brakeRed }),
      amberBlink:  new THREE.MeshBasicMaterial({ color: PALETTE.amberBlink }),
      plateYellow: f3(PALETTE.plateYellow, { roughness: 0.55 }),
      chrome:      f3(PALETTE.chrome, { roughness: 0.24, metalness: 0.72, envMapIntensity: 1.5 }),
      whiteTri:    new THREE.MeshBasicMaterial({ color: '#ffffff', side: THREE.DoubleSide }),
    };
  }

  function addBox(parent, em, mat, x, y, z, w, h, d, opts = {}) {
    const geo = new THREE.BoxGeometry(w, h, d);
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    if (opts.rx) m.rotation.x = opts.rx;
    if (opts.ry) m.rotation.y = opts.ry;
    if (opts.rz) m.rotation.z = opts.rz;
    m.castShadow = opts.castShadow ?? true;
    m.receiveShadow = opts.receiveShadow ?? true;
    if (opts.outline !== false) {
      m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, opts.threshold ?? 28), em.inkLine));
    }
    parent.add(m);
    return m;
  }

  function addCyl(parent, em, mat, x, y, z, rTop, rBot, h, segs = 12, opts = {}) {
    const geo = new THREE.CylinderGeometry(rTop, rBot, h, segs);
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    if (opts.rx) m.rotation.x = opts.rx;
    if (opts.ry) m.rotation.y = opts.ry;
    if (opts.rz) m.rotation.z = opts.rz;
    m.castShadow = opts.castShadow ?? true;
    m.receiveShadow = opts.receiveShadow ?? true;
    if (opts.outline) {
      m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, opts.threshold ?? 34), em.inkLine));
    }
    parent.add(m);
    return m;
  }

  /**
   * 1. Sleek Curved Thai Commuter Van (Toyota HiAce Commuter proportions: 1.88m W x 5.15m L x 2.26m H)
   *    - Iconic Bangkok blue-yellow stripes, sloped front hood & windshield, blank yellow plate
   *    - HERO EP002 S14/S20 CONTINUITY: Crisp White Triangle Sticker at lower-left windshield corner!
   *    - Animatable sliding side passenger door (setSlideDoorOpen(0..1)) + blinking turn/hazard lights!
   */
  function buildThaiCommuterVan(parent, em, {
    x = 0, y = 0, z = 0, rotY = 0,
    whiteTriangleSticker = true,
    hazardOn = false,
    leftTurnOn = false,
    brakeOn = true,
    slideDoorOpen = 0,
  } = {}) {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    g.rotation.y = rotY;

    // 1. Sleek Curved HiAce Commuter Body Silhouette via Bezier ExtrudeGeometry!
    // Shape X -> +Z after rotateY(-PI/2): Front bumper = -2.55, Rear = +2.55
    const bodyShape = new THREE.Shape();
    bodyShape.moveTo(-2.52, 0.36);
    bodyShape.quadraticCurveTo(-2.58, 0.68, -2.44, 1.06); // rounded front nose bumper & hood
    bodyShape.quadraticCurveTo(-2.34, 1.24, -1.98, 1.40); // short commuter hood
    bodyShape.lineTo(-1.42, 2.14);                         // sloped commuter windshield!
    bodyShape.quadraticCurveTo(-1.26, 2.24, -0.90, 2.26); // high-roof front brow
    bodyShape.lineTo( 2.20, 2.26);                         // long commuter high-roof line
    bodyShape.quadraticCurveTo( 2.48, 2.22,  2.52, 1.92); // rounded rear upper corner
    bodyShape.lineTo( 2.54, 0.42);                         // rear tailgate
    bodyShape.quadraticCurveTo( 2.50, 0.34,  2.32, 0.34); // rear bumper bottom
    bodyShape.lineTo(-2.35, 0.34);
    bodyShape.closePath();

    const bodyGeo = new THREE.ExtrudeGeometry(bodyShape, {
      depth: 1.76, bevelEnabled: true, bevelThickness: 0.065, bevelSize: 0.055, bevelSegments: 2, curveSegments: 12,
    });
    bodyGeo.translate(0, 0, -0.88);
    bodyGeo.rotateY(-Math.PI / 2);
    const bodyMesh = new THREE.Mesh(bodyGeo, em.vanWhite);
    bodyMesh.castShadow = true;
    bodyMesh.receiveShadow = true;
    bodyMesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(bodyGeo, 34), em.inkLine));
    g.add(bodyMesh);

    // Iconic Bangkok Blue & Yellow Public Commuter Van Side Stripes wrapping both sides & rear!
    for (const sx of [-1, 1]) {
      const stripB = addBox(g, em, new THREE.MeshStandardMaterial({ color: PALETTE.vanStripeB, roughness: 0.5 }), sx * 0.946, 0.92, 0.12, 0.015, 0.16, 4.58, { outline: false, castShadow: false });
      const stripY = addBox(g, em, new THREE.MeshStandardMaterial({ color: PALETTE.vanStripeY, roughness: 0.5 }), sx * 0.948, 0.78, 0.12, 0.015, 0.09, 4.58, { outline: false, castShadow: false });
      // Panoramic dark-tinted commuter passenger side windows + vertical mullions
      addBox(g, em, em.vanGlass, sx * 0.945, 1.62,  0.34, 0.02, 0.68, 3.85, { outline: true, castShadow: false });
      for (const mz of [-0.95, 0.15, 1.25]) {
        addBox(g, em, em.vanDark, sx * 0.958, 1.62, mz, 0.012, 0.70, 0.06, { outline: false, castShadow: false });
      }
      // Side mirrors on twin commuter brackets
      addBox(g, em, em.vanDark, sx * 1.06, 1.48, -1.78, 0.18, 0.03, 0.04, { outline: false });
      addBox(g, em, em.vanDark, sx * 1.14, 1.56, -1.78, 0.06, 0.24, 0.11);
    }

    // Animatable Sliding Passenger Door panel on left side (-X in Thai RHD van!)
    const slideDoor = new THREE.Group();
    addBox(slideDoor, em, em.vanWhite, -0.955, 1.05, -0.35, 0.03, 1.38, 1.18);
    addBox(slideDoor, em, em.vanGlass, -0.970, 1.62, -0.35, 0.015, 0.64, 1.08, { outline: true, castShadow: false });
    addBox(slideDoor, em, em.vanDark,  -0.972, 1.04, -0.82, 0.02, 0.05, 0.14, { outline: false, castShadow: false }); // door handle
    g.add(slideDoor);
    function setSlideDoorOpen(t = 0) {
      const k = Math.max(0, Math.min(1, t));
      slideDoor.position.set(-k * 0.10, 0, k * 1.08);
    }
    setSlideDoorOpen(slideDoorOpen);

    // Roof Rear A/C Pod (classic Thai HiAce Commuter silhouette!)
    addBox(g, em, em.vanWhite, 0, 2.34, 0.25, 1.24, 0.14, 1.85);

    // Sloped Front Windshield Glass (positive +0.54 rad tilts top BACK cleanly matching A-pillars!)
    const wsGroup = new THREE.Group();
    wsGroup.position.set(0, 1.77, -1.78);
    wsGroup.rotation.x = 0.54;
    addBox(wsGroup, em, em.vanGlass, 0, 0, 0, 1.66, 0.84, 0.03, { outline: true, castShadow: false });
    // Twin black windshield wipers along lower windshield edge
    addBox(wsGroup, em, em.vanDark, -0.34, -0.34, -0.025, 0.56, 0.026, 0.02, { rz: 0.14, outline: false, castShadow: false });
    addBox(wsGroup, em, em.vanDark,  0.34, -0.34, -0.025, 0.56, 0.026, 0.02, { rz: 0.14, outline: false, castShadow: false });

    // HERO EP002 S14 & S20 CONTINUITY: Crisp White Triangle Sticker at Lower-Left Corner of Front Windshield!
    if (whiteTriangleSticker) {
      const triShape = new THREE.Shape();
      triShape.moveTo(0, 0);
      triShape.lineTo(0.32, 0);
      triShape.lineTo(0.16, 0.28);
      triShape.closePath();
      const triGeo = new THREE.ShapeGeometry(triShape);
      const tri = new THREE.Mesh(triGeo, em.whiteTri);
      // Lower-left corner when looking at windshield (viewer's left = +X when facing -Z, AND mirror-clear!)
      // Wait: local -Z faces forward! Looking from front (-Z) toward van (+Z):
      // viewer's LEFT is +X! So placing at x = +0.44..+0.76 puts it cleanly at lower-LEFT of windshield!
      tri.position.set(0.74, -0.29, -0.032);
      tri.rotation.y = Math.PI;
      tri.add(new THREE.LineSegments(new THREE.EdgesGeometry(triGeo, 10), em.inkLine));
      wsGroup.add(tri);
    }
    g.add(wsGroup);

    // Front Chrome Grille, Headlights, Blinking Amber Turn/Hazard Lamps, Lower Air Dam & Blank Yellow Plate (proud of bevel at z = -2.62!)
    addBox(g, em, em.vanDark, 0, 0.94, -2.59, 1.08, 0.28, 0.06);
    addBox(g, em, em.chrome,  0, 1.00, -2.628, 0.98, 0.045, 0.02, { outline: false, castShadow: false });
    addBox(g, em, em.chrome,  0, 0.91, -2.628, 0.98, 0.045, 0.02, { outline: false, castShadow: false });
    addBox(g, em, em.vanDark, 0, 0.56, -2.60, 1.76, 0.22, 0.05); // lower dark front bumper intake
    addBox(g, em, em.plateYellow, 0, 0.56, -2.635, 0.40, 0.17, 0.02);
    for (const sx of [-1, 1]) {
      addBox(g, em, em.headlight, sx * 0.72, 0.96, -2.59, 0.32, 0.20, 0.06, { castShadow: false });
      const blinkOn = hazardOn || (leftTurnOn && sx === 1);
      addBox(g, em, blinkOn ? em.amberBlink : em.vanDark, sx * 0.90, 0.96, -2.52, 0.10, 0.18, 0.14, { castShadow: false });
    }

    // Rear Window, Vertical Tall HiAce Taillights (Red Brake + Amber Blinkers) & Blank Yellow Plate (proud of rear bevel at z = +2.62!)
    addBox(g, em, em.vanGlass, 0, 1.66, 2.605, 1.54, 0.64, 0.03, { outline: true, castShadow: false });
    addBox(g, em, new THREE.MeshStandardMaterial({ color: PALETTE.vanStripeB, roughness: 0.5 }), 0, 0.92, 2.61, 1.80, 0.16, 0.02, { outline: false, castShadow: false });
    addBox(g, em, new THREE.MeshStandardMaterial({ color: PALETTE.vanStripeY, roughness: 0.5 }), 0, 0.78, 2.61, 1.80, 0.09, 0.02, { outline: false, castShadow: false });
    addBox(g, em, em.vanDark, 0, 0.48, 2.60, 1.84, 0.20, 0.05); // rear bumper step
    addBox(g, em, em.plateYellow, 0, 0.62, 2.63, 0.40, 0.17, 0.02);
    for (const sx of [-1, 1]) {
      addBox(g, em, brakeOn ? em.brakeRed : em.vanDark, sx * 0.85, 1.12, 2.61, 0.16, 0.46, 0.05, { castShadow: false });
      const rBlink = hazardOn || (leftTurnOn && sx === 1);
      addBox(g, em, rBlink ? em.amberBlink : em.vanDark, sx * 0.85, 0.78, 2.61, 0.16, 0.18, 0.05, { castShadow: false });
    }

    // 4 Round Commuter Van Wheels (r = 0.36m) tucked cleanly in wheel wells
    for (const wz of [-1.52, 1.48]) {
      for (const sx of [-1, 1]) {
        const wg = new THREE.Group();
        wg.position.set(sx * 0.91, 0.36, wz);
        const tGeo = new THREE.CylinderGeometry(0.36, 0.36, 0.22, 20);
        tGeo.rotateZ(Math.PI / 2);
        const tire = new THREE.Mesh(tGeo, em.vanTire);
        tire.castShadow = true;
        tire.add(new THREE.LineSegments(new THREE.EdgesGeometry(tGeo, 35), em.inkLine));
        wg.add(tire);
        const rim = new THREE.Mesh(new THREE.CircleGeometry(0.25, 18), em.vanRim);
        rim.position.x = sx * 0.114;
        rim.rotation.y = sx > 0 ? Math.PI / 2 : -Math.PI / 2;
        wg.add(rim);
        g.add(wg);
      }
    }

    parent.add(g);
    return { group: g, setSlideDoorOpen };
  }

  /**
   * 2. Classic Thai Orange-and-White Highway Traffic Cone (กรวยจราจร)
   */
  function buildTrafficCone(parent, em, x, z) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    addBox(g, em, em.vanDark, 0, 0.025, 0, 0.36, 0.05, 0.36, { outline: false });
    addCyl(g, em, em.coneOrange, 0, 0.34, 0, 0.05, 0.15, 0.62, 10, { outline: true });
    addCyl(g, em, em.coneWhite,  0, 0.40, 0, 0.088, 0.112, 0.13, 10, { castShadow: false });
    parent.add(g);
    return g;
  }

  /**
   * 3. Complete Bangkok Elevated Expressway Viaduct + Sloped On-Ramp Bottleneck Mouth (S14 & S20).
   *    - Upper Expressway Deck at y = 7.6m running LEFT-TO-RIGHT along z = -15m (traffic flows freely!)
   *    - Massive fluted concrete T-Piers seated on RAISED BLACK-AND-WHITE JERSEY MEDIAN ISLANDS!
   *    - Sloped concrete On-Ramp climbing from ground-level mouth (x = -1.2, z = -3.0) up toward (-24, -15)
   *    - Bottleneck approach lanes with yellow hatched keep-clear box, yellow-black chevron split nose,
   *      orange traffic cones, overhead Thai blue/green expressway gantry signs!
   */
  function buildExpresswayBottleneck(parent, em) {
    const g = new THREE.Group();

    // A. Ground-Level Multi-Lane Wet Bangkok Arterial Approach Road (58m wide x 64m long)
    const ground = new THREE.Mesh(
      new THREE.PlaneGeometry(58, 64),
      new THREE.MeshStandardMaterial({ color: '#1b2c34', roughness: 0.56, metalness: 0.08, envMapIntensity: 0.55 })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.set(-2, 0, 2);
    ground.receiveShadow = true;
    g.add(ground);

    // Main approach arterial road strip leading north (-Z) straight into the on-ramp mouth!
    const approachRoad = new THREE.Mesh(new THREE.PlaneGeometry(13.5, 42), em.rampRoad);
    approachRoad.rotation.x = -Math.PI / 2;
    approachRoad.position.set(1.2, 0.015, 7.5);
    approachRoad.receiveShadow = true;
    g.add(approachRoad);

    // Yellow Hatched Keep-Clear Box right at the bottleneck entry mouth (x = 0.2, z = -2.2)!
    const hatch = new THREE.Mesh(new THREE.PlaneGeometry(7.2, 5.4), em.hatchBox);
    hatch.rotation.x = -Math.PI / 2;
    hatch.position.set(0.2, 0.024, -2.2);
    g.add(hatch);

    // Right sidewalk + red-white Bangkok curb along x = +8.2
    addBox(g, em, em.deck, 10.6, 0.10, 6.0, 4.8, 0.20, 44, { castShadow: false });
    for (let cz = -14; cz <= 26; cz += 1.6) {
      const isRed = Math.round(cz / 1.6) % 2 === 0;
      addBox(g, em, new THREE.MeshStandardMaterial({ color: isRed ? '#c6352e' : '#e6eeec', roughness: 0.72 }), 8.15, 0.10, cz, 0.22, 0.21, 1.58, { outline: false, castShadow: false });
    }

    // B. Elevated Bangkok Expressway Viaduct Deck (y = 7.6m, running LEFT-TO-RIGHT along z = -15m!)
    const deckY = 7.6;
    const deckZ = -15.0;
    addBox(g, em, em.pier, 0, deckY - 0.78, deckZ, 96, 1.25, 11.4);
    addBox(g, em, em.deck, 0, deckY - 0.08, deckZ, 96, 0.28, 14.2);
    // Dedicated clean 4-lane expressway deck asphalt (dashed lanes running cleanly left-to-right!)
    const upperDeckTex = makeCanvasTex(256, 256, (c, w, h) => {
      c.fillStyle = PALETTE.asphaltWet; c.fillRect(0, 0, w, h);
      c.fillStyle = '#e8c034'; c.fillRect(0, h / 2 - 5, w, 10);
      c.fillStyle = '#d8e4e2';
      for (let x = 14; x < w; x += 64) {
        c.fillRect(x, h * 0.25 - 3, 34, 6);
        c.fillRect(x, h * 0.75 - 3, 34, 6);
      }
    }, 10, 1);
    const upperAsph = new THREE.Mesh(
      new THREE.PlaneGeometry(96, 13.0),
      new THREE.MeshStandardMaterial({ map: upperDeckTex, roughness: 0.50, metalness: 0.06, envMapIntensity: 0.65 })
    );
    upperAsph.rotation.x = -Math.PI / 2;
    upperAsph.position.set(0, deckY + 0.08, deckZ);
    g.add(upperAsph);
    // Concrete parapet walls along front & back edges of upper viaduct
    addBox(g, em, em.deck, 0, deckY + 0.56, deckZ + 6.95, 96, 1.05, 0.34);
    addBox(g, em, em.deck, 0, deckY + 0.56, deckZ - 6.95, 96, 1.05, 0.34);

    // Tall Arched Galvanized Bangkok Expressway Lamps along the upper viaduct deck!
    for (let lx = -30; lx <= 30; lx += 12) {
      addCyl(g, em, em.steelPole, lx, deckY + 3.2, deckZ + 6.95, 0.08, 0.11, 5.2, 8, { castShadow: false });
      addBox(g, em, em.steelPole, lx, deckY + 5.75, deckZ + 5.95, 0.10, 0.10, 2.1, { rx: 0.15, outline: false, castShadow: false });
      addBox(g, em, em.lampGlow,  lx, deckY + 5.55, deckZ + 5.05, 0.34, 0.10, 0.52, { outline: false, castShadow: false });
    }

    // Massive Fluted Concrete Expressway T-Piers seated on RAISED BLACK-AND-WHITE JERSEY MEDIAN ISLANDS!
    for (const px of [-24, -11, 2.5, 16]) {
      addBox(g, em, em.pier, px, 0.12, deckZ, 3.8, 0.24, 5.4);
      for (let i = -2; i <= 2; i++) {
        addBox(g, em, new THREE.MeshStandardMaterial({ color: i % 2 === 0 ? '#18242a' : '#e6eeec', roughness: 0.72 }), px + i * 0.72, 0.12, deckZ + 2.72, 0.70, 0.24, 0.10, { outline: false, castShadow: false });
      }
      addBox(g, em, em.pier, px, 0.56, deckZ, 2.55, 0.68, 3.35);
      addBox(g, em, em.pier, px, 3.65, deckZ, 1.95, 5.55, 2.55);
      addBox(g, em, em.deck, px, 6.45, deckZ, 2.35, 0.92, 10.6);
    }

    // C. Sloped Concrete Expressway On-Ramp (climbing from ground mouth (-2.2, -4.8) up to elevated deck!)
    const rampG = new THREE.Group();
    rampG.position.set(-2.2, 0, -4.8);
    rampG.rotation.y = 0.52;
    const rampLen = 28.0, rampRise = 7.45;
    const rampPitch = Math.atan2(rampRise, rampLen);
    const rampSlope = new THREE.Group();
    rampSlope.position.set(0, rampRise / 2, -rampLen / 2);
    rampSlope.rotation.x = rampPitch;
    addBox(rampSlope, em, em.deck, 0, -0.35, 0, 7.6, 0.72, rampLen + 1.0);
    const rSurface = new THREE.Mesh(new THREE.PlaneGeometry(6.8, rampLen + 0.6), em.rampRoad);
    rSurface.rotation.x = -Math.PI / 2;
    rSurface.position.y = 0.04;
    rampSlope.add(rSurface);
    addBox(rampSlope, em, em.deck, -3.65, 0.52, 0, 0.36, 1.02, rampLen + 0.8);
    addBox(rampSlope, em, em.deck,  3.65, 0.52, 0, 0.36, 1.02, rampLen + 0.8);
    rampG.add(rampSlope);
    for (const rz of [-8, -16, -24]) {
      const h = (-rz / rampLen) * rampRise;
      addBox(rampG, em, em.pier, 0, h / 2, rz, 2.2, h, 1.6);
    }
    addBox(rampG, em, em.chevron,  3.95, 0.55, 1.35, 0.92, 1.08, 2.45);
    addBox(rampG, em, em.chevron, -3.95, 0.55, 1.15, 0.82, 1.08, 2.15);
    g.add(rampG);

    // D. Thai Expressway Overhead Blue & Green Gantry Signs (100% readable with generous margin!)
    const upperSignTex = makeCanvasTex(576, 160, (c, w, h) => {
      c.fillStyle = PALETTE.signBlue; c.fillRect(0, 0, w, h);
      c.strokeStyle = '#ffffff'; c.lineWidth = 8; c.strokeRect(8, 8, w - 16, h - 16);
      c.fillStyle = '#ffffff';
      c.font = 'bold 34px "Noto Sans Thai", system-ui, sans-serif';
      c.textAlign = 'center';
      c.fillText('↑ ทางด่วนพิเศษ • ดินแดง – บางนา', w / 2, 72);
      c.fillStyle = '#f5d442';
      c.font = 'bold 24px "Noto Sans Thai", sans-serif';
      c.fillText('EXPRESSWAY  •  เปิดใช้งานปกติ', w / 2, 122);
    }, 1, 1, false);
    addCyl(g, em, em.steelPole, -9.5, deckY + 3.1, deckZ + 6.8, 0.14, 0.16, 6.2, 8, { castShadow: false });
    addCyl(g, em, em.steelPole,  4.5, deckY + 3.1, deckZ + 6.8, 0.14, 0.16, 6.2, 8, { castShadow: false });
    addBox(g, em, em.steelPole, -2.5, deckY + 5.7, deckZ + 6.8, 14.4, 0.34, 0.34, { castShadow: false });
    addBox(g, em, em.vanDark,   -2.5, deckY + 5.6, deckZ + 7.05, 8.2, 2.25, 0.14, { castShadow: false });
    const uSign = new THREE.Mesh(new THREE.PlaneGeometry(7.9, 2.10), new THREE.MeshBasicMaterial({ map: upperSignTex }));
    uSign.position.set(-2.5, deckY + 5.6, deckZ + 7.14);
    g.add(uSign);

    // 2. Lower On-Ramp Entry Gantry Sign ("◄ ทางขึ้นทางด่วน • เปิดใช้งาน") right over bottleneck mouth!
    const rampSignTex = makeCanvasTex(448, 148, (c, w, h) => {
      c.fillStyle = PALETTE.signGreen; c.fillRect(0, 0, w, h);
      c.strokeStyle = '#ffffff'; c.lineWidth = 7; c.strokeRect(7, 7, w - 14, h - 14);
      c.fillStyle = '#ffffff';
      c.font = 'bold 38px "Noto Sans Thai", system-ui, sans-serif';
      c.textAlign = 'center';
      c.fillText('↖ ทางขึ้นทางด่วน', w / 2, 66);
      c.fillStyle = '#b4ffcf';
      c.font = 'bold 26px "Noto Sans Thai", sans-serif';
      c.fillText('● ช่องทางเปิดใช้งานปกติ', w / 2, 118);
    }, 1, 1, false);
    addCyl(g, em, em.steelPole, -5.6, 2.6, -4.4, 0.11, 0.13, 5.2, 8, { castShadow: false });
    addCyl(g, em, em.steelPole,  2.8, 2.6, -4.4, 0.11, 0.13, 5.2, 8, { castShadow: false });
    addBox(g, em, em.steelPole, -1.4, 4.9, -4.4, 8.8, 0.24, 0.24, { castShadow: false });
    addBox(g, em, em.vanDark,   -1.4, 4.85, -4.25, 5.2, 1.65, 0.12, { castShadow: false });
    const rSign = new THREE.Mesh(new THREE.PlaneGeometry(5.0, 1.52), new THREE.MeshBasicMaterial({ map: rampSignTex }));
    rSign.position.set(-1.4, 4.85, -4.17);
    g.add(rSign);

    // E. Bottleneck Funnel Orange Traffic Cones & Yellow-Black Split Island Chevron Post!
    const coneCoords = [
      [3.8, -3.4], [4.5, -1.4], [5.1, 0.8], [5.5, 3.0],
      [-5.2, -2.5], [-5.2, 0.0], [-5.2, 2.5],
    ];
    for (const [cx, cz] of coneCoords) buildTrafficCone(g, em, cx, cz);

    // Split-island warning chevron sign ("◄◄") on right side of ramp mouth
    const chevSignTex = makeCanvasTex(160, 160, (c, w, h) => {
      c.fillStyle = PALETTE.chevronY; c.fillRect(0, 0, w, h);
      c.strokeStyle = PALETTE.ink; c.lineWidth = 8; c.strokeRect(4, 4, w - 8, h - 8);
      c.fillStyle = '#142026';
      c.beginPath();
      c.moveTo(118, 26); c.lineTo(74, 26); c.lineTo(32, 80); c.lineTo(74, 134); c.lineTo(118, 134); c.lineTo(76, 80);
      c.closePath(); c.fill();
    }, 1, 1, false);
    addCyl(g, em, em.steelPole, 4.35, 1.15, -3.85, 0.04, 0.04, 2.3, 8, { castShadow: false });
    const cs = new THREE.Mesh(new THREE.PlaneGeometry(0.95, 0.95), new THREE.MeshBasicMaterial({ map: chevSignTex }));
    cs.position.set(4.35, 1.85, -3.80); g.add(cs);

    parent.add(g);
    return { group: g, deckY, deckZ };
  }

  global.F3ExpresswayKit = {
    PALETTE,
    createExpresswayMaterials,
    buildThaiCommuterVan,
    buildTrafficCone,
    buildExpresswayBottleneck,
  };
})(window);
