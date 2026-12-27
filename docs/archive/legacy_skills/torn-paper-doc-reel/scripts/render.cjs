'use strict';

const fs = require('fs');
const path = require('path');
const { spawn } = require('child_process');
function resolveCanvas() {
  const candidates = [
    process.env.CANVAS_MODULE,
    path.resolve(process.cwd(), '../_shared/node_modules/@napi-rs/canvas'),
    path.resolve(__dirname, '../../../../reels/_shared/node_modules/@napi-rs/canvas'),
    path.resolve(__dirname, '../../../../../../reels/_shared/node_modules/@napi-rs/canvas'),
    '@napi-rs/canvas',
  ].filter(Boolean);
  for (const c of candidates) {
    try { return require(c); } catch (_) {}
  }
  throw new Error('Could not resolve @napi-rs/canvas. Set CANVAS_MODULE or install @napi-rs/canvas.');
}
const { createCanvas, GlobalFonts, loadImage } = resolveCanvas();

const W = Number(process.env.WIDTH || 720);
const H = Number(process.env.HEIGHT || 1280);
const S = W / 720;
const WATERMARK = process.env.WATERMARK !== undefined ? process.env.WATERMARK : '';
const FADE_FRAMES = 10;

// Register bundled Noto Sans Thai font if available
const fontCandidates = [
  path.resolve(__dirname, '../assets/noto-thai.ttf'),
  path.resolve(__dirname, '../../../../reels/_shared/noto-thai.ttf'),
  path.resolve(process.cwd(), 'noto-thai.ttf'),
];
for (const fp of fontCandidates) {
  if (fs.existsSync(fp)) {
    GlobalFonts.registerFromPath(fp, 'NotoThai');
    break;
  }
}

const FONT = 'NotoThai, "Noto Sans Thai", "Helvetica Neue", Arial, sans-serif';
const SERIF_FONT = 'Georgia, "Times New Roman", serif';

function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
function easeOutCubic(x) { const t = clamp(x, 0, 1); return 1 - Math.pow(1 - t, 3); }
function easeOutBack(x) {
  const t = clamp(x, 0, 1);
  const c1 = 1.45, c3 = c1 + 1;
  return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2);
}

function roundRectPath(ctx, x, y, w, h, r) {
  const rr = Math.min(r, w / 2, h / 2);
  ctx.beginPath();
  ctx.moveTo(x + rr, y);
  ctx.arcTo(x + w, y, x + w, y + h, rr);
  ctx.arcTo(x + w, y + h, x, y + h, rr);
  ctx.arcTo(x, y + h, x, y, rr);
  ctx.arcTo(x, y, x + w, y, rr);
  ctx.closePath();
}

// Deterministic organic torn-paper polygon around rectangle (x, y, w, h)
function buildTornPaperPoints(x, y, w, h, amp, step, seed) {
  const pts = [];
  const noise = (u, side) => {
    const a = seed * 13.7 + side * 41.3;
    return (
      Math.sin(u * 0.21 + a) * 0.50 +
      Math.sin(u * 0.53 + a * 1.7) * 0.32 +
      Math.cos(u * 1.13 + a * 2.3) * 0.18
    ) * amp;
  };
  // Top edge (left -> right)
  for (let px = 0; px <= w; px += step) {
    pts.push([x + px, y + noise(px, 1)]);
  }
  // Right edge (top -> bottom)
  for (let py = step; py <= h; py += step) {
    pts.push([x + w + noise(py, 2), y + py]);
  }
  // Bottom edge (right -> left)
  for (let px = w - step; px >= 0; px -= step) {
    pts.push([x + px, y + h + noise(px, 3)]);
  }
  // Left edge (bottom -> top)
  for (let py = h - step; py >= step; py -= step) {
    pts.push([x + noise(py, 4), y + py]);
  }
  return pts;
}

function tracePoints(ctx, pts) {
  ctx.beginPath();
  ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.closePath();
}

// Pre-render the dark tilted vintage newsprint backdrop once for zero-flicker speed
function createNewsprintBackdrop() {
  const bg = createCanvas(W, H);
  const c = bg.getContext('2d');
  c.fillStyle = '#0B0D0F';
  c.fillRect(0, 0, W, H);

  const words = [
    'market', 'growth', 'report', 'figures', 'company', 'trade', 'factory', 'century',
    'weekly', 'daily', 'price', 'column', 'public', 'paper', 'capital', 'margin',
    'brand', 'design', 'global', 'record', 'code', 'notice', 'maker', 'parts', 'small',
    'world', 'print', 'news', 'share', 'sales', 'profit', 'store', 'supply', 'index',
  ];

  c.save();
  c.translate(W * 0.5, H * 0.5);
  c.rotate(-0.105); // ~ -6 degrees editorial tilt
  c.translate(-W * 0.72, -H * 0.65);

  const colW = 315 * S;
  const cols = 4;
  let wIdx = 0;

  for (let col = 0; col < cols; col++) {
    const cx = col * (colW + 28 * S);
    let cy = 20 * S + (col % 2) * 35 * S;

    // Subtle column headline
    c.font = `bold ${28 * S}px ${SERIF_FONT}`;
    c.fillStyle = 'rgba(210, 214, 220, 0.085)';
    const heads = ['world market', 'growth code', 'factory century', 'trade ledger'];
    c.fillText(heads[col % heads.length], cx, cy);
    cy += 34 * S;

    c.font = `600 ${16.5 * S}px ${SERIF_FONT}`;
    while (cy < H * 1.45) {
      let line = '';
      for (let k = 0; k < 5; k++) {
        line += words[(wIdx + col * 7) % words.length] + ' ';
        wIdx += 3;
      }
      c.fillStyle = (cy % 110 < 18) ? 'rgba(220,224,230,0.09)' : 'rgba(185,190,198,0.068)';
      c.fillText(line.trim(), cx, cy);
      cy += 23 * S;
    }
  }
  c.restore();

  // Diagonal soft editorial light beam
  const beam = c.createLinearGradient(0, 0, W, H);
  beam.addColorStop(0.0, 'rgba(0,0,0,0.48)');
  beam.addColorStop(0.32, 'rgba(255,255,255,0.03)');
  beam.addColorStop(0.55, 'rgba(255,255,255,0.05)');
  beam.addColorStop(0.85, 'rgba(0,0,0,0.42)');
  beam.addColorStop(1.0, 'rgba(0,0,0,0.68)');
  c.fillStyle = beam;
  c.fillRect(0, 0, W, H);

  // Radial vignette focusing attention on center torn-paper stage
  const vig = c.createRadialGradient(W * 0.5, H * 0.43, W * 0.12, W * 0.5, H * 0.45, H * 0.68);
  vig.addColorStop(0, 'rgba(0,0,0,0.0)');
  vig.addColorStop(0.62, 'rgba(0,0,0,0.22)');
  vig.addColorStop(1.0, 'rgba(0,0,0,0.62)');
  c.fillStyle = vig;
  c.fillRect(0, 0, W, H);

  return bg;
}

