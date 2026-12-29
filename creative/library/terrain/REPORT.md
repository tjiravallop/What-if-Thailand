# รายงานผลและข้อจำกัด — Terrain Motion Phase 1

- **Branch / Base SHA:** `wit/library/terrain` · Base `a4dd4738d2a1d7ce1549d04604a879ff9667685a` (`wit/library/integration-pilot`, ยืนยัน Push บน GitHub แล้ว)
- **สถานะสิทธิ์:** `internalOnly: true` · `commercialLicenseApproved: false`
- **อ้างอิง Read-only:** `bf54b40` (Stair Fix), `316b90b` (Motion), `5390d9b` (Camera), `6d97fc6` (Assets), `13e8666` (Audio), `a4dd473` (Integration)

## 1. ผลทดสอบ 6 สถานการณ์ × 3 ตัวละคร (18 Runs — เกณฑ์เข้มงวดไม่ปรับลด)
*เกณฑ์: `slip <= 0.1 mm`, `footErr <= 1.0 mm`, `pelvisDY <= 0.035 m/f`, `minNosingClr >= 0.005 m`, `stretch <= 1.01`, `kneeReversed = 0`, `ikClamped = 0`, `skirtFail = 0`, `nonFinite = 0`*

| สถานการณ์ | `W05/T05` (`R02`, `1.68 m`, Skirt) | `05/05A` (`R06`, `1.82 m`, Sturdy) | `04/04A` (`R04`, `1.32 m`, Child) | ผล |
| :--- | :--- | :--- | :--- | :---: |
| **`S01_FLAT`** (`witmotion_passthrough`) | `slip=0`, `dY=0.0mm`, `str=0.900`, `rev=0` | `slip=0`, `dY=0.0mm`, `str=0.900`, `rev=0` | `slip=0`, `dY=0.0mm`, `str=0.900`, `rev=0` | **PASS (3/3)** |
| **`S02_STAIRS_DOWN`** (`5×0.16×0.28m`) | `slip=0`, `dY=22.0mm`, `clr=0.014m`, `str=0.930` | `slip=0`, `dY=22.0mm`, `clr=0.014m`, `str=0.924` | `slip=0`, `dY=22.0mm`, `clr=0.014m`, `str=0.936` | **PASS (3/3)** |
| **`S03_STAIRS_UP`** (`5×0.16×0.28m`) | `slip=0`, `dY=22.0mm`, `clr=0.014m`, `str=0.945` | `slip=0`, `dY=22.0mm`, `clr=0.014m`, `str=0.950` | `slip=0`, `dY=22.0mm`, `clr=0.014m`, `str=0.950` | **PASS (3/3)** |
| **`S04_RAMP_UP_DOWN`** (`±11°`, `1.40m`) | `slip=0`, `dY=22.0mm`, `clr=0.015m`, `str=0.944` | `slip=0`, `dY=22.0mm`, `clr=0.014m`, `str=0.950` | `slip=0`, `dY=19.9mm`, `clr=0.014m`, `str=0.949` | **PASS (3/3)** |
| **`S05_PLATFORM_STEP`** (`+0.18m`, gap `0.12m`) | `slip=0`, `dY=22.0mm`, `clr=0.014m`, `str=0.939` | `slip=0`, `dY=22.0mm`, `clr=0.014m`, `str=0.939` | `slip=0`, `dY=22.0mm`, `clr=0.014m`, `str=0.949` | **PASS (3/3)** |
| **`S06_LANDING_BRAKE_TURN`** (`y=-0.80m`) | `slip=0`, `dY=0.0mm`, `str=0.900`, `rev=0` | `slip=0`, `dY=0.0mm`, `str=0.900`, `rev=0` | `slip=0`, `dY=0.0mm`, `str=0.900`, `rev=0` | **PASS (3/3)** |

## 2. ความคงตัวข้าม 4 มุมกล้อง & EP001 Stair Regression Reference
- **4-Camera World-Space Invariance** (`static_side`, `front_oblique`, `rear_oblique`, `tracking`):
  - `S02_STAIRS_DOWN`: **`maxWorldDeltaM = 0.000000000`** (`invariant = True`, ผ่านทั้ง 4 มุมกล้อง, `kneeReversed = 0`)
  - `S03_STAIRS_UP`: **`maxWorldDeltaM = 0.000000000`** (`invariant = True`, ผ่านทั้ง 4 มุมกล้อง, `kneeReversed = 0`)
- **EP001 Asok Stair Regression (`REF_EP001_ASOK_STAIRS`: `8×0.16×0.28m`, `directionDeg=0`, `W05/T05`, ไม่มี Hardcode เฟรม EP001):**
  - `frames=116`, **`pass=True`**, `anomalies=[]`, `slip=0.0000 mm`, `footErr=0.0000 mm`, `ikRes=0.0000 mm`, `dY=22.0 mm/f`, `minNosingClr=0.014 m`, `maxStretch=0.9412`, `ikClamped=[]`, `kneeReversed=[]`, `nonFinite=[]`
- **Config Validation Rejects:** ปฏิเสธ config ที่ขาด `stepHeightM`, ขาด `floorHeightM`, หรือ `fps != 24` ได้ครบ 3/3 (ไม่เดาเรขาคณิตเอง)
- **Backward-Seek Determinism (ทุกสถานการณ์):** `S01 F33=a7b4eca79bae`, `S02 F40=ac2cf20e4688`, `S03 F40=aa9afea12f29`, `S04 F59=cb68feb098f1`, `S05 F39=04a00cb30a76`, `S06 F47=998f2b2454c2`
- **Sanitized Clean-Env Preflight (`env -i`):** **`PREFLIGHT_OK`** (`f3=existing_local`, `browser=chrome`, Node `v22.23.5`, Python `3.12.16`, FFmpeg `6.1.1`)

