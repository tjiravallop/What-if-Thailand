/**
 * What If Thailand · TRUE F3 3D Bangkok Expressway On-Ramp & Thai Commuter Van Kit (f3_expressway_kit.js)
 *
 * Reusable central 3D library kit (v2 — high-detail TRUE F3 painterly textures & rainy reflections):
 * - Wet rainy Bangkok asphalt with painted directional arrows, tire tracks, tar seams, storm drains,
 *   roughnessMap puddle reflections & emissive wet-road headlight/brake/hazard reflection pools
 * - Weathered Bangkok Elevated Expressway Viaduct (y = 7.6m) with precast concrete joint seams,
 *   rainwater runoff streaks, drainage pipes, galvanized top guardrails, fluted T-piers with bolt
 *   ties & reflective markers on black-and-white Jersey islands, warm sodium rain-mist lamp cones
 * - Authentic Thai EXAT-style reflective gantry signs (steel truss crossbeam, hooded sign floodlights,
 *   rounded double-border, route badge, green LED OPEN indicator, panel seams)
 * - Hero sculpted HiAce Commuter Van with wet-sheen body panels, diagonal sky/rain window reflections,
 *   multi-reflector headlights, fog lamps, windshield wipers, steering-wheel silhouette, crisp white
 *   triangle windshield sticker, blue-yellow commuter stripes, animatable sliding door (0..1)
 */
