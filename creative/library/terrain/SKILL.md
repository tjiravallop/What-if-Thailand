---
name: wit-terrain-motion
description: Configure, run, audit, and debug multi-level 2.5D terrain locomotion (flat, stairs down/up, ramps, platform-train gaps, landing brake & turn) for What If Thailand using WitTerrain without rewriting per-episode stair hacks. ใช้เมื่อเดินขึ้นลงบันได พื้นลาดเอียง ก้าวขึ้นลงรถไฟฟ้า/ชานชาลา หรือตรวจปัญหาเท้าลอย/ไถล/เข่ากลับ/สะโพกกระโดดข้ามมุมกล้อง
---

# What If Thailand — Terrain Motion Skill (`wit-terrain-motion`)

คู่มือกลางสำหรับ AI ที่ใช้ `creative/library/terrain/` (`WitTerrain`) บนพื้นต่างระดับทุก EP — **ไม่ Hardcode เฟรม EP001 ไม่ผูกกับ `G03` คนเดียว และไม่แก้ Engine กลางหรือคลังทีมอื่น**

> **Skill ต้นทางของทีมอื่น (อ้างอิงอย่างเดียว ไม่คัดลอกเนื้อหาซ้ำ):**
> - Direction: `wit/library/direction @ fa1de89` — `creative/library/direction/SKILL.md`
> - Assets: `wit/library/assets @ 6d97fc6` — `creative/library/assets/SKILL.md`
> - Motion: `wit/library/motion @ 316b90b` — `.agents/skills/wit-motion-reuse/SKILL.md`
> - Camera: `wit/library/camera @ 5390d9b` — `creative/library/camera/SKILL.md`
> - Audio: `wit/library/audio @ 13e8666` — `creative/library/audio/AUDIO_SELECTION_SKILL.md`
> - Integration: `wit/library/integration-pilot @ a4dd473` — `creative/library/integration/SKILL.md`

---

## 1. เมื่อใดต้องเรียก Terrain Adapter
- **พื้นราบ (`y = const`, ไม่มีช่องว่าง/ขั้น):** ใช้ `WitMotion.compile()` โดยตรง (โหมด `flat` และ `landing_brake_turn` ใน `WitTerrain` ก็ pass-through ไป `WitMotion` เพื่อกัน Regression)
- **พื้นต่างระดับใด ๆ:** เรียก `WitTerrain.compileTerrainTrack(cfg)` + `WitTerrain.poseFrame(track, f, camEye)` เสมอ ได้แก่: `stairs_down`, `stairs_up`, `ramp_up_down`, `platform_step` (หรือ `floorHeightM != 0`)

## 2. วิธีค้นหา Motion เดิมก่อนสร้างใหม่
1. เปิด `.agents/skills/wit-motion-reuse/SKILL.md` (`316b90b`) และค้น `creative/library/motion/find.py` ก่อนเสมอ
2. ใช้ `WitMotion.masterIds` (`f3.idleBreath`, `f3.walk`, `f3.run`, `f3.brake`, `f3.turn`) และ `WitMotion.projectMaster` สำหรับลำตัวบน — **ห้ามสร้าง rig/ท่าเดินซ้ำหรือคัดลอก `f3-*.js`**
3. ตรวจสิทธิ์คู่ตัวละครผ่าน `6d97fc6:creative/library/assets/library.py` และคง `internalOnly: true`

## 3. วิธีเลือกพื้นและกำหนดระดับ (ห้ามเดาเรขาคณิตผลิตจริง)
- กำหนดค่าผ่าน `schema.json` ให้ครบ: `scenario`, `pair`, `heightM`, `fps: 24`, `floorHeightM`, `directionDeg`, `surface` (`landing_tile` | `concrete_stairs` | `street_asphalt` | `train_floor` | `wet_tile`)
- บันไดต้องมี `stepHeightM`, `stepDepthM`, `stepCount` ที่วัด/อนุมัติแล้ว · ทางลาดต้องมี `slopeDeg`, `rampLengthM` · ชานชาลาต้องมี `stepHeightM`, `gapM`
- `validateTerrainConfig()` จะ throw ทันทีถ้าขาดค่าเรขาคณิต — **ถ้าข้อมูลหน้างานยังไม่ครบให้แจ้ง `00/02` ห้ามเดาค่า**

