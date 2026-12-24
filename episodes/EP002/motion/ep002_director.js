/* EP002 Full Motion Director — Unified P9 + G5 (20 Shots / 3346 Frames @ 24fps, 1080x1920)
 * Owner: 03 มูฟ (MOVE) | Base: work @ 6b170e6
 * Strictly obeys:
 * - EP002_timing_locked.csv (3346 frames, SC05_SH16 beep 2433-2441 = local 54..62)
 * - EP002_SCENE_ANCHORS.md (6de02c5) & 2ca95d0 T32 crop x=360..1440
 * - SH04 locked: taxi+24A left road (x:120..560, road_y=1560), 01A right sidewalk (x:640..820, ground_y=1640)
 * - SH15-16 locked: T32 (driver 24A standing_ref=1100, mirror) <-> T31 (Z ALONE standing_ref=1300, seat_y=1400, NO 24A)
 * - T14/near.png hidden in SH19 | T34/near.png unstretched at x:240..880, y:680..1760
 * - No child cast (04/28), no gore/open wounds
 */
(function () {
  'use strict';

  const W = 1080, H = 1920;
  const F3_SCENE_UNIT_H = 270; // F3Scenes.action full standing height at scale=1.0
  const F3_RIG_UNIT_H = 540;   // F3Rig.draw full standing height at scale=1.0
  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
  const smooth = t => { const c = clamp(t); return c * c * (3 - 2 * c); };
  const lerp = (a, b, t) => a + (b - a) * t;
  const sLerp = (a, b, t) => lerp(a, b, smooth(t));
  const seg = (f, f0, f1) => (f1 <= f0 ? 1 : clamp((f - f0) / (f1 - f0)));

  const imgCache = new Map();
  let ctx = null;
  let overlayFrame = null;
  let badgeFrame = null;
  let currentOverlaySrc = '';
  let currentBadgeSrc = '';
  const floorState = {};

  function loadImg(relPath) {
    if (!relPath) return Promise.resolve(null);
    const url = relPath.startsWith('/') ? relPath : '/' + relPath;
    if (imgCache.has(url)) return imgCache.get(url);
    const p = new Promise((resolve, reject) => {
      const im = new Image();
      im.onload = () => resolve(im);
      im.onerror = () => reject(new Error('Failed to load image: ' + url));
      im.src = url;
    });
    imgCache.set(url, p);
    return p;
  }

  function img(relPath) {
    const url = relPath.startsWith('/') ? relPath : '/' + relPath;
    const im = imgCache.get(url + '__resolved');
    return im || null;
  }

  async function preloadList(paths) {
    const uniq = [...new Set(paths.filter(Boolean))];
    await Promise.all(uniq.map(async p => {
      const url = p.startsWith('/') ? p : '/' + p;
      const loaded = await loadImg(p);
      imgCache.set(url + '__resolved', loaded);
    }));
  }

  function loadIframe(el, relPath) {
    return new Promise((resolve) => {
      if (!relPath) {
        el.style.display = 'none';
        if (el === overlayFrame) currentOverlaySrc = '';
        if (el === badgeFrame) currentBadgeSrc = '';
        resolve();
        return;
      }
      const url = relPath.startsWith('/') ? relPath : '/' + relPath;
      const cur = (el === overlayFrame) ? currentOverlaySrc : currentBadgeSrc;
      el.style.display = 'block';
      if (cur === url) {
        resolve();
        return;
      }
      const onLoad = () => {
        el.removeEventListener('load', onLoad);
        if (el === overlayFrame) currentOverlaySrc = url;
        if (el === badgeFrame) currentBadgeSrc = url;
        resolve();
      };
      el.addEventListener('load', onLoad);
      el.src = url;
    });
  }

  // Draw 1600x1920 or 2400x1920 plate aligned to height H with optional horizontal crop offset
  // cropX0 defaults to (img.width - W)/2 (center crop: 260 for 1600 plate).
  // For T32 per 00 Ton (2ca95d0): cropX0 = 360 keeps full right-hand steering wheel + rearview mirror!
  function drawPlate(relPath, panX = 0, cropX0 = null, alpha = 1) {
    const im = img(relPath);
    if (!im) return;
    const scaleH = H / im.height;
    const drawW = im.width * scaleH;
    const baseX = cropX0 === null ? (W - drawW) / 2 : -(cropX0 * scaleH);
    ctx.save();
    ctx.globalAlpha *= alpha;
    ctx.drawImage(im, baseX + panX, 0, drawW, H);
    ctx.restore();
  }

  function drawProp(relPath, x, y, drawW, drawH, opts = {}) {
    const im = img(relPath);
    if (!im) return;
    const aspect = im.width / Math.max(1, im.height);
    let w = drawW, h = drawH;
    if (w && !h) h = w / aspect;
    if (h && !w) w = h * aspect;
    if (!w && !h) { w = im.width; h = im.height; }
    ctx.save();
    ctx.globalAlpha *= (opts.alpha ?? 1);
    if (opts.filter) ctx.filter = opts.filter;
    const ax = opts.anchorX ?? 0.5;
    const ay = opts.anchorY ?? 1.0; // bottom-center default so props sit firmly on ground_y
    ctx.translate(x, y);
    if (opts.rot) ctx.rotate(opts.rot);
    if (opts.flip) ctx.scale(-1, 1);
    const passes = Math.max(1, opts.solidify || 1);
    for (let i = 0; i < passes; i++) {
      ctx.drawImage(im, -w * ax, -h * ay, w, h);
    }
    ctx.restore();
  }

  function drawGroundShadow(x, y, rx, ry, alpha = 0.28) {
    ctx.save();
    ctx.fillStyle = `rgba(10, 14, 26, ${alpha})`;
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  // Draw Unified P9 character via F3Scenes.action with automatic QA + footstep telemetry
  function drawP9(spec, f, totalFrames, cam, contactsOut, qaOut) {
    const sceneId = F3Scenes.resolveMotion(spec.motion) || spec.motion;
    const action = F3Scenes.index[sceneId];
    if (!action) throw new Error('Unknown P9 motion: ' + spec.motion);
    const localF = f - (spec.f0 || 0);
    const durF = Math.max(1, (spec.f1 || totalFrames) - (spec.f0 || 0));
    const uLocal = durF > 1 ? clamp(localF / (durF - 1)) : 0;
    const cycles = spec.cycles ?? (action.seconds ? (durF / 24) / action.seconds : 1);
    const phaseRaw = spec.fixedPhase !== undefined
      ? spec.fixedPhase
      : (spec.phase || 0) + (spec.loop === false ? uLocal : ((cycles * (localF / durF)) % 1 + 1) % 1);
    const phase = clamp(phaseRaw);
    const VALID_FACES = new Set(['shock', 'fear', 'anger', 'worry', 'cry', 'smirk', 'happy', 'laugh', 'strain']);
    const resolvedFace = VALID_FACES.has(spec.face) ? spec.face : 'worry';
    const fr = F3Scenes.sample(sceneId, phase, spec.pair, {
      pair2: spec.pair2,
      face: resolvedFace,
      addons: spec.addons,
      fallbackSide: spec.fallbackSide ?? false,
    });
    const angle = ((spec.angle ?? action.angle ?? 90) % 360 + 360) % 360;
    const sc = spec.scale ?? ((spec.heightPx || 650) / F3_SCENE_UNIT_H);
    const x = spec.x;
    const y = spec.y;

    if (spec.shadow !== false && !spec.silhouette) {
      drawGroundShadow(x, y, 28 * sc, 7 * sc, 0.26);
    }

    const rimStrength = spec.rimStrength ?? 0.55;
    const rimColor = spec.rimColor || '#14b5b2';

    if (spec.silhouette) {
      ctx.save();
      if (spec.clipBottomY !== undefined) {
        ctx.beginPath();
        ctx.rect(0, 0, W, spec.clipBottomY);
        ctx.clip();
      }
      if (spec.clipRect) {
        const [rx, ry, rw, rh] = spec.clipRect;
        ctx.beginPath();
        ctx.rect(rx, ry, rw, rh);
        ctx.clip();
      }
      const origProps = F3Scenes.props;
      if (spec.hideBuiltinProps) F3Scenes.props = () => {};
      try {
        F3Scenes.silhouette(ctx, fr, angle, {
          color: spec.silhouetteColor || '#2a2033',
          alpha: spec.alpha ?? 0.94,
          eyes: spec.silhouette === 'eyes',
          eyeColor: spec.eyeColor || '#f2f7c8',
          x,
          y,
          scale: sc,
          canvasSize: spec.canvasSize || Math.max(760, Math.ceil(sc * 360)),
        });
      } finally {
        F3Scenes.props = origProps;
      }
      // Optional crisp glowing pale eyes projected onto silhouette face (works for seated human-rig silhouette too!)
      if (spec.customEyes) {
        const proj = F3Scenes.project(fr, angle);
        const v = proj?.list?.[0];
        if (v?.p?.face) {
          const fx = x + (v.origin[0] + v.p.face[0]) * sc;
          const fy = y + (v.origin[1] + v.p.face[1] - 4 * (v.p.limbWidth || 1)) * sc;
          const angRad = angle * Math.PI / 180;
          const side = Math.sin(angRad);
          const front = Math.cos(angRad);
          const lw = (v.p.limbWidth || 1) * sc;
          const ex = fx + side * 6.5 * lw + (spec.eyeOffX || 0);
          const ey = fy + 1.5 * lw + (spec.eyeOffY || 0);
          const spread = Math.max(5, Math.abs(front) * 5.2 * lw);
          const r = Math.max(5, 2.5 * lw);
          ctx.save();
          ctx.shadowColor = spec.eyeColor || '#f2f7c8';
          ctx.shadowBlur = 16;
          ctx.fillStyle = spec.eyeColor || '#f2f7c8';
          ctx.beginPath();
          ctx.ellipse(ex - spread, ey, r * 1.15, r * 0.68, -0.1, 0, Math.PI * 2);
          ctx.ellipse(ex + spread, ey, r * 1.15, r * 0.68, 0.1, 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();
        }
      }
      ctx.restore();
      if (qaOut && fr.cast?.[0]?.m?.ear) {
        const m = fr.cast[0].m;
        const hs = m.headScale || 1;
        const cx = (x + m.ear.x * 0.5 * sc - cam.fx) * cam.z + cam.fx;
        const cy = (y + (m.ear.y * 0.5 - 8 * hs) * sc - cam.fy) * cam.z + cam.fy;
        qaOut.heads.push({ actor: spec.id || spec.pair, layer: spec.depthLayer || 'hero', sil: true, x0: Math.round(cx - 26 * sc), y0: Math.round(cy - 30 * sc), x1: Math.round(cx + 26 * sc), y1: Math.round(cy + 30 * sc), cx: Math.round(cx), cy: Math.round(cy) });
      }
    } else {
      ctx.save();
      if (spec.clipRect) {
        const [rx, ry, rw, rh] = spec.clipRect;
        ctx.beginPath();
        ctx.rect(rx, ry, rw, rh);
        ctx.clip();
      }
      ctx.translate(x, y);
      ctx.scale(sc, sc);
      const origProps = F3Scenes.props;
      let scene;
      if (spec.hideBuiltinProps) F3Scenes.props = () => {};
      try {
        scene = F3Scenes.action(ctx, fr, angle, { rim: rimStrength > 0, rimStrength, rimColor });
      } finally {
        F3Scenes.props = origProps;
      }
      ctx.restore();
      if (qaOut && scene && Array.isArray(scene.list)) {
        for (const v of scene.list) {
          if (!v?.p?.face) continue;
          const m = v.p.m || v.a?.m;
          const hs = m?.headScale || 1;
          const ox = v.origin?.[0] || 0;
          const oy = v.origin?.[1] || 0;
          const cx = (x + (ox + v.p.face[0]) * sc - cam.fx) * cam.z + cam.fx;
          const cy = (y + (oy + v.p.face[1] - 8 * hs) * sc - cam.fy) * cam.z + cam.fy;
          qaOut.heads.push({ actor: spec.id || spec.pair, layer: spec.depthLayer || 'hero', sil: false, x0: Math.round(cx - 26 * hs * sc * cam.z), y0: Math.round(cy - 30 * hs * sc * cam.z), x1: Math.round(cx + 26 * hs * sc * cam.z), y1: Math.round(cy + 30 * hs * sc * cam.z), cx: Math.round(cx), cy: Math.round(cy) });
          qaOut.poses.push({ actor: spec.id || spec.pair, layer: spec.depthLayer || 'hero', sil: false, cx: Math.round(cx), cy: Math.round(cy), angles: { lean: Math.round((m?.lean || 0) * 1000) / 1000 } });
        }
      }
      // Optional clean handkerchief / bandage prop anchored directly to angle-projected hand/wrist bone (works at ALL angles!)
      if (spec.wristProp) {
        const wProj = F3Scenes.project(fr, angle)?.list?.[0];
        const handPt = wProj?.p?.arms?.[0]?.hand;
        if (handPt) {
          const wx = x + ((wProj.origin?.[0] || 0) + handPt[0]) * sc;
          const wy = y + ((wProj.origin?.[1] || 0) + handPt[1]) * sc;
          drawProp(spec.wristProp, wx, wy, 48 * sc * 0.55, null, { anchorX: 0.5, anchorY: 0.5 });
        }
      }
    }

    // Auto footstep contact detection
    if (contactsOut && fr.cast?.[0]?.m?.leg) {
      const onFloor = fr.cast[0].m.leg.some(l => Math.max(l.heel.y, l.toe.y) > -6);
      const key = (spec.id || spec.pair) + '_' + sceneId;
      if (onFloor && !floorState[key] && ['flee', 'f3.walk', 'f3.walkBrisk', 'f3.walkHeavy', 'f3.hurtStagger', 'f3.run', 'f3.runPanic', 'sneak'].includes(sceneId)) {
        contactsOut.push({ localFrame: f, fx: 'step', actor: key, gain: 0.35 });
      }
      floorState[key] = onFloor;
    }
    return fr;
  }

  // Draw canonical EP001 Orange-Shirt HERO via F3Rig.draw + clean left-arm bandage attachment
  function drawHero(spec, f, totalFrames, cam, contactsOut, qaOut) {
    const actionName = spec.action || 'walk';
    const act = F3Rig.actions[actionName];
    const localF = f - (spec.f0 || 0);
    const durF = Math.max(1, (spec.f1 || totalFrames) - (spec.f0 || 0));
    const uLocal = durF > 1 ? clamp(localF / (durF - 1)) : 0;
    const cycles = spec.cycles ?? (act?.seconds ? (durF / 24) / act.seconds : 1);
    const phase = act?.loop ? ((cycles * (localF / durF)) % 1 + 1) % 1 : clamp(uLocal);
    const pose = F3Rig.sample(actionName, phase);
    const sc = spec.scale ?? ((spec.heightPx || 480) / F3_RIG_UNIT_H);
    const flip = !!spec.flip;

    // Optional trembling hand micro-action for SH14
    if (spec.trembleAmp && pose.arm?.[1]) {
      const jitterX = Math.sin(f * 2.7) * spec.trembleAmp;
      const jitterY = Math.cos(f * 3.4) * spec.trembleAmp * 0.7;
      pose.arm[1].wrist.x += jitterX;
      pose.arm[1].wrist.y += jitterY;
    }

    F3Rig.draw(ctx, pose, {
      x: spec.x,
      y: spec.y,
      scale: sc,
      flip,
      props: false,
      shadow: spec.shadow !== false,
      character: 'hero',
      expression: spec.expression || 'worry',
      rim: true,
      rimStrength: spec.rimStrength ?? 0.45,
      rimColor: spec.rimColor || '#3bdaca',
    });

    // Attach clean left forearm bandage SVG (no blood / no open wound)
    if (spec.bandage && pose.arm?.[1]?.elbow && pose.arm?.[1]?.wrist) {
      const dir = flip ? -1 : 1;
      const el = pose.arm[1].elbow;
      const wr = pose.arm[1].wrist;
      const mx = spec.x + dir * ((el.x + wr.x) * 0.5) * sc;
      const my = spec.y + ((el.y + wr.y) * 0.5) * sc;
      const ang = Math.atan2(wr.y - el.y, dir * (wr.x - el.x));
      drawProp('episodes/EP002/art/props/hero_arm_bandage.svg', mx, my, 62 * sc, null, { anchorX: 0.5, anchorY: 0.5, rot: ang });
    }

    // Subtle animated sweat drop on temple in SH14
    if (spec.sweatProgress > 0 && pose.ear) {
      const dir = flip ? -1 : 1;
      const sx = spec.x + dir * (pose.ear.x + 24) * sc;
      const sy = spec.y + (pose.ear.y - 26 + spec.sweatProgress * 28) * sc;
      ctx.save();
      ctx.fillStyle = 'rgba(186, 230, 253, 0.85)';
      ctx.strokeStyle = '#0f172a';
      ctx.lineWidth = 1.8 * sc;
      ctx.beginPath();
      ctx.moveTo(sx, sy - 10 * sc);
      ctx.quadraticCurveTo(sx + 6 * sc, sy + 2 * sc, sx, sy + 6 * sc);
      ctx.quadraticCurveTo(sx - 6 * sc, sy + 2 * sc, sx, sy - 10 * sc);
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }

    if (qaOut && pose.ear) {
      const dir = flip ? -1 : 1;
      const cx = (spec.x + dir * pose.ear.x * sc - cam.fx) * cam.z + cam.fx;
      const cy = (spec.y + (pose.ear.y - 16) * sc - cam.fy) * cam.z + cam.fy;
      qaOut.heads.push({ actor: 'HERO', layer: 'hero', sil: false, x0: Math.round(cx - 52 * sc * cam.z), y0: Math.round(cy - 60 * sc * cam.z), x1: Math.round(cx + 52 * sc * cam.z), y1: Math.round(cy + 60 * sc * cam.z), cx: Math.round(cx), cy: Math.round(cy) });
    }
    return pose;
  }

  function drawTaillightGlow(x, y, rx, ry, intensity = 0.65) {
    ctx.save();
    const g = ctx.createRadialGradient(x, y, 1, x, y, rx * 2.4);
    g.addColorStop(0, `rgba(255, 68, 68, ${intensity})`);
    g.addColorStop(0.45, `rgba(239, 68, 68, ${intensity * 0.45})`);
    g.addColorStop(1, 'rgba(239, 68, 68, 0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.ellipse(x, y, rx * 2.4, ry * 2.4, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function drawRainStreaks(f, alpha = 0.35) {
    const im = img('episodes/EP002/art/effects/rain_overlay.svg');
    if (im) {
      const dy = (f * 38) % H;
      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.drawImage(im, 0, dy - H, W, H);
      ctx.drawImage(im, 0, dy, W, H);
      ctx.restore();
    }
  }

  function applyGrade(presetId, rimStrength = 0.55) {
    if (!presetId || presetId === 'clean_neutral') return;
    const p = F3Scenes.colorPresets[presetId];
    if (p) F3Scenes.applyColorPreset(ctx, { ...p, rimStrength }, W, H);
  }

  // Asset inventory per shot for fast preloading
  const SKY_DUSK = 'creative/environments/handoff/sky_parallax/Sky_BKK_RainyDusk_1751.png';
  const SKY_SUBURB = 'creative/environments/handoff/sky_parallax/Backdrop_Thai_SuburbRainyNight_Window.png';
  const SKY_BOKEH = 'creative/environments/handoff/sky_parallax/Backdrop_BKK_TrafficBokeh_RainyNight.png';
  const RAIN_SVG = 'episodes/EP002/art/effects/rain_overlay.svg';
  const TAXI_CLEAN = 'episodes/EP002/art/props/taxi_green_yellow_clean.png';
  const RIM_SVG = 'episodes/EP002/art/effects/taxi_rim_backlight.svg';
  const BANDAGE_SVG = 'episodes/EP002/art/props/hero_arm_bandage.svg';
  const HANDKERCHIEF_SVG = 'episodes/EP002/art/props/wrist_handkerchief.svg';
  const SCANNER_SVG = 'episodes/EP002/art/props/factory_badge_scanner.svg';
  const OPENING_HERO_B = 'episodes/EP002/art/opening/opening_opt_b_1600x1920.png';
  const OPENING_BRAKE_GLOW = 'episodes/EP002/art/opening/brake_light_glow_overlay.svg';

  const SHOT_ASSETS = {
    SC01_SH01: [
      OPENING_HERO_B,
      OPENING_BRAKE_GLOW,
    ],
    SC01_SH02: [
      SKY_DUSK,
      'creative/environments/handoff/T25/far.png',
      'creative/environments/handoff/T25/near.png',
      'creative/environments/handoff/props_library/Thai_Props_BTS/bts_info_pillar.png',
      'creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_exit_1_left.png',
    ],
    SC01_SH03: [
      SKY_DUSK,
      'creative/environments/handoff/T30/far.png',
      'creative/environments/handoff/props_library/Thai_Props_StreetLife/thai_bma_trash_bins.png',
    ],
    SC02_SH04: [
      SKY_DUSK,
      'creative/environments/handoff/T30/far.png',
      TAXI_CLEAN,
      'creative/environments/handoff/props_library/Thai_Signs_BusTraffic/thai_bus_stop_sign.png',
    ],
    SC02_SH05: [],
    SC02_SH06: [
      SKY_DUSK,
      'creative/environments/handoff/T30/far.png',
      'creative/environments/handoff/b01/work/T10/props/scooter_maroon.png',
      'creative/environments/handoff/b01/work/T10/props/scooter_teal.png',
      'creative/environments/handoff/b01/work/T10/props/helmet.png',
    ],
    SC02_SH07: [
      SKY_DUSK,
      'creative/environments/handoff/T30/far.png',
      TAXI_CLEAN,
      'creative/environments/handoff/props_library/Thai_Props_StreetLife/thai_noodle_food_cart.png',
    ],
    SC03_SH08: [
      SKY_SUBURB,
      'creative/environments/handoff/T28/far.png',
      'creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_teak_table.png',
      'creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_wood_chair.png',
      'creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_cabinet_teapot.png',
    ],
    SC03_SH09: [],
    SC03_SH10: [
      SKY_DUSK,
      'creative/environments/handoff/T30/far.png',
      TAXI_CLEAN,
      'creative/environments/handoff/props_library/Thai_Signs_Expressway/thai_exp_bang_na_200m.png',
    ],
    SC03_SH11: [
      'creative/environments/handoff/T19/far.png',
      'creative/environments/handoff/T19/near.png',
      'creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png',
      'creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_mpv_champagne.png',
      'creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_pickup_cage_white.png',
      'creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_bus_bmta_orange.png',
      'creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_bus_ev_blue.png',
    ],
    SC04_SH12: [
      SKY_DUSK,
      'creative/environments/handoff/T44/far.png',
      'creative/environments/handoff/T37/far.png',
      RAIN_SVG,
      BANDAGE_SVG,
      'creative/environments/handoff/props_library/prop_h01_waiting_bench_4seat.png',
      'creative/environments/handoff/props_library/prop_h01_wheelchair.png',
      'creative/environments/handoff/props_library/EP002_Furniture_Props/furn_hospital_triage_desk.png',
      'creative/environments/handoff/props_library/prop_h01_clipboard_pen_topdown.png',
    ],
    SC04_SH13: [
      'creative/environments/handoff/T37/far.png',
      HANDKERCHIEF_SVG,
      'creative/environments/handoff/props_library/prop_h01_waiting_bench_4seat.png',
      'creative/environments/handoff/props_library/EP002_Furniture_Props/furn_hospital_patient_chair_34.png',
    ],
    SC04_SH14: [
      'creative/environments/handoff/T37/far.png',
      BANDAGE_SVG,
      'creative/environments/handoff/props_library/prop_h01_waiting_bench_4seat.png',
    ],
    SC05_SH15: [
      SKY_BOKEH,
      'creative/environments/handoff/T32/far.png',
      'creative/environments/handoff/T32/near.png',
      'creative/environments/handoff/T31/far.png',
      'creative/environments/handoff/T31/near.png',
      RIM_SVG,
      RAIN_SVG,
    ],
    SC05_SH16: [
      SKY_BOKEH,
      SKY_DUSK,
      'creative/environments/handoff/T31/far.png',
      'creative/environments/handoff/T31/near.png',
      'creative/environments/handoff/T32/far.png',
      'creative/environments/handoff/T32/near.png',
      'creative/environments/handoff/T34/far.png',
      'creative/environments/handoff/T34/near.png',
      TAXI_CLEAN,
      RIM_SVG,
      RAIN_SVG,
    ],
    SC05_SH17: [
      'creative/environments/handoff/T47/far.png',
      'creative/environments/handoff/T47/near.png',
      HANDKERCHIEF_SVG,
      SCANNER_SVG,
      'creative/environments/handoff/props_library/prop_f01_pallet_boxes.png',
      'creative/environments/handoff/props_library/prop_f01_safety_cone_sign.png',
      'creative/environments/handoff/props_library/prop_f01_factory_cart.png',
    ],
    SC06_SH18: [
      SKY_DUSK,
      'creative/environments/handoff/T34/far.png',
      'creative/environments/handoff/T34/near.png',
      RAIN_SVG,
    ],
    SC06_SH19: [
      'creative/environments/handoff/T14/far.png',
      // NOTE: T14/near.png (evening birds) intentionally NEVER loaded in SH19!
    ],
    SC06_SH20: [],
  };

  function beginCamera(z, fx, fy) {
    ctx.save();
    ctx.translate(fx, fy);
    ctx.scale(z, z);
    ctx.translate(-fx, -fy);
    return { z, fx, fy };
  }

  // Helper: render T19 gridlocked traffic strictly ON road lanes (y<=1248, clipped above overpass stairs, all rear high-angle)
  function drawT19Traffic(f, dense = false) {
    // Measured T19/far.png road geometry: VP=(550,690), median x=550..595, overpass stair lip y=1250
    // All vehicles use T19_HighAngle_Rear assets so direction & camera pitch match 100%, width scales monotonically with y
    const cars = dense ? [
      // Far row (y ~ 845..865, lane width ~90px)
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 405, 850, 72],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_mpv_champagne.png', 498, 856, 76],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_pickup_cage_white.png', 638, 856, 76],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 735, 862, 74],
      // Mid-far row (y ~ 965..985, lane width ~125px)
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_bus_ev_blue.png', 345, 975, 112],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 475, 980, 102],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_mpv_champagne.png', 662, 982, 106],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_pickup_cage_white.png', 792, 988, 108],
      // Mid-near row (y ~ 1110..1130, lane width ~175px)
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_mpv_champagne.png', 255, 1118, 146],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_pickup_cage_white.png', 435, 1124, 152],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_bus_bmta_orange.png', 698, 1126, 162],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 882, 1132, 148],
      // Near row right above overpass lip (y ~ 1242..1248, lane width ~210px — NEVER on stairs!)
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 180, 1246, 182],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_mpv_champagne.png', 392, 1248, 192],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_pickup_cage_white.png', 735, 1248, 194],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 948, 1246, 184],
    ] : [
      // SH01 Rush-hour jam (slightly less packed than SH11 full gridlock, clean lane alignment)
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 405, 855, 74],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_pickup_cage_white.png', 642, 860, 76],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_bus_bmta_orange.png', 348, 985, 116],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 478, 990, 104],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_mpv_champagne.png', 668, 992, 108],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_pickup_cage_white.png', 260, 1122, 148],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 438, 1128, 146],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_bus_ev_blue.png', 705, 1130, 162],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_mpv_champagne.png', 392, 1248, 190],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_pickup_cage_white.png', 742, 1248, 192],
    ];
    const pulse = 0.62 + 0.18 * Math.sin(f * 0.22);
    ctx.save();
    // Clip strictly to road deck ABOVE overpass staircase lip (y<=1252) so zero cars ever bleed onto stairs
    ctx.beginPath();
    ctx.rect(0, 680, W, 572);
    ctx.clip();
    for (const [path, cx, cy, w] of cars) {
      drawGroundShadow(cx, cy - 4, w * 0.48, w * 0.10, 0.36);
      drawProp(path, cx, cy, w, null, { anchorX: 0.5, anchorY: 1.0 });
      drawTaillightGlow(cx - w * 0.30, cy - w * 0.26, w * 0.14, w * 0.06, pulse);
      drawTaillightGlow(cx + w * 0.30, cy - w * 0.26, w * 0.14, w * 0.06, pulse);
    }
    ctx.restore();
  }

  // Helper: draw T34/near.png UNSTRETCHED at exact rolling shutter box (plate x:240..880 -> 1080 canvas x:-20..620, y:680..1426)
  function drawT34Shutter(panX = 0) {
    const im = img('creative/environments/handoff/T34/near.png');
    if (!im) return;
    // T34/near.png is 824x960 prop; never stretch to 1600x1920!
    ctx.drawImage(im, -20 + panX, 680, 640, 746);
  }

  // Reusable F3 SIGNAL STUDIO Opening Title Sequence — Audio-Synced to SC01_SH02 R02 (6.75s / 162f voice inside 171f shot!)
  // Continuity verified vs EP001 v1.4 (17:50 -> 17:55 = 5 นาทีหลังเกิดเหตุ). Supports real waveform cues via window.__SH02_R02_CUES!
  const OPENING_IDENTITY = {
    signature: 'ถ้าหากว่า…',
    impactWord: 'ซอมบี้',
    premiseRest: 'มีจริงในประเทศไทย',
    elapsed: '5 นาทีหลังเกิดเหตุ',
    locationTime: 'กรุงเทพฯ • 17:55 น.',
    stationTag: 'สถานีพร้อมพงษ์ • 17:55 น.',
    disclaimer: 'เหตุการณ์สมมติ',
    // Default calibrated local frame beats inside SC01_SH02 (0..170f @ 24fps); overridden on VM by waveform pause detector!
    cues: {
      fWhatIf: 0,     // "ถ้าหากว่า…" (0.00s) — intriguing opening beat
      fZombie: 22,    // "ซอมบี้" (0.92s) — visual impact accent + micro punch-zoom
      fThailand: 40,  // "มีจริงในประเทศไทย" (1.67s) — completes premise over station
      fFiveMin: 74,   // "แค่ห้านาที" (3.08s) — bold time graphic transition
      fSurge: 96,     // "คนก็ทะลักออกจาก" (4.00s) — crowd surge + 05A head whip
      fStation: 130,  // "สถานีพร้อมพงษ์แล้วครับ" (5.42s) — clear station location focus
      fEnd: 164,      // graceful clean fade out before SH03 cut at f=171
    },
  };

  function getSh02Cues() {
    return Object.assign({}, OPENING_IDENTITY.cues, window.__SH02_R02_CUES || {});
  }

  function easeOutCubic(t) {
    const c = clamp(t);
    return 1 - Math.pow(1 - c, 3);
  }

  function easeInOutQuad(t) {
    const c = clamp(t);
    return c < 0.5 ? 2 * c * c : 1 - Math.pow(-2 * c + 2, 2) / 2;
  }

  // Draw crisp cinematic Thai Title Sequence typography (deep soft shadow + clean subtle F3 ink edge — NO box!)
  function drawTitleLine(text, x, y, font, fill, opts = {}) {
    ctx.save();
    ctx.font = font;
    ctx.textBaseline = 'alphabetic';
    ctx.textAlign = 'left';
    ctx.shadowColor = opts.shadowColor || 'rgba(4, 7, 16, 0.94)';
    ctx.shadowBlur = opts.shadowBlur ?? 22;
    ctx.shadowOffsetX = 0;
    ctx.shadowOffsetY = opts.shadowY ?? 5;
    if (opts.strokeWidth) {
      ctx.lineJoin = 'round';
      ctx.lineWidth = opts.strokeWidth;
      ctx.strokeStyle = 'rgba(6, 10, 22, 0.78)';
      ctx.strokeText(text, x, y);
    }
    ctx.fillStyle = fill;
    ctx.fillText(text, x, y);
    ctx.restore();
  }

  // Audio-synced 2-stage box-free Opening Title Sequence running across SC01_SH02 (localF 0..170)
  function drawOpeningIdentitySH02(localF, cfg = OPENING_IDENTITY) {
    const c = getSh02Cues();
    if (localF < c.fWhatIf || localF >= c.fEnd) return;

    const THAI_FONT = '"Noto Sans Thai", "Loma", sans-serif';
    // Facebook Reels Safe Area: left x=124 (clears T25 orange pillar cleanly!), right <= 900, top y >= 285, bottom <= 550 (above EXIT sign!)
    const tx = 124;

    const inStage1 = localF < c.fFiveMin + 4;
    const inStage2 = localF >= c.fFiveMin - 2;

    const s1In  = easeOutCubic(seg(localF, c.fWhatIf, c.fWhatIf + 8));
    const s1Out = easeInOutQuad(seg(localF, c.fFiveMin - 8, c.fFiveMin + 2));
    const s2In  = easeOutCubic(seg(localF, c.fFiveMin - 2, c.fFiveMin + 8));
    const s2Out = easeInOutQuad(seg(localF, c.fEnd - 12, c.fEnd));
    const vigAlpha = Math.max(s1In * (1 - s1Out), s2In * (1 - s2Out));
    if (vigAlpha <= 0.01) return;

    // Seamless borderless top atmospheric gradient ONLY (ZERO blue box, ZERO card!)
    ctx.save();
    const vig = ctx.createLinearGradient(0, 0, 0, 700);
    vig.addColorStop(0.0, `rgba(5, 9, 20, ${0.50 * vigAlpha})`);
    vig.addColorStop(0.35, `rgba(5, 9, 20, ${0.70 * vigAlpha})`);
    vig.addColorStop(0.70, `rgba(5, 9, 20, ${0.38 * vigAlpha})`);
    vig.addColorStop(1.0, 'rgba(5, 9, 20, 0)');
    ctx.fillStyle = vig;
    ctx.fillRect(0, 0, W, 700);
    ctx.restore();

    // STAGE 1: "ถ้าหากว่า…" (fWhatIf) -> IMPACT "ซอมบี้" (fZombie) -> "มีจริงในประเทศไทย" (fThailand)
    if (inStage1) {
      const fadeOut = 1 - s1Out;
      const liftOut = -14 * s1Out;
      const lSig   = easeOutCubic(seg(localF, c.fWhatIf, c.fWhatIf + 10));
      const lZom   = easeOutCubic(seg(localF, c.fZombie, c.fZombie + 7));
      const zomPop = 1 + 0.09 * Math.sin(clamp(seg(localF, c.fZombie, c.fZombie + 10)) * Math.PI);
      const lRest  = easeOutCubic(seg(localF, c.fThailand, c.fThailand + 10));
      const lDisc  = easeOutCubic(seg(localF, c.fThailand + 4, c.fThailand + 14));

      // Warm Amber typographic accent rule (NO box!)
      ctx.save();
      ctx.globalAlpha = lSig * fadeOut;
      ctx.fillStyle = '#f59e0b';
      ctx.shadowColor = 'rgba(245, 158, 11, 0.55)';
      ctx.shadowBlur = 12;
      ctx.beginPath();
      ctx.roundRect(tx, 308 + liftOut, 76 * lSig, 5, 2.5);
      ctx.fill();
      ctx.restore();

      // Beat 1: "ถ้าหากว่า…" (intriguing Amber signature)
      if (lSig > 0.01) {
        ctx.save();
        ctx.globalAlpha = lSig * fadeOut;
        drawTitleLine(cfg.signature, tx, 380 + (1 - lSig) * 16 + liftOut, `900 56px ${THAI_FONT}`, '#fbbf24', { strokeWidth: 4.5, shadowBlur: 24 });
        ctx.restore();
      }

      // Beat 2: "ซอมบี้" (Visual Impact pop + warm amber glow) + Beat 3: "มีจริงในประเทศไทย"
      if (lZom > 0.01) {
        const yLine2 = 452 + liftOut;
        ctx.save();
        ctx.font = `900 56px ${THAI_FONT}`;
        const zomW = ctx.measureText(cfg.impactWord).width;
        // Impact word "ซอมบี้" with subtle punch-scale right on speech beat!
        ctx.globalAlpha = lZom * fadeOut;
        ctx.translate(tx, yLine2);
        ctx.scale(zomPop, zomPop);
        drawTitleLine(cfg.impactWord, 0, (1 - lZom) * 14, `900 56px ${THAI_FONT}`, '#ffffff', {
          strokeWidth: 5.5,
          shadowColor: 'rgba(245, 158, 11, 0.72)',
          shadowBlur: 28,
        });
        ctx.restore();

        // Beat 3: "มีจริงในประเทศไทย" seamlessly completing the line right on voice!
        if (lRest > 0.01) {
          ctx.save();
          ctx.globalAlpha = lRest * fadeOut;
          drawTitleLine(cfg.premiseRest, tx + zomW + 2, yLine2 + (1 - lRest) * 14, `900 52px ${THAI_FONT}`, '#f8fafc', { strokeWidth: 5, shadowBlur: 24 });
          ctx.restore();
        }
      }

      if (lDisc > 0.01) {
        ctx.save();
        ctx.globalAlpha = lDisc * fadeOut * 0.90;
        drawTitleLine(cfg.disclaimer, tx, 498 + (1 - lDisc) * 8 + liftOut, `700 24px ${THAI_FONT}`, '#e2e8f0', { strokeWidth: 3, shadowBlur: 14, shadowY: 3 });
        ctx.restore();
      }
    }

    // STAGE 2: "5 นาทีหลังเกิดเหตุ" (fFiveMin — "แค่ห้านาที") + "กรุงเทพฯ • 17:55 น." -> "สถานีพร้อมพงษ์ • 17:55 น." (fStation)
    if (inStage2) {
      const fadeOut = 1 - s2Out;
      const liftOut = -14 * s2Out;
      const l5   = easeOutCubic(seg(localF, c.fFiveMin, c.fFiveMin + 9));
      const pop5 = 1 + 0.07 * Math.sin(clamp(seg(localF, c.fFiveMin, c.fFiveMin + 10)) * Math.PI);
      const lLoc = easeOutCubic(seg(localF, c.fFiveMin + 6, c.fFiveMin + 16));
      const toStation = easeInOutQuad(seg(localF, c.fStation - 2, c.fStation + 8));

      ctx.save();
      ctx.globalAlpha = l5 * fadeOut;
      ctx.fillStyle = '#f59e0b';
      ctx.shadowColor = 'rgba(245, 158, 11, 0.55)';
      ctx.shadowBlur = 12;
      ctx.beginPath();
      ctx.roundRect(tx, 308 + liftOut, 68 * l5, 5, 2.5);
      ctx.fill();
      ctx.restore();

      // Beat 4: "5 นาทีหลังเกิดเหตุ" (Amber number pop on "แค่ห้านาที"!)
      if (l5 > 0.01) {
        ctx.save();
        ctx.globalAlpha = l5 * fadeOut;
        ctx.translate(tx, 382 + liftOut);
        ctx.scale(pop5, pop5);
        drawTitleLine(cfg.elapsed, 0, (1 - l5) * 14, `900 52px ${THAI_FONT}`, '#fbbf24', { strokeWidth: 4.5, shadowBlur: 24 });
        ctx.restore();
      }

      // Location + Clock: smoothly transitions from "กรุงเทพฯ • 17:55 น." to "สถานีพร้อมพงษ์ • 17:55 น." right on "สถานีพร้อมพงษ์"!
      if (lLoc > 0.01) {
        if (toStation < 0.99) {
          ctx.save();
          ctx.globalAlpha = lLoc * (1 - toStation) * fadeOut;
          drawTitleLine(cfg.locationTime, tx, 450 + (1 - lLoc) * 14 + liftOut, `900 52px ${THAI_FONT}`, '#ffffff', { strokeWidth: 5, shadowBlur: 24 });
          ctx.restore();
        }
        if (toStation > 0.01) {
          ctx.save();
          ctx.globalAlpha = lLoc * toStation * fadeOut;
          drawTitleLine(cfg.stationTag, tx, 450 + (1 - toStation) * 10 + liftOut, `900 50px ${THAI_FONT}`, '#ffffff', { strokeWidth: 5, shadowBlur: 24 });
          ctx.restore();
        }
        ctx.save();
        ctx.globalAlpha = lLoc * fadeOut * 0.90;
        drawTitleLine(cfg.disclaimer, tx, 496 + (1 - lLoc) * 8 + liftOut, `700 24px ${THAI_FONT}`, '#e2e8f0', { strokeWidth: 3, shadowBlur: 14, shadowY: 3 });
        ctx.restore();
      }
    }
  }

  async function renderShotFrame(shotId, f, totalFrames) {
    const u = totalFrames > 1 ? f / (totalFrames - 1) : 0;
    const contacts = [];
    const qa = { heads: [], poses: [] };

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = '#0d111e';
    ctx.fillRect(0, 0, W, H);

    // Default: hide HTML iframes unless shot enables them
    let ovUrl = null, ovProgress = null;
    let badgeUrl = null, badgeTime = null, badgeLoc = null, badgeBorder = '#f59e0b';

    switch (shotId) {
      case 'SC01_SH01': {
        // R02 OPENING: 02 Art Option B pure Hook (0..5.54s) — slow cinematic push-in toward VP (540,940) + 0.4Hz breathing red brake-light sea!
        // Punchline zoom accelerates subtly at f=62 ("กรุงเทพฯ ใช้แค่หกโมงเย็นวันศุกร์") to propel cleanly into SH02 ("ถ้าหากว่า…")!
        const z = f < 62 ? sLerp(1.0, 1.08, seg(f, 0, 62)) : sLerp(1.08, 1.18, seg(f, 62, totalFrames - 1));
        const pan = sLerp(-20, 14, u);
        const cam = beginCamera(z, 540, 940);
        drawPlate(OPENING_HERO_B, pan);
        const glowAlpha = 0.45 + 0.10 * Math.sin((f / 24) * 0.4 * Math.PI * 2);
        ctx.save();
        ctx.globalCompositeOperation = 'screen';
        drawPlate(OPENING_BRAKE_GLOW, pan, null, glowAlpha);
        ctx.restore();
        ctx.restore();
        applyGrade('street_rush_hour', 0.18);
        break;
      }

      case 'SC01_SH02': {
        // R02 AUDIO-SYNCED OPENING (T25 BTS Phrom Phong, 171f):
        // Synced directly to SC01_SH02_R02_review.wav 6 beats:
        // fWhatIf ("ถ้าหากว่า…") -> fZombie ("ซอมบี้" impact punch-zoom) -> fThailand -> fFiveMin ("แค่ห้านาที") -> fSurge ("คนก็ทะลัก" crowd burst + 05A whip) -> fStation ("สถานีพร้อมพงษ์")
        const c = getSh02Cues();
        const impactZ = 0.045 * easeOutCubic(seg(f, c.fZombie, c.fZombie + 10));
        const surgeZ  = 0.085 * easeInOutQuad(seg(f, c.fSurge - 4, totalFrames - 1));
        const z = 1.0 + impactZ + surgeZ;
        const pan = f < c.fSurge
          ? sLerp(-45, 5, seg(f, 0, c.fSurge))
          : sLerp(5, 42, seg(f, c.fSurge, totalFrames - 1));
        const fx = f < c.fStation ? 460 : sLerp(460, 520, seg(f, c.fStation, totalFrames - 1));
        const cam = beginCamera(z, fx, 1240);
        drawPlate(SKY_DUSK, pan * 0.15);
        drawPlate('creative/environments/handoff/T25/far.png', pan * 0.4);
        drawProp('creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_exit_1_left.png', 520 + pan * 0.55, 620, 340, null, { anchorX: 0.5, anchorY: 0.5 });
        drawGroundShadow(865 + pan * 0.7, 1540, 80, 14, 0.34);
        drawProp('creative/environments/handoff/props_library/Thai_Props_BTS/bts_info_pillar.png', 865 + pan * 0.7, 1545, 205, null);
        // Crowd surges explosively right on "คนก็ทะลัก" (fSurge) instead of drifting uniformly from f=0!
        const earlyWalk = seg(f, c.fThailand, totalFrames - 1);
        const surgeRun  = easeOutCubic(seg(f, c.fSurge - 6, totalFrames - 1));
        const surgeFlee = easeOutCubic(seg(f, c.fSurge, totalFrames - 1));
        drawP9({ id: 'crowd_14A', pair: '14/14A', motion: 'f3.walkBrisk', face: 'worry', angle: 90, x: lerp(340, 1020, earlyWalk) + pan * 0.52, y: 1345, heightPx: 355, depthLayer: 'far', f0: c.fThailand, f1: totalFrames }, f, totalFrames, cam, contacts, qa);
        if (f >= c.fSurge - 10) {
          drawP9({ id: 'crowd_13A', pair: '13/13A', motion: 'f3.runPanic', face: 'fear', angle: 90, x: lerp(-60, 960, surgeRun) + pan * 0.64, y: 1455, heightPx: 465, depthLayer: 'mid', f0: c.fSurge - 10, f1: totalFrames }, f, totalFrames, cam, contacts, qa);
        }
        if (f >= c.fSurge - 4) {
          drawP9({ id: 'crowd_02A', pair: '02/02A', motion: 'flee', face: 'worry', angle: 90, x: lerp(-180, 740, surgeFlee) + pan * 0.74, y: 1535, heightPx: 545, depthLayer: 'mid', f0: c.fSurge - 4, f1: totalFrames }, f, totalFrames, cam, contacts, qa);
        }
        // T25 foreground pillar OVER rushing crowd
        drawPlate('creative/environments/handoff/T25/near.png', pan * 1.0);
        // 05/05A BTS officer frozen during suspense -> whips around right on "คนก็ทะลัก" surge!
        const whipF = Math.max(20, c.fSurge - 4);
        drawP9({ id: '05A', pair: '05/05A', motion: f < whipF ? 'freeze' : 'whip', face: f < c.fZombie ? 'worry' : 'shock', angle: 45, x: 310 + pan * 0.9, y: 1625, heightPx: 645, depthLayer: 'hero', f0: f < whipF ? 0 : whipF, f1: f < whipF ? whipF : totalFrames }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('bts_platform_asok', 0.5);
        // Box-free 6-beat Audio-Synced Opening Title Sequence (replaces duplicate time_badges.html!)
        drawOpeningIdentitySH02(f);
        break;
      }

      case 'SC01_SH03': {
        // R02: T30 rush hour — real-scale BMA trash bins (w=330 ~95cm) + separated walking lanes (ZERO clumping!)
        const isCutIn = f >= 62;
        const z = isCutIn ? sLerp(1.16, 1.28, seg(f, 62, totalFrames - 1)) : sLerp(1.0, 1.05, seg(f, 0, 62));
        const fx = isCutIn ? 620 : 540, fy = isCutIn ? 1240 : 1320;
        const pan = isCutIn ? sLerp(25, 45, seg(f, 62, totalFrames - 1)) : sLerp(-65, 25, seg(f, 0, 62));
        const cam = beginCamera(z, fx, fy);
        drawPlate(SKY_DUSK, pan * 0.15);
        drawPlate('creative/environments/handoff/T30/far.png', pan * 0.45);
        // Real-scale BMA 2-bin set (~95cm tall = ~300px tall at foreground sidewalk y=1700) + contact shadow
        drawGroundShadow(935 + pan * 0.85, 1692, 130, 18, 0.38);
        drawProp('creative/environments/handoff/props_library/Thai_Props_StreetLife/thai_bma_trash_bins.png', 935 + pan * 0.85, 1700, 330, null);
        // Staggered sidewalk commuters separated by depth & horizontal slot (no merged crowd blob!)
        drawP9({ id: '14A', pair: '14/14A', motion: 'f3.walk', face: 'worry', angle: 90, x: lerp(520, 1080, u) + pan * 0.58, y: 1555, heightPx: 545, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '13A', pair: '13/13A', motion: 'f3.run', face: 'worry', angle: 90, x: lerp(180, 920, u) + pan * 0.68, y: 1595, heightPx: 590, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '02A', pair: '02/02A', motion: 'f3.walkBrisk', face: 'worry', angle: 90, x: lerp(-90, 440, u) + pan * 0.78, y: 1625, heightPx: 625, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        // 01/01A foreground walks cleanly in open space then stops to check phone at f=62
        const x01 = f < 62 ? sLerp(290, 610, seg(f, 0, 62)) : 610;
        drawP9({
          id: '01A', pair: '01/01A',
          motion: isCutIn ? 'scroll' : 'f3.walkBrisk',
          face: 'worry',
          angle: isCutIn ? 45 : 90,
          addons: isCutIn ? ['phone'] : undefined,
          x: x01 + pan * 0.9, y: 1665, heightPx: 660, depthLayer: 'hero',
          f0: isCutIn ? 62 : 0, f1: isCutIn ? totalFrames : 62,
        }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('street_rush_hour', 0.5);
        break;
      }

      case 'SC02_SH04': {
        // R02 REAL-WORLD SCALE: Altis taxi = 1.46m roof + 0.18m roof sign = 1.64m vs 01A 1.64m (660px at y=1660) -> drawH=660 on road_y=1605!
        // Front bumper naturally extends to left frame edge (no toy-car shrinking!), roof meets 01A chest/shoulder, wheels meet knee height!
        const isCutDriver = f >= 43; // Exact start of SC02_SH04_L02 ("ส่งรถครับ")
        const z = isCutDriver ? sLerp(1.14, 1.22, seg(f, 43, totalFrames - 1)) : sLerp(1.0, 1.03, seg(f, 0, 42));
        const fx = isCutDriver ? 410 : 540;
        const fy = isCutDriver ? 1320 : 1380;
        const cam = beginCamera(z, fx, fy);
        drawPlate(SKY_DUSK, 0);
        drawPlate('creative/environments/handoff/T30/far.png', 0);
        // Bus stop sign scaled proportionally to sidewalk (~345px tall) + contact shadow
        drawGroundShadow(985, 1712, 55, 10, 0.32);
        drawProp('creative/environments/handoff/props_library/Thai_Signs_BusTraffic/thai_bus_stop_sign.png', 985, 1715, 225, null);
        // Taxi rolls cleanly along LEFT ROAD LANE (tires firmly on asphalt y=1605, NEVER on red-white curb!)
        const taxiShift = f < 18 ? sLerp(-140, 0, seg(f, 0, 18)) : (f > 72 ? sLerp(0, 85, seg(f, 72, totalFrames - 1)) : 0);
        const taxiX = 195 + taxiShift;
        const roadY = 1605;
        const taxiH = 660;
        const scT = taxiH / 535;
        // Clean Green-Yellow Taxi (no Toyota logo, fictional clean yellow plate)
        drawGroundShadow(taxiX + 20, roadY - 18, 430, 38, 0.50);
        drawProp(TAXI_CLEAN, taxiX, roadY, null, taxiH, { anchorX: 0.5, anchorY: 1.0 });
        // 24/24A seated INSIDE the front-left side window glass (exact curve behind A-pillar, in front of B-pillar, ABOVE yellow mirror)
        const winClose = seg(f, 61, 73);
        ctx.save();
        ctx.beginPath();
        // Exact inner glass path measured on taxi_green_yellow_clean.png scaled cleanly by scT = 660/535
        ctx.moveTo(taxiX + 168 * scT, roadY - 356 * scT);
        ctx.lineTo(taxiX + 174 * scT, roadY - 414 * scT);
        ctx.quadraticCurveTo(taxiX + 188 * scT, roadY - 444 * scT, taxiX + 211 * scT, roadY - 442 * scT);
        ctx.lineTo(taxiX + 240 * scT, roadY - 374 * scT);
        ctx.lineTo(taxiX + 195 * scT, roadY - 376 * scT);
        ctx.lineTo(taxiX + 188 * scT, roadY - 365 * scT);
        ctx.closePath();
        ctx.clip();
        ctx.fillStyle = '#151f2e';
        ctx.fillRect(taxiX + 160 * scT, roadY - 450 * scT, 92 * scT, 102 * scT);
        drawP9({
          id: '24A_driver', pair: '24/24A', motion: 'drive', face: 'worry', angle: 45,
          hideBuiltinProps: true, fixedPhase: 0.5,
          x: taxiX + 200 * scT, y: roadY - 172 * scT, heightPx: Math.round(295 * scT), depthLayer: 'mid', shadow: false,
        }, f, totalFrames, cam, contacts, qa);
        // Animated tinted power window rolling SNAP SHUT inside the window frame at f=61..73 right after "ส่งรถครับ"
        if (winClose > 0) {
          ctx.fillStyle = `rgba(15, 23, 42, ${0.86 * winClose})`;
          const wh = 98 * scT * winClose;
          ctx.fillRect(taxiX + 160 * scT, roadY - 354 * scT - wh, 92 * scT, wh);
          ctx.strokeStyle = 'rgba(186, 230, 253, 0.72)';
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.moveTo(taxiX + 160 * scT, roadY - 354 * scT - wh);
          ctx.lineTo(taxiX + 252 * scT, roadY - 354 * scT - wh);
          ctx.stroke();
        }
        ctx.restore();
        // 01/01A standing on RIGHT SIDEWALK (x=790, ground_y=1665) facing LEFT toward driver eye-line
        drawP9({
          id: '01A_hail', pair: '01/01A',
          motion: f < 56 ? 'wave' : 'shrug',
          face: f < 56 ? 'worry' : 'shock',
          angle: 315,
          x: 790, y: 1665, heightPx: 660, depthLayer: 'hero',
          f0: f < 56 ? 0 : 56, f1: f < 56 ? 56 : totalFrames,
        }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('street_rush_hour', 0.45);
        break;
      }

      case 'SC02_SH05': {
        // Full-frame audited HTML overlay: RIDE-TH surge 145 -> 420 -> 690 THB
        ovUrl = 'episodes/EP002/art/overlays/ride_th_surge.html';
        ovProgress = u;
        break;
      }

      case 'SC02_SH06': {
        // R02 REAL-WORLD SCALE: Thai scooter (~195cm long, ~78cm seat = 07A hip height!) -> maroon drawW=820, teal drawW=610;
        // Helmet (~28cm > head 23cm -> drawW=142) gripped directly in 07A's hand bone! 07A stands BESIDE bike (never overlapping bike!)
        const isPush = f >= 42;
        const z = isPush ? sLerp(1.03, 1.14, seg(f, 42, totalFrames - 1)) : sLerp(1.0, 1.03, seg(f, 0, 42));
        const pan = isPush ? 10 : sLerp(-65, 10, seg(f, 0, 42));
        const cam = beginCamera(z, isPush ? 600 : 540, 1340);
        drawPlate(SKY_DUSK, pan * 0.15);
        drawPlate('creative/environments/handoff/T30/far.png', pan * 0.45);
        // Background parked teal scooter at proper depth scale + solidified opacity (PNG has ~23% semi-transparent pixels) + contact shadow
        drawGroundShadow(940 + pan * 0.72, 1608, 225, 22, 0.40);
        drawProp('creative/environments/handoff/b01/work/T10/props/scooter_teal.png', 940 + pan * 0.72, 1620, 610, null, {
          solidify: 3, filter: 'contrast(1.18) saturate(1.32) brightness(1.04)',
        });
        // Crowd on left sidewalk cleanly separated (no overlapping bodies!)
        drawP9({ id: '02A_win', pair: '02/02A', motion: 'whip', face: 'shock', angle: 45, x: 135 + pan * 0.76, y: 1605, heightPx: 605, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '13A_win', pair: '13/13A', motion: 'whip', face: 'worry', angle: 45, x: 315 + pan * 0.82, y: 1630, heightPx: 630, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        // Parked maroon scooter at full real-world scale + solidified 100% opaque rendering (eliminates ghosting/washed-out fade!)
        const bikeX = 835 + pan * 0.88;
        const bikeY = 1695;
        drawGroundShadow(bikeX, bikeY - 14, 320, 30, 0.52);
        drawProp('creative/environments/handoff/b01/work/T10/props/scooter_maroon.png', bikeX, bikeY, 820, null, {
          solidify: 3, filter: 'contrast(1.24) saturate(1.45) brightness(1.06)',
        });
        // Phi Win 07/07A standing cleanly BESIDE bike on pavement (NOT standing inside/over bike!)
        const winX = 565 + pan * 0.9;
        const winY = 1690;
        const winFr = drawP9({
          id: '07A_win', pair: '07/07A',
          motion: isPush ? 'point' : 'talk',
          face: 'smirk',
          angle: 315,
          x: winX, y: winY, heightPx: 660, depthLayer: 'hero',
          f0: isPush ? 42 : 0, f1: isPush ? totalFrames : 42,
        }, f, totalFrames, cam, contacts, qa);
        // Helmet (~28cm wide, slightly larger than 07A's head) gripped directly in 07A's hand bone (NEVER floating!)
        const wProj = F3Scenes.project(winFr, 315)?.list?.[0];
        if (wProj?.p?.arms?.[0]?.hand) {
          const sc07 = 660 / F3_SCENE_UNIT_H;
          const hx = winX + (wProj.origin[0] + wProj.p.arms[0].hand[0]) * sc07;
          const hy = winY + (wProj.origin[1] + wProj.p.arms[0].hand[1]) * sc07;
          drawProp('creative/environments/handoff/b01/work/T10/props/helmet.png', hx, hy, 142, null, { anchorX: 0.5, anchorY: 0.52 });
        }
        ctx.restore();
        applyGrade('street_rush_hour', 0.45);
        break;
      }

      case 'SC02_SH07': {
        // R02: Consistent full-scale exterior taxi (drawH=620 on road_y=1595) + real-scale noodle cart (w=440) + separated sidewalk walkers
        const z = sLerp(1.0, 1.10, u);
        const pan = sLerp(-65, 55, seg(f, 0, 80));
        const fy = sLerp(1380, 1140, seg(f, 65, totalFrames - 1));
        const cam = beginCamera(z, 540, fy);
        drawPlate(SKY_DUSK, pan * 0.15);
        drawPlate('creative/environments/handoff/T30/far.png', pan * 0.45);
        const tx7 = 155 + pan * 0.65;
        drawGroundShadow(tx7 + 20, 1580, 395, 34, 0.48);
        drawProp(TAXI_CLEAN, tx7, 1595, null, 620);
        // Real-scale street noodle cart (~1.7m tall at sidewalk edge) + shadow
        drawGroundShadow(965 + pan * 0.8, 1682, 185, 22, 0.38);
        drawProp('creative/environments/handoff/props_library/Thai_Props_StreetLife/thai_noodle_food_cart.png', 965 + pan * 0.8, 1690, 440, null);
        // Staggered sidewalk commuters cleanly separated (no merged crowd overlap!)
        drawP9({ id: '14A_w', pair: '14/14A', motion: 'f3.walk', face: 'worry', angle: 90, x: lerp(540, 860, u) + pan * 0.62, y: 1585, heightPx: 585, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '13A_w', pair: '13/13A', motion: 'f3.walk', face: 'worry', angle: 90, x: lerp(330, 680, u) + pan * 0.74, y: 1630, heightPx: 625, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '05A_w', pair: '05/05A', motion: 'f3.walk', face: 'worry', angle: 90, x: lerp(120, 480, u) + pan * 0.88, y: 1675, heightPx: 665, depthLayer: 'hero' }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('street_rush_hour', 0.5);
        break;
      }

      case 'SC03_SH08': {
        // R02 CRITICAL: Enlarged Pa Jim 1.58x (heightPx=1040 vs old 660!) matching foreground tile/wainscot/louvered-window perspective (~6.2px/cm)!
        // Chair seat ~45cm (w=390), teak low table (w=560), far sideboard (w=375). Face, glasses, smirk & phone clearly readable on mobile!
        const isTap = f >= 70;
        const z = isTap ? sLerp(1.02, 1.12, seg(f, 70, totalFrames - 1)) : sLerp(1.0, 1.02, seg(f, 0, 70));
        const cam = beginCamera(z, 510, isTap ? 1220 : 1260);
        drawPlate(SKY_SUBURB, 0);
        drawPlate('creative/environments/handoff/T28/far.png', 0);
        // Sideboard cabinet aligned to far left wall wainscot scale (~85cm tall)
        drawGroundShadow(185, 1522, 165, 22, 0.30);
        drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_cabinet_teapot.png', 185, 1528, 375, null);
        // Full-scale wooden armchair (~92cm tall -> 585px tall at foreground floor y=1865) + contact shadow
        drawGroundShadow(425, 1855, 165, 28, 0.38);
        drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_wood_chair.png', 425, 1865, 390, null);
        // Pa Jim 10/10A genuinely SEATED on chair (hips on cushion, thighs along seat, feet on floor tiles, phone clearly visible)
        const tapBob = isTap ? Math.sin(f * 0.9) * 2.5 : 0;
        drawP9({
          id: '10A_pajim', pair: '10/10A',
          motion: 'sit',
          hideBuiltinProps: true,
          fixedPhase: 0.92 + Math.sin(f * 0.12) * 0.015,
          face: isTap ? 'smirk' : 'worry',
          angle: 45,
          addons: ['phone'],
          x: 455, y: 1852 + tapBob, heightPx: 1040, depthLayer: 'hero',
        }, f, totalFrames, cam, contacts, qa);
        // Teak living-room table (~52cm tall coffee/low table) cleanly in front of seated knees without blocking phone/face
        drawGroundShadow(775, 1892, 255, 34, 0.40);
        drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_teak_table.png', 775, 1902, 560, null);
        if (isTap) {
          ctx.save();
          const g = ctx.createRadialGradient(585, 1340, 12, 585, 1340, 210);
          g.addColorStop(0, 'rgba(125, 211, 252, 0.30)');
          g.addColorStop(1, 'rgba(125, 211, 252, 0)');
          ctx.fillStyle = g;
          ctx.fillRect(360, 1110, 460, 460);
          ctx.restore();
        }
        ctx.restore();
        applyGrade('office_d1', 0.35);
        badgeUrl = 'episodes/EP002/art/effects/time_badges.html';
        badgeTime = '18:10 น.'; badgeLoc = 'บ้านป้าจิ๋ม';
        break;
      }

      case 'SC03_SH09': {
        // Full-frame audited HTML overlay: Village chat huge cartoon bubbles inside Safe Box
        ovUrl = 'episodes/EP002/art/overlays/village_chat_rumor.html';
        ovProgress = u;
        break;
      }

      case 'SC03_SH10': {
        // R02: Consistent full-scale exterior taxi on LEFT ROAD LANE (drawH=630, road_y=1595, contact shadow!)
        const isShock = f >= 38;
        const isHonk = f >= 96;
        const z = isHonk ? sLerp(1.20, 1.03, seg(f, 96, totalFrames - 1)) : (isShock ? sLerp(1.02, 1.20, seg(f, 38, 96)) : 1.02);
        const shakeX = isHonk ? Math.sin(f * 3.1) * 5 : 0;
        const cam = beginCamera(z, 540 + shakeX, 1300);
        drawPlate(SKY_DUSK, 0);
        drawPlate('creative/environments/handoff/T30/far.png', 0);
        drawProp('creative/environments/handoff/props_library/Thai_Signs_Expressway/thai_exp_bang_na_200m.png', 885, 705, 255, null, { anchorX: 0.5, anchorY: 0.5 });
        // Surrounding roadside taxi swerving / cutting lanes on road (never on curb!)
        const cutShift = isHonk ? sLerp(0, 100, seg(f, 96, totalFrames - 1)) : 0;
        const tx10 = 150 + cutShift;
        drawGroundShadow(tx10 + 20, 1580, 405, 36, 0.48);
        drawProp(TAXI_CLEAN, tx10, 1595, null, 630);
        drawP9({
          id: '01A_rumor', pair: '01/01A',
          motion: isShock ? 'flinch' : 'scroll',
          face: isShock ? 'shock' : 'worry',
          angle: isShock ? 0 : 45,
          addons: ['phone'],
          x: 730, y: 1660, heightPx: 660, depthLayer: 'hero',
          f0: isShock ? 38 : 0, f1: isShock ? totalFrames : 38,
        }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('street_rush_hour', 0.45);
        ovUrl = 'episodes/EP002/art/overlays/phone_rumor_alert_sh10.html';
        break;
      }

      case 'SC03_SH11': {
        const z = f < 85 ? sLerp(1.18, 1.14, seg(f, 0, 85)) : sLerp(1.14, 1.0, seg(f, 85, totalFrames - 1));
        const cam = beginCamera(z, 540, 1080);
        drawPlate('creative/environments/handoff/T19/far.png', 0);
        drawT19Traffic(f, true);
        // Overpass railing STRICTLY ABOVE all vehicles
        drawPlate('creative/environments/handoff/T19/near.png', 0);
        ctx.restore();
        applyGrade('street_d7_chaos', 0.4);
        break;
      }

      case 'SC04_SH12': {
        // Mid-shot cut at f=110 (~4.6s): Part A = T44 exterior canopy (HERO enters), Part B = T37 waiting room + Nurse 19A
        if (f < 110) {
          const tA = seg(f, 0, 109);
          const cam = beginCamera(sLerp(1.0, 1.08, tA), 540, 1260);
          drawPlate(SKY_DUSK, sLerp(-25, 18, tA) * 0.15);
          drawPlate('creative/environments/handoff/T44/far.png', sLerp(-25, 18, tA) * 0.4);
          // R02 REAL-WORLD SCALE: Adult wheelchair (~95cm tall, handles at waist) at foreground right y=1635 -> w=330 (~336px tall) + shadow!
          drawGroundShadow(835, 1625, 130, 22, 0.40);
          drawProp('creative/environments/handoff/props_library/prop_h01_wheelchair.png', 835, 1635, 330, null);
          // Canonical EP001 Orange-shirt HERO walking from foreground (y=1675, h=610) toward canopy doors (y=1470, h=450 matching 2.2m doors!)
          drawHero({
            action: 'walk', expression: 'worry', bandage: true,
            x: sLerp(235, 550, tA),
            y: sLerp(1675, 1470, tA),
            heightPx: sLerp(610, 450, tA),
            f0: 0, f1: 110, cycles: 3.2,
          }, f, totalFrames, cam, contacts, qa);
          drawRainStreaks(f, 0.30);
          ctx.restore();
          applyGrade('street_rush_hour', 0.45);
          badgeUrl = 'episodes/EP002/art/effects/time_badges.html';
          badgeTime = '18:45 น.'; badgeLoc = 'รพ. H01';
        } else {
          const isNurseCU = f >= 210; // Synced right before L02 (217..275)
          const tB = seg(f, 110, 209);
          const z = isNurseCU ? sLerp(1.12, 1.22, seg(f, 210, totalFrames - 1)) : 1.03;
          const pan = isNurseCU ? 30 : sLerp(-70, 30, tB);
          const cam = beginCamera(z, isNurseCU ? 635 : 540, isNurseCU ? 1240 : 1320);
          drawPlate('creative/environments/handoff/T37/far.png', pan * 0.45);
          // R02 REAL-WORLD SCALE: Waiting bench (w=480) + seated patients (h=500, hips on bench, feet on floor) + triage desk (w=465) + 19A nurse (h=685)
          drawGroundShadow(335 + pan * 0.65, 1460, 220, 20, 0.28);
          drawProp('creative/environments/handoff/props_library/prop_h01_waiting_bench_4seat.png', 335 + pan * 0.65, 1465, 480, null);
          drawP9({ id: '02A_wait', pair: '02/02A', motion: 'sit', hideBuiltinProps: true, fixedPhase: 0.92 + Math.sin(f * 0.08) * 0.015, face: 'worry', angle: 45, x: 225 + pan * 0.68, y: 1455, heightPx: 500, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
          drawP9({ id: '13A_wait', pair: '13/13A', motion: 'sit', hideBuiltinProps: true, fixedPhase: 0.93 + Math.cos(f * 0.07) * 0.015, face: 'strain', angle: 45, x: 405 + pan * 0.68, y: 1458, heightPx: 505, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
          // Nurse 19/19A behind properly scaled triage desk (~115cm counter + monitor)
          drawP9({
            id: '19A_nurse', pair: '19/19A',
            motion: isNurseCU ? 'talk' : 'freeze',
            face: 'worry', angle: 315,
            x: 660 + pan * 0.85, y: 1665, heightPx: 685, depthLayer: 'hero',
            f0: isNurseCU ? 210 : 110, f1: isNurseCU ? totalFrames : 210,
          }, f, totalFrames, cam, contacts, qa);
          drawGroundShadow(805 + pan * 0.9, 1730, 215, 28, 0.36);
          drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_hospital_triage_desk.png', 805 + pan * 0.9, 1740, 465, null);
          drawProp('creative/environments/handoff/props_library/prop_h01_clipboard_pen_topdown.png', 730 + pan * 0.9, 1368, 82, null, { anchorX: 0.5, anchorY: 0.5 });
          ctx.restore();
          applyGrade('office_d1', 0.35);
        }
        break;
      }

      case 'SC04_SH13': {
        // R02 COLLISION-FREE BLOCKING:
        // - BOTH 02B_wait (entire shot) AND 21A_worker (phase 0) genuinely SEATED ('sit', fixedPhase=0.92) ON their chairs (ZERO chair piercing!)
        // - Phase 1 (61..128f): 21A steps slightly forward in front of chair 1 (y=1705) to talk -> legs cleanly in front of chair!
        // - Phase 2 (129..end): 21A walks across foreground aisle (y=1725 -> 1700) cleanly IN FRONT of seated 02B (y=1635) -> ZERO walk-through!
        const phase = f < 61 ? 0 : (f < 129 ? 1 : 2);
        const z = phase === 0 ? 1.03 : (phase === 1 ? sLerp(1.12, 1.20, seg(f, 61, 128)) : sLerp(1.12, 1.03, seg(f, 129, totalFrames - 1)));
        const pan = phase === 2 ? sLerp(0, -65, seg(f, 129, totalFrames - 1)) : 0;
        const cam = beginCamera(z, phase === 1 ? 480 : 540, phase === 1 ? 1250 : 1330);
        drawPlate('creative/environments/handoff/T37/far.png', pan * 0.45);
        drawGroundShadow(265 + pan * 0.65, 1460, 210, 18, 0.26);
        drawProp('creative/environments/handoff/props_library/prop_h01_waiting_bench_4seat.png', 265 + pan * 0.65, 1465, 465, null);
        // Two adult-scale patient chairs (w=252 -> ~360px tall = 86cm at y=1655)
        drawGroundShadow(420 + pan * 0.85, 1650, 102, 18, 0.32);
        drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_hospital_patient_chair_34.png', 420 + pan * 0.85, 1655, 252, null);
        drawGroundShadow(775 + pan * 0.85, 1650, 102, 18, 0.32);
        drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_hospital_patient_chair_34.png', 775 + pan * 0.85, 1655, 252, null);
        // 02/02B coworker genuinely SEATED on chair 2 throughout shot (hips on cushion, feet on floor, ZERO chair piercing!)
        drawP9({
          id: '02B_wait', pair: '02/02B',
          motion: 'sit',
          hideBuiltinProps: true,
          fixedPhase: 0.92 + Math.sin(f * 0.09) * 0.015,
          face: phase === 2 ? 'shock' : 'worry',
          angle: 315,
          x: 770 + pan * 0.85, y: 1642, heightPx: 675, depthLayer: 'mid',
        }, f, totalFrames, cam, contacts, qa);
        // 21/21A factory worker: seated ON chair 1 (phase 0), stands IN FRONT of chair 1 (phase 1), exits LEFT toward glass lobby door (phase 2, ZERO overlap with 02B!)
        const tExit = seg(f, 129, totalFrames - 1);
        const x21 = phase === 0 ? 430 : (phase === 1 ? 470 : sLerp(470, 55, tExit));
        const y21 = phase === 0 ? 1642 : (phase === 1 ? 1705 : sLerp(1705, 1560, tExit));
        const h21 = phase === 0 ? 680 : (phase === 1 ? 700 : sLerp(700, 585, tExit));
        drawP9({
          id: '21A_worker', pair: '21/21A',
          motion: phase === 0 ? 'sit' : (phase === 1 ? 'talk' : 'f3.walkBrisk'),
          hideBuiltinProps: phase === 0,
          fixedPhase: phase === 0 ? (0.92 + Math.sin(f * 0.14) * 0.015) : undefined,
          face: phase === 2 ? 'strain' : 'worry',
          angle: phase === 2 ? 270 : 45,
          wristProp: HANDKERCHIEF_SVG,
          x: x21 + pan * 0.85, y: y21, heightPx: h21, depthLayer: 'hero',
          f0: phase === 0 ? 0 : (phase === 1 ? 61 : 129),
          f1: phase === 0 ? 61 : (phase === 1 ? 129 : totalFrames),
        }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('office_d1', 0.35);
        break;
      }

      case 'SC04_SH14': {
        // 0..65f HERO watching door | 65..130f tight CU left bandaged hand trembling | 130..194f slow push-in HERO sweating
        // R02: HERO scale (h=695 at y=1665) continuous with T37 Nurse/21A foreground scale & T44 entrance!
        const beat = f < 65 ? 0 : (f < 130 ? 1 : 2);
        const z = beat === 0 ? sLerp(1.03, 1.10, seg(f, 0, 64)) : (beat === 1 ? 1.68 : sLerp(1.34, 1.54, seg(f, 130, totalFrames - 1)));
        const fx = beat === 1 ? 565 : 540;
        const fy = beat === 1 ? 1315 : (beat === 2 ? 1045 : 1245);
        const cam = beginCamera(z, fx, fy);
        drawPlate('creative/environments/handoff/T37/far.png', 0);
        drawGroundShadow(350, 1460, 215, 18, 0.26);
        drawProp('creative/environments/handoff/props_library/prop_h01_waiting_bench_4seat.png', 350, 1465, 480, null);
        drawHero({
          action: 'idleBreath',
          expression: beat === 0 ? 'worry' : 'fear',
          bandage: true,
          trembleAmp: beat >= 1 ? 6.5 : 1.5,
          sweatProgress: beat === 2 ? seg(f, 130, totalFrames - 1) : 0,
          x: 540, y: 1665, heightPx: 695,
          f0: 0, f1: totalFrames,
        }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('bts_interior', 0.45);
        break;
      }

      case 'SC05_SH15': {
        // R02 REAL-WORLD PERSPECTIVE OVERHAUL (T32 <-> T31, zoom=1.0 base so BG vs human scale is genuinely accurate!):
        // Beat 1 (0..85f): T32 (crop x=360..1440) — HUGE adult 24/24A from 3/4-REAR (angle=205, NEVER facing camera!),
        //   scale matched to 37cm steering wheel (400px -> ~12.5px/cm -> shoulders ~560px, heightPx=1800),
        //   head aligned with headrest (y:820..1140), seated BETWEEN T32/far (wheel) and T32/near (seatback/headrest)!
        // Beat 2 (86..164f): Rearview mirror close-up showing dark red-rimmed Z silhouette in backseat
        // Beat 3 (165..238f): T31 rear bench — HUGE seated adult Z silhouette ('sit', angle=315, heightPx=1680)
        //   hips firmly ON leather cushion, knees bent naturally over front edge into footwell (ZERO legs piercing seat!),
        //   head resting at headrest level, shoulders matching one full passenger seat width!
        if (f < 165) {
          const isMirror = f >= 86;
          const z = isMirror ? sLerp(2.25, 2.50, seg(f, 86, 164)) : 1.0;
          const fx = isMirror ? 440 : 540;
          const fy = isMirror ? 465 : 960;
          const cam = beginCamera(z, fx, fy);
          drawPlate(SKY_BOKEH, Math.sin(f * 0.04) * 14);
          drawPlate('creative/environments/handoff/T32/far.png', 0, 360);
          // R02 FINAL: Pure rear driving angle (169..179 deg) keeps 24A's left hand firmly ON the steering wheel rim (ZERO hand floating over console!)
          const driveAng = 174 + Math.sin(f * 0.08) * 5;
          drawP9({
            id: '24A_T32_rear', pair: '24/24A', motion: 'drive', hideBuiltinProps: true,
            face: 'worry', angle: driveAng,
            x: 860, y: 2155, heightPx: 1840, depthLayer: 'hero', shadow: false,
            clipRect: [430, 300, 650, 1580],
          }, f, totalFrames, cam, contacts, qa);
          // Driver seatback & headrest OVER 24A lower back/right edge -> true cabin occlusion!
          drawPlate('creative/environments/handoff/T32/near.png', 0, 360);
          // Rearview mirror Z silhouette reflection inside mirror frame (canvas x:286..594, y:416..514)
          ctx.save();
          ctx.beginPath();
          ctx.roundRect(298, 424, 284, 82, 10);
          ctx.clip();
          ctx.fillStyle = '#140f1f';
          ctx.fillRect(298, 424, 284, 82);
          const mg = ctx.createRadialGradient(440, 465, 8, 440, 465, 145);
          mg.addColorStop(0, 'rgba(239, 68, 68, 0.65)');
          mg.addColorStop(0.55, 'rgba(245, 158, 11, 0.32)');
          mg.addColorStop(1, 'rgba(15, 23, 42, 0.15)');
          ctx.fillStyle = mg;
          ctx.fillRect(298, 424, 284, 82);
          drawP9({
            id: 'Z_mirror_ref', pair: '02/02A', motion: 'sit', hideBuiltinProps: true, fixedPhase: 0.92, angle: 340,
            x: 452, y: 690, heightPx: 330, silhouette: 'flat', silhouetteColor: '#171020', alpha: 0.96, canvasSize: 720,
          }, f, totalFrames, cam, null, null);
          ctx.restore();
          drawRainStreaks(f, 0.30);
          ctx.restore();
          applyGrade('street_d7_chaos', 0.38);
          if (!isMirror) {
            badgeUrl = 'episodes/EP002/art/effects/time_badges.html';
            badgeTime = '18:55 น.'; badgeLoc = 'แยกอโศก';
          }
        } else {
          // Beat 3 (T31 Rear Bench, zoom=1.0 true scale):
          // Full adult Z silhouette LOCKED SEATED ('sit', fixedPhase=0.92, angle=315) — hips firmly ON cushion, knees bent naturally over front edge into footwell!
          const cam = beginCamera(1.0, 540, 960);
          drawPlate(SKY_BOKEH, 0);
          drawProp(RIM_SVG, 540, 960, 1080, 1920, { anchorX: 0.5, anchorY: 0.5, alpha: 0.85 + 0.12 * Math.sin(f * 0.22) });
          drawPlate('creative/environments/handoff/T31/far.png', 0);
          const sway = Math.sin(f * 0.14) * 5;
          drawP9({
            id: 'Z_T31_seated', pair: '02/02A', motion: 'sit', hideBuiltinProps: true,
            fixedPhase: 0.92 + Math.sin(f * 0.12) * 0.015, angle: 315,
            x: 840 + sway, y: 1840, heightPx: 1740,
            silhouette: 'flat', silhouetteColor: '#21182b', alpha: 0.96,
            canvasSize: 2300, depthLayer: 'hero',
          }, f, totalFrames, cam, contacts, qa);
          drawPlate('creative/environments/handoff/T31/near.png', 0);
          drawRainStreaks(f, 0.25);
          ctx.restore();
          applyGrade('street_d7_chaos', 0.35);
        }
        break;
      }

      case 'SC05_SH16': {
        if (f < 48) {
          const eyesOn = f >= 30;
          const t1 = seg(f, 0, 47);
          const cam = beginCamera(1.0, 540, 960);
          drawPlate(SKY_BOKEH, 0);
          const rimAlpha = eyesOn ? 1.0 : sLerp(0.80, 0.98, t1);
          drawProp(RIM_SVG, 540, 960, 1080, 1920, { anchorX: 0.5, anchorY: 0.5, alpha: rimAlpha });
          drawPlate('creative/environments/handoff/T31/far.png', 0);
          // Z stays SEATED (fixedPhase=0.92) while leaning/looming MUCH LARGER toward camera/driver (1760 -> 2320px, NOT BG zoom!)
          const loomH = sLerp(1760, 2320, t1);
          const loomX = sLerp(835, 700, t1);
          const loomY = sLerp(1845, 2140, t1);
          const loomAng = sLerp(315, 348, t1);
          drawP9({
            id: 'Z_T31_loom_eyes', pair: '02/02A', motion: 'sit', hideBuiltinProps: true,
            fixedPhase: 0.92, angle: loomAng,
            x: loomX, y: loomY, heightPx: loomH,
            silhouette: 'flat', silhouetteColor: '#1b1224', alpha: 0.97,
            customEyes: eyesOn, eyeColor: '#f2f7c8',
            canvasSize: 2700, depthLayer: 'hero',
          }, f, totalFrames, cam, contacts, qa);
          drawPlate('creative/environments/handoff/T31/near.png', 0);
          ctx.restore();
          applyGrade('street_d7_chaos', 0.35);
        } else if (f < 63) {
          // Beat 2A (48..62f — L01 "เฮ้ย!" 48..52 + locked censor [ติ๊ด!] 54..61): Intense Rearview Mirror Close-Up of 24/24A's terrified wide eyes
          const isBeep = f >= 54 && f < 62;
          const shakeX = Math.sin(f * 4.2) * (isBeep ? 12 : 5);
          const shakeY = Math.cos(f * 3.5) * (isBeep ? 8 : 3);
          const cam = beginCamera(2.35, 440 + shakeX, 465 + shakeY);
          drawPlate(SKY_BOKEH, 0);
          drawPlate('creative/environments/handoff/T32/far.png', 0, 360);
          ctx.save();
          ctx.beginPath();
          ctx.roundRect(298, 424, 284, 82, 10);
          ctx.clip();
          ctx.fillStyle = '#182233';
          ctx.fillRect(298, 424, 284, 82);
          // Tight close-up of 24A's terrified eyes & brow reflected in rearview mirror
          drawP9({
            id: '24A_mirror_eyes', pair: '24/24A', motion: 'freeze', hideBuiltinProps: true,
            face: 'shock', angle: 0, fixedPhase: 0.5,
            x: 440, y: 942, heightPx: 600, depthLayer: 'hero', shadow: false,
          }, f, totalFrames, cam, contacts, qa);
          ctx.fillStyle = 'rgba(255, 255, 255, 0.08)';
          ctx.fillRect(298, 424, 284, 24);
          ctx.restore();
          drawRainStreaks(f, 0.25);
          ctx.restore();
          applyGrade('street_d7_chaos', 0.42);
        } else if (f < 129) {
          // Beat 2B (63..128f — EXACT sync to L02 "พี่ไม่ได้หลับใช่มั้ย?!" 63..89 + panic recoil 90..128 before door burst at f=129!):
          // Realistic seated torso twist over left shoulder from driver seat (182 -> 215 deg, whip phase 0.06 -> 0.34) behind seatback!
          const tTwist = seg(f, 63, 73);
          const tRecoil = seg(f, 90, 128);
          const isSpeakingL02 = f >= 63 && f <= 89;
          const tremor = isSpeakingL02 ? Math.sin(f * 1.4) * 2.5 : Math.sin(f * 2.4) * 4.0;
          const twistAng = f <= 73
            ? sLerp(182, 214, tTwist)
            : (f <= 89 ? 214 + Math.sin(f * 0.7) * 3 : sLerp(214, 224, tRecoil));
          const twistPhase = f <= 73
            ? sLerp(0.06, 0.32, tTwist)
            : (f <= 89 ? 0.32 + Math.sin(f * 0.8) * 0.02 : sLerp(0.32, 0.38, tRecoil));
          const driverX = f <= 89 ? sLerp(860, 868, tTwist) : sLerp(868, 892, tRecoil);
          const cam = beginCamera(1.0, 540 + tremor, 960);
          drawPlate(SKY_BOKEH, 0);
          drawPlate('creative/environments/handoff/T32/far.png', 0, 360);
          drawP9({
            id: '24A_recoil_rear', pair: '24/24A', motion: 'whip', hideBuiltinProps: true,
            fixedPhase: twistPhase,
            face: 'shock', angle: twistAng,
            x: driverX, y: 2375, heightPx: 1840, depthLayer: 'hero', shadow: false,
            clipRect: [430, 300, 650, 1580],
            f0: 63, f1: 129, loop: false,
          }, f, totalFrames, cam, contacts, qa);
          drawPlate('creative/environments/handoff/T32/near.png', 0, 360);
          drawRainStreaks(f, 0.30);
          ctx.restore();
          applyGrade('street_d7_chaos', 0.45);
        } else {
          // Beat 3 (129..191f): Exterior T34 — FULL REAL-SCALE taxi (drawH=660 matching SH04 continuity!) + 24A scaling UP as he runs closer!
          const t3 = seg(f, 129, totalFrames - 1);
          const cam = beginCamera(sLerp(1.03, 1.0, t3), 540, 1360);
          drawPlate(SKY_DUSK, 0);
          drawPlate('creative/environments/handoff/T34/far.png', 0);
          drawT34Shutter(0);
          drawGroundShadow(955, 1726, 425, 38, 0.52);
          drawProp(TAXI_CLEAN, 955, 1745, null, 660);
          drawP9({
            id: '24A_flee_T34', pair: '24/24A', motion: 'flee', face: 'shock', angle: 270,
            x: sLerp(575, 70, t3),
            y: sLerp(1685, 1775, t3),
            heightPx: sLerp(640, 755, t3),
            depthLayer: 'hero',
            f0: 129, f1: totalFrames,
          }, f, totalFrames, cam, contacts, qa);
          drawRainStreaks(f, 0.38);
          ctx.restore();
          applyGrade('street_d7_chaos', 0.5);
        }
        break;
      }

      case 'SC05_SH17': {
        // 0..72f wide factory (22:30) | 72..168f tracking pan 21A staggering in | 168..258f framed cutaway badge scan green
        // R02: Real-scale factory props (pallet w=340, cart w=270, safety cone w=185) + clear unobstructed yellow walkway for 21A!
        const isScan = f >= 168;
        const tWalk = seg(f, 0, totalFrames - 1);
        const pan = isScan ? 65 : sLerp(-55, 65, seg(f, 40, 168));
        const z = isScan ? sLerp(1.10, 1.20, seg(f, 168, totalFrames - 1)) : sLerp(1.0, 1.10, seg(f, 40, 168));
        const cam = beginCamera(z, isScan ? 660 : 540, 1320);
        drawPlate('creative/environments/handoff/T47/far.png', pan * 0.45);
        drawGroundShadow(165 + pan * 0.65, 1558, 145, 22, 0.34);
        drawProp('creative/environments/handoff/props_library/prop_f01_pallet_boxes.png', 165 + pan * 0.65, 1565, 340, null);
        drawGroundShadow(885 + pan * 0.65, 1540, 115, 18, 0.32);
        drawProp('creative/environments/handoff/props_library/prop_f01_factory_cart.png', 885 + pan * 0.65, 1545, 270, null);
        drawGroundShadow(335 + pan * 0.78, 1670, 75, 14, 0.32);
        drawProp('creative/environments/handoff/props_library/prop_f01_safety_cone_sign.png', 335 + pan * 0.78, 1675, 185, null);
        // Oblivious night-shift coworkers standing further back along machine aisle (cleanly separated from 21A's yellow walkway!)
        drawP9({ id: '02A_fact', pair: '02/02A', motion: 'talk', face: 'worry', angle: 45, x: 405 + pan * 0.66, y: 1438, heightPx: 450, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '13A_fact', pair: '13/13A', motion: 'freeze', face: 'worry', angle: 315, x: 530 + pan * 0.66, y: 1445, heightPx: 455, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        // 21/21A human heavy staggering walk down yellow walkway (f3.walkHeavy -> f3.hurtStagger -> f3.walkHeavy, NO lurch!)
        const isStumble = f >= 130 && f < 172;
        const swayX = Math.sin(f * 0.24) * (isStumble ? 12 : 6);
        drawP9({
          id: '21A_stagger', pair: '21/21A',
          motion: isStumble ? 'f3.hurtStagger' : 'f3.walkHeavy',
          face: 'strain', angle: 90,
          wristProp: HANDKERCHIEF_SVG,
          x: sLerp(200, 725, tWalk) + swayX + pan * 0.88,
          y: sLerp(1475, 1705, tWalk),
          heightPx: sLerp(465, 660, tWalk),
          f0: isStumble ? 130 : (f < 130 ? 0 : 172),
          f1: isStumble ? 172 : (f < 130 ? 130 : totalFrames),
          depthLayer: 'hero',
        }, f, totalFrames, cam, contacts, qa);
        // T47 yellow-black foreground pillar OVER walkway
        drawPlate('creative/environments/handoff/T47/near.png', pan * 1.0);
        ctx.restore();
        // R02: Framed cutaway PiP insert for RFID badge scanner (positioned at reachable gate-height cutaway, never raw floating SVG)
        if (isScan) {
          const slide = sLerp(340, 0, seg(f, 168, 186));
          const cardX = 635 + slide, cardY = 535, cardW = 310, cardH = 340;
          ctx.save();
          ctx.fillStyle = 'rgba(11, 16, 28, 0.92)';
          ctx.strokeStyle = f >= 205 ? '#22c55e' : '#64748b';
          ctx.lineWidth = 4;
          ctx.beginPath();
          ctx.roundRect(cardX, cardY, cardW, cardH, 22);
          ctx.fill();
          ctx.stroke();
          drawProp(SCANNER_SVG, cardX + cardW * 0.5, cardY + cardH * 0.54, 180, null, { anchorX: 0.5, anchorY: 0.5 });
          if (f >= 205) {
            const gx = cardX + cardW * 0.5, gy = cardY + cardH * 0.54 - 42;
            const g = ctx.createRadialGradient(gx, gy, 4, gx, gy, 62);
            g.addColorStop(0, 'rgba(34, 197, 94, 0.95)');
            g.addColorStop(0.5, 'rgba(34, 197, 94, 0.45)');
            g.addColorStop(1, 'rgba(34, 197, 94, 0)');
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.arc(gx, gy, 62, 0, Math.PI * 2);
            ctx.fill();
          }
          ctx.restore();
        }
        applyGrade('bts_interior', 0.4);
        badgeUrl = 'episodes/EP002/art/effects/clock_overlay_2230.html';
        break;
      }

      case 'SC06_SH18': {
        // 22:45 rain on T34 — 01A scaled proportionally (h=700 at y=1745) to shophouse shutter, clean below ride_th_searching.html Safe Box!
        const blackout = f >= 36;
        const isSigh = f >= 122;
        const z = sLerp(1.02, 1.09, u);
        const cam = beginCamera(z, 540, 1280);
        drawPlate(SKY_DUSK, 0);
        ctx.fillStyle = 'rgba(8, 12, 26, 0.62)';
        ctx.fillRect(0, 0, W, H);
        drawPlate('creative/environments/handoff/T34/far.png', 0);
        drawT34Shutter(0);
        // Single clean step blackout on opposite right-side street lights (x:680..1080)
        if (blackout) {
          ctx.fillStyle = 'rgba(3, 6, 16, 0.68)';
          ctx.fillRect(680, 0, 400, H);
        }
        drawP9({
          id: '01A_end', pair: '01/01A',
          motion: isSigh ? 'freeze' : 'scroll',
          face: 'worry',
          angle: isSigh ? 0 : 45,
          addons: ['phone'],
          x: 415, y: 1745, heightPx: 700, depthLayer: 'hero',
          f0: isSigh ? 122 : 0, f1: isSigh ? totalFrames : 122,
        }, f, totalFrames, cam, contacts, qa);
        drawRainStreaks(f, 0.36);
        ctx.restore();
        applyGrade('street_d7_chaos', 0.45);
        ovUrl = 'episodes/EP002/art/overlays/ride_th_searching.html';
        ovProgress = u;
        break;
      }

      case 'SC06_SH19': {
        // T14 aerial Bangkok night blackout — T14/near.png (evening birds) STRICTLY HIDDEN!
        const z = f < 115 ? sLerp(1.18, 1.03, seg(f, 0, 115)) : sLerp(1.03, 1.0, seg(f, 115, totalFrames - 1));
        const cam = beginCamera(z, 540, 1080);
        drawPlate('creative/environments/handoff/T14/far.png', 0);
        ctx.restore();
        ovUrl = 'episodes/EP002/art/effects/bkk_night_blackout.html';
        ovProgress = u;
        break;
      }

      case 'SC06_SH20': {
        // Silent 48-frame static end card: EP003 • คืนที่ไม่มีใครหลับ
        ctx.fillStyle = '#05070e';
        ctx.fillRect(0, 0, W, H);
        ovUrl = 'episodes/EP002/art/overlays/ep003_endcard.html';
        break;
      }

      default:
        throw new Error('Unknown EP002 shotId: ' + shotId);
    }

    // Sync HTML overlay iframe & badge iframe deterministically
    await loadIframe(overlayFrame, ovUrl);
    if (ovUrl && overlayFrame.contentWindow) {
      if (ovProgress !== null && typeof overlayFrame.contentWindow.setProgress === 'function') {
        overlayFrame.contentWindow.setProgress(ovProgress);
      }
    }
    await loadIframe(badgeFrame, badgeUrl);
    if (badgeUrl && badgeFrame.contentWindow && badgeTime && typeof badgeFrame.contentWindow.setTimestamp === 'function') {
      badgeFrame.contentWindow.setTimestamp(badgeTime, badgeLoc || '', badgeBorder);
    }

    return { contacts, qa };
  }

  window.EP002Stage = {
    async init(shotId, scaleOut = 1.0) {
      const root = document.getElementById('root');
      root.style.transform = `scale(${scaleOut})`;
      const canvas = document.getElementById('stage');
      ctx = canvas.getContext('2d', { alpha: false });
      overlayFrame = document.getElementById('overlay');
      badgeFrame = document.getElementById('badge');
      await F3Wardrobe.ready;
      if (F3Rig.ready) await F3Rig.ready;
      const assets = SHOT_ASSETS[shotId] || [];
      await preloadList(assets);
      return { ok: true, preloaded: assets.length };
    },
    async renderFrame(shotId, f, totalFrames) {
      return await renderShotFrame(shotId, f, totalFrames);
    },
    shotAssetList: SHOT_ASSETS,
  };
})();
