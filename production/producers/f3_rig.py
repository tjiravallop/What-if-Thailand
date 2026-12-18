"""PRODUCER 1: f3_rig — Deterministic F3Rig + F3Wardrobe + Minimal P7 Crowd renderer."""
from __future__ import annotations

import hashlib
from ..lib.safety import publish_bytes
import base64
import json
import subprocess
from pathlib import Path
from typing import Any

from ..lib.utils import REPO_ROOT, intermediate_ffmpeg_args, resolve_path

_F3_HARNESS_HTML = r"""<!doctype html>
<html lang="th"><head><meta charset="utf-8"><style>
@font-face {
  font-family: 'WitThai';
  src: url('/creative/phase_05/f3_v3/art/Thai.ttf') format('truetype');
}
html, body { margin: 0; padding: 0; background: #0b161e; overflow: hidden; }
canvas { display: block; }
</style></head>
<body>
<canvas id="stage"></canvas>
<script src="/creative/pose_rig/output/f3-rig.js"></script>
<script src="/creative/pose_rig/output/f3-wardrobe.js"></script>
<script>
const R = window.F3Rig;
const W = window.F3Wardrobe;

function mulberry32(seed) {
  let a = (seed >>> 0) || 1;
  return function() {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const lerp = (a, b, t) => a + (b - a) * t;
const smoothstep = (t) => { const c = clamp(t, 0, 1); return c * c * (3 - 2 * c); };

const VALID_EXPRS = new Set(W.expressions);
function safeExpr(expr, isZombie) {
  if (isZombie) return 'infected';
  if (expr && VALID_EXPRS.has(expr)) return expr;
  return 'worry';
}

// Verified crowd pool (diverse outfits excluding special props if needed)
const CROWD_POOL = W.pairs.filter(p => !p.head.startsWith('Z'));

function loadImage(url) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = async () => {
      try { await img.decode(); } catch (_) {}
      resolve(img);
    };
    img.onerror = () => reject(new Error('Failed to load scene image: ' + url));
    img.src = url;
  });
}

// --- SIGNAL PUPPET Procedural Permitted Placeholder Environments ---
function drawBgProcedural(ctx, preset, Ww, Hh, tSec, fIdx, totalFrames, camX, sceneCfg) {
  const u = totalFrames > 1 ? fIdx / (totalFrames - 1) : 0;
  ctx.save();

  if (preset === 'bts_interior') {
    // Sky / moving dusk city outside windows
    const sky = ctx.createLinearGradient(0, 0, 0, Hh * 0.65);
    sky.addColorStop(0, '#102432');
    sky.addColorStop(0.55, '#1f4558');
    sky.addColorStop(1, '#e89855');
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, Ww, Hh);

    // Moving Bangkok skyline silhouettes outside window
    const speed = sceneCfg.train_speed ?? 260;
    const scroll = (tSec * speed) % 600;
    ctx.fillStyle = '#132735';
    for (let i = -1; i < 6; i++) {
      const bx = i * 240 - (scroll % 240);
      const bh = 240 + ((i * 73 + 90) % 180);
      ctx.fillRect(bx, 720 - bh, 190, bh + 180);
      // Warm building windows
      ctx.fillStyle = 'rgba(255, 206, 122, 0.35)';
      for (let wy = 720 - bh + 22; wy < 700; wy += 34) {
        for (let wx = bx + 18; wx < bx + 165; wx += 34) {
          if (((wx + wy) % 3) !== 0) ctx.fillRect(wx, wy, 16, 18);
        }
      }
      ctx.fillStyle = '#132735';
    }

    // Train interior walls & ceiling
    ctx.fillStyle = '#203846';
    ctx.fillRect(0, 0, Ww, 330);
    // Ceiling light strips (fluorescent cyan-white)
    ctx.fillStyle = '#d7f9f5';
    ctx.fillRect(110, 120, 860, 26);
    ctx.fillStyle = 'rgba(84, 232, 220, 0.20)';
    ctx.fillRect(80, 146, 920, 90);

    // Upper route map LED panel
    ctx.fillStyle = '#111d28';
    ctx.fillRect(230, 220, 620, 74);
    ctx.strokeStyle = '#4ee2d4';
    ctx.lineWidth = 3;
    ctx.strokeRect(230, 220, 620, 74);
    ctx.fillStyle = '#7bf5e9';
    ctx.font = "700 26px 'WitThai', sans-serif";
    ctx.textAlign = 'center';
    ctx.fillText(sceneCfg.route_text || 'ASOK  ▶  PHROM PHONG  (อโศก → พร้อมพงษ์)', 540, 266);

    // Lower interior wall below windows
    ctx.fillStyle = '#253d4b';
    ctx.fillRect(0, 790, Ww, 420);
    // Train bench seats (far wall)
    ctx.fillStyle = '#d6973e';
    ctx.fillRect(0, 960, 320, 60);
    ctx.fillRect(760, 960, 320, 60);
    ctx.strokeStyle = '#121923';
    ctx.lineWidth = 5;
    ctx.strokeRect(0, 960, 320, 60);
    ctx.strokeRect(760, 960, 320, 60);

    // Train floor
    const fl = ctx.createLinearGradient(0, 1130, 0, Hh);
    fl.addColorStop(0, '#364d59');
    fl.addColorStop(1, '#182730');
    ctx.fillStyle = fl;
    ctx.fillRect(0, 1130, Ww, Hh - 1130);
    // Yellow door safety threshold
    ctx.fillStyle = '#f2b738';
    ctx.fillRect(320, 1140, 440, 22);

    // Center sliding door bay
    const doorOpen = sceneCfg.door_open
      ? smoothstep(lerp(sceneCfg.door_open[0], sceneCfg.door_open[1], u))
      : 0;
    const gap = doorOpen * 165;
    ctx.fillStyle = '#14232d';
    ctx.fillRect(330, 330, 420, 810);
    if (doorOpen > 0.05) {
      // Station platform visible through open doors
      ctx.fillStyle = '#e7c38a';
      ctx.fillRect(540 - gap, 350, gap * 2, 780);
      ctx.fillStyle = '#244757';
      ctx.fillRect(540 - gap, 350, gap * 2, 130);
    }
    // Left & right sliding doors
    ctx.fillStyle = '#334f5e';
    ctx.fillRect(330 - gap, 330, 210, 810);
    ctx.fillRect(540 + gap, 330, 210, 810);
    ctx.strokeStyle = '#111822';
    ctx.lineWidth = 6;
    ctx.strokeRect(330 - gap, 330, 210, 810);
    ctx.strokeRect(540 + gap, 330, 210, 810);
    // Door windows
    ctx.fillStyle = 'rgba(135, 225, 225, 0.25)';
    ctx.fillRect(356 - gap, 390, 158, 350);
    ctx.fillRect(566 + gap, 390, 158, 350);

    // Side window frames
    ctx.strokeStyle = '#141e29';
    ctx.lineWidth = 10;
    ctx.strokeRect(20, 350, 290, 430);
    ctx.strokeRect(770, 350, 290, 430);

    // Overhead grab rail & hanging straps (mid layer)
    ctx.strokeStyle = '#b9dce0';
    ctx.lineWidth = 10;
    ctx.beginPath(); ctx.moveTo(0, 310); ctx.lineTo(Ww, 310); ctx.stroke();
    for (let sx = 95; sx < Ww; sx += 135) {
      const sway = Math.sin(tSec * 2.2 + sx * 0.02) * (speed > 10 ? 7 : 1.5);
      ctx.strokeStyle = '#d9ecf0';
      ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(sx, 310); ctx.lineTo(sx + sway, 405); ctx.stroke();
      ctx.beginPath(); ctx.arc(sx + sway, 425, 20, 0, Math.PI * 2); ctx.stroke();
    }
  } else if (preset === 'bts_platform_asok' || preset === 'bts_platform_phrom_phong') {
    const isPP = preset === 'bts_platform_phrom_phong';
    const sky = ctx.createLinearGradient(0, 0, 0, 900);
    sky.addColorStop(0, '#13293a');
    sky.addColorStop(0.5, '#2b556b');
    sky.addColorStop(1, '#f4a259');
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, Ww, Hh);

    // City skyline behind elevated platform (parallax)
    const px = -camX * 0.25;
    ctx.fillStyle = '#183040';
    const heights = [360, 480, 310, 520, 410, 460, 350];
    heights.forEach((bh, i) => {
      const bx = px + i * 195 - 60;
      ctx.fillRect(bx, 900 - bh, 175, bh + 120);
      ctx.fillStyle = '#ffbe6633';
      ctx.fillRect(bx + 18, 900 - bh + 28, 130, 12);
      ctx.fillStyle = '#183040';
    });

    // Platform canopy roof
    ctx.fillStyle = '#1a2f3d';
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(Ww, 0); ctx.lineTo(Ww, 310); ctx.lineTo(0, 360); ctx.closePath();
    ctx.fill();
    // Cyan roof rim highlight
    ctx.strokeStyle = '#4ee2d4';
    ctx.lineWidth = 5;
    ctx.beginPath(); ctx.moveTo(0, 360); ctx.lineTo(Ww, 310); ctx.stroke();

    // Station sign hanging board
    ctx.fillStyle = '#102433';
    ctx.fillRect(190, 210, 700, 118);
    ctx.strokeStyle = '#ffbe4f';
    ctx.lineWidth = 4;
    ctx.strokeRect(190, 210, 700, 118);
    ctx.fillStyle = '#fff5dc';
    ctx.font = "800 44px 'WitThai', sans-serif";
    ctx.textAlign = 'center';
    ctx.fillText(isPP ? 'พร้อมพงษ์  ·  PHROM PHONG (E5)' : 'อโศก  ·  ASOK (E4)', 540, 266);
    ctx.fillStyle = '#5cf0e2';
    ctx.font = "700 28px 'WitThai', sans-serif";
    ctx.fillText(sceneCfg.clock_text || (isPP ? '17:50  ·  ชานชาลา 1' : '17:45  ·  ชานชาลา 1'), 540, 308);

    // Optional train arriving/stopped behind platform screen doors
    if (sceneCfg.train_present !== false) {
      const tx = sceneCfg.train_depart_x ? lerp(0, sceneCfg.train_depart_x, smoothstep(u)) : 0;
      ctx.fillStyle = '#cfdbe0';
      ctx.fillRect(tx - 60, 560, Ww + 260, 480);
      ctx.fillStyle = '#1b4769';
      ctx.fillRect(tx - 60, 860, Ww + 260, 44);
      ctx.fillStyle = '#d6452e';
      ctx.fillRect(tx - 60, 904, Ww + 260, 18);
      for (let wx = tx + 30; wx < Ww + 120; wx += 260) {
        ctx.fillStyle = '#1a3240';
        ctx.fillRect(wx, 620, 180, 200);
      }
    }

    // Platform floor
    const pf = ctx.createLinearGradient(0, 1020, 0, Hh);
    pf.addColorStop(0, '#5a6e77');
    pf.addColorStop(1, '#22313b');
    ctx.fillStyle = pf;
    ctx.fillRect(0, 1020, Ww, Hh - 1020);
    // Yellow tactile safety strip
    ctx.fillStyle = '#f5be3d';
    ctx.fillRect(0, 1045, Ww, 28);
    ctx.strokeStyle = '#141a24';
    ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(0, 1045); ctx.lineTo(Ww, 1045); ctx.moveTo(0, 1073); ctx.lineTo(Ww, 1073); ctx.stroke();
  } else if (preset === 'street_d7_chaos') {
    const sky = ctx.createLinearGradient(0, 0, 0, Hh);
    sky.addColorStop(0, '#0a121b');
    sky.addColorStop(0.45, '#1d2d3a');
    sky.addColorStop(0.75, '#592922');
    sky.addColorStop(1, '#131b24');
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, Ww, Hh);

    // Emergency siren pulse
    const pulse = 0.5 + 0.5 * Math.sin(tSec * 9.0);
    ctx.fillStyle = `rgba(240, 62, 46, ${0.14 * pulse})`;
    ctx.fillRect(0, 0, Ww * 0.55, Hh * 0.75);
    ctx.fillStyle = `rgba(68, 232, 224, ${0.14 * (1 - pulse)})`;
    ctx.fillRect(Ww * 0.45, 0, Ww * 0.55, Hh * 0.75);

    // Dark Bangkok high-rises & BTS viaduct silhouette
    ctx.fillStyle = '#0e1721';
    for (let i = 0; i < 7; i++) {
      const bh = 380 + ((i * 113) % 280);
      ctx.fillRect(i * 170 - 30, 1020 - bh, 155, bh + 100);
    }
    // Viaduct beam
    ctx.fillStyle = '#182532';
    ctx.fillRect(0, 690, Ww, 86);
    ctx.strokeStyle = '#48d9cf66';
    ctx.lineWidth = 4;
    ctx.beginPath(); ctx.moveTo(0, 690); ctx.lineTo(Ww, 690); ctx.stroke();

    // Road surface
    ctx.fillStyle = '#1a232d';
    ctx.fillRect(0, 1080, Ww, Hh - 1080);
    ctx.fillStyle = '#e5a93c';
    for (let rx = 40; rx < Ww; rx += 180) ctx.fillRect(rx, 1380, 95, 16);
  } else if (preset === 'office_d1') {
    const bg = ctx.createLinearGradient(0, 0, 0, Hh);
    bg.addColorStop(0, '#172b38');
    bg.addColorStop(0.6, '#274657');
    bg.addColorStop(1, '#192933');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, Ww, Hh);

    // Big Sukhumvit window
    const win = ctx.createLinearGradient(0, 240, 0, 940);
    win.addColorStop(0, '#2a566b');
    win.addColorStop(0.6, '#d98a4e');
    win.addColorStop(1, '#ffd089');
    ctx.fillStyle = win;
    ctx.fillRect(100, 250, 880, 660);
    ctx.strokeStyle = '#121e28';
    ctx.lineWidth = 14;
    ctx.strokeRect(100, 250, 880, 660);
    ctx.beginPath(); ctx.moveTo(540, 250); ctx.lineTo(540, 910); ctx.stroke();

    // Office floor & desks
    ctx.fillStyle = '#2b3d4a';
    ctx.fillRect(0, 1050, Ww, Hh - 1050);
    ctx.fillStyle = '#c89b6a';
    ctx.fillRect(140, 1020, 320, 120);
    ctx.fillRect(620, 1020, 320, 120);
    // Wall clock 17:30
    ctx.fillStyle = '#fff3d6';
    ctx.beginPath(); ctx.arc(930, 175, 48, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#151c26'; ctx.lineWidth = 5; ctx.stroke();
  } else if (preset === 'platform_stairs' || preset === 'street_rush_hour') {
    const sky = ctx.createLinearGradient(0, 0, 0, 1080);
    sky.addColorStop(0, '#162d3d');
    sky.addColorStop(0.55, '#3b6476');
    sky.addColorStop(1, '#f29f54');
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, Ww, Hh);

    ctx.fillStyle = '#1d3444';
    for (let i = 0; i < 6; i++) {
      ctx.fillRect(i * 200 - 20, 520 + (i % 3) * 80, 165, 580);
    }
    // Concourse / walkway floor
    ctx.fillStyle = '#384c58';
    ctx.fillRect(0, 1040, Ww, Hh - 1040);
    // Exit sign
    ctx.fillStyle = '#0e2c26';
    ctx.fillRect(320, 260, 440, 88);
    ctx.strokeStyle = '#53e2d4';
    ctx.lineWidth = 4;
    ctx.strokeRect(320, 260, 440, 88);
    ctx.fillStyle = '#a8fff2';
    ctx.font = "800 34px 'WitThai', sans-serif";
    ctx.textAlign = 'center';
    ctx.fillText(sceneCfg.sign_text || 'ทางออก  EXIT  ↓', 540, 315);
  } else {
    // studio_grid
    const bg = ctx.createRadialGradient(Ww * 0.5, Hh * 0.45, 60, Ww * 0.5, Hh * 0.45, Hh * 0.75);
    bg.addColorStop(0, '#2a4654');
    bg.addColorStop(1, '#0f1e29');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, Ww, Hh);
    ctx.fillStyle = '#192b36';
    ctx.fillRect(0, 1180, Ww, Hh - 1180);
  }
  ctx.restore();
}

function drawFgOcclusionProcedural(ctx, preset, Ww, Hh, camX) {
  ctx.save();
  if (preset === 'bts_interior') {
    // Foreground vertical stainless handrail poles (true foreground occlusion in front of actors!)
    const poles = [185, 895];
    for (const px of poles) {
      const gx = px - camX * 1.18;
      const g = ctx.createLinearGradient(gx - 12, 0, gx + 12, 0);
      g.addColorStop(0, '#1d323e');
      g.addColorStop(0.35, '#d5f6f4');
      g.addColorStop(0.7, '#7ca7b0');
      g.addColorStop(1, '#121d26');
      ctx.fillStyle = g;
      ctx.fillRect(gx - 11, 0, 22, Hh);
    }
  } else if (preset === 'bts_platform_asok' || preset === 'bts_platform_phrom_phong') {
    // Foreground station structural pillar edge on far-left & far-right
    const pxL = 18 - camX * 1.22;
    const pxR = Ww - 64 - camX * 1.22;
    ctx.fillStyle = '#12212c';
    ctx.fillRect(pxL, 0, 56, Hh);
    ctx.fillRect(pxR, 0, 64, Hh);
    ctx.fillStyle = '#4ee2d455';
    ctx.fillRect(pxL + 52, 0, 4, Hh);
    ctx.fillRect(pxR, 0, 4, Hh);
  }
  ctx.restore();
}

// Draw anatomical injury dressings & props in exact rig space matching F3Rig.draw transform
function drawActorAttachments(ctx, m, drawSettings, cfg, tSec) {
  const { x, y, scale = 1, flip = false } = drawSettings;
  ctx.save();
  ctx.translate(x, y);
  ctx.scale(flip ? -scale : scale, scale);

  // Subtle cyan graphic-novel rim glow under feet
  ctx.fillStyle = 'rgba(72, 224, 212, 0.16)';
  ctx.beginPath();
  ctx.ellipse(m.hip.x, 4, 58, 12, 0, 0, Math.PI * 2);
  ctx.fill();

  // Map anatomical side ('left'/'right') to rig arm index (arm[1]=near, arm[0]=far).
  // When facing right (flip=false), near arm is viewer-facing right arm; when flip=true, near arm is left arm.
  const getArmForAnatomical = (side) => {
    if (side === 'left') return flip ? m.arm[1] : m.arm[0];
    return flip ? m.arm[0] : m.arm[1];
  };

  // Locked anatomical injury dressing (INF-001 left_forearm, INF-002 right_hand_dorsum, INF-003 right_upper_arm)
  const inj = cfg.injury_dressing;
  if (inj) {
    ctx.save();
    let p1, p2, fracA = 0.25, fracB = 0.78, wBand = 16;
    if (inj === 'left_forearm') {
      const a = getArmForAnatomical('left');
      p1 = a.elbow; p2 = a.wrist; fracA = 0.2; fracB = 0.8; wBand = 16;
    } else if (inj === 'right_hand_dorsum') {
      const a = getArmForAnatomical('right');
      p1 = a.wrist;
      const dx = a.wrist.x - a.elbow.x, dy = a.wrist.y - a.elbow.y;
      const d = Math.hypot(dx, dy) || 1;
      p2 = { x: a.wrist.x + (dx / d) * 26, y: a.wrist.y + (dy / d) * 26 };
      fracA = 0.0; fracB = 0.9; wBand = 14;
    } else if (inj === 'right_upper_arm') {
      const a = getArmForAnatomical('right');
      p1 = a.shoulder; p2 = a.elbow; fracA = 0.35; fracB = 0.85; wBand = 20;
    }
    if (p1 && p2) {
      const mx = lerp(p1.x, p2.x, (fracA + fracB) * 0.5);
      const my = lerp(p1.y, p2.y, (fracA + fracB) * 0.5);
      const ang = Math.atan2(p2.y - p1.y, p2.x - p1.x);
      const len = Math.hypot(p2.x - p1.x, p2.y - p1.y) * (fracB - fracA);
      ctx.translate(mx, my);
      ctx.rotate(ang);
      ctx.fillStyle = '#fff5e4';
      ctx.strokeStyle = '#161724';
      ctx.lineWidth = 3;
      ctx.fillRect(-len / 2, -wBand / 2, len, wBand);
      ctx.strokeRect(-len / 2, -wBand / 2, len, wBand);
      // Small crimson stain dot on dressing
      ctx.fillStyle = '#a62626';
      ctx.beginPath();
      ctx.ellipse(0, 0, len * 0.22, wBand * 0.28, 0, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  }

  // Props (phone, radio, umbrella, blood_hint)
  const props = cfg.props || [];
  for (const prop of props) {
    if (prop === 'phone_right' || prop === 'phone_left' || prop === 'phone') {
      const side = prop === 'phone_left' ? 'left' : 'right';
      const a = cfg.phoneArm === undefined ? getArmForAnatomical(side) : m.arm[cfg.phoneArm];
      ctx.save();
      ctx.translate(a.wrist.x + 8, a.wrist.y - 12);
      ctx.rotate(-0.35);
      ctx.fillStyle = '#121822';
      ctx.strokeStyle = '#5cf0e2';
      ctx.lineWidth = 2.5;
      ctx.fillRect(-10, -20, 20, 34);
      ctx.strokeRect(-10, -20, 20, 34);
      ctx.fillStyle = '#8ef8ee';
      ctx.fillRect(-7, -16, 14, 24);
      ctx.restore();
    } else if (prop === 'radio') {
      const a = getArmForAnatomical('right');
      ctx.save();
      ctx.translate(a.wrist.x + 6, a.wrist.y - 14);
      ctx.fillStyle = '#1c2029';
      ctx.fillRect(-8, -16, 16, 28);
      ctx.fillStyle = '#ffbe4f';
      ctx.fillRect(-5, -12, 10, 6);
      ctx.fillRect(4, -36, 3, 22);
      ctx.restore();
    } else if (prop === 'blood_hint') {
      // Subtle dark-red collar smudge on Z01 before reveal
      ctx.fillStyle = 'rgba(110, 20, 24, 0.72)';
      ctx.beginPath();
      ctx.ellipse(m.neck.x + 8, m.neck.y + 18, 12, 8, 0.3, 0, Math.PI * 2);
      ctx.fill();
    }
  }

  // Optional lip-sync indicator (proves optional lip sync works cleanly without false ban)
  if (cfg.lip_sync) {
    const open = 2 + 5 * Math.abs(Math.sin(tSec * 14.0));
    ctx.fillStyle = '#2d1218';
    ctx.beginPath();
    ctx.ellipse(m.ear.x + 18, m.ear.y + 14, 6, open, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.restore();
}

window.initShot = async function(cfg) {
  await W.ready;
  await document.fonts.ready;

  const cv = document.getElementById('stage');
  cv.width = cfg.width;
  cv.height = cfg.height;

  // Preload optional scene image layers
  const scene = cfg.params.scene || {};
  const imgs = {};
  for (const k of ['far', 'mid', 'near', 'image', 'extra', 'pole']) {
    if (scene[k + '_url']) imgs[k] = await loadImage(scene[k + '_url']);
  }

  // Bind explicit actors + compile P4 sequences
  const actors = (cfg.params.actors || []).map(a => {
    const bound = W.bind(a.outfit, a.head);
    let seq = null;
    if (a.sequence && !bound.zombie) {
      seq = R.sequence(a.sequence, bound.options);
    }
    return { cfg: a, bound, seq };
  });

  // Build deterministic Minimal P7 crowd if configured
  const crowdActors = [];
  const crowdCfg = cfg.params.crowd;
  if (crowdCfg && crowdCfg.count > 0) {
    const rng = mulberry32(crowdCfg.seed ?? cfg.seed ?? 101);
    const excludeOutfits = new Set(crowdCfg.exclude_outfits || []);
    const pool = CROWD_POOL.filter(p => !excludeOutfits.has(p.outfit));
    const count = crowdCfg.count;
    const xMin = crowdCfg.x_min ?? 90;
    const xMax = crowdCfg.x_max ?? (cfg.width - 90);
    const yMin = crowdCfg.y_min ?? 1240;
    const yMax = crowdCfg.y_max ?? 1680;
    const scaleMin = crowdCfg.scale_min ?? 0.85;
    const scaleMax = crowdCfg.scale_max ?? 1.28;
    const exprs = crowdCfg.expressions || ['worry', 'fear', 'shock'];
    const reactFrame = crowdCfg.react_start_frame ?? Math.floor(cfg.duration_frames * 0.35);
    const threatX = crowdCfg.threat_x ?? (cfg.width * 0.5);

    for (let i = 0; i < count; i++) {
      const pair = pool[Math.floor(rng() * pool.length)];
      const bound = W.bind(pair.outfit, pair.head);
      const laneT = count > 1 ? i / (count - 1) : 0.5;
      const y = lerp(yMin, yMax, clamp(laneT + (rng() - 0.5) * 0.12, 0, 1));
      const depthU = (y - yMin) / Math.max(1, yMax - yMin);
      const scale = lerp(scaleMin, scaleMax, depthU);
      const x = lerp(xMin, xMax, (i + 0.3 + rng() * 0.4) / count);
      const dist = Math.abs(x - threatX);
      const reactDelay = Math.round((dist / cfg.width) * (crowdCfg.wave_spread_frames ?? 24) + rng() * 6);
      const exitDir = crowdCfg.exit_dir === 'away_from_threat'
        ? (x < threatX ? -1 : 1)
        : (crowdCfg.exit_dir === 'left' ? -1 : crowdCfg.exit_dir === 'right' ? 1 : (rng() < 0.5 ? -1 : 1));
      crowdActors.push({
        bound,
        x0: x,
        y,
        scale,
        phase0: rng(),
        rate: 0.78 + rng() * 0.45,
        initFlip: rng() < 0.5,
        exitDir,
        reactAt: reactFrame + reactDelay,
        calmExpr: rng() < 0.5 ? 'worry' : 'smirk',
        panicExpr: exprs[Math.floor(rng() * exprs.length)],
        mode: crowdCfg.mode || 'commute_dense',
        speed: (crowdCfg.exit_speed ?? 210) * (0.8 + rng() * 0.45) * lerp(0.85, 1.15, depthU),
      });
    }
  }

  // Optional authored staging retains the same seeded P7 cast and motion logic.
  if (crowdCfg?.slots) {
    if(crowdCfg.slots.length!==crowdActors.length)throw Error('P7 slot count')
    crowdCfg.slots.forEach(([x0,y,scale],i)=>Object.assign(crowdActors[i],{x0,y,scale}))
  }
  window.__SHOT = { cfg, imgs, actors, crowdActors, cv, ctx: cv.getContext('2d') };
  return { actors: actors.length, crowd: crowdActors.length };
};

// @libraryCamera
window.renderShotFrame = function(frameIdx,drawOnly=false) {
  const { cfg, imgs, actors, crowdActors, cv, ctx } = window.__SHOT;
  const Ww = cv.width, Hh = cv.height;
  const fps = cfg.fps;
  const total = cfg.duration_frames;
  const tSec = frameIdx / fps;
  const u = total > 1 ? frameIdx / (total - 1) : 0;

  // Camera transform
  const cam = cfg.params.camera || {};
  const camEase = cam.ease === 'linear' ? u : smoothstep(u);
  const camX = lerp(cam.x_from ?? 0, cam.x_to ?? 0, camEase);
  const camY = lerp(cam.y_from ?? 0, cam.y_to ?? 0, camEase);
  const zoom = lerp(cam.zoom_from ?? 1.0, cam.zoom_to ?? 1.0, camEase);
  const shake = cam.shake_px ? Math.sin(frameIdx * 2.7) * cam.shake_px : 0;
  const shakeY = cam.shake_px ? Math.cos(frameIdx * 3.1) * cam.shake_px * 0.6 : 0;

  ctx.clearRect(0, 0, Ww, Hh);
  ctx.save();
  const layout = cfg.params.scene?.library
  const view = layout && composeCamera(cam,u,frameIdx,layout)
  if (layout) {
    ctx.translate(540,960)
    ctx.scale(view.zoom,view.zoom)
    ctx.translate(-540-view.x,-960-view.y)
  } else {
    ctx.translate(Ww * 0.5 + shake, Hh * 0.5 + shakeY);
    ctx.scale(zoom, zoom);
    ctx.translate(-Ww * 0.5 - camX, -Hh * 0.5 - camY);
  }

  // 1. Background layers (far + mid or procedural preset)
  const scene = cfg.params.scene || {};
  if (layout) {
    drawPlate(ctx,imgs.far||imgs.image,layout,0,view)
    drawPlate(ctx,imgs.extra,layout,0,view)
    drawPlate(ctx,imgs.mid,layout,1,view)
    ctx.save()
    ctx.translate(-view.pan*layout.travel[0],0)
  } else if (imgs.image) {
    ctx.drawImage(imgs.image, 0, 0, Ww, Hh);
  } else if (imgs.far || imgs.mid) {
    if (imgs.far) ctx.drawImage(imgs.far, -camX * 0.15, 0, Ww, Hh);
    if (imgs.mid) ctx.drawImage(imgs.mid, -camX * 0.5, 0, Ww, Hh);
  } else {
    drawBgProcedural(ctx, scene.preset || 'studio_grid', Ww, Hh, tSec, frameIdx, total, camX, scene);
  }

  // 2. Collect all renderables (explicit actors + P7 crowd) and depth-sort by footY!
  const drawList = [];

  for (const item of actors) {
    const a = item.cfg;
    let m, travelX = 0, expr = a.expression || (item.bound.zombie ? 'infected' : 'worry');
    if (item.seq) {
      const s = item.seq.sample(Math.min(tSec, a.sequence.duration - 1e-4));
      m = s.m;
      travelX = (s.travel || 0) * (a.scale ?? 1.15) * (a.flip ? -1 : 1);
      if (s.emotion && VALID_EXPRS.has(s.emotion)) expr = s.emotion;
    } else {
      const act = a.action || (item.bound.zombie ? 'zWalkDrag' : 'idleBreath');
      const actionMeta = (item.bound.zombie ? R.zombieActions : R.actions)[act];
      const cycleSec = a.cycle_sec || (actionMeta ? actionMeta.seconds : 1.0);
      const phase = ((a.phase ?? 0) + (tSec / Math.max(0.1, cycleSec)) * (a.speed ?? 1.0)) % 1;
      m = item.bound.sample(act, phase < 0 ? phase + 1 : phase);
    }
    if (a.lockStride && m.cycleTravel) {
      const cycle = a.cycle_sec || R.actions[a.action].seconds
      const advance = tSec / cycle * (a.speed ?? 1) * m.cycleTravel
      travelX = advance * (a.scale ?? 1.15) * (a.flip ? -1 : 1)
    }
    const baseX = a.x_to !== undefined ? lerp(a.x ?? 540, a.x_to, smoothstep(u)) : (a.x ?? 540) + (a.vx ?? 0) * tSec;
    const baseY = a.y_to !== undefined ? lerp(a.y ?? 1480, a.y_to, smoothstep(u)) : (a.y ?? 1480);
    const scale = a.scale ?? 1.15;
    const flip = Boolean(a.flip);
    drawList.push({
      footY: baseY,
      draw: () => {
        const settings = { x: baseX + travelX, y: baseY, scale, flip, shadow: a.shadow !== false };
        item.bound.draw(ctx, m, safeExpr(expr, item.bound.zombie), settings);
        drawActorAttachments(ctx, m, settings, a, tSec);
      }
    });
  }

  for (const c of crowdActors) {
    let act = 'idleBreath';
    let expr = c.calmExpr;
    let x = c.x0;
    let flip = c.initFlip;

    if (c.mode === 'panic_scatter' || c.mode === 'platform_evac') {
      if (frameIdx < c.reactAt) {
        act = 'idleBreath';
        expr = c.calmExpr;
      } else if (frameIdx < c.reactAt + 8) {
        act = 'hurtStagger';
        expr = 'shock';
        flip = c.exitDir < 0;
      } else {
        const dt = (frameIdx - (c.reactAt + 8)) / fps;
        act = c.mode === 'platform_evac' ? 'runPanic' : 'run';
        expr = c.panicExpr;
        flip = c.exitDir < 0;
        x = c.x0 + c.exitDir * c.speed * dt;
      }
    } else if (c.mode === 'board_train') {
      act = 'walk';
      expr = c.calmExpr;
      flip = c.exitDir < 0;
      x = c.x0 + c.exitDir * 42 * tSec;
    } else {
      // commute_dense: subtle swaying/breathing commuters
      act = (c.phase0 > 0.72) ? 'phoneCheck' : 'idleBreath';
      if (!R.actions[act]) act = 'idleBreath';
      expr = c.calmExpr;
    }

    const meta = R.actions[act] || R.actions.idleBreath;
    const phase = (c.phase0 + (tSec / Math.max(0.25, meta.seconds)) * c.rate) % 1;
    const m = c.bound.sample(act, phase);
    drawList.push({
      footY: c.y,
      draw: () => {
        c.bound.draw(ctx, m, safeExpr(expr, false), { x, y: c.y, scale: c.scale, flip, shadow: true });
      }
    });
  }

  if (imgs.pole && layout) drawList.push({footY:layout.poleBase,draw:()=>{
    ctx.save()
    ctx.translate(view.pan*layout.travel[0],0)
    drawPlate(ctx,imgs.pole,layout,2,view)
    ctx.restore()
  }})
  drawList.sort((a, b) => a.footY - b.footY);
  for (const d of drawList) d.draw();

  // 3. Foreground occlusion layer (near)
  if (layout) {
    ctx.restore()
    drawPlate(ctx,imgs.near,layout,2,view)
    if (view.wipe !== undefined) {
      ctx.save()
      ctx.setTransform(1,0,0,1,0,0)
      const x = view.wipe
      const strip = ctx.createLinearGradient(x-50,0,x+1130,0)
      strip.addColorStop(0,'#10223100')
      strip.addColorStop(.04,'#162531')
      strip.addColorStop(.07,'#314859')
      strip.addColorStop(.11,'#091522')
      strip.addColorStop(.96,'#091522')
      strip.addColorStop(1,'#09152200')
      ctx.fillStyle=strip
      ctx.fillRect(x-50,0,1180,Hh)
      ctx.restore()
    }
  } else if (imgs.near) {
    ctx.drawImage(imgs.near, -camX * 1.15, 0, Ww, Hh);
  } else {
    drawFgOcclusionProcedural(ctx, scene.preset || 'studio_grid', Ww, Hh, camX);
  }

  // Optional dramatic lighting tint (e.g. cyan rim wash or warm dusk)
  if (scene.tint) {
    ctx.fillStyle = scene.tint;
    ctx.fillRect(0, 0, Ww, Hh);
  }

  ctx.restore();
  if (layout && cam.kind==='occlusion_cut') {
    const x=540+(u-.5)*3000
    ctx.fillStyle='#101828'; ctx.fillRect(x-560,0,1120,1920)
    ctx.fillStyle='#508584'; ctx.fillRect(x+544,0,10,1920)
  }
  if (!drawOnly) return cv.toDataURL('image/png');
};
</script>
</body></html>
"""


