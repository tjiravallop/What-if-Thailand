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
    const ax = opts.anchorX ?? 0.5;
    const ay = opts.anchorY ?? 1.0; // bottom-center default so props sit firmly on ground_y
    ctx.translate(x, y);
    if (opts.rot) ctx.rotate(opts.rot);
    if (opts.flip) ctx.scale(-1, 1);
    ctx.drawImage(im, -w * ax, -h * ay, w, h);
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
    const phaseRaw = (spec.phase || 0) + (spec.loop === false ? uLocal : ((cycles * (localF / durF)) % 1 + 1) % 1);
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
      // Optional clean handkerchief / bandage prop anchored near character wrist
      if (spec.wristProp && fr.cast?.[0]?.m?.arm?.[0]?.wrist) {
        const wr = fr.cast[0].m.arm[0].wrist;
        const wx = x + wr.x * 0.45 * sc;
        const wy = y + wr.y * 0.45 * sc;
        drawProp(spec.wristProp, wx, wy, 48 * sc * 0.55, null, { anchorX: 0.5, anchorY: 0.5 });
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
      drawProp('episodes/EP002/art/props/hero_arm_bandage.svg', mx, my, 46 * sc, null, { anchorX: 0.5, anchorY: 0.5, rot: ang });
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

  const SHOT_ASSETS = {
    SC01_SH01: [
      'creative/environments/handoff/T19/far.png',
      'creative/environments/handoff/T19/near.png',
      'creative/environments/handoff/b01/vehicles_v02/B05_elevated_original/props/altis_taxi_green_yellow.png',
      'creative/environments/handoff/b01/vehicles_v02/B05_elevated_original/props/altis_taxi_pink.png',
      'creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png',
      'creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_pickup_cage_white.png',
      'creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_bus_bmta_orange.png',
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
      'creative/environments/handoff/b01/vehicles_v02/B05_elevated_original/props/altis_taxi_green_yellow.png',
      'creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png',
      'creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_mpv_champagne.png',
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

  // Helper: render T19 gridlocked traffic BELOW T19/near.png railing
  function drawT19Traffic(f, dense = false) {
    const cars = dense ? [
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 470, 910, 120],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_mpv_champagne.png', 650, 930, 132],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_bus_ev_blue.png', 340, 1060, 210],
      ['creative/environments/handoff/b01/vehicles_v02/B05_elevated_original/props/altis_taxi_green_yellow.png', 590, 1085, 195],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 820, 1105, 190],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_mpv_champagne.png', 280, 1265, 250],
      ['creative/environments/handoff/b01/vehicles_v02/B05_elevated_original/props/altis_taxi_green_yellow.png', 555, 1295, 265],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_bus_ev_blue.png', 840, 1330, 290],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 350, 1470, 310],
      ['creative/environments/handoff/b01/vehicles_v02/B05_elevated_original/props/altis_taxi_green_yellow.png', 690, 1495, 320],
    ] : [
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_hatchback_white.png', 480, 920, 125],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_pickup_cage_white.png', 690, 950, 145],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_bus_bmta_orange.png', 360, 1110, 225],
      ['creative/environments/handoff/b01/vehicles_v02/B05_elevated_original/props/altis_taxi_green_yellow.png', 630, 1135, 210],
      ['creative/environments/handoff/b01/vehicles_v02/B05_elevated_original/props/altis_taxi_pink.png', 320, 1315, 265],
      ['creative/environments/handoff/props_library/T19_HighAngle_Rear/t19_rear_pickup_cage_white.png', 625, 1340, 275],
      ['creative/environments/handoff/b01/vehicles_v02/B05_elevated_original/props/altis_taxi_green_yellow.png', 480, 1500, 325],
    ];
    const pulse = 0.62 + 0.18 * Math.sin(f * 0.22);
    for (const [path, cx, cy, w] of cars) {
      drawProp(path, cx, cy, w, null, { anchorX: 0.5, anchorY: 1.0 });
      drawTaillightGlow(cx - w * 0.28, cy - w * 0.16, w * 0.13, w * 0.06, pulse);
      drawTaillightGlow(cx + w * 0.28, cy - w * 0.16, w * 0.13, w * 0.06, pulse);
    }
  }

  // Helper: draw T34/near.png UNSTRETCHED at exact rolling shutter box (plate x:240..880 -> 1080 canvas x:-20..620, y:680..1426)
  function drawT34Shutter(panX = 0) {
    const im = img('creative/environments/handoff/T34/near.png');
    if (!im) return;
    // T34/near.png is 824x960 prop; never stretch to 1600x1920!
    ctx.drawImage(im, -20 + panX, 680, 640, 746);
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
        const z = f < 66 ? sLerp(1.0, 1.05, seg(f, 0, 66)) : sLerp(1.05, 1.24, seg(f, 66, totalFrames - 1));
        const pan = f < 66 ? sLerp(-80, 35, seg(f, 0, 66)) : sLerp(35, 10, seg(f, 66, totalFrames - 1));
        const cam = beginCamera(z, 540, 1140);
        drawPlate('creative/environments/handoff/T19/far.png', pan * 0.45);
        drawT19Traffic(f, false);
        // Overpass railing STRICTLY ABOVE all vehicles
        drawPlate('creative/environments/handoff/T19/near.png', pan * 1.0);
        ctx.restore();
        applyGrade('street_rush_hour', 0.4);
        break;
      }

      case 'SC01_SH02': {
        const z = f < 95 ? sLerp(1.0, 1.04, seg(f, 0, 95)) : sLerp(1.04, 1.14, seg(f, 95, totalFrames - 1));
        const pan = f < 95 ? sLerp(-70, 25, seg(f, 0, 95)) : sLerp(25, 40, seg(f, 95, totalFrames - 1));
        const cam = beginCamera(z, 460, 1280);
        drawPlate(SKY_DUSK, pan * 0.15);
        drawPlate('creative/environments/handoff/T25/far.png', pan * 0.4);
        drawProp('creative/environments/handoff/props_library/Thai_Signs_BTS/bts_sign_exit_1_left.png', 520 + pan * 0.55, 620, 340, null, { anchorX: 0.5, anchorY: 0.5 });
        drawProp('creative/environments/handoff/props_library/Thai_Props_BTS/bts_info_pillar.png', 860 + pan * 0.7, 1520, 175, null);
        // Rushing crowd BEHIND T25/near.png pillar, scaled by perspective depth
        drawP9({ id: 'crowd_14A', pair: '14/14A', motion: 'f3.walkBrisk', face: 'worry', angle: 90, x: lerp(-60, 980, u) + pan * 0.55, y: 1380, heightPx: 390, depthLayer: 'far' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: 'crowd_13A', pair: '13/13A', motion: 'f3.runPanic', face: 'fear', angle: 90, x: lerp(-120, 1240, u) + pan * 0.65, y: 1455, heightPx: 435, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: 'crowd_02A', pair: '02/02A', motion: 'flee', face: 'worry', angle: 90, x: lerp(-240, 1180, clamp(u * 1.15 - 0.1)) + pan * 0.72, y: 1500, heightPx: 475, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        // T25 foreground pillar OVER rushing crowd
        drawPlate('creative/environments/handoff/T25/near.png', pan * 1.0);
        // 05/05A foreground near pillar reacting to rush
        drawP9({ id: '05A', pair: '05/05A', motion: f < 80 ? 'freeze' : 'whip', face: 'worry', angle: 45, x: 430 + pan * 0.9, y: 1580, heightPx: 590, depthLayer: 'hero', f0: f < 80 ? 0 : 80, f1: f < 80 ? 80 : totalFrames }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('bts_platform_asok', 0.5);
        badgeUrl = 'episodes/EP002/art/effects/time_badges.html';
        badgeTime = '17:55 น.'; badgeLoc = 'พร้อมพงษ์';
        break;
      }

      case 'SC01_SH03': {
        const isCutIn = f >= 62;
        const z = isCutIn ? sLerp(1.18, 1.32, seg(f, 62, totalFrames - 1)) : sLerp(1.0, 1.06, seg(f, 0, 62));
        const fx = isCutIn ? 620 : 540, fy = isCutIn ? 1240 : 1320;
        const pan = isCutIn ? sLerp(30, 50, seg(f, 62, totalFrames - 1)) : sLerp(-80, 30, seg(f, 0, 62));
        const cam = beginCamera(z, fx, fy);
        drawPlate(SKY_DUSK, pan * 0.15);
        drawPlate('creative/environments/handoff/T30/far.png', pan * 0.45);
        drawProp('creative/environments/handoff/props_library/Thai_Props_StreetLife/thai_bma_trash_bins.png', 940 + pan * 0.85, 1650, 150, null);
        // Parallax crowd exiting left-to-right (no child cast!)
        drawP9({ id: '14A', pair: '14/14A', motion: 'f3.walk', face: 'neutral', angle: 90, x: lerp(180, 960, u) + pan * 0.6, y: 1565, heightPx: 580, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '13A', pair: '13/13A', motion: 'f3.run', face: 'worry', angle: 90, x: lerp(-80, 1180, u) + pan * 0.68, y: 1590, heightPx: 600, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '02A', pair: '02/02A', motion: 'f3.walkBrisk', face: 'worry', angle: 90, x: lerp(40, 880, u) + pan * 0.78, y: 1615, heightPx: 625, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        // 01/01A foreground walks then stops to check phone at f=62
        const x01 = f < 62 ? sLerp(300, 610, seg(f, 0, 62)) : 610;
        drawP9({
          id: '01A', pair: '01/01A',
          motion: isCutIn ? 'scroll' : 'f3.walkBrisk',
          face: 'worry',
          angle: isCutIn ? 45 : 90,
          addons: isCutIn ? ['phone'] : undefined,
          x: x01 + pan * 0.9, y: 1645, heightPx: 650, depthLayer: 'hero',
          f0: isCutIn ? 62 : 0, f1: isCutIn ? totalFrames : 62,
        }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('street_rush_hour', 0.5);
        break;
      }

      case 'SC02_SH04': {
        // LOCKED 02 ART BLOCKING (6de02c5):
        // Taxi + 24A on LEFT ROAD LANE (x:120..560, road_y=1560)
        // 01A on RIGHT SIDEWALK (x:640..820, ground_y=1640)
        const isCutDriver = f >= 43; // Exact start of SC02_SH04_L02 ("ส่งรถครับ")
        const z = isCutDriver ? sLerp(1.26, 1.38, seg(f, 43, totalFrames - 1)) : sLerp(1.02, 1.08, seg(f, 0, 42));
        const fx = isCutDriver ? 360 : 540;
        const fy = isCutDriver ? 1320 : 1380;
        const cam = beginCamera(z, fx, fy);
        drawPlate(SKY_DUSK, 0);
        drawPlate('creative/environments/handoff/T30/far.png', 0);
        drawProp('creative/environments/handoff/props_library/Thai_Signs_BusTraffic/thai_bus_stop_sign.png', 970, 1650, 130, null);
        // Taxi rolls to stop (0..18f), sits during dialogue, creeps forward 2m after window shuts (72..95f)
        const taxiShift = f < 18 ? sLerp(-110, 0, seg(f, 0, 18)) : (f > 72 ? sLerp(0, 75, seg(f, 72, totalFrames - 1)) : 0);
        const taxiX = 330 + taxiShift;
        const roadY = 1560;
        // Clean Green-Yellow Taxi (no Toyota logo, fictional clean yellow plate)
        drawProp(TAXI_CLEAN, taxiX, roadY, null, 360, { anchorX: 0.5, anchorY: 1.0 });
        // 24/24A visible inside side window before power window snaps shut
        const winX = taxiX - 18, winY = roadY - 294, winW = 114, winH = 88;
        drawP9({
          id: '24A_driver', pair: '24/24A', motion: 'drive', face: 'worry', angle: 45,
          hideBuiltinProps: true,
          x: taxiX + 38, y: roadY - 10, heightPx: 410, depthLayer: 'mid', shadow: false,
          clipRect: [winX, winY, winW, winH],
        }, f, totalFrames, cam, contacts, qa);
        // Animated tinted power window rolling SNAP SHUT at f=61..73 right after "ส่งรถครับ"
        const winClose = seg(f, 61, 73);
        if (winClose > 0) {
          ctx.save();
          ctx.fillStyle = `rgba(15, 23, 42, ${0.84 * winClose})`;
          const wh = winH * winClose;
          ctx.fillRect(winX, winY + winH - wh, winW, wh);
          ctx.strokeStyle = 'rgba(148, 163, 184, 0.8)';
          ctx.lineWidth = 3;
          ctx.beginPath();
          ctx.moveTo(winX, winY + winH - wh);
          ctx.lineTo(winX + winW, winY + winH - wh);
          ctx.stroke();
          ctx.restore();
        }
        // 01/01A standing on RIGHT SIDEWALK (x=730 in 640..820, ground_y=1640) facing LEFT toward taxi (angle=315)
        drawP9({
          id: '01A_hail', pair: '01/01A',
          motion: f < 56 ? 'wave' : 'shrug',
          face: f < 56 ? 'worry' : 'shock',
          angle: 315,
          x: 730, y: 1640, heightPx: 650, depthLayer: 'hero',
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
        const isPush = f >= 42;
        const z = isPush ? sLerp(1.08, 1.28, seg(f, 42, totalFrames - 1)) : sLerp(1.02, 1.08, seg(f, 0, 42));
        const pan = isPush ? 15 : sLerp(-100, 15, seg(f, 0, 42));
        const cam = beginCamera(z, isPush ? 640 : 540, 1320);
        drawPlate(SKY_DUSK, pan * 0.15);
        drawPlate('creative/environments/handoff/T30/far.png', pan * 0.45);
        drawProp('creative/environments/handoff/b01/work/T10/props/scooter_teal.png', 900 + pan * 0.75, 1675, 480, null);
        // Crowd whips heads toward win stand
        drawP9({ id: '02A_win', pair: '02/02A', motion: 'whip', face: 'shock', angle: 45, x: 240 + pan * 0.75, y: 1605, heightPx: 615, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '13A_win', pair: '13/13A', motion: 'whip', face: 'worry', angle: 45, x: 370 + pan * 0.8, y: 1625, heightPx: 625, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        // Phi Win 07/07A + full-sized scooter + helmet (suppress built-in rig scooter)
        drawProp('creative/environments/handoff/b01/work/T10/props/scooter_maroon.png', 610 + pan * 0.9, 1720, 560, null);
        drawP9({
          id: '07A_win', pair: '07/07A',
          motion: isPush ? 'point' : 'ride',
          hideBuiltinProps: true,
          face: 'smirk',
          angle: isPush ? 315 : 90,
          x: 660 + pan * 0.9, y: 1640, heightPx: 650, depthLayer: 'hero',
          f0: isPush ? 42 : 0, f1: isPush ? totalFrames : 42,
        }, f, totalFrames, cam, contacts, qa);
        drawProp('creative/environments/handoff/b01/work/T10/props/helmet.png', 540 + pan * 0.9, 1345, 96, null, { anchorX: 0.5, anchorY: 0.5 });
        ctx.restore();
        applyGrade('street_rush_hour', 0.45);
        break;
      }

      case 'SC02_SH07': {
        const z = sLerp(1.02, 1.16, u);
        const pan = sLerp(-85, 70, seg(f, 0, 80));
        const fy = sLerp(1380, 1080, seg(f, 65, totalFrames - 1));
        const cam = beginCamera(z, 540, fy);
        drawPlate(SKY_DUSK, pan * 0.15);
        drawPlate('creative/environments/handoff/T30/far.png', pan * 0.45);
        // Left road lane stacking traffic
        drawProp(TAXI_CLEAN, 210 + pan * 0.65, 1555, null, 330);
        drawProp('creative/environments/handoff/props_library/Thai_Props_StreetLife/thai_noodle_food_cart.png', 930 + pan * 0.8, 1650, 260, null);
        // Overflowing sidewalk commuters
        drawP9({ id: '14A_w', pair: '14/14A', motion: 'f3.walk', face: 'worry', angle: 90, x: lerp(380, 740, u) + pan * 0.65, y: 1580, heightPx: 590, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '13A_w', pair: '13/13A', motion: 'f3.walk', face: 'worry', angle: 90, x: lerp(240, 660, u) + pan * 0.75, y: 1620, heightPx: 620, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '05A_w', pair: '05/05A', motion: 'f3.walk', face: 'worry', angle: 90, x: lerp(140, 560, u) + pan * 0.9, y: 1660, heightPx: 660, depthLayer: 'hero' }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('street_rush_hour', 0.5);
        break;
      }

      case 'SC03_SH08': {
        const isTap = f >= 70;
        const z = isTap ? sLerp(1.08, 1.32, seg(f, 70, totalFrames - 1)) : sLerp(1.02, 1.08, seg(f, 0, 70));
        const cam = beginCamera(z, 540, isTap ? 1020 : 1160);
        drawPlate(SKY_SUBURB, 0);
        drawPlate('creative/environments/handoff/T28/far.png', 0);
        drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_cabinet_teapot.png', 220, 1495, 290, null);
        drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_wood_chair.png', 505, 1695, 240, null);
        // Pa Jim 10/10A seated on wood chair behind teak table (hide built-in stool)
        drawP9({
          id: '10A_pajim', pair: '10/10A',
          motion: isTap ? 'scroll' : 'sit',
          hideBuiltinProps: true,
          face: isTap ? 'smirk' : 'worry',
          angle: isTap ? 45 : 90,
          addons: ['phone'],
          x: 500, y: isTap ? 1685 : 1695, heightPx: 680, depthLayer: 'hero',
          f0: isTap ? 70 : 0, f1: isTap ? totalFrames : 70,
        }, f, totalFrames, cam, contacts, qa);
        drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_teak_table.png', 730, 1760, 490, null);
        // Subtle cool phone glow on Auntie Jim when rapid-tapping
        if (isTap) {
          ctx.save();
          const g = ctx.createRadialGradient(580, 1210, 10, 580, 1210, 180);
          g.addColorStop(0, 'rgba(125, 211, 252, 0.25)');
          g.addColorStop(1, 'rgba(125, 211, 252, 0)');
          ctx.fillStyle = g;
          ctx.fillRect(360, 980, 420, 420);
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
        const isShock = f >= 38;
        const isHonk = f >= 96;
        const z = isHonk ? sLerp(1.26, 1.06, seg(f, 96, totalFrames - 1)) : (isShock ? sLerp(1.04, 1.26, seg(f, 38, 96)) : 1.04);
        const shakeX = isHonk ? Math.sin(f * 3.1) * 5 : 0;
        const cam = beginCamera(z, 540 + shakeX, 1300);
        drawPlate(SKY_DUSK, 0);
        drawPlate('creative/environments/handoff/T30/far.png', 0);
        drawProp('creative/environments/handoff/props_library/Thai_Signs_Expressway/thai_exp_bang_na_200m.png', 885, 705, 255, null, { anchorX: 0.5, anchorY: 0.5 });
        // Surrounding roadside cars swerving / cutting lanes at 4-6s
        const cutShift = isHonk ? sLerp(0, 120, seg(f, 96, totalFrames - 1)) : 0;
        drawProp(TAXI_CLEAN, 190 + cutShift, 1555, null, 340);
        drawP9({
          id: '01A_rumor', pair: '01/01A',
          motion: isShock ? 'flinch' : 'scroll',
          face: isShock ? 'shock' : 'worry',
          angle: isShock ? 0 : 45,
          addons: ['phone'],
          x: 610, y: 1645, heightPx: 650, depthLayer: 'hero',
          f0: isShock ? 38 : 0, f1: isShock ? totalFrames : 38,
        }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('street_rush_hour', 0.45);
        ovUrl = 'episodes/EP002/art/overlays/phone_rumor_alert_sh10.html';
        break;
      }

      case 'SC03_SH11': {
        const z = f < 85 ? sLerp(1.24, 1.20, seg(f, 0, 85)) : sLerp(1.20, 1.0, seg(f, 85, totalFrames - 1));
        const cam = beginCamera(z, 540, 1140);
        drawPlate('creative/environments/handoff/T19/far.png', 0);
        drawT19Traffic(f, true);
        // Overpass railing STRICTLY ABOVE all vehicles
        drawPlate('creative/environments/handoff/T19/near.png', 0);
        ctx.restore();
        applyGrade('street_d7_chaos', 0.4);
        break;
      }

      case 'SC04_SH12': {
        // Mid-shot cut at f=110 (~4.6s): Part A = T44 exterior canopy (HERO enters), Part B = T37 waiting room + Nurse 19A (L02 starts at f=217)
        if (f < 110) {
          const tA = seg(f, 0, 109);
          const cam = beginCamera(sLerp(1.0, 1.12, tA), 540, 1260);
          drawPlate(SKY_DUSK, sLerp(-30, 20, tA) * 0.15);
          drawPlate('creative/environments/handoff/T44/far.png', sLerp(-30, 20, tA) * 0.4);
          drawProp('creative/environments/handoff/props_library/prop_h01_wheelchair.png', 850, 1520, 195, null);
          // Canonical EP001 Orange-shirt HERO walking into canopy (480px -> 405px matching sliding door y:940..1360)
          drawHero({
            action: 'walk', expression: 'worry', bandage: true,
            x: sLerp(310, 585, tA),
            y: sLerp(1560, 1410, tA),
            heightPx: sLerp(480, 405, tA),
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
          const z = isNurseCU ? sLerp(1.16, 1.28, seg(f, 210, totalFrames - 1)) : 1.04;
          const pan = isNurseCU ? 35 : sLerp(-85, 35, tB);
          const cam = beginCamera(z, isNurseCU ? 630 : 540, isNurseCU ? 1240 : 1320);
          drawPlate('creative/environments/handoff/T37/far.png', pan * 0.45);
          drawProp('creative/environments/handoff/props_library/prop_h01_waiting_bench_4seat.png', 360 + pan * 0.65, 1450, 460, null);
          // Waiting patients seated cleanly ON bench row (hide built-in gray stools)
          drawP9({ id: '02A_wait', pair: '02/02A', motion: 'sit', hideBuiltinProps: true, face: 'worry', angle: 45, x: 250 + pan * 0.68, y: 1435, heightPx: 450, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
          drawP9({ id: '13A_wait', pair: '13/13A', motion: 'sit', hideBuiltinProps: true, face: 'strain', angle: 45, x: 420 + pan * 0.68, y: 1440, heightPx: 460, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
          // Triage desk + Nurse 19/19A
          drawP9({
            id: '19A_nurse', pair: '19/19A',
            motion: isNurseCU ? 'talk' : 'freeze',
            face: 'worry', angle: 315,
            x: 650 + pan * 0.85, y: 1620, heightPx: 650, depthLayer: 'hero',
            f0: isNurseCU ? 210 : 110, f1: isNurseCU ? totalFrames : 210,
          }, f, totalFrames, cam, contacts, qa);
          drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_hospital_triage_desk.png', 790 + pan * 0.9, 1690, 380, null);
          drawProp('creative/environments/handoff/props_library/prop_h01_clipboard_pen_topdown.png', 720 + pan * 0.9, 1380, 72, null, { anchorX: 0.5, anchorY: 0.5 });
          ctx.restore();
          applyGrade('office_d1', 0.35);
        }
        break;
      }

      case 'SC04_SH13': {
        // 0..60f two-shot 21A seated pressing clean handkerchief to wrist | 61..128f stands up talking ("หักเบี้ยขยัน") | 129..191f walks out door
        const phase = f < 61 ? 0 : (f < 129 ? 1 : 2);
        const z = phase === 0 ? 1.04 : (phase === 1 ? sLerp(1.16, 1.24, seg(f, 61, 128)) : sLerp(1.16, 1.06, seg(f, 129, totalFrames - 1)));
        const pan = phase === 2 ? sLerp(0, 95, seg(f, 129, totalFrames - 1)) : 0;
        const cam = beginCamera(z, phase === 1 ? 470 : 540, phase === 1 ? 1240 : 1320);
        drawPlate('creative/environments/handoff/T37/far.png', pan * 0.45);
        drawProp('creative/environments/handoff/props_library/prop_h01_waiting_bench_4seat.png', 280 + pan * 0.65, 1445, 420, null);
        drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_hospital_patient_chair_34.png', 440 + pan * 0.85, 1630, 195, null);
        drawProp('creative/environments/handoff/props_library/EP002_Furniture_Props/furn_hospital_patient_chair_34.png', 760 + pan * 0.85, 1630, 195, null);
        // 02/02B coworker watching 21A leave
        drawP9({
          id: '02B_wait', pair: '02/02B',
          motion: phase === 2 ? 'whip' : 'freeze',
          face: 'worry',
          angle: 315,
          x: 760 + pan * 0.85, y: 1620, heightPx: 640, depthLayer: 'mid',
        }, f, totalFrames, cam, contacts, qa);
        // 21/21A factory worker with clean wrist handkerchief (no wound, hide built-in stool)
        const x21 = phase === 2 ? sLerp(460, 1020, seg(f, 129, totalFrames - 1)) : 460;
        const y21 = phase === 2 ? sLerp(1620, 1460, seg(f, 129, totalFrames - 1)) : 1620;
        const h21 = phase === 2 ? sLerp(650, 520, seg(f, 129, totalFrames - 1)) : 650;
        drawP9({
          id: '21A_worker', pair: '21/21A',
          motion: phase === 0 ? 'sit' : (phase === 1 ? 'talk' : 'f3.walkBrisk'),
          hideBuiltinProps: phase === 0,
          face: phase === 2 ? 'strain' : 'worry',
          angle: phase === 2 ? 90 : 45,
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
        const beat = f < 65 ? 0 : (f < 130 ? 1 : 2);
        const z = beat === 0 ? sLerp(1.04, 1.12, seg(f, 0, 64)) : (beat === 1 ? 1.72 : sLerp(1.36, 1.56, seg(f, 130, totalFrames - 1)));
        const fx = beat === 1 ? 565 : 540;
        const fy = beat === 1 ? 1310 : (beat === 2 ? 1040 : 1240);
        const cam = beginCamera(z, fx, fy);
        drawPlate('creative/environments/handoff/T37/far.png', 0);
        drawProp('creative/environments/handoff/props_library/prop_h01_waiting_bench_4seat.png', 360, 1455, 440, null);
        drawHero({
          action: 'idleBreath',
          expression: beat === 0 ? 'worry' : 'fear',
          bandage: true,
          trembleAmp: beat >= 1 ? 6.5 : 1.5,
          sweatProgress: beat === 2 ? seg(f, 130, totalFrames - 1) : 0,
          x: 540, y: 1625, heightPx: 660,
          f0: 0, f1: totalFrames,
        }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyGrade('bts_interior', 0.45);
        break;
      }

      case 'SC05_SH15': {
        // LOCKED 6de02c5 + 2ca95d0 SHOT/REVERSE-SHOT:
        // Beat 1 (0..85f): T32 cropped x=360..1440 — 24A front driver (standing_ref=1100, head y:560..760, hideBuiltinProps, clipped behind steering wheel!)
        // Beat 2 (86..164f): T32 rearview mirror cut-in (plate x:646..954, y:416..514 -> canvas x:286..594) showing Z silhouette
        // Beat 3 (165..238f): Reverse-cut to T31 rear bench — Z silhouette ALONE (standing_ref=1350, seat_y=1400, NO 24A!)
        if (f < 165) {
          const isMirror = f >= 86;
          const z = isMirror ? sLerp(2.15, 2.45, seg(f, 86, 164)) : sLerp(1.0, 1.06, seg(f, 0, 85));
          const fx = isMirror ? 440 : 540;
          const fy = isMirror ? 465 : 960;
          const cam = beginCamera(z, fx, fy);
          drawPlate(SKY_BOKEH, Math.sin(f * 0.04) * 14);
          // T32 cropped x=360..1440 per 00 Ton (2ca95d0)
          drawPlate('creative/environments/handoff/T32/far.png', 0, 360);
          // Driver 24/24A seated cleanly behind right-hand steering wheel (hide built-in cartoon taxi, clip torso at dashboard y=1090)
          drawP9({
            id: '24A_T32', pair: '24/24A', motion: 'drive', hideBuiltinProps: true, face: 'worry', angle: 0,
            x: 815, y: 1380, heightPx: 1100, depthLayer: 'mid', shadow: false,
            clipRect: [560, 420, 520, 670],
          }, f, totalFrames, cam, contacts, qa);
          // Front seat/pillar foreground OVER driver
          drawPlate('creative/environments/handoff/T32/near.png', 0, 360);
          // Rearview mirror Z silhouette reflection inside mirror frame (plate x:646..954, y:416..514 -> canvas x:286..594)
          ctx.save();
          ctx.beginPath();
          ctx.roundRect(298, 424, 284, 82, 10);
          ctx.clip();
          ctx.fillStyle = '#191426';
          ctx.fillRect(298, 424, 284, 82);
          const mg = ctx.createRadialGradient(440, 465, 10, 440, 465, 150);
          mg.addColorStop(0, 'rgba(239, 68, 68, 0.55)');
          mg.addColorStop(0.6, 'rgba(245, 158, 11, 0.30)');
          mg.addColorStop(1, 'rgba(15, 23, 42, 0.1)');
          ctx.fillStyle = mg;
          ctx.fillRect(298, 424, 284, 82);
          drawP9({
            id: 'Z_mirror_ref', pair: '05/Z05', motion: 'twitch', angle: 0,
            x: 448, y: 690, heightPx: 300, silhouette: 'flat', silhouetteColor: '#1b1424', alpha: 0.96, canvasSize: 720,
          }, f, totalFrames, cam, null, null);
          ctx.restore();
          drawRainStreaks(f, 0.30);
          ctx.restore();
          applyGrade('street_d7_chaos', 0.4);
          if (!isMirror) {
            badgeUrl = 'episodes/EP002/art/effects/time_badges.html';
            badgeTime = '18:55 น.'; badgeLoc = 'แยกอโศก';
          }
        } else {
          // Beat 3: T31 rear bench — Z silhouette ALONE (standing_ref=1350, seat_y=1400, head y:620..800, x:520..860)
          const t3 = seg(f, 165, totalFrames - 1);
          const cam = beginCamera(sLerp(1.0, 1.15, t3), 680, 920);
          drawPlate(SKY_BOKEH, 0);
          drawProp(RIM_SVG, 540, 960, 1080, 1920, { anchorX: 0.5, anchorY: 0.5, alpha: 0.85 + 0.12 * Math.sin(f * 0.25) });
          drawPlate('creative/environments/handoff/T31/far.png', 0);
          drawP9({
            id: 'Z_T31_alone', pair: '05/Z05', motion: 'twitch', angle: 0,
            x: 715, y: 1715, heightPx: 1350,
            silhouette: 'flat', silhouetteColor: '#2a2033', alpha: 0.94,
            canvasSize: 1850, clipBottomY: 1418, depthLayer: 'hero',
          }, f, totalFrames, cam, contacts, qa);
          drawPlate('creative/environments/handoff/T31/near.png', 0);
          drawRainStreaks(f, 0.25);
          ctx.restore();
          applyGrade('street_d7_chaos', 0.35);
        }
        break;
      }

      case 'SC05_SH16': {
        // EXACT LOCKED AUDIO SYNC:
        // 0..47f: T31 rear bench — red rim flash + Z silhouette alert + faint white eyes ON at f=34..47 (~0.58s)
        // 48..128f: T32 front driver (crop x=360..1440) — 24A flinch recoil clipped behind steering wheel on L01 (48..53) + [ติ๊ด!] (54..62) + L02 (63..90)
        // 129..191f: T34 exterior — taxi on RIGHT road (x=860), 24A bolts out onto LEFT sidewalk (T34/near.png unstretched!)
        if (f < 48) {
          const eyesOn = f >= 34;
          const t1 = seg(f, 0, 47);
          const cam = beginCamera(sLerp(1.06, 1.24, t1), 710, 820);
          drawPlate(SKY_BOKEH, 0);
          const rimAlpha = eyesOn ? 1.0 : sLerp(0.75, 0.95, t1);
          drawProp(RIM_SVG, 540, 960, 1080, 1920, { anchorX: 0.5, anchorY: 0.5, alpha: rimAlpha });
          drawPlate('creative/environments/handoff/T31/far.png', 0);
          drawP9({
            id: 'Z_T31_eyes', pair: '05/Z05', motion: 'alert', angle: 0,
            x: 725, y: 1715, heightPx: 1350,
            silhouette: eyesOn ? 'eyes' : 'flat',
            silhouetteColor: '#2a2033', eyeColor: '#f2f7c8', alpha: 0.96,
            canvasSize: 1850, clipBottomY: 1418, depthLayer: 'hero',
            f0: 0, f1: 48, loop: false,
          }, f, totalFrames, cam, contacts, qa);
          drawPlate('creative/environments/handoff/T31/near.png', 0);
          ctx.restore();
          applyGrade('street_d7_chaos', 0.35);
        } else if (f < 129) {
          // Reverse-cut to T32 (crop x=360..1440) — 24A recoils cleanly BEHIND right-hand steering wheel!
          const isBeep = f >= 54 && f < 62;
          const shake = f < 78 ? Math.sin(f * 3.8) * (isBeep ? 12 : 7) : 0;
          const cam = beginCamera(sLerp(1.14, 1.26, seg(f, 48, 128)), 760 + shake, 820);
          drawPlate(SKY_BOKEH, 0);
          drawPlate('creative/environments/handoff/T32/far.png', 0, 360);
          drawP9({
            id: '24A_recoil_T32', pair: '24/24A', motion: 'flinch', hideBuiltinProps: true, face: 'shock', angle: 0,
            x: 815, y: 1525, heightPx: 1100, depthLayer: 'hero', shadow: false,
            clipRect: [560, 420, 520, 670],
            f0: 48, f1: 129, loop: false,
          }, f, totalFrames, cam, contacts, qa);
          drawPlate('creative/environments/handoff/T32/near.png', 0, 360);
          drawRainStreaks(f, 0.30);
          ctx.restore();
          applyGrade('street_d7_chaos', 0.45);
        } else {
          // Exterior T34: taxi on RIGHT road lane (x=860), 24A bursts out running left onto sidewalk!
          const t3 = seg(f, 129, totalFrames - 1);
          const cam = beginCamera(sLerp(1.08, 1.02, t3), 540, 1360);
          drawPlate(SKY_DUSK, 0);
          drawPlate('creative/environments/handoff/T34/far.png', 0);
          drawT34Shutter(0);
          drawProp(TAXI_CLEAN, 860, 1715, null, 370);
          drawP9({
            id: '24A_flee_T34', pair: '24/24A', motion: 'flee', face: 'shock', angle: 270,
            x: sLerp(680, 110, t3), y: 1700, heightPx: 670, depthLayer: 'hero',
            f0: 129, f1: totalFrames,
          }, f, totalFrames, cam, contacts, qa);
          drawRainStreaks(f, 0.38);
          ctx.restore();
          applyGrade('street_d7_chaos', 0.5);
        }
        break;
      }

      case 'SC05_SH17': {
        // 0..72f wide factory (22:30) | 72..168f tracking pan 21A staggering in | 168..258f cut-in badge scan green
        const isScan = f >= 168;
        const tWalk = seg(f, 0, totalFrames - 1);
        const pan = isScan ? 75 : sLerp(-65, 75, seg(f, 40, 168));
        const z = isScan ? sLerp(1.14, 1.28, seg(f, 168, totalFrames - 1)) : sLerp(1.0, 1.14, seg(f, 40, 168));
        const cam = beginCamera(z, isScan ? 680 : 540, 1320);
        drawPlate('creative/environments/handoff/T47/far.png', pan * 0.45);
        drawProp('creative/environments/handoff/props_library/prop_f01_pallet_boxes.png', 200 + pan * 0.65, 1520, 260, null);
        drawProp('creative/environments/handoff/props_library/prop_f01_factory_cart.png', 870 + pan * 0.65, 1530, 220, null);
        drawProp('creative/environments/handoff/props_library/prop_f01_safety_cone_sign.png', 360 + pan * 0.78, 1630, 110, null);
        // Oblivious night-shift coworkers
        drawP9({ id: '13A_fact', pair: '13/13A', motion: 'freeze', face: 'worry', angle: 315, x: 790 + pan * 0.7, y: 1510, heightPx: 500, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        drawP9({ id: '02A_fact', pair: '02/02A', motion: 'talk', face: 'worry', angle: 45, x: 640 + pan * 0.7, y: 1500, heightPx: 490, depthLayer: 'mid' }, f, totalFrames, cam, contacts, qa);
        // 21/21A human heavy staggering walk down yellow walkway (480px -> 600px perspective growth!)
        // Uses strictly human motions (f3.walkHeavy -> f3.hurtStagger stumble -> f3.walkHeavy) keeping 21A face & early-infection symptoms
        const isStumble = f >= 130 && f < 172;
        const swayX = Math.sin(f * 0.24) * (isStumble ? 12 : 6);
        drawP9({
          id: '21A_stagger', pair: '21/21A',
          motion: isStumble ? 'f3.hurtStagger' : 'f3.walkHeavy',
          face: 'strain', angle: 90,
          wristProp: HANDKERCHIEF_SVG,
          x: sLerp(230, 700, tWalk) + swayX + pan * 0.88,
          y: sLerp(1485, 1660, tWalk),
          heightPx: sLerp(480, 600, tWalk),
          f0: isStumble ? 130 : (f < 130 ? 0 : 172),
          f1: isStumble ? 172 : (f < 130 ? 130 : totalFrames),
          depthLayer: 'hero',
        }, f, totalFrames, cam, contacts, qa);
        // T47 yellow-black foreground pillar OVER walkway
        drawPlate('creative/environments/handoff/T47/near.png', pan * 1.0);
        // Badge scanner inset sliding in at 168..258f with GREEN LED turning on at f=205 (clear of 21A head!)
        if (isScan) {
          const slide = sLerp(260, 0, seg(f, 168, 188));
          const bx = 815 + slide, by = 850;
          drawProp(SCANNER_SVG, bx, by, 195, null, { anchorX: 0.5, anchorY: 0.5 });
          if (f >= 205) {
            ctx.save();
            const g = ctx.createRadialGradient(bx, by - 48, 4, bx, by - 48, 65);
            g.addColorStop(0, 'rgba(34, 197, 94, 0.95)');
            g.addColorStop(0.5, 'rgba(34, 197, 94, 0.45)');
            g.addColorStop(1, 'rgba(34, 197, 94, 0)');
            ctx.fillStyle = g;
            ctx.beginPath();
            ctx.arc(bx, by - 48, 65, 0, Math.PI * 2);
            ctx.fill();
            ctx.restore();
          }
        }
        ctx.restore();
        applyGrade('bts_interior', 0.4);
        badgeUrl = 'episodes/EP002/art/effects/clock_overlay_2230.html';
        break;
      }

      case 'SC06_SH18': {
        // 22:45 rain on T34 — clean single-step right-street blackout at f=36 (NO flicker >3Hz) + ride_th_searching.html in Safe Box
        const blackout = f >= 36;
        const isSigh = f >= 122;
        const z = sLerp(1.02, 1.10, u);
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
          x: 420, y: 1700, heightPx: 670, depthLayer: 'hero',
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
