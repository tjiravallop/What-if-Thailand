/**
 * What If Thailand · TRUE F3 3D Thai Win-Moto Stand & Motorcycle Kit (f3_win_moto_kit.js)
 *
 * Modular Bangkok sidewalk motorcycle-taxi (วินมอเตอร์ไซค์รับจ้าง) 3D prop kit styled to
 * blend seamlessly with f3_taxi_street_kit.js & T30 (Phrom Phong Sidewalk Win-Moto Stand):
 * - Sleek Honda Wave 110i-proportioned Thai underbone scooter (706mm width x 1919mm length x
 *   1083mm height, seat 755mm, skinny 17" spoked wheels, two-tone dark matte inner leg-shield +
 *   curved outer fairing, tapered tail with red/amber taillight cluster, tubular chrome U-grab rail,
 *   black muffler with chrome heat shield, side kickstand, open tapered front wire basket, blank
 *   yellow commercial plate — compliance-clean!)
 * - Authentic Bangkok sidewalk win-moto stand (striped awning + rolled rain flap, warm bulb,
 *   official Bangkok white-and-orange freestanding fare signboard, red/blue Thai plastic stools,
 *   wooden bench, queue pegboard, spare hanging vests, red ice cooler jug, municipal trash bin)
 * - Hero 3D open-face Thai passenger helmet with tinted visor & dangling chin-strap (S19)
 * - Auto-calibrated Rig F standee helper — uses NATIVE Rig F 07/07A & 07/07B win-moto outfits
 *   (ZERO painted vest overlays!) + proportionate G03 yellow-tape lanyard + optional 2-bone arm IK.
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
    matteInner: '#18262d',
    chrome:     '#bdd6dc',
    awningBlue: '#235c82',
    awningOrg:  '#df6a26',
    woodBench:  '#6e503b',
    stoolRed:   '#c93c34',
    stoolBlue:  '#26689c',
    coolerRed:  '#d44438',
    helmetNavy: '#213f52',
    amberLight: '#f5a623',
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
      gr.addColorStop(1, 'rgba(16,32,38,0.32)');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
    }, 2, 1);

    // Subtle brushed graphic stripe texture for Honda Wave outer fairings (no brand logos!)
    function makeFairingTex(baseHex, stripeHex) {
      return makeCanvasTex(256, 128, (g, w, h) => {
        g.fillStyle = baseHex; g.fillRect(0, 0, w, h);
        g.fillStyle = stripeHex;
        g.beginPath();
        g.moveTo(20, h * 0.72);
        g.lineTo(w - 18, h * 0.36);
        g.lineTo(w - 18, h * 0.50);
        g.lineTo(20, h * 0.84);
        g.closePath();
        g.fill();
        g.fillStyle = 'rgba(255,255,255,0.14)';
        g.fillRect(0, 0, w, h * 0.20);
        g.fillStyle = 'rgba(16,32,38,0.18)';
        g.fillRect(0, h * 0.82, w, h * 0.18);
      }, 1, 1, false);
    }

    // Open wire-mesh front motorbike basket texture (ตะกร้าเหล็กดำโปร่ง)
    const basketTex = makeCanvasTex(128, 128, (g, w, h) => {
      g.clearRect(0, 0, w, h);
      g.strokeStyle = '#122128'; g.lineWidth = 5;
      for (let i = 0; i <= w; i += 16) {
        g.beginPath(); g.moveTo(i, 0); g.lineTo(i, h); g.stroke();
        g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke();
      }
      g.strokeStyle = '#2d4752'; g.lineWidth = 2;
      g.strokeRect(2, 2, w - 4, h - 4);
    }, 1, 1);

    // Skinny 17-inch Honda Wave spoked wheel hub texture (transparent between spokes!)
    const spokeTex = makeCanvasTex(256, 256, (g, w, h) => {
      g.clearRect(0, 0, w, h);
      const cx = w / 2, cy = h / 2;
      // Outer chrome rim ring
      g.strokeStyle = '#bfd8de'; g.lineWidth = 11;
      g.beginPath(); g.arc(cx, cy, 114, 0, Math.PI * 2); g.stroke();
      g.strokeStyle = PALETTE.ink; g.lineWidth = 3;
      g.beginPath(); g.arc(cx, cy, 120, 0, Math.PI * 2); g.stroke();
      g.beginPath(); g.arc(cx, cy, 108, 0, Math.PI * 2); g.stroke();
      // 18 thin crisp metal spokes
      g.strokeStyle = '#a4c2ca'; g.lineWidth = 2.6;
      for (let i = 0; i < 18; i++) {
        const a = (i / 18) * Math.PI * 2;
        g.beginPath();
        g.moveTo(cx + Math.cos(a) * 26, cy + Math.sin(a) * 26);
        g.lineTo(cx + Math.cos(a + 0.14) * 108, cy + Math.sin(a + 0.14) * 108);
        g.stroke();
      }
      // Brake disc / drum center hub
      g.fillStyle = '#92aeb6';
      g.beginPath(); g.arc(cx, cy, 34, 0, Math.PI * 2); g.fill();
      g.strokeStyle = PALETTE.ink; g.lineWidth = 3.5; g.stroke();
      g.fillStyle = '#243a44';
      g.beginPath(); g.arc(cx, cy, 14, 0, Math.PI * 2); g.fill();
    }, 1, 1, false);

    // Subtle ribbed vinyl seat texture
    const seatTex = makeCanvasTex(128, 128, (g, w, h) => {
      g.fillStyle = '#17252c'; g.fillRect(0, 0, w, h);
      g.strokeStyle = 'rgba(255,255,255,0.06)'; g.lineWidth = 2;
      for (let y = 8; y < h; y += 12) {
        g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke();
      }
    }, 1, 2);

    // Speedometer / instrument cluster texture on rear of steering cowl
    const dashTex = makeCanvasTex(128, 64, (g, w, h) => {
      g.fillStyle = '#15232a'; g.fillRect(0, 0, w, h);
      g.fillStyle = '#243b45'; g.beginPath(); g.arc(64, 34, 24, Math.PI, 0); g.fill();
      g.strokeStyle = '#9ad8d4'; g.lineWidth = 3;
      g.beginPath(); g.arc(64, 34, 19, Math.PI * 1.1, -Math.PI * 0.1); g.stroke();
      g.fillStyle = '#4ad888'; g.fillRect(22, 24, 12, 10); // neutral N indicator
      g.fillStyle = '#f0c638'; g.fillRect(94, 24, 14, 10); // fuel gauge
    }, 1, 1, false);

    return {
      inkLine,
      motoRed:    f3('#ffffff',         { map: makeFairingTex(PALETTE.motoRed, '#1c2b33'),   roughness: 0.40, metalness: 0.16, envMapIntensity: 0.90 }),
      motoBlue:   f3('#ffffff',         { map: makeFairingTex(PALETTE.motoBlue, '#dce8e8'),  roughness: 0.42, metalness: 0.16, envMapIntensity: 0.90 }),
      motoWhite:  f3('#ffffff',         { map: makeFairingTex(PALETTE.motoWhite, '#c93832'), roughness: 0.44, metalness: 0.12, envMapIntensity: 0.80 }),
      motoRedSolid:  f3(PALETTE.motoRed,   { roughness: 0.42, metalness: 0.15, envMapIntensity: 0.85 }),
      motoBlueSolid: f3(PALETTE.motoBlue,  { roughness: 0.44, metalness: 0.15, envMapIntensity: 0.85 }),
      motoWhiteSolid:f3(PALETTE.motoWhite, { roughness: 0.46, metalness: 0.10, envMapIntensity: 0.78 }),
      motoDark:   f3(PALETTE.motoDark,  { roughness: 0.82, metalness: 0.08 }),
      matteInner: f3(PALETTE.matteInner,{ roughness: 0.88, metalness: 0.04 }),
      seatVinyl:  f3('#ffffff',         { map: seatTex, roughness: 0.70, metalness: 0.05 }),
      chrome:     f3(PALETTE.chrome,    { roughness: 0.22, metalness: 0.78, envMapIntensity: 1.65 }),
      tire:       f3('#152127',         { roughness: 0.90, metalness: 0.02 }),
      spokeRim:   new THREE.MeshStandardMaterial({ map: spokeTex, transparent: true, alphaTest: 0.25, side: THREE.DoubleSide, roughness: 0.30, metalness: 0.62 }),
      basket:     new THREE.MeshStandardMaterial({ map: basketTex, transparent: true, alphaTest: 0.20, side: THREE.DoubleSide, roughness: 0.68 }),
      dash:       new THREE.MeshBasicMaterial({ map: dashTex }),
      plateYellow:f3('#f0c638',         { roughness: 0.52 }),
      headlight:  new THREE.MeshBasicMaterial({ color: '#fff5cc' }),
      taillight:  new THREE.MeshBasicMaterial({ color: '#ff3b30' }),
      amberLight: new THREE.MeshBasicMaterial({ color: PALETTE.amberLight }),
      winOrange:  f3(PALETTE.winOrange, { roughness: 0.75 }),
      winReflect: new THREE.MeshBasicMaterial({ color: PALETTE.winReflect }),
      canopy:     f3('#ffffff',         { map: canopyTex, roughness: 0.82, side: THREE.DoubleSide }),
      rainFlap:   f3('#b6d6dc',         { roughness: 0.28, transparent: true, opacity: 0.34, side: THREE.DoubleSide }),
      steelPole:  f3('#34525c',         { roughness: 0.58, metalness: 0.42 }),
      galvPole:   f3('#7f9aa3',         { roughness: 0.48, metalness: 0.55 }),
      woodBench:  f3(PALETTE.woodBench, { roughness: 0.84 }),
      stoolRed:   f3(PALETTE.stoolRed,  { roughness: 0.54, metalness: 0.04 }),
      stoolBlue:  f3(PALETTE.stoolBlue, { roughness: 0.54, metalness: 0.04 }),
      coolerRed:  f3(PALETTE.coolerRed, { roughness: 0.48, metalness: 0.05 }),
      helmetNavy: f3(PALETTE.helmetNavy,{ roughness: 0.36, metalness: 0.14, envMapIntensity: 0.95 }),
      helmetRed:  f3('#a82e28',         { roughness: 0.36, metalness: 0.14, envMapIntensity: 0.95 }),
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

  function addCyl(parent, wm, mat, x, y, z, rTop, rBot, h, segs = 12, opts = {}) {
    const geo = new THREE.CylinderGeometry(rTop, rBot, h, segs);
    const m = new THREE.Mesh(geo, mat);
    m.position.set(x, y, z);
    if (opts.rx) m.rotation.x = opts.rx;
    if (opts.ry) m.rotation.y = opts.ry;
    if (opts.rz) m.rotation.z = opts.rz;
    m.castShadow = opts.castShadow ?? true;
    m.receiveShadow = opts.receiveShadow ?? true;
    if (opts.outline) {
      m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, opts.threshold ?? 34), wm.inkLine));
    }
    parent.add(m);
    return m;
  }

  /**
   * 1. Sleek Honda Wave 110i-Proportioned Thai Underbone Scooter (ZERO boxy walls!).
   *    Real specs: Length 1.919m, Wheelbase 1.227m, Seat Height 0.755m, Handlebar Width 0.706m,
   *    Slender body waist ~0.22m, Skinny 17" spoked wheels (r = 0.285m, tire ~0.072m).
   */
  function buildThaiMotorbike(parent, wm, { x = 0, z = 0, rotY = 0, color = 'red', withHelmet = false, lean = 0.06 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0, z);
    g.rotation.y = rotY;

    // Slight natural side-stand lean (Honda Wave resting on left kickstand!)
    const bike = new THREE.Group();
    bike.rotation.z = lean;
    g.add(bike);

    const bodyMat  = color === 'blue' ? wm.motoBlue : (color === 'white' ? wm.motoWhite : wm.motoRed);
    const solidMat = color === 'blue' ? wm.motoBlueSolid : (color === 'white' ? wm.motoWhiteSolid : wm.motoRedSolid);

    // 1. Skinny 17-inch Spoked Front & Rear Wheels (Wheelbase 1.227m -> z = -0.62 & +0.61)
    function addWaveWheel(wz, tubeR) {
      const wg = new THREE.Group();
      wg.position.set(0, 0.285, wz);
      // Rounded torus rubber tire (real motorcycle profile, not flat drum!)
      const tireGeo = new THREE.TorusGeometry(0.242, tubeR, 10, 24);
      tireGeo.rotateY(Math.PI / 2);
      const tire = new THREE.Mesh(tireGeo, wm.tire);
      tire.castShadow = true;
      wg.add(tire);
      // Inner rim ring
      const rimGeo = new THREE.TorusGeometry(0.205, 0.014, 8, 22);
      rimGeo.rotateY(Math.PI / 2);
      wg.add(new THREE.Mesh(rimGeo, wm.chrome));
      // Transparent spoked wheel discs on both faces
      for (const sx of [-1, 1]) {
        const sp = new THREE.Mesh(new THREE.CircleGeometry(0.212, 20), wm.spokeRim);
        sp.position.x = sx * 0.014;
        sp.rotation.y = sx > 0 ? Math.PI / 2 : -Math.PI / 2;
        wg.add(sp);
      }
      // Axle hub cylinder
      addCyl(wg, wm, wm.chrome, 0, 0, 0, 0.036, 0.036, 0.095, 10, { rz: Math.PI / 2, castShadow: false });
      bike.add(wg);
    }
    addWaveWheel(-0.62, 0.042); // skinny 70/90-17 front tire
    addWaveWheel( 0.61, 0.048); // 80/90-17 rear tire

    // 2. Slim Dark-Matte Inner Step-Through Backbone + Belly Chassis (width ONLY 0.14m — authentic Wave neck!)
    const spineShape = new THREE.Shape();
    spineShape.moveTo(-0.56, 0.56);
    spineShape.lineTo(-0.46, 0.90); // narrow inner steering neck
    spineShape.lineTo(-0.37, 0.89);
    spineShape.quadraticCurveTo(-0.34, 0.64, -0.22, 0.49); // open step-through dip!
    spineShape.lineTo( 0.06, 0.52);
    spineShape.lineTo( 0.64, 0.66);
    spineShape.lineTo( 0.58, 0.56);
    spineShape.quadraticCurveTo( 0.28, 0.46, -0.04, 0.34);
    spineShape.lineTo(-0.32, 0.34);
    spineShape.quadraticCurveTo(-0.48, 0.42, -0.56, 0.56);
    spineShape.closePath();
    const spineGeo = new THREE.ExtrudeGeometry(spineShape, {
      depth: 0.13, bevelEnabled: true, bevelThickness: 0.015, bevelSize: 0.012, bevelSegments: 2, curveSegments: 10,
    });
    spineGeo.translate(0, 0, -0.065);
    spineGeo.rotateY(-Math.PI / 2);
    const spineMesh = new THREE.Mesh(spineGeo, wm.matteInner);
    spineMesh.castShadow = true;
    spineMesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(spineGeo, 36), wm.inkLine));
    bike.add(spineMesh);

    // 3. Sleek Sculpted Rear Side Fairing Panels (Tapered sharply toward the tail — NO square suitcase rear!)
    const tailShape = new THREE.Shape();
    tailShape.moveTo(-0.14, 0.53);
    tailShape.quadraticCurveTo( 0.18, 0.62,  0.54, 0.72);
    tailShape.lineTo( 0.85, 0.77); // sharp swept Wave tail tip!
    tailShape.lineTo( 0.77, 0.65);
    tailShape.quadraticCurveTo( 0.42, 0.56,  0.04, 0.44);
    tailShape.lineTo(-0.18, 0.44);
    tailShape.closePath();
    const tailGeo = new THREE.ExtrudeGeometry(tailShape, {
      depth: 0.16, bevelEnabled: true, bevelThickness: 0.022, bevelSize: 0.018, bevelSegments: 2, curveSegments: 12,
    });
    tailGeo.translate(0, 0, -0.08);
    tailGeo.rotateY(-Math.PI / 2);
    // Taper vertices progressively narrower toward rear tip (z > 0.25) so rear view looks sleek & pointy!
    const tPos = tailGeo.attributes.position;
    for (let i = 0; i < tPos.count; i++) {
      const vz = tPos.getZ(i);
      const vx = tPos.getX(i);
      if (vz > 0.20) {
        const taper = Math.max(0.56, 1.0 - (vz - 0.20) * 0.62);
        tPos.setX(i, vx * taper);
      }
    }
    tailGeo.computeVertexNormals();
    const tailMesh = new THREE.Mesh(tailGeo, bodyMat);
    tailMesh.castShadow = true;
    tailMesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(tailGeo, 35), wm.inkLine));
    bike.add(tailMesh);

    // 4. Sculpted Aerodynamic Front Leg-Shield Fairing (Angled swept V-nose + flared left/right wings!)
    const noseShape = new THREE.Shape();
    noseShape.moveTo(-0.66, 0.56);
    noseShape.quadraticCurveTo(-0.62, 0.78, -0.49, 0.90);
    noseShape.lineTo(-0.42, 0.87);
    noseShape.quadraticCurveTo(-0.44, 0.66, -0.34, 0.46);
    noseShape.lineTo(-0.48, 0.44);
    noseShape.closePath();
    const noseGeo = new THREE.ExtrudeGeometry(noseShape, {
      depth: 0.17, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.018, bevelSegments: 2, curveSegments: 10,
    });
    noseGeo.translate(0, 0, -0.085);
    noseGeo.rotateY(-Math.PI / 2);
    const noseMesh = new THREE.Mesh(noseGeo, solidMat);
    noseMesh.castShadow = true;
    noseMesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(noseGeo, 35), wm.inkLine));
    bike.add(noseMesh);

    // Flared left/right leg-shield wings (thin angled fairings protecting rider knees)
    for (const sx of [-1, 1]) {
      addBox(bike, wm, solidMat, sx * 0.145, 0.62, -0.46, 0.032, 0.36, 0.19, { ry: -sx * 0.34, rx: -0.24 });
      // Front turn-signal accent vents
      addBox(bike, wm, wm.amberLight, sx * 0.115, 0.77, -0.575, 0.045, 0.055, 0.02, { ry: -sx * 0.25, outline: false, castShadow: false });
    }
    // Curved front mudguard hugging top of 17" front wheel (Cylinder arc!)
    const fMudGeo = new THREE.CylinderGeometry(0.325, 0.325, 0.115, 14, 1, true, -Math.PI * 0.34, Math.PI * 0.52);
    fMudGeo.rotateZ(Math.PI / 2);
    const fMud = new THREE.Mesh(fMudGeo, solidMat);
    fMud.position.set(0, 0.29, -0.62);
    fMud.material = solidMat.clone(); fMud.material.side = THREE.DoubleSide;
    fMud.add(new THREE.LineSegments(new THREE.EdgesGeometry(fMudGeo, 34), wm.inkLine));
    bike.add(fMud);

    // 5. Sculpted Tapered Two-Up Ribbed Black Seat (Seat height ~0.755m!)
    const seatShape = new THREE.Shape();
    seatShape.moveTo(-0.14, 0.56);
    seatShape.quadraticCurveTo( 0.06, 0.69,  0.26, 0.74); // slim rider saddle curve
    seatShape.quadraticCurveTo( 0.54, 0.78,  0.76, 0.77); // pillion cushion
    seatShape.lineTo( 0.75, 0.69);
    seatShape.lineTo(-0.12, 0.51);
    seatShape.closePath();
    const seatGeo = new THREE.ExtrudeGeometry(seatShape, {
      depth: 0.20, bevelEnabled: true, bevelThickness: 0.024, bevelSize: 0.020, bevelSegments: 2, curveSegments: 10,
    });
    seatGeo.translate(0, 0, -0.10);
    seatGeo.rotateY(-Math.PI / 2);
    // Taper seat nose narrower in front & slightly rounded at rear
    const sPos = seatGeo.attributes.position;
    for (let i = 0; i < sPos.count; i++) {
      const vz = sPos.getZ(i);
      const vx = sPos.getX(i);
      if (vz < 0.15) {
        const taper = Math.max(0.68, 0.68 + ((vz + 0.15) / 0.30) * 0.32);
        sPos.setX(i, vx * taper);
      }
    }
    seatGeo.computeVertexNormals();
    const seatMesh = new THREE.Mesh(seatGeo, wm.seatVinyl);
    seatMesh.castShadow = true;
    seatMesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(seatGeo, 36), wm.inkLine));
    bike.add(seatMesh);

    // Tubular Chrome U-Shaped Rear Grab Rail (เหล็กจับท้ายโครเมียมโค้งทรง U!)
    const grabGroup = new THREE.Group();
    grabGroup.position.set(0, 0.77, 0.79);
    const uArcGeo = new THREE.TorusGeometry(0.088, 0.013, 8, 16, Math.PI);
    uArcGeo.rotateX(Math.PI / 2);
    grabGroup.add(new THREE.Mesh(uArcGeo, wm.chrome));
    for (const sx of [-1, 1]) {
      addCyl(grabGroup, wm, wm.chrome, sx * 0.088, -0.01, -0.06, 0.013, 0.013, 0.13, 8, { rx: Math.PI / 2, castShadow: false });
    }
    bike.add(grabGroup);

    // 6. Front Fork Tubes, Rear Swingarm + Twin Chrome Coil Springs, Chain Case & Engine Block
    for (const sx of [-1, 1]) {
      // Telescopic front forks (upper chrome stanchion + lower silver slider)
      addCyl(bike, wm, wm.chrome, sx * 0.072, 0.66, -0.50, 0.015, 0.015, 0.42, 8, { rx: -0.34, castShadow: false });
      addCyl(bike, wm, wm.galvPole, sx * 0.072, 0.40, -0.58, 0.022, 0.020, 0.28, 8, { rx: -0.34, castShadow: false });
      // Rear twin coil shocks (chrome coil + top/bottom caps)
      addCyl(bike, wm, wm.chrome, sx * 0.105, 0.48, 0.56, 0.022, 0.022, 0.34, 8, { rx: 0.20, castShadow: false });
      // Rear swingarm bars
      addBox(bike, wm, wm.motoDark, sx * 0.082, 0.30, 0.38, 0.022, 0.042, 0.48, { outline: false });
      // Rider & passenger folding rubber footpegs
      addCyl(bike, wm, wm.motoDark, sx * 0.18, 0.27, -0.06, 0.016, 0.016, 0.12, 8, { rz: Math.PI / 2, castShadow: false });
      addCyl(bike, wm, wm.motoDark, sx * 0.16, 0.35,  0.34, 0.015, 0.015, 0.10, 8, { rz: Math.PI / 2, castShadow: false });
    }
    // Air-cooled horizontal engine crankcase + cylinder head + left enclosed chain guard
    addBox(bike, wm, wm.galvPole, 0.00, 0.29, -0.02, 0.18, 0.16, 0.30, { outline: true });
    addBox(bike, wm, wm.matteInner, -0.095, 0.29, 0.38, 0.035, 0.10, 0.52, { outline: true }); // Wave enclosed chain guard!

    // Iconic Honda Wave Black Tapered Exhaust Muffler + Bright Chrome Heat Shield (right side x = +0.145!)
    const exhPipe = addCyl(bike, wm, wm.motoDark, 0.135, 0.31, 0.34, 0.042, 0.024, 0.72, 12, { rx: Math.PI / 2 - 0.17, outline: true });
    // Curved chrome heat shield bolted on outside of muffler!
    const shieldGeo = new THREE.CylinderGeometry(0.048, 0.036, 0.44, 10, 1, true, 0, Math.PI * 0.85);
    shieldGeo.rotateX(Math.PI / 2 - 0.17);
    const shield = new THREE.Mesh(shieldGeo, wm.chrome);
    shield.position.set(0.142, 0.33, 0.42);
    shield.material = wm.chrome.clone(); shield.material.side = THREE.DoubleSide;
    bike.add(shield);
    // Exhaust tip end-cap
    addCyl(bike, wm, wm.chrome, 0.135, 0.37, 0.70, 0.020, 0.022, 0.06, 8, { rx: Math.PI / 2 - 0.17, castShadow: false });

    // Angled Metal Side Kickstand touching asphalt on left side!
    addCyl(bike, wm, wm.motoDark, -0.14, 0.14, 0.08, 0.010, 0.010, 0.31, 6, { rz: -0.45, rx: 0.18, castShadow: false });

    // 7. Sleek Steering Headlight Cowl, Speedometer Dash, Handlebars, Brake Lever & Side Mirrors
    addBox(bike, wm, solidMat, 0, 0.99, -0.44, 0.27, 0.115, 0.16, { rx: -0.18 });
    addBox(bike, wm, wm.headlight, 0, 0.99, -0.525, 0.18, 0.075, 0.018, { outline: true, castShadow: false });
    // Rear-facing black speedometer/dash cowl (visible from behind — looks realistic!)
    const dashPlane = new THREE.Mesh(new THREE.PlaneGeometry(0.20, 0.085), wm.dash);
    dashPlane.position.set(0, 1.015, -0.355);
    dashPlane.rotation.set(-0.35, Math.PI, 0);
    bike.add(dashPlane);
    // Handlebar grips (total width 0.706m!) + chrome mirror stalks + angled oval/hex mirrors
    addCyl(bike, wm, wm.motoDark, 0, 0.99, -0.40, 0.017, 0.017, 0.69, 8, { rz: Math.PI / 2, castShadow: false });
    for (const sx of [-1, 1]) {
      addCyl(bike, wm, wm.chrome, sx * 0.20, 1.11, -0.40, 0.006, 0.006, 0.18, 6, { rz: -sx * 0.34, castShadow: false });
      addBox(bike, wm, wm.motoDark, sx * 0.27, 1.19, -0.39, 0.11, 0.062, 0.020, { ry: sx * 0.18 });
    }

    // 8. Authentic Open-Top Tapered Black Wire Front Basket (ตะกร้าหน้ามอเตอร์ไซค์วิน!)
    const bk = new THREE.Group();
    bk.position.set(0, 0.77, -0.66);
    // Mounting steel struts back to nose shield
    for (const sx of [-0.07, 0.07]) {
      addBox(bk, wm, wm.motoDark, sx, -0.04, 0.12, 0.018, 0.018, 0.16, { outline: false, castShadow: false });
    }
    const bkSides = [
      [0,     0, -0.105, 0.25, 0.19, 0,            0.14], // front angled outward
      [0,     0,  0.095, 0.25, 0.19, 0,           -0.08], // back
      [-0.125,0,  0,     0.20, 0.19, Math.PI / 2,  0.10], // left
      [ 0.125,0,  0,     0.20, 0.19, Math.PI / 2, -0.10], // right
    ];
    for (const [bx, by, bz, bw, bh, ry, tilt] of bkSides) {
      const p = new THREE.Mesh(new THREE.PlaneGeometry(bw, bh), wm.basket);
      p.position.set(bx, by, bz); p.rotation.y = ry;
      if (ry === 0) p.rotation.x = tilt; else p.rotation.z = tilt;
      bk.add(p);
    }
    // Wire mesh floor + dark tubular top rim (hollow open top, NOT a solid lid!)
    const bkFloor = new THREE.Mesh(new THREE.PlaneGeometry(0.22, 0.17), wm.basket);
    bkFloor.position.set(0, -0.09, 0); bkFloor.rotation.x = -Math.PI / 2;
    bk.add(bkFloor);
    addBox(bk, wm, wm.motoDark,  0,     0.095, -0.115, 0.27, 0.015, 0.015, { outline: false, castShadow: false });
    addBox(bk, wm, wm.motoDark,  0,     0.095,  0.100, 0.27, 0.015, 0.015, { outline: false, castShadow: false });
    addBox(bk, wm, wm.motoDark, -0.132, 0.095, -0.008, 0.015, 0.015, 0.22, { outline: false, castShadow: false });
    addBox(bk, wm, wm.motoDark,  0.132, 0.095, -0.008, 0.015, 0.015, 0.22, { outline: false, castShadow: false });
    bike.add(bk);

    // 9. Sleek Rear Taillight Cluster (Red Brake + Amber Signals) + Slim Fender + Blank Yellow Plate!
    addBox(bike, wm, wm.taillight,  0.00,  0.715, 0.845, 0.10, 0.068, 0.028, { outline: true, castShadow: false });
    addBox(bike, wm, wm.amberLight,-0.072, 0.715, 0.835, 0.04, 0.060, 0.026, { ry: -0.25, outline: true, castShadow: false });
    addBox(bike, wm, wm.amberLight, 0.072, 0.715, 0.835, 0.04, 0.060, 0.026, { ry:  0.25, outline: true, castShadow: false });
    // Slim tapered matte-black rear mudguard + red safety reflector + blank yellow commercial plate
    addBox(bike, wm, wm.matteInner, 0, 0.56, 0.835, 0.13, 0.26, 0.022, { rx: 0.28, outline: false });
    addBox(bike, wm, wm.taillight,  0, 0.46, 0.810, 0.05, 0.022, 0.015, { rx: 0.28, outline: false, castShadow: false });
    addBox(bike, wm, wm.plateYellow,0, 0.57, 0.855, 0.165, 0.125, 0.014, { rx: 0.28 });

    // Optional spare passenger helmet hanging naturally on right mirror stalk!
    if (withHelmet) {
      buildHelmetProp(bike, wm, { x: 0.26, y: 1.09, z: -0.37, rotY: 0.45, rotZ: -0.22, scale: 0.86, color: 'red' });
    }

    parent.add(g);
    return g;
  }

  /**
   * 2. Hero 3D Open-Face Thai Win-Moto Passenger Helmet (หมวกกันน็อกวินมีสายรัดคาง — S19 hero prop!).
   */
  function buildHelmetProp(parent, wm, { x = 0, y = 0, z = 0, rotY = 0, rotZ = 0, scale = 1.0, color = 'navy' } = {}) {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    g.rotation.set(0, rotY, rotZ);
    g.scale.setScalar(scale);

    const shellMat = color === 'red' ? wm.helmetRed : wm.helmetNavy;

    // Rounded open-face helmet shell dome + subtle F3 ink outline ring
    const domeGeo = new THREE.SphereGeometry(0.132, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.66);
    const dome = new THREE.Mesh(domeGeo, shellMat);
    dome.position.y = 0.078;
    dome.castShadow = true;
    g.add(dome);
    // Center racing stripe band across top of helmet
    const stripeGeo = new THREE.TorusGeometry(0.133, 0.010, 6, 18, Math.PI * 0.85);
    stripeGeo.rotateY(Math.PI / 2);
    stripeGeo.rotateX(-Math.PI * 0.08);
    const stripe = new THREE.Mesh(stripeGeo, wm.motoWhiteSolid);
    stripe.position.y = 0.078;
    g.add(stripe);
    // Rubber bottom rim trim
    const rimGeo = new THREE.TorusGeometry(0.123, 0.012, 8, 20);
    rimGeo.rotateX(Math.PI / 2);
    const rim = new THREE.Mesh(rimGeo, wm.motoDark);
    rim.position.y = 0.022;
    g.add(rim);
    // Tinted flip-down clear/dark visor
    const visorGeo = new THREE.CylinderGeometry(0.136, 0.136, 0.082, 16, 1, true, -Math.PI * 0.42, Math.PI * 0.84);
    const visor = new THREE.Mesh(visorGeo, wm.visorTint);
    visor.position.set(0, 0.082, 0.008);
    g.add(visor);
    // Dangling chin-strap & red quick-release buckle hanging beneath helmet (EP002 S19 beat!)
    addBox(g, wm, wm.motoDark, -0.088, -0.055, 0.018, 0.016, 0.115, 0.007, { rz:  0.16, outline: false, castShadow: false });
    addBox(g, wm, wm.motoDark,  0.088, -0.055, 0.018, 0.016, 0.115, 0.007, { rz: -0.22, outline: false, castShadow: false });
    addBox(g, wm, wm.motoRedSolid, 0.102, -0.112, 0.018, 0.024, 0.026, 0.012, { outline: false, castShadow: false });

    parent.add(g);
    return g;
  }

  /**
   * 2b. Classic Thai Stackable Street-Corner Plastic Stool (เก้าอี้พลาสติกสีแดง/น้ำเงินตามซุ้มวิน กทม.!)
   */
  function buildPlasticStool(parent, wm, { x = 0, y = 0, z = 0, rotY = 0, color = 'red' } = {}) {
    const g = new THREE.Group();
    g.position.set(x, y, z);
    g.rotation.y = rotY;
    const mat = color === 'blue' ? wm.stoolBlue : wm.stoolRed;
    // Rounded-square molded plastic seat top (0.45m high)
    addBox(g, wm, mat, 0, 0.44, 0, 0.30, 0.036, 0.30);
    // Center finger-lift hole accent
    addBox(g, wm, wm.inkLine ? wm.matteInner : mat, 0, 0.459, 0, 0.06, 0.005, 0.025, { outline: false, castShadow: false });
    // 4 slightly splayed plastic legs + side crossbar stretchers
    for (const sx of [-1, 1]) {
      for (const sz of [-1, 1]) {
        addBox(g, wm, mat, sx * 0.125, 0.22, sz * 0.125, 0.032, 0.44, 0.032, { rz: sx * 0.07, rx: -sz * 0.07 });
      }
    }
    addBox(g, wm, mat, 0, 0.16,  0.135, 0.25, 0.026, 0.020, { outline: false });
    addBox(g, wm, mat, 0, 0.16, -0.135, 0.25, 0.026, 0.020, { outline: false });
    parent.add(g);
    return g;
  }

  /**
   * 3. Authentic Bangkok Sidewalk Win-Moto Stand (ซุ้มคิววินปากซอยพร้อมพงษ์ — S15–S19).
   *    Real-world Sukhumvit details:
   *    - Striped tarp awning + rolled clear rain flap + warm tungsten bulb
   *    - Official Bangkok DLT-style freestanding orange-white fare signboard on galvanized pipe
   *    - Wooden bench + red & blue Thai plastic stools + red street ice-water cooler jug
   *    - Hanging spare numbered orange win-vests + queue number whiteboard (กระดานคิววิน)
   *    - Green Bangkok municipal sidewalk trash bin
   */
  function buildWinMotoStand(parent, wm, { x = 7.45, y = 0.16, z = -0.95 } = {}) {
    const g = new THREE.Group();
    g.position.set(x, y, z);

    // 1. Tubular galvanized steel canopy shelter frame (1.60m deep x 4.4m long x 2.55m high)
    for (const px of [-0.78, 0.78]) {
      for (const pz of [-2.05, 2.05]) {
        addBox(g, wm, wm.steelPole, px, 1.28, pz, 0.068, 2.56, 0.068);
      }
    }
    addBox(g, wm, wm.steelPole, -0.78, 2.52, 0, 0.062, 0.062, 4.18, { castShadow: false });
    addBox(g, wm, wm.steelPole,  0.78, 2.52, 0, 0.062, 0.062, 4.18, { castShadow: false });
    // Diagonal corner steel gusset braces (realistic Thai street welded awning!)
    for (const pz of [-1.80, 1.80]) {
      addBox(g, wm, wm.steelPole, -0.78, 2.28, pz, 0.04, 0.04, 0.56, { rx: pz < 0 ? 0.75 : -0.75, outline: false, castShadow: false });
    }
    // Angled striped Thai tarp awning canopy overhanging sidewalk gently + front valance skirt
    const roof = new THREE.Mesh(new THREE.BoxGeometry(2.22, 0.055, 4.58), wm.canopy);
    roof.position.set(-0.20, 2.58, 0);
    roof.rotation.z = 0.15;
    roof.add(new THREE.LineSegments(new THREE.EdgesGeometry(roof.geometry, 25), wm.inkLine));
    g.add(roof);
    // Scalloped front awning valance + translucent rolled rain sheet on north edge
    addBox(g, wm, wm.canopy, -1.28, 2.34, 0, 0.03, 0.22, 4.58, { castShadow: false });
    const rainSheet = new THREE.Mesh(new THREE.PlaneGeometry(1.70, 1.35), wm.rainFlap);
    rainSheet.position.set(-0.08, 1.80, -2.06);
    g.add(rainSheet);

    // Hanging warm tungsten light bulb with classic green/white enamel shade under shelter
    addCyl(g, wm, wm.motoDark, -0.22, 2.39, 0.0, 0.008, 0.008, 0.26, 6, { castShadow: false });
    addCyl(g, wm, wm.steelPole, -0.22, 2.26, 0.0, 0.04, 0.14, 0.07, 12, { castShadow: false });
    const bulb = new THREE.Mesh(new THREE.SphereGeometry(0.058, 10, 10), wm.bulbGlow);
    bulb.position.set(-0.22, 2.19, 0.0);
    g.add(bulb);
    const shelterLight = new THREE.PointLight(0xffcb78, 2.8, 9.0, 1.5);
    shelterLight.position.set(-0.35, 2.12, 0.0);
    g.add(shelterLight);

    // 2. Official Bangkok DLT-Style Freestanding Orange-White Win-Moto Fare Board
    //    ("จุดจอดรถจักรยานยนต์รับจ้างสาธารณะ • วินปากซอยพร้อมพงษ์")
    const fareTex = makeCanvasTex(340, 460, (ctx, w, h) => {
      ctx.fillStyle = '#f6f5ee'; ctx.fillRect(0, 0, w, h);
      // Iconic Bangkok orange header banner with dark ink frame
      ctx.fillStyle = PALETTE.winOrange; ctx.fillRect(0, 0, w, 108);
      ctx.fillStyle = '#ffffff';
      ctx.font = 'bold 20px "Noto Sans Thai", system-ui, sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('จุดจอดรถจักรยานยนต์รับจ้าง', w / 2, 34);
      ctx.font = 'bold 34px "Noto Sans Thai", system-ui, sans-serif';
      ctx.fillText('วินปากซอยพร้อมพงษ์', w / 2, 74);
      ctx.fillStyle = '#fff0b3';
      ctx.font = 'bold 16px "Noto Sans Thai", sans-serif';
      ctx.fillText('อัตราค่าโดยสารตามประกาศ กทม.', w / 2, 98);

      const rows = [
        ['ปากซอย / ต้นซอย', '15 บ.'],
        ['BTS พร้อมพงษ์',   '20 บ.'],
        ['กลางซอย',        '25 บ.'],
        ['แยกอโศก',        '35 บ.'],
        ['โรงพยาบาล',      '40 บ.'],
        ['นอกเส้นทาง',     'ตกลงราคา'],
      ];
      ctx.textAlign = 'left';
      rows.forEach((r, idx) => {
        const ry = 152 + idx * 45;
        if (idx % 2 === 1) {
          ctx.fillStyle = 'rgba(242, 106, 27, 0.11)';
          ctx.fillRect(14, ry - 29, w - 28, 39);
        }
        ctx.fillStyle = '#14262e';
        ctx.font = 'bold 22px "Noto Sans Thai", sans-serif';
        ctx.fillText(r[0], 22, ry);
        ctx.textAlign = 'right';
        ctx.fillStyle = idx === 4 ? '#c93832' : '#184b5e';
        ctx.fillText(r[1], w - 22, ry);
        ctx.textAlign = 'left';
      });
      // Bottom official yellow-orange accent footer
      ctx.fillStyle = '#162d36'; ctx.fillRect(10, h - 42, w - 20, 30);
      ctx.fillStyle = '#f5d442';
      ctx.font = 'bold 16px "Noto Sans Thai", sans-serif';
      ctx.textAlign = 'center';
      ctx.fillText('กรุณาสวมหมวกนิรภัยทุกครั้ง • ป้ายเหลืองถูกกฎหมาย', w / 2, h - 21);

      ctx.strokeStyle = PALETTE.ink; ctx.lineWidth = 8; ctx.strokeRect(4, 4, w - 8, h - 8);
    }, 1, 1, false);

    // Mounted prominently on front-north corner galvanized post (clearly visible in S15 & S18!)
    addBox(g, wm, wm.galvPole, -0.78, 1.56, -1.96, 0.76, 1.02, 0.06, { castShadow: false });
    const fbF = new THREE.Mesh(new THREE.PlaneGeometry(0.72, 0.96), new THREE.MeshBasicMaterial({ map: fareTex }));
    fbF.position.set(-0.78, 1.56, -1.925); g.add(fbF);
    const fbB = new THREE.Mesh(new THREE.PlaneGeometry(0.72, 0.96), new THREE.MeshBasicMaterial({ map: fareTex }));
    fbB.position.set(-0.78, 1.56, -1.995); fbB.rotation.y = Math.PI; g.add(fbB);

    // Small Orange-White Win Queue Number Board (กระดานคิววิน 01-20) on south post
    const qBoardTex = makeCanvasTex(160, 220, (ctx, w, h) => {
      ctx.fillStyle = '#f2f6f5'; ctx.fillRect(0, 0, w, h);
      ctx.fillStyle = '#1a4c62'; ctx.fillRect(0, 0, w, 40);
      ctx.fillStyle = '#ffffff'; ctx.font = 'bold 20px "Noto Sans Thai", sans-serif'; ctx.textAlign = 'center';
      ctx.fillText('ลำดับคิววิน', w / 2, 27);
      ctx.fillStyle = '#14262e'; ctx.font = 'bold 18px monospace';
      for (let i = 0; i < 6; i++) {
        const y = 70 + i * 24;
        ctx.fillStyle = i === 0 ? '#f26a1b' : '#1b343e';
        ctx.fillText(`#${String(14 + i).padStart(2, '0')}  [OK]`, w / 2, y);
      }
      ctx.strokeStyle = PALETTE.ink; ctx.lineWidth = 6; ctx.strokeRect(3, 3, w - 6, h - 6);
    }, 1, 1, false);
    addBox(g, wm, wm.galvPole, -0.78, 1.52, 1.98, 0.42, 0.56, 0.04, { castShadow: false });
    const qbF = new THREE.Mesh(new THREE.PlaneGeometry(0.38, 0.52), new THREE.MeshBasicMaterial({ map: qBoardTex }));
    qbF.position.set(-0.78, 1.52, 2.005); g.add(qbF);

    // 3. Classic Thai Sidewalk Wooden Waiting Bench + Red & Blue Stackable Plastic Stools!
    addBox(g, wm, wm.woodBench, 0.36, 0.44, -0.10, 0.42, 0.055, 2.35);
    addBox(g, wm, wm.steelPole, 0.36, 0.22, -1.10, 0.36, 0.44, 0.055);
    addBox(g, wm, wm.steelPole, 0.36, 0.22,  0.90, 0.36, 0.44, 0.055);
    // Iconic Bangkok win-moto plastic stools (red & blue) tucked neatly by the bench & front post!
    buildPlasticStool(g, wm, { x: -0.35, y: 0, z: -0.75, rotY:  0.22, color: 'red'  });
    buildPlasticStool(g, wm, { x: -0.38, y: 0, z:  0.55, rotY: -0.30, color: 'blue' });
    buildPlasticStool(g, wm, { x:  0.28, y: 0, z:  1.45, rotY:  0.12, color: 'red'  });

    // Classic Thai Red Street Ice-Water Cooler Jug (กระติกน้ำแข็งสีแดงประจำซุ้มวิน!)
    addCyl(g, wm, wm.coolerRed, 0.36, 0.65, -0.95, 0.145, 0.135, 0.36, 12, { outline: true });
    addCyl(g, wm, wm.motoWhiteSolid, 0.36, 0.84, -0.95, 0.152, 0.152, 0.045, 12, { outline: true });

    // Hanging Spare Orange Win-Moto Vests Rack + Extra Helmet Hook on rear post
    addBox(g, wm, wm.steelPole, 0.62, 1.74, -1.55, 0.036, 0.036, 0.78, { outline: false });
    for (const vz of [-1.76, -1.44]) {
      addBox(g, wm, wm.winOrange, 0.60, 1.46, vz, 0.048, 0.46, 0.25);
      addBox(g, wm, wm.winReflect, 0.57, 1.50, vz, 0.014, 0.05, 0.25, { outline: false, castShadow: false });
    }
    buildHelmetProp(g, wm, { x: 0.60, y: 1.55, z: -1.16, rotY: -1.2, rotZ: 0.15, scale: 0.88, color: 'navy' });

    // Green Bangkok Municipal Sidewalk Trash Bin
    addBox(g, wm, new THREE.MeshStandardMaterial({ color: '#277a58', roughness: 0.7 }), 0.42, 0.42, 1.92, 0.44, 0.84, 0.44);
    addBox(g, wm, wm.motoDark, 0.42, 0.86, 1.92, 0.46, 0.06, 0.46, { outline: false });

    parent.add(g);
    return { group: g, shelterLight };
  }

  /**
   * 4. Auto-Calibrated Rig F Standee — Uses NATIVE Rig F 07/07A & 07/07B win-moto outfits
   *    (NEVER paints a fake vest over another outfit!) + proportionate G03 yellow-tape lanyard + 2-bone arm IK.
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
      if (!opts.lanyard) return;
      const nk = p.neck || [0, -172];
      const nx = nk[0], ny = nk[1];
      const isBack = (angleDeg >= 135 && angleDeg <= 225);

      // Proportionate G03 Signature Yellow-Tape Lanyard (clean even in tight S18 CU!)
      g.save();
      g.lineCap = 'round';
      g.lineJoin = 'round';
      if (!isBack) {
        g.strokeStyle = PALETTE.ink;
        g.lineWidth = 4.2;
        g.beginPath();
        g.moveTo(nx - 8, ny + 4);
        g.lineTo(nx, ny + 36);
        g.lineTo(nx + 8, ny + 4);
        g.stroke();

        g.strokeStyle = '#f4c41c';
        g.lineWidth = 2.4;
        g.stroke();

        // Crisp employee ID card + yellow adhesive tape wrap across top clip
        g.fillStyle = '#eef8f7';
        g.strokeStyle = PALETTE.ink;
        g.lineWidth = 1.4;
        g.fillRect(nx - 5.5, ny + 35, 11, 14);
        g.strokeRect(nx - 5.5, ny + 35, 11, 14);
        g.fillStyle = '#ffd22e';
        g.fillRect(nx - 7, ny + 32, 14, 4.5);
        g.strokeRect(nx - 7, ny + 32, 14, 4.5);
      } else {
        g.strokeStyle = PALETTE.ink;
        g.lineWidth = 4.4;
        g.beginPath();
        g.moveTo(nx - 10, ny + 5);
        g.quadraticCurveTo(nx, ny + 13, nx + 10, ny + 5);
        g.stroke();
        g.strokeStyle = '#f4c41c';
        g.lineWidth = 2.5;
        g.stroke();
      }
      g.restore();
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
    buildPlasticStool,
    buildWinMotoStand,
    createWinStandee,
  };
})(window);