## 4. วิธีล็อกเท้าและรักษาระดับสะโพก
1. ดึงสัดส่วนจริงจาก `rig.sample('idleBreath', 0).profileSpec` (`thigh`, `shin`, `limbWidth`, `torsoWidth`, `stride`) — รองรับ R01–R08 ทุกความสูง
2. ล็อกเท้าข้างรับน้ำหนัก (`fixedWorld`) กับพื้น `surface.evalAt(x, z).y` ตลอดช่วง stance (`0.0000 mm` slip)
3. สร้างเส้นทางเท้าแกว่ง (`swingWorld`) ตามทิศ: **ลง** เคลียร์แนวนอนพ้นจมูกขั้นก่อนแล้วค่อยลด Y · **ขึ้น** ยก Y พ้นลูกตั้งก่อนแล้วค่อยก้าวแนวนอน
4. คำนวณ `pelvisWorldY` จาก `baseSurfaceY` ต่อเนื่อง + ขอบเขตเอื้อมขาแบบ camera-independent (`U[f]` จากทั้ง `fixedWorld` และ `swingWorld`, `safeLegM = 0.935 * fullLeg`) + **Two-Pass Lipschitz Slope Limiter (`maxStepY = 0.022 m/f`)** + smoothing `[0.2, 0.6, 0.2]`
5. แก้ขาด้วย **unequal 2-bone analytic leg IK** (Law of Cosines ใช้ `L1=thighP9`, `L2=shinP9`) พร้อม 3D ray-plane projection และเข่าโค้งไปด้านหน้ากายวิภาค (`side = sin(legYaw)`)
6. ใช้ **Fixed-origin Standee Quad** (`createStandeeQuad`: `SIZE=768, ORIGIN_Y=530, DENSITY=1.45`) ตลอดช็อต

## 5. ข้อผิดพลาดที่เคยเกิดจาก EP001 (`bf54b40`)
1. เอา `STEP_FLOOR(i)` ไปเซต `mesh.position.y` ตรง ๆ → ตัวตกเป็นขั้น `0.16 m` ในเฟรมเดียว
2. ใช้ `bounds.bottom` เปลี่ยนจุดยึด quad รายเฟรม → ตัวละครเด้งเวลาเท้าแกว่งสูง/ต่ำ
3. Hardcode ค่ากระดูก `L=61` และ `origin/hip=123.5` → ใช้กับเด็ก (`R04`) หรือผู้ใหญ่ร่างใหญ่ (`R06`) ไม่ได้
4. คำนวณ camera `static_side` แบบยึดแกน `+Z` ตายตัว → เมื่อ `directionDeg=0` กล้องหันหน้าตรง ทำให้ perspective ยืดขาเกิน (`stretch=1.10`)
5. ใช้ softplus ดึงเฉพาะ `fixedWorld` หรือ smooth หนาเกินไป → เกิด `pelvisDY` กระโดด `50–91 mm/f` หรือ `ikClamped` เล็กน้อย `1–5%` กับเท้าแกว่ง

## 6. สาเหตุและวิธีป้องกันการเกิดซ้ำ
- **ไม่ผูกฟิสิกส์กับกล้อง:** คำนวณ `root`, `pelvisWorldY`, `fixedWorld`, `swingWorld` ให้เสร็จใน `compileTerrainTrack()` ก่อนเข้า `poseFrame(track, f, camEye)` เสมอ และตรวจ `CAM_INVARIANCE` (`maxWorldDeltaM == 0.000000000`)
- **3D joints ครบ 3 แกน:** `leg.heel` และ `leg.toe` ต้องคง `[x, y, z]` ครบเพื่อผ่าน `WitMotion.joints` validation
- **Lipschitz envelope:** ใช้ขอบบนเอื้อมขาทั้งสองเท้า + forward/backward pass จำกัดความชัน `<= 0.022 m/f`
- **Heading-relative camera:** ผูกมุมกล้องทดสอบกับ `track.surface.basis` (`fwd`, `left`) เสมอ

