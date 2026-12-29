---
name: wit-terrain-motion
description: Configure, run, audit, and debug single- and multi-segment 2.5D terrain locomotion (flat, stairs down/up, ramps, platform-train gaps, landing brake & 90°/180° turns) for What If Thailand using WitTerrain (Phase 1) and WitTerrainPath (Phase 2) without rewriting per-episode stair hacks. ใช้เมื่อสร้างเส้นทางต่อเนื่องข้ามพื้นต่างระดับ เดินขึ้นลงบันได เลี้ยว 90°/180° ทางลาด ก้าวข้ามช่องรถไฟฟ้า หรือตรวจเท้าลอย/ไถล/เข่ากลับ/กล้องบัง
---

# What If Thailand — Universal Terrain Motion Skill (`wit-terrain-motion`)

คู่มือกลางสำหรับ AI ที่ใช้ `creative/library/terrain/` ทั้ง **Phase 1 (`WitTerrain`)** และ **Phase 2 (`WitTerrainPath`)** ข้ามทุก EP — **ไม่ Hardcode เฟรม EP001 ไม่ผูกกับ `G03` คนเดียว และไม่แก้ Engine กลางหรือคลังทีมอื่น**

> **Skill ต้นทางของทีมอื่น (อ้างอิงอย่างเดียว ไม่คัดลอกเนื้อหาซ้ำ):**
> - Direction: `wit/library/direction @ fa1de89` — `creative/library/direction/SKILL.md`
> - Assets: `wit/library/assets @ 6d97fc6` — `creative/library/assets/SKILL.md`
> - Motion: `wit/library/motion @ 316b90b` — `.agents/skills/wit-motion-reuse/SKILL.md`
> - Camera: `wit/library/camera @ 5390d9b` — `creative/library/camera/SKILL.md`
> - Audio: `wit/library/audio @ 13e8666` — `creative/library/audio/AUDIO_SELECTION_SKILL.md`
> - Integration: `wit/library/integration-pilot @ a4dd473` — `creative/library/integration/SKILL.md`

---

## 1. เลือกระหว่าง `WitMotion`, `WitTerrain` (Phase 1), และ `WitTerrainPath` (Phase 2)
- **พื้นราบเดี่ยว (`y = const`, ไม่มีช่องว่าง/ขั้น):** ใช้ `WitMotion.compile()` โดยตรง (`S01_FLAT` / `S06_LANDING_BRAKE_TURN` pass-through ไป `WitMotion`)
- **พื้นต่างระดับช่วงเดียว:** ใช้ `WitTerrain.compileTerrainTrack(cfg)` + `WitTerrain.poseFrame(track, f, camEye)`
- **เส้นทางต่อเนื่องหลายช่วง (เปลี่ยนพื้นผิว/ระดับ/เลี้ยว 90° หรือ 180°):** ใช้ **`WitTerrainPath.compilePathTrack(cfg)`** + **`WitTerrainPath.posePathFrame(track, f, camEye)`** โดยประกอบจาก JSON ใน `segments[]`

## 2. ลำดับสร้างเส้นทางใหม่จากคำอธิบายฉาก (Phase 2 Workflow)
1. **ค้นของเดิมก่อนเสมอ:** เปิด `.agents/skills/wit-motion-reuse/SKILL.md` (`316b90b`), ตรวจสิทธิ์ตัวละครใน `6d97fc6:creative/library/assets/library.py` (คง `internalOnly: true`), และตรวจ `examples/paths/p01..p05_*.json` ก่อนเขียนเส้นทางใหม่
2. **แปลงคำอธิบายฉากเป็น Parametric JSON** ตาม `schema.json` (`pathSchema`):
   - `id`, `pair` (`OUTFIT/HEAD`), `actor`, `heightM`, `fps: 24`, `start: [x, y, z]`, `startYawDeg` (`0=+Z, 90=+X, -90=-X, 180=-Z`), `leadFoot` (`"R"` | `"L"`), optional `endTarget`
   - ชนิด `segments[]` ที่รองรับ:
     - `flat`: `lengthM`, `surface`, `gait` (`"walk"` | `"run"` | `"decel"`), `speedMps`
     - `stairs`: `direction` (`"up"` | `"down"`), `stepCount`, `stepHeightM`, `stepDepthM`, `widthM`, `surface` *(ห้าม `gait: "run"`)*
     - `ramp`: `lengthM`, `slopeDeg` (`-35..35`, ≠0), `widthM`, `surface`
     - `landing`: `lengthM`, `widthM`, `surface`, `turnDeg` (`0`, `±90`, `±180`), `laneOffsetM` *(บังคับ `|laneOffsetM| >= 0.45` เมื่อ `|turnDeg| === 180`)*, `gait` (`"walk"` | `"decel"` | `"brake_stop"`)
     - `step_gap`: `gapM`, `stepHeightM`, `preSurface`, `surface`, `postLengthM`, `stopAtEnd`, `holdFrames`
