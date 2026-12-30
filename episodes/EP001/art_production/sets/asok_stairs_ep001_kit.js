/**
 * EP001 Production Art — Reusable 3D Asok Stairs & Skywalk Kit (P0-4)
 * Coordinates 100% locked to ASOK_BLOCKOUT_SPEC.json (6f07468) and OneScene s19_21_stage.js (bf54b40).
 *
 * Strictly preserves:
 *   - Upper deck z=[1.20..7.54], y=0.0
 *   - NO platform column at (4.65, y, 7.20) (keeps stair entry & x=4.70 return lane clear)
 *   - 9 upper treads z=7.68..9.92, y=-0.16..-1.44
 *   - Mid landing x=[4.05..6.28], z=[10.06..12.20], y=-1.60
 *   - 10 lower street treads descending -X x=[1.25..4.05], y=-1.60..-3.20
 *   - 3 sloped handrails at x=6.00 (Hero Left), x=5.15 (Center), x=4.30 (Right)
 *
 * Adds missing EP001 V4 production elements (without duplicating s19_21_stage.js):
 *   1) S01 Hero Wet Rail detail (base flanges, bolts, specular rain crest, hanging droplets, vibration hook)
 *   2) S02 Overhead Skywalk Bridge / Concourse Canopy framing downward onto same rail
 *   3) Real F3 sign housings for bts_sign_e4_asok + sign_return_to_kheha_landing_decal
 */
