# `scene.json` Schema Reference

Top-level keys:
- `id` (string): shot/episode slug used for output filenames.
- `enclosure` (`"indoor" | "outdoor" | "transit" | "bts"`): selects Gate 1/2 rules (`transit`/`bts` relax full-building/skyline requirements while keeping standee Z-depth and zero-flat-prop rules).
- `pack` (optional string): selects pluggable 3D stage pack (`"thai_tea_room"` default indoor, `"factory_line"`, `"factory_gatehouse"`, `"night_shuttle"`, `"prop_turntable"`). See [asset_library.md](asset_library.md).
- `packOpts` (optional object): pack-specific options (e.g., `{"includeShuttle": true}` for `factory_gatehouse`).
- `nightMode` (bool): toggles streetlamps, night windows, and skyline glow.
- `totalFrames` (int): timeline length (`fps * seconds`, default `24` fps).
- `textures` (`Record<string, path>`): image paths resolved relative to `scene.json`, repo root, or skill dir; mapped strictly onto 3D geometry or `decal_on_3d`.
- `glbProps` (`Array<{id, path, role?, heightM, position?, localOffset?, rotation?, anchors?, attachTo?, pedestal?}>`): offline binary `.glb` props loaded by `engine/glb_loader.js` with automatic F3 Toon + Ink + `emissiveFactor` + `doubleSided` support. `attachTo` binds the prop directly onto a live pack anchor (e.g. `box_inside`, `table_surface`, `table_lunch`, `scanner_badge`).
- `fx`: optional deterministic FX configs:
  - `rain`: `{count, splashCount, groundY, bounds}`
  - `pendulumLamp`: `{pivot, ampDeg, freqHz}`
  - `glassFracture`: `{center, crackFrame}`
  - `sparks`: `{origin, burstFrames}`
  - `liquidPour`: `{spoutPos, glassCenter, startFrame, endFrame, dropFrame?}`
  - `factoryState`: `{loadingDoor?, loadingDoorAt?, boxSlide?, boxSlideAt?, snagDeg?, machineStopFrame?, tableVibrateRange?, phoneFallFrame?, scannerRejectFrames?, scannerPassFrame?}`
  - `gatehouseState`: `{pedestrianDoor?, pedestrianDoorAt?, gateShakeFrames?, reverseLights?}`
  - `shuttleState`: `{floorKnockFrames?, luggageHatch?, luggageHatchAt?, reverseLights?}`
  - `lightningFrames`: `int[]`
- `actors`: `Array<{id, type: "p9"|"cutout", pair?, height, zombie?, imageKey?, shadowRadius?, shadowOpacity?, waypoints: [{frame, at: [x,y,z], yaw?, motion?, face?, visible?}]}>`
- `beats`: `Array<{id, f0, f1, type?: "3d"|"2d_insert", cam?: "push"|"peek"|"handheld_pov"|"dolly_zoom"|"crane_drop", params?, insert?}>`
- `rackFocus`: `Array<{frame, amount, blurPx, focalX, focalY, innerR, outerR}>`
- `subtitles`: `Array<{f0, f1, text, style?: {yFrac, fontFrac, maxWidthFrac, accentColor}}>`
- `keyframes`: `Array<{f, label}>` for contact sheets and `--dump-layout`.
- `audio`: `{seed, duckDb, cues: [...], voiceCues?: [{frame, wav, gain}]}`
- `tts`: `{enabled: false}` (opt-in paid TTS; never called without `--tts`).
