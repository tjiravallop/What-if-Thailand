/* F3 2D Camera & Scale Helpers (Zero-dependency UMD: Node + Browser)
 * Implements the 5 Core Rules in references/camera_scale.md + T15/T17 proven math.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.F3CameraScale = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  const POSE_CROUCH = Object.freeze({
    idle: 1.0,
    idleBreath: 1.0,
    talk: 1.0,
    freeze: 1.0,
    whip: 1.02,
    walk: 1.0,
    walkBrisk: 1.02,
    walkHeavy: 1.12,
    hurtStagger: 1.15,
    stagger: 1.22,
    run: 1.16,
    runPanic: 1.18,
    flee: 1.18,
    sprint: 1.20,
    chase: 1.28,
    zRunChase: 1.28,
    lunge: 1.26,
  });

  function clamp(v, lo = 0, hi = 1) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function smoothstep(t) {
    const u = clamp(t, 0, 1);
    return u * u * (3 - 2 * u);
  }

  function getPoseCrouch(motion) {
    if (!motion) return 1.0;
    const key = String(motion).replace(/^f3\./, '');
    return POSE_CROUCH[key] ?? 1.0;
  }

  /**
   * Rule 1: 3-layer scale formula = baseScale(y, horizonY) * bgZoom * poseCrouch
   */
  function scaleAtY(y, horizonY, opts = {}) {
    const camRatio = opts.camRatio ?? 0.94;
    const bgZoom = opts.bgZoom ?? 1.0;
    const crouch = opts.poseCrouch ?? getPoseCrouch(opts.motion);
    const minH = opts.minH ?? 80;
    const base = Math.max(minH, (y - horizonY) / camRatio);
    return base * bgZoom * crouch;
  }

  /**
   * Rule 1: Inverse-depth (1/z) scale interpolation for actors moving toward/away from camera.
   */
  function invDepthLerp(h0, h1, t) {
    const u = clamp(t, 0, 1);
    return 1 / ((1 / h0) + ((1 / h1) - (1 / h0)) * u);
  }

  /**
   * Rule 1 (from Pilot T17): 2.5D pinhole projection for deep corridors/trains.
   * Returns [screenX, screenY, scaleFactor].
   */
  function projectPinHole(x, y, d, cfg = {}) {
    const focal = cfg.focal ?? 1040;
    const eye = cfg.eye ?? 350;
    const horizon = cfg.horizon ?? 800;
    const cx = cfg.cx ?? 540;
    const safeD = Math.max(1, d);
    const s = focal / safeD;
    return [cx + x * s, horizon + (eye - y) * s, s];
  }

  /**
   * Rule 4 (from Pilot T15): World-space foot-lock when shifting actor into Lead Room.
   */
  function leadLockX(distance, lead, dir = 1, centerX = 540) {
    return {
      actorX: centerX - dir * lead,
      cameraX: dir * (distance + lead),
    };
  }

  /**
   * Rule 4: Minimum uniform zoom required to prevent black corners when rolling/tilting camera.
   */
  function minZoomForRoll(rollDeg, w = 1080, h = 1920, pad = 1.03) {
    const rad = Math.abs(rollDeg) * Math.PI / 180;
    if (rad < 1e-4) return 1.0;
    const c = Math.cos(rad), s = Math.sin(rad);
    const zx = (w * c + h * s) / w;
    const zy = (w * s + h * c) / h;
    return Math.max(zx, zy) * pad;
  }

  /**
   * Rule 4: FPS Figure-8 Head-Bob / 3PS Damped Follow-Bob / Steady mode.
   * mode: 'steady' | 'fps' | '3ps'
   */
  function cameraBob(t, opts = {}) {
    const mode = opts.mode || 'fps';
    if (mode === 'steady') return { dx: 0, dy: 0, roll: 0 };
    const is3ps = mode === '3ps';
    const stepsPerSec = opts.stepsPerSec ?? (is3ps ? 2.5 : 2.15);
    const lagSec = opts.lagSec ?? (is3ps ? 0.16 : 0.0);
    const damp = opts.damped ?? (is3ps ? 0.55 : 1.0);
    const sp = (t - lagSec) * stepsPerSec;
    const ampX = (opts.ampX ?? 18) * damp;
    const ampY = (opts.ampY ?? 26) * damp;
    const ampRoll = (opts.ampRoll ?? 2.1) * damp;
    const dx = Math.sin(sp * Math.PI) * ampX;
    const dy = -Math.pow(Math.abs(Math.sin(sp * Math.PI)), 0.78) * ampY + ampY * 0.5;
    const roll = Math.sin(sp * Math.PI) * ampRoll;
    return { dx, dy, roll };
  }

  /**
   * Rule 4 (from Pilot T17->T15): Foreground pillar/door wipe position across cutSec.
   * Returns null outside wipe window, else { x, progress }.
   */
  function objectWipeX(t, cutSec, wipeDuration = 0.42, spanPx = 2480, centerX = 540) {
    const delta = t - cutSec;
    const dt = (delta < 0 ? delta * 0.64 : delta) / wipeDuration;
    if (Math.abs(dt) > 0.5) return null;
    return { x: centerX - dt * spanPx, progress: dt + 0.5 };
  }

  /**
   * Rule 2: Lightweight 4-piece F3 Top-Down (90 deg overhead) sprite for crowds/CCTV.
   */
  function drawTopDownPerson(g, spec) {
    const {
      x, y, dirRad = -Math.PI / 2, r = 28,
      shirt = '#3b82f6', hair = '#1c1917', skin = '#f2c8a2',
      helmet = false, cap = false, phase = 0, zombie = false,
    } = spec;
    g.save();
    g.translate(x, y);
    g.fillStyle = 'rgba(8,10,20,0.42)';
    g.beginPath(); g.ellipse(r * 0.72, r * 0.55, r * 1.15, r * 0.75, 0.35, 0, Math.PI * 2); g.fill();
    g.rotate(dirRad);
    const sw = Math.sin(phase * Math.PI * 2);
    const sw2 = Math.cos(phase * Math.PI * 2);
    g.strokeStyle = '#141824';
    g.lineWidth = Math.max(2.5, r * 0.14);
    g.lineJoin = 'round';
    // 1. Peeking shoes
    g.fillStyle = zombie ? '#3f4a45' : '#1e293b';
    g.beginPath(); g.ellipse(sw * r * 0.72, -r * 0.34, r * 0.34, r * 0.20, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    g.beginPath(); g.ellipse(-sw * r * 0.72, r * 0.34, r * 0.34, r * 0.20, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    // 2. Swinging/reaching arms
    const armL = zombie ? r * 0.95 + sw * r * 0.22 : -sw * r * 0.65;
    const armR = zombie ? r * 0.95 - sw * r * 0.22 : sw * r * 0.65;
    g.fillStyle = zombie ? '#94a89a' : skin;
    for (const [ax, ay] of [[armL, -r * 0.78], [armR, r * 0.78]]) {
      g.beginPath(); g.ellipse(ax, ay, r * 0.42, r * 0.21, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    }
    // 3. Shoulders capsule
    g.save();
    g.rotate(sw2 * 0.12);
    g.fillStyle = shirt;
    g.beginPath(); g.ellipse(0, 0, r * 0.60, r * 1.02, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    g.restore();
    // 4. Head / helmet / cap
    g.fillStyle = helmet ? '#dc2626' : (cap ? '#1e3a8a' : hair);
    g.beginPath(); g.arc(r * 0.08, 0, r * 0.56, 0, Math.PI * 2); g.fill(); g.stroke();
    if (helmet) {
      g.fillStyle = '#fca5a5';
      g.beginPath(); g.ellipse(r * 0.24, -r * 0.14, r * 0.22, r * 0.10, -0.3, 0, Math.PI * 2); g.fill();
    } else if (cap) {
      g.fillStyle = '#172554';
      g.beginPath(); g.ellipse(r * 0.52, 0, r * 0.28, r * 0.38, 0, -Math.PI / 2, Math.PI / 2); g.fill(); g.stroke();
    }
    g.restore();
  }

  /**
   * Debug visual overlay for Contact Sheets (horizon_y + Upper-Third + Reels Safe Zone).
   */
  function drawScaleGuide(g, opts = {}) {
    const w = opts.w ?? 1080, h = opts.h ?? 1920;
    const hy = opts.horizonY ?? 1140;
    const upperY = opts.upperThirdY ?? Math.round(h / 3);
    g.save();
    g.strokeStyle = 'rgba(34,211,238,0.8)'; g.lineWidth = 3; g.setLineDash([16, 10]);
    g.beginPath(); g.moveTo(0, hy); g.lineTo(w, hy); g.stroke();
    g.strokeStyle = 'rgba(250,204,21,0.55)'; g.lineWidth = 2;
    g.beginPath(); g.moveTo(0, upperY); g.lineTo(w, upperY); g.stroke();
    // Reels Safe Zone box (x <= 900, y <= 1480)
    g.strokeStyle = 'rgba(239,68,68,0.45)'; g.lineWidth = 2; g.setLineDash([8, 8]);
    g.strokeRect(48, 260, 852, 1220);
    g.restore();
  }

  return {
    POSE_CROUCH,
    clamp,
    smoothstep,
    getPoseCrouch,
    scaleAtY,
    invDepthLerp,
    projectPinHole,
    leadLockX,
    minZoomForRoll,
    cameraBob,
    objectWipeX,
    drawTopDownPerson,
    drawScaleGuide,
  };
});
