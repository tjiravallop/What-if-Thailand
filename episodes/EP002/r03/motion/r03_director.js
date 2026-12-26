/* EP002 R03 G5 Full Motion Director — 39 Shots / 3,360 Frames @ 24fps (1080x1920)
 * Owner: 03 มูฟ (MOVE) | Base: work @ 9a917a7
 *
 * Strictly obeys:
 * - G3 Locked Timeline: episodes/EP002/r03/audio/EP002_R03_timing_locked.csv (39 shots, 3,360 frames, 140.00s)
 * - EP001 Continuity Locks:
 *     G01 = '26/26A' (orange shirt, left forearm bandage, queue 085)
 *     G02 = 'W08/T08' (grey shirt, right back-of-hand bandage, taxi rear passenger)
 *     G03 = 'W16/T16' (blue shirt, right upper-arm bandage + yellow-taped lanyard, queue 084, face concealed until SH34)
 * - Camera & Scale Playbook v1.4.2 (all 6 rules + F3CameraScale helper):
 *     scaleAtY, invDepthLerp, propScaleAtY, projectToVP, drawContactShadow, sceneTintColor, drawCalloutCard, cameraBob, minZoomForRoll
 * - Rearview Mirror SH01 / SH26 / SH27: dark grey cabin backdrop + F3Scenes.silhouette() (flat -> glowing white eyes in SH27)
 * - Silent-speech shots (100% no voice/subs): SH18, SH27, SH36, SH38, SH39
 * - Single 8-frame censor beep at global f2288 (SH28 local f8..16)
 */
