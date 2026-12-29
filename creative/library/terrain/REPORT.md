# รายงานผล QA และข้อจำกัด — Terrain Motion Phase 1 & Phase 2

- **Branch:** `wit/library/terrain`
- **Phase 1 Pushed Base SHA:** `27b1d12b0b0705013c882a6b474384b3fa0f8418` *(ยืนยัน `git ls-remote origin wit/library/terrain` ตรงกันแล้ว)*
- **สถานะสิทธิ์:** `internalOnly: true` · `commercialLicenseApproved: false` *(ไม่แตะ `CAST-01` และไม่ย้ายบท `YUM`)*
- **คลังอ้างอิง Read-only:** `bf54b40` (Stair Fix), `316b90b` (Motion), `5390d9b` (Camera), `6d97fc6` (Assets), `13e8666` (Audio), `fa1de89` (Direction), `a4dd473` (Integration)
- **Direction & Camera IDs ที่ตรวจยืนยัน:** `DIR-CH-01`, `DIR-RX-03`, `DIR-ST-02`, `DIR-CT-01` · `CAM-MV-03`, `CAM-AC-01`, `CAM-QA-01`

---

## (A) ผลการทดสอบที่ผ่านการวัดเชิงตัวเลข (Measured Quantitative QA)

*เกณฑ์เข้มงวดไม่ปรับลด: `slip <= 0.1 mm`, `footErr <= 1.0 mm`, `pelvisDY <= 0.035 m/f`, `minNosingClr >= 0.005 m`, `stretch <= 1.01`, `kneeReversed = 0`, `ikClamped = 0`, `skirtFail = 0`, `nonFinite = 0`, `audioDrift <= 41.67 ms (1.0f)`*

### A.1 Phase 1 Regression (รันซ้ำภายใน Phase 2 — `run_terrain.py --test-only`)
- **Matrix 6 สถานการณ์ × 3 ตัวละคร (`18/18 PASS`):** `S01_FLAT`, `S02_STAIRS_DOWN`, `S03_STAIRS_UP`, `S04_RAMP_UP_DOWN`, `S05_PLATFORM_STEP`, `S06_LANDING_BRAKE_TURN` — `slip=0.0000 mm`, `dY<=22.0 mm/f`, `clr>=0.014 m`, `str<=0.9503`, `rev=0`, `clmp=0`
- **4-Camera World-Space Invariance:** `S02_STAIRS_DOWN = 0.000000000 m` · `S03_STAIRS_UP = 0.000000000 m`
- **EP001 Asok Stair Regression (`REF_EP001_ASOK_STAIRS`, ไม่มี Hardcode เฟรม EP001):** `pass=True`, `anomalies=[]`, `slip=0.0000 mm`, `dY=22.0 mm/f`, `nosingClr=0.014 m`

### A.2 Phase 2 Matrix — 5 เส้นทางต่อเนื่อง × 3 ตัวละคร (`15/15 PASS`, หลังปรับมุมกล้อง `P02`)
| เส้นทาง (`examples/paths/`) | `W05/T05` (`R02`, `1.68 m`, Skirt) | `05/05A` (`R06`, `1.82 m`, Sturdy) | `04/04A` (`R04`, `1.32 m`, Child) | ผล |
| :--- | :--- | :--- | :--- | :---: |
| **`P01_FLAT_STAIRS_LANDING_WALK`** (`flat→down4→land→asphalt`) | `f=125`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9412` | `f=125`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9415` | `f=165`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9360` | **PASS (3/3)** |
| **`P02_STAIRS_UP_TURN90_UP`** (`up3→90°L→up3`, กล้อง `-X`) | `f=178`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9753` | `f=178`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9858` | `f=178`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9854` | **PASS (3/3)** |
| **`P03_STAIRS_DOWN_UTURN180_DOWN`** (`down3→180°U→down3`) | `f=215`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9320` | `f=215`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9325` | `f=259`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9360` | **PASS (3/3)** |
| **`P04_RUN_DECEL_STAIRS_DOWN`** (`run→decel→down4→land`) | `f=127`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9359` | `f=120`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9523` | `f=161`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9398` | **PASS (3/3)** |
| **`P05_RAMP_STEP_STOP`** (`ramp+9.5°→land→gap+0.16m→stop`) | `f=130`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9445` | `f=119`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9497` | `f=165`, `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.9485` | **PASS (3/3)** |

