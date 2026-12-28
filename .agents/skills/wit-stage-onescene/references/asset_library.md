# Central 3D Scene & GLB Prop Library (`wit-stage-onescene`)

All packs and `.glb` hero props live inside `.agents/skills/wit-stage-onescene/` and resolve automatically via `onescene.py` `resolve_asset()` (`scene_dir` -> `REPO_ROOT` -> `SKILL_DIR`). Any episode or external studio runner (including Architecture A / Codex Studio) can load them directly with zero duplicate code.

## Reusable Scene Packs (`packs/pack_factory_ep003.js` → `window.OneScenePackFactory`)

| Pack Key (`scene.pack`) | Builder | Enclosure | Refs | Key Interactive Controls (`fx.*State`) |
|---|---|---|---|---|
| `factory_line` | `createFactoryLine3D(T, toonGrad, opts)` | `indoor` | `T47`, `T48`, `N02`, `P02`, `SCAN` | `loadingDoor` / `loadingDoorAt`, `boxSlide` / `boxSlideAt`, `snagDeg`, `machineStopFrame`, `tableVibrateRange`, `phoneFallFrame`, `scannerRejectFrames`, `scannerPassFrame` |
| `factory_gatehouse` | `createFactoryGatehouse3D(T, toonGrad, opts)` | `outdoor` | `N01` | `pedestrianDoor` / `pedestrianDoorAt`, `gateShakeFrames`, `reverseLights`, `packOpts.includeShuttle` |
| `night_shuttle` | `createNightShuttleBus3D(T, toonGrad, opts)` | `transit` | `N03`, `P01` | `floorKnockFrames`, `luggageHatch` / `luggageHatchAt`, `reverseLights` |
| `prop_turntable` | Built into `stage_runtime.js` | `indoor` | Gallery | Automatic pedestals under each `glbProps` entry for studio prop QA |
| *(default)* | `pack_indoor_room.js` (`thai_tea_room`) | `indoor` | Demo #3 | Backward-compatible Thai tea room |

### Single-Prop Modular Spawner (`createFactoryPropsKit3D`)
```js
OneScenePackFactory.createFactoryPropsKit3D(THREE, toonGrad, name, opts)
// name ∈ ['stainless_table', 'roller_conveyor', 'open_box', 'badge_scanner', 'emergency_stop', 'safety_cage', 'pendant_lamp']
```

### Spatial Continuity Guardrails Locked In Code
- **`N02` (`factory_line`):** Loading Bay (`ห้องโหลดของ`) is ALWAYS on the **LEFT (`x < -1.8`)** with sliding door + pass-through hatch marked by **white masking tape (`snag_white_tape`)**. Main packing line & green safety walkway are **CENTER**. Worker Escape Exit (`ทางออก • EXIT`) is **RIGHT (`x = +6.9`)**.
- **`N01` (`factory_gatehouse`):** Big vehicle gate chained & padlocked from the **INSIDE (`z = -0.10`)** is **LEFT/CENTER (`x ∈ [-3.6, +0.95]`)**. Separate pedestrian side door (`x ∈ [+1.25, +2.35]`) and security guard booth (`ป้อมยาม`) are **RIGHT**.
- **`N03` / `P01` (`night_shuttle`):** Cream/navy night shuttle bus (`7.2m`). **Row 3 Right** seat displays the iconic **duct-tape X patch**. Center aisle floor has the **metal inspection hatch seam** (`[0, 0.73, +0.45]`). Exterior right side (`+X`) houses the hinged **under-floor luggage bay**.

### Live Attachment Anchors (`glbProps[].attachTo`)
Inside `factory_line`, any `.glb` prop can attach directly onto a moving assembly:
- `"attachTo": "box_inside"` — rides inside the hollow 5-slab cardboard box on the roller conveyor (walls genuinely occlude the phone from low/side angles!).
- `"attachTo": "table_surface"` — vibrates and drops off the stainless steel table via `fx.factoryState.tableVibrateRange` + `phoneFallFrame`.
- `"attachTo": "table_lunch"` — replaces the built-in lunchbox automatically.
- `"attachTo": "scanner_badge"` — mounts right over the `"แตะบัตร"` reader pad.

## Central Offline `.glb` Hero Props (`assets/ep003/` & `assets/catalog.json`)

Generated cleanly with pure-Python `scripts/build_ep003_glb_library.py` (`glTF 2.0`, `< 33 KB` each, multi-material F3 toon + `emissiveFactor` + `doubleSided` support):

| ID | Path | Default H | Anchors | EP003 Usage |
|---|---|---:|---|---|
| `phone_light` | `assets/ep003/phone_light.glb` | `0.16 m` | `screenCenter`, `topEdge` | Q13–22 vibrating light phone |
| `phone_red_case` | `assets/ep003/phone_red_case.glb` | `0.16 m` | `screenCenter`, `lanyardLoop` | Q24–32 red-case lure phone inside box |
| `phone_dark_guard` | `assets/ep003/phone_dark_guard.glb` | `0.16 m` | `screenCenter` | Q35 rugged dark guard phone |
| `padlock_chain` | `assets/ep003/padlock_chain.glb` | `0.17 m` | `keyhole`, `shackleTop` | Q01/Q07/Q33–34 brass padlock & steel chain |
| `small_gate_key` | `assets/ep003/small_gate_key.glb` | `0.10 m` | `ringHole`, `bladeTip` | Q01/Q34 pedestrian gate key |
| `lunchbox_spoon` | `assets/ep003/lunchbox_spoon.glb` | `0.10 m` | `lidCenter`, `spoonTip` | Q21 stainless lunchbox & rattling spoon |
| `factory_cardboard_box` | `assets/ep003/factory_cardboard_box.glb` | `0.36 m` | `insideFloor`, `snagCorner` | Q11/Q24–31 hollow open shipping box |
| `walkie_talkie` | `assets/ep003/walkie_talkie.glb` | `0.24 m` | `antennaTip`, `pttButton` | Q07 guard two-way radio |
| `staff_lanyard_badge` | `assets/ep003/staff_lanyard_badge.glb` | `0.36 m` | `cardCenter`, `tapeMark` | G03 yellow-tape ID badge (EP001–003) |

*(Also referenced in `catalog.json`: `thai_kettle.glb` from Demo #3.)*

## Copy-Paste `scene.json` Snippet
```json
{
  "id": "ep003_line_example",
  "enclosure": "indoor",
  "pack": "factory_line",
  "nightMode": true,
  "totalFrames": 240,
  "fps": 24,
  "glbProps": [
    {"id": "phone_red", "path": "assets/ep003/phone_red_case.glb", "heightM": 0.18, "attachTo": "box_inside", "rotation": [-1.57, 0, 0]},
    {"id": "phone_light", "path": "assets/ep003/phone_light.glb", "heightM": 0.18, "attachTo": "table_surface", "rotation": [-1.57, 0, 0]},
    {"id": "lunchbox", "path": "assets/ep003/lunchbox_spoon.glb", "heightM": 0.12, "attachTo": "table_lunch"}
  ],
  "fx": {
    "factoryState": {
      "machineStopFrame": 30,
      "tableVibrateRange": [45, 95],
      "phoneFallFrame": 96,
      "boxSlideAt": {"f0": 100, "f1": 180, "from": 0.0, "to": 0.58},
      "loadingDoorAt": {"f0": 180, "f1": 210, "from": 1.0, "to": 0.0}
    }
  }
}
```
