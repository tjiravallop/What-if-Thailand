# Optional F3 stage_25d · v1

Architecture contract against work 69ac24b. Phase 2 implements corridor_v1 with P9 performers on wit/engine/stage-25d.
The default validator checks runtime support. Use --schema-only for future adapters. Studio rejects master and scenes
for stage shots, pending separate shadow validation. Supported in-place P9 actions are
idle, look, lookBack, walk, run and sprint. Actor roots stay fixed unless the shot uses the waypoint extension below.
See [local fixture and benchmark](../creative/stage_25d_demo/README.md).

Run `python3 .agents/skills/wit-production/scripts/validate_stage_25d.py --capabilities` before boarding.
Use human P9 walk/run only for waypoints. Keep zWalkLurch, flee and prop contact in separate 2D shots.
For corridor_v1 the default preflight checks each root and straight segment against the waiting seats
and the floor bounds. It cannot guarantee limb clearance or prevent actors from colliding.
Studio plan additionally checks the actual catalog. See [the shared pilot](../production/pilots/hospital_queue/README.md).

## Guardrails

- Opt in per shot only. Keep main, work, wit/ep002/r03-g5-motion, PROJECT_STATUS.md,
  EP001–EP003, 2D Parallax workers/renderers, F3Rig/P9 core poses and sound.py untouched.
  Phase 2 continues on the audited feature branch, additive dispatch and synthetic fixtures outside episodes.
- No Blender, Python 3D packages, CDN, telemetry uploads, runtime installs, heavy bundler,
  material lights, glossy/PBR surfaces, bloom or automatic exposure. No remote shot code.
- Fail closed on bad stage data, missing local assets, unsupported poses, WebGL failure or
  lost context. Never silently substitute 2D. Require architecture audit before implementation
  and benchmark approval before production. No renderer or dependency vendoring in Phase 1.

## Shot contract

Example expanded episode. The first shot stays on the legacy path.

```json
{
  "series": {"width":1080,"height":1920,"fps":24},
  "shots": [
    {"id":"A","frames":24,"bg":"T14"},
    {"id":"B","frames":48,"mode":"stage_25d",
     "stage":{
       "preset":"corridor_v1",
       "camera":[
         {"f":0, "eye":[0,1.5,5],"target":[0,1,0],"fovY":34},
         {"f":47,"eye":[2,1.4,4],"target":[0,1,0],"fovY":32}
       ],
       "style":{"material":"unlit","ink":"#0B1C29"},
       "fog":{"near":8,"far":24,"color":"#8899AA"}
     },
     "actors":[{"id":"a","pair":"01/01A","rig":"p9","motion":"look",
                "at":[0,0,0],"yaw":0,"height":1.72}],
     "text":"เกิดอะไรขึ้น"}
  ]
}
```

Normative JSON Schema (2020-12) for one expanded visual shot. Common dialogue and
caption fields retain studio.validate semantics. No other keys. Apply after load_episode
resolves character aliases and templates (drop the consumed template key). Raw CLI input
must already be expanded. Validate before rendering, before any cache lookup.