*หมายเหตุตัวเลข `P02`: หลังเปลี่ยนกล้อง `tracking` จากมุม `+Z` ไปด้านข้างตั้งฉาก `-X` ค่า `str` เพิ่มขึ้นจาก `0.948` เป็น `0.975–0.986` ตามการเปลี่ยนมุมมอง perspective (ยังต่ำกว่าเกณฑ์ `1.01`, `clmp=0`, `rev=0`) โดยพิกัดโลกไม่เปลี่ยน (`0.000000000 m`)*

### A.3 Segment Seam Audit, 4-Cam Invariance, Validator & Determinism
- **Segment Seam Audit (51 รอยต่อ = `5 paths × 3 actors`):** `maxDY = 0.022 m/f`, `maxSlip = 0.0000 mm`, `maxFootErr = 0.0000 mm`, `maxStr = 0.9763`, `anyClamped = False`, `anyReversed = False`
- **4-Camera World-Space Invariance (`static_side`, `front_oblique`, `rear_oblique`, `tracking`):**
  - `P02_STAIRS_UP_TURN90_UP`: **`maxWorldDeltaM = 0.000000000`** (`invariant = True`, ผ่านครบ 4 มุมกล้อง)
  - `P03_STAIRS_DOWN_UTURN180_DOWN`: **`maxWorldDeltaM = 0.000000000`** (`invariant = True`, ผ่านครบ 4 มุมกล้อง)
- **`leadFoot` Check:** `R → firstFootSide = -1`, `L → firstFootSide = +1` (PASS)
- **Invalid Config Rejects (5/5):** `stairs_with_run_gait`, `uturn180_missing_laneOffsetM`, `missing_surface`, `spiral_turn45_disabled`, `endTarget_mismatch`
- **Backward-Seek Determinism Hashes:** `P01 F62=6013126a2632`, `P02 F89=9d7c19d4d0a3`, `P03 F107=a2bd4cdb1dbb`, `P04 F63=89670cb1f7eb`, `P05 F65=d6ff983f85be`
- **Sanitized Clean-Env Preflight (`env -i`):** **`PREFLIGHT_OK`** (`exit 0`, `f3=existing_local`, `browser=chrome`, Python `3.12.16`, Node `v22.23.5`, FFmpeg `6.1.1`)
- **Showcase Video (`ffprobe`):** `32.29s` (`775f` @ `24fps`, `540×960`, `h264 + aac 48kHz stereo`), `SHA-256 = 3185bda67558a8a801155de4556df4c96f8cce7c4355056760248666ec072784`

### A.4 การเชื่อมสัญญาเสียง (`13e8666:motion_audio_selector.py`)
- **`accepted = 64` · `rejected = 0` · `holdWindowViolations = 0` · `maxDrift = 0.48 ms` (`0.012f <= 1.0f`)**
- **ไม่พบ `FT_SHOE_SCUFF_WET_TILE` บนพื้นแห้ง** และเปลี่ยนพื้นผิวอัตโนมัติระหว่างช่วง (`landing_tile` ↔ `concrete_stairs` ↔ `street_asphalt` ↔ `train_floor`)
- **แยกตาม `(sound_id, type)` จาก `manifest_p2.json`:**
  - `FT_LANDING_TILE_RUBBER`: **`31`** = `29 foot_contact` + **`2 dry turn_pivot`** (`F208` `P02 seg#2 R.toe`, `F405` `P03 seg#2 L.toe`)
  - `FT_CONCRETE_STAIRS_RUBBER`: **`20`** (`foot_contact`)
  - `FT_STREET_RUN_ASPHALT`: **`9`** (`foot_contact`)
  - `FT_TRAIN_FLOOR_VINYL`: **`2`** (`foot_contact`)
  - `FT_HEEL_PLANT_BRAKE`: **`2`** (`brake_stop`: `F564` `P04 seg#1 R.heel y=0.64m`, `F759` `P05 seg#3 R.heel y=0.1526m`)
- ตารางรายเฟรม: [events_table_p2.md](events_table_p2.md)

---

## (B) ผลการตรวจด้วยสายตาจากภาพจริง (Visual Inspection Results)

ตรวจด้วยสายตาจริงผ่าน `terrain_p2_contact_sheet.jpg`, `terrain_p2_camera_compare.jpg`, และ `debug_P02..P05.png` (แยกจากผลวัดเชิงตัวเลข):