(function (root) {
  'use strict';

  const RAIL_SLOPE = 0.16 / 0.28;

  function railY(z) {
    return 0.92 - (z - 7.54) * RAIL_SLOPE;
  }

  function surfaceYAt(x, z) {
    if (z < 7.54) return 0.0;
    if (z < 10.06) {
      const m = Math.max(0, Math.min(8, Math.floor((z - 7.54) / 0.28)));
      return -0.16 * (m + 1);
    }
    if (x >= 4.05) return -1.60;
    const mLower = Math.max(0, Math.min(9, Math.floor((4.05 - x) / 0.28)));
    return -1.60 - 0.16 * (mLower + 1);
  }

  function buildAsokStairs3D(T, opts = {}) {
    const ink = opts.ink || '#0B1C29';
    const makeMat = opts.material || ((o, isLine) => isLine ? new T.LineBasicMaterial(o) : new T.MeshBasicMaterial(o));
    const includeHeroS01Rail = opts.heroS01Rail !== false;
    const includeSkywalkS02 = opts.skywalkS02 !== false;
    const includeGridlockStreet = opts.gridlockStreet !== false;

    const rootGrp = new T.Group();
    rootGrp.name = 'asok_stairs_ep001_kit';
    const edgeMat = makeMat({ color: ink }, true);

    const addBox = (parent, w, h, d, x, y, z, color, outline = true, extra = {}) => {
      const geo = new T.BoxGeometry(w, h, d);
      const mesh = new T.Mesh(geo, makeMat(Object.assign({ color }, extra)));
      mesh.position.set(x, y, z);
      if (outline) mesh.add(new T.LineSegments(new T.EdgesGeometry(geo), edgeMat));
      parent.add(mesh);
      return mesh;
    };

    const addCylBetween = (parent, p0, p1, radius, color, outline = true) => {
      const v0 = new T.Vector3(...p0), v1 = new T.Vector3(...p1);
      const dir = v1.clone().sub(v0);
      const len = dir.length();
      const mesh = new T.Mesh(new T.CylinderGeometry(radius, radius, len, 12), makeMat({ color }));
      mesh.position.copy(v0.clone().add(v1).multiplyScalar(0.5));
      mesh.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), dir.normalize());
      parent.add(mesh);
      if (outline) {
        const lg = new T.BufferGeometry().setFromPoints([
          v0.clone().add(new T.Vector3(0, -radius - 0.002, 0)),
          v1.clone().add(new T.Vector3(0, -radius - 0.002, 0)),
        ]);
        parent.add(new T.Line(lg, edgeMat));
      }
      return mesh;
    };

    // -------------------------------------------------------------------------
    // 1. Upper Platform Deck (z=[1.20..7.54], y=0.0) — NO column at z=7.20!
    // -------------------------------------------------------------------------
    const upperGrp = new T.Group();
    upperGrp.name = 'asok_upper_platform';
    rootGrp.add(upperGrp);

    addBox(upperGrp, 4.80, 0.24, 6.34, 3.88, -0.12, 4.37, '#878f93');
    addBox(upperGrp, 4.80, 0.14, 6.34, 3.88, 3.62, 4.37, '#344452');
    // Single verified non-colliding column at z=2.40 ONLY
    addBox(upperGrp, 0.42, 3.60, 0.42, 4.65, 1.80, 2.40, '#728088');
    // PSD silhouette on x=1.65
    addBox(upperGrp, 0.12, 1.45, 6.00, 1.65, 0.725, 4.20, '#5a6b75');
    addBox(upperGrp, 0.06, 0.08, 6.00, 1.65, 1.42, 4.20, '#e7ad28', false);
    // Outer platform railing along x=6.25
    for (const h of [0.35, 0.70, 1.08]) addCylBetween(upperGrp, [6.25, h, 1.40], [6.25, h, 7.50], 0.024, '#9eabae');
    for (const pz of [2.40, 4.80, 7.20]) addCylBetween(upperGrp, [6.25, 0.0, pz], [6.25, 1.08, pz], 0.024, '#7d8c94');
    // Platform fluorescent lights & yellow tactile guidance strips
    for (const pz of [2.40, 4.80, 6.60]) {
      addBox(upperGrp, 0.26, 0.05, 1.08, 2.75, 3.38, pz, '#fff2cf', false);
      addBox(upperGrp, 0.26, 0.05, 1.08, 5.45, 3.38, pz, '#fff2cf', false);
    }
    addBox(upperGrp, 0.28, 0.006, 6.00, 2.00, 0.003, 4.40, '#e7ad28', false);
    addBox(upperGrp, 0.28, 0.006, 5.80, 3.50, 0.003, 4.50, '#e7ad28', false);
    addBox(upperGrp, 1.80, 0.008, 0.22, 5.15, 0.004, 7.42, '#e7ad28', false);

    // -------------------------------------------------------------------------
    // 2. Upper Stair Run (9 treads, z=7.68..9.92, y=-0.16..-1.44)
    // -------------------------------------------------------------------------
    const stairsGrp = new T.Group();
    stairsGrp.name = 'asok_upper_stairs';
    rootGrp.add(stairsGrp);

    for (let m = 0; m < 9; m++) {
      const zc = 7.68 + 0.28 * m;
      const topY = -0.16 * (m + 1);
      const treadCol = m % 2 === 0 ? '#8c9498' : '#7f888d';
      const hBlock = Math.max(0.18, topY - (-1.92));
      addBox(stairsGrp, 1.80, hBlock, 0.28, 5.15, topY - hBlock * 0.5, zc, treadCol);
      // Yellow anti-slip stair nosing
      addBox(stairsGrp, 1.78, 0.014, 0.048, 5.15, topY + 0.007, zc + 0.114, '#e7ad28', false);
      // Wet puddle sheen patch on selected treads for 18:00 rain look
      if (m % 2 === 1) {
        addBox(stairsGrp, 0.72, 0.003, 0.12, 5.38 - (m % 3) * 0.22, topY + 0.002, zc - 0.02, '#9fb6c6', false, {
          transparent: true, opacity: 0.26, depthWrite: false,
        });
      }
    }
    // Far concrete stringer (-X side)
    addBox(stairsGrp, 0.10, 0.22, 2.66, 4.20, -0.78, 8.74, '#5a666f');
    addBox(stairsGrp, 0.12, 0.55, 2.60, 4.14, -0.92, 8.70, '#445462');

    // -------------------------------------------------------------------------
    // 3. Mid Landing & Cutaway Group for S20 MS Side Shot
    // -------------------------------------------------------------------------
    const landingGrp = new T.Group();
    landingGrp.name = 'asok_mid_landing';
    rootGrp.add(landingGrp);

    addBox(landingGrp, 2.23, 0.34, 2.14, 5.165, -1.77, 11.13, '#7b858b');
    addBox(landingGrp, 0.24, 0.006, 1.35, 5.55, -1.597, 10.75, '#d9b13b', false);
    addBox(landingGrp, 0.24, 0.006, 1.35, 4.70, -1.597, 10.75, '#d9b13b', false);
    addBox(landingGrp, 1.65, 0.006, 0.24, 4.88, -1.597, 11.42, '#d9b13b', false);
    addBox(landingGrp, 2.23, 0.10, 0.10, 5.165, -1.55, 12.15, '#4e5b64');

    const s20CutawayRail = new T.Group();
    s20CutawayRail.name = 'landing_outer_balustrade_cutaway_in_s20';
    rootGrp.add(s20CutawayRail);
    addBox(s20CutawayRail, 0.10, 0.22, 2.66, 6.10, -0.78, 8.74, '#5a666f');
    addBox(s20CutawayRail, 0.018, 0.88, 2.08, 6.23, -1.06, 11.13, '#9ec4d0', false, {
      transparent: true, opacity: 0.15, depthWrite: false,
    });
    addBox(s20CutawayRail, 2.14, 0.88, 0.018, 5.165, -1.06, 12.15, '#9ec4d0', false, {
      transparent: true, opacity: 0.15, depthWrite: false,
    });
    for (const [p0, p1, r, col] of [
      [[6.23, -0.58, 10.06], [6.23, -0.58, 12.15], 0.028, '#cbd4d8'],
      [[6.23, -0.58, 12.15], [4.05, -0.58, 12.15], 0.028, '#cbd4d8'],
      [[6.23, -1.52, 10.10], [6.23, -0.58, 10.10], 0.020, '#87959d'],
      [[6.23, -1.52, 11.13], [6.23, -0.58, 11.13], 0.020, '#87959d'],
      [[6.23, -1.52, 12.15], [6.23, -0.58, 12.15], 0.020, '#87959d'],
    ]) addCylBetween(s20CutawayRail, p0, p1, r, col);

    // -------------------------------------------------------------------------
    // 4. Three Sloped Handrails + S01 Hero Wet Rail Upgrade (x=6.00)
    // -------------------------------------------------------------------------
    const staticSideCutaway = new T.Group();
    staticSideCutaway.name = 'static_diagnostic_near_rail_cutaway';
    rootGrp.add(staticSideCutaway);

    const heroRailGrp = new T.Group();
    heroRailGrp.name = 's01_hero_wet_rail_x600';
    staticSideCutaway.add(heroRailGrp);

    // Near curb in static cutaway
    addBox(staticSideCutaway, 0.10, 0.10, 2.14, 6.23, -1.55, 11.13, '#4e5b64');

    for (const [rx, radSize, col] of [[6.00, 0.032, '#e8eef0'], [5.15, 0.028, '#d4dde0'], [4.30, 0.026, '#c6d1d5']]) {
      const targetParent = rx === 6.00 ? heroRailGrp : stairsGrp;
      addCylBetween(targetParent, [rx, railY(7.40), 7.40], [rx, railY(10.06), 10.06], radSize, col);
      addCylBetween(targetParent, [rx, railY(10.06), 10.06], [rx, railY(10.06), 10.22], radSize, col);
      for (const pz of [7.68, 8.52, 9.36, 9.92]) {
        const pyBot = surfaceYAt(rx, pz);
        addCylBetween(targetParent, [rx, pyBot, pz], [rx, railY(pz), pz], 0.019, '#88969e');
        if (rx === 6.00 && includeHeroS01Rail) {
          // Machined stainless base flange + mounting bracket + weld collar for S01 CU
          addBox(heroRailGrp, 0.095, 0.016, 0.095, rx, pyBot + 0.008, pz, '#6d7c86');
          for (const [bx, bz] of [[-0.03, -0.03], [0.03, -0.03], [-0.03, 0.03], [0.03, 0.03]]) {
            addBox(heroRailGrp, 0.014, 0.012, 0.014, rx + bx, pyBot + 0.020, pz + bz, '#9fb0ba', false);
          }
          // Upper saddle bracket meeting handrail underside
          addBox(heroRailGrp, 0.048, 0.032, 0.056, rx, railY(pz) - 0.036, pz, '#9aa8b0');
        }
      }
      if (rx === 6.00 && includeHeroS01Rail) {
        // S01 CU wet specular top crest & rain droplets hanging along grip zone z=[8.20..9.25]
        addCylBetween(heroRailGrp, [rx, railY(7.42) + 0.029, 7.42], [rx, railY(10.04) + 0.029, 10.04], 0.007, '#ffffff', false);
        // Subtle tactile grip collar highlight
        addCylBetween(heroRailGrp, [rx, railY(8.35), 8.35], [rx, railY(9.20), 9.20], radSize + 0.003, '#dce9ef', false);
        // Hanging rain droplets under hero rail for macro S01 F0-35
        const dropMat = makeMat({ color: '#c6ecff', transparent: true, opacity: 0.78 });
        for (let k = 0; k < 11; k++) {
          const dz = 8.18 + k * 0.105;
          const dy = railY(dz) - radSize - 0.009;
          const drop = new T.Mesh(new T.SphereGeometry(0.006 + (k % 3) * 0.002, 8, 8), dropMat);
          drop.scale.set(0.85, 1.45, 0.85);
          drop.position.set(rx + ((k % 2) ? 0.005 : -0.005), dy, dz);
          heroRailGrp.add(drop);
        }
      }
    }

    // -------------------------------------------------------------------------
    // 5. Lower Street Stair Branch (-X, x=[1.25..4.05], y=-1.60 -> -3.20)
    // -------------------------------------------------------------------------
    const lowerGrp = new T.Group();
    lowerGrp.name = 'asok_lower_street_stairs';
    rootGrp.add(lowerGrp);

    for (let m = 0; m < 10; m++) {
      const xc = 4.05 - 0.14 - 0.28 * m;
      const topY = -1.60 - 0.16 * (m + 1);
      const hBlock = Math.max(0.18, topY - (-3.50));
      addBox(lowerGrp, 0.28, hBlock, 1.55, xc, topY - hBlock * 0.5, 11.425, m % 2 === 0 ? '#747e84' : '#687379');
      addBox(lowerGrp, 0.048, 0.014, 1.52, xc - 0.114, topY + 0.007, 11.425, '#d9a426', false);
    }
    for (const rz of [10.70, 12.15]) {
      addCylBetween(lowerGrp, [4.05, -0.70, rz], [1.25, -2.30, rz], 0.024, '#c0cbd0');
      for (const px of [3.95, 2.95, 1.95]) {
        const pyBot = -1.60 - ((4.05 - px) / 2.80) * 1.60;
        addCylBetween(lowerGrp, [px, pyBot, rz], [px, pyBot + 0.90, rz], 0.018, '#7b8a92');
      }
    }

    // -------------------------------------------------------------------------
    // 6. Wet Sukhumvit Gridlock Street Context (y=-3.20, S02 & S15/S19 bg)
    // -------------------------------------------------------------------------
    if (includeGridlockStreet) {
      const streetGrp = new T.Group();
      streetGrp.name = 'sukhumvit_gridlock_street';
      rootGrp.add(streetGrp);
      addBox(streetGrp, 28.0, 0.14, 30.0, 3.0, -3.27, 10.0, '#1c2633', false);
      // Rain sheen strips reflecting red tail-lights
      for (const [cx, cz] of [[0.6, 11.1], [0.6, 11.8], [-1.4, 11.2], [-1.4, 11.9], [-0.3, 12.9], [-2.8, 10.4], [-2.8, 12.2]]) {
        addBox(streetGrp, 0.65, 0.34, 1.15, cx, -2.99, cz, '#28323e', false);
        addBox(streetGrp, 0.12, 0.09, 0.14, cx + 0.28, -2.92, cz - 0.34, '#e8483c', false);
        addBox(streetGrp, 0.12, 0.09, 0.14, cx + 0.28, -2.92, cz + 0.34, '#e8483c', false);
        addBox(streetGrp, 0.95, 0.008, 0.18, cx + 0.62, -3.19, cz - 0.34, '#8e2a28', false, { transparent: true, opacity: 0.45 });
      }
    }

    // -------------------------------------------------------------------------
    // 7. Canopy + S02 Overhead Skywalk Bridge Context (Framing S02 crane_drop)
    // -------------------------------------------------------------------------
    const skywalkGrp = new T.Group();
    skywalkGrp.name = 'asok_canopy_and_skywalk_s02';
    rootGrp.add(skywalkGrp);

    // Stair roof canopy
    addBox(skywalkGrp, 3.40, 0.12, 5.40, 5.10, 3.35, 10.00, '#2a3743', true);
    for (const pz of [8.20, 9.80, 11.30]) {
      addBox(skywalkGrp, 1.40, 0.06, 0.22, 5.15, 3.22 - (pz - 7.50) * 0.20, pz, '#fff2cf', false);
    }
    // Steel landing canopy posts at back-left corner only (never z=7.20)
    addCylBetween(skywalkGrp, [4.06, -1.60, 10.12], [4.06, 2.75, 10.12], 0.07, '#4c5c68');
    addCylBetween(skywalkGrp, [4.06, -1.60, 12.14], [4.06, 2.75, 12.14], 0.07, '#4c5c68');

    if (includeSkywalkS02) {
      // S02 Overhead BTS Concourse / Skywalk Steel Beam Framing (y=3.65..4.15, z=6.2..7.5)
      addBox(skywalkGrp, 6.20, 0.36, 0.34, 4.30, 3.82, 7.28, '#263544');
      addBox(skywalkGrp, 6.20, 0.09, 0.40, 4.30, 3.60, 7.28, '#84c341', false); // Sukhumvit green fascia accent
      // Rain gutter fascia & cross ribs visible from S02 high crane angle
      for (const rx of [2.40, 3.80, 5.15, 6.50]) {
        addBox(skywalkGrp, 0.14, 0.20, 3.60, rx, 3.52, 8.90, '#334352');
      }
      // Side elevated skywalk balustrade extending +X (towards Asok skywalk bridge)
      addBox(skywalkGrp, 3.80, 0.24, 3.20, 8.15, -0.12, 5.40, '#6e7880');
      addBox(skywalkGrp, 3.80, 0.96, 0.06, 8.15, 0.48, 7.00, '#86a6b4', true, { transparent: true, opacity: 0.24 });
      addCylBetween(skywalkGrp, [6.25, 1.02, 7.00], [10.05, 1.02, 7.00], 0.028, '#cad4d8');
      // Warm streetlamp glow bars on skywalk bridge
      addBox(skywalkGrp, 1.60, 0.06, 0.22, 8.15, 3.35, 5.60, '#ffe8b5', false);
    }

    // -------------------------------------------------------------------------
    // 8. Real Sign Mounts (Accepts PNG Textures for E4 Asok & To Kheha)
    // -------------------------------------------------------------------------
    const signMountsGrp = new T.Group();
    signMountsGrp.name = 'asok_sign_mounts';
    rootGrp.add(signMountsGrp);

    // Default fallback housing boxes (replaced/textured via mountSigns)
    const khehaHousing = addBox(signMountsGrp, 1.38, 0.40, 0.09, 4.58, 0.85, 10.12, '#152739');
    const khehaFace = new T.Mesh(new T.PlaneGeometry(1.32, 0.35), makeMat({ color: '#1b3852', fog: false }));
    khehaFace.position.set(4.58, 0.85, 10.168);
    signMountsGrp.add(khehaFace);
    // Struts for Kheha sign
    addCylBetween(signMountsGrp, [4.12, 1.05, 10.12], [4.12, 2.55, 10.12], 0.022, '#2d3d4a');
    addCylBetween(signMountsGrp, [5.04, 1.05, 10.12], [5.04, 2.55, 10.12], 0.022, '#2d3d4a');

    // Overhead E4 Asok sign above stairhead
    const asokHousing = addBox(signMountsGrp, 1.72, 0.56, 0.09, 5.15, 2.75, 7.12, '#152739');
    const asokFace = new T.Mesh(new T.PlaneGeometry(1.66, 0.50), makeMat({ color: '#1b3852', fog: false }));
    asokFace.position.set(5.15, 2.75, 7.168);
    signMountsGrp.add(asokFace);
    addCylBetween(signMountsGrp, [4.58, 3.03, 7.12], [4.58, 3.60, 7.12], 0.024, '#2d3d4a');
    addCylBetween(signMountsGrp, [5.72, 3.03, 7.12], [5.72, 3.60, 7.12], 0.024, '#2d3d4a');

    // V5.1 S20 Street Exit sign at landing lower-stair mouth [4.08, 0.55, 11.42] (NO unverified Exit #)
    const streetExitHousing = addBox(signMountsGrp, 0.09, 0.36, 1.16, 4.08, 0.55, 11.42, '#152739');
    const streetExitFace = new T.Mesh(new T.PlaneGeometry(1.10, 0.32), makeMat({ color: '#193245', fog: false }));
    streetExitFace.position.set(4.128, 0.55, 11.42);
    streetExitFace.rotation.y = Math.PI / 2;
    signMountsGrp.add(streetExitFace);
    addCylBetween(signMountsGrp, [4.08, 0.73, 11.02], [4.08, 2.65, 11.02], 0.020, '#2d3d4a');
    addCylBetween(signMountsGrp, [4.08, 0.73, 11.82], [4.08, 2.65, 11.82], 0.020, '#2d3d4a');

    function mountSigns({ khehaTex, asokTex, exitStreetTex } = {}) {
      if (khehaTex) {
        khehaFace.material = makeMat({ map: khehaTex, fog: false });
        khehaFace.material.needsUpdate = true;
      }
      if (asokTex) {
        asokFace.material = makeMat({ map: asokTex, fog: false });
        asokFace.material.needsUpdate = true;
      }
      if (exitStreetTex) {
        streetExitFace.material = makeMat({ map: exitStreetTex, fog: false });
        streetExitFace.material.needsUpdate = true;
      }
    }

    function setRailVibration(phaseRad, ampM = 0.0045) {
      heroRailGrp.position.x = Math.sin(phaseRad) * ampM;
      heroRailGrp.position.y = Math.cos(phaseRad * 1.7) * (ampM * 0.45);
    }

    const anchors = {
      s01HeroRailGrip: [6.00, railY(8.68), 8.68],
      s01SuggestedCamEye: [5.56, railY(8.46) - 0.04, 8.26],
      s01SuggestedCamTarget: [6.00, railY(8.78), 8.78],
      s02SuggestedCamEye: [6.80, 3.15, 11.40],
      s02SuggestedCamTarget: [5.25, -0.45, 8.40],
      stairTopEntry: [5.15, 0.0, 7.54],
      landingTurnPoint: [5.165, -1.60, 11.05],
      khehaSignMount: [4.58, 0.85, 10.12],
      streetExitSignMount: [4.08, 0.55, 11.42],
      asokSignMount: [5.15, 2.75, 7.12],
      lowerStreetExit: [1.25, -3.20, 11.425],
    };

    return {
      group: rootGrp,
      heroRailGrp,
      s20CutawayRail,
      staticSideCutaway,
      skywalkGrp,
      khehaHousing,
      streetExitHousing,
      asokHousing,
      anchors,
      railY,
      surfaceYAt,
      mountSigns,
      setRailVibration,
    };
  }

  const api = { buildAsokStairs3D, railY, surfaceYAt };
  root.EP001AsokStairsKit = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