```json
{
  "$schema":"https://json-schema.org/draft/2020-12/schema",
  "type":"object","additionalProperties":false,
  "required":["id","frames","mode","stage","actors"],
  "properties":{
    "id":{"$ref":"#/$defs/id"},"frames":{"type":"integer","minimum":2},
    "mode":{"const":"stage_25d"},
    "actors":{"type":"array","items":{"$ref":"#/$defs/actor"}},
    "stage":{
      "type":"object","additionalProperties":false,
      "required":["preset","camera","style","fog"],
      "properties":{
        "preset":{"enum":["corridor_v1","bts_interior_v1","bts_door_v1","bts_platform_v1"]},
        "doors":{"type":"object","additionalProperties":false,"properties":{
          "trainL":{"$ref":"#/$defs/leaf"},"trainR":{"$ref":"#/$defs/leaf"},
          "barrierL":{"$ref":"#/$defs/leaf"},"barrierR":{"$ref":"#/$defs/leaf"}}},
        "shake":{"enum":["steady","fps","3ps"],"default":"steady"},
        "colorPreset":{"enum":["street_d7_chaos", "street_rush_hour", "office_d1", "bts_platform_asok", "bts_interior", "clean_neutral"]},
        "camera":{"oneOf":[{"type":"array","minItems":2,"items":{"$ref":"#/$defs/key"}},{"$ref":"#/$defs/preset"}]},
        "style":{"const":{"material":"unlit","ink":"#0B1C29"}},
        "fog":{
          "type":"object","additionalProperties":false,"required":["near","far","color"],
          "properties":{"near":{"type":"number","minimum":0},"far":{"type":"number","exclusiveMinimum":0},
                        "color":{"type":"string","pattern":"^#[0-9A-Fa-f]{6}$"}}
        }
      }
    },
    "text":true,"speech":true,"tts_text":true,"speaker":true,"character":true,
    "emotion":true,"style":true,"lines":true,"captions":true
  },
  "$defs":{
    "id":{"type":"string","pattern":"^[A-Za-z0-9_-]+$"},
    "vec":{"type":"array","minItems":3,"maxItems":3,"items":{"type":"number"}},
    "key":{
      "type":"object","additionalProperties":false,"required":["f","eye","target","fovY"],
      "properties":{
        "ease":{"enum":["linear","smoothstep"],"default":"smoothstep"},
        "f":{"type":"integer","minimum":0},
        "eye":{"$ref":"#/$defs/vec","prefixItems":[true,{"exclusiveMinimum":0}]},
        "target":{"$ref":"#/$defs/vec"},
        "fovY":{"type":"number","exclusiveMinimum":0,"exclusiveMaximum":180}
      }
    },
    "preset":{
      "type":"object","additionalProperties":false,"required":["preset","target"],
      "properties":{
        "preset":{"enum":["tracking","dolly","orbit","ots","closeup","fps","3ps"]},
        "target":{"$ref":"#/$defs/id"},"shoulder":{"$ref":"#/$defs/id"},
        "framing":{"enum":["full","medium","close"]},
        "side":{"enum":["auto","left","center","right"]},
        "shake":{"enum":["steady","gait","walk","run","shock"]},
        "trigger":{"type":"integer","minimum":0},
        "yaw":{"type":"number"},"arc":{"type":"number","minimum":-360,"maximum":360},
        "fovY":{"type":"number","minimum":20,"maximum":75},
        "roll":{"type":"number","minimum":-45,"maximum":45},
        "from":{"type":"number","exclusiveMinimum":0},"to":{"type":"number","exclusiveMinimum":0}
      }
    },
    "leaf":{
      "type":"array","minItems":1,"items":{
        "type":"object","additionalProperties":false,"required":["f","open"],
        "properties":{"f":{"type":"integer","minimum":0},"open":{"type":"number","minimum":0,"maximum":1}}
      }
    },
    "waypoint":{
      "type":"object","additionalProperties":false,"required":["at","f"],
      "properties":{"f":{"type":"integer","minimum":1},"at":{"$ref":"#/$defs/vec","prefixItems":[true,{"const":0}]}}
    },
    "actor":{
      "type":"object","additionalProperties":false,
      "required":["id","pair","rig","motion","at","yaw","height"],
      "properties":{
        "id":{"$ref":"#/$defs/id"},
        "face":{"enum":["shock", "fear", "anger", "worry", "cry", "smirk", "happy", "laugh", "strain", "infected"]},
        "radius":{"type":"number","exclusiveMinimum":0,"default":0.26},
        "luggage":{"type":"number","minimum":0,"default":0},
        "waypoints":{"type":"array","minItems":1,"items":{"$ref":"#/$defs/waypoint"}},
        "faceTarget":{"$ref":"#/$defs/id"},"strideM":{"type":"number","exclusiveMinimum":0},
        "phase0":{"type":"number","minimum":0,"exclusiveMaximum":1,"default":0},
        "pair":{"type":"string","pattern":"^[A-Za-z0-9_-]+/[A-Za-z0-9_-]+$"},
        "rig":{"enum":["master","p9","scenes"]},
        "motion":{"type":"string","pattern":"^[A-Za-z0-9_][A-Za-z0-9_.-]*$"},
        "at":{"$ref":"#/$defs/vec","prefixItems":[true,{"const":0}]},
        "yaw":{"type":"number","minimum":0,"exclusiveMaximum":360},
        "height":{"type":"number","exclusiveMinimum":0}
      }
    }
  }
}
```

