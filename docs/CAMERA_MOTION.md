# Phase 4A.1 · Camera planning at 24 fps

Stage integration is documented in [Phase 3B + 4B](STAGE_25D_SPEC.md).
See the [corridor demo](../creative/stage_motion_demo/README.md) for episode input.
The standalone API below uses planner arguments directly.


Standalone `camera_motion.js` exports `compile`, `project` and `safe` in Node,
or `F3CameraMotion` in a browser (load camera_scale.js first). No renderer or network required. Run the
following example from the repository root.

```js
const World = require('./.agents/skills/wit-production/scripts/world_motion.js')
const Camera = require('./.agents/skills/wit-production/scripts/camera_motion.js')
const frames = 73
const move = World.compile({frames, actors:[
  {id:'hero', motion:'walk', strideM:1, at:[0,0,0],
   waypoints:[{f:72,at:[1,0,-2]}]}
]})
const camera = {preset:'tracking',target:'hero',framing:'medium',side:'auto',shake:'gait'}
const sample = Camera.compile({frames,camera}, f =>
  move(f).map(actor => ({...actor, height:1.65})))
const keys = Array.from({length:frames},(_,f) => sample(f).key)
```

The sampler returns an array of actors at local frame f. Supply unique id, at
in metres with y=0, positive standing height and optionally eyes in world XYZ.
Default eyes are at 91% of height. The sampler must be deterministic and
support arbitrary seeks. Yaw 0 places the camera toward +Z. Positive yaw
moves it toward +X. Vertical fovY defaults to 40 degrees (20–75).

| preset | Controls |
|---|---|
| tracking | Follow position at fixed world yaw. Default side auto follows screen travel. Set left/center/right to override. |
| dolly | Ease between positive distance multipliers from and to (1.25 to 0.9). Reverse to pull out. |
| orbit | Rotate through signed arc in degrees (default 90, maximum one turn) about moving target. |
| ots | Supply shoulder actor ID and side left/right for the foreground. Pair geometry determines distance and yaw. Reject coincident, crowded or unsafe arrangements. |
| closeup | Follow eyes using close framing. |
| fps | Place eye at the actor’s eyes looking along actor.yaw + yaw. Return hideActor for the compositor, no external head bounds. |
| 3ps | Follow behind actor.yaw, offset by optional yaw. Left shoulder by default at 34% width, y 700. |

Framing full/medium/close sets nominal standing height to 1280/2200/3500
logical pixels. Full reserves foot room for an upright subject. Shake modes
steady (default), gait, walk, run and shock are deterministic. Shock starts at
local trigger frame (default 0). For FPS and 3PS pass actor.yaw in degrees.
Gait uses World Motion phase and rest directly. Walk/run use that same signal
when available and fall back to a fixed frequency for older samplers. FPS
roll peaks at 2.1 degrees. 3PS uses 55% displacement, 0.16 s lag with phase
wrap interpolation and a 1 degree peak. Supply full-shot sampling even for
partial renders. Auto lead samples up to four neighbouring frames each way,
using facing during holds and blending to x 510 for no lateral motion.

Each result has a level perspective key, pixelsPerMetre at the eye plane,
eyePx, estimated head bounds and adjusted (safety limits applied).
project(key, worldPoint, effects.rollDeg) returns rolled logical pixels.
FPS returns null for eyePx, pixelsPerMetre and head.
Face estimates use a width of 17% and height of 21% of body height. The
planner constrains the main face to x 120–900, y 180–1020 and eyes to
y 580–720, leaving 30 px above the subtitle box. Confirm real silhouette,
costume, foreground occlusion and room clearance in later visual QC.

## Compositor handoff

The optional camera.roll is clockwise in degrees from -45 to 45. Use
effects.rollDeg once about (540,960), including bob and impact. Reserve
effects.minZoom times the frame dimensions at unchanged pixel scale before
rotation, plus effects.extraX on each side for whip displacement and blur.
Crop to master after compositing. Do not zoom the finished face a second time.

Optional camera.transition is {type, cut, dir}. The local integer cut is the
first incoming frame, dir is 1 or -1 (default 1). Supply both plates. Read
effects.transition, null outside the cue. Composite subtitles afterwards.

- wipe spans cut−5 to cut+5. Centre a 1100 px wide occluder at x.
- whip spans cut−3 to cut+2. Use panPx and blurPx on separate plates.
  yawDelta describes the intended turn with overshoot for shot planning.
- impact requires FPS with starting roll within ±3°. Roll ramps to 38°
  from cut−8. Black out cut−1 and cut using blink, swapping to the incoming
  low-angle plate under black. The roll contribution is already included.

Only the dense keys match stage.camera. Keep stage.shake steady when using
these keys. The planner config is separate from episode.json. Phase 4A does
not connect world movement, offsets or cameras to any production renderer.
Phase 2 actors remain stationary. Use the moving example for math tests only.

Run `node .agents/skills/wit-production/scripts/test_camera_motion.cjs`.
Only the tests load the local vendored Three.js math API for comparison.