// Convert loaded image once into crisp high-contrast monochrome B&W canvas
function makeGrayscaleCanvas(img) {
  const cw = img.width;
  const ch = img.height;
  const cv = createCanvas(cw, ch);
  const c = cv.getContext('2d');
  c.drawImage(img, 0, 0);
  const imd = c.getImageData(0, 0, cw, ch);
  const d = imd.data;
  for (let i = 0; i < d.length; i += 4) {
    let g = 0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2];
    // Editorial documentary contrast curve
    g = clamp((g - 128) * 1.18 + 124, 0, 255);
    d[i] = d[i + 1] = d[i + 2] = g;
  }
  c.putImageData(imd, 0, 0);
  return cv;
}

function drawCoverImage(ctx, img, x, y, w, h, zoom = 1.0, panX = 0, panY = 0) {
  const ir = img.width / img.height;
  const br = w / h;
  let dw, dh;
  if (ir > br) {
    dh = h * zoom;
    dw = dh * ir;
  } else {
    dw = w * zoom;
    dh = dw / ir;
  }
  const dx = x + (w - dw) * 0.5 + panX * S;
  const dy = y + (h - dh) * 0.5 + panY * S;
  ctx.drawImage(img, dx, dy, dw, dh);
}

function drawBoardTexture(ctx, sx, sy, sw, sh, tone) {
  if (tone === 'amber') {
    const g = ctx.createLinearGradient(sx, sy, sx + sw, sy + sh);
    g.addColorStop(0, '#4E3F2B');
    g.addColorStop(0.55, '#413424');
    g.addColorStop(1, '#362B1D');
    ctx.fillStyle = g;
  } else {
    const g = ctx.createLinearGradient(sx, sy, sx + sw, sy + sh);
    g.addColorStop(0, '#2C3136');
    g.addColorStop(0.55, '#22262A');
    g.addColorStop(1, '#1A1E22');
    ctx.fillStyle = g;
  }
  ctx.fillRect(sx - 12 * S, sy - 12 * S, sw + 24 * S, sh + 24 * S);

  // Subtle folded paper diagonal creases like reference chalkboard/matte paper
  ctx.save();
  ctx.strokeStyle = 'rgba(255,255,255,0.032)';
  ctx.lineWidth = 1.5 * S;
  ctx.beginPath();
  ctx.moveTo(sx + sw * 0.18, sy);
  ctx.lineTo(sx + sw * 0.96, sy + sh * 0.58);
  ctx.moveTo(sx + sw * 0.62, sy + sh * 0.35);
  ctx.lineTo(sx + sw * 0.25, sy + sh);
  ctx.stroke();
  ctx.restore();
}

function drawTornStage(ctx, sx, sy, sw, sh, seed, tone, drawInnerFn) {
  const outerPts = buildTornPaperPoints(sx - 5.5 * S, sy - 5.5 * S, sw + 11 * S, sh + 11 * S, 4.8 * S, 13 * S, seed);
  const innerPts = buildTornPaperPoints(sx, sy, sw, sh, 4.2 * S, 13 * S, seed);

  // Outer drop shadow + white torn paper edge
  ctx.save();
  ctx.shadowColor = 'rgba(0,0,0,0.72)';
  ctx.shadowBlur = 24 * S;
  ctx.shadowOffsetY = 8 * S;
  tracePoints(ctx, outerPts);
  ctx.fillStyle = '#F3F2EC';
  ctx.fill();
  ctx.restore();

  // Inner clipped stage
  ctx.save();
  tracePoints(ctx, innerPts);
  ctx.clip();
  if (tone !== 'photo') {
    drawBoardTexture(ctx, sx, sy, sw, sh, tone);
  }
  drawInnerFn();
  ctx.restore();
}

function drawWrappedText(ctx, text, cx, y, maxW, lineH, align = 'center') {
  const words = text.split(' ');
  const lines = [];
  let cur = '';
  for (const w of words) {
    const test = cur ? cur + ' ' + w : w;
    if (ctx.measureText(test).width > maxW) {
      if (cur) {
        lines.push(cur);
        cur = '';
      }
      // If a single token (common in Thai) still exceeds maxW, split gracefully by characters
      if (ctx.measureText(w).width > maxW) {
        let part = '';
        for (const ch of Array.from(w)) {
          if (ctx.measureText(part + ch).width > maxW && part) {
            lines.push(part);
            part = ch;
          } else {
            part += ch;
          }
        }
        cur = part;
      } else {
        cur = w;
      }
    } else {
      cur = test;
    }
  }
  if (cur) lines.push(cur);
  ctx.textAlign = align;
  lines.forEach((ln, i) => ctx.fillText(ln, cx, y + i * lineH));
  return lines.length;
}

function drawPill(ctx, cx, cy, text, opts = {}) {
  const fontSize = (opts.fontSize || 24) * S;
  const padX = (opts.padX || 22) * S;
  const h = (opts.height || 44) * S;
  const bg = opts.bg || '#F4F1E8';
  const fg = opts.fg || '#17191C';
  const radius = (opts.radius || 10) * S;

  ctx.save();
  ctx.font = `700 ${fontSize}px ${FONT}`;
  const tw = ctx.measureText(text).width;
  const pw = Math.min(opts.maxW ? opts.maxW * S : 560 * S, tw + padX * 2);
  ctx.shadowColor = 'rgba(0,0,0,0.35)';
  ctx.shadowBlur = 10 * S;
  ctx.shadowOffsetY = 4 * S;
  roundRectPath(ctx, cx - pw / 2, cy - h / 2, pw, h, radius);
  ctx.fillStyle = bg;
  ctx.fill();
  ctx.shadowColor = 'transparent';
  ctx.fillStyle = fg;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, cx, cy + 1 * S);
  ctx.restore();
}

