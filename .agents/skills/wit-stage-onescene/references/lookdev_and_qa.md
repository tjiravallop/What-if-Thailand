# Look-Dev, Facade Alignment, Rain Splashes & 7-Gate QA

## F3 Stepped Toon Look-Dev
- 4-band `DataTexture` (`[82, 152, 218, 255]`, `RedFormat`, `NearestFilter`) on `MeshToonMaterial`.
- Crisp `#0B1C29` `EdgesGeometry` ink outlines (`thresholdDeg: 28..35`).
- `PCFSoftShadowMap`: only key `DirectionalLight` (`1024×1024`) and key indoor swinging `SpotLight` (`512×512`) cast shadows for SwiftShader speed.

## Permanent Fixes Baked Into Skill
1. **Aligned Multi-Bay Shophouses (`pack_bkk_street.js`):**
   - Uniform `facadeH` across bays sharing a facade texture (no stepped window bands).
   - Solid 3D concrete party-wall pilasters at every bay boundary (`bayCount + 1`).
   - Height variation ONLY via rooftop parapets, water tanks, sheds, and antennas.
   - Nighttime window glow overlays stay `visible = false` in daytime.
2. **Full-Stage Rain Ground Splashes & Z-Depth Occlusion (`physics_fx.js`, `toon_3d_core.js`):**
   - Layer 1: slanted falling streaks (`renderOrder = 5`).
   - Layer 2: `splashCount` upward-flaring 3-ray splash flecks + smooth 12-segment vertex-color fading circular ripples (`renderOrder = 4`, `depthTest: true, depthWrite: false`) distributed across full `[x0..x1, z0..z1]` ground plane.
   - Layer 3: subtle low-altitude bounce spray mist hovering above wet asphalt (`renderOrder = 4`).
   - Layer 4: delicate micro-splashes (`actorSplashMesh`, `renderOrder = 5`) bouncing off outdoor actors' cap/head top and left/right shoulders.
   - Every `character_standee` (`cutout` & `p9`) MUST set `alphaTest: 0.42, depthTest: true, depthWrite: true` (`renderOrder = 3`) with matching `customDepthMaterial` (`alphaTest: 0.42`) so ground rain ripples are cleanly occluded behind character bodies/legs instead of drawing on top.
3. **Fine Distant Skyline (`toon_3d_core.js`):**
   - `512×1024` high-density window grid prevents blocky squares during Hitchcock Dolly-Zoom compression.
4. **Live `.glb` Anchor Markers for Liquid Pours (`glb_loader.js`, `physics_fx.js`, `stage_runtime.js`):**
   - Never hardcode world coordinates for pouring liquid out of tilting `.glb` props. Declare normalized local `anchors` (e.g. `anchors.spoutTip`) on the `.glb` prop entry; `parseGLB` attaches `THREE.Object3D` markers to the grounded root pivot. Update prop transform and call `updateMatrixWorld(true)` BEFORE reading `getWorldPosition()` and passing `liveSpoutPos` into `createLiquidPour.update(f, liveSpoutPos)` so the dynamic tapered ballistic amber stream (scrolling specular texture + meniscus splash beads) stays locked to the spout mouth at every tilt angle.
5. **Hero 3D Prop Continuity Over Flat `2d_insert` Swaps:**
   - When a close-up cutaway needs to show an existing 3D hero prop falling, spilling, or breaking (e.g., Thai iced-tea glass), animate and shoot the **exact same 3D rig** (`glassRig`, ice cubes, glossy 3D splash droplets) with a macro slow-motion camera push instead of swapping to a lower-quality flat 2D cartoon insert. Reserve `2d_insert` strictly for non-3D graphics (maps, phone UI, comic callouts, documents).

## Offline `.glb` Asset Recipe
- Use pure-Python `scripts/make_sample_glb.py` or export clean glTF 2.0 binary `.glb` (`<= 2 MB`, 4-byte aligned JSON+BIN chunks) and reference via `scene.glbProps` (with `anchors` for moving emission points like kettle spouts).

## 7-Gate Thresholds
- Gate 1: Outdoor (`skydome>=40m`, `skyline>=16`, `rooftops>=4`) / Indoor (`walls>=4`, `ceiling`, `floor`, `exterior_view`).
- Gate 2: `illegalFlatProps == []`, `standeesMissingDepthWrite == []`, and `solid3DPropCount >= 8`.
- Gate 3: Active physics telemetry + `rainHasGroundSplashes == true` when rain is enabled.
- Gate 4: `facadeAligned == true`, `pilasterCount >= 2`, `daytimeOpaqueWindowBoxes == 0`.
- Gate 5: Two independent backward-seek SHA-256 pairs match bit-for-bit.
- Gate 6: `-14.5 <= LUFS <= -13.5` and `True Peak <= -1.0 dBTP`.
- Gate 7: Subtitle bbox inside `top>=0.12, bottom<=0.78, left>=0.04, right<=0.85`.