(function (global) {
  'use strict';

  const PALETTE = {
    ink:          '#102026',
    vanWhite:     '#e4eceb',
    vanStripeB:   '#1e5c8c',
    vanStripeY:   '#e8b82e',
    vanGlass:     '#14262f',
    concreteDeck: '#6a7f85',
    concretePier: '#5a7077',
    asphaltWet:   '#1f3038',
    chevronY:     '#f0c428',
    coneOrange:   '#ee6620',
    signBlue:     '#155282',
    signGreen:    '#166f4a',
    amberBlink:   '#ffaa1d',
    brakeRed:     '#ff3328',
    headlight:    '#fff4cc',
    plateYellow:  '#f0c638',
    chrome:       '#c8dfe5',
  };

  function makeCanvasTex(w, h, drawFn, rx = 1, ry = 1, repeat = true, isSRGB = true) {
    const cv = document.createElement('canvas');
    cv.width = w; cv.height = h;
    drawFn(cv.getContext('2d'), w, h);
    const tex = new THREE.CanvasTexture(cv);
    if (isSRGB && 'colorSpace' in tex && THREE.SRGBColorSpace) tex.colorSpace = THREE.SRGBColorSpace;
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
      roughness: opts.roughness ?? 0.78,
      metalness: opts.metalness ?? 0.06,
      envMapIntensity: opts.envMapIntensity ?? 0.35,
      ...opts,
    });

    // 1. High-detail TRUE F3 Fluted Concrete T-Pier Texture (vertical flutes + form-tie dots + rain drip streaks!)
    const pierTex = makeCanvasTex(512, 512, (g, w, h) => {
      g.fillStyle = PALETTE.concretePier; g.fillRect(0, 0, w, h);
      // Precast concrete subtle blotches
      let s = 313;
      const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < 65; i++) {
        g.fillStyle = i % 2 === 0 ? 'rgba(255,255,255,0.035)' : 'rgba(16,32,38,0.06)';
        g.fillRect(rnd() * w, rnd() * h, 18 + rnd() * 54, 24 + rnd() * 88);
      }
      // Crisp Bangkok concrete column vertical flutes
      for (let x = 0; x < w; x += 32) {
        g.fillStyle = 'rgba(16,32,38,0.22)'; g.fillRect(x, 0, 9, h);
        g.fillStyle = 'rgba(220,242,245,0.08)'; g.fillRect(x + 10, 0, 5, h);
      }
      // Horizontal pour joint seams + form-tie bolt holes
      g.strokeStyle = 'rgba(16,32,38,0.34)'; g.lineWidth = 3;
      for (let y = 128; y < h; y += 128) {
        g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke();
        for (let bx = 24; bx < w; bx += 64) {
          g.fillStyle = 'rgba(16,32,38,0.45)';
          g.beginPath(); g.arc(bx, y - 24, 3.5, 0, Math.PI * 2); g.fill();
        }
      }
      // Rainwater dark grime streaks dripping from bridge deck cap + splash grime near base
      const topG = g.createLinearGradient(0, 0, 0, 140);
      topG.addColorStop(0, 'rgba(14,26,32,0.48)'); topG.addColorStop(1, 'rgba(14,26,32,0)');
      g.fillStyle = topG; g.fillRect(0, 0, w, 140);
      for (let i = 0; i < 18; i++) {
        const dx = rnd() * w, dl = 90 + rnd() * 210;
        const dg = g.createLinearGradient(0, 0, 0, dl);
        dg.addColorStop(0, 'rgba(14,26,32,0.32)'); dg.addColorStop(1, 'rgba(14,26,32,0)');
        g.fillStyle = dg; g.fillRect(dx, 0, 4 + rnd() * 6, dl);
      }
      const botG = g.createLinearGradient(0, h - 130, 0, h);
      botG.addColorStop(0, 'rgba(14,26,32,0)'); botG.addColorStop(1, 'rgba(14,26,32,0.52)');
      g.fillStyle = botG; g.fillRect(0, h - 130, w, 130);
    }, 1, 2);

    // 2. High-detail Precast Expressway Viaduct Parapet & Box-Girder Texture (expansion joints + rain streaks!)
    const deckTex = makeCanvasTex(512, 256, (g, w, h) => {
      g.fillStyle = PALETTE.concreteDeck; g.fillRect(0, 0, w, h);
      let s = 419;
      const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < 55; i++) {
        g.fillStyle = i % 2 === 0 ? 'rgba(255,255,255,0.03)' : 'rgba(16,32,38,0.05)';
        g.fillRect(rnd() * w, rnd() * h, 26 + rnd() * 70, 12 + rnd() * 34);
      }
      // Horizontal architectural reveal groove along Bangkok expressway parapet
      g.fillStyle = 'rgba(16,32,38,0.28)'; g.fillRect(0, 46, w, 8);
      g.fillStyle = 'rgba(225,244,246,0.12)'; g.fillRect(0, 54, w, 4);
      // Precast segment expansion joints + vertical rainwater drip streaks below every joint!
      for (let x = 0; x < w; x += 128) {
        g.fillStyle = 'rgba(16,32,38,0.44)'; g.fillRect(x, 0, 5, h);
        const dg = g.createLinearGradient(0, 50, 0, h);
        dg.addColorStop(0, 'rgba(14,26,32,0.34)'); dg.addColorStop(1, 'rgba(14,26,32,0.06)');
        g.fillStyle = dg; g.fillRect(x + 5, 50, 14, h - 50);
      }
      // Lower overhang shadow band
      const bg = g.createLinearGradient(0, h * 0.62, 0, h);
      bg.addColorStop(0, 'rgba(16,32,38,0)'); bg.addColorStop(1, 'rgba(16,32,38,0.36)');
      g.fillStyle = bg; g.fillRect(0, h * 0.62, w, h * 0.38);
    }, 8, 1);

    // 3. Painterly Wet Rainy Bangkok Asphalt Texture + Matching Puddle Roughness Map!
    const rampRoadTex = makeCanvasTex(512, 512, (g, w, h) => {
      g.fillStyle = PALETTE.asphaltWet; g.fillRect(0, 0, w, h);
      let s = 701;
      const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
      // Asphalt painterly aggregate & tar patch variations
      for (let i = 0; i < 180; i++) {
        g.fillStyle = i % 3 === 0 ? 'rgba(200,234,240,0.035)' : 'rgba(10,18,24,0.11)';
        g.fillRect(rnd() * w, rnd() * h, 10 + rnd() * 44, 18 + rnd() * 72);
      }
      // Glossy dark wet tire tracks in both lanes
      g.fillStyle = 'rgba(10,19,25,0.42)';
      for (const tx of [74, 168, 320, 414]) g.fillRect(tx, 0, 34, h);
      // Rainwater puddle sheen highlights reflecting cool blue-teal evening sky!
      for (let i = 0; i < 14; i++) {
        const px = 40 + rnd() * (w - 80), py = rnd() * h;
        const gr = g.createRadialGradient(px, py, 6, px, py, 32 + rnd() * 46);
        gr.addColorStop(0, 'rgba(126,192,208,0.16)');
        gr.addColorStop(1, 'rgba(126,192,208,0)');
        g.fillStyle = gr; g.beginPath(); g.arc(px, py, 78, 0, Math.PI * 2); g.fill();
      }
      // Subtle tar crack seams
      g.strokeStyle = 'rgba(10,18,22,0.55)'; g.lineWidth = 2.5;
      g.beginPath(); g.moveTo(95, 0); g.bezierCurveTo(120, 180, 72, 340, 104, 512); g.stroke();
      g.beginPath(); g.moveTo(395, 0); g.bezierCurveTo(372, 220, 422, 360, 386, 512); g.stroke();
      // Slightly weathered white dashed lane divider + double-yellow edge lines
      g.fillStyle = 'rgba(222,235,232,0.92)';
      for (let y = 24; y < h; y += 128) {
        g.fillRect(w / 2 - 7, y, 14, 72);
        g.strokeStyle = PALETTE.ink; g.lineWidth = 2; g.strokeRect(w / 2 - 7, y, 14, 72);
      }
      g.fillStyle = '#e8c034';
      g.fillRect(14, 0, 11, h);
      g.fillRect(w - 25, 0, 11, h);
      // Subtle painted Thai road forward arrow in right lane
      g.fillStyle = 'rgba(218,232,230,0.52)';
      g.beginPath();
      g.moveTo(372, 290); g.lineTo(398, 336); g.lineTo(382, 336);
      g.lineTo(382, 412); g.lineTo(362, 412); g.lineTo(362, 336); g.lineTo(346, 336);
      g.closePath(); g.fill();
    }, 1, 5);

    // Matching Wet Puddle Roughness Map (dark = mirror-wet puddles ~0.16 roughness, mid = damp asphalt ~0.64!)
    const roadRoughMap = makeCanvasTex(256, 256, (g, w, h) => {
      g.fillStyle = '#a8a8a8'; g.fillRect(0, 0, w, h); // damp matte asphalt
      let s = 701;
      const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
      // Tire tracks are slicker/glossier
      g.fillStyle = '#626262';
      for (const tx of [37, 84, 160, 207]) g.fillRect(tx, 0, 18, h);
      // Glossy rain puddles
      for (let i = 0; i < 16; i++) {
        const px = 20 + rnd() * (w - 40), py = rnd() * h;
        const gr = g.createRadialGradient(px, py, 4, px, py, 20 + rnd() * 26);
        gr.addColorStop(0, '#242424');
        gr.addColorStop(0.65, '#484848');
        gr.addColorStop(1, 'rgba(168,168,168,0)');
        g.fillStyle = gr; g.beginPath(); g.arc(px, py, 48, 0, Math.PI * 2); g.fill();
      }
    }, 1, 5, true, false);

    // 4. Dedicated Upper 4-Lane Expressway Deck Asphalt Texture
    const upperDeckTex = makeCanvasTex(512, 512, (c, w, h) => {
      c.fillStyle = '#1e2e36'; c.fillRect(0, 0, w, h);
      let s = 919;
      const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < 90; i++) {
        c.fillStyle = i % 2 === 0 ? 'rgba(190,230,238,0.03)' : 'rgba(10,18,22,0.10)';
        c.fillRect(rnd() * w, rnd() * h, 36 + rnd() * 72, 10 + rnd() * 24);
      }
      // Glossy tire paths along highway direction (left-to-right)
      c.fillStyle = 'rgba(10,18,24,0.36)';
      for (const ty of [72, 176, 324, 428]) c.fillRect(0, ty, w, 34);
      // Double yellow center expressway divider
      c.fillStyle = '#e8c034';
      c.fillRect(0, h / 2 - 11, w, 7);
      c.fillRect(0, h / 2 + 4,  w, 7);
      // Crisp dashed white lane dividers
      c.fillStyle = '#dce8e6';
      for (let x = 22; x < w; x += 128) {
        c.fillRect(x, h * 0.25 - 5, 68, 10);
        c.fillRect(x, h * 0.75 - 5, 68, 10);
      }
    }, 8, 1);

    // 5. Yellow-Black Diagonal Chevron Crash-Nose Texture (weathered concrete barrier + reflectors!)
    const chevronTex = makeCanvasTex(256, 128, (g, w, h) => {
      g.fillStyle = PALETTE.chevronY; g.fillRect(0, 0, w, h);
      g.fillStyle = '#142026';
      for (let x = -128; x < w + 128; x += 48) {
        g.beginPath();
        g.moveTo(x, h); g.lineTo(x + 24, h); g.lineTo(x + 76, 0); g.lineTo(x + 52, 0);
        g.closePath(); g.fill();
      }
      // Slight street grime near bottom edge
      const gr = g.createLinearGradient(0, h * 0.65, 0, h);
      gr.addColorStop(0, 'rgba(16,28,34,0)'); gr.addColorStop(1, 'rgba(16,28,34,0.42)');
      g.fillStyle = gr; g.fillRect(0, h * 0.65, w, h * 0.35);
      g.strokeStyle = PALETTE.ink; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6);
    }, 2, 1);

    // 6. Weathered Yellow Hatched Keep-Clear Road Box Texture
    const hatchBoxTex = makeCanvasTex(512, 512, (g, w, h) => {
      g.clearRect(0, 0, w, h);
      g.strokeStyle = 'rgba(240, 198, 42, 0.88)';
      g.lineWidth = 18;
      g.strokeRect(14, 14, w - 28, h - 28);
      g.lineWidth = 13;
      for (let i = -h; i < w + h; i += 68) {
        g.beginPath(); g.moveTo(i, 0); g.lineTo(i + h, h); g.stroke();
        g.beginPath(); g.moveTo(i, h); g.lineTo(i + h, 0); g.stroke();
      }
      // Subtle tire wear scuff erasing a tiny bit of paint so it looks grounded in the asphalt!
      g.globalCompositeOperation = 'destination-out';
      g.fillStyle = 'rgba(0,0,0,0.22)';
      g.fillRect(92, 0, 56, h);
      g.fillRect(344, 0, 56, h);
      g.globalCompositeOperation = 'source-over';
    }, 1, 1, false);

    // 7. TRUE F3 Painterly HiAce Van Body Texture (subtle wet-sky gradient + panel seams + door creases!)
    const vanBodyTex = makeCanvasTex(512, 512, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, '#eef5f4');
      gr.addColorStop(0.55, '#dce7e6');
      gr.addColorStop(1, '#bccbd0');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      // Subtle wet diagonal sky reflection band
      g.fillStyle = 'rgba(255,255,255,0.20)';
      g.beginPath(); g.moveTo(0, 120); g.lineTo(w, 60); g.lineTo(w, 125); g.lineTo(0, 185); g.closePath(); g.fill();
      // Subtle crisp panel creases
      g.strokeStyle = 'rgba(16,32,38,0.22)'; g.lineWidth = 3;
      g.beginPath(); g.moveTo(0, 260); g.lineTo(w, 260); g.stroke();
    }, 1, 1, false);

    // 8. TRUE F3 Reflective Dark Tinted Vehicle Windshield & Window Texture (diagonal sky/rain reflection streaks!)
    const vanGlassTex = makeCanvasTex(512, 256, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, '#10212a');
      gr.addColorStop(0.5, '#19323e');
      gr.addColorStop(1, '#0e1b22');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      // Iconic TRUE F3 diagonal glass sheen bands + faint steering wheel silhouette inside right side (RHD)!
      g.fillStyle = 'rgba(166,222,235,0.16)';
      g.beginPath(); g.moveTo(58, 0); g.lineTo(138, 0); g.lineTo(76, h); g.lineTo(12, h); g.closePath(); g.fill();
      g.fillStyle = 'rgba(166,222,235,0.10)';
      g.beginPath(); g.moveTo(164, 0); g.lineTo(192, 0); g.lineTo(130, h); g.lineTo(106, h); g.closePath(); g.fill();
      g.fillStyle = 'rgba(255,212,138,0.11)';
      g.beginPath(); g.moveTo(340, 0); g.lineTo(395, 0); g.lineTo(335, h); g.lineTo(285, h); g.closePath(); g.fill();
      // Subtle interior steering wheel & rearview mirror silhouette (gives real cabin depth!)
      g.fillStyle = 'rgba(8,14,18,0.65)';
      g.fillRect(w / 2 - 26, 20, 52, 16); // rearview mirror
      g.strokeStyle = 'rgba(10,18,24,0.55)'; g.lineWidth = 10;
      g.beginPath(); g.arc(w * 0.72, h * 0.86, 44, Math.PI * 1.05, Math.PI * 1.95); g.stroke();
      // Crisp rubber windshield gasket border
      g.strokeStyle = '#0c161c'; g.lineWidth = 14; g.strokeRect(7, 7, w - 14, h - 14);
    }, 1, 1, false);

    // 9. Multi-reflector Crystal Headlight Texture (chrome bezel + glowing halogen bulb!)
    const headlightTex = makeCanvasTex(128, 96, (g, w, h) => {
      g.fillStyle = '#d4e2e4'; g.fillRect(0, 0, w, h);
      const gr = g.createRadialGradient(w * 0.45, h * 0.5, 6, w * 0.45, h * 0.5, 58);
      gr.addColorStop(0, '#ffffff');
      gr.addColorStop(0.45, '#fff3be');
      gr.addColorStop(1, '#98b4bc');
      g.fillStyle = gr; g.fillRect(6, 6, w - 12, h - 12);
      // Inner reflector ring + crisp F3 bezel frame
      g.strokeStyle = 'rgba(255,255,255,0.7)'; g.lineWidth = 3;
      g.beginPath(); g.arc(w * 0.45, h * 0.5, 22, 0, Math.PI * 2); g.stroke();
      g.strokeStyle = PALETTE.ink; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6);
    }, 1, 1, false);

    // 10. Multi-lens HiAce Vertical Taillight Texture (red brake + crisp lens lines!)
    const taillightTex = makeCanvasTex(64, 160, (g, w, h) => {
      const gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, '#ff5442'); gr.addColorStop(0.5, '#ff2d20'); gr.addColorStop(1, '#c81c14');
      g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = 'rgba(255,230,200,0.55)'; g.fillRect(10, 26, w - 20, 34); // bright brake core
      g.strokeStyle = 'rgba(16,32,38,0.45)'; g.lineWidth = 3;
      for (let y = 32; y < h; y += 32) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
      g.strokeStyle = PALETTE.ink; g.lineWidth = 5; g.strokeRect(2.5, 2.5, w - 5, h - 5);
    }, 1, 1, false);

    // 11. 6-Lug HiAce Steel/Alloy Wheel Rim Texture
    const vanWheelTex = makeCanvasTex(128, 128, (g, w, h) => {
      const cx = w / 2, cy = h / 2;
      g.fillStyle = '#18242a'; g.beginPath(); g.arc(cx, cy, 62, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#a8c2c8'; g.beginPath(); g.arc(cx, cy, 43, 0, Math.PI * 2); g.fill();
      g.strokeStyle = PALETTE.ink; g.lineWidth = 4; g.stroke();
      g.fillStyle = '#263c46';
      for (let i = 0; i < 6; i++) {
        const a = (i / 6) * Math.PI * 2;
        g.beginPath(); g.arc(cx + Math.cos(a) * 24, cy + Math.sin(a) * 24, 7.5, 0, Math.PI * 2); g.fill();
      }
      g.fillStyle = '#dce8ea'; g.beginPath(); g.arc(cx, cy, 11, 0, Math.PI * 2); g.fill();
      g.strokeStyle = PALETTE.ink; g.lineWidth = 2.5; g.stroke();
    }, 1, 1, false);

    // 12. Soft Wet-Road Light Reflection Pool Textures (Headlight white, Brake red, Hazard amber!)
    function makeGlowPoolTex(innerRgba, midRgba) {
      return makeCanvasTex(128, 256, (g, w, h) => {
        const gr = g.createRadialGradient(w / 2, h * 0.38, 6, w / 2, h * 0.50, w * 0.52);
        gr.addColorStop(0, innerRgba);
        gr.addColorStop(0.5, midRgba);
        gr.addColorStop(1, 'rgba(0,0,0,0)');
        g.fillStyle = gr; g.fillRect(0, 0, w, h);
      }, 1, 1, false);
    }

    return {
      inkLine,
      vanWhite:    f3('#ffffff', { map: vanBodyTex, roughness: 0.32, metalness: 0.16, envMapIntensity: 1.15 }),
      vanDark:     f3('#17272e', { roughness: 0.78, metalness: 0.12 }),
      vanGlass:    f3('#ffffff', { map: vanGlassTex, roughness: 0.12, metalness: 0.22, envMapIntensity: 1.65 }),
      vanTire:     f3('#141f24', { roughness: 0.88, metalness: 0.02 }),
      vanRim:      f3('#ffffff', { map: vanWheelTex, roughness: 0.32, metalness: 0.58 }),
      pier:        f3('#ffffff', { map: pierTex, roughness: 0.88, envMapIntensity: 0.22 }),
      deck:        f3('#ffffff', { map: deckTex, roughness: 0.86, envMapIntensity: 0.24 }),
      rampRoad:    f3('#ffffff', { map: rampRoadTex, roughnessMap: roadRoughMap, roughness: 0.85, metalness: 0.10, envMapIntensity: 1.35 }),
      upperRoad:   f3('#ffffff', { map: upperDeckTex, roughnessMap: roadRoughMap, roughness: 0.85, metalness: 0.10, envMapIntensity: 1.25 }),
      chevron:     f3('#ffffff', { map: chevronTex, roughness: 0.68 }),
      hatchBox:    new THREE.MeshBasicMaterial({ map: hatchBoxTex, transparent: true, depthWrite: false }),
      coneOrange:  f3(PALETTE.coneOrange, { roughness: 0.48, envMapIntensity: 0.55 }),
      coneWhite:   new THREE.MeshBasicMaterial({ color: '#f2f8f7' }),
      steelPole:   f3('#6c848c', { roughness: 0.48, metalness: 0.54, envMapIntensity: 0.95 }),
      lampGlow:    new THREE.MeshBasicMaterial({ color: '#ffe4a2' }),
      lampCone:    new THREE.MeshBasicMaterial({ color: '#ffcf76', transparent: true, opacity: 0.085, depthWrite: false, side: THREE.DoubleSide }),
      headlight:   new THREE.MeshBasicMaterial({ map: headlightTex }),
      brakeRed:    new THREE.MeshBasicMaterial({ map: taillightTex }),
      amberBlink:  new THREE.MeshBasicMaterial({ color: PALETTE.amberBlink }),
      plateYellow: f3(PALETTE.plateYellow, { roughness: 0.48, envMapIntensity: 0.55 }),
      chrome:      f3(PALETTE.chrome, { roughness: 0.20, metalness: 0.78, envMapIntensity: 1.65 }),
      whiteTri:    new THREE.MeshBasicMaterial({ color: '#ffffff', side: THREE.DoubleSide }),
      glowWhite:   new THREE.MeshBasicMaterial({ map: makeGlowPoolTex('rgba(255,244,200,0.42)', 'rgba(255,235,175,0.16)'), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }),
      glowRed:     new THREE.MeshBasicMaterial({ map: makeGlowPoolTex('rgba(255,58,42,0.46)',   'rgba(255,40,30,0.16)'),   transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }),
      glowAmber:   new THREE.MeshBasicMaterial({ map: makeGlowPoolTex('rgba(255,172,32,0.44)',  'rgba(255,152,24,0.15)'),  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }),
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
   * Wet-Road Brake / Headlight Reflection Helper (attach under ANY vehicle for instant rainy night glow!)
   */
  function addWetVehicleGlow(parent, em, { x = 0, z = 0, rotY = 0, hasHead = true, hasBrake = true, hasHazard = false } = {}) {
    const g = new THREE.Group();
    g.position.set(x, 0.032, z);
    g.rotation.y = rotY;
    if (hasHead) {
      const hPool = new THREE.Mesh(new THREE.PlaneGeometry(2.6, 4.4), em.glowWhite);
      hPool.rotation.x = -Math.PI / 2;
      hPool.position.set(0, 0, -4.1);
      g.add(hPool);
    }
    if (hasBrake) {
      const bPool = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 3.2), em.glowRed);
      bPool.rotation.x = -Math.PI / 2;
      bPool.position.set(0, 0, 3.6);
      g.add(bPool);
    }
    if (hasHazard) {
      const aPool = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 2.8), em.glowAmber);
      aPool.rotation.x = -Math.PI / 2;
      aPool.position.set(0.6, 0.004, -1.8);
      g.add(aPool);
    }
    parent.add(g);
    return g;
  }

  /**
   * 1. Hero Sculpted Thai Commuter Van (HiAce Commuter — TRUE F3 wet sheen, reflections & white triangle sticker!)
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

    // 1. Sleek Curved HiAce Commuter Body Silhouette via Bezier ExtrudeGeometry
    const bodyShape = new THREE.Shape();
    bodyShape.moveTo(-2.52, 0.36);
    bodyShape.quadraticCurveTo(-2.58, 0.68, -2.44, 1.06);
    bodyShape.quadraticCurveTo(-2.34, 1.24, -1.98, 1.40);
    bodyShape.lineTo(-1.42, 2.14);
    bodyShape.quadraticCurveTo(-1.26, 2.24, -0.90, 2.26);
    bodyShape.lineTo( 2.20, 2.26);
    bodyShape.quadraticCurveTo( 2.48, 2.22,  2.52, 1.92);
    bodyShape.lineTo( 2.54, 0.42);
    bodyShape.quadraticCurveTo( 2.50, 0.34,  2.32, 0.34);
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

    // Iconic Bangkok Blue & Yellow Public Commuter Van Side Stripes + Panoramic Reflective Side Windows + Door Details!
    const stripeBMat = new THREE.MeshStandardMaterial({ color: PALETTE.vanStripeB, roughness: 0.36, metalness: 0.14, envMapIntensity: 0.95 });
    const stripeYMat = new THREE.MeshStandardMaterial({ color: PALETTE.vanStripeY, roughness: 0.38, metalness: 0.10, envMapIntensity: 0.85 });
    for (const sx of [-1, 1]) {
      addBox(g, em, stripeBMat, sx * 0.946, 0.92, 0.12, 0.015, 0.16, 4.58, { outline: false, castShadow: false });
      addBox(g, em, stripeYMat, sx * 0.948, 0.78, 0.12, 0.015, 0.09, 4.58, { outline: false, castShadow: false });
      // Panoramic dark-tinted commuter passenger side windows with diagonal sky sheen!
      addBox(g, em, em.vanGlass, sx * 0.945, 1.62, 0.34, 0.02, 0.68, 3.85, { outline: true, castShadow: false });
      for (const mz of [-0.95, 0.15, 1.25]) {
        addBox(g, em, em.vanDark, sx * 0.958, 1.62, mz, 0.012, 0.70, 0.06, { outline: false, castShadow: false });
      }
      // Front door handles + lower rocker trim strip
      addBox(g, em, em.vanDark, sx * 0.956, 1.08, -1.25, 0.02, 0.045, 0.13, { outline: false, castShadow: false });
      addBox(g, em, em.vanDark, sx * 0.945, 0.42,  0.02, 0.02, 0.08,  3.10, { outline: false, castShadow: false });
      // Twin-stalk commuter mirrors with chrome outer caps
      addBox(g, em, em.vanDark, sx * 1.06, 1.48, -1.78, 0.18, 0.03, 0.04, { outline: false });
      addBox(g, em, em.vanDark, sx * 1.14, 1.56, -1.78, 0.06, 0.24, 0.11);
      addBox(g, em, em.chrome,  sx * 1.14, 1.56, -1.84, 0.055, 0.22, 0.015, { outline: false, castShadow: false });
    }

    // Animatable Sliding Passenger Door panel on left side (-X in Thai RHD van!)
    const slideDoor = new THREE.Group();
    addBox(slideDoor, em, em.vanWhite, -0.955, 1.05, -0.35, 0.03, 1.38, 1.18);
    addBox(slideDoor, em, em.vanGlass, -0.970, 1.62, -0.35, 0.015, 0.64, 1.08, { outline: true, castShadow: false });
    addBox(slideDoor, em, em.vanDark,  -0.972, 1.04, -0.82, 0.02, 0.05, 0.14, { outline: false, castShadow: false });
    g.add(slideDoor);
    function setSlideDoorOpen(t = 0) {
      const k = Math.max(0, Math.min(1, t));
      slideDoor.position.set(-k * 0.10, 0, k * 1.08);
    }
    setSlideDoorOpen(slideDoorOpen);

    // Sculpted Roof Rear A/C Pod + Rear Roof Spoiler Lip
    addBox(g, em, em.vanWhite, 0, 2.34, 0.25, 1.24, 0.14, 1.85);
    addBox(g, em, em.vanDark,  0, 2.33, -0.68, 1.08, 0.08, 0.04, { outline: false, castShadow: false }); // AC vent intake
    addBox(g, em, em.vanWhite, 0, 2.24,  2.48, 1.64, 0.08, 0.18); // rear roof spoiler

    // Sloped Reflective Front Windshield Glass + Twin Wipers + White Triangle Sticker!
    const wsGroup = new THREE.Group();
    wsGroup.position.set(0, 1.77, -1.78);
    wsGroup.rotation.x = 0.54;
    addBox(wsGroup, em, em.vanGlass, 0, 0, 0, 1.66, 0.84, 0.03, { outline: true, castShadow: false });
    addBox(wsGroup, em, em.vanDark, -0.34, -0.34, -0.025, 0.56, 0.026, 0.02, { rz: 0.14, outline: false, castShadow: false });
    addBox(wsGroup, em, em.vanDark,  0.34, -0.34, -0.025, 0.56, 0.026, 0.02, { rz: 0.14, outline: false, castShadow: false });

    // HERO EP002 S14 & S20 CONTINUITY: Crisp White Triangle Sticker cleanly above lower-left wiper!
    if (whiteTriangleSticker) {
      const triShape = new THREE.Shape();
      triShape.moveTo(0, 0);
      triShape.lineTo(0.32, 0);
      triShape.lineTo(0.16, 0.28);
      triShape.closePath();
      const triGeo = new THREE.ShapeGeometry(triShape);
      const tri = new THREE.Mesh(triGeo, em.whiteTri);
      tri.position.set(0.74, -0.29, -0.032);
      tri.rotation.y = Math.PI;
      tri.add(new THREE.LineSegments(new THREE.EdgesGeometry(triGeo, 10), em.inkLine));
      wsGroup.add(tri);
    }
    g.add(wsGroup);

    // Front Chrome Grille, Multi-Reflector Headlights, Fog Lamps, Blinking Amber Turn/Hazard & Yellow Plate!
    addBox(g, em, em.vanDark, 0, 0.94, -2.59, 1.08, 0.28, 0.06);
    addBox(g, em, em.chrome,  0, 1.00, -2.628, 0.98, 0.045, 0.02, { outline: false, castShadow: false });
    addBox(g, em, em.chrome,  0, 0.91, -2.628, 0.98, 0.045, 0.02, { outline: false, castShadow: false });
    addBox(g, em, em.vanDark, 0, 0.56, -2.60, 1.76, 0.22, 0.05);
    addBox(g, em, em.plateYellow, 0, 0.56, -2.635, 0.40, 0.17, 0.02);
    for (const sx of [-1, 1]) {
      addBox(g, em, em.headlight, sx * 0.72, 0.96, -2.59, 0.34, 0.21, 0.06, { castShadow: false });
      // Round recessed lower fog lights in front bumper!
      addCyl(g, em, em.headlight, sx * 0.74, 0.56, -2.62, 0.055, 0.055, 0.03, 10, { rx: Math.PI / 2, castShadow: false });
      const blinkOn = hazardOn || (leftTurnOn && sx === 1);
      addBox(g, em, blinkOn ? em.amberBlink : em.vanDark, sx * 0.90, 0.96, -2.52, 0.10, 0.18, 0.14, { castShadow: false });
    }

    // Rear Reflective Window, Vertical Multi-Lens HiAce Taillights, Chrome Garnish, Bumper Step & Yellow Plate!
    addBox(g, em, em.vanGlass, 0, 1.66, 2.605, 1.54, 0.64, 0.03, { outline: true, castShadow: false });
    addBox(g, em, em.vanDark,  0, 1.38, 2.62, 0.42, 0.024, 0.02, { rz: -0.10, outline: false, castShadow: false }); // rear wiper
    addBox(g, em, stripeBMat,  0, 0.92, 2.61, 1.80, 0.16, 0.02, { outline: false, castShadow: false });
    addBox(g, em, stripeYMat,  0, 0.78, 2.61, 1.80, 0.09, 0.02, { outline: false, castShadow: false });
    addBox(g, em, em.chrome,   0, 1.06, 2.62, 0.78, 0.055, 0.025, { outline: false, castShadow: false }); // rear chrome handle garnish
    addBox(g, em, em.vanDark,  0, 0.48, 2.60, 1.84, 0.20, 0.05);
    addBox(g, em, em.plateYellow, 0, 0.62, 2.63, 0.40, 0.17, 0.02);
    for (const sx of [-1, 1]) {
      addBox(g, em, brakeOn ? em.brakeRed : em.vanDark, sx * 0.85, 1.12, 2.61, 0.16, 0.46, 0.05, { castShadow: false });
      const rBlink = hazardOn || (leftTurnOn && sx === 1);
      addBox(g, em, rBlink ? em.amberBlink : em.vanDark, sx * 0.85, 0.78, 2.61, 0.16, 0.18, 0.05, { castShadow: false });
    }

    // 4 Round 6-Lug Commuter Van Wheels (r = 0.36m)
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

    // Wet-road specular light reflections right under the commuter van!
    addWetVehicleGlow(g, em, { x: 0, z: 0, rotY: 0, hasHead: true, hasBrake: brakeOn, hasHazard: hazardOn || leftTurnOn });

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
   * 3. High-Detail Thai EXAT-Style Reflective Overhead Highway Gantry Sign
   *    (Double steel truss crossbeam + 3 hooded floodlights + reflective sheeting texture + route badge!)
   */
  function buildHighwayGantry(parent, em, {
    x = 0, y = 0, z = 0, spanW = 14, postH = 6.2,
    signW = 8.2, signH = 2.25,
    bgColor = PALETTE.signBlue, badgeText = 'S1',
    line1 = '↑ ทางด่วนพิเศษ • ดินแดง – บางนา',
    line2 = 'EXPRESSWAY  •  เปิดใช้งานปกติ',
    line2Color = '#f5d442',
  } = {}) {
    const g = new THREE.Group();
    g.position.set(x, y, z);

    // Steel truss gantry posts + upper/lower crossbeams + diagonal lattice bracing!
    const half = spanW / 2;
    addCyl(g, em, em.steelPole, -half, postH / 2, 0, 0.13, 0.15, postH, 8, { castShadow: false });
    addCyl(g, em, em.steelPole,  half, postH / 2, 0, 0.13, 0.15, postH, 8, { castShadow: false });
    addBox(g, em, em.steelPole, 0, postH - 0.18, 0, spanW + 0.4, 0.16, 0.22, { castShadow: false });
    addBox(g, em, em.steelPole, 0, postH - 0.92, 0, spanW + 0.4, 0.16, 0.22, { castShadow: false });
    // Diagonal truss struts across gantry span
    const segs = Math.max(4, Math.round(spanW / 1.8));
    for (let i = 0; i < segs; i++) {
      const sx = -half + (i + 0.5) * (spanW / segs);
      addBox(g, em, em.steelPole, sx, postH - 0.55, 0, 0.08, 0.88, 0.08, { rz: i % 2 === 0 ? 0.62 : -0.62, outline: false, castShadow: false });
    }

    // Reflective EXAT-style highway sign face canvas (768x224 high-res with panel seams, sheen & route badge!)
    const signTex = makeCanvasTex(768, 224, (c, w, h) => {
      const gr = c.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, bgColor);
      gr.addColorStop(1, '#0d3654');
      c.fillStyle = bgColor; c.fillRect(0, 0, w, h);
      // Subtle glossy wet diagonal reflective highway-sheeting sheen
      c.fillStyle = 'rgba(255,255,255,0.08)';
      c.beginPath(); c.moveTo(80, 0); c.lineTo(240, 0); c.lineTo(140, h); c.lineTo(0, h); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(480, 0); c.lineTo(545, 0); c.lineTo(445, h); c.lineTo(380, h); c.closePath(); c.fill();
      // Subtle vertical extruded aluminum sign slat seams
      c.strokeStyle = 'rgba(10,20,26,0.22)'; c.lineWidth = 2;
      for (let sx = 128; sx < w; sx += 128) { c.beginPath(); c.moveTo(sx, 12); c.lineTo(sx, h - 12); c.stroke(); }
      // Crisp double white reflective highway border
      c.strokeStyle = '#ffffff'; c.lineWidth = 8; c.strokeRect(12, 12, w - 24, h - 24);
      c.strokeStyle = 'rgba(255,255,255,0.45)'; c.lineWidth = 2; c.strokeRect(22, 22, w - 44, h - 44);
      // Route shield badge on top-left (EXAT-style S1 / E1 pill!)
      if (badgeText) {
        c.fillStyle = '#f5d442'; c.fillRect(36, 36, 78, 56);
        c.strokeStyle = '#102026'; c.lineWidth = 4; c.strokeRect(36, 36, 78, 56);
        c.fillStyle = '#102026'; c.font = 'bold 34px monospace'; c.textAlign = 'center';
        c.fillText(badgeText, 75, 76);
      }
      // Crisp Thai main headline + English/Status subline
      c.fillStyle = '#ffffff';
      c.font = 'bold 42px "Noto Sans Thai", system-ui, sans-serif';
      c.textAlign = 'center';
      c.fillText(line1, badgeText ? w / 2 + 28 : w / 2, 102);
      c.fillStyle = line2Color;
      c.font = 'bold 28px "Noto Sans Thai", sans-serif';
      c.fillText(line2, badgeText ? w / 2 + 28 : w / 2, 166);
      // Subtle warm bottom uplight gradient from sign floodlights!
      const upG = c.createLinearGradient(0, h - 68, 0, h);
      upG.addColorStop(0, 'rgba(255,240,190,0)'); upG.addColorStop(1, 'rgba(255,240,190,0.20)');
      c.fillStyle = upG; c.fillRect(16, h - 68, w - 32, 52);
    }, 1, 1, false);

    // Sign backing housing + reflective face + 3 hooded floodlight brackets below!
    addBox(g, em, em.vanDark, 0, postH - 0.55, 0.24, signW + 0.16, signH + 0.14, 0.12, { castShadow: false });
    const face = new THREE.Mesh(
      new THREE.PlaneGeometry(signW, signH),
      new THREE.MeshStandardMaterial({
        map: signTex, emissive: new THREE.Color('#ffffff'), emissiveMap: signTex, emissiveIntensity: 0.52,
        roughness: 0.34, metalness: 0.12, envMapIntensity: 0.95,
      })
    );
    face.position.set(0, postH - 0.55, 0.315);
    g.add(face);
    // 3 hooded sign floodlights mounted on steel arms along bottom edge of sign!
    for (const fx of [-signW * 0.32, 0, signW * 0.32]) {
      addBox(g, em, em.steelPole, fx, postH - 0.55 - signH / 2 - 0.12, 0.52, 0.06, 0.06, 0.56, { outline: false, castShadow: false });
      addBox(g, em, em.vanDark,   fx, postH - 0.55 - signH / 2 - 0.06, 0.78, 0.26, 0.14, 0.16, { castShadow: false });
      addBox(g, em, em.lampGlow,  fx, postH - 0.55 - signH / 2 + 0.01, 0.74, 0.20, 0.04, 0.10, { outline: false, castShadow: false });
    }

    parent.add(g);
    return g;
  }

  /**
   * 4. Complete Bangkok Elevated Expressway Viaduct + Sloped On-Ramp Bottleneck Mouth (v2 Textured & Lit!).
   */
  function buildExpresswayBottleneck(parent, em) {
    const g = new THREE.Group();

    // A. Ground-Level Wet Rainy Bangkok Arterial Road with Puddle Roughness Map + Storm Drains!
    const ground = new THREE.Mesh(
      new THREE.PlaneGeometry(58, 64),
      new THREE.MeshStandardMaterial({ color: '#1a2b33', roughnessMap: em.rampRoad.roughnessMap, roughness: 0.78, metalness: 0.08, envMapIntensity: 0.85 })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.set(-2, 0, 2);
    ground.receiveShadow = true;
    g.add(ground);

    const approachRoad = new THREE.Mesh(new THREE.PlaneGeometry(13.5, 42), em.rampRoad);
    approachRoad.rotation.x = -Math.PI / 2;
    approachRoad.position.set(1.2, 0.015, 7.5);
    approachRoad.receiveShadow = true;
    g.add(approachRoad);

    // Roadside metal storm-drain grates along right curb
    for (let dz = -6; dz <= 18; dz += 6) {
      addBox(g, em, em.vanDark, 7.65, 0.022, dz, 0.65, 0.015, 1.05, { castShadow: false });
    }

    // Weathered Yellow Hatched Keep-Clear Box right at the bottleneck entry mouth!
    const hatch = new THREE.Mesh(new THREE.PlaneGeometry(7.2, 5.4), em.hatchBox);
    hatch.rotation.x = -Math.PI / 2;
    hatch.position.set(0.2, 0.024, -2.2);
    g.add(hatch);

    // Right sidewalk + red-white Bangkok curb along x = +8.2
    addBox(g, em, em.deck, 10.6, 0.10, 6.0, 4.8, 0.20, 44, { castShadow: false });
    for (let cz = -14; cz <= 26; cz += 1.6) {
      const isRed = Math.round(cz / 1.6) % 2 === 0;
      addBox(g, em, new THREE.MeshStandardMaterial({ color: isRed ? '#c6352e' : '#e6eeec', roughness: 0.64 }), 8.15, 0.10, cz, 0.22, 0.21, 1.58, { outline: false, castShadow: false });
    }

    // B. Elevated Bangkok Expressway Viaduct Deck (y = 7.6m, running LEFT-TO-RIGHT along z = -15m!)
    const deckY = 7.6;
    const deckZ = -15.0;
    addBox(g, em, em.pier, 0, deckY - 0.82, deckZ, 96, 1.28, 11.2);
    addBox(g, em, em.deck, 0, deckY - 0.08, deckZ, 96, 0.30, 14.4);
    // Drainage scupper pipes & expansion ribs under concrete viaduct deck
    for (let dx = -28; dx <= 28; dx += 8) {
      addBox(g, em, em.vanDark, dx, deckY - 0.32, deckZ + 6.3, 0.16, 0.42, 0.16, { outline: false, castShadow: false });
    }
    // Wet 4-lane upper expressway asphalt surface
    const upperAsph = new THREE.Mesh(new THREE.PlaneGeometry(96, 13.0), em.upperRoad);
    upperAsph.rotation.x = -Math.PI / 2;
    upperAsph.position.set(0, deckY + 0.08, deckZ);
    g.add(upperAsph);
    // Weathered concrete parapet walls + galvanized steel safety rail on top!
    addBox(g, em, em.deck, 0, deckY + 0.56, deckZ + 6.95, 96, 1.05, 0.34);
    addBox(g, em, em.deck, 0, deckY + 0.56, deckZ - 6.95, 96, 1.05, 0.34);
    addBox(g, em, em.steelPole, 0, deckY + 1.26, deckZ + 6.95, 96, 0.08, 0.08, { outline: false, castShadow: false });
    for (let rx = -32; rx <= 32; rx += 4) {
      addBox(g, em, em.steelPole, rx, deckY + 1.15, deckZ + 6.95, 0.07, 0.24, 0.07, { outline: false, castShadow: false });
    }

    // Tall Arched Galvanized Bangkok Expressway Streetlamps + Warm Rain-Mist Light Cones!
    for (let lx = -26; lx <= 26; lx += 13) {
      addCyl(g, em, em.steelPole, lx, deckY + 3.2, deckZ + 6.95, 0.08, 0.11, 5.2, 8, { castShadow: false });
      addBox(g, em, em.steelPole, lx, deckY + 5.75, deckZ + 5.95, 0.10, 0.10, 2.1, { rx: 0.15, outline: false, castShadow: false });
      addBox(g, em, em.lampGlow,  lx, deckY + 5.55, deckZ + 5.05, 0.38, 0.11, 0.56, { outline: false, castShadow: false });
      // Painterly warm golden rain-mist light cone beneath each highway lamp!
      const cone = new THREE.Mesh(new THREE.ConeGeometry(3.2, 5.4, 16, 1, true), em.lampCone);
      cone.position.set(lx, deckY + 2.85, deckZ + 5.05);
      g.add(cone);
    }
    // Warm highway sodium point lights illuminating upper deck & lower bottleneck mouth!
    const upperLampL = new THREE.PointLight('#ffd082', 2.4, 24, 1.5);
    upperLampL.position.set(-4.0, deckY + 4.8, deckZ + 4.0);
    g.add(upperLampL);
    const mouthLampL = new THREE.PointLight('#ffca74', 2.6, 20, 1.4);
    mouthLampL.position.set(1.0, 5.4, -1.5);
    g.add(mouthLampL);

    // Massive Fluted Concrete Expressway T-Piers seated on RAISED BLACK-AND-WHITE JERSEY MEDIAN ISLANDS!
    for (const px of [-24, -11, 2.5, 16]) {
      addBox(g, em, em.pier, px, 0.12, deckZ, 3.8, 0.24, 5.4);
      for (let i = -2; i <= 2; i++) {
        addBox(g, em, new THREE.MeshStandardMaterial({ color: i % 2 === 0 ? '#18242a' : '#e6eeec', roughness: 0.72 }), px + i * 0.72, 0.12, deckZ + 2.72, 0.70, 0.24, 0.10, { outline: false, castShadow: false });
      }
      addBox(g, em, em.pier, px, 0.56, deckZ, 2.55, 0.68, 3.35);
      addBox(g, em, em.pier, px, 3.65, deckZ, 1.95, 5.55, 2.55);
      addBox(g, em, em.deck, px, 6.45, deckZ, 2.35, 0.92, 10.6);
      // Reflective amber cat's-eye road-safety strip on front of Jersey plinth
      addBox(g, em, em.amberBlink, px, 0.68, deckZ + 1.70, 0.55, 0.14, 0.04, { outline: false, castShadow: false });
    }

    // C. Sloped Concrete Expressway On-Ramp (climbing cleanly from mouth to elevated viaduct!)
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
    // Steel guardrail atop sloped ramp parapets + amber reflector studs every 4m!
    addBox(rampSlope, em, em.steelPole, -3.65, 1.14, 0, 0.07, 0.07, rampLen, { outline: false, castShadow: false });
    addBox(rampSlope, em, em.steelPole,  3.65, 1.14, 0, 0.07, 0.07, rampLen, { outline: false, castShadow: false });
    for (let sz = -rampLen / 2 + 2; sz < rampLen / 2; sz += 4.5) {
      addBox(rampSlope, em, em.amberBlink, -3.45, 0.72, sz, 0.04, 0.14, 0.22, { outline: false, castShadow: false });
      addBox(rampSlope, em, em.amberBlink,  3.45, 0.72, sz, 0.04, 0.14, 0.22, { outline: false, castShadow: false });
    }
    rampG.add(rampSlope);
    for (const rz of [-8, -16, -24]) {
      const h = (-rz / rampLen) * rampRise;
      addBox(rampG, em, em.pier, 0, h / 2, rz, 2.2, h, 1.6);
    }
    // Weathered yellow-black crash-nose Jersey barriers with blinking amber warning beacons on top!
    addBox(rampG, em, em.chevron,  3.95, 0.55, 1.35, 0.92, 1.08, 2.45);
    addBox(rampG, em, em.chevron, -3.95, 0.55, 1.15, 0.82, 1.08, 2.15);
    addCyl(rampG, em, em.amberBlink,  3.95, 1.22, 2.15, 0.09, 0.11, 0.22, 10, { castShadow: false });
    addCyl(rampG, em, em.amberBlink, -3.95, 1.22, 1.85, 0.09, 0.11, 0.22, 10, { castShadow: false });
    g.add(rampG);

    // D. High-Detail Reflective Thai EXAT-Style Overhead Gantry Signs (with Truss & Floodlights!)
    buildHighwayGantry(g, em, {
      x: -2.2, y: deckY, z: deckZ + 6.8, spanW: 14.5, postH: 6.4,
      signW: 8.6, signH: 2.35,
      bgColor: PALETTE.signBlue, badgeText: 'S1',
      line1: '↑ ทางด่วนพิเศษ • ดินแดง – บางนา',
      line2: 'EXPRESSWAY  •  เปิดใช้งานปกติ',
      line2Color: '#f5d442',
    });
    buildHighwayGantry(g, em, {
      x: -1.4, y: 0, z: -4.4, spanW: 8.8, postH: 5.4,
      signW: 5.4, signH: 1.62,
      bgColor: PALETTE.signGreen, badgeText: '',
      line1: '↖ ทางขึ้นทางด่วน',
      line2: '● ช่องทางเปิดใช้งานปกติ (OPEN)',
      line2Color: '#a6ffc8',
    });

    // E. Bottleneck Funnel Orange Traffic Cones & Reflective Split-Island Chevron Sign!
    const coneCoords = [
      [3.8, -3.4], [4.5, -1.4], [5.1, 0.8], [5.5, 3.0],
      [-5.2, -2.5], [-5.2, 0.0], [-5.2, 2.5],
    ];
    for (const [cx, cz] of coneCoords) buildTrafficCone(g, em, cx, cz);

    const chevSignTex = makeCanvasTex(160, 160, (c, w, h) => {
      c.fillStyle = PALETTE.chevronY; c.fillRect(0, 0, w, h);
      c.fillStyle = 'rgba(255,255,255,0.16)';
      c.beginPath(); c.moveTo(0, 0); c.lineTo(80, 0); c.lineTo(25, h); c.lineTo(0, h); c.closePath(); c.fill();
      c.strokeStyle = PALETTE.ink; c.lineWidth = 8; c.strokeRect(4, 4, w - 8, h - 8);
      c.fillStyle = '#142026';
      c.beginPath();
      c.moveTo(118, 26); c.lineTo(74, 26); c.lineTo(32, 80); c.lineTo(74, 134); c.lineTo(118, 134); c.lineTo(76, 80);
      c.closePath(); c.fill();
    }, 1, 1, false);
    addCyl(g, em, em.steelPole, 4.35, 1.15, -3.85, 0.045, 0.045, 2.3, 8, { castShadow: false });
    const cs = new THREE.Mesh(
      new THREE.PlaneGeometry(0.95, 0.95),
      new THREE.MeshStandardMaterial({ map: chevSignTex, emissive: '#ffffff', emissiveMap: chevSignTex, emissiveIntensity: 0.35, roughness: 0.38 })
    );
    cs.position.set(4.35, 1.85, -3.80); g.add(cs);

    parent.add(g);
    return { group: g, deckY, deckZ };
  }

  global.F3ExpresswayKit = {
    PALETTE,
    createExpresswayMaterials,
    addWetVehicleGlow,
    buildThaiCommuterVan,
    buildTrafficCone,
    buildHighwayGantry,
    buildExpresswayBottleneck,
  };
})(window);