CAMERA_JS = REPO_ROOT / "production/full/camera.js"
_F3_HARNESS_HTML = _F3_HARNESS_HTML.replace("// @libraryCamera", CAMERA_JS.read_text(encoding="utf-8"))


def render_f3_rig_shot(
    shot: dict[str, Any],
    manifest: dict[str, Any],
    out_path: Path,
    codec: str,
    browser: Any,
    server: Any,
) -> dict[str, Any]:
    """Render an f3_rig shot deterministically frame-by-frame via lossless PNG pipe into FFmpeg."""
    fps = int(manifest["fps"])
    width, height = manifest["resolution"]
    duration_frames = int(shot["duration_frames"])
    base_dir = Path(manifest["_base_dir"])

    params = json.loads(json.dumps(shot.get("params", {})))
    scene = params.get("scene", {})
    if isinstance(scene, dict):
        for k in ("far", "mid", "near", "image", "extra", "pole"):
            if scene.get(k):
                ap = resolve_path(scene[k], base_dir)
                rel = ap.relative_to(REPO_ROOT).as_posix()
                scene[k + "_url"] = f"/{rel}"

    digest = hashlib.sha256(_F3_HARNESS_HTML.encode()).hexdigest()
    harness_path = REPO_ROOT / "render_cache" / f"_f3_{digest}.html"
    harness_path.parent.mkdir(parents=True, exist_ok=True)
    if not harness_path.exists() or harness_path.read_text(encoding="utf-8") != _F3_HARNESS_HTML:
        publish_bytes(harness_path, _F3_HARNESS_HTML.encode())

    out_path.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "image2pipe",
        "-vcodec",
        "png",
        "-framerate",
        str(fps),
        "-i",
        "-",
        *intermediate_ffmpeg_args(codec, fps, width, height),
        str(out_path),
    ]

    page = browser.new_page(viewport={"width": width, "height": height})
    page_errors: list[str] = []
    page.on("pageerror", lambda exc: page_errors.append(str(exc)))
    failed_reqs: list[str] = []
    page.on("requestfailed", lambda req: failed_reqs.append(f"{req.url}: {req.failure}"))

    try:
        page.goto(f"{server.url}/render_cache/{harness_path.name}", wait_until="networkidle")
        init_info = page.evaluate(
            "(cfg) => window.initShot(cfg)",
            {
                "shot_id": shot["shot_id"],
                "fps": fps,
                "width": width,
                "height": height,
                "duration_frames": duration_frames,
                "seed": shot.get("seed", 0),
                "params": params,
            },
        )
        if page_errors or failed_reqs:
            raise RuntimeError(f"f3_rig init failed: errors={page_errors}, failed_reqs={failed_reqs}")

        proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
        assert proc.stdin is not None
        try:
            for f_idx in range(duration_frames):
                data_url = page.evaluate("(i) => window.renderShotFrame(i)", f_idx)
                proc.stdin.write(base64.b64decode(data_url.split(",", 1)[1]))
        finally:
            proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg failed encoding f3_rig shot {shot['shot_id']} (rc={rc}): {stderr}")
        if page_errors:
            raise RuntimeError(f"f3_rig page errors during render: {page_errors}")
        return {"init_info": init_info}
    finally:
        page.close()
