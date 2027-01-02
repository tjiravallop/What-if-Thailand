/**
 * What If Thailand · TRUE F3 3D Thai Win-Moto Stand & Motorcycle Kit (f3_win_moto_kit.js)
 *
 * Modular Bangkok sidewalk motorcycle-taxi (วินมอเตอร์ไซค์รับจ้าง) 3D prop kit styled to
 * blend seamlessly with f3_taxi_street_kit.js & T30 (Phrom Phong Sidewalk Win-Moto Stand):
 * - Sleek curved Thai underbone scooter (Honda Wave-style Bezier profile, spoked round wheels,
 *   wire front basket, chrome exhaust, mirrors, blank yellow commercial plate — compliance-clean!)
 * - Sidewalk Win-Moto shelter canopy (striped awning, warm bulb, orange-white Thai fare board,
 *   waiting bench, hanging spare orange win-vests, BTS entrance stair bay)
 * - Hero 3D open-face Thai passenger helmet with tinted visor & dangling chin-strap (S19)
 * - Auto-calibrated Rig F standee helper with Thai orange win-moto vest (#14) & G03 yellow-tape lanyard
 */
(function (global) {
  'use strict';

  const PALETTE = {
    ink:        '#102026',
    winOrange:  '#f26a1b',
    winReflect: '#dff24b',
    motoRed:    '#c93832',
    motoBlue:   '#28648f',
    motoWhite:  '#dde8e6',
    motoDark:   '#1a2c34',
    chrome:     '#b8d0d6',
    awningBlue: '#235c82',
    awningOrg:  '#df6a26',
    woodBench:  '#6e503b',
    helmetNavy: '#213f52',
  };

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

  function createWinMaterials() {
    const inkLine = new THREE.LineBasicMaterial({ color: PALETTE.ink });
    const f3 = (color, opts = {}) => new THREE.MeshStandardMaterial({
      color,
      roughness: opts.roughness ?? 0.78,
      metalness: opts.metalness ?? 0.06,
      envMapIntensity: opts.envMapIntensity ?? 0.35,
      ...opts,
    });

    // Iconic Bangkok Win-Moto Striped Tarp Canopy (ผ้าใบกันสาดวินลายฟ้า-ขาว-ส้ม)
    const canopyTex = makeCanvasTex(256, 256, (g, w, h) => {
      const cols = [PALETTE.awningBlue, '#e6efee', PALETTE.awningOrg, '#e6efee'];
      for (let i = 0; i < 8; i++) {
        g.fillStyle = cols[i % cols.length];
        g.fillRect(i * 32, 0, 32, h);
        g.strokeStyle = PALETTE.ink; g.lineWidth = 2;
        g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32, h); g.stroke();
      }
      const gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, 'rgba(255,255,255,0.12)');
      gr.addColorStop(1, 'rgba(16,32,38,0.28)');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
    }, 2, 1);

    // Wire-mesh front motorbike basket texture
    const basketTex = makeCanvasTex(128, 128, (g, w, h) => {
      g.clearRect(0, 0, w, h);
      g.strokeStyle = '#14242b'; g.lineWidth = 5;
      for (let i = 0; i <= w; i += 16) {
        g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke();
        g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke();
      }
    }, 1, 1);

    // Spoked motorbike wheel hub texture
    const spokeTex = makeCanvasTex(256, 256, (g, w, h) => {
      const cx = w / 2, cy = h / 2;
      g.fillStyle = '#1a2c34'; g.beginPath(); g.arc(cx, cy, 122, 0, Math.PI * 2); g.fill();
      g.strokeStyle = '#9bb8c0'; g.lineWidth = 10;
      g.beginPath(); g.arc(cx, cy, 108, 0, Math.PI * 2); g.stroke();
      g.lineWidth = 4;
      for (let i = 0; i < 12; i++) {
        const a = (i / 12) * Math.PI * 2;
        g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx + Math.cos(a) * 106, cy + Math.sin(a) * 106); g.stroke();
      }
      g.fillStyle = '#b4ccd2'; g.beginPath(); g.arc(cx, cy, 24, 0, Math.PI * 2); g.fill();
      g.strokeStyle = PALETTE.ink; g.lineWidth = 4; g.stroke();
    }, 1, 1, false);

    return {
      inkLine,
      motoRed:    f3(PALETTE.motoRed,   { roughness: 0.42, metalness: 0.14, envMapIntensity: 0.85 }),
      motoBlue:   f3(PALETTE.motoBlue,  { roughness: 0.44, metalness: 0.14, envMapIntensity: 0.85 }),
      motoWhite:  f3(PALETTE.motoWhite, { roughness: 0.46, metalness: 0.10, envMapIntensity: 0.75 }),
      motoDark:   f3(PALETTE.motoDark,  { roughness: 0.82, metalness: 0.08 }),
      seatVinyl:  f3('#16242b',         { roughness: 0.72, metalness: 0.05 }),
      chrome:     f3(PALETTE.chrome,    { roughness: 0.25, metalness: 0.72, envMapIntensity: 1.55 }),
      tire:       f3('#162228',         { roughness: 0.90, metalness: 0.02 }),
      spokeRim:   f3('#ffffff',         { map: spokeTex, roughness: 0.35, metalness: 0.55 }),
      basket:     new THREE.MeshStandardMaterial({ map: basketTex, transparent: true, alphaTest: 0.2, side: THREE.DoubleSide, roughness: 0.7 }),
      plateYellow:f3('#f0c638',         { roughness: 0.55 }),
      headlight:  new THREE.MeshBasicMaterial({ color: '#fff3c4' }),
      taillight:  new THREE.MeshBasicMaterial({ color: '#ff3b30' }),
      winOrange:  f3(PALETTE.winOrange, { roughness: 0.75 }),
      winReflect: new THREE.MeshBasicMaterial({ color: PALETTE.winReflect }),
      canopy:     f3('#ffffff',         { map: canopyTex, roughness: 0.82, side: THREE.DoubleSide }),
      steelPole:  f3('#34525c',         { roughness: 0.62, metalness: 0.35 }),
      woodBench:  f3(PALETTE.woodBench, { roughness: 0.84 }),
      helmetNavy: f3(PALETTE.helmetNavy,{ roughness: 0.38, metalness: 0.12, envMapIntensity: 0.95 }),
      visorTint:  f3('#122229',         { roughness: 0.15, transparent: true, opacity: 0.78, envMapIntensity: 1.4 }),
      bulbGlow:   new THREE.MeshBasicMaterial({ color: '#ffebb0' }),
    };
  }

  function addBox(parent, wm, mat, x, y, z, w, h, d, opts = {}) {
    const geo = new THREE.BoxGeometry(w, h, d);
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    if (opts.rx) m.rotation.x = opts.rx;
    if (opts.ry) m.rotation.y = opts.ry;
    if (opts.rz) m.rotation.z = opts.rz;
    m.castShadow = opts.castShadow ?? true;
    m.receiveShadow = opts.receiveShadow ?? true;
    if (opts.outline !== false) {
      m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, opts.threshold ?? 28), wm.inkLine));
    }
    parent.add(m);
    return m;
  }

  /**
   * 1. Sleek Curved Thai Underbone Win-Moto Scooter (Honda Wave-style Bezier profile — NO boxy bricks!).
   *    Length ~1.88m, Seat Height 0.77m, Handlebar Height 1.05m (exact real-world Thai 110cc scooter!).
   */
  function buildThaiMotorbike(parent, wm, { x = 0, z = 0, rotY = 0, color = 'red', withHelmet = false } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;

    const bodyMat = color === 'blue' ? wm.motoBlue : (color === 'white' ? wm.motoWhite : wm.motoRed);

    // 1. Round spoked front & rear wheels (radius 0.28m, width 0.095m)
    function addMotoWheel(wz) {
      const wg = new THREE.Group();
      wg.position.set(0, 0.28, wz);
      const tGeo = new THREE.CylinderGeometry(0.28, 0.28, 0.095, 20);
      tGeo.rotateZ(Math.PI / 2);
      const tire = new THREE.Mesh(tGeo, wm.tire);
      tire.castShadow = true;
      tire.add(new THREE.LineSegments(new THREE.EdgesGeometry(tGeo, 35), wm.inkLine));
      wg.add(tire);
      for (const sx of [-1, 1]) {
        const rim = new THREE.Mesh(new THREE.CircleGeometry(0.20, 18), wm.spokeRim);
        rim.position.x = sx * 0.050;
        rim.rotation.y = sx > 0 ? Math.PI / 2 : -Math.PI / 2;
        wg.add(rim);
      }
      g.add(wg);
    }
    addMotoWheel(-0.62); // front wheel
    addMotoWheel( 0.60); // rear wheel

    // 2. Curved Underbone Scooter Body Silhouette (ExtrudeGeometry + Bezier curves!)
    // Shape X maps to +Z via rotateY(-PI/2): Front = -0.82, Rear = +0.86
    const bodyShape = new THREE.Shape();
    bodyShape.moveTo(-0.74, 0.56);
    bodyShape.quadraticCurveTo(-0.66, 0.88, -0.44, 0.96); // front fairing nose up to steering head
    bodyShape.lineTo(-0.34, 0.96);
    bodyShape.quadraticCurveTo(-0.38, 0.68, -0.22, 0.48); // step-through leg shield curve
    bodyShape.lineTo( 0.06, 0.54);
    bodyShape.quadraticCurveTo( 0.44, 0.68,  0.84, 0.78); // sleek swept rear tail cowling
    bodyShape.lineTo( 0.76, 0.60);
    bodyShape.quadraticCurveTo( 0.34, 0.48, -0.02, 0.34); // under-chassis belly
    bodyShape.lineTo(-0.32, 0.34);
    bodyShape.quadraticCurveTo(-0.56, 0.42, -0.74, 0.56);
    bodyShape.closePath();

    const bodyGeo = new THREE.ExtrudeGeometry(bodyShape, {
      depth: 0.24, bevelEnabled: true, bevelThickness: 0.035, bevelSize: 0.030, bevelSegments: 2, curveSegments: 12,
    });
    bodyGeo.translate(0, 0, -0.12);
    bodyGeo.rotateY(-Math.PI / 2);
    const bodyMesh = new THREE.Mesh(bodyGeo, bodyMat);
    bodyMesh.castShadow = true;
    bodyMesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(bodyGeo, 34), wm.inkLine));
    g.add(bodyMesh);

    // Front flared leg-shield wings (left/right aerodynamic fairing) + front mudguard over front wheel
    addBox(g, wm, bodyMat, -0.16, 0.66, -0.44, 0.06, 0.38, 0.24, { ry:  0.22, rx: -0.22 });
    addBox(g, wm, bodyMat,  0.16, 0.66, -0.44, 0.06, 0.38, 0.24, { ry: -0.22, rx: -0.22 });
    addBox(g, wm, bodyMat,  0.00, 0.58, -0.64, 0.14, 0.06, 0.34, { rx: 0.28 });

    // 3. Sculpted Curved Two-Up Passenger Seat (เบาะรถมอเตอร์ไซค์ยาว) + Chrome Rear Grab Rail
    const seatShape = new THREE.Shape();
    seatShape.moveTo(-0.16, 0.60);
    seatShape.quadraticCurveTo( 0.10, 0.72,  0.34, 0.76);
    seatShape.quadraticCurveTo( 0.62, 0.80,  0.78, 0.78);
    seatShape.lineTo( 0.76, 0.69);
    seatShape.lineTo(-0.14, 0.54);
    seatShape.closePath();
    const seatGeo = new THREE.ExtrudeGeometry(seatShape, {
      depth: 0.26, bevelEnabled: true, bevelThickness: 0.025, bevelSize: 0.022, bevelSegments: 2, curveSegments: 10,
    });
    seatGeo.translate(0, 0, -0.13);
    seatGeo.rotateY(-Math.PI / 2);
    const seatMesh = new THREE.Mesh(seatGeo, wm.seatVinyl);
    seatMesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(seatGeo, 35), wm.inkLine));
    g.add(seatMesh);
    addBox(g, wm, wm.chrome, 0, 0.80, 0.84, 0.26, 0.03, 0.10);

    // 4. Front Fork Tubes, Steering Headlight Cowl, Handlebars & Side Mirrors
    for (const sx of [-0.08, 0.08]) {
      addBox(g, wm, wm.chrome, sx, 0.54, -0.54, 0.032, 0.62, 0.032, { rx: -0.34, outline: false });
      // Rear twin shock springs
      addBox(g, wm, wm.chrome, sx * 1.45, 0.44, 0.54, 0.030, 0.34, 0.030, { rx: 0.22, outline: false });
    }
    // Steering cowl + glowing headlight
    addBox(g, wm, bodyMat, 0, 1.00, -0.44, 0.34, 0.14, 0.18, { rx: -0.18 });
    addBox(g, wm, wm.headlight, 0, 1.00, -0.535, 0.22, 0.09, 0.02, { outline: true, castShadow: false });
    // Handlebar grips + side mirrors
    addBox(g, wm, wm.motoDark, 0, 1.01, -0.40, 0.68, 0.035, 0.04, { outline: false });
    for (const sx of [-1, 1]) {
      addBox(g, wm, wm.chrome, sx * 0.22, 1.12, -0.40, 0.014, 0.18, 0.014, { rz: -sx * 0.30, outline: false });
      addBox(g, wm, wm.motoDark, sx * 0.28, 1.21, -0.40, 0.11, 0.065, 0.025);
    }

    // 5. Iconic Thai Front Wire Basket (ตะกร้าหน้ามอเตอร์ไซค์วิน!)
    const bk = new THREE.Group();
    bk.position.set(0, 0.78, -0.66);
    const bSides = [
      [0, 0, -0.11, 0.28, 0.20, 0],
      [0, 0,  0.11, 0.28, 0.20, 0],
      [-0.14, 0, 0, 0.22, 0.20, Math.PI / 2],
      [ 0.14, 0, 0, 0.22, 0.20, Math.PI / 2],
    ];
    for (const [bx, by, bz, bw, bh, ry] of bSides) {
      const p = new THREE.Mesh(new THREE.PlaneGeometry(bw, bh), wm.basket);
      p.position.set(bx, by, bz); p.rotation.y = ry; bk.add(p);
    }
    addBox(bk, wm, wm.motoDark, 0, 0.10, 0, 0.29, 0.02, 0.23, { outline: false, castShadow: false });
    g.add(bk);

    // 6. Chrome Exhaust Pipe, Engine Crankcase, Rear Taillight & Blank Yellow Commercial Plate (ป้ายเหลืองวิน!)
    addBox(g, wm, wm.motoDark, 0, 0.32, 0.04, 0.24, 0.22, 0.38, { outline: true });
    const exhGeo = new THREE.CylinderGeometry(0.042, 0.030, 0.78, 10);
    exhGeo.rotateX(Math.PI / 2 - 0.18);
    const exh = new THREE.Mesh(exhGeo, wm.chrome);
    exh.position.set(0.16, 0.32, 0.36);
    exh.add(new THREE.LineSegments(new THREE.EdgesGeometry(exhGeo, 35), wm.inkLine));
    g.add(exh);
    // Rear mudguard, red taillight, blank yellow plate
    addBox(g, wm, wm.taillight, 0, 0.74, 0.86, 0.18, 0.075, 0.03, { outline: true, castShadow: false });
    addBox(g, wm, wm.motoDark, 0, 0.56, 0.84, 0.16, 0.24, 0.03, { rx: 0.28, outline: false });
    addBox(g, wm, wm.plateYellow, 0, 0.56, 0.865, 0.17, 0.13, 0.015, { rx: 0.28 });

    // Optional spare passenger helmet resting on right mirror/seat
    if (withHelmet) {
      buildHelmetProp(g, wm, { x: 0.0, y: 0.82, z: 0.48, scale: 0.92 });
    }

    parent.add(g);
    return g;
  }

  /**
   * 2. Hero 3D Open-Face Thai Win-Moto Passenger Helmet (หมวกกันน็อกวินมีสายรัดคาง — S19 hero prop!).
   */
  function buildHelmetProp(parent, wm, { x = 0, y = 0, z = 0, rotY = 0, rotZ = 0, scale = 1.0 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    g.rotation.set(0, rotY, rotZ);
    g.scale.setScalar(scale);

    // Rounded helmet shell dome + lower cheek guards
    const domeGeo = new THREE.SphereGeometry(0.135, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.65);
    const dome = new THREE.Mesh(domeGeo, wm.helmetNavy);
    dome.position.y = 0.08;
    dome.castShadow = true;
    g.add(dome);
    // Crisp white center racing stripe + rubber bottom rim
    const rimGeo = new THREE.TorusGeometry(0.125, 0.012, 8, 20);
    rimGeo.rotateX(Math.PI / 2);
    const rim = new THREE.Mesh(rimGeo, wm.motoDark);
    rim.position.y = 0.025;
    g.add(rim);
    // Tinted flip-down clear/dark visor
    const visorGeo = new THREE.CylinderGeometry(0.138, 0.138, 0.085, 16, 1, true, -Math.PI * 0.42, Math.PI * 0.84);
    const visor = new THREE.Mesh(visorGeo, wm.visorTint);
    visor.position.set(0, 0.085, 0.008);
    g.add(visor);
    // Dangling chin-strap & buckle hanging beneath helmet (EP002 S19 beat: "สายรัดแกว่งกระทบเปลือกหมวก"!)
    addBox(g, wm, wm.motoDark, -0.09, -0.055, 0.02, 0.018, 0.12, 0.008, { rz: 0.18, outline: false, castShadow: false });
    addBox(g, wm, wm.motoDark,  0.09, -0.055, 0.02, 0.018, 0.12, 0.008, { rz: -0.22, outline: false, castShadow: false });
    addBox(g, wm, wm.motoRed,   0.105, -0.115, 0.02, 0.026, 0.028, 0.014, { outline: false, castShadow: false });

    parent.add(g);
    return g;
  }

  /**
   * 3. Iconic Bangkok Sidewalk Win-Moto Shelter Stand (ซุ้มคิววินมอเตอร์ไซค์พร้อมพงษ์ — S15–S19).
   *    Tucked cleanly along shophouse side (x = 7.45, depth 1.60m -> front post x = 6.65) leaving wide unobstructed sidewalk!
   */
  function buildWinMotoStand(parent, wm, { x = 7.45, y = 0.16, z = -0.95 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, y, z);

    // Tubular steel canopy shelter frame (1.60m deep x 4.4m long x 2.55m high)
    for (const px of [-0.78, 0.78]) {
      for (const pz of [-2.05, 2.05]) {
        addBox(g, wm, wm.steelPole, px, 1.28, pz, 0.070, 2.56, 0.070);
      }
    }
    addBox(g, wm, wm.steelPole, -0.78, 2.52, 0, 0.065, 0.065, 4.18, { castShadow: false });
    addBox(g, wm, wm.steelPole,  0.78, 2.52, 0, 0.065, 0.065, 4.18, { castShadow: false });
    // Angled striped Thai tarp awning canopy overhanging sidewalk gently
    const roof = new THREE.Mesh(new THREE.BoxGeometry(2.15, 0.06, 4.55), wm.canopy);
    roof.position.set(-0.18, 2.58, 0);
    roof.rotation.z = 0.14;
    roof.add(new THREE.LineSegments(new THREE.EdgesGeometry(roof.geometry, 25), wm.inkLine));
    g.add(roof);

    // Hanging warm tungsten light bulb under shelter
    addBox(g, wm, wm.motoDark, -0.20, 2.38, 0.0, 0.02, 0.30, 0.02, { outline: false, castShadow: false });
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.065, 10, 10), wm.bulbGlow);
    bulb.position.set(-0.20, 2.20, 0.0);
    g.add(bulb);
    const shelterLight = new THREE.PointLight(0xffcb78, 2.6, 8.5, 1.5);
    shelterLight.position.set(-0.35, 2.12, 0.0);
    g.add(shelterLight);

    // Official Thai Orange-White Win-Moto Fare Board ("วินรับจ้าง • ปากซอยพร้อมพงษ์" — clearly readable facing +Z & -X!)
    const fareTex = makeCanvasTex(320, 420, (ctx, w, h) => {
      ctx.fillStyle = '#f5f4ec'; ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = PALETTE.winOrange; ctx.fillRect(0, 0, w, 92);
      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 34px "Noto Sans Thai", system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('วินรับจ้าง', w / 2, 44);
      ctx.font = 'bold 24px "Noto Sans Thai", system-ui, sans-serif';
      ctx.fillText('ปากซอยพร้อมพงษ์', w / 2, 78);
      const rows = [
        ['ปากซอย', '15 บ.'],
        ['BTS พร้อมพงษ์', '20 บ.'],
        ['กลางซอย', '25 บ.'],
        ['แยกอโศก', '35 บ.'],
        ['โรงพยาบาล', '40 บ.'],
        ['นอกเส้นทาง', 'ตกลงราคา'],
      ];
      ctx.textAlign = 'left';
      rows.forEach((r, idx) => {
        const ry = 136 + idx * 44;
        if (idx % 2 === 1) {
          ctx.fillStyle = 'rgba(242, 106, 27, 0.10)';
          ctx.fillRect(14, ry - 28, w - 28, 38);
        }
        ctx.fillStyle = '#14262e';
        ctx.font = 'bold 22px "Noto Sans Thai", sans-serif';
        ctx.fillText(r[0], 22, ry);
        ctx.textAlign = 'right';
        ctx.fillStyle = idx === 4 ? '#c93832' : '#1b5064';
        ctx.fillText(r[1], w - 22, ry);
        ctx.textAlign = 'left';
      });
      ctx.strokeStyle = PALETTE.ink; ctx.lineWidth = 8; ctx.strokeRect(4, 4, w - 8, h - 8);
    }, 1, 1, false);
    addBox(g, wm, wm.steelPole, -0.78, 1.56, -1.96, 0.72, 0.96, 0.06, { castShadow: false });
    const fbF = new THREE.Mesh(new THREE.PlaneGeometry(0.68, 0.90), new THREE.MeshBasicMaterial({ map: fareTex }));
    fbF.position.set(-0.78, 1.56, -1.925); g.add(fbF);
    const fbB = new THREE.Mesh(new THREE.PlaneGeometry(0.68, 0.90), new THREE.MeshBasicMaterial({ map: fareTex }));
    fbB.position.set(-0.78, 1.56, -1.995); fbB.rotation.y = Math.PI; g.add(fbB);

    // Classic Thai Sidewalk Wooden Waiting Bench (ม้านั่งรอคิววิน)
    addBox(g, wm, wm.woodBench, 0.35, 0.44, 0.15, 0.42, 0.06, 2.55);
    addBox(g, wm, wm.steelPole, 0.35, 0.22, -0.95, 0.36, 0.44, 0.06);
    addBox(g, wm, wm.steelPole, 0.35, 0.22,  1.25, 0.36, 0.44, 0.06);

    // Hanging Spare Orange Win-Moto Vests Rack on rear post
    addBox(g, wm, wm.steelPole, 0.62, 1.72, -1.55, 0.04, 0.04, 0.72, { outline: false });
    for (const vz of [-1.72, -1.42]) {
      addBox(g, wm, wm.winOrange, 0.60, 1.44, vz, 0.05, 0.46, 0.24);
      addBox(g, wm, wm.winReflect, 0.57, 1.48, vz, 0.015, 0.05, 0.24, { outline: false, castShadow: false });
    }

    // Green Bangkok Municipal Sidewalk Trash Bin
    addBox(g, wm, new THREE.MeshStandardMaterial({ color: '#277a58', roughness: 0.7 }), 0.45, 0.42, 1.85, 0.44, 0.84, 0.44);
    addBox(g, wm, wm.motoDark, 0.45, 0.86, 1.85, 0.46, 0.06, 0.46, { outline: false });

    parent.add(g);
    return { group: g, shelterLight };
  }

  /**
   * 4. Auto-Calibrated Rig F Standee with Fitted Thai Orange Win-Moto Vest (#14), G03 Yellow-Tape Lanyard,
   *    and optional 2-bone arm IK (reach) without touching motion.js!
   */
  function createWinStandee(scene, pairId, realHeightM = 1.65, opts = {}) {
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
    if (opts.dim) mat.color.set('#b4ccd4');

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
      gr.addColorStop(0, 'rgba(16,32,38,0.48)');
      gr.addColorStop(0.55, 'rgba(16,32,38,0.18)');
      gr.addColorStop(1, 'rgba(16,32,38,0)');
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
        const b = Math.sqrt(Math.max(0, 38 * 38 - (d / 2) * (d / 2))) * (r.bend ?? 0.6);
        l.hand[0] = tx; l.hand[1] = ty;
        l.elbow[0] = l.sh[0] + dx * 0.5 - (dy * b) / d;
        l.elbow[1] = l.sh[1] + dy * 0.5 + (dx * b) / d;
        l.layer = 1000;
      }
    }

    function drawOverlays(g, p, angleDeg) {
      const nk = p.neck || [0, -172];
      const nx = nk[0], ny = nk[1];
      const isBack = (angleDeg >= 135 && angleDeg <= 225);

      // A. G03 Signature Yellow-Tape Lanyard
      if (opts.lanyard) {
        g.save();
        g.lineCap = 'round';
        if (!isBack) {
          g.strokeStyle = '#f4c41c';
          g.lineWidth = 4.0;
          g.beginPath();
          g.moveTo(nx - 10, ny + 4);
          g.lineTo(nx, ny + 42);
          g.lineTo(nx + 10, ny + 4);
          g.stroke();
          g.fillStyle = '#eef8f7';
          g.strokeStyle = PALETTE.ink;
          g.lineWidth = 1.6;
          g.fillRect(nx - 7, ny + 40, 14, 18);
          g.strokeRect(nx - 7, ny + 40, 14, 18);
          g.fillStyle = '#ffd22e';
          g.fillRect(nx - 9, ny + 36, 18, 6);
          g.strokeRect(nx - 9, ny + 36, 18, 6);
        } else {
          g.strokeStyle = '#f4c41c';
          g.lineWidth = 4.4;
          g.beginPath();
          g.moveTo(nx - 12, ny + 5);
          g.quadraticCurveTo(nx, ny + 15, nx + 12, ny + 5);
          g.stroke();
          g.strokeStyle = PALETTE.ink; g.lineWidth = 1.1; g.stroke();
        }
        g.restore();
      }

      // B. Fitted Thai Orange Win-Moto Rider Vest hugging actual Rig F shoulders & waist!
      if (opts.winVest) {
        const s0 = (p.arms && p.arms[0] && p.arms[0].sh) || [nx - 16, ny + 10];
        const s1 = (p.arms && p.arms[1] && p.arms[1].sh) || [nx + 16, ny + 10];
        const shL = Math.min(s0[0], s1[0]), shR = Math.max(s0[0], s1[0]);
        const cx = (shL + shR) / 2;
        const halfW = Math.max(12, Math.min(18, (shR - shL) * 0.56));
        const topY = ny + 5;
        const botY = ny + 58;
        g.save();
        g.fillStyle = PALETTE.winOrange;
        g.strokeStyle = PALETTE.ink;
        g.lineWidth = 1.8;
        g.beginPath();
        // Tailored sleeveless V-neck vest contour
        g.moveTo(cx - halfW * 0.85, topY);
        g.lineTo(cx - 5, topY);
        g.lineTo(cx, isBack ? topY + 4 : topY + 15);
        g.lineTo(cx + 5, topY);
        g.lineTo(cx + halfW * 0.85, topY);
        g.quadraticCurveTo(cx + halfW * 0.65, topY + 16, cx + halfW * 0.96, topY + 24); // right armhole scoop
        g.lineTo(cx + halfW * 0.88, botY);
        g.lineTo(cx - halfW * 0.88, botY);
        g.lineTo(cx - halfW * 0.96, topY + 24);
        g.quadraticCurveTo(cx - halfW * 0.65, topY + 16, cx - halfW * 0.85, topY); // left armhole scoop
        g.closePath();
        g.fill();
        g.stroke();
        // Reflective lime-yellow safety band across waist + clean rider number patch
        g.fillStyle = PALETTE.winReflect;
        g.fillRect(cx - halfW * 0.86, botY - 16, halfW * 1.72, 6);
        g.fillStyle = '#ffffff';
        g.fillRect(cx - 9.5, topY + 18, 19, 14);
        g.strokeStyle = PALETTE.ink; g.lineWidth = 1.2;
        g.strokeRect(cx - 9.5, topY + 18, 19, 14);
        g.fillStyle = '#102026';
        g.font = 'bold 11px monospace';
        g.textAlign = 'center';
        g.fillText(opts.vestNum || '14', cx, topY + 29);
        g.restore();
      }
    }

    function draw(angleDeg, u = 0, motion = 'walk', armReach = null) {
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
      drawOverlays(ctx, p, angleDeg);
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
        mesh.visible = visible;
        ao.visible = visible && yExtra <= 0.20;
        mesh.position.set(x, yGroundOffset + yExtra, z);
        ao.position.set(x, 0.015 + Math.max(0, yExtra), z);
      },
      faceCamera(cam) {
        if (!mesh.visible) return;
        mesh.rotation.y = Math.atan2(cam.position.x - mesh.position.x, cam.position.z - mesh.position.z);
      },
    };
  }

  global.F3WinMotoKit = {
    PALETTE,
    createWinMaterials,
    buildThaiMotorbike,
    buildHelmetProp,
    buildWinMotoStand,
    createWinStandee,
  };
})(window);