// ---- SCENE TEMPLATES ----

function renderBigNumber(ctx, sc, sx, sy, sw, sh, lt, ld) {
  const cx = sx + sw / 2;
  const pHead = easeOutCubic(lt / 0.35);
  const pNum = easeOutBack((lt - 0.18) / 0.42);
  const pSub = easeOutCubic((lt - 0.55) / 0.40);

  // Top brand/subject badge
  if (sc.badge) {
    ctx.save();
    ctx.globalAlpha = pHead;
    const bw = 270 * S, bh = 86 * S;
    ctx.shadowColor = 'rgba(0,0,0,0.35)';
    ctx.shadowBlur = 14 * S;
    roundRectPath(ctx, cx - bw / 2, sy + 32 * S, bw, bh, 14 * S);
    ctx.fillStyle = '#FFFFFF';
    ctx.fill();
    ctx.lineWidth = 4 * S;
    ctx.strokeStyle = sc.accent || '#D62828';
    ctx.stroke();
    ctx.shadowColor = 'transparent';
    ctx.fillStyle = sc.accent || '#D62828';
    ctx.font = `900 ${42 * S}px ${FONT}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(sc.badge, cx, sy + 32 * S + bh / 2 + 1 * S);
    ctx.restore();
  }

  // Context eyebrow below badge
  if (sc.eyebrow) {
    ctx.save();
    ctx.globalAlpha = pHead;
    ctx.fillStyle = '#F5F2EB';
    ctx.font = `700 ${26 * S}px ${FONT}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(sc.eyebrow, cx, sy + 150 * S);
    ctx.restore();
  }

  // Torn yellow cutout strip (signature visual from f_014s.jpg)
  ctx.save();
  const scale = 0.82 + 0.18 * pNum;
  const stripW = 470 * S, stripH = 118 * S;
  const stripCx = cx;
  const stripCy = sy + 266 * S;
  ctx.translate(stripCx, stripCy);
  ctx.scale(scale, scale);
  ctx.rotate(-0.015);
  const pts = buildTornPaperPoints(-stripW / 2, -stripH / 2, stripW, stripH, 4.2 * S, 14 * S, 77);
  ctx.shadowColor = 'rgba(0,0,0,0.45)';
  ctx.shadowBlur = 16 * S;
  ctx.shadowOffsetY = 7 * S;
  tracePoints(ctx, pts);
  ctx.fillStyle = '#F4C438';
  ctx.fill();
  ctx.lineWidth = 2.5 * S;
  ctx.strokeStyle = '#FFF5D1';
  ctx.stroke();
  ctx.shadowColor = 'transparent';

  ctx.fillStyle = '#15171A';
  ctx.font = `900 ${(sc.heroFontSize || 58) * S}px ${FONT}`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(sc.bigValue || '', 0, 2 * S);
  ctx.restore();

  // Unit line + secondary alert card
  ctx.save();
  ctx.globalAlpha = pSub;
  if (sc.unit) {
    ctx.fillStyle = '#F0E6CE';
    ctx.font = `700 ${28 * S}px ${FONT}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(sc.unit, cx, sy + 365 * S);
  }
  if (sc.callout) {
    drawPill(ctx, cx, sy + 448 * S, sc.callout, {
      bg: '#231D16',
      fg: '#F6C93E',
      fontSize: 24,
      height: 56,
      padX: 28,
      radius: 12,
    });
  }
  ctx.restore();
}

function renderDonutHero(ctx, sc, sx, sy, sw, sh, lt, ld) {
  const cx = sx + sw / 2;
  const pTitle = easeOutCubic(lt / 0.35);

  ctx.save();
  ctx.globalAlpha = pTitle;
  ctx.fillStyle = '#FFFFFF';
  ctx.font = `800 ${29 * S}px ${FONT}`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(sc.heading || '', cx, sy + 52 * S);
  if (sc.subPill) {
    drawPill(ctx, cx, sy + 108 * S, sc.subPill, { bg: '#F4F4F0', fg: '#16181B', fontSize: 22, height: 42, padX: 22 });
  }
  ctx.restore();

  const rings = sc.rings || [];
  const count = rings.length;
  rings.forEach((rg, idx) => {
    const startT = 0.25 + idx * 0.45;
    const prog = easeOutCubic((lt - startT) / 0.9);
    const rx = count === 1 ? cx : sx + sw * (idx === 0 ? 0.29 : 0.71);
    const ry = sy + 286 * S;
    const rad = (count === 1 ? 102 : 84) * S;
    const thick = (count === 1 ? 30 : 25) * S;

    // Track ring
    ctx.save();
    ctx.beginPath();
    ctx.arc(rx, ry, rad, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(255,255,255,0.13)';
    ctx.lineWidth = thick;
    ctx.stroke();

    // Animated value arc
    const frac = clamp(rg.ratio || 0.75, 0.05, 1.0) * prog;
    ctx.beginPath();
    ctx.arc(rx, ry, rad, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * frac);
    ctx.strokeStyle = rg.color || (idx === 0 ? '#2FA36E' : '#E8B838');
    ctx.lineWidth = thick;
    ctx.lineCap = 'round';
    ctx.stroke();

    // Center bold figure
    ctx.fillStyle = '#FFFFFF';
    ctx.font = `900 ${(count === 1 ? 44 : 34) * S}px ${FONT}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(rg.value || '', rx, ry + 1 * S);

    // Label beneath ring
    ctx.fillStyle = '#D7DCE2';
    ctx.font = `700 ${20 * S}px ${FONT}`;
    ctx.fillText(rg.label || '', rx, ry + rad + 34 * S);
    ctx.restore();
  });

  // Bottom golden highlight banner
  if (sc.bottomPill) {
    const pBot = easeOutCubic((lt - 1.1) / 0.45);
    ctx.save();
    ctx.globalAlpha = pBot;
    drawPill(ctx, cx, sy + 472 * S, sc.bottomPill, {
      bg: '#F4C438',
      fg: '#15171A',
      fontSize: 23,
      height: 52,
      padX: 24,
      radius: 12,
    });
    ctx.restore();
  }
}

