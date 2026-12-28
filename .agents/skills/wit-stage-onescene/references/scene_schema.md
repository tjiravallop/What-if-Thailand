# `scene.json` Schema Reference

Top-level keys:
- `id` (string): shot/episode slug used for output filenames.
- `enclosure` (`"indoor" | "outdoor"`): selects Gate 1 rules (`outdoor` loads `pack_bkk_street`).
- `nightMode` (bool): toggles streetlamps, night windows, and skyline glow.
- `nightStartFrame` (int, optional): deterministic frame where outdoor dusk transitions into night lighting.
- `hud` (object, optional): `{topLeftBadge, topRightClock?, clockEvents?: [{f0, text}]}` Reels-safe top HUD (e.g. `เหตุการณ์สมมติ` + live clock).
- `totalFrames` (int): timeline length (`fps * seconds`, default `24` fps).
- `textures` (`Record<string, path>`): image paths resolved relative to `scene.json` or repo root; mapped strictly onto 3D geometry or `decal_on_3d`.
- `glbProps` (`Array<{id, path, role?, heightM, position, rotation?}>`): offline binary `.glb` props loaded by `engine/glb_loader.js` with automatic F3 Toon + Ink styling.
- `fx`: optional deterministic FX configs:
  - `rain`: `{count, splashCount, groundY, bounds}`
  - `pendulumLamp`: `{pivot, ampDeg, freqHz}`
  - `glassFracture`: `{center, crackFrame}`
  - `sparks`: `{origin, burstFrames}`
  - `liquidPour`: `{spoutPos, glassCenter, startFrame, endFrame}`
  - `lightningFrames`: `int[]`
- `actors`: `Array<{id, type: "p9"|"cutout", pair?, height, zombie?, imageKey?, waypoints: [{frame, at: [x,y,z], yaw?, motion?, face?, visible?}]}>`
- `beats`: `Array<{id, f0, f1, type?: "3d"|"2d_insert", cam?: "push"|"peek"|"handheld_pov"|"dolly_zoom"|"crane_drop", params?, insert?}>`
- `rackFocus`: `Array<{frame, amount, blurPx, focalX, focalY, innerR, outerR}>`
- `subtitles`: `Array<{f0, f1, text, style?: {yFrac, fontFrac, maxWidthFrac, accentColor}}>`
- `keyframes`: `Array<{f, label}>` for contact sheets and `--dump-layout`.
- `audio`: `{seed, duckDb, cues: [...], voiceCues?: [{frame, wav, gain}]}`
- `tts`: `{enabled: false}` (opt-in paid TTS; never called without `--tts`).
