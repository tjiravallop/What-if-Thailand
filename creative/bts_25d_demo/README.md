# P3-B · BTS geometry pilot

[Preview](preview_540.mp4) · [Contact sheet](contact_sheet.jpg) · [Shot JSON](episode.json) · [Test report](REPORT.md)

This 13-second silent pilot is independent of EP001. It uses the Stage 2.5D worker,
Three.js, P9, the existing camera and world planners, and local SwiftShader.
The P3-A source is [dff77ea](https://github.com/tjiravallop/What-if-Thailand/tree/dff77ea953b33833a04e53ef440bd4271ec1c8ee/creative/environments/stage_25d_art/p3).
Only its material library is needed at runtime.

| Shot | Global frames | Preset | Blocking |
|---|---|---|---|
| SH01 | 0–71 | bts_interior_v1 | Full dolly along the aisle, A 01/01A at 1.65 m and B 02/02A at 1.72 m |
| SH02 | 72–143 | bts_interior_v1 | Track A past the foreground pole. Compare local 9, 13, 17 |
| SH03 | 144–239 | bts_door_v1 | Inside looking +X. Open from local 6 to 27. A departs at 30 |
| SH04 | 240–311 | bts_platform_v1 | Platform looking back −X. A resumes at x=2.95 with matching phase 0.125 |

## Coordinate and door contract

All preset names share the same three 4.8 m bays. Metres, +Y up, y=0 at
foot level. Z=0 is the active opening. The neighbours are closed scenery.
L is negative Z even on a reverse cut. Each leaf slides 0.75 m along Z.
Choose a manual camera key array or one of the seven Stage camera presets.

```json
{
  "doors": {
    "trainL":   [{"f":0,"open":0},{"f":24,"open":1}],
    "trainR":   [{"f":0,"open":0},{"f":24,"open":1}],
    "barrierL": [{"f":0,"open":0},{"f":24,"open":1}],
    "barrierR": [{"f":0,"open":0},{"f":24,"open":1}]
  }
}
```

Place this object inside stage alongside preset, camera, fog and style.
Fractions use smoothstep between keys, hold the last value and default to
closed. To close, append a later key with open=0 after everyone clears.
Actor radius defaults to 0.26 m. Add carried clearance with luggage in metres.
Train sweep x=1.37–1.48, barrier sweep x=1.62–1.68, both |z|≤1.50.
Cross only when all four leaves are fully open on both ends of a step.
The controller rejects unsafe blocking before drawing. It never changes timing.
No planted pivot is allowed strictly inside x=1.40–1.48. Supply strideM on
threshold crossings for checks at plan time. For rig-derived strides the
renderer checks actual feet after calibration. The offline planner checks roots
and simple camera keys. Preset cameras, synchronized doors, shake, 0.18 m
camera clearance, near clipping against actor envelopes and jumps over one
45° P9 view step are checked across the complete shot at Stage initialization.

## Material handoff to 02

Use [MATERIAL_LIBRARY.json](../environments/stage_25d_art/p3/MATERIAL_LIBRARY.json)
as the ID and swatch authority. The pilot uses unlit colour stops, ink edges,
instanced solids, graphic contact shadows, depth fog and translucent glazing.
E5 is a provisional mesh marker. No image plate, generated texture or external
loader is included. The buildBtsStage maps argument reserves an optional
THREE.Texture per material ID, created locally by the integrator. Map inputs
are trusted renderer objects, never URLs from shot JSON.

| Slots | Intended treatment |
|---|---|
| panel, metal, seat, grip, light | opaque sRGB, shared across modules |
| floor, concrete, warning | repeatable swatches, check UV density at 1 m before map hookup |
| sign | masked artwork, cutoff 0.45 |
| glass, fx | straight alpha, glass 0.14, fx 0.10 reserved |
| city | separated skyline layers, no baked camera |

Use the JSON px limits, 8 px RGB gutter (16 at 2K), no expansion of opacity.
Before shipping maps add UV calibration, local decoding, map hashes to the BTS
visual key and reverse-side alpha checks. Current cache hashes cover Stage,
geometry, layout, material JSON, stage configuration, actors and the rig bundle.

## Offline reproduction

From repository root in the project virtual environment with Chromium and
the Stage dependencies installed, build the existing bundles if missing.

```sh
S=.agents/skills/wit-production/scripts
D=creative/bts_25d_demo
node creative/pose_rig/build.mjs
python "$S/validate_stage_25d.py" "$D/episode.json"
node --test "$S/test_bts_layout.cjs"
python "$S/test_bts_stage.py" --pixels
python "$D/check_frames.py"
# Inspect output/check before rendering.
python "$S/studio.py" video "$D" --workers 2
python "$D/review.py"
```

The review script reads the newest silent Studio movie under output/540.
Use a dedicated demo output directory. No voice, mix, VM or master render is required.