function renderChapterSticky(ctx, sc, sx, sy, sw, sh, lt, ld) {
  const cx = sx + sw / 2;
  const pNote = easeOutBack(lt / 0.48);
  const pLine1 = easeOutCubic((lt - 0.35) / 0.38);
  const pLine2 = easeOutCubic((lt - 0.58) / 0.38);

  // Tilted yellow sticky note (exact signature from f_045s / overview!)
  ctx.save();
  const noteSize = 152 * S;
  ctx.translate(cx, sy + 168 * S);
  ctx.scale(0.65 + 0.35 * pNote, 0.65 + 0.35 * pNote);
  ctx.rotate(-0.06);
  ctx.shadowColor = 'rgba(0,0,0,0.45)';
  ctx.shadowBlur = 18 * S;
  ctx.shadowOffsetY = 10 * S;
  roundRectPath(ctx, -noteSize / 2, -noteSize / 2, noteSize, noteSize, 6 * S);
  ctx.fillStyle = '#F5C63C';
  ctx.fill();
  ctx.shadowColor = 'transparent';

  // Subtle darker top adhesive bar on sticky note
  ctx.fillStyle = 'rgba(0,0,0,0.06)';
  ctx.fillRect(-noteSize / 2, -noteSize / 2, noteSize, 26 * S);

  ctx.fillStyle = '#201B12';
  ctx.font = `700 ${24 * S}px ${FONT}`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(sc.chapterLabel || 'บทที่', 0, -32 * S);

  ctx.font = `900 ${64 * S}px ${FONT}`;
  ctx.fillText(String(sc.chapterNum || '1'), 0, 22 * S);
  ctx.restore();

  // Stacked white torn-tape title strips
  const lines = sc.titleLines || [];
  lines.forEach((ln, i) => {
    const p = i === 0 ? pLine1 : pLine2;
    ctx.save();
    ctx.globalAlpha = p;
    const yPos = sy + (322 + i * 78) * S + (1 - p) * 18 * S;
    ctx.font = `900 ${34 * S}px ${FONT}`;
    const tw = ctx.measureText(ln).width;
    const pw = Math.min(sw - 56 * S, tw + 52 * S);
    const ph = 62 * S;
    const pts = buildTornPaperPoints(cx - pw / 2, yPos - ph / 2, pw, ph, 2.8 * S, 14 * S, 31 + i * 19);
    ctx.shadowColor = 'rgba(0,0,0,0.38)';
    ctx.shadowBlur = 12 * S;
    ctx.shadowOffsetY = 5 * S;
    tracePoints(ctx, pts);
    ctx.fillStyle = '#F4F3EE';
    ctx.fill();
    ctx.shadowColor = 'transparent';

    ctx.fillStyle = '#181A1D';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(ln, cx, yPos + 1 * S);
    ctx.restore();
  });
}

