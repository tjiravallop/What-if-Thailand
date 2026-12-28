---
name: wit-stage-onescene
description: Build True HD-2D 2.5D One-Scene vertical storytelling reels (60-150s) from a declarative scene.json using deterministic WebGL2 Three.js, full 3D props/architecture (360 enclosure), offline .glb support, Verlet soft-body cloth & indoor/outdoor physics FX, 3D-waypoint character acting, 2d_insert cutaways, Cinema-Clean Safe-Zone Thai subtitles, voice-driven Foley ducking, multi-worker parallel rendering, and 7-Gate Auto-QA. ใช้สำหรับสร้างฉาก 2.5D เดี่ยวคุณภาพสูง มุมกล้องหลากหลาย ฟิสิกส์กระดาษ/ฝนกระทบพื้น/กระจกร้าว/โคมไฟแกว่ง/เทน้ำชา และแพ็กต่อเข้า wit-production
---

# One-Scene True HD-2D Engine (`wit-stage-onescene`)

Reusable, theme-agnostic One-Scene 2.5D engine driven by declarative `scene.json` and `scripts/onescene.py`. Works standalone for any channel/topic or bridged into `wit-production` (`episode.json` + P2-E CI) via `--export-wit-shot`.

## Non-Negotiable Visual & Technical Rules (Proven Across Demos #1–#3)
1. **True HD-2D Hierarchy & Standee Z-Depth:** ONLY characters (`P9` F3 or generic 2D cutout) are 2D Smart Standees with silhouette shadows. Every `character_standee` MUST set `alphaTest: 0.42, depthTest: true, depthWrite: true` (`renderOrder = 3`) + matching `customDepthMaterial` (`alphaTest: 0.42`) so ground FX/ripples are cleanly occluded behind bodies/legs. ALL architecture, roofs, vehicles, furniture, carts, shrines, bins, cables, and lightboxes MUST be solid 3D meshes (`propType: '3d_solid'`). Existing PNGs are decals on 3D geometry only (`decal_on_3d`).
2. **Mandatory 360° World Enclosure:** Outdoor stages require `skydome_360` + `skyline_3d` ring (high-res `512×1024` fine window texture, never blocky) + `rooftop_3d`. Indoor stages require `4` solid walls + ceiling + floor + exterior window/view.
3. **Aligned Facades & Party-Wall Pilasters:** Multi-bay shophouses sharing a facade texture MUST lock uniform floor-to-floor height (`facadeH`), add solid 3D concrete party-wall pilasters at every bay boundary, vary height ONLY above the roofline (parapets/tanks/sheds), and hide night window overlays completely during daytime (`daytimeOpaqueWindowBoxes === 0`).
4. **4-Layer Rain System & Occlusion:** Whenever rain is active, use `createRainSystem`: (1) slanted streaks (`renderOrder = 5`), (2) 12-segment vertex-color fading circular ground ripples + 3-ray splash crowns (`renderOrder = 4`, `depthTest: true, depthWrite: false` — occluded behind standees), (3) low-altitude bounce mist (`renderOrder = 4`), and (4) delicate cap/head/shoulder bounce flecks on outdoor actors (`actorSplashMesh`, `renderOrder = 5`).
5. **Live `.glb` Anchor Binding for Liquid/FX Emitters:** Never hardcode world coordinates for pouring liquid or FX emitted from tilting/moving `.glb` props. Declare normalized local `anchors` (e.g. `anchors.spoutTip`) in `scene.glbProps`, update the prop transform + `updateMatrixWorld(true)` BEFORE reading `getWorldPosition()`, and feed `liveSpoutPos` into `createLiquidPour` (dynamic tapered ballistic stream with scrolling specular texture + meniscus beads).
6. **Hero 3D Prop Continuity Over Flat `2d_insert` Swaps:** Never swap an existing 3D hero prop (e.g., Thai iced-tea glass) to a flat cartoon `2d_insert` for a close-up drop/spill/break. Animate and shoot the **exact same 3D rig** (`glassRig`, detaching ice cubes, toon-shaded 3D splash droplets) with a macro slow-motion 3/4 camera push. Reserve `2d_insert` strictly for non-3D graphics (maps, phone UI, documents, comic callouts).
7. **Verlet Soft-Body Cloth & 100% Determinism:** Falling papers/leaves MUST use pre-simulated deterministic Verlet soft-body cloth (`simulateClothSheet`), never rigid flat cards. Zero `Math.random()` anywhere; all physics/particles/cameras evaluate purely from frame `f` so multi-worker chunk rendering and backward seeks are bit-exact.
8. **Stills-First Visual QA & Paid TTS Opt-In Only:** Always run `--stills-only --extra-frames ...` and visually inspect the contact sheet + close-up probes BEFORE launching a full multi-worker video render. Never invoke paid TTS APIs automatically; only when `--tts` is explicitly requested by the owner.

