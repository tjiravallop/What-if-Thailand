// Example usage of WIT Terrain Motion Phase 1 (WitTerrain)
// Load read-only dependencies first:
//   1. three.min.js
//   2. creative/pose_rig/output/f3-{rig,wardrobe,scenes}.js
//   3. .agents/skills/wit-stage-onescene/engine/camera_rig.js
//   4. 316b90b:creative/library/motion/adapter.js  (WitMotion)
//   5. 316b90b:creative/library/motion/contacts.cjs (WitMotionContacts)
//   6. creative/library/terrain/terrain_adapter.js  (WitTerrain)
//
// Then call initTerrainStage() or WitTerrain.compileTerrainTrack() + WitTerrain.poseFrame():

export const EXAMPLE_PRESETS = {
  flat: {
    id: 'EPXX_FLAT',
    scenario: 'flat',
    pair: 'W05/T05',
    actor: 'G03',
    heightM: 1.68,
    fps: 24,
    floorHeightM: 0.0,
    directionDeg: 90,
    surface: 'landing_tile',
    speedMps: 1.1,
    holdFrames: 12,
  },
  stairsDown: {
    id: 'EPXX_STAIRS_DOWN',
    scenario: 'stairs_down',
    pair: '05/05A',
    actor: 'GUARD',
    heightM: 1.82,
    fps: 24,
    floorHeightM: 0.0,
    directionDeg: 90,
    stepHeightM: 0.16,
    stepDepthM: 0.28,
    stepCount: 6,
    surface: 'concrete_stairs',
    landingSurface: 'landing_tile',
    speedMps: 0.9,
    stepFrames: 12,
    holdFrames: 8,
  },
  ramp: {
    id: 'EPXX_RAMP',
    scenario: 'ramp_up_down',
    pair: '04/04A',
    actor: 'KID',
    heightM: 1.32,
    fps: 24,
    floorHeightM: 0.0,
    directionDeg: 90,
    slopeDeg: 10.0,
    rampLengthM: 1.4,
    surface: 'street_asphalt',
    landingSurface: 'landing_tile',
    speedMps: 1.0,
    holdFrames: 6,
  },
  platform: {
    id: 'EPXX_PLATFORM_STEP',
    scenario: 'platform_step',
    pair: 'W05/T05',
    actor: 'G03',
    heightM: 1.68,
    fps: 24,
    floorHeightM: 0.0,
    directionDeg: 90,
    stepHeightM: 0.18,
    gapM: 0.12,
    surface: 'landing_tile',
    trainSurface: 'train_floor',
    speedMps: 0.95,
    stepFrames: 12,
    holdFrames: 6,
  },
  landingTurn: {
    id: 'EPXX_LANDING_TURN',
    scenario: 'landing_brake_turn',
    pair: 'W05/T05',
    actor: 'G03',
    heightM: 1.68,
    fps: 24,
    floorHeightM: -0.80,
    directionDeg: 90,
    surface: 'landing_tile',
    speedMps: 1.05,
    holdFrames: 12,
  },
}

// Browser snippet:
// const track = WitTerrain.compileTerrainTrack(EXAMPLE_PRESETS.stairsDown)
// const {p, telemetry} = WitTerrain.poseFrame(track, 24, [0.5, 1.2, 3.8])
// const audioPayload = WitTerrain.extractTerrainEvents(track, {actor: 'GUARD'})
// // Pass audioPayload.events + audioPayload.hold_windows straight into 13e8666:motion_audio_selector.py
