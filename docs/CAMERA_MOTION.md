# Phase 4A · Camera planning at 24 fps

Standalone `camera_motion.js` exports `compile`, `project` and `safe` in Node,
or `F3CameraMotion` in a browser. No renderer or network required. Run the
following example from the repository root.

```js
const World = require('./.agents/skills/wit-production/scripts/world_motion.js')
const Camera = require('./.agents/skills/wit-production/scripts/camera_motion.js')
const frames = 73
const move = World.compile({frames, actors:[
  {id:'hero', motion:'walk', strideM:1, at:[0,0,0],
   waypoints:[{f:72,at:[1,0,-2]}]}
]})
const camera = {preset:'tracking',target:'hero',framing:'medium',side:'left',shake:'walk'}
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
| tracking | Follow position at fixed world yaw. side left/center/right places the subject. |
| dolly | Ease between positive distance multipliers from and to (1.25 to 0.9). Reverse to pull out. |
| orbit | Rotate through signed arc in degrees (default 90, maximum one turn) about moving target. |
| ots | Supply shoulder actor ID and side left/right for the foreground. Pair geometry determines distance and yaw. Reject coincident, crowded or unsafe arrangements. |
| closeup | Follow eyes using close framing. |

Framing full/medium/close sets nominal standing height to 1280/2200/3500
logical pixels. Full reserves foot room for an upright subject. Shake modes
steady (default), walk, run and shock are frame-indexed. Shock starts at local
trigger frame (default 0). No camera history or random seed.

Each result has a level perspective key, pixelsPerMetre at the eye plane,
eyePx, estimated head bounds and adjusted (safety limits applied).
project(key, worldPoint) returns logical pixel coordinates for 2D consumers.
Face estimates use a width of 17% and height of 21% of body height. The
planner constrains the main face to x 120–900, y 180–1020 and eyes to
y 580–720, leaving 30 px above the subtitle box. Confirm real silhouette,
costume, foreground occlusion and room clearance in later visual QC.

Only the dense keys match stage.camera. Keep stage.shake steady when using
these keys. The planner config is separate from episode.json. Phase 4A does
not connect world movement, offsets or cameras to any production renderer.
Phase 2 actors remain stationary. Use the moving example for math tests only.

Run `node .agents/skills/wit-production/scripts/test_camera_motion.cjs`.
Only the tests load the local vendored Three.js math API for comparison.