function renderChecklistCards(ctx, sc, sx, sy, sw, sh, lt, ld) {
  const cx = sx + sw / 2;
  const pHead = easeOutCubic(lt / 0.35);

  ctx.save();
  ctx.globalAlpha = pHead;
  if (sc.topPill) {
    drawPill(ctx, cx, sy + 58 * S, sc.topPill, {
      bg: '#F4C438',
      fg: '#17191C',
      fontSize: 23,
      height: 44,
      padX: 24,
      radius: 10,
    });
  }
  ctx.restore();

  const items = sc.items || [];
  const startY = sy + 114 * S;
  const gap = 16 * S;
  const cardH = Math.min(88 * S, (sh - 144 * S - gap * (items.length - 1)) / Math.max(1, items.length));
  const cardW = sw - 68 * S;
  const stepDelay = Math.min(1.6, Math.max(0.75, (ld * 0.72) / Math.max(1, items.length)));

  items.forEach((it, idx) => {
    const p = easeOutCubic((lt - (0.2 + idx * stepDelay)) / 0.36);
    if (p <= 0.01) return;
    const cy = startY + idx * (cardH + gap);
    const dx = (1 - p) * -28 * S;
    ctx.save();
    ctx.globalAlpha = p;
    ctx.shadowColor = 'rgba(0,0,0,0.34)';
    ctx.shadowBlur = 12 * S;
    ctx.shadowOffsetY = 4 * S;
    roundRectPath(ctx, cx - cardW / 2 + dx, cy, cardW, cardH, 12 * S);
    ctx.fillStyle = it.highlight ? '#F5C63C' : '#F4F3EE';
    ctx.fill();
    ctx.shadowColor = 'transparent';

    // Icon badge (✕ red or ✓ green)
    const iconBox = 44 * S;
    const ix = cx - cardW / 2 + dx + 18 * S;
    const iy = cy + (cardH - iconBox) / 2;
    const isOk = it.status === 'ok';
    roundRectPath(ctx, ix, iy, iconBox, iconBox, 10 * S);
    ctx.fillStyle = isOk ? '#2A9D67' : '#D44242';
    ctx.fill();

    ctx.fillStyle = '#FFFFFF';
    ctx.font = `900 ${27 * S}px ${FONT}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(isOk ? '✓' : '✕', ix + iconBox / 2, iy + iconBox / 2 + 1 * S);

    // Item text (auto-fit inside card width)
    const textX = ix + iconBox + 18 * S;
    const availW = (cx + cardW / 2 + dx) - textX - 18 * S;
    ctx.fillStyle = '#181A1D';
    ctx.font = `800 ${24 * S}px ${FONT}`;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(it.text, textX, cy + cardH / 2 + 1 * S, availW);
    ctx.restore();
  });
}

function renderQuoteDossier(ctx, sc, sx, sy, sw, sh, lt, ld, photoMap) {
  const cx = sx + sw / 2;
  const pTop = easeOutCubic(lt / 0.40);

  // Top row: framed monochrome photo left + quote right
  const pSize = 158 * S;
  const px = sx + 34 * S;
  const py = sy + 32 * S;

  ctx.save();
  ctx.globalAlpha = pTop;
  // White polaroid frame
  ctx.shadowColor = 'rgba(0,0,0,0.45)';
  ctx.shadowBlur = 14 * S;
  roundRectPath(ctx, px, py, pSize, pSize, 10 * S);
  ctx.fillStyle = '#F2F0E8';
  ctx.fill();
  ctx.shadowColor = 'transparent';

  const img = sc.photoKey && photoMap[sc.photoKey];
  if (img) {
    ctx.save();
    roundRectPath(ctx, px + 6 * S, py + 6 * S, pSize - 12 * S, pSize - 12 * S, 6 * S);
    ctx.clip();
    drawCoverImage(ctx, img, px + 6 * S, py + 6 * S, pSize - 12 * S, pSize - 12 * S, 1.04 + 0.04 * (lt / Math.max(1, ld)));
    ctx.restore();
  }

  // Right-side dossier header & quote
  const qx = px + pSize + 24 * S;
  const qw = sw - (qx - sx) - 28 * S;
  if (sc.tag) {
    roundRectPath(ctx, qx, py + 4 * S, Math.min(qw, 260 * S), 34 * S, 8 * S);
    ctx.fillStyle = '#F5C63C';
    ctx.fill();
    ctx.fillStyle = '#17191C';
    ctx.font = `800 ${19 * S}px ${FONT}`;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(sc.tag, qx + 12 * S, py + 21 * S);
  }
  ctx.fillStyle = '#FFFFFF';
  ctx.font = `900 ${26 * S}px ${FONT}`;
  ctx.textBaseline = 'top';
  drawWrappedText(ctx, sc.quote || '', qx, py + 52 * S, qw, 34 * S, 'left');
  if (sc.subQuote) {
    ctx.fillStyle = '#D5D9DF';
    ctx.font = `600 ${20 * S}px ${FONT}`;
    drawWrappedText(ctx, sc.subQuote, qx, py + 126 * S, qw, 26 * S, 'left');
  }
  ctx.restore();

  // Sequential action strips underneath
  const rows = sc.rows || [];
  const startY = py + pSize + 30 * S;
  const rowH = 74 * S;
  const gap = 14 * S;
  const rowW = sw - 68 * S;
  const stepD = Math.min(1.8, Math.max(0.8, (ld * 0.65) / Math.max(1, rows.length)));

  rows.forEach((rw, idx) => {
    const p = easeOutCubic((lt - (0.45 + idx * stepD)) / 0.36);
    if (p <= 0.01) return;
    const ry = startY + idx * (rowH + gap) + (1 - p) * 14 * S;
    ctx.save();
    ctx.globalAlpha = p;
    roundRectPath(ctx, cx - rowW / 2, ry, rowW, rowH, 12 * S);
    ctx.fillStyle = idx === rows.length - 1 ? '#F5C63C' : '#F4F3EE';
    ctx.fill();

    // Checkmark circle
    const r = 17 * S;
    const icx = cx - rowW / 2 + 34 * S;
    const icy = ry + rowH / 2;
    ctx.beginPath();
    ctx.arc(icx, icy, r, 0, Math.PI * 2);
    ctx.fillStyle = idx === rows.length - 1 ? '#181A1D' : '#2A9D67';
    ctx.fill();
    ctx.fillStyle = '#FFFFFF';
    ctx.font = `900 ${20 * S}px ${FONT}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('✓', icx, icy + 1 * S);

    const textX = icx + r + 16 * S;
    const availW = (cx + rowW / 2) - textX - 18 * S;
    ctx.fillStyle = '#181A1D';
    ctx.font = `800 ${22.5 * S}px ${FONT}`;
    ctx.textAlign = 'left';
    ctx.fillText(rw, textX, icy + 1 * S, availW);
    ctx.restore();
  });
}