1. **ปัญหาจริงที่สายตาพบและแก้แล้ว (`P02` 90° L-Turn Camera Occlusion):**
   - **รอบแรก:** กล้อง `tracking` ฝั่ง `+Z` ถูกขั้น Flight 2 (เดินขึ้นเข้า `+Z`) บังข้อเท้า/รองเท้าบน `F089`, `F214`, `F263` แม้ตัวเลขเชิงฟิสิกส์จะผ่านทั้งหมด
   - **รอบลอง 2 (`+X/+Z`):** `F089`, `F138`, `F170` เปิดโล่ง แต่ `F042` (Flight 1) ยังถูกชานพักบนบังบางส่วน
   - **รอบลอง 3 (`-X/+Z`):** `F042`, `F089`, `F170` โล่ง แต่ `F138` ถูกขอบชานพักบน (`z >= 0.79`) บังบางส่วน
   - **แก้สุดท้าย (ด้านข้างตั้งฉาก `-X`, `trackOffset=[-3.35, 1.75, 0.30]`):** เรนเดอร์เฉพาะ `P02` ใหม่ 178 เฟรม — ตรวจ `terrain_p2_contact_sheet.jpg` (`F167`, `F214`, `F263`) และ `debug_P02_turn90.png` (`F089`) ยืนยัน **ไม่ถูกบังทั้ง Flight 1, ชานพักเลี้ยว 90°, Flight 2, และชานพักบน** เส้นสะโพกสีเหลืองต่อเนื่องผ่านจุด seam สีม่วงทุกจุด
2. **ผลตรวจภาพ `P01`, `P03`, `P04`, `P05` และเปรียบเทียบ `P03` 4 กล้อง / 3 ตัวละคร:**
   - **`P01`:** รองเท้าแตะพื้นเรียบ/บันได/ชานพัก/แอสฟัลต์ชัด กระโปรง `W05` ปิดสะโพกสะอาด
   - **`P03` (180° Switchback U-Turn):** ช่องว่างกลางบันได `0.20 m` แยก Flight 1 กับ Flight 2 ขาดชัดเจน ไม่มีslabซ้อน เส้นนำทางโค้งเหลืองอ่านง่ายครบทั้ง 4 มุมกล้อง (`static_side`, `front_oblique`, `rear_oblique`, `tracking`) และตัวละครทั้ง 3 ชุด (`W05/T05`, `05/05A`, `04/04A`) ไม่ถูกครอปแขนขา
   - **`P04` (Run → Decel → Stairs Down):** เส้นสะโพกสีเหลืองไหลต่อเนื่องจากพื้นวิ่งสีส้มผ่านจุดเชื่อมสีน้ำเงินลงขั้นคอนกรีต `debug_P04_decel.png` แสดงเท้าปัก `err=0.00 mm`
   - **`P05` (Ramp → Gap Step → Stop):** เห็นช่องว่างสีดำใต้ร่องชานชาลาชัดเจนใน `debug_P05_step.png` รองเท้าหลังยกพ้นขอบเหลือง รองเท้าหน้าปักบน `train_floor` ราบสนิท และเสาประตูรถอยู่ด้านหลังไม่บังตัว
3. **ข้อสังเกตเล็กน้อยที่ยังคงเห็น (Non-blocking):**
   - ป้ายชื่อฉากบนผนังหลัง (`WIT TERRAIN BAY 02 • PATHS`) ถูกขอบจอครอปบางส่วนเวลา tracking camera เลื่อนผ่าน (`P01`, `P03`, `P04`, `P05`) — ไม่มีผลกับตัวละครหรือพื้นเดิน
   - มุม `yaw = -179°` ด้านหลังตรงบน `P03` (`debug_P03_uturn.png`) ทำให้ขาข้างที่แกว่งซ้อนอยู่หลังขาหลักชั่วคราว 1–2 เฟรมก่อนแยกออกชัดเจน (`P03 F107` ใน `camera_compare.jpg`)
   - ค่า `safeLegM = 0.935` ทำให้เข่างอมากกว่ายืนตรงเล็กน้อยระหว่างเปลี่ยนระดับเพื่อกัน `ikClamped` ข้ามสัดส่วนเด็ก `1.32 m` และมุมกล้องเฉียง

---

## (C) สถานะ READY / ADAPT / MISSING