## Optional Cinematic Look-Dev & Acting/Camera (Opt-In)
All 5 upgrades below are **disabled by default** and enabled purely per-scene via `scene.json` (omitting them preserves legacy visuals, 2D, and `corridor_v1` behavior bit-for-bit). See [scene_schema.md](references/scene_schema.md) for exact keys:
1. **Volumetric God Rays + Floating Dust Motes** (`fx.volumetricShafts[]`): Dual fluted additive light-shaft cones + deterministic twinkling dust `THREE.Points` (`role: 'light_halo'`, `renderOrder = 6`).
2. **Real-Time Planar Water / Wet-Floor Reflection** (`fx.waterReflection`): Half-res mirrored `WebGLRenderTarget` (`role: 'wet_reflection'`, `renderOrder = 2`) with multi-ring rain-ripple distortion, 7-tap vertical neon smear blur, puddle noise, and Fresnel grazing boost.
3. **Micro Impact-Frame & Trauma Camera Shake** (`impacts[]`): Hitstop freeze-frame (`simFrame`), decaying trauma shake + FOV punch (real frame `f`), adaptive B&W silhouette hit-frame with 40 alternating radial speedlines (vignette skipped on pure B&W `df === 0`), and decaying RGB chromatic split.
4. **Lip-Sync + Auto-Blink + 3D `lookAt` Head Turn** (`actors[].speakCues`, `waypoints[].lookAt`/`blink`/`mouthOpen`, `audio.voiceCues[].actorId`): Normalized per-frame PCM WAV RMS envelopes (`extract_audio_envelopes`) with deterministic `speakCues` fallback, cheek-skin-matched 3-stage mouth & closed-eye blink calibrated to P9 `portrait()` front and mirrored 3/4 views, and native P9 `look` bearing turn.
5. **True 3D Depth-Buffer Bokeh DoF** (`depthOfField[]`): Hardware `DepthTexture` + 16-tap Vogel golden-angle disk shader in an isolated `postScene` with foreground silhouette protection and highlight bokeh boost (supersedes 2D `rackFocus` only when present).

**Cross-Team Pinning Note:** `wit-production` (`bts_visual.py`) pins `engine/glb_loader.js` by SHA-256 (`LOADER_PIN`). Keep API signatures (`parseGLB`, `b64ToArrayBuffer`) stable and always report new SHA-256 + commit SHA before changing `LOADER_PIN`.

## CLI Workflow (`scripts/onescene.py`)
```bash
# 1. Static pre-browser lint (JSON)
python3 scripts/onescene.py --scene scene.json --lint --json

# 2. Check 3D bounding boxes & near-lens camera blockers
python3 scripts/onescene.py --scene scene.json --dump-layout

# 3. Fast QA stills (contact sheet + extra probes, checks Gates 1-5 & 7)
python3 scripts/onescene.py --scene scene.json --stills-only --width 360 --extra-frames 30 186 250 256

# 4. Full render with parallel multi-worker chunking (draft|preview|master)
python3 scripts/onescene.py --scene scene.json --preset preview --workers auto --version-tag v1

# 5. Partial re-render of a single beat or frame range
python3 scripts/onescene.py --scene scene.json --beats b2,b3 --workers 2

# 6. Export shot bundle into wit-production
python3 scripts/onescene.py --scene scene.json --preset preview --export-wit-shot out/wit_shot/
```

## 7-Gate Auto-QA Contract
- **Gate 1 — 360° Enclosure:** Skydome/Skyline/Rooftops (outdoor) or 4 walls + ceiling + floor + exterior view (indoor).
- **Gate 2 — Zero Illegal 2D Props & Standee Depth:** `illegalFlatProps === []`, `standeesMissingDepthWrite === []`, and `solid3DPropCount >= 8`. Every `PlaneGeometry` mesh must use an allowed role (`character_standee`, `cloth_softbody`, `ground_surface`, `puddle_fx`, `wet_reflection`, `light_halo`, `decal_on_3d`, `contact_ao`, `steam_fx`, `glass_pane`).
- **Gate 3 — Physics & Rain Ground-Splash:** Verifies active cloth/pendulum/fracture/pour telemetry and `rainHasGroundSplashes === true` when rain is enabled.
- **Gate 4 — Facade Alignment & No-Seam:** `facadeAligned`, `pilasterCount >= 2`, `daytimeOpaqueWindowBoxes === 0` on all shophouse rows.
- **Gate 5 — Double Seek Determinism:** Two independent backward-seek SHA-256 checks must match bit-for-bit.
- **Gate 6 — Strict Audio Mastering:** `-14.0 ± 0.5 LUFS` and `True Peak <= -1.0 dBTP` via two-pass `loudnorm` + `alimiter(level=false:latency=true)`.
- **Gate 7 — Safe-Zone Subtitles:** TikTok/Reels margins (`top >= 12%`, `bottom <= 78%`, `right <= 85%`).

## Module Layout
- `engine/`: `toon_3d_core.js`, `glb_loader.js`, `physics_fx.js`, `camera_rig.js`, `hd2d_post.js`, `stage_runtime.js`, `foley_synth.py`
- `packs/`: `pack_bkk_street.js`, `pack_indoor_room.js`, `pack_thai_mart.js`, `pack_factory_ep003.js`
- `assets/`: `catalog.json`, `ep003/*.glb` (9 reusable offline multi-material EP003 hero props)
- `scripts/`: `onescene.py`, `make_sample_glb.py`, `build_ep003_glb_library.py`
- `templates/scene.json`
- References: [scene_schema.md](references/scene_schema.md), [asset_library.md](references/asset_library.md), [lookdev_and_qa.md](references/lookdev_and_qa.md), [wit_bridge.md](references/wit_bridge.md)