function renderBarCompare(ctx, sc, sx, sy, sw, sh, lt, ld) {
  const cx = sx + sw / 2;
  const pHead = easeOutCubic(lt / 0.35);

  ctx.save();
  ctx.globalAlpha = pHead;
  ctx.fillStyle = '#FFFFFF';
  ctx.font = `800 ${27 * S}px ${FONT}`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(sc.heading || '', cx, sy + 54 * S);
  ctx.restore();

  const bars = sc.bars || [];
  const maxVal = Math.max(...bars.map(b => b.value), 1);
  const baseY = sy + sh - 92 * S;
  const maxBarH = 290 * S;
  const barW = 128 * S;
  const spacing = 225 * S;
  const startX = cx - ((bars.length - 1) * spacing) / 2;

  // Baseline axis
  ctx.save();
  ctx.strokeStyle = 'rgba(255,255,255,0.22)';
  ctx.lineWidth = 2.5 * S;
  ctx.beginPath();
  ctx.moveTo(sx + 56 * S, baseY);
  ctx.lineTo(sx + sw - 56 * S, baseY);
  ctx.stroke();
  ctx.restore();

  bars.forEach((b, idx) => {
    const prog = easeOutCubic((lt - (0.3 + idx * 0.55)) / 0.75);
    const bh = Math.max(24 * S, (b.value / maxVal) * maxBarH * prog);
    const bx = startX + idx * spacing - barW / 2;
    const by = baseY - bh;

    ctx.save();
    roundRectPath(ctx, bx, by, barW, bh, 10 * S);
    ctx.fillStyle = b.color || (idx === bars.length - 1 ? '#F4C438' : '#6A7582');
    ctx.fill();

    // Value label above bar
    ctx.globalAlpha = prog;
    ctx.fillStyle = idx === bars.length - 1 ? '#F6D158' : '#E2E6EC';
    ctx.font = `900 ${28 * S}px ${FONT}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'bottom';
    ctx.fillText(b.display || String(b.value), bx + barW / 2, by - 12 * S);

    // Axis label below bar
    ctx.fillStyle = '#DCE0E6';
    ctx.font = `700 ${22 * S}px ${FONT}`;
    ctx.textBaseline = 'top';
    ctx.fillText(b.label || '', bx + barW / 2, baseY + 14 * S);
    ctx.restore();
  });

  // Floating growth badge
  if (sc.growthBadge) {
    const pBadge = easeOutBack((lt - 1.15) / 0.42);
    if (pBadge > 0.01) {
      ctx.save();
      const gx = startX;
      const gy = baseY - 196 * S;
      ctx.translate(gx, gy);
      ctx.scale(pBadge, pBadge);
      drawPill(ctx, 0, 0, sc.growthBadge, {
        bg: '#F4C438',
        fg: '#15171A',
        fontSize: 25,
        height: 50,
        padX: 22,
        radius: 10,
      });
      ctx.restore();
    }
  }
}

function renderLessonStack(ctx, sc, sx, sy, sw, sh, lt, ld) {
  const cx = sx + sw / 2;
  const lessons = sc.lessons || [];
  const activeIdx = Math.min(lessons.length - 1, Math.floor((lt / Math.max(1, ld)) * lessons.length));

  // Header
  ctx.save();
  ctx.fillStyle = '#F6C93E';
  ctx.font = `900 ${34 * S}px ${FONT}`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(sc.heading || 'บทเรียนสำคัญ', cx, sy + 54 * S);
  ctx.restore();

  const cardW = sw - 56 * S;
  const cardH = 124 * S;
  const gap = 18 * S;
  const startY = sy + 104 * S;

  lessons.forEach((ls, idx) => {
    const isActive = idx === activeIdx;
    const cy = startY + idx * (cardH + gap);

    ctx.save();
    roundRectPath(ctx, cx - cardW / 2, cy, cardW, cardH, 14 * S);
    ctx.fillStyle = isActive ? 'rgba(136, 108, 42, 0.72)' : 'rgba(54, 45, 34, 0.55)';
    ctx.fill();
    if (isActive) {
      ctx.lineWidth = 2.5 * S;
      ctx.strokeStyle = 'rgba(246, 201, 62, 0.75)';
      ctx.stroke();
    }

    // Left badge pill (ข้อ 1 / Lesson 1)
    const pillW = 86 * S, pillH = 42 * S;
    const px = cx - cardW / 2 + 22 * S;
    const py = cy + (cardH - pillH) / 2;
    roundRectPath(ctx, px, py, pillW, pillH, 10 * S);
    ctx.fillStyle = isActive ? '#F5C63C' : '#9E978B';
    ctx.fill();
    ctx.fillStyle = '#181A1D';
    ctx.font = `900 ${21 * S}px ${FONT}`;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(ls.tag || `ข้อ ${idx + 1}`, px + pillW / 2, py + pillH / 2 + 1 * S);

    // Title & subtitle
    const tx = px + pillW + 22 * S;
    const availW = cardW - (tx - (cx - cardW / 2)) - 22 * S;
    ctx.fillStyle = isActive ? '#FFFFFF' : 'rgba(225, 220, 210, 0.52)';
    ctx.font = `800 ${25 * S}px ${FONT}`;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(ls.title || '', tx, cy + cardH * 0.38, availW);

    ctx.fillStyle = isActive ? '#F2E4C4' : 'rgba(195, 190, 180, 0.42)';
    ctx.font = `600 ${20 * S}px ${FONT}`;
    ctx.fillText(ls.sub || '', tx, cy + cardH * 0.70, availW);
    ctx.restore();
  });
}

// ---- KARAOKE WORD-HIGHLIGHTED SUBTITLE ----
function drawKaraokeSubtitle(ctx, sc, lt, ld) {
  const phrases = sc.captions || [];
  if (!phrases.length) return;

  // Weight each phrase duration by total character count for natural voice sync
  const weights = phrases.map(p => Math.max(4, p.join('').length));
  const totalW = weights.reduce((a, b) => a + b, 0);
  let acc = 0;
  let curPhrase = phrases[phrases.length - 1];
  let phraseFrac = 1.0;

  const progress = clamp(lt / Math.max(0.2, ld), 0, 0.9999);
  for (let i = 0; i < phrases.length; i++) {
    const startF = acc / totalW;
    const endF = (acc + weights[i]) / totalW;
    if (progress >= startF && progress < endF) {
      curPhrase = phrases[i];
      phraseFrac = (progress - startF) / Math.max(0.001, endF - startF);
      break;
    }
    acc += weights[i];
  }

  // Pick which word/chunk is highlighted in signature gold (#F5C542)
  const chunkWeights = curPhrase.map(c => Math.max(2, c.length));
  const cTotal = chunkWeights.reduce((a, b) => a + b, 0);
  let cAcc = 0;
  let activeIdx = curPhrase.length - 1;
  for (let k = 0; k < curPhrase.length; k++) {
    if (phraseFrac < (cAcc + chunkWeights[k]) / cTotal) {
      activeIdx = k;
      break;
    }
    cAcc += chunkWeights[k];
  }

  // Measure and auto-scale font size so 1 concise line always fits comfortably
  let fSize = 40 * S;
  const maxW = W - 72 * S;
  ctx.font = `900 ${fSize}px ${FONT}`;
  const fullText = curPhrase.join('');
  let fullW = ctx.measureText(fullText).width;
  if (fullW > maxW) {
    fSize = fSize * (maxW / fullW);
    ctx.font = `900 ${fSize}px ${FONT}`;
    fullW = ctx.measureText(fullText).width;
  }

  let curX = (W - fullW) / 2;
  const subY = 884 * S;

  ctx.save();
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round';
  ctx.miterLimit = 2;

  for (let k = 0; k < curPhrase.length; k++) {
    const txt = curPhrase[k];
    const cw = ctx.measureText(txt).width;

    // Thick dark outline
    ctx.lineWidth = 10 * S;
    ctx.strokeStyle = '#090B0D';
    ctx.shadowColor = 'rgba(0,0,0,0.85)';
    ctx.shadowBlur = 10 * S;
    ctx.shadowOffsetY = 3 * S;
    ctx.strokeText(txt, curX, subY);

    ctx.shadowColor = 'transparent';
    ctx.fillStyle = (k === activeIdx) ? '#F5C542' : '#FFFFFF';
    ctx.fillText(txt, curX, subY);
    curX += cw;
  }
  ctx.restore();
}

// ---- PERSISTENT LOWER-THIRD TITLE BAR & CREDIT ----
function drawFooterOverlay(ctx, plan, sc) {
  // Right-aligned source / photo credit micro-badge
  if (sc.credit) {
    ctx.save();
    ctx.font = `600 ${14.5 * S}px ${FONT}`;
    const tw = ctx.measureText(sc.credit).width;
    const pw = tw + 20 * S;
    const ph = 26 * S;
    const rx = W - 44 * S - pw;
    const ry = 934 * S;
    roundRectPath(ctx, rx, ry, pw, ph, 5 * S);
    ctx.fillStyle = 'rgba(10, 12, 15, 0.82)';
    ctx.fill();
    ctx.fillStyle = '#E4E7EC';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(sc.credit, rx + 10 * S, ry + ph / 2 + 0.5 * S);
    ctx.restore();
  }

  // Persistent episode title banner (torn dark strip + optional watermark pill on left)
  const barY = 1002 * S;
  const titleText = plan.footerTitle || plan.title || '';

  ctx.save();
  ctx.font = `800 ${25 * S}px ${FONT}`;
  const tw = ctx.measureText(titleText).width;
  const bannerW = Math.min(WATERMARK ? 465 * S : 580 * S, tw + 46 * S);
  const bannerH = 52 * S;
  const bannerCx = WATERMARK ? (W * 0.57) : (W * 0.5);

  const pts = buildTornPaperPoints(bannerCx - bannerW / 2, barY - bannerH / 2, bannerW, bannerH, 2.2 * S, 14 * S, 91);
  ctx.shadowColor = 'rgba(0,0,0,0.72)';
  ctx.shadowBlur = 14 * S;
  ctx.shadowOffsetY = 5 * S;
  tracePoints(ctx, pts);
  ctx.fillStyle = '#1E2226';
  ctx.fill();
  ctx.lineWidth = 1.2 * S;
  ctx.strokeStyle = 'rgba(255,255,255,0.16)';
  ctx.stroke();
  ctx.shadowColor = 'transparent';

  ctx.fillStyle = '#F5F6F8';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(titleText, bannerCx, barY + 1 * S, bannerW - 24 * S);
  ctx.restore();

  // Left brand watermark pill (only when WATERMARK is non-empty)
  if (WATERMARK) {
    ctx.save();
    ctx.font = `800 ${19 * S}px ${FONT}`;
    const ww = ctx.measureText(WATERMARK).width + 26 * S;
    const wh = 42 * S;
    const wx = 44 * S;
    const wy = barY - wh / 2;
    roundRectPath(ctx, wx, wy, ww, wh, 8 * S);
    ctx.fillStyle = '#14171A';
    ctx.fill();
    // Signature editorial red accent underline
    ctx.fillStyle = '#D93B3B';
    ctx.fillRect(wx + 8 * S, wy + wh - 4.5 * S, ww - 16 * S, 3.5 * S);
    ctx.fillStyle = '#FFFFFF';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(WATERMARK, wx + ww / 2, barY - 1 * S);
    ctx.restore();
  }
}

function drawSceneContent(ctx, plan, scIdx, lt, ld, photoMap) {
  const sc = plan.scenes[scIdx];
  const sx = 50 * S;
  const sy = 236 * S;
  const sw = 620 * S;
  const sh = 548 * S;
  const seed = (scIdx + 1) * 17 + (plan.id || 1) * 3;

  if (sc.type === 'bw_photo') {
    const img = sc.photoKey && photoMap[sc.photoKey];
    drawTornStage(ctx, sx, sy, sw, sh, seed, 'photo', () => {
      ctx.fillStyle = '#1A1D20';
      ctx.fillRect(sx, sy, sw, sh);
      if (img) {
        const z = 1.0 + 0.065 * (lt / Math.max(1, ld));
        const px = -8 * (lt / Math.max(1, ld));
        drawCoverImage(ctx, img, sx, sy, sw, sh, z, px, 0);
      }
      // Subtle top/bottom vignette inside photo
      const vg = ctx.createLinearGradient(sx, sy, sx, sy + sh);
      vg.addColorStop(0, 'rgba(0,0,0,0.28)');
      vg.addColorStop(0.25, 'rgba(0,0,0,0.0)');
      vg.addColorStop(0.75, 'rgba(0,0,0,0.0)');
      vg.addColorStop(1, 'rgba(0,0,0,0.42)');
      ctx.fillStyle = vg;
      ctx.fillRect(sx, sy, sw, sh);
    });

    // Optional cream rounded pill right below the torn edge (signature from f_260s.jpg)
    if (sc.photoPill) {
      const pPill = easeOutCubic((lt - 0.15) / 0.35);
      ctx.save();
      ctx.globalAlpha = pPill;
      drawPill(ctx, W / 2, sy + sh + 28 * S, sc.photoPill, {
        bg: '#F7F1E1',
        fg: '#17191C',
        fontSize: 22,
        height: 44,
        padX: 24,
        radius: 12,
        maxW: 610,
      });
      ctx.restore();
    }
  } else {
    const tone = (sc.type === 'big_number' || sc.type === 'lesson_stack') ? 'amber' : 'slate';
    drawTornStage(ctx, sx, sy, sw, sh, seed, tone, () => {
      if (sc.type === 'big_number') renderBigNumber(ctx, sc, sx, sy, sw, sh, lt, ld);
      else if (sc.type === 'donut_hero') renderDonutHero(ctx, sc, sx, sy, sw, sh, lt, ld);
      else if (sc.type === 'chapter_sticky') renderChapterSticky(ctx, sc, sx, sy, sw, sh, lt, ld);
      else if (sc.type === 'checklist_cards') renderChecklistCards(ctx, sc, sx, sy, sw, sh, lt, ld);
      else if (sc.type === 'quote_dossier') renderQuoteDossier(ctx, sc, sx, sy, sw, sh, lt, ld, photoMap);
      else if (sc.type === 'bar_compare') renderBarCompare(ctx, sc, sx, sy, sw, sh, lt, ld);
      else if (sc.type === 'lesson_stack') renderLessonStack(ctx, sc, sx, sy, sw, sh, lt, ld);
    });
  }

  drawKaraokeSubtitle(ctx, sc, lt, ld);
  drawFooterOverlay(ctx, plan, sc);
}

async function main() {
  const epId = Number(process.argv[2] || 1);
  const epDir = path.resolve(process.cwd(), String(epId).padStart(2, '0'));
  const plan = JSON.parse(fs.readFileSync(path.join(epDir, 'plan.json'), 'utf8'));
  const fps = plan.fps || 30;
  const dur = plan.duration;
  const totalFrames = Math.ceil(dur * fps);
  const cuts = plan.cuts;

  // Load and convert real photos to crisp monochrome canvases
  const photoMap = {};
  const photosDir = path.join(epDir, 'photos');
  if (fs.existsSync(photosDir)) {
    for (const f of fs.readdirSync(photosDir)) {
      if (/\.(jpg|jpeg|png|webp)$/i.test(f)) {
        const key = f.replace(/\.[^.]+$/, '');
        const img = await loadImage(path.join(photosDir, f));
        photoMap[key] = makeGrayscaleCanvas(img);
      }
    }
  }

  const bgCanvas = createNewsprintBackdrop();
  const mainCv = createCanvas(W, H);
  const mainCtx = mainCv.getContext('2d');

  // Optional single-frame preview mode (e.g. PREVIEW_OUT=preview.jpg PREVIEW_TIME=20)
  if (process.env.PREVIEW_OUT) {
    const pt = Number(process.env.PREVIEW_TIME || 18);
    let scIdx = 0;
    for (let i = 0; i < plan.scenes.length; i++) {
      if (pt < cuts[i + 1] || i === plan.scenes.length - 1) { scIdx = i; break; }
    }
    const ld = Math.max(0.5, cuts[scIdx + 1] - cuts[scIdx]);
    const lt = Math.max(0, pt - cuts[scIdx]);
    mainCtx.drawImage(bgCanvas, 0, 0);
    drawSceneContent(mainCtx, plan, scIdx, lt, ld, photoMap);
    const outPv = createCanvas(360, 640);
    outPv.getContext('2d').drawImage(mainCv, 0, 0, 360, 640);
    fs.writeFileSync(process.env.PREVIEW_OUT, outPv.toBuffer('image/jpeg', 90));
    console.log(`PREVIEW ${process.env.PREVIEW_OUT} (360x640, scene ${scIdx + 1})`);
    return;
  }

  const prevCv = createCanvas(W, H);
  const prevCtx = prevCv.getContext('2d');
  const nextCv = createCanvas(W, H);
  const nextCtx = nextCv.getContext('2d');

  const outDir = path.resolve(process.cwd(), 'final');
  fs.mkdirSync(outDir, { recursive: true });
  const outMp4 = process.env.OUT_MP4 || path.join(outDir, `${String(epId).padStart(2, '0')}-${plan.slug}.mp4`);

  const voiceWav = path.join(epDir, 'voice.wav');
  const bgWav = path.join(epDir, 'bg.wav');

  // Spawn FFmpeg to ingest raw RGBA frames + mix voice (-15 LUFS) and investigative BGM (-19 dB)
  const ffArgs = [
    '-y', '-loglevel', 'error',
    '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(fps), '-i', 'pipe:0',
    '-i', voiceWav,
    '-i', bgWav,
    '-filter_complex',
    '[1:a]loudnorm=I=-15:TP=-1.5:LRA=8[v];[2:a]volume=0.19[b];[v][b]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.92[a]',
    '-map', '0:v', '-map', '[a]',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000',
    '-movflags', '+faststart', '-shortest',
    outMp4,
  ];
  const ff = spawn('ffmpeg', ffArgs, { stdio: ['pipe', 'inherit', 'inherit'] });

  const frameToScene = (f) => {
    const t = f / fps;
    for (let i = 0; i < plan.scenes.length; i++) {
      if (t < cuts[i + 1] || i === plan.scenes.length - 1) return i;
    }
    return plan.scenes.length - 1;
  };

  for (let f = 0; f < totalFrames; f++) {
    const t = f / fps;
    const scIdx = frameToScene(f);
    const scStart = cuts[scIdx];
    const scEnd = cuts[scIdx + 1];
    const ld = Math.max(0.5, scEnd - scStart);
    const lt = Math.max(0, t - scStart);

    // Draw living dark newsprint backdrop
    mainCtx.drawImage(bgCanvas, 0, 0);
    // Gentle ambient light drift
    const drift = 0.025 + 0.015 * Math.sin(t * 0.45);
    mainCtx.fillStyle = `rgba(255, 248, 232, ${drift.toFixed(4)})`;
    mainCtx.fillRect(0, 0, W, H);

    // Smooth 10-frame cross-dissolve between scenes
    const framesSinceCut = Math.round((t - scStart) * fps);
    if (scIdx > 0 && framesSinceCut < FADE_FRAMES) {
      const alpha = easeOutCubic(framesSinceCut / FADE_FRAMES);
      const prevIdx = scIdx - 1;
      const prevDur = Math.max(0.5, cuts[prevIdx + 1] - cuts[prevIdx]);

      prevCtx.clearRect(0, 0, W, H);
      drawSceneContent(prevCtx, plan, prevIdx, prevDur, prevDur, photoMap);

      nextCtx.clearRect(0, 0, W, H);
      drawSceneContent(nextCtx, plan, scIdx, lt, ld, photoMap);

      mainCtx.save();
      mainCtx.globalAlpha = 1 - alpha;
      mainCtx.drawImage(prevCv, 0, 0);
      mainCtx.globalAlpha = alpha;
      mainCtx.drawImage(nextCv, 0, 0);
      mainCtx.restore();
    } else {
      drawSceneContent(mainCtx, plan, scIdx, lt, ld, photoMap);
    }

    const buf = mainCv.data();
    if (!ff.stdin.write(buf)) {
      await new Promise((res) => ff.stdin.once('drain', res));
    }
  }

  ff.stdin.end();
  await new Promise((res, rej) => ff.on('close', (code) => (code === 0 ? res() : rej(new Error(`ffmpeg exit ${code}`)))));
  console.log(`RENDERED ${outMp4} (${totalFrames} frames, ${dur.toFixed(2)}s)`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