## 3. การเชื่อมสัญญาเสียง (`13e8666:motion_audio_selector.py`)
- **Timeline รวม `21.50s` (`516f` @ `24 fps`)** — `accepted=35`, `rejected=0`, `holdViolations=0`, **`maxDrift = 0.48 ms` (`0.012f ≤ 1.0f`)**, **ไม่ใช้ `FT_SHOE_SCUFF_WET_TILE` บนพื้นแห้ง**
- **การกระจาย Sound ID:** `FT_LANDING_TILE_RUBBER: 14` *(รวม `turn_pivot` พื้นแห้งที่ `F489` `R.toe`)*, `FT_CONCRETE_STAIRS_RUBBER: 10`, `FT_STREET_RUN_ASPHALT: 7`, `FT_TRAIN_FLOOR_VINYL: 3`, `FT_HEEL_PLANT_BRAKE: 1`
- **ยืนยัน `S06_LANDING_BRAKE_TURN`:** ปล่อยครบทั้ง `foot_contact` (`F436`, `F449`), `brake_stop` (`F453`, `R.heel` → `FT_HEEL_PLANT_BRAKE`, `0.06ms`), และ `turn_pivot` (`F489`, `R.toe` → dry `FT_LANDING_TILE_RUBBER`, `0.48ms / 0.012f`) — ดู [events_table.md](events_table.md)

## 4. สถานะ READY / ADAPT / MISSING
| รายการ | สถานะ | รายละเอียด |
| :--- | :---: | :--- |
| **`S01_FLAT` / `S06_LANDING_BRAKE_TURN`** (pass-through `WitMotion`) | **READY** | ใช้ `WitMotion.compile` + `WitMotionContacts.collect` ตรง, ปล่อย `brake_stop` + `turn_pivot` จริง, คงกระโปรง `W05` สวยครบ |
| **`S02_STAIRS_DOWN` / `S03_STAIRS_UP` / `EP001` ref** | **READY** | ผ่านครบทั้ง 3 สัดส่วน (`R02`/`R06`/`R04`) × 4 มุมกล้อง (`0.0000mm` slip) |
| **`S04_RAMP_UP_DOWN` (`±11°`)** | **READY** | ผ่านครบทั้ง 3 สัดส่วน พร้อมเอียงฝ่าเท้าตามความชันพื้น |
| **`S05_PLATFORM_STEP` (`+0.18m`, gap `0.12m`)** | **READY** | ก้าวข้ามช่องว่างไม่ลง gap ผ่านทั้ง 3 สัดส่วน (ใช้ `edgePad` สเกลตามความสูง) |
| **Contract Metadata (`ground_height`, `step_index`, `slope_angle`)** | **ADAPT** | ส่งเข้า `13e8666` ได้แบบ backward-compatible แล้ว (ยังรอ `03`/`04` รับรองเป็น schema กลางใน [contract_proposal.json](contract_proposal.json)) |
| **Audio DSP & Asset Rights (`W05/T05`, `05/05A`, `04/04A`)** | **ADAPT** | `PROCEDURAL_DSP` + `rights=VERIFY_BEFORE_RELEASE` (`internalOnly: true`) |
| **บันทึกเสียง Foley จริง / Cast Recast `YUM` / Spiral/Curved Stairs** | **MISSING** | ยังไม่อยู่ในขอบเขต Phase 1 |

## 5. ข้อจำกัดจริงและงานที่ต้องส่งต่อทีมอื่น
- **`03 มูฟ`:** พิจารณารับ `WitTerrain` (หรือนำ optional fields `ground_height`, `step_index`, `slope_angle`, `terrain_segment` ใน [contract_proposal.json](contract_proposal.json) เข้า `contacts.cjs`)
- **`04 โทน`:** พิจารณาใช้ `ground_height` / `terrain_segment` ปรับน้ำหนักหรือ resonance (เช่น `train_floor` ก้องกว่า `landing_tile`) และคงคิวจัดหาเสียงจริงแทน `PROCEDURAL_DSP` ก่อนปล่อยเชิงพาณิชย์
- **`02 อาร์ต` / `00 ต้น`:** คง `internalOnly: true`, `VERIFY_BEFORE_RELEASE`, และ `CAST-01` (`COL-G03-YUM-W05-T05`) รอตัดสินใจย้ายบท `YUM`
- **ขอบเขตเรขาคณิต Phase 1:** รองรับพื้นราบ, บันไดเส้นตรง, ทางลาดตรงไป-กลับ, และก้าวขึ้นลงชานชาลา-รถไฟฟ้า (ยังไม่รองรับบันไดโค้ง/บันไดเวียน, สิ่งกีดขวางบนขั้น, หรือวิ่งขึ้นลงบันไดเต็มสปีด)
- **ความย่อเข่าเล็กน้อย (`safeLegM = 0.935`):** บน `S02`/`S03` ตัวละครงอเข่ามากกว่าการยืนราบเล็กน้อยเพื่อกัน `ikClamped` ข้ามมุมกล้องเฉียงและรองรับเด็ก `1.32m` (ยังดูธรรมชาติและ `maxStretch <= 0.9503`)