Phase 2 uses the six canonical F3 presets (stage overrides series, then street_rush_hour).
The default face is worry for humans and infected for zombies. phase0 offsets the sampled
action in cycles. Shake uses absolute shot time after interpolation, steady by default.

Additional invariants:

- Finite numbers, integer frame tokens, unique shot IDs across episode and actor IDs per shot.
  Logical master 1080×1920 at 24 fps (defaults if omitted), half-size preview. A stage
  without matching mode is invalid. Empty actors allowed. Legacy shots keep existing validation.
- Right-handed metres, +Y up, +X right, camera on +Z looking toward origin at rest.
  corridor_v1 is a local fixed set with floor y=0, walls x=±3, rear z=−20, open toward +Z.
  Linear fog in camera depth, near < far. Use perspective vertical degrees, near/far
  clipping 0.05/100 m. Key f is shot-local, strictly increasing from 0 through frames−1.
  Use outgoing key ease (linear or default smoothstep t²(3−2t)) for eye, target and fovY, then lookAt with +Y up. Reject
  coincident eye/target XZ at keys and preflight all evaluated frames in Phase 2.
- Phase 2 branches in studio.validate before the 2D actor x/y test. Retain catalog,
  timeline, captions, tracks and voice checks. Verify pair, motion and compatibility
  against loaded libraries. V1 supports individually sampled actors. Reject coupled casts,
  baked scenery, unsupported root travel and missing views before queueing.

## Phase 3B + 4B · Stage motion extension

The [motion demo](../creative/stage_motion_demo/episode.json) exercises the extended contract.
Without waypoints, retain Phase 2 in-place sampling. Human P9 walk/run accept strictly
increasing shot-local waypoint frames from 1 to frames−1. Start at actor.at, repeat
a position to pause, hold after the final key. At least one segment must travel.
strideM overrides the calibrated full two-step cycle. The offline planner rejects
undersampled steps. faceTarget names another actor and applies at rest. Heading
changes snap to the nearest available costume view. Feet use eye rays to the
billboard plane with bounded corrections for foreshortening. This is a stage
adapter over P9 projection and its motion painter. The master rig stays unchanged.

stage.camera also accepts a single [camera preset](CAMERA_MOTION.md). Keep
stage.shake steady and use camera.shake. The target must exist. OTS needs a
different shoulder and left/right side. Only tracking accepts auto. FPS omits
the owner from drawing and head telemetry but retains footsteps. Apply roll
in the perspective camera, before rasterization. Two-plate transitions are
outside this schema. Stage cache keys cover all planner scripts.

## P3-B · BTS pilot

The three BTS preset names select the same connected metre-scale set. See
[shot examples, limitations and material slots](../creative/bts_25d_demo/README.md).
BTS alone accepts actor radius, additive luggage clearance and stage.doors.
Each optional leaf track starts at local f=0, has strictly increasing frames
and holds its last value. Omitted tracks are closed. Keep L on negative Z
and R on positive Z on both sides of the cut.

Runtime validation uses Node for BTS swept root checks. The renderer performs
the final P9-calibrated foot, camera and angle checks before emitting frames.
An invalid path fails the shot. The renderer never moves an actor or retimes a
door to get around a collision. Door clearance uses a conservative expanded box.
The supplied stage material IDs are placeholders awaiting art review.