3. **Validate ก่อนเสมอ:** เรียก `WitTerrainPath.validatePathConfig(cfg)` + `buildSegments(cfg)` (ถ้าใส่ `endTarget` จะเช็ก tolerance ด้วย) — **ห้ามเดาเรขาคณิตหน้างานที่ยังไม่ยืนยัน**
4. **เชื่อมกล้องติดตามจริง:** ใช้ `OneSceneCamera.objectLockTrack(f, bodyStates, { lagFrames, offset, fov, minY, targetLift })` จาก `.agents/skills/wit-stage-onescene/engine/camera_rig.js` — ห้ามผูกฟิสิกส์การเดินเข้ากับตำแหน่งกล้อง
5. **เชื่อมเสียงจริง (`13e8666`):** เรียก `WitTerrainPath.extractPathEvents(track, {actor, panFn})` แล้วส่งเข้า `13e8666:creative/library/audio/motion_audio_selector.py#resolve_timeline()` ตรง ๆ — ห้ามสร้าง Audio Selector ใหม่

> **ข้อจำกัดที่ปิดใช้งานใน Phase 2 (Validator ปฏิเสธทันที):**
> - บันไดเวียน / ทางโค้ง (`turnDeg` ที่ไม่ใช่ `0, ±90, ±180`)
> - วิ่งลง/ขึ้นบันไดเต็มสปีด (`stairs` ที่มี `gait: "run"`) — ต้องลดความเร็วผ่าน `landing` (`gait: "decel"`) ก่อนลงบันไดแบบ `P04`

## 3. หลักการล็อกเท้า, สะโพก และท่าเลี้ยว
- ดึงสัดส่วนจริงจาก `rig.sample('idleBreath', 0).profileSpec` (`R01–R08` รองรับตั้งแต่เด็ก `1.32 m` ถึงผู้ใหญ่ร่างใหญ่ `1.82 m`)
- **Support-foot lock:** ล็อก `fixedWorld` กับ `evalAt(x, z).y` (`0.0000 mm` slip)
- **Swing clearance:** ลงบันไดเคลียร์แนวนอนก่อนลด Y · ขึ้นบันไดยก Y พ้นลูกตั้งก่อนก้าวแนวนอน
- **Two-Pass Lipschitz Pelvis Envelope:** จำกัดขอบบนเอื้อมขาทั้ง `fixedWorld` และ `swingWorld` (`safeLegM = 0.935 * fullLeg`) + Slope limiter `maxStepY = 0.022 m/f` + 3-tap `[0.2, 0.6, 0.2]`
- **Subdivided Turn Footsteps (Phase 2):** แบ่งก้าวเข้า-จุดหมุน-ออกบน `90°` และโค้งครึ่งวงกลมบน `180°` ตาม `hRatio` และใช้ **shortest-angle smooth yaw interpolation** ไม่ให้เด็ก `1.32 m` ก้าวเกินระยะเอื้อมขา
- **Fixed-origin Standee Quad** (`768×768`, `ORIGIN_Y=530`, `DENSITY=1.45`) และคงการผูก `p.drawSkirt` / `leg.layer` สำหรับชุดกระโปรง (เช่น `W05/T05`)

