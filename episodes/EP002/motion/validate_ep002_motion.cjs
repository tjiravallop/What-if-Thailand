#!/usr/bin/env node
'use strict';

const fs = require('fs');
const path = require('path');

const REPO_ROOT = path.resolve(__dirname, '../../..');
const BLOCKING_PATH = path.join(__dirname, 'EP002_MOTION_BLOCKING.json');
const ART_MANIFEST_PATH = path.join(REPO_ROOT, 'episodes/EP002/art/EP002_ART_MANIFEST.json');
const RIG_BUNDLE_PATH = path.join(REPO_ROOT, 'creative/pose_rig/output/f3-rig.js');
const CATALOG_PATH = path.join(REPO_ROOT, 'creative/pose_rig/p9/scenes/catalog.js');

if (!fs.existsSync(RIG_BUNDLE_PATH)) {
  console.error('Missing creative/pose_rig/output/f3-rig.js. Run: node creative/pose_rig/build.mjs');
  process.exit(1);
}

const F3Rig = require(RIG_BUNDLE_PATH);
globalThis.F3Rig = F3Rig;
require(CATALOG_PATH);

const blocking = JSON.parse(fs.readFileSync(BLOCKING_PATH, 'utf8'));
const artManifest = JSON.parse(fs.readFileSync(ART_MANIFEST_PATH, 'utf8'));

const VALID_EXPRS = new Set([
  'neutral', 'shock', 'fear', 'anger', 'worry',
  'cry', 'smirk', 'happy', 'laugh', 'strain'
]);
const FORBIDDEN_CHILDREN = new Set(['04', '04A', '04B', '28', '28A', '28B']);
const SCENE_IDS = new Set(F3Scenes.shots.map(s => s.id));
const RIG_ACTIONS = new Set([
  ...Object.keys(F3Rig.actions || {}),
  ...Object.keys(F3Rig.zombieActions || {})
]);

const errors = [];
const warnings = [];
let actorChecks = 0;
let rigSamples = 0;

if (blocking.shots.length !== artManifest.shots.length) {
  errors.push(`Shot count mismatch: blocking=${blocking.shots.length} vs art=${artManifest.shots.length}`);
}