| รายการ | สถานะ | รายละเอียด |
| :--- | :---: | :--- |
| **Phase 1 (`S01–S06` + `EP001` ref)** | **READY** | Regression ผ่านครบ `18/18` + `EP001`, `0.000000000 m` camera invariance |
| **`P01`–`P05` Continuous Multi-Segment Paths** | **READY** | ผ่านครบ `15/15` (3 ตัวละคร), 51 seam checks, 4-cam invariance, ตรวจภาพจริงครบทุกเส้นทาง |
| **Parametric JSON Schema & Standalone Examples** | **READY** | `schema.json` (`pathSchema` + `pathPresets`) + `examples/paths/p01..p05_*.json` |
| **Universal Camera Tracking (`OneSceneCamera.objectLockTrack`)** | **READY** | เชื่อมของเดิมตรง พร้อมมุมกล้องด้านข้าง `-X` แก้ occlusion บน `90° L-turn` แล้ว |
| **Contract Metadata (`ground_height`, `step_index`, `slope_angle`, `segment_idx`)** | **ADAPT** | ส่งเข้า `13e8666` แบบ backward-compatible แล้ว (รอ `03`/`04` รับรองเข้า schema กลาง) |
| **Audio DSP & Asset Rights (`W05/T05`, `05/05A`, `04/04A`)** | **ADAPT** | `PROCEDURAL_DSP` + `rights=VERIFY_BEFORE_RELEASE` (`internalOnly: true`) |
| **Spiral/Curved Stairs, Full-Speed Stair Run, Real Foley Recordings** | **MISSING** | ปิดใช้งานใน Validator Phase 2 และยังไม่เปิดจัดหาเสียงจริง |

---

## (D) ข้อจำกัดที่ยังเหลือและลิงก์หลักฐาน Google Drive

- **ข้อจำกัดขอบเขต:** ยังไม่รองรับบันไดเวียน/ทางโค้ง, วิ่งลง/ขึ้นบันไดเต็มสปีด, สิ่งกีดขวางบนขั้น หรือหลายตัวละครเดินสวนพร้อมหลบกัน (collision avoidance)
- **เสียง:** เป็น Prototype `PROCEDURAL_DSP` จาก `13e8666` — ต้องเปลี่ยนเป็นเสียงบันทึกจริงก่อนปล่อยเชิงพาณิชย์ · `FT_STREET_RUN_ASPHALT` ถูกใช้สำหรับเดินบน `street_asphalt` ใน `P01`/`P05` ด้วยเพราะคลัง `13e8666` มี sound ID นี้สำหรับผิวแอสฟัลต์ (ฝาก `04` พิจารณาเพิ่มเสียงเดินช้าบนแอสฟัลต์หากต้องการ)
- **สิทธิ์:** คง `internalOnly: true`, ไม่แตะ `CAST-01` / `YUM`

### Google Drive — Phase 2 (`Terrain_Motion_Phase2`)
- **โฟลเดอร์หลัก:** https://drive.google.com/drive/folders/1BNMFEYqitnr2fZK87s4aGpOBN5jd94KC
- **Showcase 1× พร้อมเสียง (`32.29s / 775f`, `540×960`, `24fps`):** https://drive.google.com/file/d/1TrpOgrfJ-sX31V9QIKi2lbtA6s7YktPK/view
- **U-Turn & Transitions 0.5× (`43.33s / 1040f`, `P02+P03+P04`):** https://drive.google.com/file/d/1RKm0VHNn8rTBUvQcLDluT64d5uNvseyH/view
- **Debug Overlay 1× (`32.29s / 775f`, เส้นสะโพก/seam/plant/swing):** https://drive.google.com/file/d/1DjYXH9xFNXbCkfZOh60hJqrfIpTO69kr/view
- **Contact Sheet (12 เฟรมครบ 5 เส้นทาง):** https://drive.google.com/file/d/1ZUc24rPSY4bgdFEqzPHXcR2Gxguim1EU/view
- **Camera & Actor Compare (`P03` 4 กล้อง + 3 ตัวละคร):** https://drive.google.com/file/d/1E0CYTQbwfsG0Ky24glPKfE0zPruaidPW/view

### Google Drive — Phase 1 (`Terrain_Motion_Phase1`, @ `27b1d12`)
- **โฟลเดอร์หลัก:** https://drive.google.com/drive/folders/1svYG9UBfF1p2LzIU9z_di4C6RWXPmpaG