(function () {
  'use strict';

  const W = 1080, H = 1920;
  const F3_SCENE_UNIT_H = 270;
  const C = window.F3CameraScale;

  const INK = '#0b1c29';
  const GOLD = '#ffcb56';
  const MINT = '#74e3c5';
  const WHITE = '#fff6df';
  const RED = '#ef4444';

  const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
  const smooth = t => { const c = clamp(t); return c * c * (3 - 2 * c); };
  const lerp = (a, b, t) => a + (b - a) * t;
  const sLerp = (a, b, t) => lerp(a, b, smooth(t));
  const seg = (f, f0, f1) => (f1 <= f0 ? 1 : clamp((f - f0) / (f1 - f0)));

  // Locked EP001 Survivor Identities
  const G01 = '26/26A';
  const G02 = 'W08/T08';
  const G03 = 'W16/T16';

  // Verified repo asset paths
  const SKY_DUSK = 'creative/environments/handoff/sky_parallax/Sky_BKK_RainyDusk_1751.png';
  const SKY_BOKEH = 'creative/environments/handoff/sky_parallax/Backdrop_BKK_TrafficBokeh_RainyNight.png';
  const SKY_SUBURB = 'creative/environments/handoff/sky_parallax/Backdrop_Thai_SuburbRainyNight_Window.png';
  const OPEN_B = 'episodes/EP002/art/opening/opening_opt_b_1600x1920.png';
  const BRAKE_SVG = 'episodes/EP002/art/opening/brake_light_glow_overlay.svg';
  const TAXI_CLEAN = 'episodes/EP002/art/props/taxi_green_yellow_clean.png';
  const SCANNER_SVG = 'episodes/EP002/art/props/factory_badge_scanner.svg';
  const RIM_SVG = 'episodes/EP002/art/effects/taxi_rim_backlight.svg';
  const T25_FAR = 'creative/environments/handoff/T25/far.png';
  const T28_FAR = 'creative/environments/handoff/T28/far.png';
  const T30_FAR = 'creative/environments/handoff/T30/far.png';
  const T31_FAR = 'creative/environments/handoff/T31/far.png';
  const T31_NEAR = 'creative/environments/handoff/T31/near.png';
  const T32_FAR = 'creative/environments/handoff/T32/far.png';
  const T32_NEAR = 'creative/environments/handoff/T32/near.png';
  const T34_FAR = 'creative/environments/handoff/T34/far.png';
  const T34_NEAR = 'creative/environments/handoff/T34/near.png';
  const T37_FAR = 'creative/environments/handoff/T37/far.png';
  const T44_FAR = 'creative/environments/handoff/T44/far.png';
  const T47_FAR = 'creative/environments/handoff/T47/far.png';
  const PROP_BUS_SIGN = 'creative/environments/handoff/props_library/Thai_Signs_BusTraffic/thai_bus_stop_sign.png';
  const PROP_CABINET = 'creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_cabinet_teapot.png';
  const PROP_CHAIR_WOOD = 'creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_wood_chair.png';
  const PROP_TABLE_TEAK = 'creative/environments/handoff/props_library/EP002_Furniture_Props/furn_pajim_teak_table.png';
  const PROP_BIN = 'creative/environments/handoff/props_library/prop_h01_biohazard_bin.png';
  const PROP_CHAIR_HOSP = 'creative/environments/handoff/props_library/EP002_Furniture_Props/furn_hospital_patient_chair_34.png';
  const PROP_CURTAIN = 'creative/environments/handoff/props_library/prop_h01_privacy_curtain.png';
  const PROP_PALLET = 'creative/environments/handoff/props_library/prop_f01_pallet_boxes.png';
  const PROP_CART = 'creative/environments/handoff/props_library/prop_f01_factory_cart.png';
  const PROP_CONE = 'creative/environments/handoff/props_library/prop_f01_safety_cone_sign.png';
  const EP001_F1601 = 'episodes/EP002/r03/motion/cache/ref_stills/ep001_f1601.jpg';
  const EP001_F2450 = 'episodes/EP002/r03/motion/cache/ref_stills/ep001_f2450.jpg';

  const imgCache = new Map();
  let ctx = null;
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
    return imgCache.get(url + '__resolved') || null;
  }

  async function preloadList(paths) {
    const uniq = [...new Set(paths.filter(Boolean))];
    await Promise.all(uniq.map(async p => {
      const url = p.startsWith('/') ? p : '/' + p;
      const loaded = await loadImg(p);
      imgCache.set(url + '__resolved', loaded);
    }));
  }

  // Drawing primitives (1080x1920 native)
  function box(x, y, w, h, f = INK, r = 0) {
    ctx.fillStyle = f;
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, r);
    ctx.fill();
  }
  function strokeBox(x, y, w, h, f = INK, lw = 4, r = 0) {
    ctx.strokeStyle = f;
    ctx.lineWidth = lw;
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, r);
    ctx.stroke();
  }
  function line(x, y, X, Y, f, w) {
    ctx.strokeStyle = f;
    ctx.lineWidth = w;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(X, Y);
    ctx.stroke();
  }
  function disc(x, y, r, f) {
    ctx.fillStyle = f;
    ctx.beginPath();
    ctx.arc(x, y, Math.max(0.5, r), 0, Math.PI * 2);
    ctx.fill();
  }
  function ring(x, y, r, f = GOLD, w = 10) {
    ctx.strokeStyle = f;
    ctx.lineWidth = w;
    ctx.beginPath();
    ctx.arc(x, y, Math.max(1, r), 0, Math.PI * 2);
    ctx.stroke();
  }
  function glow(x, y, r, color) {
    const grd = ctx.createRadialGradient(x, y, 0, x, y, Math.max(1, r));
    const zero = color.startsWith('#') ? color.slice(0, 7) + '00' : color.replace(/[\d.]+\)\s*$/, '0)');
    grd.addColorStop(0, color);
    grd.addColorStop(1, zero);
    disc(x, y, r, grd);
  }
  function drawPath(d, color, strokeW = 0) {
    const p = new Path2D(d);
    ctx.fillStyle = color;
    ctx.fill(p);
    if (strokeW > 0) {
      ctx.strokeStyle = INK;
      ctx.lineWidth = strokeW;
      ctx.stroke(p);
    }
  }
  function text(s, y, size = 56, f = WHITE, x = 540, maxW = 860, align = 'center') {
    ctx.save();
    ctx.fillStyle = f;
    ctx.font = `700 ${size}px "Noto Sans Thai", sans-serif`;
    ctx.textAlign = align;
    ctx.textBaseline = 'alphabetic';
    ctx.fillText(s, x, y, maxW);
    ctx.restore();
  }
  function textShadow(s, y, size = 56, f = WHITE, x = 540, maxW = 860, align = 'center') {
    ctx.save();
    ctx.shadowColor = 'rgba(6, 12, 22, 0.92)';
    ctx.shadowBlur = 16;
    ctx.shadowOffsetY = 4;
    text(s, y, size, f, x, maxW, align);
    ctx.restore();
  }
  // Safe-area location/time pill (Reels Safe Area x: 64..880, y: 120..1420)
  function labelPill(s, y = 215, accent = GOLD, alpha = 1) {
    if (alpha <= 0.01) return;
    ctx.save();
    ctx.globalAlpha *= alpha;
    box(66, y - 82, 790, 114, 'rgba(11, 28, 41, 0.90)', 22);
    strokeBox(66, y - 82, 790, 114, 'rgba(255, 203, 86, 0.42)', 3, 22);
    text(s, y - 6, 48, accent, 461, 740);
    ctx.restore();
  }

  function beginCamera(zoom = 1.0, fx = W / 2, fy = H / 2, rollDeg = 0) {
    // Inverse-rotated viewport bounds in world space, including sub-degree roll.
    const rad = rollDeg * Math.PI / 180;
    const c = Math.abs(Math.cos(rad)), s = Math.abs(Math.sin(rad));
    const spanX = W * c + H * s, spanY = H * c + W * s;
    const safeZoom = Math.max(zoom, spanX / W, spanY / H, C.minZoomForRoll(rollDeg, W, H, 1.02));
    const rx = spanX / (2 * safeZoom), ry = spanY / (2 * safeZoom);
    fx = clamp(fx, rx, W - rx);
    fy = clamp(fy, ry, H - ry);
    ctx.save();
    ctx.translate(W / 2, H / 2);
    if (rollDeg) ctx.rotate(rollDeg * Math.PI / 180);
    ctx.scale(safeZoom, safeZoom);
    ctx.translate(-fx, -fy);
    return { zoom: safeZoom, fx, fy, rollDeg, matrix: ctx.getTransform() };
  }

  function drawPlate(relPath, panX = 0, cropX0 = null, alpha = 1) {
    const im = img(relPath);
    if (!im) return;
    const scale = Math.max(W / im.width, H / im.height);
    const drawW = im.width * scale, drawH = im.height * scale;
    const baseX = cropX0 === null ? (W - drawW) / 2 : -cropX0 * scale;
    const left = clamp(baseX + panX, W - drawW, 0);
    ctx.save();
    ctx.globalAlpha *= alpha;
    ctx.drawImage(im, left, (H - drawH) / 2, drawW, drawH);
    ctx.restore();
  }

  function drawImageFit(relPath, x, y, w, h, alpha = 1) {
    const im = img(relPath);
    if (!im) return;
    ctx.save();
    ctx.globalAlpha *= alpha;
    ctx.drawImage(im, x, y, w, h);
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
    const ay = opts.anchorY ?? 1.0;
    ctx.translate(x, y);
    if (opts.rot) ctx.rotate(opts.rot);
    if (opts.flip) ctx.scale(-1, 1);
    const passes = Math.max(1, opts.solidify || 1);
    for (let i = 0; i < passes; i++) {
      ctx.drawImage(im, -w * ax, -h * ay, w, h);
    }
    ctx.restore();
  }

  function drawT34Shutter(panX = 0) {
    const im = img(T34_NEAR);
    if (!im) return;
    ctx.save();
    ctx.drawImage(im, -362 + panX, 670, 740, 862);
    ctx.restore();
  }

  function drawRainStreaks(f, alpha = 0.28) {
    ctx.save();
    ctx.strokeStyle = `rgba(186, 230, 253, ${alpha})`;
    ctx.lineWidth = 2;
    for (let i = 0; i < 42; i++) {
      const seed = (i * 197 + f * 37) % 1000;
      const rx = ((i * 83 + f * 17) % (W + 240)) - 120;
      const ry = ((seed * 2.4 + f * 96) % (H + 260)) - 130;
      const len = 46 + (i % 4) * 18;
      ctx.beginPath();
      ctx.moveTo(rx, ry);
      ctx.lineTo(rx - 12, ry + len);
      ctx.stroke();
    }
    ctx.restore();
  }

  function drawVignette(strength = 0.36) {
    const grd = ctx.createRadialGradient(W / 2, H * 0.48, W * 0.25, W / 2, H * 0.48, H * 0.65);
    grd.addColorStop(0, 'rgba(6, 12, 22, 0)');
    grd.addColorStop(1, `rgba(6, 12, 22, ${strength})`);
    ctx.fillStyle = grd;
    ctx.fillRect(0, 0, W, H);
  }

  function applyTint(rgba) {
    ctx.fillStyle = rgba;
    ctx.fillRect(0, 0, W, H);
  }

  // Bone-locked bandage & yellow-taped lanyard continuity for G01 / G02 / G03
  function drawBandageWrap(cx, cy, ang, len, thick) {
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(ang);
    box(-len / 2, -thick / 2, len, thick, INK, thick * 0.24);
    box(-len / 2 + 2.5, -thick / 2 + 2.5, Math.max(2, len - 5), Math.max(2, thick - 5), WHITE, thick * 0.20);
    line(-len * 0.16, -thick * 0.35, len * 0.10, thick * 0.35, '#bdb399', Math.max(1.5, thick * 0.10));
    line(len * 0.08, -thick * 0.35, len * 0.26, thick * 0.32, '#bdb399', Math.max(1.2, thick * 0.08));
    ctx.restore();
  }

  function drawWoundAndLanyard(v, x, y, sc, kind, badge) {
    if (!v || !v.p || !v.p.arms) return;
    const ox = v.origin[0], oy = v.origin[1];
    const toScreen = pt => [x + (ox + pt[0]) * sc, y + (oy + pt[1]) * sc];
    const rightArm = v.p.arms.find(a => a.s === -1) || v.p.arms[0];
    const leftArm = v.p.arms.find(a => a.s === 1) || v.p.arms[1];

    if (kind === 'G01' && leftArm) {
      // G01: Left forearm bandage
      const e = toScreen(leftArm.elbow), h = toScreen(leftArm.hand);
      const mx = lerp(e[0], h[0], 0.52), my = lerp(e[1], h[1], 0.52);
      const ang = Math.atan2(h[1] - e[1], h[0] - e[0]);
      drawBandageWrap(mx, my, ang, 16 * sc, 11 * sc);
    } else if (kind === 'G02' && rightArm) {
      // G02: Right back-of-hand bandage
      const e = toScreen(rightArm.elbow), h = toScreen(rightArm.hand);
      const mx = lerp(e[0], h[0], 0.90), my = lerp(e[1], h[1], 0.90);
      const ang = Math.atan2(h[1] - e[1], h[0] - e[0]);
      drawBandageWrap(mx, my, ang, 13 * sc, 9.5 * sc);
    } else if (kind === 'G03' && rightArm) {
      // G03: Right upper-arm bandage + bright yellow tape on lanyard
      const sh = toScreen(rightArm.sh), el = toScreen(rightArm.elbow);
      const mx = lerp(sh[0], el[0], 0.48), my = lerp(sh[1], el[1], 0.48);
      const ang = Math.atan2(el[1] - sh[1], el[0] - sh[0]);
      drawBandageWrap(mx, my, ang, 16 * sc, 11 * sc);
      if (badge) {
        const [nx, ny] = toScreen(v.p.neck);
        const [hx, hy] = toScreen(v.p.hip);
        const bx = lerp(nx, hx, 0.5) + badge.swing;
        const by = lerp(ny, hy, badge.drop);
        for (const side of [-1, 1]) {
          const sx = nx + side * 8 * sc;
          line(sx, ny + 6 * sc, bx, by, INK, 2.2 * sc);
          if (side === -1) {
            line(lerp(sx, bx, 0.24), lerp(ny + 6 * sc, by, 0.24),
              lerp(sx, bx, 0.65), lerp(ny + 6 * sc, by, 0.65), GOLD, 4 * sc);
          }
        }
        drawCompactHeldBadge(bx, by, badge.size, -badge.swing / 160);
      } else if (v.p.neck) {
        const nk = toScreen(v.p.neck);
        const strapEnd = [lerp(nk[0], sh[0], 0.55), lerp(nk[1], el[1], 0.65)];
        line(nk[0], nk[1], strapEnd[0], strapEnd[1], INK, Math.max(2.5, 3.2 * sc));
        // Yellow tape strip on lanyard
        const ty0 = lerp(nk[1], strapEnd[1], 0.35), ty1 = lerp(nk[1], strapEnd[1], 0.72);
        const tx0 = lerp(nk[0], strapEnd[0], 0.35), tx1 = lerp(nk[0], strapEnd[0], 0.72);
        line(tx0, ty0, tx1, ty1, GOLD, Math.max(4, 5.2 * sc));
      }
    }
  }

  // Unified P9 Character Renderer + QA + Contact Telemetry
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
    const sc = spec.scale ?? ((spec.heightPx || 640) / F3_SCENE_UNIT_H);
    const x = spec.x, y = spec.y;

    if (spec.shadow !== false && !spec.silhouette) {
      C.drawContactShadow(ctx, x, y, 28 * sc, 7 * sc, { alpha: spec.shadowAlpha ?? 0.30 });
    }

    const origProps = F3Scenes.props;
    if (spec.hideBuiltinProps) F3Scenes.props = () => {};
    try {
      if (spec.silhouette) {
        ctx.save();
        if (spec.clipRect) {
          const [rx, ry, rw, rh] = spec.clipRect;
          ctx.beginPath(); ctx.rect(rx, ry, rw, rh); ctx.clip();
        }
        F3Scenes.silhouette(ctx, fr, angle, {
          color: spec.silhouetteColor || '#101722',
          alpha: spec.alpha ?? 0.98,
          eyes: spec.silhouette === 'eyes',
          eyeColor: spec.eyeColor || '#fffade',
          x, y, scale: sc,
          canvasSize: spec.canvasSize || Math.max(840, Math.ceil(sc * 380)),
        });
        if (spec.customEyes) {
          const proj = F3Scenes.project(fr, angle);
          const v = proj?.list?.[0];
          if (v?.p?.face) {
            const fx = x + (v.origin[0] + v.p.face[0]) * sc;
            const fy = y + (v.origin[1] + v.p.face[1]) * sc;
            ctx.save();
            ctx.shadowColor = '#fffade';
            ctx.shadowBlur = Math.max(12, 5.5 * sc);
            ctx.fillStyle = spec.eyeColor || '#fffade';
            const sep = (spec.eyeSep ?? 5.6) * sc;
            const rx = (spec.eyeRx ?? 2.9) * sc;
            const ry = (spec.eyeRy ?? 1.55) * sc;
            const ey = fy - (spec.eyeLift ?? 2.4) * sc;
            for (const dir of [-1, 1]) {
              ctx.beginPath();
              ctx.ellipse(fx + dir * sep, ey, rx, ry, dir * -0.16, 0, Math.PI * 2);
              ctx.fill();
            }
            ctx.restore();
          }
        }
        ctx.restore();
      } else {
        ctx.save();
        if (spec.clipRect) {
          const [rx, ry, rw, rh] = spec.clipRect;
          ctx.beginPath(); ctx.rect(rx, ry, rw, rh); ctx.clip();
        }
        ctx.translate(x, y);
        ctx.scale(sc, sc);
        F3Scenes.action(ctx, fr, angle);
        ctx.restore();

        if (spec.wound) {
          const proj = F3Scenes.project(fr, angle);
          drawWoundAndLanyard(proj?.list?.[0], x, y, sc, spec.wound, spec.badge);
        }
      }
    } finally {
      F3Scenes.props = origProps;
    }

    // Contact & QA telemetry
    if (contactsOut || qaOut) {
      const proj = F3Scenes.project(fr, angle);
      const v = proj?.list?.[0];
      if (v && v.p) {
        if (contactsOut && !spec.silhouette && spec.trackSteps !== false && v.p.floor) {
          const key = (spec.id || spec.pair) + '@' + sceneId;
          const prev = floorState[key] || [false, false];
          for (let li = 0; li < 2; li++) {
            const down = Boolean(v.p.floor[li]);
            if (down && !prev[li]) {
              contactsOut.push({ localFrame: f, actor: spec.id || spec.pair, fx: 'step', gain: spec.stepGain ?? 0.35 });
            }
            prev[li] = down;
          }
          floorState[key] = prev;
        }
        if (qaOut && v.p.face && !spec.silhouette) {
          const sx = (x + (v.origin[0] + v.p.face[0]) * sc - cam.fx) * cam.zoom + W / 2;
          const sy = (y + (v.origin[1] + v.p.face[1]) * sc - cam.fy) * cam.zoom + H / 2;
          qaOut.heads.push({ id: spec.id || spec.pair, x: Math.round(sx), y: Math.round(sy), r: Math.round(16 * sc * cam.zoom) });
          qaOut.poses.push({ id: spec.id || spec.pair, x: Math.round(x), y: Math.round(y), h: Math.round(sc * F3_SCENE_UNIT_H) });
        }
      }
    }
    return fr;
  }

  // Shared Scene Helpers (1080x1920 native, Rule 1..6 compliant)
  function drawCharm(x, y, s = 1, swayRad = 0) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(s, s);
    line(0, -16, 0, 16, INK, 8);
    box(-30, 8, 60, 16, INK, 6);
    ctx.save();
    ctx.translate(0, 18);
    ctx.rotate(swayRad);
    line(0, 0, 0, 34, GOLD, 3.2);
    for (let j = 0; j < 14; j++) {
      disc(12 * Math.cos(j * 0.449), 46 + 18 * Math.sin(j * 0.449), 5.2, '#e4dcb2');
    }
    disc(0, 68, 8, '#f6982c');
    drawPath('M-30 8H16L-6 82H-38Z', '#a3d7e640');
    ctx.restore();
    ctx.restore();
  }

  function drawBadgeLanyard(x, y, s = 1, rot = -0.16) {
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(s, s);
    ctx.rotate(rot);
    line(0, 0, -168, -504, INK, 34);
    line(0, 0, 146, -520, INK, 34);
    // Signature yellow tape wrapped around lanyard strap
    line(-90, -270, -56, -168, GOLD, 52);
    box(-162, 0, 324, 220, INK, 20);
    box(-148, 12, 296, 194, WHITE, 14);
    box(-148, 12, 296, 44, '#048687', 10);
    text('STAFF', 45, 26, WHITE, 0, 240);
    for (let i = 0; i < 17; i++) {
      box(-118 + i * 14, 96, 4 + (i % 4) * 2, 70, INK);
    }
    ctx.restore();
  }

  function drawCompactHeldBadge(x, y, s = 0.34, rot = -0.14) {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(rot);
    ctx.scale(s, s);
    box(-162, 0, 324, 220, INK, 20);
    box(-148, 12, 296, 194, WHITE, 14);
    box(-148, 12, 296, 44, '#048687', 10);
    for (let i = 0; i < 17; i++) {
      box(-118 + i * 14, 96, 4 + (i % 4) * 2, 70, INK);
    }
    ctx.restore();
  }

  function ticketHand(frame, x, y, height) {
    const { origin, p } = F3Scenes.project(frame, 45).list[0];
    const { hand } = p.arms.find(a => a.s === -1);
    const sc = height / F3_SCENE_UNIT_H;
    return [x + (origin[0] + hand[0]) * sc, y + (origin[1] + hand[1]) * sc];
  }

  function drawQueueTicket(cam, id, x, y, px, py, scalePop = 1) {
    if (scalePop <= 0.01) return;
    ctx.save();
    const cx = x + 157, cy = y + 99;
    ctx.translate(cx, cy);
    ctx.scale(scalePop, scalePop);
    ctx.translate(-cx, -cy);
    const target = ctx.getTransform().inverse().multiply(cam.matrix).transformPoint({ x: px, y: py });
    const card = C.drawCalloutCard(ctx, {
      x, y, w: 314, h: 198,
      // Cancel the badge pop only for the world-locked leader endpoint.
      pointer: [target.x, target.y],
      badgeText: 'คิวตรวจ',
      ink: INK, bg: WHITE, accent: GOLD,
    });
    text(id, card.y + 150, 114, INK, card.x + card.w / 2, 268);
    ctx.restore();
  }

  function drawThumb(offsetPx) {
    ctx.save();
    ctx.translate(offsetPx, 0);
    ctx.scale(2, 2);
    ctx.filter = 'blur(4px)';
    drawPath('M551 806 Q436 661 426 535 C423 474 387 373 376 289 C365 202 428 174 463 239 Q498 311 504 383 L570 566Z', '#b96544', 6);
    drawPath('M525 644 Q448 499 438 407 Q374 242 400 219 Q438 193 468 273 L516 463Z', '#e29b68');
    drawPath('M393 287 Q380 233 408 225 Q440 215 453 275 L457 302 Q428 319 401 310Z', '#fac39a', 2);
    line(416, 365, 463, 348, '#954628', 4);
    line(429, 375, 457, 365, '#954628', 2);
    ctx.restore();
  }

  // Rearview Mirror ECU (SH01, SH26, SH27): Dark grey cabin + F3Scenes.silhouette() (flat -> white eyes SH27)
  function drawMirrorECU(f, totalFrames, cam, opts = {}) {
    const eyesOn = Boolean(opts.eyesOn);
    const closeZoom = opts.closeZoom ?? 1.0;
    const headAngle = opts.headAngle ?? 0;
    const cabinDark = opts.cabinDark ?? 0;
    const loomY = opts.loomY ?? 0;
    const poseMotion = opts.motion || 'sit';
    const fixedPhase = opts.fixedPhase ?? 0.34;
    const bokehDrift = Math.sin(f * 0.06) * 28;

    // Background T32 interior darkened
    drawPlate(SKY_BOKEH, bokehDrift * 0.4);
    drawPlate(T32_FAR, 0, 360);
    applyTint('rgba(9, 20, 33, 0.56)');

    // Rearview mirror stem & housing (Upper-Third Face-Safe y: 400..1000)
    ctx.save();
    ctx.translate(524, 680);
    ctx.scale(closeZoom, closeZoom);
    ctx.translate(-524, -680);

    // Stem connecting mirror to windshield top
    box(492, 160, 64, 260, INK, 16);
    // Outer bezel
    box(46, 400, 988, 600, INK, 92);
    strokeBox(46, 400, 988, 600, '#2a3a4c', 6, 92);

    // Clipped mirror glass
    ctx.save();
    ctx.beginPath();
    ctx.roundRect(72, 426, 936, 548, 72);
    ctx.clip();

    // Dark grey cabin gradient (strictly per spec: พื้นเทาเข้ม)
    const grd = ctx.createLinearGradient(0, 426, 0, 974);
    grd.addColorStop(0, cabinDark > 0.5 ? '#0f141c' : '#18212b');
    grd.addColorStop(1, cabinDark > 0.5 ? '#1f1c24' : '#4b3638');
    ctx.fillStyle = grd;
    ctx.fillRect(60, 410, 960, 580);

    // Passing dusk traffic bokeh outside rear glass (dimmed when cabin light drops in SH27)
    const bokehAlpha = Math.max(0.12, 1 - cabinDark * 0.85);
    ctx.save();
    ctx.globalAlpha = bokehAlpha;
    for (const [bx, by, br] of [[132 + bokehDrift, 724, 128], [790 - bokehDrift * 0.6, 624, 66], [912 + bokehDrift * 0.5, 660, 98], [246 - bokehDrift * 0.4, 576, 70]]) {
      glow(bx, by, br * 1.85, '#ef3711d8');
      glow(bx, by, br * 0.72, '#ffaf57cc');
    }
    ctx.restore();

    // Rear passenger silhouette via F3Scenes.silhouette() (G02 W08/T08 — flat in SH01/SH26, white eyes in SH27)
    ctx.save();
    ctx.shadowColor = eyesOn ? '#ff3b22' : '#ff5323';
    ctx.shadowOffsetX = 10;
    ctx.shadowBlur = eyesOn ? 22 : 14;
    drawP9({
      id: 'G02_mirror_sil',
      pair: G02,
      motion: poseMotion,
      hideBuiltinProps: true,
      fixedPhase,
      angle: headAngle,
      x: 540,
      y: 1620 - loomY,
      heightPx: 1460,
      silhouette: 'flat',
      silhouetteColor: '#101722',
      alpha: 0.99,
      customEyes: eyesOn,
      eyeColor: '#fffade',
      eyeSep: 5.8,
      eyeRx: 3.1,
      eyeRy: 1.65,
      eyeLift: 2.2,
      canvasSize: 2100,
    }, f, totalFrames, cam, null, null);
    ctx.restore();

    // Subtle glass specular streak
    drawPath('M120 426H310L180 974H72Z', 'rgba(255,255,255,0.045)');
    ctx.restore(); // end clip
    ctx.restore(); // end closeZoom
  }

  // Shared Phone Clip Frame (SH06, SH07, SH32, SH33)
  function drawPhoneClip(f, totalFrames, cam, opts = {}) {
    const thumbOff = opts.thumbOff ?? 0;
    const showG03 = Boolean(opts.showG03);
    const clipPhase = opts.clipPhase ?? 0.32;
    const barFrac = opts.barFrac ?? 0.52;
    const showPause = Boolean(opts.showPause);
    const ring1 = opts.ring1 ?? 0;
    const ring2 = opts.ring2 ?? 0;
    const widerClip = Boolean(opts.widerClip);

    // Blurred BTS background behind phone
    drawPlate(T25_FAR, 0);
    applyTint('rgba(0, 16, 31, 0.80)');

    // Phone chassis (Reels Safe Area)
    box(54, 178, 972, 1504, INK, 88);
    strokeBox(54, 178, 972, 1504, '#294054', 6, 88);

    // Video screen clip
    ctx.save();
    ctx.beginPath();
    ctx.roundRect(90, 304, widerClip ? 920 : 900, 1234, 30);
    ctx.clip();

    // EP001 Phrom Phong continuity plate inside video
    drawImageFit(EP001_F2450, -10, 140, 1120, 1992);
    applyTint('rgba(13, 35, 53, 0.42)');

    // Live P9 actors inside Auntie Jim's recorded BTS clip
    const walkMot = opts.freeze ? 'freeze' : 'f3.walkBrisk';
    const xShift = opts.xShift || 0;
    drawP9({
      id: 'G01_clip', pair: G01, motion: walkMot, face: 'worry', angle: 45,
      fixedPhase: clipPhase, wound: 'G01',
      x: 300 + xShift, y: 1520, heightPx: 980, shadow: false,
    }, f, totalFrames, cam, null, null);
    drawP9({
      id: 'G02_clip', pair: G02, motion: walkMot, face: 'fear', angle: 315,
      fixedPhase: clipPhase, wound: 'G02',
      x: 680 + xShift, y: 1500, heightPx: 1000, shadow: false,
    }, f, totalFrames, cam, null, null);
    if (showG03) {
      // G03 peeking on right edge with blue shirt & yellow-taped lanyard
      drawP9({
        id: 'G03_clip', pair: G03, motion: 'freeze', face: 'worry', angle: 315,
        fixedPhase: 0.30, wound: 'G03',
        badge: opts.badge, x: 920 + xShift * 0.5, y: 1470, heightPx: 1020, shadow: false,
      }, f, totalFrames, cam, null, null);
    }

    // Blurred foreground thumb occluding right edge (slides out in SH32/SH33!)
    drawThumb(thumbOff - 64);

    if (showPause) {
      disc(540, 920, 74, 'rgba(11, 28, 41, 0.72)');
      box(510, 882, 20, 76, WHITE, 5);
      box(550, 882, 20, 76, WHITE, 5);
    }

    ctx.restore(); // end screen clip

    // Phone HUD bar
    if (!opts.badge) text('17:50   /   พร้อมพงษ์', 270, 50, WHITE, 540, 820);
    box(138, 1588, 778, 10, '#577076', 5);
    box(138, 1588, Math.max(16, 778 * clamp(barFrac)), 10, MINT, 5);
    disc(138 + 778 * clamp(barFrac), 1593, 14, WHITE);

    if (ring1 > 0.01) {
      ctx.save(); ctx.globalAlpha = ring1;
      ring(312, 820, 124 * (1.25 - 0.25 * ring1), GOLD, 12);
      ctx.restore();
    }
    if (ring2 > 0.01) {
      ctx.save(); ctx.globalAlpha = ring2;
      ring(660, 812, 122 * (1.25 - 0.25 * ring2), GOLD, 12);
      ctx.restore();
    }
  }

  // SH16: Animated 90-degree Top-Down 3-Lane Cut-In (Rule 2 Vector Canvas, zero bumper overlap)
  function drawTopDownLaneCut(f, totalFrames) {
    const u = totalFrames > 1 ? f / (totalFrames - 1) : 0;
    const tCut = smooth(u);
    const flashRed = Math.floor(f / 4) % 2 === 0;
    const blinkOn = Math.floor(f / 6) % 2 === 0;

    ctx.save();
    ctx.scale(2, 2); // Cleanly author in 540x960 logical map coordinates -> crisp 1080x1920!
    // Subtle camera tracking drift upward along the jam
    ctx.translate(0, lerp(14, -18, tCut));

    box(0, -40, 540, 1040, '#172734');
    // Sidewalks & urban blocks
    box(0, -40, 54, 1040, '#243948');
    box(486, -40, 54, 1040, '#243948');
    // Left side soi exit opening
    box(0, 268, 66, 144, '#1c2f3e');
    // Asphalt lanes
    box(54, -40, 256, 1040, '#1c2f3e');
    box(332, -40, 154, 1040, '#1c2f3e');
    // Curbs & yellow median
    line(54, -40, 54, 268, '#6a8492', 4);
    line(54, 412, 54, 1000, '#6a8492', 4);
    line(0, 268, 54, 268, '#6a8492', 4);
    line(0, 412, 54, 412, '#6a8492', 4);
    line(486, -40, 486, 1000, '#6a8492', 4);
    box(310, -40, 22, 1040, '#3b5360');
    for (let y = -10; y < 980; y += 44) {
      disc(321, y, 8, '#2c6b4f');
      disc(321, y + 18, 7, '#3a805f');
    }
    line(306, -40, 306, 1000, '#e2b03a', 3);
    line(336, -40, 336, 1000, '#e2b03a', 3);
    // Dashed lane dividers
    ctx.save();
    ctx.setLineDash([22, 20]);
    line(138, -40, 138, 1000, '#7f98a6aa', 3);
    line(222, -40, 222, 1000, '#7f98a6aa', 3);
    line(409, -40, 409, 1000, '#7f98a6aa', 3);
    ctx.restore();
    // Tropical trees on sidewalks
    for (const y of [70, 175, 470, 610, 770, 890]) { disc(24, y, 22, '#215342'); disc(28, y - 5, 15, '#2e6d56'); }
    for (const y of [90, 260, 440, 640, 830]) { disc(516, y, 20, '#215342'); disc(512, y - 4, 13, '#2e6d56'); }
    box(6, 216, 44, 44, '#143347', 6);
    text('ซอย', 246, 16, WHITE, 28, 38);

    function topCar(x, y, ang, w, h, body, roof, kind = 'car', blink = false) {
      ctx.save();
      ctx.translate(x, y);
      ctx.rotate(ang);
      box(-w / 2 + 5, -h / 2 + 6, w, h, '#060d1488', 10);
      box(-w / 2, -h / 2, w, h, INK, 11);
      box(-w / 2 + 3, -h / 2 + 3, w - 6, h - 6, body, 9);
      const gw = w - 12;
      box(-gw / 2, -h / 2 + 15, gw, 15, '#1d3647', 4);
      box(-gw / 2, h / 2 - 26, gw, 12, '#182d3c', 4);
      box(-gw / 2 + 2, -h / 2 + 30, gw - 4, h - 56, roof, 5);
      if (kind === 'taxiGY') {
        box(-w / 2 + 3, -h / 2 + 3, w - 6, 22, '#0c7a49', 6);
        box(-w / 2 + 3, h / 2 - 23, w - 6, 20, '#0c7a49', 6);
        box(-11, -6, 22, 10, '#fff3cc', 3);
      } else if (kind === 'taxiPK') {
        box(-11, -6, 22, 10, '#fff3cc', 3);
      } else if (kind === 'amb') {
        box(-w / 2 + 3, -h / 2 + 3, w - 6, h - 6, '#f4efe2', 9);
        box(-w / 2 + 3, -h / 2 + 14, w - 6, 16, '#1f394a', 3);
        box(-w / 2 + 3, -h / 2 + 32, w - 6, 8, '#d63b2f', 2);
        box(-w / 2 + 3, h / 2 - 20, w - 6, 8, '#d63b2f', 2);
        box(-5, 4, 10, 28, '#d63b2f', 2);
        box(-14, 13, 28, 10, '#d63b2f', 2);
        box(-16, -14, 15, 8, flashRed ? '#ff3b30' : '#7f1d1d', 2);
        box(1, -14, 15, 8, flashRed ? '#1e3a5f' : '#38bdf8', 2);
        if (flashRed) glow(-10, -10, 56, '#ff3322ee');
        else glow(10, -10, 52, '#38bdf8dd');
      } else if (kind === 'bus') {
        box(-w / 2 + 4, -h / 2 + 18, w - 8, 12, '#1c3547', 3);
        box(-w / 2 + 8, -h / 2 + 40, w - 16, 32, '#d99732', 4);
        box(-w / 2 + 8, 8, w - 16, 28, '#d99732', 4);
      }
      for (const dx of [-w / 2 + 9, w / 2 - 9]) {
        disc(dx, -h / 2 + 4, 4, '#fff8d6');
        disc(dx, h / 2 - 4, 4.5, '#ff3b2f');
        glow(dx, h / 2 + 2, 16, '#ff2a1f88');
      }
      if (blink && blinkOn) {
        disc(-w / 2 + 5, -h / 2 + 8, 5, '#ffae2b');
        glow(-w / 2 + 5, -h / 2 + 8, 22, '#ffae2bdd');
      }
      ctx.restore();
    }

    // Southbound traffic slowly crawling downward
    const southCrawl = u * 18;
    for (const [x, y, b, r, k] of [
      [372, 110, '#d8dee3', '#bfc8cf', 'car'], [448, 145, '#35536b', '#294256', 'car'],
      [372, 255, '#f4d03f', '#f4d03f', 'taxiGY'], [448, 300, '#e85a93', '#d94580', 'taxiPK'],
      [372, 415, '#4c5c68', '#3d4b56', 'car'], [448, 470, '#eef2f5', '#dce3e8', 'car'],
      [372, 585, '#c85240', '#a84132', 'car'], [448, 635, '#2f4858', '#233845', 'car'],
      [372, 745, '#e85a93', '#d94580', 'taxiPK'], [448, 805, '#d98d30', '#c47922', 'bus'],
      [372, 895, '#5e7688', '#4a5f6f', 'car'],
    ]) topCar(x, y + southCrawl, Math.PI, k === 'bus' ? 56 : 46, k === 'bus' ? 126 : 92, b, r, k);

    // Northbound blocked traffic
    topCar(96, 120, 0, 56, 126, '#df8c2d', '#c87822', 'bus');
    topCar(180, 105, 0, 46, 92, '#51697a', '#3e5363', 'car');
    topCar(264, 135, 0, 46, 92, '#e85a93', '#d94580', 'taxiPK');
    topCar(264, 258, 0, 46, 92, '#dce2e6', '#c5cdd4', 'car');

    // Trapped ambulance inching forward slightly then halted by cutting cars
    topCar(180, lerp(592, 574, smooth(seg(f, 0, 35))), 0, 54, 116, '#f4efe2', '#f4efe2', 'amb');
    topCar(96, 735, 0, 46, 92, '#445a6b', '#354756', 'car');
    topCar(180, 750, 0, 46, 92, '#f4d03f', '#f4d03f', 'taxiGY');
    topCar(264, 715, 0, 46, 92, '#c74d3b', '#a63c2d', 'car');
    topCar(96, 875, 0, 46, 92, '#dce2e6', '#c5cdd4', 'car');
    topCar(180, 890, 0, 46, 92, '#e85a93', '#d94580', 'taxiPK');
    topCar(264, 865, 0, 46, 92, '#365166', '#294052', 'car');

    // Animated dashed golden curves for the 3-lane cut-in
    const paths = [
      [96, 525, 86, 415, 36, 345],
      [182, 462, 146, 376, 44, 326],
      [264, 505, 200, 382, 68, 310],
    ];
    ctx.save();
    ctx.strokeStyle = GOLD;
    ctx.lineWidth = 4.5;
    ctx.setLineDash([12, 10]);
    ctx.lineDashOffset = -f * 2.2;
    for (const [sx, sy, cx, cy, ex, ey] of paths) {
      ctx.beginPath(); ctx.moveTo(sx, sy); ctx.quadraticCurveTo(cx, cy, ex, ey); ctx.stroke();
    }
    ctx.restore();

    // Evaluate quadratic Bezier point & tangent for each of the 3 cutting cars
    function qBez(p, t) {
      const [sx, sy, cx, cy, ex, ey] = p;
      const mt = 1 - t;
      const x = mt * mt * sx + 2 * mt * t * cx + t * t * ex;
      const y = mt * mt * sy + 2 * mt * t * cy + t * t * ey;
      const dx = 2 * mt * (cx - sx) + 2 * t * (ex - cx);
      const dy = 2 * mt * (cy - sy) + 2 * t * (ey - cy);
      return [x, y, Math.atan2(dy, dx) + Math.PI / 2];
    }
    const c1 = qBez(paths[0], lerp(0.55, 0.96, tCut));
    const c2 = qBez(paths[1], lerp(0.28, 0.68, tCut));
    const c3 = qBez(paths[2], lerp(0.14, 0.48, tCut));
    topCar(c1[0], c1[1], c1[2], 46, 92, '#f4d03f', '#f4d03f', 'taxiGY', true);
    topCar(c2[0], c2[1], c2[2], 46, 92, '#3e7ca6', '#2e6285', 'car', true);
    topCar(c3[0], c3[1], c3[2], 46, 92, '#e85a93', '#d94580', 'taxiPK', true);

    ctx.restore();
    labelPill('มุมบน  •  3 เลนปาดเข้าซอย', 200, GOLD);
  }

  // SH17: 2.5D Perspective Ambulance occluded in Option B gridlock (Rule 6)
  function drawAmbulance25D(f, totalFrames) {
    const u = totalFrames > 1 ? f / (totalFrames - 1) : 0;
    const z = sLerp(2.24, 2.52, u);
    const flashRed = Math.floor(f / 3) % 2 === 0;

    ctx.save();
    ctx.scale(2, 2); // Map logical 540x960 plate geometry to crisp 1080x1920
    ctx.translate(251, 449);
    ctx.scale(z, z);
    ctx.translate(-370, -Math.min(759, 960 - (960 - 449) / z));

    // Base Option B plate (drawn at 540x960 logical fit)
    drawImageFit(OPEN_B, -130, 0, 800, 960);

    const [vx, vy] = C.projectToVP(384, 816, 276, 474, 0.29);
    const tint = h => C.sceneTintColor(h, '#593e58', 0.22);
    C.drawContactShadow(ctx, 372, 810, 53, 14);
    drawPath('M364 708L400 738 419 777 428 811 368 811Z', '#45334a', 1.7);
    drawPath('M377 726L396 738 412 781 396 775Z', '#526377', 1.4);
    box(402, 758, 23, 12, INK, 5);
    box(405, 759, 15, 7, '#789099', 2);

    ctx.save();
    ctx.translate(vx, vy);
    ctx.transform(1, 0, 0.19, 1, 0, 0);
    drawPath('M-34 -9 Q-30 -15 28 -12 L43 16 49 88 44 105 -48 105 -45 37Z', tint('#b3c9cc'), 2);
    drawPath('M-33 -8L26 -10 35 24 -37 24Z', tint('#fff5de'), 1.6);
    drawPath('M-38 26L36 25 45 70 -46 72Z', tint('#fff5de'), 2);
    drawPath('M-34 36L32 35 39 63 -40 65Z', '#203745', 2);
    drawPath('M-30 38H17L-14 62H-37Z', '#587081');
    drawPath('M-46 71H45L46 99H-47Z', tint('#f3e8da'), 2);
    box(-46, 86, 92, 10, '#a33229');
    box(-26, 83, 52, 15, INK, 4);
    for (const bx of [-43, 28]) box(bx, 79, 15, 9, WHITE, 2);
    box(-29, 17, 58, 11, INK, 3);
    box(-27, 19, 26, 7, flashRed ? '#ff4734' : '#7f1d1d', 2);
    box(1, 19, 26, 7, flashRed ? '#1e3a5f' : '#3caed8', 2);
    if (flashRed) glow(-14, 22, 44, '#ff3322ee');
    else glow(15, 22, 38, '#71d9ffdd');
    ctx.restore();

    // Foreground cyan car occludes lower ambulance bumper (Rule 6 Occlusion)
    ctx.save();
    ctx.clip(new Path2D('M337 844L350 803Q354 790 368 791L424 791Q442 793 463 868L460 925H338Z'));
    drawImageFit(OPEN_B, -130, 0, 800, 960);
    ctx.restore();

    // Pulsing crimson reflection onto neighboring car roof
    glow(341, 685, flashRed ? 52 : 28, flashRed ? '#fa381eb5' : '#38bdf860');
    ctx.restore();
  }

  // Wound ECU (G02 right bandaged hand close-up entering from RIGHT sidewalk side — Rule 6: real P9 rig, realistic scale)
  function drawWoundHandECU(x, y, tilt = 0.16, scaleMult = 1.0) {
    const fr = F3Scenes.sample('freeze', 0.32, G02, { face: 'fear' });
    const { p } = F3Scenes.project(fr, 135).list[0];
    const right = p.arms.find(a => a.s === -1) || p.arms[0];
    const reach = 52 * p.limbWidth;
    // Arm enters from RIGHT off-screen toward hand at (0, 0) pointing LEFT onto the taxi glass
    const arm = { ...right, sh: [2.2 * reach, 0], elbow: [1.1 * reach, 0], hand: [0, 0] };
    const scale = (9.6 * scaleMult) / p.limbWidth;
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(tilt);
    ctx.scale(scale, scale);
    P9.drawPart(ctx, {}, {
      ...p,
      paint: (g, parts) => parts.arm(arm),
      palm: (g, sign, skin) => F3Hands.draw(g, 'fist', {
        side: 'right', view: 135, angle: -Math.PI / 2, width: 5.6 * p.limbWidth, skin,
      }),
    }, 'motion');
    ctx.restore();
    // Bandage wrapped neatly on the BACK OF THE RIGHT HAND (not oversized on sleeve)
    const bx = x - 6 * scaleMult * Math.cos(tilt);
    const by = y - 6 * scaleMult * Math.sin(tilt);
    drawBandageWrap(bx, by, tilt, 58 * scaleMult, 52 * scaleMult);
  }

  // Per-shot asset preloading manifest
  const SHOT_ASSETS = {
    R03_SC01_SH01: [SKY_BOKEH, T32_FAR],
    R03_SC01_SH02: [OPEN_B, BRAKE_SVG],
    R03_SC01_SH03: [OPEN_B, BRAKE_SVG],
    R03_SC01_SH04: [EP001_F2450, T25_FAR],
    R03_SC01_SH05: [T25_FAR],
    R03_SC01_SH06: [T25_FAR, EP001_F2450],
    R03_SC02_SH07: [T25_FAR, EP001_F2450],
    R03_SC02_SH08: [SKY_DUSK, T30_FAR, TAXI_CLEAN, PROP_BUS_SIGN],
    R03_SC02_SH09: [SKY_DUSK, T30_FAR, TAXI_CLEAN],
    R03_SC02_SH10: [SKY_DUSK, T30_FAR, TAXI_CLEAN],
    R03_SC02_SH11: [EP001_F1601, SKY_DUSK, T30_FAR, TAXI_CLEAN],
    R03_SC02_SH12: [SKY_DUSK, T30_FAR, TAXI_CLEAN],
    R03_SC03_SH13: [SKY_SUBURB, T28_FAR, PROP_CABINET, PROP_CHAIR_WOOD, PROP_TABLE_TEAK],
    R03_SC03_SH14: [SKY_SUBURB, T28_FAR],
    R03_SC03_SH15: [SKY_DUSK, T30_FAR, TAXI_CLEAN],
    R03_SC03_SH16: [],
    R03_SC03_SH17: [OPEN_B],
    R03_SC03_SH18: [SKY_BOKEH, T31_FAR, T31_NEAR],
    R03_SC04_SH19: [SKY_DUSK, T44_FAR],
    R03_SC04_SH20: [T37_FAR],
    R03_SC04_SH21: [T37_FAR],
    R03_SC04_SH22: [T37_FAR],
    R03_SC04_SH23: [T37_FAR, PROP_CHAIR_HOSP],
    R03_SC04_SH24: [T37_FAR, PROP_BIN],
    R03_SC05_SH25: [SKY_BOKEH, T32_FAR, T32_NEAR],
    R03_SC05_SH26: [SKY_BOKEH, T32_FAR, T31_FAR, T31_NEAR, RIM_SVG],
    R03_SC05_SH27: [SKY_BOKEH, T32_FAR, T31_FAR, RIM_SVG],
    R03_SC05_SH28: [SKY_BOKEH, SKY_DUSK, T32_FAR, T32_NEAR, T34_FAR, T34_NEAR, TAXI_CLEAN],
    R03_SC05_SH29: [SKY_DUSK, T34_FAR, T34_NEAR, TAXI_CLEAN],
    R03_SC05_SH30: [SKY_DUSK, T34_FAR, T34_NEAR, TAXI_CLEAN],
    R03_SC05_SH31: [T37_FAR, PROP_CURTAIN, PROP_CHAIR_HOSP],
    R03_SC05_SH32: [T25_FAR, EP001_F2450],
    R03_SC06_SH33: [T25_FAR, EP001_F2450],
    R03_SC06_SH34: [T37_FAR, T47_FAR],
    R03_SC06_SH35: [T47_FAR, PROP_PALLET, PROP_CART, PROP_CONE],
    R03_SC06_SH36: [T47_FAR, SCANNER_SVG],
    R03_SC06_SH37: [T47_FAR, PROP_PALLET, PROP_CART, PROP_CONE],
    R03_SC06_SH38: [T47_FAR],
    R03_SC06_SH39: [],
  };

  function renderShot(shotId, f, totalFrames) {
    const u = totalFrames > 1 ? f / (totalFrames - 1) : 0;
    const contacts = [];
    const qa = { heads: [], poses: [] };
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = '#06090f';
    ctx.fillRect(0, 0, W, H);

    switch (shotId) {
      case 'R03_SC01_SH01': {
        // Hook 0-3s: Rearview mirror dark grey + G02 flat silhouette (NO white eyes yet!)
        const z = sLerp(1.0, 1.07, u);
        const bob = C.cameraBob(f / 24, { mode: '3ps', ampX: 3, ampY: 3, ampRoll: 0.25, stepsPerSec: 0.9 });
        const cam = beginCamera(z, 540 + bob.dx, 680 + bob.dy, bob.roll);
        drawMirrorECU(f, totalFrames, cam, {
          eyesOn: false,
          closeZoom: 1.0,
          headAngle: sLerp(16, 4, u),
          loomY: sLerp(-18, 22, u),
          fixedPhase: 0.34,
        });
        drawRainStreaks(f, 0.22);
        ctx.restore();
        // Hook question card safely above subtitle zone
        const cardA = smooth(seg(f, 6, 18));
        ctx.save(); ctx.globalAlpha = cardA;
        box(96, 1188, 788, 134, 'rgba(11, 28, 41, 0.92)', 24);
        strokeBox(96, 1188, 788, 134, 'rgba(255, 203, 86, 0.55)', 3, 24);
        text('ใครนั่งอยู่ข้างหลัง?', 1274, 62, GOLD, 490, 740);
        ctx.restore();
        drawVignette(0.38);
        break;
      }

      case 'R03_SC01_SH02': {
        // Opening 3-6s: Option B dusk gridlock + pulsing brake glow + Signature "ถ้าเกิดว่า…"
        const z = sLerp(1.10, 1.01, u);
        const cam = beginCamera(z, 540, 960);
        drawPlate(OPEN_B, sLerp(-20, 16, u));
        drawProp(BRAKE_SVG, 540, 960, 1080, 1920, { anchorX: 0.5, anchorY: 0.5, alpha: 0.65 + 0.25 * Math.sin(f * 0.22) });
        ctx.restore();
        // Subtle top gradient for crisp typographic legibility (no heavy card!)
        const tg = ctx.createLinearGradient(0, 0, 0, 720);
        tg.addColorStop(0, 'rgba(6, 12, 22, 0.78)');
        tg.addColorStop(0.7, 'rgba(6, 12, 22, 0.32)');
        tg.addColorStop(1, 'rgba(6, 12, 22, 0)');
        ctx.fillStyle = tg; ctx.fillRect(0, 0, W, 720);

        // Local frames 0–18 opening, 19–25 breath, 26–71 premise (04 VO cue).
        drawVignette(0.32);
        if (f < 19) {
          ctx.save();
          ctx.translate(520, 492 + 24 * (1 - smooth(seg(f, 0, 5))));
          ctx.font = '900 174px "Noto Sans Thai", sans-serif';
          ctx.textBaseline = 'alphabetic';
          const start = -ctx.measureText('ถ้าเกิดว่า…').width / 2;
          ctx.shadowColor = '#071426';
          ctx.shadowBlur = 18;
          ctx.shadowOffsetY = 8;
          ctx.fillStyle = '#fff';
          ctx.lineWidth = 4;
          ctx.lineJoin = 'round';
          ctx.strokeStyle = ctx.fillStyle;
          ctx.strokeText('ถ้าเกิด', start, 0);
          ctx.fillText('ถ้าเกิด', start, 0);
          ctx.fillStyle = '#ffbc39';
          const accentX = start + ctx.measureText('ถ้าเกิด').width;
          ctx.strokeStyle = ctx.fillStyle;
          ctx.strokeText('ว่า…', accentX, 0);
          ctx.fillText('ว่า…', accentX, 0);
          ctx.restore();
        } else if (f >= 26) {
          const reveal = smooth(seg(f, 25, 30));
          ctx.save();
          ctx.globalAlpha = reveal;
          textShadow('ซอมบี้ระบาด', 390 + 24 * (1 - reveal), 142, '#fff', 516, 908);
          textShadow('ในประเทศไทย', 552, 116, '#ffbc39', 516, 910);
          ctx.restore();
        }
        break;
      }

      case 'R03_SC01_SH03': {
        // Opening 6-10s: Option B slow push-in + Episode Title & Timestamp 17:55 (Reels Safe Area)
        const z = sLerp(1.01, 1.18, u);
        const cam = beginCamera(z, 540, 1020);
        drawPlate(OPEN_B, sLerp(16, -24, u));
        drawProp(BRAKE_SVG, 540, 960, 1080, 1920, { anchorX: 0.5, anchorY: 0.5, alpha: 0.72 + 0.22 * Math.sin(f * 0.18) });
        ctx.restore();

        const tg = ctx.createLinearGradient(0, 0, 0, 840);
        tg.addColorStop(0, 'rgba(6, 12, 22, 0.84)');
        tg.addColorStop(0.68, 'rgba(6, 12, 22, 0.42)');
        tg.addColorStop(1, 'rgba(6, 12, 22, 0)');
        ctx.fillStyle = tg; ctx.fillRect(0, 0, W, 840);

        const aTitle = smooth(seg(f, 4, 18));
        const aTime = smooth(seg(f, 22, 38));
        ctx.save(); ctx.globalAlpha = aTitle;
        textShadow('EP.02  •  เรื่องสมมติ', 280, 48, MINT, 480, 820);
        textShadow('แชร์ก่อน วิ่งทีหลัง', 402 + lerp(18, 0, aTitle), 94, GOLD, 480, 860);
        ctx.restore();
        ctx.save(); ctx.globalAlpha = aTime;
        line(220, 444, 740, 444, 'rgba(255, 203, 86, 0.55)', 4);
        textShadow('ก่อนหน้านั้น  •  17:55 น.', 516, 48, WHITE, 480, 820);
        ctx.restore();
        drawVignette(0.30);
        break;
      }

      case 'R03_SC01_SH04': {
        // 5 minutes earlier: Phrom Phong BTS doors slide open -> EP001 crowd continuity (100% cropped above old EP001 sub!)
        const z = sLerp(1.38, 1.48, u);
        const cam = beginCamera(z, 540, 695);
        drawImageFit(EP001_F2450, 0, 0, W, H);
        // Subtle platform floor gradient masking bottom edge cleanly (zero old EP001 captions!)
        const bgGrad = ctx.createLinearGradient(0, 1320, 0, 1460);
        bgGrad.addColorStop(0, 'rgba(11, 24, 38, 0)');
        bgGrad.addColorStop(0.65, 'rgba(11, 24, 38, 0.88)');
        bgGrad.addColorStop(1, 'rgba(8, 16, 28, 1)');
        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 1320, W, H - 1320);
        // Animated BTS glass train doors sliding apart (f0..28)
        const doorOpen = smooth(seg(f, 2, 28));
        const doorShift = doorOpen * 580;
        if (doorOpen < 0.99) {
          ctx.save();
          box(-doorShift, 0, 540, H, 'rgba(18, 34, 48, 0.82)');
          box(490 - doorShift, 0, 50, H, '#0f1c29');
          box(60 - doorShift, 220, 390, 820, 'rgba(148, 197, 225, 0.24)', 22);
          box(540 + doorShift, 0, 540, H, 'rgba(18, 34, 48, 0.82)');
          box(540 + doorShift, 0, 50, H, '#0f1c29');
          box(630 + doorShift, 220, 390, 820, 'rgba(148, 197, 225, 0.24)', 22);
          ctx.restore();
        }
        ctx.restore();
        labelPill('พร้อมพงษ์  •  17:50 น.', 215, GOLD);
        drawVignette(0.28);
        break;
      }

      case 'R03_SC01_SH05': {
        // 3 bitten survivors (G01 orange left forearm, G02 grey right hand, G03 blue right upper arm + yellow tape)
        const strips = [
          { num: '01', pair: G01, wound: 'G01', angle: 45, face: 'worry', fIn: 0, label: 'แขนซ้าย' },
          { num: '02', pair: G02, wound: 'G02', angle: 315, face: 'fear', fIn: 20, label: 'หลังมือขวา' },
          { num: '03', pair: G03, wound: 'G03', angle: 135, face: 'worry', fIn: 42, label: 'ต้นแขนขวา' }, // angle 135 hides G03 face!
        ];
        const cam = { zoom: 1, fx: W / 2, fy: H / 2 };
        for (let i = 0; i < 3; i++) {
          const st = strips[i];
          const reveal = smooth(seg(f, st.fIn, st.fIn + 10));
          const sy = 96 + i * 472;
          const sh = 446;
          ctx.save();
          ctx.beginPath(); ctx.rect(0, sy, W, sh); ctx.clip();
          drawPlate(T25_FAR, (i - 1) * 40);
          applyTint('rgba(10, 30, 41, 0.74)');

          if (reveal > 0.01) {
            const slideX = lerp(-120, 0, reveal);
            ctx.save();
            ctx.globalAlpha = reveal;
            // Full upper-body actor
            drawP9({
              id: `SH05_${st.num}`, pair: st.pair, motion: 'freeze', face: st.face,
              angle: st.angle, fixedPhase: 0.30 + u * 0.08, wound: st.wound,
              x: 420 + slideX, y: sy + 990, heightPx: 980, shadow: false,
            }, f, totalFrames, cam, null, null);

            // Number badge
            box(52, sy + 34, 136, 114, 'rgba(11, 28, 41, 0.90)', 18);
            text(st.num, sy + 114, 78, GOLD, 120, 120);

            // Zoomed wound inset box on right (inside Reels Safe Area x <= 880)
            const ix = 636, iy = sy + 64, iw = 240, ih = 318;
            ctx.save();
            box(ix - 6, iy - 6, iw + 12, ih + 12, GOLD, 24);
            ctx.beginPath(); ctx.roundRect(ix, iy, iw, ih, 18); ctx.clip();
            box(ix, iy, iw, ih, '#122636');
            // Render zoomed actor centered on wound zone
            const focusOff = i === 0 ? [-110, 460] : i === 1 ? [130, 400] : [20, 560];
            drawP9({
              id: `SH05_zoom_${st.num}`, pair: st.pair, motion: 'freeze', face: st.face,
              angle: st.angle, fixedPhase: 0.30, wound: st.wound,
              x: ix + iw / 2 + focusOff[0], y: iy + ih / 2 + focusOff[1], heightPx: 1900, shadow: false,
            }, f, totalFrames, cam, null, null);
            ctx.restore();
            box(ix, iy + ih - 50, iw, 50, 'rgba(11, 28, 41, 0.88)', 10);
            text(st.label, iy + ih - 14, 30, WHITE, ix + iw / 2, iw - 16);
            ctx.restore();
          }
          ctx.restore();
          line(0, sy + sh, W, sy + sh, INK, 8);
        }
        break;
      }

      case 'R03_SC01_SH06': {
        // Auntie Jim's phone clip plays -> FREEZE on F0 at f34 (thumb hides right edge G03)
        const freeze = f >= 34;
        const tPlay = seg(f, 0, 34);
        const cam = beginCamera(sLerp(1.0, 1.04, u), 540, 920);
        drawPhoneClip(f, totalFrames, cam, {
          thumbOff: 0,
          showG03: false,
          freeze,
          clipPhase: freeze ? 0.36 : lerp(0.05, 0.36, tPlay),
          xShift: freeze ? 0 : lerp(-48, 0, tPlay),
          barFrac: lerp(0.34, 0.52, tPlay),
          showPause: freeze && f < 56,
        });
        ctx.restore();
        break;
      }

      case 'R03_SC02_SH07': {
        // Same frozen F0 frame -> golden rings pop onto G01 (f14) & G02 (f36)
        const cam = beginCamera(sLerp(1.04, 1.09, u), 500, 860);
        drawPhoneClip(f, totalFrames, cam, {
          thumbOff: 0,
          showG03: false,
          freeze: true,
          clipPhase: 0.36,
          barFrac: 0.52,
          ring1: smooth(seg(f, 12, 24)),
          ring2: smooth(seg(f, 34, 46)),
        });
        ctx.restore();
        break;
      }

      case 'R03_SC02_SH08': {
        // T30 Street: 01A hails right sidewalk (L01 f2..28) -> 24A says "ส่งรถครับ" (L02 f33..58) & window shuts!
        const isDriver = f >= 33;
        const z = isDriver ? sLerp(1.04, 1.14, seg(f, 33, totalFrames - 1)) : sLerp(1.0, 1.04, seg(f, 0, 33));
        const cam = beginCamera(z, isDriver ? 470 : 540, isDriver ? 1320 : 1380);
        drawPlate(SKY_DUSK, 0);
        drawPlate(T30_FAR, 0);
        // Bus stop sign placed deeper along sidewalk edge (x=965, y=1565) so it NEVER overlaps 01A!
        const signH = C.propScaleAtY(1565, 1100, 195, { camRatio: 0.85 });
        C.drawContactShadow(ctx, 965, 1565, 42, 8, { alpha: 0.30 });
        drawProp(PROP_BUS_SIGN, 965, 1565, null, signH);

        // Full real-scale taxi on LEFT road lane (calibrated R02: y=1605, drawH=660)
        const taxiX = 195 + (f < 14 ? sLerp(-90, 0, seg(f, 0, 14)) : (f > 58 ? sLerp(0, 65, seg(f, 58, totalFrames - 1)) : 0));
        const roadY = 1605, taxiH = 660, scT = taxiH / 535;
        C.drawContactShadow(ctx, taxiX + 20, roadY - 18, 430, 38, { alpha: 0.50 });
        drawProp(TAXI_CLEAN, taxiX, roadY, null, taxiH, { anchorX: 0.5, anchorY: 1.0 });
        // Hanging jasmine garland inside front windshield
        drawCharm(taxiX + 260 * scT, roadY - 405 * scT, 0.72, Math.sin(f * 0.14) * 0.08);

        // 24/24A seated inside front side window + power window shutting at f46..58
        const winClose = smooth(seg(f, 46, 58));
        ctx.save();
        ctx.beginPath();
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
          id: '24A_SH08', pair: '24/24A', motion: 'drive', face: 'worry', angle: 45,
          hideBuiltinProps: true, fixedPhase: 0.5,
          x: taxiX + 200 * scT, y: roadY - 172 * scT, heightPx: Math.round(295 * scT), shadow: false,
        }, f, totalFrames, cam, null, qa);
        if (winClose > 0) {
          ctx.fillStyle = `rgba(15, 23, 42, ${0.86 * winClose})`;
          const wh = 98 * scT * winClose;
          ctx.fillRect(taxiX + 160 * scT, roadY - 354 * scT - wh, 92 * scT, wh);
          line(taxiX + 160 * scT, roadY - 354 * scT - wh, taxiX + 252 * scT, roadY - 354 * scT - wh, 'rgba(186,230,253,0.75)', 4);
        }
        ctx.restore();

        // 01/01A (Fasai) standing cleanly on RIGHT sidewalk using scaleAtY (horizon=1100, camRatio=0.85 -> 665px)
        const h01 = C.scaleAtY(1665, 1100, { camRatio: 0.85, poseCrouch: 1.0 });
        drawP9({
          id: '01A_SH08', pair: '01/01A',
          motion: f < 44 ? 'wave' : 'shrug',
          face: f < 44 ? 'worry' : 'shock',
          angle: 315,
          x: 775, y: 1665, heightPx: h01,
          f0: f < 44 ? 0 : 44, f1: f < 44 ? 44 : totalFrames,
        }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        applyTint('rgba(20, 30, 50, 0.14)');
        break;
      }

      case 'R03_SC02_SH09': {
        // Close on taxi cabin/garland + 17:55 / ส่งรถ 18:00 + blinking turn signal
        const z = sLerp(1.55, 1.72, u);
        const cam = beginCamera(z, 340, 1260);
        drawPlate(SKY_DUSK, 0);
        drawPlate(T30_FAR, 0);
        const taxiX = 195, roadY = 1605, taxiH = 660, scT = taxiH / 535;
        C.drawContactShadow(ctx, taxiX + 20, roadY - 18, 430, 38, { alpha: 0.50 });
        drawProp(TAXI_CLEAN, taxiX, roadY, null, taxiH, { anchorX: 0.5, anchorY: 1.0 });
        drawCharm(taxiX + 215 * scT, roadY - 400 * scT, 1.15, Math.sin(f * 0.16) * 0.10);
        if (Math.floor(f / 8) % 2 === 0) {
          glow(taxiX + 350 * scT, roadY - 210 * scT, 72, '#ffae2bdd');
        }
        ctx.restore();
        labelPill('17:55   •   ส่งรถ 18:00', 1320, GOLD);
        drawVignette(0.32);
        break;
      }

      case 'R03_SC02_SH10': {
        // Ride-hailing surge 690 THB Callout Card + closer zoom onto taxi side window as G02's right bandaged hand knocks from RIGHT!
        const push = smooth(seg(f, 36, 55));
        beginCamera(sLerp(1.0, 1.06, u) + push * 1.18, lerp(480, 445, push), lerp(1180, 1135, push));
        drawPlate(SKY_DUSK, 0);
        drawPlate(T30_FAR, 0);
        const taxiX = 210, roadY = 1615, taxiH = 660;
        C.drawContactShadow(ctx, taxiX + 20, roadY - 18, 430, 38, { alpha: 0.48 });
        drawProp(TAXI_CLEAN, taxiX, roadY, null, taxiH, { anchorX: 0.5, anchorY: 1.0 });
        ctx.restore();

        // Framed RIDE-TH surge price Callout Card (Rule 6: distinct graphic card inside Reels Safe Area)
        const priceStep = f < 18 ? '145 ฿' : (f < 34 ? '420 ฿' : '690 ฿');
        const priceColor = f < 34 ? WHITE : GOLD;
        const card = C.drawCalloutCard(ctx, {
          x: 112, y: 240, w: 740, h: 360,
          badgeText: 'RIDE-TH  •  ราคาเร่งด่วน',
          bg: '#102030', ink: INK, accent: GOLD,
        });
        text('ลาดพร้าว  •  รถว่าง 1 คัน', card.y + 115, 38, MINT, card.x + card.w / 2, 680);
        text(priceStep, card.y + 265, 134, priceColor, card.x + card.w / 2, 680);

        // Focus shifts to passenger side window: G02's bandaged right hand enters from RIGHT (sidewalk) & knocks twice (f56 & f72)
        const handIn = smooth(seg(f, 42, 54));
        if (handIn > 0.01) {
          const knock1 = Math.exp(-Math.pow((f - 56) / 3.2, 2));
          const knock2 = Math.exp(-Math.pow((f - 72) / 3.2, 2));
          const kx = (knock1 + knock2) * 24;
          const hx = lerp(W + 220, 665, handIn) - kx;
          const hy = 995;
          drawWoundHandECU(hx, hy, 0.14, 1.0);
          for (const kf of [56, 72]) {
            if (f >= kf && f < kf + 14) {
              const kr = seg(f, kf, kf + 14);
              ctx.save(); ctx.globalAlpha = 1 - kr;
              ring(585, hy - 10, 24 + kr * 115, WHITE, 8);
              ctx.restore();
            }
          }
        }
        drawVignette(0.30);
        break;
      }

      case 'R03_SC02_SH11': {
        // Split-screen comparison: Top = EP001 flashback (f1601 framed onto G02's bitten right arm/hand, above old sub) | Bottom = bandaged right hand knocking from RIGHT on taxi window
        ctx.save();
        ctx.beginPath(); ctx.rect(0, 0, W, 930); ctx.clip();
        const zTop = sLerp(1.36, 1.48, u);
        ctx.save();
        ctx.translate(W / 2, 465); ctx.scale(zTop, zTop); ctx.translate(-510, -875);
        drawImageFit(EP001_F1601, 0, 0, W, H);
        ctx.restore();
        labelPill('17:50  •  บนขบวนรถไฟฟ้า', 100, GOLD);
        ctx.restore();

        box(0, 930, W, 20, INK);
        line(0, 940, W, 940, GOLD, 4);

        ctx.save();
        ctx.beginPath(); ctx.rect(0, 950, W, 970); ctx.clip();
        const zBot = sLerp(2.22, 2.38, u);
        beginCamera(zBot, 445, 995);
        drawPlate(SKY_DUSK, 0);
        drawPlate(T30_FAR, 0);
        drawProp(TAXI_CLEAN, 210, 1615, null, 660, { anchorX: 0.5, anchorY: 1.0 });
        ctx.restore();
        const knock = Math.exp(-Math.pow((f - 46) / 3.2, 2));
        const hx = 704 - knock * 56;
        const hy = 1235;
        drawWoundHandECU(hx, hy, 0.20 - knock * 0.04, 1.08);
        if (f >= 46 && f < 60) {
          const ua = 1 - seg(f, 46, 60);
          ctx.save(); ctx.globalAlpha = ua * 0.8;
          ring(hx - 105, hy - 17, 30 + (1 - ua) * 130, MINT, 10);
          ctx.restore();
        }
        ctx.restore();
        break;
      }

      case 'R03_SC02_SH12': {
        // G02 (W08/T08) runs smoothly from right toward waiting taxi on T30 (NO awkward drawn open door!)
        const z = sLerp(1.22, 1.32, u);
        const cam = beginCamera(z, sLerp(580, 420, u), 1320);
        drawPlate(SKY_DUSK, 0);
        drawPlate(T30_FAR, 0);
        const taxiShift = f > 72 ? sLerp(0, -110, seg(f, 72, totalFrames - 1)) : 0;
        const taxiX = 195 + taxiShift, roadY = 1605, taxiH = 660, scT = taxiH / 535;
        C.drawContactShadow(ctx, taxiX + 20, roadY - 18, 430, 38, { alpha: 0.50 });
        drawProp(TAXI_CLEAN, taxiX, roadY, null, taxiH, { anchorX: 0.5, anchorY: 1.0 });
        drawCharm(taxiX + 255 * scT, roadY - 402 * scT, 0.78, Math.sin(f * 0.18) * 0.08);

        if (f < 68) {
          const tRun = seg(f, 0, 66);
          const gx = lerp(1040, 402, tRun);
          const gy = lerp(1645, 1578, tRun);
          const gH = C.scaleAtY(gy, 1020, { camRatio: 0.82, poseCrouch: 1.18 });
          const alphaEnter = f > 58 ? 1 - seg(f, 58, 68) : 1;
          ctx.save();
          ctx.globalAlpha = alphaEnter;
          drawP9({
            id: 'G02_run_SH12', pair: G02, motion: 'flee', face: 'fear', angle: 270,
            wound: 'G02', x: gx, y: gy, heightPx: gH, f0: 0, f1: 68, cycles: 1.12,
          }, f, totalFrames, cam, contacts, qa);
          ctx.restore();
        }
        if (f >= 68 && f < 84) {
          glow(taxiX + 380 * scT, roadY - 190 * scT, 110, '#ff3b2f99');
        }
        ctx.restore();
        labelPill('18:01   •   สุขุมวิท', 215, GOLD);
        drawVignette(0.28);
        break;
      }

      case 'R03_SC03_SH13': {
        // Auntie Jim (10/10A) on T28 — stays SEATED on wooden chair throughout (calibrated R02 scale: heightPx=1040!)
        const isTap = f >= 70;
        const z = isTap ? sLerp(1.03, 1.13, seg(f, 70, totalFrames - 1)) : sLerp(1.0, 1.03, seg(f, 0, 70));
        const cam = beginCamera(z, 510, isTap ? 1200 : 1250);
        drawPlate(SKY_SUBURB, 0);
        drawPlate(T28_FAR, 0);
        C.drawContactShadow(ctx, 185, 1522, 165, 22, { alpha: 0.30 });
        drawProp(PROP_CABINET, 185, 1528, 375, null);
        C.drawContactShadow(ctx, 515, 1690, 165, 24, { alpha: 0.34 });
        drawProp(PROP_CHAIR_WOOD, 515, 1696, 390, null);
        // Keep Auntie Jim seated ('sit' with hideBuiltinProps: true so she sits firmly on the real wooden chair!)
        drawP9({
          id: '10A_SH13', pair: '10/10A',
          motion: 'sit',
          hideBuiltinProps: true,
          face: isTap ? 'happy' : 'smirk',
          angle: 45,
          addons: ['phone'],
          fixedPhase: 0.88 + Math.sin(f * 0.16) * 0.015,
          x: 509, y: 1710, heightPx: 1150, shadow: false,
        }, f, totalFrames, cam, null, qa);
        C.drawContactShadow(ctx, 560, 1805, 240, 26, { alpha: 0.36 });
        drawProp(PROP_TABLE_TEAK, 560, 1812, 560, null);
        if (f >= 72 && f < 102) {
          const pa = Math.sin(seg(f, 72, 102) * Math.PI);
          glow(550, 1230, 140, `rgba(116, 227, 197, ${(0.55 * pa).toFixed(2)})`);
        }
        ctx.restore();
        labelPill('18:10   •   บ้านป้าจิ๋ม', 215, GOLD);
        drawVignette(0.28);
        break;
      }

      case 'R03_SC03_SH14': {
        // Village chat UI: "ก่อน" underlined red -> forwarded bubble drops "ก่อน" -> "ปิดทางด่วนแล้ว!"
        drawPlate(SKY_SUBURB, 0);
        drawPlate(T28_FAR, 0);
        applyTint('rgba(11, 28, 41, 0.86)');
        labelPill('18:10   •   กลุ่มหมู่บ้าน', 340, GOLD);

        // Message 1
        const m1 = smooth(seg(f, 0, 10));
        ctx.save(); ctx.globalAlpha = m1;
        box(76, 560, 824, 210, WHITE, 36);
        text('รีบกลับก่อนเขาปิดทางด่วน', 688, 60, INK, 488, 770);
        // Animated red underline under "ก่อน"
        const uLine = smooth(seg(f, 14, 30));
        if (uLine > 0.01) {
          line(326, 714, lerp(326, 444, uLine), 714, '#df5736', 10);
        }
        ctx.restore();

        // Forwarded message 2 drops "ก่อน" (pops in at f38!)
        const m2 = smooth(seg(f, 36, 48));
        if (m2 > 0.01) {
          const shake = f >= 46 && f < 58 ? Math.sin(f * 3.8) * 10 : 0;
          ctx.save(); ctx.globalAlpha = m2;
          box(134 + shake, 920 + lerp(40, 0, m2), 756, 204, MINT, 38);
          text('ปิดทางด่วนแล้ว!', 1048 + lerp(40, 0, m2), 74, INK, 512 + shake, 700);
          ctx.restore();
        }
        break;
      }

      case 'R03_SC03_SH15': {
        // Side driver glancing at phone -> turns on blinker -> "ปิดทางด่วนแล้ว!"
        const pan = sLerp(-30, 34, u);
        const cam = beginCamera(sLerp(1.48, 1.62, u), 360, 1180);
        drawPlate(SKY_DUSK, pan * 0.3);
        drawPlate(T30_FAR, pan * 0.6);
        const taxiX = 195 + pan * 0.8, roadY = 1605, taxiH = 660;
        C.drawContactShadow(ctx, taxiX + 20, roadY - 18, 430, 38, { alpha: 0.48 });
        drawProp(TAXI_CLEAN, taxiX, roadY, null, taxiH, { anchorX: 0.5, anchorY: 1.0 });
        ctx.restore();

        // Rapid turn-signal amber glow pulsing lower-left
        const blink = Math.floor(f / 5) % 2 === 0;
        if (blink) glow(180, 1448, 185, '#ff9500ee');

        // Floating message notification in upper Reels Safe Area
        const pop = smooth(seg(f, 16, 28));
        ctx.save(); ctx.globalAlpha = pop;
        box(86, 360 + lerp(24, 0, pop), 790, 198, MINT, 34);
        strokeBox(86, 360 + lerp(24, 0, pop), 790, 198, INK, 6, 34);
        text('ปิดทางด่วนแล้ว!', 486 + lerp(24, 0, pop), 70, INK, 481, 740);
        ctx.restore();
        drawVignette(0.32);
        break;
      }

      case 'R03_SC03_SH16': {
        // Pure 90-degree Top-Down 3-Lane Cut-In HTML/Canvas Vector Animation
        drawTopDownLaneCut(f, totalFrames);
        break;
      }

      case 'R03_SC03_SH17': {
        // Trapped 2.5D Perspective Ambulance with strobing red/blue lights
        drawAmbulance25D(f, totalFrames);
        drawVignette(0.32);
        break;
      }

      case 'R03_SC03_SH18': {
        // 100% SILENT SPEECH: Low angle T31 dark rear seat -> bandage slips & drops to floor
        const cam = beginCamera(sLerp(1.0, 1.07, u), 480, 1420);
        drawPlate(SKY_BOKEH, 0);
        drawPlate(T31_FAR, 0);
        // Dark seated G02 silhouette upper-right (face completely shadowed, NO white eyes)
        drawP9({
          id: 'G02_SH18_dark', pair: G02, motion: 'sit', hideBuiltinProps: true,
          fixedPhase: 0.92, angle: 300, x: 765, y: 1812, heightPx: 1710,
          silhouette: 'flat', silhouetteColor: '#121520', alpha: 0.96, canvasSize: 2200,
        }, f, totalFrames, cam, null, null);
        drawPlate(T31_NEAR, 0);

        // Bandage cloth falling from right hand (f4..24) and settling on rear floor mat
        const dropT = smooth(seg(f, 4, 24));
        const bx = lerp(404, 184, dropT) + Math.sin(dropT * Math.PI * 2) * 18 * (1 - dropT);
        const by = lerp(1220, 1706, dropT * dropT);
        const brot = lerp(-0.55, 0.0, dropT);
        C.drawContactShadow(ctx, 184, 1708, 140 * (0.4 + 0.6 * dropT), 24, { alpha: 0.18 + 0.34 * dropT });
        ctx.save();
        ctx.translate(bx, by);
        ctx.rotate(brot);
        ctx.scale(2, 2);
        drawPath('M-65 0 Q-36 -33 3 -16 L46 -28 63 -12 3 4 -35 -5 -62 10Z', '#c2cdc3', 3);
        line(-11, -18, -15, -3, '#839297', 3);
        line(19, -18, 24, -3, '#839297', 2);
        ctx.restore();
        ctx.restore();
        drawVignette(0.42);
        break;
      }

      case 'R03_SC04_SH19': {
        // Hospital entrance T44: G01 (26/26A orange + left forearm bandage) walks in -> receives ticket 085 in RIGHT hand
        const pan = sLerp(-45, 35, u);
        const cam = beginCamera(sLerp(1.0, 1.08, u), 540, 1280);
        drawPlate(SKY_DUSK, pan * 0.2);
        drawPlate(T44_FAR, pan * 0.5);
        const gx = sLerp(340, 560, seg(f, 0, 72));
        const gy = sLerp(1660, 1690, seg(f, 0, 72));
        const gH = C.scaleAtY(gy, 1020, { camRatio: 0.85, poseCrouch: 1.12 });
        const pose = drawP9({
          id: 'G01_SH19', pair: G01,
          motion: f < 72 ? 'f3.walkHeavy' : 'freeze',
          face: 'worry', angle: 45, wound: 'G01',
          x: gx + pan * 0.6, y: gy, heightPx: gH,
          f0: f < 72 ? 0 : 72, f1: f < 72 ? 72 : totalFrames,
        }, f, totalFrames, cam, contacts, qa);
        const [thx, thy] = ticketHand(pose, gx + pan * 0.6, gy, gH);
        // Small white queue paper stub visibly held in G01's right hand once received
        if (f >= 44) {
          ctx.save();
          ctx.translate(thx, thy + 8);
          ctx.rotate(-0.18);
          box(-16, -11, 32, 22, WHITE, 3);
          strokeBox(-16, -11, 32, 22, INK, 2.5, 3);
          ctx.restore();
        }
        ctx.restore();

        labelPill('18:45   •   โรงพยาบาล', 215, GOLD);
        const tPop = smooth(seg(f, 44, 58));
        // Place 085 Callout Card cleanly on LEFT side matching G01's right hand (zero line crossing torso/left bandage!)
        drawQueueTicket(cam, '085', 84, 1040, thx, thy + 8, tPop);
        drawVignette(0.26);
        break;
      }

      case 'R03_SC04_SH20': {
        // Hospital waiting room T37: Nurse 19/19A points to waiting area, G03 (W16/T16) back turned (face HIDDEN!)
        const cam = beginCamera(sLerp(1.0, 1.06, u), 540, 1260);
        drawPlate(T37_FAR, sLerp(-20, 20, u));
        applyTint('rgba(6, 41, 55, 0.20)');
        // G03 standing/waiting facing AWAY (angle=180 -> face completely concealed before SH34!)
        const hG03 = C.scaleAtY(1640, 996, { camRatio: 0.82, poseCrouch: 1.0 });
        drawP9({
          id: 'G03_SH20_back', pair: G03, motion: 'freeze', face: 'worry',
          angle: 180, fixedPhase: 0.30, wound: 'G03',
          x: 290, y: 1640, heightPx: hG03,
        }, f, totalFrames, cam, null, qa);
        // Nurse 19/19A behind counter pointing toward chairs
        const hNurse = C.scaleAtY(1635, 996, { camRatio: 0.82, poseCrouch: 1.0 });
        drawP9({
          id: '19A_SH20', pair: '19/19A', motion: f < 48 ? 'talk' : 'point',
          face: 'worry', angle: 315,
          x: 745, y: 1635, heightPx: hNurse,
          f0: f < 48 ? 0 : 48, f1: f < 48 ? 48 : totalFrames,
        }, f, totalFrames, cam, null, qa);
        // Triage counter foreground right
        box(540, 1404, 580, 376, '#1c4256');
        box(520, 1360, 600, 58, '#719798', 8);
        ctx.restore();
        labelPill('รอตรวจ   •   2 ชั่วโมง', 230, GOLD);
        break;
      }

      case 'R03_SC04_SH21': {
        // Close pan on G03 rising from chair (framed below chin — NO face!), yellow-taped badge swings naturally!
        const panX = sLerp(40, -60, u);
        const cam = beginCamera(sLerp(1.0, 1.08, u), 540, 960);
        drawPlate(T37_FAR, panX * 0.4);
        applyTint('rgba(6, 41, 55, 0.22)');
        drawP9({
          id: 'G03_SH21_cu', pair: G03, motion: 'f3.walkHeavy', face: 'worry',
          angle: 0, fixedPhase: lerp(0.18, 0.46, u), wound: 'G03',
          badge: { swing: 14 * Math.sin(f * 0.14), drop: 0.43, size: 0.88 },
          x: 470 + panX, y: 2200 - u * 50, heightPx: 2960, shadow: false,
        }, f, totalFrames, cam, null, null);
        // Compact yellow-taped employee badge hanging from right shoulder/hand without giant detached straps
        ctx.restore();
        drawVignette(0.30);
        break;
      }

      case 'R03_SC04_SH22': {
        // G03 walks away toward exit on T37 (strict scaleAtY horizon=996 camRatio=0.82, angle=135 -> NO face!)
        const cam = beginCamera(sLerp(1.0, 1.06, u), sLerp(580, 480, u), 1320);
        drawPlate(T37_FAR, sLerp(24, -36, u));
        applyTint('rgba(6, 41, 55, 0.22)');
        const gx = sLerp(730, 310, u);
        const gy = 1736;
        const gH = C.scaleAtY(gy, 996, { camRatio: 0.82, poseCrouch: 1.12 });
        const frG03 = drawP9({
          id: 'G03_SH22_exit', pair: G03, motion: 'f3.walkHeavy', face: 'worry',
          angle: 135, wound: 'G03',
          x: gx, y: gy, heightPx: gH,
        }, f, totalFrames, cam, contacts, qa);
        // Compact held employee badge hanging below G03's right hand (bone-locked!)
        const pr = F3Scenes.project(frG03, 135)?.list?.[0];
        const rArm = pr?.p?.arms?.find(a => a.s === -1) || pr?.p?.arms?.[0];
        if (rArm) {
          const sc = gH / F3_SCENE_UNIT_H;
          const hx = gx + (pr.origin[0] + rArm.hand[0]) * sc;
          const hy = gy + (pr.origin[1] + rArm.hand[1]) * sc;
          drawCompactHeldBadge(hx + 6, hy + 18, 0.32, -0.14 + Math.sin(f * 0.28) * 0.08);
        }
        ctx.restore();
        break;
      }

      case 'R03_SC04_SH23': {
        // G01 (26/26A) sits grounded on hospital patient chair clutching queue ticket 085 (left forearm bandage visible!)
        const cam = beginCamera(sLerp(1.0, 1.08, u), 500, 1180);
        drawPlate(T37_FAR, 0);
        applyTint('rgba(6, 41, 55, 0.22)');
        // Real grounded hospital chair under G01 (no floating builtin stool!)
        C.drawContactShadow(ctx, 430, 1810, 210, 34, { alpha: 0.38 });
        drawProp(PROP_CHAIR_HOSP, 430, 1815, null, 720, { filter: 'saturate(75%) brightness(92%)' });
        const pose = drawP9({
          id: 'G01_SH23_sit', pair: G01, motion: 'sit', hideBuiltinProps: true, face: 'worry',
          angle: 45, fixedPhase: 0.88 + Math.sin(f * 0.14) * 0.015, wound: 'G01',
          x: 470, y: 1805, heightPx: 1480, shadow: false,
        }, f, totalFrames, cam, null, qa);
        ctx.restore();
        const tremor = Math.sin(f * 0.9) * 3;
        drawQueueTicket(cam, '085', 86 + tremor, 820, ...ticketHand(pose, 470, 1805, 1480), smooth(seg(f, 6, 18)));
        drawVignette(0.28);
        break;
      }

      case 'R03_SC04_SH24': {
        // Insert: G03 drops queue ticket 084 into biohazard bin -> hand exits left
        const cam = beginCamera(sLerp(1.0, 1.07, u), 540, 1320);
        drawPlate(T37_FAR, 0);
        applyTint('rgba(6, 41, 55, 0.22)');
        // Biohazard bin scaled via propScaleAtY (99cm real height on T37 horizon=996)
        const binH = C.propScaleAtY(1736, 996, 99, { camRatio: 0.82 });
        const binIm = img(PROP_BIN);
        const binW = binIm ? binH * (binIm.width / binIm.height) : 340;
        // The 307x413 source has a 12px transparent border below the pedal.
        const baseY = 1736;
        const top = baseY - binH * 401 / 413;
        C.drawContactShadow(ctx, 536, baseY - 16, binW * 0.47, binW * 0.106,
          { offsetX: 0, offsetY: 0, alpha: 0.46 });
        drawProp(PROP_BIN, 536, baseY, binW, binH, {
          anchorY: 401 / 413, filter: 'saturate(70%) brightness(90%)',
        });
        const mouthY = top + binH * 0.112;
        ctx.save();
        ctx.translate(536, mouthY);
        ctx.scale(binW / 307, binH / 413);
        drawPath('M-122 4 L-29 -25 L121 -7 L46 24 Z', INK, 2);
        ctx.restore();

        // Falling white queue paper fluttering into bin (f6..38)
        const fall = smooth(seg(f, 6, 38));
        const px = 536 + Math.sin(fall * Math.PI * 2.5) * 38 * (1 - fall);
        const py = lerp(890, mouthY, fall * fall);
        if (fall < 0.98) {
          ctx.save();
          ctx.translate(px, py);
          ctx.rotate(Math.sin(fall * 8) * 0.35);
          box(-36, -24, 72, 48, WHITE, 6);
          strokeBox(-36, -24, 72, 48, INK, 4, 6);
          ctx.restore();
        }
        ctx.restore();
        drawQueueTicket(cam, '084', 312, 650, px, py, smooth(seg(f, 16, 28)));
        break;
      }

      case 'R03_SC05_SH25': {
        // Back inside taxi T32 (18:55 Asok): 24/24A driving rear-view (hands on wheel, NEVER facing camera!), looks up at mirror
        const isGlance = f >= 76;
        const z = isGlance ? sLerp(1.0, 1.38, seg(f, 76, totalFrames - 1)) : 1.0;
        const fx = isGlance ? sLerp(540, 445, seg(f, 76, totalFrames - 1)) : 540;
        const fy = isGlance ? sLerp(960, 520, seg(f, 76, totalFrames - 1)) : 960;
        const cam = beginCamera(z, fx, fy);
        drawPlate(SKY_BOKEH, Math.sin(f * 0.04) * 18);
        drawPlate(T32_FAR, 0, 360);
        // Hanging garland swaying from mirror
        drawCharm(460, 520, 1.25, Math.sin(f * 0.14) * 0.08);
        // 24/24A rear driving angle 174 deg (calibrated R02: hands firmly on wheel, occluded by T32/near seatback!)
        drawP9({
          id: '24A_SH25', pair: '24/24A', motion: 'drive', hideBuiltinProps: true,
          face: 'worry', angle: 174 + Math.sin(f * 0.08) * 4,
          x: 860, y: 2155, heightPx: 1840, shadow: false,
          clipRect: [430, 300, 650, 1580],
        }, f, totalFrames, cam, null, qa);
        drawPlate(T32_NEAR, 0, 360);

        // Rearview mirror reflection with dark G02 silhouette
        ctx.save();
        ctx.beginPath(); ctx.roundRect(298, 424, 284, 82, 10); ctx.clip();
        ctx.fillStyle = '#18212b'; ctx.fillRect(298, 424, 284, 82);
        glow(440, 465, 130, '#ef371190');
        drawP9({
          id: 'G02_SH25_ref', pair: G02, motion: 'sit', hideBuiltinProps: true,
          fixedPhase: 0.34, angle: 0, x: 448, y: 695, heightPx: 330,
          silhouette: 'flat', silhouetteColor: '#101722', alpha: 0.96, canvasSize: 720,
        }, f, totalFrames, cam, null, null);
        ctx.restore();
        drawRainStreaks(f, 0.28);
        ctx.restore();
        if (!isGlance) labelPill('18:55   •   แยกอโศก', 215, GOLD);
        drawVignette(0.32);
        break;
      }

      case 'R03_SC05_SH26': {
        // Mirror push + G02 flat silhouette leaning forward slightly (bare unbandaged right hand gripping seatback!)
        const z = sLerp(1.0, 1.14, u);
        const cam = beginCamera(z, 540, 680);
        drawMirrorECU(f, totalFrames, cam, {
          eyesOn: false,
          closeZoom: sLerp(1.22, 1.46, u),
          headAngle: sLerp(12, 2, u),
          loomY: sLerp(0, 68, u),
          fixedPhase: 0.34,
        });
        drawRainStreaks(f, 0.22);
        ctx.restore();
        drawVignette(0.42);
        break;
      }

      case 'R03_SC05_SH27': {
        // 100% SILENT SPEECH (3 full seconds): Mirror match-cut -> silhouette turns -> cabin darkens -> WHITE EYES REVEAL!
        const cabinDark = smooth(seg(f, 26, 40));
        const eyesOn = f >= 42;
        const shockPulse = eyesOn ? sLerp(1.10, 1.24, seg(f, 42, totalFrames - 1)) : sLerp(1.02, 1.10, seg(f, 0, 42));
        const cam = beginCamera(shockPulse, 540, 680);
        drawMirrorECU(f, totalFrames, cam, {
          eyesOn,
          closeZoom: 1.16,
          headAngle: f < 34 ? sLerp(22, 0, seg(f, 0, 34)) : 0,
          cabinDark,
          loomY: eyesOn ? sLerp(40, 110, seg(f, 42, totalFrames - 1)) : 40,
          fixedPhase: 0.34,
        });
        // Brief flash frame on eye reveal (f42..45)
        if (f >= 42 && f <= 44) {
          applyTint('rgba(255, 250, 222, 0.14)');
        }
        ctx.restore();
        drawVignette(0.48);
        break;
      }

      case 'R03_SC05_SH28': {
        // Locked 8-frame censor beep at global f2288 = local f8..16!
        // Beat A (f0..16): ECU mirror 24A shock ("เฮ้ย!" f2..7 + [ติ๊ด!] f8..16 with shake)
        // Beat B (f16..58): T32 rear cabin 24A twists torso back ("พี่ไม่ได้หลับใช่มั้ย?!")
        // Beat C (f58..96): T34 exterior rain — 24A bursts out of taxi fleeing left!
        if (f < 16) {
          const isBeep = f >= 8;
          const sx = Math.sin(f * 4.5) * (isBeep ? 16 : 6);
          const sy = Math.cos(f * 3.8) * (isBeep ? 12 : 4);
          const cam = beginCamera(2.35, 440 + sx, 465 + sy);
          drawPlate(SKY_BOKEH, 0);
          drawPlate(T32_FAR, 0, 360);
          ctx.save();
          ctx.beginPath(); ctx.roundRect(298, 424, 284, 82, 10); ctx.clip();
          ctx.fillStyle = '#182233'; ctx.fillRect(298, 424, 284, 82);
          drawP9({
            id: '24A_SH28_eyes', pair: '24/24A', motion: 'freeze', hideBuiltinProps: true,
            face: 'shock', angle: 0, fixedPhase: 0.5,
            x: 440, y: 942, heightPx: 600, shadow: false,
          }, f, totalFrames, cam, null, qa);
          ctx.restore();
          drawRainStreaks(f, 0.25);
          ctx.restore();
          if (isBeep) {
            // Visual punch card during exact 8-frame beep (f8..16)
            box(250, 1210, 480, 130, INK, 24);
            strokeBox(250, 1210, 480, 130, GOLD, 6, 24);
            text('[ติ๊ด!]', 1296, 72, GOLD, 490, 440);
          }
        } else if (f < 58) {
          const tTw = seg(f, 16, 28);
          const tRec = seg(f, 28, 58);
          const twistAng = 180 + 28 * smooth(tTw) - 8 * smooth(tRec);
          const look = 82 * smooth(seg(f, 16, 26)) - 18 * smooth(tRec);
          const cam = beginCamera(1.04, 540 + Math.sin(f * 2.1) * 4, 960);
          drawPlate(SKY_BOKEH, 0);
          drawPlate(T32_FAR, 0, 360);
          // Keep pelvis on the cushion. Turn the head before the shoulders,
          // with both forearms reaching forward behind the steering wheel.
          const driver = F3Scenes.sample('sit', 0.92, '24/24A', { face: 'shock' });
          driver.cast[0].look = look;
          const { p, a } = F3Scenes.project(driver, twistAng).list[0];
          for (const arm of p.arms) {
            arm.elbow[0] = arm.sh[0] - 4;
            arm.elbow[1] = arm.sh[1] + 38;
            arm.hand[0] = arm.s * -22 - 19;
            arm.hand[1] = -164;
            arm.layer = -200;
          }
          ctx.save();
          const seatX = 901, seatY = 2015, scale = 6.5;
          ctx.translate(seatX, seatY);
          ctx.scale(scale, scale);
          P9.drawPart(ctx, { face: a.face }, p, 'motion');
          const head = ctx.getTransform().transformPoint({ x: p.face[0], y: p.face[1] });
          const id = '24A_SH28_recoil';
          qa.heads.push({ id, x: Math.round(head.x), y: Math.round(head.y), r: Math.round(16 * scale * cam.zoom) });
          qa.poses.push({ id, x: seatX, y: seatY, h: scale * F3_SCENE_UNIT_H });
          ctx.restore();
          drawPlate(T32_NEAR, 0, 360);
          drawRainStreaks(f, 0.30);
          ctx.restore();
        } else {
          const tRun = seg(f, 58, totalFrames - 1);
          const cam = beginCamera(sLerp(1.04, 1.0, tRun), 540, 1360);
          drawPlate(SKY_DUSK, 0);
          drawPlate(T34_FAR, 0);
          drawT34Shutter(0);
          C.drawContactShadow(ctx, 955, 1696, 425, 38, { alpha: 0.52 });
          drawProp(TAXI_CLEAN, 955, 1745, null, 660);
          const fy = sLerp(1685, 1765, tRun);
          const fH = C.scaleAtY(fy, 1100, { camRatio: 0.90, poseCrouch: 1.18 });
          drawP9({
            id: '24A_SH28_flee', pair: '24/24A', motion: 'flee', face: 'shock', angle: 270,
            x: sLerp(580, 95, tRun), y: fy, heightPx: fH,
            f0: 58, f1: totalFrames,
          }, f, totalFrames, cam, contacts, qa);
          drawRainStreaks(f, 0.38);
          ctx.restore();
        }
        drawVignette(0.32);
        break;
      }

      case 'R03_SC05_SH29': {
        // Traffic light turns GREEN on T34 street, yet lead taxi sits dead-still blocking lane!
        const cam = beginCamera(sLerp(1.0, 1.05, u), 540, 1080);
        drawPlate(SKY_DUSK, 0);
        drawPlate(T34_FAR, 0);
        drawT34Shutter(0);
        C.drawContactShadow(ctx, 840, 1711, 420, 38, { alpha: 0.46 });
        drawProp(TAXI_CLEAN, 840, 1760, null, 660);
        drawRainStreaks(f, 0.30);
        ctx.restore();

        // Overhead traffic light arm mounted cleanly from right edge (Rule 6: visible mount!)
        const isGreen = f >= 14;
        line(1094, 352, 806, 352, INK, 36);
        line(1094, 344, 806, 344, '#57767a', 10);
        box(742, 236, 142, 370, INK, 34);
        disc(812, 302, 42, isGreen ? '#283748' : '#ef4444');
        disc(812, 420, 42, '#283748');
        disc(812, 538, 42, isGreen ? '#58f392' : '#283748');
        if (isGreen) {
          glow(812, 538, 105 + Math.sin(f * 0.25) * 14, '#48fe9990');
        } else {
          glow(812, 302, 85, '#ef444488');
        }
        drawVignette(0.28);
        break;
      }

      case 'R03_SC05_SH30': {
        // 180-deg Follow-Behind Flee using P9 T17-calibrated 180° run + Rule 1 invDepthLerp!
        const cam = beginCamera(sLerp(1.0, 1.04, u), 540, 1280);
        drawPlate(SKY_DUSK, 0);
        drawPlate(T34_FAR, -220);
        drawT34Shutter(-140);
        drawPath('M0 1510 L366 1396 L366 1472 L0 1602 Z', '#183040');
        applyTint('rgba(16, 33, 53, 0.26)');

        const horizon = 1112;
        // Two drivers fleeing away from camera (180°) using strict invDepthLerp!
        const runners = [
          { id: '24A_SH30', pair: '24/24A', face: 'shock', x0: 460, x1: 410, t0: 0.14, t1: 0.72 },
          { id: '13A_SH30', pair: '13/13A', face: 'fear',  x0: 710, x1: 590, t0: 0.34, t1: 0.92 },
        ];
        // Depth-sort back-to-front so closer runner paints over farther runner
        const evaluated = runners.map(rn => {
          const t = lerp(rn.t0, rn.t1, u);
          const depth = C.invDepthLerp(734, 210, t);
          const ry = horizon + depth;
          const rH = C.scaleAtY(ry, horizon, { camRatio: 0.82, poseCrouch: 1.18 });
          return { ...rn, x: lerp(rn.x0, rn.x1, u), y: ry, h: rH };
        }).sort((a, b) => a.y - b.y);

        for (const rn of evaluated) {
          drawP9({
            id: rn.id, pair: rn.pair, motion: 'flee', face: rn.face, angle: 180,
            x: rn.x, y: rn.y, heightPx: rn.h,
          }, f, totalFrames, cam, contacts, qa);
        }

        // Abandoned green-yellow taxi foreground right (partially occludes right foreground)
        C.drawContactShadow(ctx, 952, 1846, 425, 42, { alpha: 0.46 });
        drawProp(TAXI_CLEAN, 1080, 1900, null, 784);
        drawRainStreaks(f, 0.34);
        ctx.restore();
        drawVignette(0.30);
        break;
      }

      case 'R03_SC05_SH31': {
        // Hospital T37: PA calls "คิวแปดสิบห้าค่ะ" -> EMPTY chair, fluttering curtain, fallen ticket 085!
        const cam = beginCamera(sLerp(1.0, 1.10, u), 520, 1340);
        drawPlate(T37_FAR, 0);
        applyTint('rgba(6, 41, 55, 0.24)');
        // Gently swaying privacy curtain on right (183cm via propScaleAtY)
        const curtH = C.propScaleAtY(1542, 996, 183, { camRatio: 0.82 });
        drawProp(PROP_CURTAIN, 918 + Math.sin(f * 0.14) * 10, 1542, null, curtH, {
          rot: Math.sin(f * 0.14) * 0.025,
          filter: 'saturate(68%) brightness(88%)',
        });
        // Empty patient chair (91cm via propScaleAtY)
        const chH = C.propScaleAtY(1754, 996, 91, { camRatio: 0.82 });
        C.drawContactShadow(ctx, 378, 1754, 145, 26);
        drawProp(PROP_CHAIR_HOSP, 378, 1754, null, chH, { filter: 'saturate(68%) brightness(88%)' });
        // Fallen crumpled slip beside chair leg
        box(476, 1676, 54, 34, WHITE, 6);
        strokeBox(476, 1676, 54, 34, INK, 3, 6);
        ctx.restore();
        drawQueueTicket(cam, '085', 556, 940, 476 + 54 / 2, 1676 + 34 / 2, smooth(seg(f, 12, 26)));
        drawVignette(0.30);
        break;
      }

      case 'R03_SC05_SH32': {
        // Phone clip rewinds 2 frames (F0 -> F-1 -> F-2) while thumb slides right uncovering G03's blue shoulder!
        const rew = smooth(seg(f, 14, 72));
        const stepLabel = f < 46 ? 'ย้อน 1 เฟรม' : 'ย้อน 2 เฟรม';
        const cam = beginCamera(sLerp(1.0, 1.06, u), 580, 920);
        drawPhoneClip(f, totalFrames, cam, {
          thumbOff: lerp(0, 260, rew),
          showG03: true,
          freeze: true,
          clipPhase: lerp(0.36, 0.24, rew),
          barFrac: lerp(0.52, 0.42, rew),
          widerClip: true,
        });
        ctx.restore();
        labelPill(stepLabel, 1320, GOLD);
        break;
      }

      case 'R03_SC06_SH33': {
        // Digital zoom into right edge of phone clip -> golden ring snaps onto G03's yellow-taped lanyard!
        const z = sLerp(1.06, 4.48, smooth(seg(f, 0, 52)));
        const cam = beginCamera(z, sLerp(580, 886, smooth(seg(f, 0, 52))), sLerp(920, 844, smooth(seg(f, 0, 52))));
        drawPhoneClip(f, totalFrames, cam, {
          thumbOff: 440, badge: { swing: 0, drop: 0.44, size: 0.34 },
          showG03: true,
          freeze: true,
          clipPhase: 0.24,
          barFrac: 0.42,
          widerClip: true,
        });
        ctx.restore();
        const rA = smooth(seg(f, 44, 58));
        if (rA > 0.01) {
          ctx.save(); ctx.globalAlpha = rA;
          ring(640, 736, 222 * (1.28 - 0.28 * rA), GOLD, 14);
          ctx.restore();
        }
        labelPill('17:50   •   ย้อน 2 เฟรม', 215, GOLD, 1 - smooth(seg(f, 22, 38)));
        break;
      }

      case 'R03_SC06_SH34': {
        // FACE REVEAL of G03 (W16/T16)! Beat 1 (f0..56): T37 tilt up from yellow-taped badge to G03 face! Beat 2 (f56..96): T47 factory gate 22:30!
        if (f < 56) {
          const tTilt = smooth(seg(f, 0, 44));
          const cam = beginCamera(sLerp(1.18, 1.04, tTilt), 540, sLerp(1160, 820, tTilt));
          drawPlate(T37_FAR, 0);
          applyTint('rgba(6, 41, 55, 0.22)');
          // FIRST TIME G03's face is revealed (angle=315 facing front-left, worry/fear)
          drawP9({
            id: 'G03_SH34_reveal', pair: G03, motion: 'freeze', face: 'worry',
            angle: 315, fixedPhase: 0.30, wound: 'G03',
            x: 470, y: 2040, heightPx: 1740, shadow: false,
          }, f, totalFrames, cam, null, qa);
          // Compact employee badge hanging naturally at G03's waist from the yellow-taped lanyard
          line(492, 1080, 560, 1340, INK, 12);
          line(510, 1150, 536, 1255, GOLD, 22);
          drawCompactHeldBadge(565, 1340, 0.56, -0.10 + Math.sin(f * 0.16) * 0.04);
          ctx.restore();
        } else {
          const t2 = seg(f, 56, totalFrames - 1);
          const cam = beginCamera(sLerp(1.0, 1.10, t2), 540, 1180);
          drawPlate(T47_FAR, sLerp(-20, 20, t2));
          ctx.restore();
          labelPill('สมุทรปราการ   •   22:30', 215, GOLD);
        }
        drawVignette(0.30);
        break;
      }

      case 'R03_SC06_SH35': {
        // T47 Night-Shift Factory: G03 (W16/T16) staggering 180° down walkway using f3.walkHeavy -> f3.hurtStagger!
        const cam = beginCamera(sLerp(1.0, 1.08, u), 540, 1280);
        drawPlate(T47_FAR, sLerp(-22, 22, u));
        // Real-scale factory props via propScaleAtY
        C.drawContactShadow(ctx, 165, 1558, 145, 22, { alpha: 0.34 });
        drawProp(PROP_PALLET, 165, 1565, 340, null);
        C.drawContactShadow(ctx, 885, 1540, 115, 18, { alpha: 0.32 });
        drawProp(PROP_CART, 885, 1545, 270, null);
        C.drawContactShadow(ctx, 335, 1670, 75, 14, { alpha: 0.32 });
        drawProp(PROP_CONE, 335, 1675, 185, null);

        const horizon = 1058;
        const gy = sLerp(1720, 1590, u);
        const gH = C.scaleAtY(gy, horizon, { camRatio: 0.82, poseCrouch: 1.15 });
        const stagger = f >= 46;
        drawP9({
          id: 'G03_SH35_walk', pair: G03,
          motion: stagger ? 'f3.hurtStagger' : 'f3.walkHeavy',
          face: 'worry', angle: 180, wound: 'G03',
          x: 495 + Math.sin(f * 0.24) * (stagger ? 16 : 8),
          y: gy, heightPx: gH,
          f0: stagger ? 46 : 0, f1: stagger ? totalFrames : 46,
        }, f, totalFrames, cam, contacts, qa);
        ctx.restore();
        labelPill('สมุทรปราการ   •   22:30', 215, GOLD);
        drawVignette(0.28);
        break;
      }

      case 'R03_SC06_SH36': {
        // 100% SILENT SPEECH (3s): ECU Badge Scanner -> trembling hand misses (RED) -> coworker steadies -> GREEN!
        const cam = beginCamera(sLerp(1.0, 1.06, u), 540, 920);
        drawPlate(T47_FAR, 0);
        applyTint('rgba(8, 16, 28, 0.42)');
        // Factory badge scanner centered cleanly
        drawProp(SCANNER_SVG, 560, 1490, 920, 1220);

        // LED indicator state: idle -> RED fail (f20..30) -> GREEN pass (f48..72)
        const isFail = f >= 20 && f < 32;
        const isPass = f >= 48;
        const ledColor = isPass ? '#22c55e' : (isFail ? '#ef4444' : '#64748b');
        disc(560, 568, 34, ledColor);
        if (isPass) glow(560, 568, 170, '#22c55ecc');
        else if (isFail) glow(560, 568, 140, '#ef4444cc');

        // Trembling right hand + yellow-taped badge approaching pad
        let bx, by;
        if (f < 22) {
          const t1 = smooth(seg(f, 0, 22));
          bx = lerp(920, 670, t1) + Math.sin(f * 2.8) * 14;
          by = lerp(1360, 1080, t1) + Math.cos(f * 3.1) * 12;
        } else if (f < 34) {
          // Recoil off pad after fail buzz
          const t2 = smooth(seg(f, 22, 34));
          bx = lerp(670, 740, t2) + Math.sin(f * 3.2) * 10;
          by = lerp(1080, 1140, t2);
        } else {
          // Coworker steadies hand right onto scanner center (f34..48) -> hold on GREEN
          const t3 = smooth(seg(f, 34, 48));
          bx = lerp(740, 565, t3);
          by = lerp(1140, 945, t3);
        }

        // Coworker steady forearm entering from left (f30..72)
        const helpIn = smooth(seg(f, 28, 44));
        if (helpIn > 0.01) {
          ctx.save();
          ctx.translate(lerp(-340, bx - 170, helpIn), by + 40);
          drawPath('M-220 75 L40 42 L45 -44 L-220 -68 Z', '#1e3a5f', 8);
          drawPath('M35 38 Q128 38 158 6 Q168 -24 134 -42 L35 -40 Z', '#e2b08d', 8);
          ctx.restore();
        }

        // G03 hand & badge card (with yellow tape lanyard visible!)
        ctx.save();
        ctx.translate(bx, by);
        drawBadgeLanyard(0, 0, 0.72, -0.10);
        // G03 fingers gripping badge
        drawPath('M65 55 Q150 45 260 110 L260 220 L80 165 Q40 120 65 55 Z', '#e2b08d', 8);
        ctx.restore();

        ctx.restore();
        drawVignette(0.30);
        break;
      }

      case 'R03_SC06_SH37': {
        // Wide pullback T47: G03 enters factory while night-shift coworkers line up behind into sealed hall!
        const cam = beginCamera(sLerp(1.12, 1.0, u), 540, 1260);
        drawPlate(T47_FAR, sLerp(16, -24, u));
        C.drawContactShadow(ctx, 165, 1558, 145, 22, { alpha: 0.34 });
        drawProp(PROP_PALLET, 165, 1565, 340, null);
        C.drawContactShadow(ctx, 885, 1540, 115, 18, { alpha: 0.32 });
        drawProp(PROP_CART, 885, 1545, 270, null);
        C.drawContactShadow(ctx, 335, 1670, 75, 14, { alpha: 0.32 });
        drawProp(PROP_CONE, 335, 1675, 185, null);

        const horizon = 1058;
        const crew = [
          { id: 'G03_SH37', pair: G03, motion: 'f3.walkHeavy', wound: 'G03', x: lerp(375, 340, u), y: lerp(1430, 1345, u), crouch: 1.15 },
          { id: '01A_SH37', pair: '01/01A', motion: 'f3.walk', x: lerp(485, 435, u), y: lerp(1625, 1530, u), crouch: 1.0 },
          { id: '13A_SH37', pair: '13/13A', motion: 'f3.walk', x: lerp(710, 640, u), y: lerp(1860, 1745, u), crouch: 1.0 },
        ];
        // Depth-sorted back-to-front
        crew.sort((a, b) => a.y - b.y);
        for (const cr of crew) {
          const h = C.scaleAtY(cr.y, horizon, { camRatio: 0.82, poseCrouch: cr.crouch });
          drawP9({
            id: cr.id, pair: cr.pair, motion: cr.motion, face: 'worry', angle: 180,
            wound: cr.wound, x: cr.x, y: cr.y, heightPx: h,
          }, f, totalFrames, cam, contacts, qa);
        }
        ctx.restore();
        drawVignette(0.32);
        break;
      }

      case 'R03_SC06_SH38': {
        // 100% SILENT SPEECH (4s): Night-shift chat "พี่ ๆ ใครล็อกประตูโรงงาน?" -> typing dots -> ABRUPTLY VANISH!
        drawPlate(T47_FAR, 0);
        applyTint('rgba(11, 28, 41, 0.88)');
        labelPill('22:45   •   กลุ่มกะดึก', 340, GOLD);

        const msgIn = smooth(seg(f, 6, 16));
        const buzz = f >= 6 && f < 16 ? Math.sin(f * 5.2) * 8 : 0;
        if (msgIn > 0.01) {
          ctx.save(); ctx.globalAlpha = msgIn;
          box(94 + buzz, 600, 840, 306, WHITE, 40);
          text('พี่ ๆ ใครล็อก', 726, 74, INK, 514 + buzz, 780);
          text('ประตูโรงงาน?', 838, 82, INK, 514 + buzz, 780);
          ctx.restore();
        }

        // Animated typing indicator (f26..64), then ABRUPTLY DISAPPEARS (f64..96)!
        if (f >= 26 && f < 64) {
          box(112, 974, 240, 108, 'rgba(30, 56, 74, 0.92)', 34);
          for (let i = 0; i < 3; i++) {
            const bounce = Math.sin((f - 26) * 0.36 - i * 1.1) * 10;
            disc(178 + i * 54, 1028 + bounce, 14, MINT);
          }
        }
        drawVignette(0.40);
        break;
      }

      case 'R03_SC06_SH39': {
        // 100% SILENT (48 frames = 2.0s): Pitch-black F3 End Card -> EP003 tease -> fade to black
        ctx.fillStyle = '#06090f';
        ctx.fillRect(0, 0, W, H);
        const fadeIn = smooth(seg(f, 4, 14));
        const fadeOut = 1 - smooth(seg(f, 38, 47));
        const a = fadeIn * fadeOut;
        if (a > 0.01) {
          ctx.save();
          ctx.globalAlpha = a;
          text('EP.03', 840, 58, MINT, 540, 780);
          text('คืนที่ไม่มีใครหลับ', 960, 88, GOLD, 540, 880);
          line(320, 1024, 760, 1024, 'rgba(255, 203, 86, 0.5)', 4);
          text('เรื่องสมมติ  •  WHAT IF THAILAND', 1100, 38, WHITE, 540, 820);
          ctx.restore();
        }
        break;
      }

      default:
        throw new Error('Unknown EP002 R03 shotId: ' + shotId);
    }

    return { contacts, qa };
  }

  window.EP002R03Stage = {
    async init(shotId, scaleOut = 1.0) {
      const root = document.getElementById('root');
      root.style.transform = `scale(${scaleOut})`;
      const canvas = document.getElementById('stage');
      ctx = canvas.getContext('2d');
      await F3Wardrobe.ready;
      await document.fonts.ready;
      if (shotId === '__ALL__') {
        const all = Object.values(SHOT_ASSETS).flat();
        await preloadList(all);
      } else {
        await preloadList(SHOT_ASSETS[shotId] || []);
      }
      return true;
    },
    renderFrame(shotId, localFrame, totalFrames) {
      return renderShot(shotId, localFrame, totalFrames);
    },
    SHOT_ASSETS,
  };
})();