let totalDur = 0;
for (let i = 0; i < blocking.shots.length; i++) {
  const shot = blocking.shots[i];
  const artShot = artManifest.shots[i];
  if (artShot && shot.shot_id !== artShot.shot_id) {
    errors.push(`Shot order mismatch at index ${i}: ${shot.shot_id} vs ${artShot.shot_id}`);
  }
  totalDur += shot.est_dur_s;

  // Verify all art manifest BG scene_json and sky_parallax paths exist
  for (const bg of artShot?.bg_refs || []) {
    if (bg.scene_json && !fs.existsSync(path.join(REPO_ROOT, bg.scene_json))) {
      errors.push(`${shot.shot_id}: Missing BG scene_json ${bg.scene_json}`);
    }
    if (bg.sky_parallax && !fs.existsSync(path.join(REPO_ROOT, bg.sky_parallax))) {
      errors.push(`${shot.shot_id}: Missing sky_parallax ${bg.sky_parallax}`);
    }
  }

  // Safeguard checks
  if (shot.shot_id === 'SC06_SH19' && shot.layer_rules?.show_near !== false) {
    errors.push('SC06_SH19 must hide T14/near.png (evening birds)');
  }
  if (['SC05_SH16', 'SC06_SH18'].includes(shot.shot_id) && !shot.layer_rules?.t34_near_rule) {
    errors.push(`${shot.shot_id} missing T34/near.png non-stretch rule`);
  }
  if (shot.shot_id === 'SC02_SH04') {
    const a24 = (shot.actors || []).find(a => a.character_id === '24/24A');
    const a01 = (shot.actors || []).find(a => a.character_id === '01/01A');
    if (!a24 || a24.x_start < 120 || a24.x_start > 560) {
      errors.push(`SC02_SH04: 24/24A + taxi must be on left road lane x:120..560 (got ${a24?.x_start})`);
    }
    if (!a01 || a01.x_start < 640 || a01.x_start > 820) {
      errors.push(`SC02_SH04: 01/01A must be on right sidewalk x:640..820 (got ${a01?.x_start})`);
    }
  }
  if (['SC05_SH15', 'SC05_SH16'].includes(shot.shot_id)) {
    const t31Actors = (shot.actors || []).filter(a => a.bg_plate === 'T31');
    if (t31Actors.some(a => a.character_id === '24/24A')) {
      errors.push(`${shot.shot_id}: 24/24A MUST NOT be placed on T31 rear bench`);
    }
    const zActor = t31Actors.find(a => a.character_id === '05/Z05');
    if (!zActor || zActor.char_height_px < 1200 || zActor.seat_y !== 1400 || zActor.x_start < 520 || zActor.x_start > 860) {
      errors.push(`${shot.shot_id}: T31 Z silhouette must have standing_ref~1300px, seat_y=1400, x in 520..860`);
    }
    const d24 = (shot.actors || []).find(a => a.character_id === '24/24A' && a.bg_plate === 'T32');
    if (!d24 || d24.char_height_px < 1050) {
      errors.push(`${shot.shot_id}: 24/24A on T32 must have standing_ref~1100px`);
    }
  }

  for (const actor of shot.actors || []) {
    actorChecks++;
    const cid = actor.character_id;
    const baseNum = cid.split('/')[0];
    if (FORBIDDEN_CHILDREN.has(cid) || FORBIDDEN_CHILDREN.has(baseNum)) {
      errors.push(`${shot.shot_id}: Forbidden child cast ${cid}`);
    }

    // Check motion_id in F3Scenes.shots
    const motionsToCheck = [
      actor.motion_id,
      actor.transition_to?.motion_id,
      actor.transition_to_2?.motion_id
    ].filter(Boolean);

    for (const mid of motionsToCheck) {
      if (!SCENE_IDS.has(mid)) {
        errors.push(`${shot.shot_id} (${cid}): Unknown P9 motion_id '${mid}'`);
      }
    }

    // Check expression
    const exprsToCheck = [
      actor.expr,
      actor.transition_to?.expr,
      actor.transition_to_2?.expr
    ].filter(Boolean);
    for (const ex of exprsToCheck) {
      if (!VALID_EXPRS.has(ex)) {
        errors.push(`${shot.shot_id} (${cid}): Unknown expression '${ex}'`);
      }
    }

    // Check scale formula
    if (actor.char_height_px && actor.scale) {
      const expected = actor.char_height_px / 540;
      if (Math.abs(actor.scale - expected) > 0.005) {
        errors.push(`${shot.shot_id} (${cid}): scale ${actor.scale} != char_height_px/540 (${expected.toFixed(3)})`);
      }
    }

    // Check ground_y bounds
    if (actor.ground_y < 800 || actor.ground_y > 1920) {
      errors.push(`${shot.shot_id} (${cid}): ground_y ${actor.ground_y} out of bounds [800..1920]`);
    }

    // Check prop attachment exists
    if (actor.prop_attach?.file) {
      const propAbs = path.join(REPO_ROOT, actor.prop_attach.file);
      if (!fs.existsSync(propAbs)) {
        errors.push(`${shot.shot_id} (${cid}): Missing prop file ${actor.prop_attach.file}`);
      }
    }

    // Sample F3Rig directly if rig_action exists in F3Rig.actions
    if (actor.rig_action && F3Rig.actions[actor.rig_action]) {
      for (const u of [0, 0.5, 1]) {
        const pose = F3Rig.sample(actor.rig_action, u);
        if (!pose || !pose.hip || Number.isNaN(pose.hip.x) || Number.isNaN(pose.hip.y)) {
          errors.push(`${shot.shot_id} (${cid}): F3Rig.sample('${actor.rig_action}', ${u}) invalid hip`);
        }
        if (!pose.neck || Number.isNaN(pose.neck.y)) {
          errors.push(`${shot.shot_id} (${cid}): F3Rig.sample('${actor.rig_action}', ${u}) invalid neck`);
        }
        rigSamples++;
      }
    }
  }
}

if (Math.abs(totalDur - 120) > 0.01) {
  errors.push(`Total duration mismatch: ${totalDur}s (expected 120s)`);
}

console.log(`EP002 Motion Validation Summary:`);
console.log(`  Shots: ${blocking.shots.length}/20 | Total Duration: ${totalDur}s`);
console.log(`  Actor Bindings Checked: ${actorChecks} | F3Rig Samples Verified: ${rigSamples}`);
console.log(`  Errors: ${errors.length} | Warnings: ${warnings.length}`);

if (errors.length > 0) {
  for (const e of errors) console.error('  [ERROR]', e);
  process.exit(1);
}
console.log('  STATUS: PASS');
