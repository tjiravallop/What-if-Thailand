# World motion · Phase 3A

Stage integration is documented in [Phase 3B + 4B](STAGE_25D_SPEC.md).
See the [corridor demo](../creative/stage_motion_demo/README.md) for episode input.
The standalone API below uses planner arguments directly.


Standalone planner at `.agents/skills/wit-production/scripts/world_motion.js`.
Node exports and browser global `F3WorldMotion` expose the same two functions.
No DOM, Three.js, Chromium or render job required. Phase 2 episode validation and
rendering are unchanged. Pass this example to the planner only, not studio.py.

```js
const {compile} = require('./.agents/skills/wit-production/scripts/world_motion.js')
const sample = compile({frames: 96, actors: [
  {id:'visitor', motion:'walk', at:[0,0,3], strideM:1, phase0:0,
   waypoints:[{f:48, at:[0,0,1]}, {f:72, at:[1,0,1]}], faceTarget:'staff'},
  {id:'staff', motion:'idle', at:[2,0,1], faceTarget:'visitor'}
]})
console.log(sample(80))
```

- Use 24 fps and shot-local integers in [0, frames). Distances are metres.
  The implicit first key is at frame 0. Additional keys are strictly increasing.
  The planner interpolates X/Z linearly, Y is always zero at the root. Repeat a
  position for a pause. After the last key the actor holds. A walk/run needs
  positive travel and a positive strideM (full two-step cycle).
- Each actor returns at, distance, speed (m/s), yaw (degrees from +Z toward +X),
  phase, cyclesPerSecond, rest (0 moving to 1 settled), feet and contacts.
  During movement the outgoing segment sets facing. When stationary faceTarget
  tracks another actor by ID, including mutual gaze. Coincident actors use path
  heading or initial yaw (default 0). Turns are instantaneous. Smooth body
  rotation, collision handling and reaching joint limits belong to the consumer.
- Set strideM via `strideFromRig(boundRig, motion, metresPerMasterUnit)` using
  the calibrated scale of the character. For P9 half-size coordinates multiply
  metres per P9 unit by 0.5. Supported gait constants follow human locomotion.js.
  Phase advances by distance/strideM from phase0 (default 0). P9 consumers must
  sample the returned phase once (cycles=0 when passing phase to P9.pose).
- Feet follow Rig leg order. Each planted target is the world-space unrolled
  sole pivot at touchdown. A swing interpolates to the next anchor with a sine
  lift. Holds settle over three frames and lift before departure. Support stays
  fixed during turns. Frame zero is initial support, not a new step. Later
  contacts contain local frame, actor, leg and fx=step. Any frame can be sampled
  independently. Idle uses stable feet and no locomotion cycle.
- Phase 3B must apply the targets to the projected feet, reconcile turns with
  body and leg reach, blend to idle on holds and check rendered pixels for slip.
  Phase 3A does not modify poses, episode schema, camera, cache or renderer.

## Offline checks

Use the existing F3 build or build once on a fresh checkout. The integration
test reads two human pairs from the generated wardrobe, without rendering.

```sh
node creative/pose_rig/build.mjs
node .agents/skills/wit-production/scripts/test_world_motion.cjs
```