## 7. วิธีตรวจเฉพาะส่วนที่เปลี่ยน
| สิ่งที่เปลี่ยน | คำสั่งขั้นต่ำที่สุด |
| :--- | :--- |
| ย้ายเครื่อง / เปลี่ยน env | `bash creative/library/terrain/run_terrain.sh --preflight-only` |
| แก้ `terrain_adapter.js` / `schema.json` / actor | `bash creative/library/terrain/run_terrain.sh --test-only` *(ตรวจ 18 runs + 4 cams + EP001 ใน ~45 วินาที)* |
| แก้ `terrain_stage.js` / Audio / ส่งมอบ | `bash creative/library/terrain/run_terrain.sh --workers 2` + ตรวจภาพ `contact_sheet.jpg`, `camera_compare.jpg`, `debug_S02_mid.png` |

## 8. วิธีส่ง Event ให้ระบบเสียง (`13e8666`)
- เรียก `WitTerrain.extractTerrainEvents(track, {actor, panFn})` เพื่อสร้าง `events` และ `hold_windows` (`per_actor_dict`)
- ส่งต่อเข้า `13e8666:creative/library/audio/motion_audio_selector.py#resolve_timeline()` ตรง ๆ — **ห้ามสร้าง Audio Selector ใหม่ ห้ามเดาเสียงที่ไม่มี และห้าม fallback เสียงพื้นเปียกบนพื้นแห้ง**
- เก็บ field เสริมแบบ backward-compatible ตาม `contract_proposal.json` (`ground_height`, `step_index`, `slope_angle`, `terrain_segment`)

## 9. วิธีแยกปัญหา Motion / Camera / Terrain
1. **รัน `--test-only` ดู `CAM_INVARIANCE`:** ถ้า `maxWorldDeltaM > 0` → ปัญหาอยู่ที่การ coupling กล้องกับฟิสิกส์ (`poseFrame` / `terrain_stage.js`)
2. **เปิด `debug_overlay` (`green PLANT`, `cyan SWING`, `yellow PELVIS`):**
   - ขาเหยียด/หดผิดปกติแต่ `footContactErrorMm == 0` → **Camera/Projection** (เช็กว่ากล้องอยู่หน้าตรงเกินไปหรือ `perspScale` ชนขอบ)
   - `plantedSlipMm > 0` หรือ `minNosingClearanceM < 0.005` → **Terrain** (`compileTerrainTrack` / `planFootsteps` / `surface.evalAt`)
   - `nonFinite` หรือแขน/ลำตัวเพี้ยนบนพื้นราบ `S01_FLAT` → **Motion** (`316b90b:WitMotion.projectMaster`)

## 10. วิธีเรียกใช้ซ้ำใน EP ใหม่ด้วยคำสั่งเดียว
- **ไม่มี Hardcoded Path / Worktree ส่วนตัว:** สคริปต์จะสร้าง `output/.venv` จาก `requirements.txt` และ auto-build `creative/pose_rig/output/f3-*.js` ผ่าน `node creative/pose_rig/build.mjs` อัตโนมัติ
```bash
bash creative/library/terrain/run_terrain.sh --preflight-only
bash creative/library/terrain/run_terrain.sh --test-only
bash creative/library/terrain/run_terrain.sh --workers 2
```
ตัวแปรเสริม: `WIT_PYTHON`, `WIT_PIP_ARGS` (offline wheelhouse), `WIT_F3_DIR`, `CHROME`