## Phase 2 adapter boundary

```ts
// Actor and Key are the JSON definitions above. Eye is the interpolated Key.eye.
type Head = {actor:string,layer:"hero",sil:false,x0:number,y0:number,x1:number,y1:number,cx:number,cy:number}
type Pose = Pick<Head,"actor"|"layer"|"sil"|"cx"|"cy"> & {angles:Record<string,number>}
type Contact = {frame:number,actor:string,fx:"step"}
type Sample = {texture:THREE.CanvasTexture, anchorPx:[number,number], metresPerPx:number,
               view:0|45|90|135|180|225|270|315, heads:Head[], poses:Pose[], contacts:Contact[]}
interface Standee {
  capture(f:number, eye:[number,number,number]):Sample
  dispose():void
}
declare function bindStandee(actor:Actor, frames:number):Standee // after awaiting wardrobe
declare function frameAt(f:number):{png:string,contacts:Contact[],qa:{heads:Head[],poses:Pose[]}}
```

1. Await F3Wardrobe.ready. Bind one transparent sRGB canvas and reusable CanvasTexture per
   actor per worker. Use fixed padded extents across all poses, foot origin at anchorPx
   (top-left pixel coordinates). Calibrate metresPerPx = height / standing reference pixels
   for this pair and adapter, accounting for half-scale P9 units. Never normalize per pose.
   Clear transparent black every sample, mark needsUpdate, release resources on dispose.
2. For actor A and camera C, bearing = atan2(C.x−A.x,C.z−A.z) in degrees (reverse the
   camera-to-actor ray). Actor yaw is clockwise from +Z toward +X. With wrap to [0,360),
   view = 45 × (floor((wrap(yaw−bearing)+22.5)/45) mod 8). Thus yaw 0 from +Z gives
   front 0, yaw 90 gives right 90, camera behind gives 180. Reject zero horizontal
   distance. No history or hysteresis. A declared single-view source keeps native view
   (master right profile 90) and Y-billboards. Never invent mirrored costumes.
3. Use t=f/24, u=f/(frames−1). master binds F3Wardrobe.bind(...pair.split('/')),
   samples rig.sample(motion,phase) per F3Rig action duration (loop t/seconds modulo 1,
   else u), rig.draw with shadow:false. p9 uses P9.pose/draw with angle=view, turn=0,
   t,u and no P9.camera. scenes resolves F3Scenes.resolveMotion, samples
   F3Scenes.sample(id,u,pair,{}) for one take. Match F3Scenes.action projection and
   existing intrinsic cast offsets. **action currently always paints floor shadows**
   (p9/scenes/drawing.js). Require an isolated body-only capture pass in the adapter
   using the same projected pose. Block scenes until proven separable. No pose edits,
   background keying or second shadow.
4. Map pixel (i,j) to local ((i−anchorX)·metresPerPx,(anchorY−j)·metresPerPx,0).
   Place pivot exactly at actor.at, y=0. Rotate plane about Y only toward eye even for
   eight views. Ground contact ellipse per supporting foot on XZ at y=0 with polygon
   offset, depth test and no depth write. Preserve airborne poses. Perspective alone
   scales objects. Use camera_scale.js v1.4.2 for 2D reference checks only, never
   multiply by scaleAtY or projectToVP again.
5. Use THREE.NoToneMapping, exposure 1, renderer.outputColorSpace and texture.colorSpace
   THREE.SRGBColorSpace. Flat MeshBasicMaterial, opaque ink edges #0B1C29 on set geometry.
   No lights. Straight alpha upload and blending, transparent gutter with edge RGB bleed
   via staging buffer, clamp edges, no mipmaps, discard zero alpha. Depth-test against
   opaque scenery, draw transparent actors back-to-front with stable ID ties, depthWrite
   false. Check over black and white. Match stage.js rim defaults and apply resolved
   F3Scenes.applyColorPreset once after fog/composite. Compare opaque pre-encode swatches
   with matched 2D at zero fog (≤1 code value/channel), reject any white fringe.