## 4. ข้อผิดพลาดที่เคยพบจริงและวิธีป้องกัน
| ปัญหาที่เคยเจอ | สาเหตุ | วิธีป้องกัน |
| :--- | :--- | :--- |
| EP001 (`bf54b40`): ตัวตกเป็นขั้น `0.16 m/f` | เซต `mesh.position.y = STEP_FLOOR(i)` ตรง ๆ | ใช้ continuous pelvis elevation + Lipschitz reach envelope |
| EP001: ตัวเด้งตามเท้าแกว่ง | เปลี่ยนจุดยึด quad ด้วย `bounds.bottom` | ใช้ Fixed-origin Standee Quad เสมอ |
| Phase 1: `ikClamped` เมื่อ `directionDeg=0` | `static_side` ยึดแกน `+Z` ตายตัว | คำนวณกล้องอ้างอิง `basis.fwd` / `basis.left` |
| Phase 1: กระโปรง `W05` หายบน `S01`/`S06` | passthrough ข้ามการแนบ `p.drawSkirt` | แนบ `makeSkirtDrawer()` ในทั้ง `WitTerrain` และ `WitTerrainPath` |
| **Phase 2 (`P02` visual QA): ชานพักบน/Flight 2 บังรองเท้า** | เลี้ยว `90°` ไปทาง `+Z` ขึ้นสูง แต่กล้องอยู่ด้าน `+Z`/`+X` มองย้อนผ่านชานพัก | วางกล้อง `hasTurn90` ด้านข้างตั้งฉาก `-X` ของ Flight 2 (`[-3.35, 1.75, 0.30]`) และตรวจภาพจริงทุกมุมก่อนปิดงาน |
| Phase 2 (`P03`): สองช่วงบันไดซ้อนแกน Z | `laneOffsetM` น้อยกว่า `widthM` | ตั้ง `|laneOffsetM| > widthM` (เช่น `widthM=1.0, laneOffsetM=-1.20` ให้ช่องว่างกลางบันได `0.20 m`) |

## 5. แยกปัญหา Motion / Camera / Terrain / Seam
1. ดู `CAM_INVARIANCE` ใน `--test-only`: ถ้า `maxWorldDeltaM > 0` → มีการผูกกล้องเข้ากับฟิสิกส์โลก
2. เปิด `debug_overlay` (`yellow PELVIS`, `purple SEAM`, `green PLANT`, `cyan SWING`):
   - **รองเท้าถูกบังแต่ `footErr=0` / `clamped=false`:** เป็น **Camera Occlusion** → ย้ายมุมกล้องไปด้านเปิด (ห้ามไปแก้ฟิสิกส์ตัวละคร)
   - **`plantedSlipMm > 0` หรือ `minNosingClr < 0.005` หรือ seam `dY > 0.035`:** เป็น **Terrain/Path** (`terrain_path.js`)
   - **`nonFinite` หรือแขน/ลำตัวเพี้ยนบน `S01_FLAT`:** เป็น **Motion** (`316b90b:WitMotion.projectMaster`)
3. ตรวจ `events_table_p2.md`: ตรวจให้ `rejected == 0`, ไม่มี `FT_SHOE_SCUFF_WET_TILE` บนพื้นแห้ง, `holdViolations == 0`, `drift <= 1.0f` (`41.67 ms`)

## 6. คำสั่งเดียวสำหรับเรียกใช้ซ้ำ (`--phase 1 | 2 | all`, ค่าเริ่มต้น `2`)
ไม่มี Hardcoded Path / Worktree ส่วนตัว — `run_terrain.sh` จัดการ `output/.venv` และ auto-build `creative/pose_rig/output/f3-*.js` ให้อัตโนมัติ:

```bash
# ตรวจ Environment / Preflight อย่างเดียว
bash creative/library/terrain/run_terrain.sh --phase 2 --preflight-only

# รันทดสอบ Phase 1 regression (18 runs + EP001) + Phase 2 (15 runs + seams + 4 cams)
bash creative/library/terrain/run_terrain.sh --phase 2 --test-only

# เรนเดอร์หลักฐานครบชุด Phase 2 (1x + audio, 0.5x transitions, debug overlay, sheets)
bash creative/library/terrain/run_terrain.sh --phase 2 --workers 2

# รันทั้ง Phase 1 และ Phase 2 ต่อเนื่อง
bash creative/library/terrain/run_terrain.sh --phase all --workers 2
```
ตัวแปรเสริม: `WIT_PYTHON`, `WIT_PIP_ARGS`, `WIT_F3_DIR`, `CHROME`