6. Sample heads/poses in canvas pixels using stage.js face/ear and poseAngles conventions.
   Project box corners and centres through plane and camera to logical master pixels
   before emitting QA for qc_checks.py. Preserve actor IDs and radians. Compute step
   transitions from source bones per stage.js, including f−1 at slice starts. Return
   raw base64 PNG, local contacts and QA for every frame, deterministic under seeking.

## Offline Render Node

- Phase 2 vendors one pinned self-contained Three.js file locally with version, SHA-256,
  upstream provenance and full MIT copyright/license notice in distribution. Verify offline
  before load. No transitive downloads. Block network requests, use local trusted inputs only.
- Dispatch stage jobs to a dedicated headless Playwright Chromium process using existing
  Chrome discovery and **only there** pass `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`.
  Require WebGL2 SwiftShader. Keep 2D `--disable-gpu` unchanged and never share browser flags.
- Share the existing `--workers N` limit and [lo,hi) scheduler. Extend both video()'s
  inline visual key and movie_name()/_visual_shot for stage only. Include mode, entire
  stage, actors, frame count, resolved series visuals, dimensions, existing library hash,
  adapter, preset and asset bytes, Three.js hash and Chromium/flags in SHA-256. Add lo/hi
  to range keys. No global stage salt for 2D. Reject incomplete stage cache triples.
- Preserve _render_worker result tuple, verified H.264 BT.709 clips and atomic per-range
  sidecars with localFrame. Parent adds shot and global frame once. Keep contacts.json and
  qa.json full/partial merge semantics, then existing audio and finish pipeline.
- Burn captions in screen space after composition. Reels/Master Safe Box **x 120–780,
  y 1050–1220** inclusive (preview x 60–390, y 525–610). Check actual Thai glyph bounds
  including marks and outline, active head overlap and max two lines. Default _sub_style
  margins and qc_checks.subtitle_lane_box estimates alone cannot certify this. Require
  stage-specific cue placement and QC, retain legacy cue positions and SRT timing.

## Go / No-Go · proposed Phase 2 gates

On CPU 32 vCPU / 64 GB, compare 12 distinct 48-frame matched corridor shots at 1080p24
against 2D with identical cast, camera framing and encoder. Test workers 1 and 12 separately.
Use median wall time across three cold-cache video runs including launch and encode.
Measure peak whole-job memory including browser children and FFmpeg via cgroup memory.peak.

**Go only if** stage ≤2.5× 2D time at each concurrency, peak ≤4 GiB single and ≤48 GiB
at 12, no swap/OOM, zero network, correct eight views and floor, alpha/color and subtitle
checks pass. Warm rerun must reuse 12/12, one key edit invalidates exactly one shot,
split vs full PNG samples and merged telemetry match, legacy-only cache and pixels unchanged.
Otherwise No-Go. Record versions, timings, memory and failing frames for Architecture Audit.

Offline unit check (stdlib, no production imports):

```sh
V=.agents/skills/wit-production/scripts/validate_stage_25d.py
python3 "$V" --self-test
python3 "$V" path/to/expanded/episode.json
```

### P3-D · opt-in BTS maps for internal review

Only BTS stages accept `"materials": "P3-C.1"` inside `stage`.
Omit the field for P3-B palette rendering. The material pack is local and fixed,
with no paths or URLs in shots. See [pilot](../creative/bts_visual_demo/episode.json),
[worker bindings](../creative/bts_visual_demo/BINDINGS.md) and
[art contract](../creative/environments/stage_25d_art/p3c/HANDOFF_03.md).
This supersedes the proposed single map per material in the P3-B handoff.
Do not distribute pending-review assets or outputs.
